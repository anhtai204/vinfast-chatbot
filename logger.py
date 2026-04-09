"""Module logging chi tiết cho tool calls"""
import json
from datetime import datetime
from typing import Any, Dict


class ToolLogger:
    """Logger để hiển thị chi tiết các lệnh gọi tool"""
    
    def __init__(self):
        self.logs = []
    
    def _format_value(self, value: Any, max_len: int = 200) -> str:
        """Format giá trị để hiển thị"""
        if isinstance(value, (dict, list)):
            text = json.dumps(value, ensure_ascii=False, indent=2)
        else:
            text = str(value)
        
        if len(text) > max_len:
            return text[:max_len] + "...[cắt ngắn]"
        return text
    
    def log_tool_call(self, tool_name: str, arguments: Dict[str, Any], iteration: int):
        """Log khi bắt đầu gọi tool"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] ⚙️  BƯỚC {iteration}: GỌI TOOL\n"
        log_entry += f"├─ Tên tool: {tool_name}\n"
        log_entry += f"├─ Parameters:\n"
        
        for key, value in arguments.items():
            formatted_value = self._format_value(value)
            log_entry += f"│  ├─ {key}: {formatted_value}\n"
        
        log_entry += "│"
        print(log_entry)
        self.logs.append(log_entry)
        return log_entry
    
    def log_tool_result(self, tool_name: str, result: Any, success: bool = True):
        """Log kết quả từ tool"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        status = "✅ THÀNH CÔNG" if success else "❌ LỖI"
        
        log_entry = f"\n[{timestamp}] {status}: KẾT QUẢ TỪ {tool_name}\n"
        formatted_result = self._format_value(result)
        log_entry += f"├─ Kết quả:\n"
        
        # Format kết quả theo dòng
        for line in formatted_result.split('\n'):
            log_entry += f"│  {line}\n"
        
        log_entry += "│"
        print(log_entry)
        self.logs.append(log_entry)
        return log_entry
    
    def log_tool_error(self, tool_name: str, error: Exception):
        """Log lỗi từ tool"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_entry = f"\n[{timestamp}] ❌ LỖI: {tool_name}\n"
        log_entry += f"├─ Loại lỗi: {type(error).__name__}\n"
        log_entry += f"├─ Chi tiết: {str(error)}\n"
        log_entry += "│"
        
        print(log_entry)
        self.logs.append(log_entry)
        return log_entry
    
    def log_iteration_start(self, iteration: int):
        """Log bắt đầu một vòng lặp"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_entry = f"\n\n{'='*60}\n"
        log_entry += f"[{timestamp}] 🔄 VÒNG LẶP CHẨN ĐOÁN {iteration}\n"
        log_entry += f"{'='*60}\n"
        
        print(log_entry)
        self.logs.append(log_entry)
        return log_entry
    
    def log_iteration_end(self, iteration: int, status: str):
        """Log kết thúc một vòng lặp"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] ✔️  Vòng lặp {iteration} hoàn thành: {status}\n"
        log_entry += f"{'='*60}\n"
        
        print(log_entry)
        self.logs.append(log_entry)
        return log_entry
    
    def log_ai_thinking(self, thinking_text: str):
        """Log suy nghĩ của AI"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] 🤖 AI REASONING:\n"
        
        # Cắt ngắn nếu quá dài
        if len(thinking_text) > 500:
            log_entry += f"├─ {thinking_text[:500]}...\n"
        else:
            log_entry += f"├─ {thinking_text}\n"
        
        log_entry += "│"
        print(log_entry)
        self.logs.append(log_entry)
        return log_entry
    
    def log_final_result(self, final_text: str):
        """Log kết quả cuối cùng"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_entry = f"\n\n{'*'*60}\n"
        log_entry += f"[{timestamp}] 🎯 KẾT QUẢ CUỐI CÙNG\n"
        log_entry += f"{'*'*60}\n"
        log_entry += f"{final_text}\n"
        log_entry += f"{'*'*60}\n"
        
        print(log_entry)
        self.logs.append(log_entry)
        return log_entry
    
    def get_all_logs(self) -> str:
        """Lấy toàn bộ logs"""
        return "\n".join(self.logs)
    
    def save_logs(self, filepath: str):
        """Lưu logs vào file"""
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(self.get_all_logs())
        print(f"\n📄 Logs đã được lưu vào: {filepath}")


# Global logger instance
tool_logger = ToolLogger()
