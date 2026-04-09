# 🚀 Quick Test: Conversation Memory

## 1️⃣ Test Demo Memory:

```bash
python demo_memory.py
```

**Sẽ thấy:**

- ✅ Update context từ user input
- ✅ Diagnostic context management
- ✅ Tool call simulation
- ✅ Save/load memory
- ✅ Enhanced system prompt

---

## 2️⃣ Test Real Conversation:

### **Start Agent:**

```bash
python agent.py
```

### **Test Scenario - VF8 Charging Issue:**

```
KTV: VF8 2023 v1.2.1 không sạc được
```

_(AI sẽ đoán P1A12 và lưu context)_

```
KTV: context
```

_(Xem context hiện tại - sẽ thấy vehicle info, symptoms)_

```
KTV: Đã kiểm tra, không phải firmware, pin có vấn đề
```

_(AI sẽ loại bỏ firmware hypothesis, chuyển sang battery issues)_

```
KTV: context
```

_(Xem context - sẽ thấy rejected hypotheses, confirmed issues)_

```
KTV: Vậy giờ nên kiểm tra gì tiếp theo?
```

_(AI sẽ đề xuất kiểm tra pin dựa trên context)_

---

## 3️⃣ Test Memory Persistence:

### **Save Memory:**

```
KTV: memory
```

_→ Lưu file `conversation_memory_YYYYMMDD_HHMMSS.json`_

### **Load Memory:**

```
KTV: load
```

_→ Chọn file và load context cũ_

### **Clear Memory:**

```
KTV: clear
```

_→ Reset về trạng thái ban đầu_

---

## 4️⃣ Expected Behavior:

### **BEFORE (Stateless):**

```
Prompt 1: VF8 2023 không sạc được
AI: Có thể là P1A12

Prompt 2: Không phải firmware
AI: (Quên P1A12) Có thể là P0A80 hoặc P1A12 lại

Prompt 3: Vậy kiểm tra gì?
AI: (Không biết context) Kiểm tra ngẫu nhiên...
```

### **AFTER (Stateful):**

```
Prompt 1: VF8 2023 không sạc được
AI: Có thể là P1A12 (lưu vào memory)

Prompt 2: Không phải firmware
AI: Hiểu, loại bỏ firmware. Chuyển sang P0A80 (update memory)

Prompt 3: Vậy kiểm tra gì?
AI: Dựa trên context, kiểm tra pin (sử dụng memory)
```

---

## 5️⃣ Files Created:

| File                         | Purpose                         |
| ---------------------------- | ------------------------------- |
| `memory.py`                  | Core memory management classes  |
| `agent.py`                   | Updated with memory integration |
| `demo_memory.py`             | Demo script                     |
| `MEMORY_GUIDE.md`            | Detailed documentation          |
| `conversation_memory_*.json` | Saved memory files              |
| `demo_memory.json`           | Demo memory file                |

---

## 🎯 Key Features:

✅ **Context Awareness** - AI nhớ vehicle info, symptoms, previous diagnoses
✅ **Feedback Learning** - AI học từ user feedback để điều chỉnh
✅ **Logical Flow** - Diagnosis tiến triển có logic thay vì random
✅ **Session Persistence** - Có thể save/load conversation state
✅ **Smart Extraction** - Tự động parse user input thành structured data

---

## 💡 Pro Tips:

- **Use `context`** thường xuyên để xem AI đang "nhớ" gì
- **Save memory** trước khi exit để preserve conversation
- **Load memory** để continue từ session trước
- **Clear memory** khi muốn start fresh

---

**🎉 AI giờ đã có trí nhớ và khả năng học hỏi!**
