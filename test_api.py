#!/usr/bin/env python3
"""
Test script for GitaGPT API with database persistence
"""
import requests
import json

BASE_URL = "http://localhost:8000"

def test_health():
    """Test health check endpoint"""
    print("🔍 Testing health check...")
    response = requests.get(f"{BASE_URL}/")
    print(f"   Status: {response.status_code}")
    print(f"   Response: {response.json()}\n")
    return response.status_code == 200

def test_ask_question(question, conversation_id=None):
    """Test asking a question"""
    print(f"🔍 Testing /ask endpoint with question: '{question}'...")
    payload = {"question": question}
    if conversation_id:
        payload["conversation_id"] = conversation_id

    try:
        response = requests.post(f"{BASE_URL}/ask", json=payload)
        print(f"   Status: {response.status_code}")

        if response.status_code == 200:
            data = response.json()
            print(f"   Conversation ID: {data.get('conversation_id')}")
            print(f"   Message ID: {data.get('message_id')}")
            print(f"   Answer preview: {data.get('answer', 'N/A')[:100]}...")
            print(f"   Context chunks: {len(data.get('context_chunks', []))} chunks\n")
            return data.get('conversation_id'), True
        else:
            print(f"   Error: {response.json()}\n")
            return None, False
    except Exception as e:
        print(f"   Exception: {str(e)}\n")
        return None, False

def test_get_conversations():
    """Test getting all conversations"""
    print("🔍 Testing /conversations endpoint...")
    response = requests.get(f"{BASE_URL}/conversations")
    print(f"   Status: {response.status_code}")

    if response.status_code == 200:
        conversations = response.json()
        print(f"   Total conversations: {len(conversations)}")
        for conv in conversations:
            print(f"      - ID: {conv['id']}, Title: {conv.get('title', 'N/A')[:50]}, Messages: {len(conv.get('messages', []))}")
        print()
        return conversations
    else:
        print(f"   Error: {response.json()}\n")
        return []

def test_get_conversation(conversation_id):
    """Test getting a specific conversation"""
    print(f"🔍 Testing /conversations/{conversation_id} endpoint...")
    response = requests.get(f"{BASE_URL}/conversations/{conversation_id}")
    print(f"   Status: {response.status_code}")

    if response.status_code == 200:
        data = response.json()
        print(f"   Conversation ID: {data['id']}")
        print(f"   Title: {data.get('title', 'N/A')}")
        print(f"   Messages: {len(data.get('messages', []))}")
        for i, msg in enumerate(data.get('messages', []), 1):
            print(f"      Message {i}: {msg['question'][:50]}...")
        print()
        return True
    else:
        print(f"   Error: {response.json()}\n")
        return False

def main():
    print("=" * 60)
    print("GitaGPT API Test Suite")
    print("=" * 60 + "\n")

    # Test 1: Health check
    if not test_health():
        print("❌ Health check failed. Exiting.")
        return

    # Test 2: Ask first question (creates new conversation)
    conv_id, success = test_ask_question("What is dharma?")
    if not success:
        print("⚠️  Question failed (possibly due to missing OpenAI key)")
        print("   Testing database functionality without LLM...\n")

    # Test 3: Ask follow-up question in same conversation
    if conv_id:
        test_ask_question("Can you explain more?", conversation_id=conv_id)

    # Test 4: Ask new question (creates another conversation)
    test_ask_question("Who is Krishna?")

    # Test 5: Get all conversations
    conversations = test_get_conversations()

    # Test 6: Get specific conversation
    if conversations:
        test_get_conversation(conversations[0]['id'])

    print("=" * 60)
    print("✅ Test suite completed!")
    print("=" * 60)

if __name__ == "__main__":
    main()
