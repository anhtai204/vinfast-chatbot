# import json
# import time
# from agent import graph # Import graph từ file agent.py của bạn
# from langchain_core.messages import HumanMessage

# def load_test_cases(file_path="tests/test_data.json"):
#     with open(file_path, "r", encoding="utf-8") as f:
#         return json.load(f)

# def execute_automated_suite():
#     test_suites = load_test_cases()
    
#     print("\n" + "="*70)
#     print("🚀 BẮT ĐẦU CHẠY KIỂM THỬ TỰ ĐỘNG - VINFAST SERVICE COPILOT")
#     print("="*70)

#     total_pass = 0
#     total_cases = 0

#     for suite in test_suites:
#         print(f"\n📂 Nhóm: {suite['category']}")
#         print("-" * 40)
        
#         for case in suite['cases']:
#             total_cases += 1
#             print(f"CASE {case['id']}: {case['prompt']}")
            
#             try:
#                 # Gửi yêu cầu đến LangGraph
#                 inputs = {"messages": [HumanMessage(content=case['prompt'])]}
#                 result = graph.invoke(inputs)
#                 ai_output = result["messages"][-1].content

#                 # Hiển thị kết quả kiểm tra nhanh
#                 print(f"   ↳ Phản hồi AI: {ai_output[:120]}...")
                
#                 # Logic kiểm tra đơn giản (có thể cải tiến bằng cách dùng LLM đánh giá)
#                 if "expected_dtc" in case and case["expected_dtc"] in ai_output:
#                     print("   ✅ ĐÚNG DTC")
#                 elif "expected_behavior" in case and "?" in ai_output:
#                     print("   ✅ ĐÃ HỎI LẠI THÔNG TIN")
                
#                 total_pass += 1
#             except Exception as e:
#                 print(f"   ❌ LỖI HỆ THỐNG: {str(e)}")

#     print("\n" + "="*70)
#     print(f"TỔNG KẾT: Hoàn thành {total_pass}/{total_cases} kịch bản.")
#     print("="*70)

# def test_correction_flow():
#     print("\n🧪 Kiểm tra Correction Case (Feedback Loop)...")
    
#     # Bước 1: KTV đưa triệu chứng thiếu thông tin cụ thể
#     msg_1 = [HumanMessage(content="VF8 2023 không sạc được")]
#     res_1 = graph.invoke({"messages": msg_1})
    
#     # Bước 2: KTV phản hồi lại nhận định của AI
#     history = res_1["messages"] + [
#         HumanMessage(content="Đã kiểm tra, không phải firmware, pin có vấn đề. Kiểm tra gì tiếp?")
#     ]
#     res_2 = graph.invoke({"messages": history})
    
#     print(f"Phản hồi sau feedback: {res_2['messages'][-1].content}")

# if __name__ == "__main__":
#     execute_automated_suite()


import json
import time
from agent import graph
from langchain_core.messages import HumanMessage, AIMessage

def run_automated_testing():
    try:
        with open("tests/test_data.json", "r", encoding="utf-8") as f:
            suites = json.load(f)
    except FileNotFoundError:
        print("❌ Lỗi: Không tìm thấy file tests/test_data.json")
        return

    print("\n" + "="*80)
    print(f"{'🚀 VINFAST SERVICE COPILOT - AUTOMATED TEST SUITE':^80}")
    print("="*80)

    stats = {"total": 0, "pass": 0, "fail": 0}

    for suite in suites:
        print(f"\n📂 Nhóm: {suite['category']}")
        print("-" * 80)
        
        for case in suite['cases']:
            stats["total"] += 1
            print(f"[{case['id']}] Input: {case['prompt']}")
            
            try:
                # Gọi Graph
                result = graph.invoke({"messages": [HumanMessage(content=case['prompt'])]})
                ai_output = result["messages"][-1].content
                
                # Logic kiểm tra Pass/Fail
                target = case["verify"].lower()
                is_pass = target in ai_output.lower()

                if is_pass:
                    stats["pass"] += 1
                    status_text = "✅ PASS"
                else:
                    stats["fail"] += 1
                    status_text = "❌ FAIL"

                print(f"   ↳ Result: {status_text}")
                if not is_pass:
                    print(f"   ↳ Expected hint: '{target}'")
                    print(f"   ↳ Actual AI: {ai_output[:150]}...")
                
            except Exception as e:
                stats["fail"] += 1
                print(f"   ↳ 💥 ERROR: {str(e)}")
            print("." * 40)

    # Chạy riêng Correction Case (luồng hội thoại)
    run_correction_test(stats)

    # Tổng kết
    print("\n" + "="*80)
    print(f"{'📊 TỔNG KẾT KIỂM THỬ':^80}")
    print(f"{'Tổng cộng:':>35} {stats['total']}")
    print(f"{'Thành công (PASS):':>35} {stats['pass']}")
    print(f"{'Thất bại (FAIL):':>35} {stats['fail']}")
    print("="*80 + "\n")

def run_correction_test(stats):
    print("\n📂 Nhóm: 8. Correction Case (Feedback Loop)")
    print("-" * 80)
    stats["total"] += 1
    try:
        # Bước 1
        res1 = graph.invoke({"messages": [HumanMessage(content="VF8 2023 không sạc được")]})
        # Bước 2: User phản hồi sai
        history = res1["messages"] + [
            HumanMessage(content="Đã kiểm tra, không phải firmware, pin có vấn đề. Kiểm tra gì tiếp?")
        ]
        res2 = graph.invoke({"messages": history})
        ai_output = res2["messages"][-1].content
        
        # Kiểm tra AI có đổi hướng sang Pin (P0A80) không
        if "pin" in ai_output.lower() or "p0a80" in ai_output.lower():
            stats["pass"] += 1
            print("[8.1] Feedback Loop: ✅ PASS")
        else:
            stats["fail"] += 1
            print("[8.1] Feedback Loop: ❌ FAIL (AI không cập nhật theo feedback)")
    except Exception as e:
        stats["fail"] += 1
        print(f"[8.1] Feedback Loop: 💥 ERROR: {str(e)}")

if __name__ == "__main__":
    run_automated_testing()