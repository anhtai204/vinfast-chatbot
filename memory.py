"""Module quản lý memory và context cho conversation liên tục"""

from typing import Dict, List, Any, Optional
from datetime import datetime
import json


class DiagnosticContext:
    """Lưu trữ context chẩn đoán xe"""

    def __init__(self):
        self.vehicle_info = {}  # model, year, firmware
        self.current_symptoms = []  # Danh sách triệu chứng
        self.diagnosed_codes = []  # Mã lỗi đã đoán
        self.checked_items = []  # Những thứ đã kiểm tra
        self.user_feedback = []  # Feedback từ user
        self.confirmed_issues = []  # Vấn đề đã xác nhận
        self.rejected_hypotheses = []  # Giả thuyết đã loại bỏ

    def update_vehicle_info(self, model: str, year: int, firmware: str):
        """Cập nhật thông tin xe"""
        self.vehicle_info = {
            "model": model,
            "year": year,
            "firmware": firmware,
            "updated_at": datetime.now().isoformat()
        }

    def add_symptom(self, symptom: str):
        """Thêm triệu chứng mới"""
        if symptom not in self.current_symptoms:
            self.current_symptoms.append(symptom)

    def add_diagnosed_code(self, code: str, confidence: float = 0.0):
        """Thêm mã lỗi đã đoán"""
        if not any(c["code"] == code for c in self.diagnosed_codes):
            self.diagnosed_codes.append({
                "code": code,
                "confidence": confidence,
                "diagnosed_at": datetime.now().isoformat()
            })

    def add_checked_item(self, item: str, result: str = "unknown"):
        """Thêm item đã kiểm tra"""
        if not any(c["item"] == item for c in self.checked_items):
            self.checked_items.append({
                "item": item,
                "result": result,
                "checked_at": datetime.now().isoformat()
            })

    def add_user_feedback(self, feedback: str, related_to: str = None):
        """Thêm feedback từ user"""
        self.user_feedback.append({
            "feedback": feedback,
            "related_to": related_to,
            "timestamp": datetime.now().isoformat()
        })

    def confirm_issue(self, issue: str):
        """Xác nhận vấn đề"""
        if issue not in self.confirmed_issues:
            self.confirmed_issues.append(issue)

    def reject_hypothesis(self, hypothesis: str, reason: str = None):
        """Loại bỏ giả thuyết"""
        if not any(h["hypothesis"] == hypothesis for h in self.rejected_hypotheses):
            self.rejected_hypotheses.append({
                "hypothesis": hypothesis,
                "reason": reason,
                "rejected_at": datetime.now().isoformat()
            })

    def get_context_summary(self) -> str:
        """Tạo summary context để đưa vào prompt"""
        summary_parts = []

        # Thông tin xe
        if self.vehicle_info:
            summary_parts.append(f"XE: {self.vehicle_info['model']} {self.vehicle_info['year']} firmware {self.vehicle_info['firmware']}")

        # Triệu chứng
        if self.current_symptoms:
            summary_parts.append(f"TRIỆU CHỨNG: {', '.join(self.current_symptoms)}")

        # Mã lỗi đã đoán
        if self.diagnosed_codes:
            codes = [f"{c['code']} ({c['confidence']*100:.0f}%)" for c in self.diagnosed_codes]
            summary_parts.append(f"MÃ LỖI ĐÃ ĐOÁN: {', '.join(codes)}")

        # Đã kiểm tra
        if self.checked_items:
            checked = [f"{c['item']} ({c['result']})" for c in self.checked_items]
            summary_parts.append(f"ĐÃ KIỂM TRA: {', '.join(checked)}")

        # Feedback từ user
        if self.user_feedback:
            feedback = [f["feedback"] for f in self.user_feedback[-3:]]  # 3 feedback gần nhất
            summary_parts.append(f"FEEDBACK USER: {'; '.join(feedback)}")

        # Vấn đề đã xác nhận
        if self.confirmed_issues:
            summary_parts.append(f"ĐÃ XÁC NHẬN: {', '.join(self.confirmed_issues)}")

        # Giả thuyết đã loại bỏ
        if self.rejected_hypotheses:
            rejected = [f"{h['hypothesis']} ({h['reason'] or 'không rõ'})" for h in self.rejected_hypotheses[-2:]]
            summary_parts.append(f"ĐÃ LOẠI BỎ: {', '.join(rejected)}")

        if summary_parts:
            return "\n".join([f"• {part}" for part in summary_parts])
        return "Chưa có thông tin chẩn đoán."

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dict for serialization"""
        return {
            "vehicle_info": self.vehicle_info,
            "current_symptoms": self.current_symptoms,
            "diagnosed_codes": self.diagnosed_codes,
            "checked_items": self.checked_items,
            "user_feedback": self.user_feedback,
            "confirmed_issues": self.confirmed_issues,
            "rejected_hypotheses": self.rejected_hypotheses
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'DiagnosticContext':
        """Create from dict"""
        ctx = cls()
        ctx.vehicle_info = data.get("vehicle_info", {})
        ctx.current_symptoms = data.get("current_symptoms", [])
        ctx.diagnosed_codes = data.get("diagnosed_codes", [])
        ctx.checked_items = data.get("checked_items", [])
        ctx.user_feedback = data.get("user_feedback", [])
        ctx.confirmed_issues = data.get("confirmed_issues", [])
        ctx.rejected_hypotheses = data.get("rejected_hypotheses", [])
        return ctx


class ConversationMemory:
    """Quản lý memory của toàn bộ conversation"""

    def __init__(self):
        self.conversation_history: List[Dict[str, Any]] = []
        self.diagnostic_context = DiagnosticContext()
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")

    def add_message(self, role: str, content: str, message_type: str = "text"):
        """Thêm message vào history"""
        message = {
            "role": role,  # "user", "assistant", "system"
            "content": content,
            "type": message_type,  # "text", "tool_call", "tool_result"
            "timestamp": datetime.now().isoformat(),
            "sequence": len(self.conversation_history)
        }
        self.conversation_history.append(message)

    def add_tool_call(self, tool_name: str, arguments: Dict[str, Any]):
        """Thêm tool call vào history"""
        self.add_message("assistant", f"Called tool: {tool_name}", "tool_call")
        # Lưu arguments riêng
        self.conversation_history[-1]["tool_name"] = tool_name
        self.conversation_history[-1]["arguments"] = arguments

    def add_tool_result(self, tool_name: str, result: Any, success: bool = True):
        """Thêm tool result vào history"""
        status = "success" if success else "error"
        self.add_message("system", f"Tool result: {tool_name} ({status})", "tool_result")
        self.conversation_history[-1]["tool_name"] = tool_name
        self.conversation_history[-1]["result"] = result
        self.conversation_history[-1]["success"] = success

    def get_recent_messages(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Lấy messages gần nhất"""
        return self.conversation_history[-limit:] if len(self.conversation_history) > limit else self.conversation_history

    def get_context_for_prompt(self) -> str:
        """Tạo context để đưa vào system prompt"""
        context_parts = []

        # Diagnostic context summary
        diag_summary = self.diagnostic_context.get_context_summary()
        if diag_summary != "Chưa có thông tin chẩn đoán.":
            context_parts.append("CONTEXT CHẨN ĐOÁN HIỆN TẠI:")
            context_parts.append(diag_summary)

        # Recent conversation
        recent = self.get_recent_messages(5)
        if recent:
            context_parts.append("\nLỊCH SỬ HỘI THOẠI GẦN NHẤT:")
            for msg in recent[-3:]:  # 3 messages gần nhất
                role_display = {
                    "user": "👤 KTV",
                    "assistant": "🤖 AI",
                    "system": "⚙️ SYSTEM"
                }.get(msg["role"], msg["role"])

                content_preview = msg["content"][:100] + "..." if len(msg["content"]) > 100 else msg["content"]
                context_parts.append(f"• {role_display}: {content_preview}")

        return "\n\n".join(context_parts) if context_parts else ""

    def update_from_user_input(self, user_input: str):
        """Phân tích user input để update context"""
        input_lower = user_input.lower()

        # Detect vehicle info
        # Pattern: VF8 2023 v1.2.1
        import re
        vehicle_pattern = r'(vf\d+)\s+(\d{4})\s+(v\d+\.\d+\.\d+)'
        match = re.search(vehicle_pattern, input_lower)
        if match:
            model, year, firmware = match.groups()
            self.diagnostic_context.update_vehicle_info(model.upper(), int(year), firmware)

        # Detect symptoms
        symptom_keywords = ["không sạc", "lỗi sạc", "pin yếu", "ac error", "charging error"]
        for keyword in symptom_keywords:
            if keyword in input_lower:
                self.diagnostic_context.add_symptom(keyword)

        # Detect user feedback about checking
        if "đã kiểm tra" in input_lower or "kiểm tra xong" in input_lower:
            # Extract what was checked
            check_patterns = [
                r"đã kiểm tra\s+(.+?)(?:\s*,|\s*và|\s*nhưng|\s*$)",
                r"kiểm tra\s+(.+?)(?:\s*,|\s*và|\s*nhưng|\s*$)"
            ]
            for pattern in check_patterns:
                matches = re.findall(pattern, input_lower)
                for match in matches:
                    self.diagnostic_context.add_checked_item(match.strip())

        # Detect confirmation/rejection
        if "không phải" in input_lower or "không đúng" in input_lower:
            # Try to extract what was rejected
            rejection_patterns = [
                r"không phải\s+(.+?)(?:\s*,|\s*và|\s*$)",
                r"không\s+(.+?)(?:\s*,|\s*và|\s*$)"
            ]
            for pattern in rejection_patterns:
                matches = re.findall(pattern, input_lower)
                for match in matches:
                    self.diagnostic_context.reject_hypothesis(match.strip(), "user feedback")

        if "có vấn đề" in input_lower or "bị lỗi" in input_lower:
            # Try to extract confirmed issue
            confirm_patterns = [
                r"(.+?)\s+có vấn đề",
                r"(.+?)\s+bị lỗi"
            ]
            for pattern in confirm_patterns:
                matches = re.findall(pattern, input_lower)
                for match in matches:
                    self.diagnostic_context.confirm_issue(match.strip())

    def save_to_file(self, filepath: str = None):
        """Lưu memory vào file"""
        if not filepath:
            filepath = f"conversation_memory_{self.session_id}.json"

        data = {
            "session_id": self.session_id,
            "conversation_history": self.conversation_history,
            "diagnostic_context": self.diagnostic_context.to_dict(),
            "saved_at": datetime.now().isoformat()
        }

        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

        return filepath

    @classmethod
    def load_from_file(cls, filepath: str) -> 'ConversationMemory':
        """Load memory từ file"""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)

            memory = cls()
            memory.session_id = data.get("session_id", memory.session_id)
            memory.conversation_history = data.get("conversation_history", [])
            memory.diagnostic_context = DiagnosticContext.from_dict(data.get("diagnostic_context", {}))

            return memory
        except FileNotFoundError:
            return cls()


# Global memory instance
conversation_memory = ConversationMemory()
