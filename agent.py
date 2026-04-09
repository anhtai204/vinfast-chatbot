from typing import Annotated
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from tools.mock_tools import (
    verify_vehicle_info, 
    get_diagnostic_logic, 
    search_repair_history, 
    get_service_manual_guide
)
from logger import tool_logger
from memory import conversation_memory

from dotenv import load_dotenv
import os
import json
import re

load_dotenv()

# 1. Đọc System Prompt (Đã thiết kế riêng cho VinFast)
try:
    with open("system_prompt.txt", "r", encoding="utf-8") as f:
        SYSTEM_PROMPT = f.read()
except FileNotFoundError:
    SYSTEM_PROMPT = "Bạn là VinFast Service Copilot. Hãy hỗ trợ KTV chẩn đoán xe."

# 2. Khai báo State
class AgentState(TypedDict):
    messages: Annotated[list, add_messages]
    log: list[str]
    diagnostic_context: dict  # Context chẩn đoán
    conversation_memory: dict  # Memory hội thoại

# 3. Khởi tạo LLM và Tools kỹ thuật
tools_list = [
    verify_vehicle_info, 
    get_diagnostic_logic, 
    search_repair_history, 
    get_service_manual_guide
]

# Map tên tool -> hàm thực thi thực tế
TOOL_MAP = {
    "verify_vehicle_info": verify_vehicle_info,
    "get_diagnostic_logic": get_diagnostic_logic,
    "search_repair_history": search_repair_history,
    "get_service_manual_guide": get_service_manual_guide,
}

# Cấu hình LLM (Sử dụng OpenAI hoặc Ollama tùy .env)
llm = ChatOpenAI(
    base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1"),
    api_key=os.getenv("OLLAMA_API_KEY", "ollama"),
    model=os.getenv("OLLAMA_MODEL", "qwen2.5:7b"),
    temperature=0, # Kỹ thuật cần độ chính xác cao, đặt temp = 0
    max_tokens=2048
)
llm_with_tools = llm.bind_tools(tools_list)

MAX_TOOL_ITERATIONS = 6 # Tăng nhẹ để đủ chuỗi 4 bước chẩn đoán

def _parse_tool_call_from_text(text: str):
    """Tìm JSON tool call nếu model không output chuẩn format"""
    pattern = r'\{[^{}]*"name"\s*:\s*"[^"]+"\s*,[^{}]*"arguments"\s*:\s*\{[^{}]*\}[^{}]*\}'
    match = re.search(pattern, text, re.DOTALL)
    if match:
        try: return json.loads(match.group())
        except: pass
    return None

# 4. Agent Node — ReAct Loop cho Kỹ thuật viên
# 4. Agent Node — ReAct Loop cho Kỹ thuật viên với Memory
def agent_node(state: AgentState):
    if "log" not in state:
        state["log"] = []
    if "diagnostic_context" not in state:
        state["diagnostic_context"] = conversation_memory.diagnostic_context.to_dict()
    if "conversation_memory" not in state:
        state["conversation_memory"] = {
            "history": conversation_memory.conversation_history,
            "session_id": conversation_memory.session_id
        }

    messages = list(state["messages"])

    # Lấy user input cuối cùng để update memory
    user_input = ""
    for msg in reversed(messages):
        if isinstance(msg, HumanMessage):
            user_input = msg.content
            break

    # Update memory từ user input
    if user_input:
        conversation_memory.update_from_user_input(user_input)
        conversation_memory.add_message("user", user_input, "text")

    # Tạo enhanced system prompt với context
    context_info = conversation_memory.get_context_for_prompt()
    enhanced_system_prompt = SYSTEM_PROMPT
    if context_info:
        enhanced_system_prompt += f"\n\nCONTEXT TỪ PHIÊN LÀM VIỆC TRƯỚC:\n{context_info}\n\nHãy sử dụng thông tin này để tiếp tục chẩn đoán một cách logic và nhất quán."

    # Đảm bảo System Message luôn ở đầu
    if not isinstance(messages[0], SystemMessage):
        messages = [SystemMessage(content=enhanced_system_prompt)] + messages
    else:
        # Update system message với context mới
        messages[0] = SystemMessage(content=enhanced_system_prompt)

    def _get_response_content(response):
        if isinstance(response, str):
            return response
        if hasattr(response, "content"):
            return response.content
        if hasattr(response, "text"):
            return response.text
        if hasattr(response, "output_text"):
            return response.output_text
        return str(response)

    for iteration in range(MAX_TOOL_ITERATIONS):
        tool_logger.log_iteration_start(iteration + 1)
        state["log"].append(f"Vòng lặp chẩn đoán {iteration + 1}...")
        
        try:
            response = llm_with_tools.invoke(messages)
            
            # Log suy nghĩ của AI
            response_content = _get_response_content(response)
            if response_content:
                tool_logger.log_ai_thinking(response_content[:300])
            
            # A. Xử lý Native Tool Calls
            if response.tool_calls:
                messages.append(response) # Lưu tin nhắn gợi ý gọi tool của AI

                for tc in response.tool_calls:
                    tool_name = tc["name"]
                    tool_args = tc["args"]
                    tool_fn = TOOL_MAP.get(tool_name)

                    if tool_fn:
                        # Log và lưu vào memory
                        tool_logger.log_tool_call(tool_name, tool_args, iteration + 1)
                        conversation_memory.add_tool_call(tool_name, tool_args)
                        state["log"].append(f"🛠️ Đang thực thi: {tool_name}...")

                        try:
                            # Thực thi tool
                            tool_result = tool_fn(**tool_args) if isinstance(tool_args, dict) else tool_fn.invoke(tool_args)

                            # Log kết quả
                            tool_logger.log_tool_result(tool_name, tool_result, success=True)

                            # Update diagnostic context dựa trên tool result
                            _update_context_from_tool_result(tool_name, tool_args, tool_result)

                            # Lưu vào memory
                            conversation_memory.add_tool_result(tool_name, tool_result, success=True)

                            # Trả kết quả về cho AI
                            messages.append(HumanMessage(
                                content=f"[KẾT QUẢ TOOL {tool_name}]:\n{json.dumps(tool_result, ensure_ascii=False, indent=2)}"
                            ))
                            state["log"].append(f"Kết quả tool {tool_name}: {json.dumps(tool_result, ensure_ascii=False, indent=2)}")

                        except Exception as e:
                            tool_logger.log_tool_error(tool_name, e)
                            conversation_memory.add_tool_result(tool_name, str(e), success=False)
                            state["log"].append(f"❌ Lỗi gọi tool {tool_name}: {str(e)}")
                            messages.append(HumanMessage(
                                content=f"[LỖI TOOL {tool_name}]: {str(e)}"
                            ))
                
                tool_logger.log_iteration_end(iteration + 1, "Gọi tool thành công")
                continue

            # B. Fallback JSON Parsing
            parsed = _parse_tool_call_from_text(response.content)
            if parsed:
                tool_name = parsed.get("name")
                tool_args = parsed.get("arguments", {})
                tool_fn = TOOL_MAP.get(tool_name)

                if tool_fn:
                    tool_logger.log_tool_call(tool_name, tool_args, iteration + 1)
                    conversation_memory.add_tool_call(tool_name, tool_args)
                    state["log"].append(f"🔧 [Fallback] Đang gọi: {tool_name}...")

                    try:
                        tool_result = tool_fn(**tool_args)
                        tool_logger.log_tool_result(tool_name, tool_result, success=True)

                        # Update context
                        _update_context_from_tool_result(tool_name, tool_args, tool_result)

                        conversation_memory.add_tool_result(tool_name, tool_result, success=True)

                        messages.append(AIMessage(content=response.content))
                        messages.append(HumanMessage(
                            content=f"[HỆ THỐNG]: Kết quả từ {tool_name} là:\n{tool_result}\n\nHãy tiếp tục bước tiếp theo trong quy trình chẩn đoán (Diagnostic -> History -> Manual)."
                        ))
                        state["log"].append(f"Kết quả tool {tool_name}: {tool_result}")
                    except Exception as e:
                        tool_logger.log_tool_error(tool_name, e)
                        conversation_memory.add_tool_result(tool_name, str(e), success=False)
                        state["log"].append(f"❌ Lỗi gọi tool {tool_name}: {str(e)}")

                    tool_logger.log_iteration_end(iteration + 1, "Fallback JSON parsing thành công")
                    continue

            # C. Kết thúc: Trả lời KTV theo format quy định
            tool_logger.log_final_result(response.content)
            conversation_memory.add_message("assistant", response.content, "final_answer")
            tool_logger.log_iteration_end(iteration + 1, "Hoàn thành chẩn đoán")

            # Update state với context mới
            state["diagnostic_context"] = conversation_memory.diagnostic_context.to_dict()
            state["conversation_memory"] = {
                "history": conversation_memory.conversation_history,
                "session_id": conversation_memory.session_id
            }

            state["messages"] = [AIMessage(content=response.content)]
            return state

        except Exception as e:
            error_msg = f"❌ Lỗi trong vòng lặp {iteration + 1}: {str(e)}"
            tool_logger.log_tool_error(f"agent_node (iteration {iteration + 1})", e)
            conversation_memory.add_message("system", error_msg, "error")
            state["log"].append(error_msg)
            tool_logger.log_iteration_end(iteration + 1, f"LỖI: {str(e)}")

    error_msg = "Lỗi: Quá trình chẩn đoán quá phức tạp, vui lòng kiểm tra lại triệu chứng."
    tool_logger.log_final_result(error_msg)
    conversation_memory.add_message("assistant", error_msg, "final_answer")

    state["messages"] = [AIMessage(content=error_msg)]
    return state


def _update_context_from_tool_result(tool_name: str, tool_args: dict, tool_result: any):
    """Update diagnostic context dựa trên kết quả tool"""

    if tool_name == "verify_vehicle_info" and tool_result.get("status") == "valid":
        data = tool_result.get("data", {})
        conversation_memory.diagnostic_context.update_vehicle_info(
            data.get("model", ""),
            data.get("year", 0),
            data.get("firmware", "")
        )

    elif tool_name == "get_diagnostic_logic" and isinstance(tool_result, list):
        # Thêm symptoms từ diagnostic logic
        for entry in tool_result:
            if "symptoms" in entry:
                for symptom in entry["symptoms"]:
                    conversation_memory.diagnostic_context.add_symptom(symptom)

            # Thêm diagnosed codes
            if "code" in entry:
                confidence = 0.8 if len(tool_result) == 1 else 0.6  # Higher confidence if only one result
                conversation_memory.diagnostic_context.add_diagnosed_code(entry["code"], confidence)

    elif tool_name == "search_repair_history" and isinstance(tool_result, list):
        # Mark items as checked based on history
        for case in tool_result:
            if "symptom" in case:
                conversation_memory.diagnostic_context.add_checked_item(
                    f"symptom_{case['symptom']}",
                    "found_in_history"
                )

    elif tool_name == "get_service_manual_guide" and tool_result:
        # Mark section as checked
        section = tool_args.get("section", "unknown")
        conversation_memory.diagnostic_context.add_checked_item(
            f"manual_section_{section}",
            "consulted"
        )

# 5. Build Graph
builder = StateGraph(AgentState)
builder.add_node("agent", agent_node)
builder.add_edge(START, "agent")
builder.add_edge("agent", END)
graph = builder.compile()

# 6. Terminal Interface cho KTV
if __name__ == "__main__":
    print("\n" + "="*50)
    print("VINFAST SERVICE COPILOT - HỆ THỐNG HỖ TRỢ CHẨN ĐOÁN")
    print("="*50)
    print("Nhập triệu chứng xe (VD: VF8 2023 v1.2.1 lỗi sạc AC)")
    print("(Nhập 'save' để lưu logs, 'exit' để thoát)\n")

    session_count = 0
    while True:
        user_input = input("\nKTV: ").strip()
        
        if user_input.lower() in ("exit", "quit"): 
            print("Đã thoát chương trình. Tạm biệt!")
            break
        
        if user_input.lower() == "save":
            from datetime import datetime
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            log_file = f"diagnostic_logs_{timestamp}.txt"
            tool_logger.save_logs(log_file)
            continue
        
        if not user_input:
            continue
        
        session_count += 1
        print("\nCopilot đang phân tích dữ liệu kỹ thuật...")
        print("📊 LOG CHI TIẾT QUẢN LÝ TOOL CALLS:\n" + "="*60)
        
        try:
            for chunk in graph.stream({"messages": [HumanMessage(content=user_input)]}):
                if "agent" in chunk:
                    final_msg = chunk["agent"]["messages"][-1]
                    print("\n" + "="*60)
                    print(f"\n🎯 COPILOT: {final_msg.content}")
                    print("\n" + "="*60)
        except Exception as e:
            tool_logger.log_tool_error("main_loop", e)
            print(f"❌ Có lỗi xảy ra: {str(e)}")
    
    # Tự động lưu logs khi thoát
    if session_count > 0:
        from datetime import datetime
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_file = f"diagnostic_logs_{timestamp}.txt"
        tool_logger.save_logs(log_file)