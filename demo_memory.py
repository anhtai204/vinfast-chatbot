#!/usr/bin/env python3
"""Demo conversation memory để test khả năng ghi nhớ"""

from memory import conversation_memory, DiagnosticContext
import json

def demo_memory_functionality():
    """Demo các tính năng memory"""

    print("\n" + "="*70)
    print("🎬 DEMO: CONVERSATION MEMORY - KHẢ NĂNG GHI NHỚ")
    print("="*70)

    # Demo 1: Update từ user input
    print("\n1️⃣ UPDATE MEMORY TỪ USER INPUT")
    print("-" * 40)

    user_inputs = [
        "VF8 2023 v1.2.1 không sạc được",
        "Đã kiểm tra, không phải firmware, pin có vấn đề",
        "Vậy giờ nên kiểm tra gì tiếp theo?"
    ]

    for i, user_input in enumerate(user_inputs, 1):
        print(f"\nPrompt {i}: '{user_input}'")
        conversation_memory.update_from_user_input(user_input)
        conversation_memory.add_message("user", user_input, "text")

        context = conversation_memory.get_context_for_prompt()
        if context:
            print("Context sau update:")
            for line in context.split('\n'):
                if line.strip():
                    print(f"  {line}")

    # Demo 2: Diagnostic context management
    print("\n\n2️⃣ DIAGNOSTIC CONTEXT MANAGEMENT")
    print("-" * 40)

    # Thêm diagnosed codes
    conversation_memory.diagnostic_context.add_diagnosed_code("P1A12", 0.9)
    conversation_memory.diagnostic_context.add_diagnosed_code("P0A80", 0.7)

    # Thêm checked items
    conversation_memory.diagnostic_context.add_checked_item("firmware_check", "passed")
    conversation_memory.diagnostic_context.add_checked_item("battery_voltage", "12.1V")

    # Thêm user feedback
    conversation_memory.diagnostic_context.add_user_feedback("Không phải firmware, pin có vấn đề")

    # Reject hypothesis
    conversation_memory.diagnostic_context.reject_hypothesis("Firmware issue", "user confirmed not firmware")

    print("Context summary:")
    summary = conversation_memory.diagnostic_context.get_context_summary()
    print(summary)

    # Demo 3: Tool call simulation
    print("\n\n3️⃣ TOOL CALL SIMULATION")
    print("-" * 40)

    # Simulate tool calls
    conversation_memory.add_tool_call("get_diagnostic_logic", {
        "symptom": "charging error",
        "model": "VF8",
        "firmware": "v1.2.1"
    })

    conversation_memory.add_tool_result("get_diagnostic_logic", [
        {"code": "P0A80", "description": "Battery issue", "symptoms": ["charging error"]}
    ], success=True)

    print("Recent conversation history:")
    recent = conversation_memory.get_recent_messages(5)
    for msg in recent:
        role = msg["role"]
        content = msg["content"][:80] + "..." if len(msg["content"]) > 80 else msg["content"]
        print(f"  {role}: {content}")

    # Demo 4: Save and load
    print("\n\n4️⃣ SAVE & LOAD MEMORY")
    print("-" * 40)

    # Save
    memory_file = conversation_memory.save_to_file("demo_memory.json")
    print(f"✅ Saved memory to: {memory_file}")

    # Create new instance and load
    from memory import ConversationMemory
    new_memory = ConversationMemory.load_from_file("demo_memory.json")
    print("✅ Loaded memory successfully")

    # Compare
    print("Original context:")
    print(conversation_memory.get_context_for_prompt())
    print("\nLoaded context:")
    print(new_memory.get_context_for_prompt())

    # Demo 5: Enhanced system prompt
    print("\n\n5️⃣ ENHANCED SYSTEM PROMPT WITH CONTEXT")
    print("-" * 40)

    system_prompt = "Bạn là VinFast Service Copilot."
    context_info = conversation_memory.get_context_for_prompt()
    if context_info:
        enhanced_prompt = system_prompt + "\n\nCONTEXT TỪ PHIÊN LÀM VIỆC TRƯỚC:\n" + context_info
        print("Enhanced system prompt:")
        print(enhanced_prompt[:300] + "..." if len(enhanced_prompt) > 300 else enhanced_prompt)

    print("\n" + "="*70)
    print("✅ DEMO HOÀN THÀNH!")
    print("🎯 Giờ AI sẽ ghi nhớ context giữa các prompt!")
    print("="*70)

if __name__ == "__main__":
    demo_memory_functionality()
