# 🚀 Quick Start: Thử Logging Chi Tiết

## 1️⃣ Xem demo ngay:

```bash
python demo_logging.py
```

**Output sẽ hiển thị:**

- ✅ Gọi tool `verify_vehicle_info`
- ✅ Gọi tool `get_diagnostic_logic`
- ✅ Gọi tool `search_repair_history` (với lỗi)
- ✅ Kết quả cuối cùng
- ✅ File logs được lưu

---

## 2️⃣ Chạy agent thực tế:

```bash
python agent.py
```

**Nhập triệu chứng:**

```
KTV: VF8 2023 v1.2.1 lỗi sạc AC
```

**Bạn sẽ thấy:**

```
============================================================
[14:25:37] 🔄 VÒNG LẶP CHẨN ĐOÁN 1
============================================================

[14:25:37] 🤖 AI REASONING:
├─ Xác minh thông tin xe trước...
│

[14:25:38] ⚙️  BƯỚC 1: GỌI TOOL
├─ Tên tool: verify_vehicle_info
├─ Parameters:
│  ├─ model: VF8
│  ├─ model_year: 2023
│  ├─ firmware: v1.2.1
│

[14:25:38] ✅ THÀNH CÔNG: KẾT QUẢ TỪ verify_vehicle_info
├─ Kết quả:
│  {...chi tiết kết quả...}
│
```

---

## 3️⃣ Lệnh đặc biệt trong agent:

```
KTV: save          → Lưu logs vào file ngay
KTV: exit          → Thoát (tự động lưu logs)
```

---

## 📊 Các file được tạo:

| File                    | Mô tả                             |
| ----------------------- | --------------------------------- |
| `logger.py`             | Module logging (ToolLogger class) |
| `agent.py`              | Cập nhật để sử dụng logger        |
| `demo_logging.py`       | Script demo                       |
| `LOGGING_GUIDE.md`      | Hướng dẫn chi tiết                |
| `CHANGES_SUMMARY.md`    | Tóm tắt thay đổi                  |
| `demo_logs.txt`         | File logs từ demo                 |
| `diagnostic_logs_*.txt` | File logs từ agent (tự động)      |

---

## ✨ Tính năng nổi bật:

🎯 **Mỗi tool call được log chi tiết:**

- **Tên tool** - Cái gì được gọi
- **Parameters** - Với input nào
- **Result** - Trả về gì
- **Status** - Thành công hay lỗi
- **Timestamp** - Khi nào gọi
- **Vòng lặp** - Bước thứ mấy

---

## 💡 Ví dụ log chi tiết:

```
[14:25:38] ⚙️  BƯỚC 1: GỌI TOOL
├─ Tên tool: get_diagnostic_logic
├─ Parameters:
│  ├─ symptom: lỗi sạc AC
│  ├─ model: VF8 Plus
│  ├─ firmware: v1.2.1
│

[14:25:39] ✅ THÀNH CÔNG: KẾT QUẢ TỪ get_diagnostic_logic
├─ Kết quả:
│  [
│    {
│      "code": "P0101",
│      "description": "MAF Sensor Error",
│      "symptoms": ["Charging error"]
│    }
│  ]
│
```

---

**Enjoy! 🎉**
