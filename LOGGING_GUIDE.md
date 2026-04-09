# 📋 Hướng dẫn sử dụng Logging Chi Tiết Tool Calls

## 🎯 Tính năng

Module `logger.py` đã được tích hợp vào hệ thống để **hiển thị chi tiết từng bước thực thi**:

### ✅ Những gì được hiển thị:

1. **Khi gọi tool:**
   - ⚙️ Tên tool được gọi
   - 📥 Các parameters/arguments truyền vào
   - 🕐 Timestamp của lệnh gọi
   - 📍 Số vòng lặp hiện tại

2. **Kết quả trả về:**
   - ✅ Tool thực thi thành công hay lỗi
   - 📤 Dữ liệu trả về (được format JSON rõ ràng)
   - 📊 Cắt ngắn dữ liệu quá dài (>200 ký tự)

3. **Suy nghĩ của AI:**
   - 🤖 AI reasoning khi quyết định gọi tool nào

4. **Quản lý vòng lặp:**
   - 🔄 Bắt đầu vòng lặp chẩn đoán
   - ✔️ Kết thúc vòng lặp
   - 🎯 Kết quả cuối cùng

5. **Xử lý lỗi:**
   - ❌ Chi tiết lỗi nếu tool gặp sự cố

---

## 📊 Ví dụ Output

```
============================================================
[14:25:37] 🔄 VÒNG LẶP CHẨN ĐOÁN 1
============================================================

[14:25:37] 🤖 AI REASONING:
├─ Tôi cần xác minh thông tin xe trước tiên...
│

============================================================
[14:25:38] ⚙️  BƯỚC 1: GỌI TOOL
├─ Tên tool: verify_vehicle_info
├─ Parameters:
│  ├─ model: VF8 Plus
│  ├─ model_year: 2023
│  ├─ firmware: v1.2.1
│

[14:25:38] ✅ THÀNH CÔNG: KẾT QUẢ TỪ verify_vehicle_info
├─ Kết quả:
│  {
│    "status": "valid",
│    "data": {
│      "model": "VF8 Plus",
│      "year": 2023,
│      "firmware": "v1.2.1"
│    }
│  }
│

[14:25:38] ✔️  Vòng lặp 1 hoàn thành: Gọi tool thành công
============================================================
```

---

## 🚀 Cách sử dụng

### 1. Chạy chương trình normalmente:

```bash
python agent.py
```

### 2. Các lệnh đặc biệt:

- `save`: Lưu tất cả logs vào file
- `exit` hoặc `quit`: Thoát (tự động lưu logs)

### 3. Logs tự động lưu:

- Khi thoát chương trình, logs sẽ được lưu vào file `diagnostic_logs_YYYYMMDD_HHMMSS.txt`

---

## 📁 File logs

**Định dạng tên file:**

```
diagnostic_logs_20240409_142537.txt
```

**Nội dung:**

- Tất cả logs từ phiên làm việc
- Có thể xem lại sau để debug

---

## 🔍 Các trường hợp logging

### Logging Tool Call:

```python
tool_logger.log_tool_call(
    tool_name="search_flights",      # Tên tool
    arguments={"from": "HAN", "to": "SGN"},  # Arguments
    iteration=1                      # Vòng lặp thứ mấy
)
```

### Logging Result:

```python
tool_logger.log_tool_result(
    tool_name="search_flights",
    result={"flights": [...]},
    success=True
)
```

### Logging Error:

```python
tool_logger.log_tool_error(
    tool_name="search_flights",
    error=Exception("Connection timeout")
)
```

---

## 💡 Lợi ích

| Lợi ích                | Giải thích                                           |
| ---------------------- | ---------------------------------------------------- |
| **Debug dễ dàng**      | Xem chính xác tool nào được gọi, với input gì        |
| **Theo dõi quy trình** | Biết được AI đang ở bước nào của quá trình chẩn đoán |
| **Kiểm tra kết quả**   | Xem dữ liệu tool trả về có đúng không                |
| **Lưu lại lịch sử**    | Có thể xem lại những bước đã thực hiện               |
| **Tìm lỗi nhanh**      | Nếu có lỗi, biết ngay tool nào gây ra                |

---

## 🛠️ Tùy chỉnh logging

Bạn có thể sửa file `logger.py` để:

- Thay đổi format output
- Thêm thêm thông tin ghi log
- Thay đổi độ dài tối đa của dữ liệu hiển thị

**Ví dụ:** Để thay đổi độ dài từ 200 ký tự thành 500:

```python
def _format_value(self, value: Any, max_len: int = 500) -> str:  # Thay 200 thành 500
    ...
```

---

## 📝 Ghi chú

- Logs được hiển thị **realtime** trong console (terminal)
- Logs cũng được **lưu vào file** khi thoát
- Mỗi session chẩn đoán sẽ có log riêng
- Format dữ liệu JSON được **indent 2 spaces** để dễ đọc

---

**Tác giả:** VinFast Service Copilot  
**Ngày cập nhật:** 2024-04-09  
**Phiên bản:** 1.0
