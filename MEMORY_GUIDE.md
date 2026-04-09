# 🧠 Conversation Memory - Khả năng ghi nhớ giữa các prompt

## 🎯 Vấn đề đã giải quyết

**Trước đây:** Mỗi prompt AI trả lời độc lập, không nhớ context từ prompt trước

```
Prompt 1: VF8 2023 không sạc được → AI đoán P1A12
Prompt 2: Đã kiểm tra, không phải firmware → AI quên P1A12, đoán lại từ đầu
Prompt 3: Vậy giờ nên kiểm tra gì? → AI không biết đã đoán gì, trả lời random
```

**Bây giờ:** AI ghi nhớ toàn bộ conversation và context

```
Prompt 1: VF8 2023 không sạc được → AI đoán P1A12, lưu vào memory
Prompt 2: Đã kiểm tra, không phải firmware → AI loại bỏ firmware, chuyển sang P0A80
Prompt 3: Vậy giờ nên kiểm tra gì? → AI đề xuất kiểm tra pin dựa trên context
```

---

## 📦 Các thành phần Memory

### 1. **DiagnosticContext** - Context chẩn đoán

```python
{
    "vehicle_info": {"model": "VF8", "year": 2023, "firmware": "v1.2.1"},
    "current_symptoms": ["không sạc được", "charging error"],
    "diagnosed_codes": [{"code": "P1A12", "confidence": 0.9}],
    "checked_items": [{"item": "firmware", "result": "passed"}],
    "user_feedback": [{"feedback": "không phải firmware"}],
    "confirmed_issues": ["battery_problem"],
    "rejected_hypotheses": [{"hypothesis": "firmware_issue"}]
}
```

### 2. **ConversationMemory** - Lịch sử hội thoại

```python
{
    "conversation_history": [
        {"role": "user", "content": "VF8 2023 không sạc được"},
        {"role": "assistant", "content": "Có thể là P1A12"},
        {"role": "user", "content": "Đã kiểm tra, không phải firmware"},
        # ... more messages
    ],
    "diagnostic_context": {...},
    "session_id": "20240409_143052"
}
```

---

## 🚀 Cách hoạt động

### **Enhanced System Prompt**

Mỗi prompt AI nhận được context đầy đủ:

```
Bạn là VinFast Service Copilot.

CONTEXT TỪ PHIÊN LÀM VIỆC TRƯỚC:
• XE: VF8 2023 firmware v1.2.1
• TRIỆU CHỨNG: không sạc được, charging error
• MÃ LỖI ĐÃ ĐOÁN: P1A12 (90%)
• ĐÃ KIỂM TRA: firmware (passed)
• FEEDBACK USER: không phải firmware, pin có vấn đề
• ĐÃ LOẠI BỎ: firmware_issue

Hãy sử dụng thông tin này để tiếp tục chẩn đoán một cách logic và nhất quán.
```

### **Smart Context Updates**

- **Từ user input:** Tự động extract vehicle info, symptoms, feedback
- **Từ tool results:** Update diagnosed codes, checked items
- **Từ AI reasoning:** Lưu vào conversation history

---

## 🎮 Cách sử dụng

### **Chạy demo:**

```bash
python demo_memory.py
```

### **Chạy agent với memory:**

```bash
python agent.py
```

**Lệnh đặc biệt:**

```
memory    → Lưu conversation memory
load      → Load memory từ file
context   → Xem context hiện tại
clear     → Xóa memory
save      → Lưu logs
exit      → Thoát (tự động lưu)
```

### **Ví dụ conversation flow:**

```
KTV: VF8 2023 v1.2.1 không sạc được
🤖 AI: Có thể là lỗi P1A12 - kiểm tra firmware...

KTV: Đã kiểm tra, không phải firmware, pin có vấn đề
🤖 AI: Hiểu rồi, loại bỏ firmware. Chuyển sang P0A80 - lỗi pin...

KTV: Vậy giờ nên kiểm tra gì tiếp?
🤖 AI: Dựa trên context, bạn nên kiểm tra:
       - Điện áp pin (P0A80)
       - Hệ thống BMS
       - Kết nối pin
```

---

## 📊 Workflow mới

### **Trước (Stateless):**

```
User Input → AI Process → Tool Calls → Response → Forget Everything
```

### **Sau (Stateful):**

```
User Input → Update Memory → Enhanced AI Process → Tool Calls → Update Memory → Contextual Response → Remember for Next
```

---

## 💾 Persistence

### **Auto-save:**

- Memory tự động lưu khi thoát: `conversation_memory_YYYYMMDD_HHMMSS.json`
- Logs tự động lưu: `diagnostic_logs_YYYYMMDD_HHMMSS.txt`

### **Manual save/load:**

```bash
# Trong agent
KTV: memory    # Lưu memory
KTV: load      # Chọn file để load
```

### **File structure:**

```
conversation_memory_20240409_143052.json
├── session_id
├── conversation_history[]
├── diagnostic_context{}
└── saved_at
```

---

## 🔍 Context Intelligence

### **Smart Extraction:**

- **Vehicle info:** `VF8 2023 v1.2.1` → model, year, firmware
- **Symptoms:** `không sạc được` → charging error
- **Feedback:** `không phải firmware` → reject hypothesis
- **Confirmation:** `pin có vấn đề` → confirm issue

### **Context Summary:**

```
• XE: VF8 2023 firmware v1.2.1
• TRIỆU CHỨNG: không sạc được, charging error
• MÃ LỖI ĐÃ ĐOÁN: P1A12 (90%), P0A80 (70%)
• ĐÃ KIỂM TRA: firmware (passed), battery_voltage (12.1V)
• FEEDBACK USER: không phải firmware, pin có vấn đề
• ĐÃ XÁC NHẬN: battery_problem
• ĐÃ LOẠI BỎ: firmware_issue
```

---

## 🎯 Expected Behavior Now

| Prompt                               | Old Behavior         | New Behavior                   |
| ------------------------------------ | -------------------- | ------------------------------ |
| **Initial:** VF8 2023 không sạc được | Đoán P1A12           | Đoán P1A12 + lưu context       |
| **Feedback:** Không phải firmware    | Quên P1A12, đoán lại | Loại bỏ firmware, chuyển P0A80 |
| **Follow-up:** Vậy giờ kiểm tra gì?  | Trả lời random       | Đề xuất kiểm tra pin           |

---

## 🛠️ Customization

### **Modify context extraction:**

```python
# Trong memory.py - _update_context_from_user_input()
if "your_keyword" in input_lower:
    conversation_memory.diagnostic_context.add_symptom("your_symptom")
```

### **Add new context fields:**

```python
# Trong DiagnosticContext class
self.new_field = []
```

### **Custom context summary:**

```python
# Trong get_context_summary()
summary_parts.append(f"• NEW FIELD: {', '.join(self.new_field)}")
```

---

## 📈 Benefits

| Benefit                       | Description                                        |
| ----------------------------- | -------------------------------------------------- |
| **Consistent Diagnosis**      | AI không quên những gì đã đoán                     |
| **Logical Flow**              | Từ symptom → diagnosis → verification → next steps |
| **User Feedback Integration** | AI học từ feedback để điều chỉnh                   |
| **Session Continuity**        | Có thể tạm dừng và tiếp tục sau                    |
| **Debuggable**                | Logs + memory để trace toàn bộ process             |

---

## 🔧 Technical Details

### **State Management:**

```python
AgentState = TypedDict:
    messages: list
    log: list
    diagnostic_context: dict    # NEW
    conversation_memory: dict   # NEW
```

### **Memory Updates:**

- **User input:** `conversation_memory.update_from_user_input()`
- **Tool calls:** `conversation_memory.add_tool_call()`
- **Tool results:** `conversation_memory.add_tool_result()`
- **AI responses:** `conversation_memory.add_message()`

### **Context Injection:**

- **System prompt enhancement** với context history
- **Tool result processing** để update diagnostic state
- **Conversation persistence** across sessions

---

**🎉 Giờ AI đã có khả năng ghi nhớ và học hỏi từ conversation!**
