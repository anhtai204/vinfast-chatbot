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
    diagnostic_context: dict
    conversation_memory: dict

    # NEW FLAGS FOR WORKFLOW CONTROL
    needs_more_info: bool
    question_for_user: str
    diagnosis_complete: bool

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

def is_diagnosis_complete(context: dict) -> bool:
    """Tiêu chí dừng chẩn đoán (production guardrail)"""
    if not context:
        return False

    diagnosed = context.get("diagnosed_codes", [])
    vehicle = context.get("vehicle_info", {})
    checked_items = context.get("checked_items", [])

    return (
        len(diagnosed) > 0
        and vehicle.get("model")
        and any("manual_section" in str(item) for item in checked_items)
    )
    
def ask_user_node(state: AgentState):
    """Node hỏi thêm thông tin từ KTV (Human-in-the-loop)"""
    question = state.get("question_for_user", "Bạn có thể cung cấp thêm thông tin?")

    return {
        "messages": [AIMessage(content=question)],
        "needs_more_info": False,
        "diagnosis_complete": False
    }
    
def feedback_node(state: AgentState):
    """Node học từ case đã chẩn đoán"""
    try:
        context = state.get("diagnostic_context", {})
        with open("learned_cases.json", "a", encoding="utf-8") as f:
            f.write(json.dumps(context, ensure_ascii=False) + "\n")
        print("📚 Đã lưu case vào knowledge base.")
    except Exception as e:
        print("⚠️ Không lưu được feedback:", e)

    return state

def agent_node(state: AgentState):
    """Reasoning + Tool orchestration node (ReAct)"""

    # ===== INIT STATE =====
    state.setdefault("log", [])
    state.setdefault("needs_more_info", False)
    state.setdefault("diagnosis_complete", False)

    if "diagnostic_context" not in state:
        state["diagnostic_context"] = conversation_memory.diagnostic_context.to_dict()

    if "conversation_memory" not in state:
        state["conversation_memory"] = {
            "history": conversation_memory.conversation_history,
            "session_id": conversation_memory.session_id
        }

    messages = list(state["messages"])

    # ===== UPDATE MEMORY FROM USER INPUT =====
    user_input = ""
    for msg in reversed(messages):
        if isinstance(msg, HumanMessage):
            user_input = msg.content
            break

    if user_input:
        conversation_memory.update_from_user_input(user_input)
        conversation_memory.add_message("user", user_input, "text")

    # ===== ENHANCED SYSTEM PROMPT WITH CONTEXT =====
    context_info = conversation_memory.get_context_for_prompt()
    enhanced_system_prompt = SYSTEM_PROMPT

    if context_info:
        enhanced_system_prompt += (
            "\n\nCONTEXT TỪ PHIÊN TRƯỚC:\n"
            f"{context_info}\n\n"
            "Tiếp tục chẩn đoán theo quy trình chuẩn."
        )

    if not messages or not isinstance(messages[0], SystemMessage):
        messages = [SystemMessage(content=enhanced_system_prompt)] + messages
    else:
        messages[0] = SystemMessage(content=enhanced_system_prompt)

    # ===== REACT TOOL LOOP =====
    for iteration in range(MAX_TOOL_ITERATIONS):
        tool_logger.log_iteration_start(iteration + 1)
        state["log"].append(f"🔄 Iteration {iteration+1}")

        try:
            response = llm_with_tools.invoke(messages)
            content = response.content if hasattr(response, "content") else str(response)

            if content:
                tool_logger.log_ai_thinking(content[:300])

            # ================================
            # A. TOOL CALL HANDLING
            # ================================
            if response.tool_calls:
                messages.append(response)

                for tc in response.tool_calls:
                    tool_name = tc["name"]
                    tool_args = tc["args"]
                    tool_fn = TOOL_MAP.get(tool_name)

                    if not tool_fn:
                        continue

                    tool_logger.log_tool_call(tool_name, tool_args, iteration+1)
                    conversation_memory.add_tool_call(tool_name, tool_args)

                    try:
                        tool_result = tool_fn(**tool_args)

                        tool_logger.log_tool_result(tool_name, tool_result, True)
                        conversation_memory.add_tool_result(tool_name, tool_result, True)

                        _update_context_from_tool_result(tool_name, tool_args, tool_result)

                        messages.append(HumanMessage(
                            content=f"[KẾT QUẢ TOOL {tool_name}]:\n{json.dumps(tool_result, ensure_ascii=False, indent=2)}"
                        ))

                    except Exception as e:
                        tool_logger.log_tool_error(tool_name, e)
                        messages.append(HumanMessage(content=f"[LỖI TOOL {tool_name}]: {str(e)}"))

                continue  # quay lại loop reasoning

            # ================================
            # B. UPDATE CONTEXT
            # ================================
            state["diagnostic_context"] = conversation_memory.diagnostic_context.to_dict()

            # ================================
            # C. COMPLETION CHECK (GUARDRAIL)
            # ================================
            if is_diagnosis_complete(state["diagnostic_context"]):
                tool_logger.log_final_result(content)
                conversation_memory.add_message("assistant", content, "final_answer")

                state["messages"] = [AIMessage(content=content)]
                state["diagnosis_complete"] = True
                return state

            # ================================
            # D. NEED MORE INFO DETECTION
            # ================================
            NEED_INFO_HINTS = [
                "cần thêm", "cung cấp thêm", "cho biết thêm",
                "bạn có thể cung cấp", "xin cho biết", "vui lòng cung cấp"
            ]

            if any(h in content.lower() for h in NEED_INFO_HINTS):
                state["needs_more_info"] = True
                state["question_for_user"] = content
                state["messages"] = [AIMessage(content=content)]
                return state

            # fallback: chưa đủ dữ liệu → hỏi thêm
            state["needs_more_info"] = True
            state["question_for_user"] = (
                "Tôi cần thêm thông tin để tiếp tục chẩn đoán. "
                "Xe gặp lỗi khi nào? Khi sạc AC hay DC? Có cảnh báo trên màn hình không?"
            )
            state["messages"] = [AIMessage(content=state["question_for_user"])]
            return state

        except Exception as e:
            tool_logger.log_tool_error("agent_node", e)
            state["log"].append(str(e))

    # ===== FAIL SAFE =====
    fail_msg = "Quá trình chẩn đoán quá phức tạp. Vui lòng cung cấp thêm triệu chứng."
    state["needs_more_info"] = True
    state["question_for_user"] = fail_msg
    state["messages"] = [AIMessage(content=fail_msg)]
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

# Nodes
builder.add_node("agent", agent_node)
builder.add_node("ask_user", ask_user_node)
builder.add_node("feedback", feedback_node)

# Entry
builder.add_edge(START, "agent")

# Router sau agent
def router_after_agent(state: AgentState):
    if state.get("diagnosis_complete"):
        return "feedback"
    if state.get("needs_more_info"):
        return "ask_user"
    return "agent"

builder.add_conditional_edges(
    "agent",
    router_after_agent,
    {
        "ask_user": "ask_user",
        "feedback": "feedback",
        "agent": "agent"
    }
)

# Loop hỏi thêm info → quay lại agent
builder.add_edge("ask_user", "agent")

# Sau khi xong → END
builder.add_edge("feedback", END)

graph = builder.compile()

# 6. Terminal Interface cho KTV với Memory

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