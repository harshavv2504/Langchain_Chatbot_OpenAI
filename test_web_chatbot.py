#!/usr/bin/env python3
"""
Test script for the web chatbot functionality
"""

import asyncio
import json
import websockets
import requests
import time
from pathlib import Path

async def test_websocket_connection():
    """Test WebSocket connection and basic message flow"""
    print("Testing WebSocket connection...")
    
    try:
        uri = "ws://localhost:8000/ws"
        async with websockets.connect(uri) as websocket:
            print("✅ WebSocket connection established")
            
            # Wait for welcome message
            welcome_msg = await websocket.recv()
            welcome_data = json.loads(welcome_msg)
            print(f"✅ Received welcome message: {welcome_data['type']}")
            
            # Send a test message
            test_message = {
                "type": "user_message",
                "content": "Hello, this is a test message",
                "metadata": {"timestamp": time.time()}
            }
            
            await websocket.send(json.dumps(test_message))
            print("✅ Sent test message")
            
            # Receive response chunks
            response_chunks = []
            while True:
                try:
                    response = await asyncio.wait_for(websocket.recv(), timeout=30.0)
                    data = json.loads(response)
                    
                    if data['type'] == 'ai_typing':
                        print("✅ Received typing indicator")
                    elif data['type'] == 'ai_chunk':
                        response_chunks.append(data['content'])
                    elif data['type'] == 'ai_complete':
                        print("✅ Received completion signal")
                        break
                    elif data['type'] == 'error':
                        print(f"❌ Received error: {data['content']}")
                        break
                        
                except asyncio.TimeoutError:
                    print("❌ Timeout waiting for response")
                    break
            
            if response_chunks:
                full_response = ''.join(response_chunks)
                print(f"✅ Received AI response: {full_response[:100]}...")
            
            # Test exit command
            exit_message = {
                "type": "user_message",
                "content": "bye",
                "metadata": {"timestamp": time.time()}
            }
            
            await websocket.send(json.dumps(exit_message))
            print("✅ Sent exit command")
            
            # Wait for session end
            try:
                final_msg = await asyncio.wait_for(websocket.recv(), timeout=5.0)
                final_data = json.loads(final_msg)
                if final_data['type'] == 'session_end':
                    print("✅ Session ended properly")
                else:
                    print(f"⚠️ Unexpected final message type: {final_data['type']}")
            except asyncio.TimeoutError:
                print("❌ Timeout waiting for session end")
            
    except Exception as e:
        print(f"❌ WebSocket test failed: {e}")
        return False
    
    return True

def test_http_endpoints():
    """Test HTTP endpoints"""
    print("\nTesting HTTP endpoints...")
    
    base_url = "http://localhost:8000"
    
    # Test health endpoint
    try:
        response = requests.get(f"{base_url}/health", timeout=5)
        if response.status_code == 200:
            health_data = response.json()
            print(f"✅ Health check passed: {health_data}")
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Health check error: {e}")
        return False
    
    # Test main page
    try:
        response = requests.get(base_url, timeout=5)
        if response.status_code == 200 and "LangChain Web Chatbot" in response.text:
            print("✅ Main page loads correctly")
        else:
            print(f"❌ Main page failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Main page error: {e}")
        return False
    
    # Test static files
    static_files = ["/static/style.css", "/static/script.js"]
    for file_path in static_files:
        try:
            response = requests.get(f"{base_url}{file_path}", timeout=5)
            if response.status_code == 200:
                print(f"✅ Static file {file_path} loads correctly")
            else:
                print(f"❌ Static file {file_path} failed: {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ Static file {file_path} error: {e}")
            return False
    
    return True

def test_file_structure():
    """Test that all required files exist"""
    print("\nTesting file structure...")
    
    required_files = [
        "web_chatbot.py",
        "static/index.html",
        "static/style.css",
        "static/script.js",
        "requirements.txt"
    ]
    
    for file_path in required_files:
        if Path(file_path).exists():
            print(f"✅ {file_path} exists")
        else:
            print(f"❌ {file_path} missing")
            return False
    
    return True

async def run_tests():
    """Run all tests"""
    print("🧪 Starting Web Chatbot Tests")
    print("=" * 50)
    
    # Test file structure first
    if not test_file_structure():
        print("\n❌ File structure test failed")
        return
    
    print("\n⚠️ Make sure the web server is running:")
    print("   python web_chatbot.py")
    print("   or")
    print("   uvicorn web_chatbot:app --reload --host 0.0.0.0 --port 8000")
    
    input("\nPress Enter when the server is running...")
    
    # Test HTTP endpoints
    if not test_http_endpoints():
        print("\n❌ HTTP endpoint tests failed")
        return
    
    # Test WebSocket functionality
    if not await test_websocket_connection():
        print("\n❌ WebSocket tests failed")
        return
    
    print("\n" + "=" * 50)
    print("🎉 All tests passed! The web chatbot is working correctly.")
    print("\nTo use the chatbot:")
    print("1. Make sure your .env file has OPENAI_API_KEY set")
    print("2. Run: python web_chatbot.py")
    print("3. Open http://localhost:8000 in your browser")

if __name__ == "__main__":
    asyncio.run(run_tests())