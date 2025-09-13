#!/usr/bin/env python3
"""
LangChain Web Chatbot with FastAPI and WebSocket Support
A web-based chatbot using FastAPI, WebSocket, LangChain, OpenAI GPT-3.5 Turbo, and LangSmith monitoring
"""

import os
import json
import time
from typing import List
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import uvicorn

# Import the existing terminal chatbot
from chatbot import TerminalChatBot

class WebChatBot(TerminalChatBot):
    """Web-based chatbot extending terminal functionality"""
    
    def __init__(self):
        """Initialize the web chatbot with WebSocket support"""
        super().__init__()
        self.active_connections: List[WebSocket] = []
    
    async def connect_websocket(self, websocket: WebSocket):
        """Accept and store WebSocket connection"""
        await websocket.accept()
        self.active_connections.append(websocket)
        
        # Send welcome message
        welcome_data = {
            "type": "system_message",
            "content": "🤖 LangChain Web Chatbot with LangSmith\n" +
                      "Chat with GPT-3.5 Turbo using LangChain!\n" +
                      f"🔍 LangSmith monitoring: {'ON' if self.langsmith_client else 'OFF'}\n" +
                      "Type 'quit', 'exit', or 'bye' to end the conversation.",
            "metadata": {
                "timestamp": time.time(),
                "langsmith_enabled": bool(self.langsmith_client)
            }
        }
        await websocket.send_text(json.dumps(welcome_data))
    
    def disconnect_websocket(self, websocket: WebSocket):
        """Remove WebSocket connection"""
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
    
    def check_exit_command(self, message: str) -> bool:
        """Check if message is an exit command"""
        return message.lower().strip() in ['quit', 'exit', 'bye', 'q']
    
    async def handle_chat_message(self, message: str, websocket: WebSocket):
        """Process chat message and stream response via WebSocket"""
        try:
            # Check for exit commands
            if self.check_exit_command(message):
                await self.handle_exit_command(websocket)
                return
            
            # Skip empty messages
            if not message.strip():
                error_data = {
                    "type": "error",
                    "content": "💭 Please enter a message.",
                    "metadata": {"timestamp": time.time()}
                }
                await websocket.send_text(json.dumps(error_data))
                return
            
            # Stream the AI response
            await self.stream_response(message, websocket)
            
        except Exception as e:
            error_data = {
                "type": "error",
                "content": f"❌ Error: {str(e)}",
                "metadata": {"timestamp": time.time(), "error_details": str(e)}
            }
            await websocket.send_text(json.dumps(error_data))
    
    async def handle_exit_command(self, websocket: WebSocket):
        """Handle exit command and send goodbye message"""
        # Show final stats if available
        if len(self.conversation_history) > 0:
            stats_message = f"📊 Final Statistics:\n   💬 Total exchanges: {len(self.conversation_history) // 2}"
            if self.langsmith_client:
                project = os.getenv("LANGCHAIN_PROJECT", "terminal-chatbot")
                stats_message += f"\n   🔍 All interactions logged to LangSmith project: {project}"
        else:
            stats_message = ""
        
        goodbye_data = {
            "type": "session_end",
            "content": f"{stats_message}\n\n👋 Thanks for chatting! Goodbye!" if stats_message else "👋 Thanks for chatting! Goodbye!",
            "metadata": {"timestamp": time.time()}
        }
        await websocket.send_text(json.dumps(goodbye_data))
    
    async def stream_response(self, user_message: str, websocket: WebSocket):
        """Stream AI response chunks via WebSocket"""
        from langchain.schema import HumanMessage, AIMessage
        
        start_time = time.time()
        
        try:
            # Add user message to history
            human_msg = HumanMessage(content=user_message)
            messages = self.conversation_history + [human_msg]
            
            # Send typing indicator
            typing_data = {
                "type": "ai_typing",
                "content": "",
                "metadata": {"timestamp": time.time()}
            }
            await websocket.send_text(json.dumps(typing_data))
            
            # Stream the response
            response_content = ""
            chunk_count = 0
            
            for chunk in self.chat_model.stream(messages):
                if chunk.content:
                    response_content += chunk.content
                    chunk_count += 1
                    
                    # Send chunk to client
                    chunk_data = {
                        "type": "ai_chunk",
                        "content": chunk.content,
                        "metadata": {
                            "timestamp": time.time(),
                            "chunk_count": chunk_count
                        }
                    }
                    await websocket.send_text(json.dumps(chunk_data))
            
            # Calculate metrics
            response_time = time.time() - start_time
            
            # Add both messages to conversation history
            self.conversation_history.append(human_msg)
            self.conversation_history.append(AIMessage(content=response_content))
            
            # Send completion signal
            complete_data = {
                "type": "ai_complete",
                "content": "",
                "metadata": {
                    "timestamp": time.time(),
                    "response_time": response_time,
                    "chunk_count": chunk_count,
                    "response_length": len(response_content)
                }
            }
            await websocket.send_text(json.dumps(complete_data))
            
            # Log metrics to LangSmith if available
            if self.langsmith_client:
                try:
                    self.log_conversation_metrics(
                        user_message, response_content, response_time, chunk_count
                    )
                except Exception as e:
                    # Don't fail the conversation if logging fails
                    pass
                    
        except Exception as e:
            # Handle various OpenAI errors
            error_message = "❌ Sorry, I encountered an error. Please try again."
            error_type = "general_error"
            
            if "rate limit" in str(e).lower():
                error_message = "⏱️ Rate limit exceeded. Please wait a moment and try again."
                error_type = "rate_limit_error"
            elif "authentication" in str(e).lower():
                error_message = "🔐 Authentication error. Please check your API key."
                error_type = "auth_error"
            elif "api" in str(e).lower():
                error_message = "🌐 OpenAI API error. Please try again later."
                error_type = "api_error"
            
            error_data = {
                "type": "error",
                "content": error_message,
                "metadata": {
                    "timestamp": time.time(),
                    "error_type": error_type,
                    "error_details": str(e)
                }
            }
            await websocket.send_text(json.dumps(error_data))
            
            # Log error
            self.log_error(error_type, user_message, str(e))

# Initialize the web chatbot
web_chatbot = WebChatBot()

# Create FastAPI app
app = FastAPI(title="LangChain Web Chatbot", version="1.0.0")

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
async def serve_index():
    """Serve the main chat interface"""
    return FileResponse("static/index.html")

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "langsmith_enabled": bool(web_chatbot.langsmith_client),
        "timestamp": time.time()
    }

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time chat"""
    await web_chatbot.connect_websocket(websocket)
    try:
        while True:
            # Receive message from client
            data = await websocket.receive_text()
            message_data = json.loads(data)
            
            if message_data.get("type") == "user_message":
                user_message = message_data.get("content", "")
                await web_chatbot.handle_chat_message(user_message, websocket)
                
    except WebSocketDisconnect:
        web_chatbot.disconnect_websocket(websocket)
    except Exception as e:
        print(f"WebSocket error: {e}")
        web_chatbot.disconnect_websocket(websocket)

if __name__ == "__main__":
    uvicorn.run("web_chatbot:app", host="0.0.0.0", port=8000, reload=True)