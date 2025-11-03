#!/usr/bin/env python3
"""Quick test of a single query"""
import requests
import json

# Ask a question
print("=" * 70)
print("TESTING: Asking Krishna's teachings about duty")
print("=" * 70)

response = requests.post(
    "http://localhost:8000/ask",
    json={"question": "What does Krishna teach Arjuna about duty?", "max_context": 3}
)

if response.status_code == 200:
    data = response.json()

    print(f"\n✅ Question: {data['question']}")
    print(f"\n📝 Answer:\n{data['answer']}")
    print(f"\n🔍 Context Chunks Used: {len(data['context_chunks'])}")
    print(f"\n💾 Saved to:")
    print(f"   - Conversation ID: {data['conversation_id']}")
    print(f"   - Message ID: {data['message_id']}")

    print("\n" + "=" * 70)
    print("RETRIEVING: Full conversation history")
    print("=" * 70)

    # Get the conversation
    conv_response = requests.get(f"http://localhost:8000/conversations/{data['conversation_id']}")
    if conv_response.status_code == 200:
        conv = conv_response.json()
        print(f"\n📚 Conversation: {conv['title']}")
        print(f"   Created: {conv['created_at']}")
        print(f"   Messages: {len(conv['messages'])}")

        for i, msg in enumerate(conv['messages'], 1):
            print(f"\n   Message {i}:")
            print(f"   Q: {msg['question']}")
            print(f"   A: {msg['answer'][:100]}...")

    print("\n" + "=" * 70)
    print("ALL CONVERSATIONS")
    print("=" * 70)

    # Get all conversations
    all_convs = requests.get("http://localhost:8000/conversations")
    if all_convs.status_code == 200:
        conversations = all_convs.json()
        print(f"\n📊 Total Conversations: {len(conversations)}\n")
        for conv in conversations:
            print(f"   ID {conv['id']}: {conv['title'][:60]} ({len(conv['messages'])} messages)")

    print("\n" + "=" * 70)

else:
    print(f"❌ Error: {response.status_code}")
    print(response.json())
