import streamlit as st
from agent import graph
from langchain_core.messages import HumanMessage

st.set_page_config(page_title="VinFast Service Copilot", page_icon="🚗", layout="wide")

st.title("🚗 VinFast Service Copilot")
st.markdown("**Hệ thống hỗ trợ chẩn đoán xe chuyên nghiệp cho Kỹ thuật viên**")

st.markdown("---")

# Input section
col1, col2 = st.columns([3, 1])

with col1:
    user_input = st.text_input(
        "Nhập triệu chứng xe:",
        placeholder="VD: VF8 2023 v1.2.1 lỗi sạc AC",
        help="Mô tả chi tiết triệu chứng để hệ thống chẩn đoán chính xác"
    )

with col2:
    diagnose_button = st.button("🔍 Chẩn đoán", type="primary", use_container_width=True)

# Results section
if diagnose_button and user_input.strip():
    with st.spinner("Đang phân tích dữ liệu kỹ thuật..."):
        progress_bar = st.progress(0)
        
        # Initialize state
        initial_state = {"messages": [HumanMessage(content=user_input.strip())], "log": []}
        
        # Run the agent
        final_state = None
        for i, chunk in enumerate(graph.stream(initial_state)):
            if "agent" in chunk:
                final_state = chunk["agent"]
                progress_bar.progress(min((i + 1) / 10, 1.0))  # Approximate progress
        
        progress_bar.empty()
        
        if final_state:
            # Display final answer
            final_message = final_state["messages"][-1]
            st.success("**Kết quả chẩn đoán:**")
            st.markdown(f"**Copilot:** {final_message.content}")
            
            # Display logs
            with st.expander("📋 Chi tiết quá trình chẩn đoán (Tool Logs)", expanded=False):
                if final_state["log"]:
                    for log_entry in final_state["log"]:
                        st.code(log_entry, language="text")
                else:
                    st.write("Không có log chi tiết.")
        else:
            st.error("Có lỗi xảy ra trong quá trình chẩn đoán. Vui lòng thử lại.")

elif diagnose_button:
    st.warning("Vui lòng nhập triệu chứng xe trước khi chẩn đoán.")

# Footer
st.markdown("---")
st.markdown("*Powered by LangGraph & Streamlit*")