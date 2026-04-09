#!/usr/bin/env python3
"""Demo script để test logging chi tiết"""

from logger import tool_logger
import json

def demo_logging():
    """Demo các tính năng logging"""
    
    print("\n" + "="*70)
    print("🎬 DEMO: LOGGING CHI TIẾT TOOL CALLS")
    print("="*70)
    
    # Demo 1: Bắt đầu vòng lặp
    tool_logger.log_iteration_start(1)
    
    # Demo 2: Log suy nghĩ AI
    tool_logger.log_ai_thinking("Tôi cần xác minh thông tin xe VF8 2023 firmware v1.2.1")
    
    # Demo 3: Log gọi tool
    tool_logger.log_tool_call(
        tool_name="verify_vehicle_info",
        arguments={
            "model": "VF8 Plus",
            "model_year": 2023,
            "firmware": "v1.2.1"
        },
        iteration=1
    )
    
    # Demo 4: Log kết quả thành công
    tool_logger.log_tool_result(
        tool_name="verify_vehicle_info",
        result={
            "status": "valid",
            "data": {
                "model": "VF8 Plus",
                "year": 2023,
                "firmware": "v1.2.1"
            }
        },
        success=True
    )
    
    # Demo 5: Kết thúc vòng lặp
    tool_logger.log_iteration_end(1, "Xác minh thông tin thành công")
    
    # Demo 6: Vòng lặp 2 - Với lỗi
    tool_logger.log_iteration_start(2)
    
    tool_logger.log_ai_thinking("Tôi cần tìm logic chẩn đoán cho triệu chứng 'lỗi sạc AC'")
    
    tool_logger.log_tool_call(
        tool_name="get_diagnostic_logic",
        arguments={
            "symptom": "lỗi sạc AC",
            "model": "VF8 Plus",
            "firmware": "v1.2.1"
        },
        iteration=2
    )
    
    tool_logger.log_tool_result(
        tool_name="get_diagnostic_logic",
        result=[
            {
                "code": "P0101",
                "description": "Mass Airflow (MAF) Sensor Range/Performance",
                "symptoms": ["Charging error", "AC malfunction"]
            }
        ],
        success=True
    )
    
    tool_logger.log_iteration_end(2, "Tìm thấy 1 mã lỗi khả thi")
    
    # Demo 7: Vòng lặp 3 - Với lỗi
    tool_logger.log_iteration_start(3)
    
    tool_logger.log_ai_thinking("Tôi cần tìm lịch sử sửa chữa liên quan")
    
    tool_logger.log_tool_call(
        tool_name="search_repair_history",
        arguments={
            "symptom": "lỗi sạc AC",
            "model": "VF8 Plus"
        },
        iteration=3
    )
    
    # Simulate error
    try:
        raise ValueError("Lịch sử sửa chữa không tìm thấy cho mã lỗi này")
    except ValueError as e:
        tool_logger.log_tool_error("search_repair_history", e)
    
    tool_logger.log_iteration_end(3, "Không tìm thấy lịch sử sửa chữa")
    
    # Demo 8: Kết quả cuối cùng
    final_result = """
    KẾT QUẢ CHẨN ĐOÁN:
    
    🔍 MÃ LỖI: P0101
    📝 MÔ TẢ: Lỗi cảm biến luồng khí
    ⚠️ TRIỆU CHỨNG: Lỗi sạc AC
    
    💡 KHUYÊN CẢO:
    - Kiểm tra cảm biến MAF
    - Kiểm tra kết nối điện của cảm biến
    - Xóa mã lỗi và kiểm tra lại
    """
    
    tool_logger.log_final_result(final_result)
    
    # Demo 9: Lưu logs
    print("\n" + "="*70)
    print("💾 Lưu logs vào file...")
    print("="*70)
    tool_logger.save_logs("demo_logs.txt")
    
    print("\n✅ Demo hoàn thành!")
    print("📄 Xem file 'demo_logs.txt' để xem toàn bộ logs")

if __name__ == "__main__":
    demo_logging()
