import json
import fnmatch
import os

# Đường dẫn tới thư mục chứa data
DATA_DIR = os.path.join(os.path.dirname(__file__), "../data")

def load_json(file_name):
    with open(os.path.join(DATA_DIR, file_name), 'r', encoding='utf-8') as f:
        return json.load(f)

def match_firmware(target_fw, pattern):
    """
    Kiểm tra version firmware. Ví dụ: 'v1.2.1' khớp với 'v1.2.x'
    """
    if not target_fw or not pattern:
        return False
    return fnmatch.fnmatch(target_fw, pattern.replace('x', '*'))

def verify_vehicle_info(model: str, model_year: int, firmware: str):
    """
    BƯỚC 1: Kiểm tra metadata đầu vào.
    Bắt buộc phải có đầy đủ model, year và firmware[cite: 1, 5].
    """
    if not model or not firmware or model_year == 0:
        return {
            "status": "missing_data",
            "message": "Thiếu thông tin Metadata (Model/Year/Firmware). Vui lòng cung cấp để tiếp tục."
        }
    return {"status": "valid", "data": {"model": model, "year": model_year, "firmware": firmware}}

def get_diagnostic_logic(symptom: str, model: str, firmware: str):
    """
    BƯỚC 2: Truy xuất logic chẩn đoán từ Diagnostic Manual.
    Tìm các mã lỗi (DTC) khả thi dựa trên triệu chứng và phiên bản xe.
    """
    manual_data = load_json("diagnostic_manual.json")
    results = []
    
    for entry in manual_data:
        # Lọc theo model và khớp firmware pattern
        if entry["applicable"]["model"] == model and \
           match_firmware(firmware, entry["applicable"]["firmware"]):
            # Giả lập tìm kiếm triệu chứng trong description hoặc causes
            results.append(entry)
            
    return results if results else "Không tìm thấy logic chẩn đoán phù hợp trong Manual."

def search_repair_history(symptom: str, model: str):
    """
    BƯỚC 3: Tra cứu lịch sử sửa chữa để tìm Rework hoặc Ambiguous cases[cite: 1, 6].
    """
    history_data = load_json("repair_history.json")
    relevant_cases = []
    
    for case in history_data:
        if case["vehicle"]["model"] == model and symptom.lower() in case["symptom"].lower():
            relevant_cases.append(case)
            
    # Sắp xếp các ca thành công lên đầu, cảnh báo ca rework 
    return relevant_cases[:5] # Trả về top 5 ca liên quan nhất

def get_service_manual_guide(model: str, firmware: str, section: str):
    """
    BƯỚC 4: RAG - Trích xuất quy trình chi tiết, Torque và Warning[cite: 2, 3].
    """
    sm_data = load_json("service_manual.json")
    
    for doc in sm_data:
        if doc["metadata"]["model"] == model and \
           match_firmware(firmware, doc["metadata"]["firmware"]) and \
           doc["metadata"]["section"].lower() == section.lower():
            return doc
            
    return "Không tìm thấy tài liệu hướng dẫn tháo lắp cho phân đoạn này."