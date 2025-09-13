# Design Document

## Overview

The web chatbot frontend transforms the existing terminal-based LangChain chatbot into a modern web application while preserving all existing functionality. The solution uses FastAPI as the backend server to handle HTTP requests and WebSocket connections for real-time streaming, maintaining the same LangChain and LangSmith integration. The frontend consists of separate HTML, CSS, and JavaScript files that create a modern, responsive chatbot interface.

## Architecture

### High-Level Architecture

```
┌─────────────────┐    HTTP/WebSocket    ┌──────────────────┐    LangChain    ┌─────────────────┐
│   Web Browser   │ ◄─────────────────► │   FastAPI Server │ ◄─────────────► │   OpenAI API    │
│                 │                      │                  │                 │                 │
│ - HTML/CSS/JS   │                      │ - Chat endpoints │                 │ - GPT-3.5 Turbo │
│ - Chat UI       │                      │ - Static files   │                 │                 │
│ - WebSocket     │                      │ - WebSocket      │                 │                 │
└─────────────────┘                      └──────────────────┘                 └─────────────────┘
                                                   │
                                                   │ Tracing
                                                   ▼
                                         ┌──────────────────┐
                                         │   LangSmith      │
                                         │   Monitoring     │
                                         └──────────────────┘
```

### Component Architecture

1. **FastAPI Backend** (`web_chatbot.py`)
   - Inherits from existing `TerminalChatBot` class
   - Adds HTTP endpoints and WebSocket support
   - Serves static files (HTML, CSS, JS)
   - Maintains all existing LangChain/LangSmith functionality

2. **Frontend Components**
   - `index.html`: Semantic markup for chatbot interface
   - `style.css`: Modern styling with responsive design
   - `script.js`: Client-side logic and WebSocket communication

3. **Communication Layer**
   - WebSocket for real-time streaming responses
   - HTTP endpoints for initial page load and static assets
   - JSON message format for chat communication

## Components and Interfaces

### Backend Components

#### WebChatBot Class
```python
class WebChatBot(TerminalChatBot):
    """Web-based chatbot extending terminal functionality"""
    
    def __init__(self):
        super().__init__()
        self.active_connections = []  # WebSocket connections
    
    async def handle_chat_message(self, message: str, websocket: WebSocket):
        """Process chat message and stream response via WebSocket"""
    
    async def stream_response(self, messages: list, websocket: WebSocket):
        """Stream AI response chunks via WebSocket"""
    
    def check_exit_command(self, message: str) -> bool:
        """Check if message is an exit command"""
```

#### FastAPI Endpoints
```python
# Static file serving
@app.get("/")
async def serve_index()

@app.get("/static/{file_path}")
async def serve_static(file_path: str)

# WebSocket endpoint
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket)

# Health check
@app.get("/health")
async def health_check()
```

### Frontend Components

#### HTML Structure
```html
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>LangChain Web Chatbot</title>
    <link rel="stylesheet" href="/static/style.css">
</head>
<body>
    <div class="chat-container">
        <div class="chat-header">
            <h1>🤖 LangChain Web Chatbot</h1>
            <div class="status-indicator"></div>
        </div>
        <div class="chat-messages" id="chatMessages"></div>
        <div class="chat-input-container">
            <input type="text" id="messageInput" placeholder="Type your message...">
            <button id="sendButton">Send</button>
        </div>
    </div>
    <script src="/static/script.js"></script>
</body>
</html>
```

#### CSS Design System
```css
/* Modern design variables */
:root {
    --primary-color: #007bff;
    --secondary-color: #6c757d;
    --success-color: #28a745;
    --background-color: #f8f9fa;
    --chat-bg: #ffffff;
    --user-message-bg: #007bff;
    --ai-message-bg: #e9ecef;
    --border-radius: 12px;
    --shadow: 0 2px 10px rgba(0,0,0,0.1);
}

/* Responsive layout */
.chat-container {
    max-width: 800px;
    margin: 0 auto;
    height: 100vh;
    display: flex;
    flex-direction: column;
}

/* Message styling */
.message {
    margin: 10px 0;
    padding: 12px 16px;
    border-radius: var(--border-radius);
    max-width: 70%;
    word-wrap: break-word;
}

.user-message {
    background: var(--user-message-bg);
    color: white;
    margin-left: auto;
}

.ai-message {
    background: var(--ai-message-bg);
    color: #333;
}
```

#### JavaScript Client Logic
```javascript
class ChatClient {
    constructor() {
        this.websocket = null;
        this.messageInput = document.getElementById('messageInput');
        this.sendButton = document.getElementById('sendButton');
        this.chatMessages = document.getElementById('chatMessages');
        this.currentAiMessage = null;
        this.sessionEnded = false;
    }
    
    connect() {
        // WebSocket connection logic
    }
    
    sendMessage(message) {
        // Send message via WebSocket
    }
    
    handleIncomingMessage(data) {
        // Handle streaming responses
    }
    
    displayMessage(content, isUser) {
        // DOM manipulation for messages
    }
    
    handleExitCommand() {
        // Handle session termination
    }
}
```

## Data Models

### WebSocket Message Format
```json
{
    "type": "user_message" | "ai_chunk" | "ai_complete" | "error" | "session_end",
    "content": "string",
    "metadata": {
        "timestamp": "ISO string",
        "chunk_count": "number (for ai_chunk)",
        "response_time": "number (for ai_complete)",
        "error_type": "string (for error)"
    }
}
```

### Chat Session State
```python
@dataclass
class ChatSession:
    session_id: str
    conversation_history: List[BaseMessage]
    start_time: datetime
    last_activity: datetime
    is_active: bool
    langsmith_enabled: bool
```

## Error Handling

### Backend Error Handling
1. **WebSocket Connection Errors**
   - Connection drops: Attempt reconnection with exponential backoff
   - Invalid messages: Send error response and continue session
   - Server errors: Log to LangSmith and send user-friendly error

2. **LangChain/OpenAI Errors**
   - Rate limiting: Send rate limit message to client
   - Authentication errors: Send auth error message
   - API errors: Send generic error message and log details

3. **Session Management**
   - Multiple connections: Allow multiple tabs but maintain session state
   - Session timeout: Clean up inactive sessions after 30 minutes

### Frontend Error Handling
1. **WebSocket Errors**
   - Connection lost: Show reconnection indicator and attempt reconnect
   - Message send failures: Show retry option
   - Invalid responses: Display error message

2. **User Input Validation**
   - Empty messages: Prevent sending and show prompt
   - Message length: Limit input length and show character count
   - Special characters: Sanitize input before sending

## Testing Strategy

### Backend Testing
1. **Unit Tests**
   - Test WebChatBot class methods
   - Test message processing logic
   - Test error handling scenarios
   - Test LangChain integration preservation

2. **Integration Tests**
   - Test FastAPI endpoints
   - Test WebSocket communication
   - Test static file serving
   - Test LangSmith integration

3. **Load Testing**
   - Test multiple concurrent WebSocket connections
   - Test streaming performance under load
   - Test memory usage with long conversations

### Frontend Testing
1. **Unit Tests (Jest)**
   - Test ChatClient class methods
   - Test message formatting functions
   - Test DOM manipulation functions

2. **Integration Tests**
   - Test WebSocket communication
   - Test user interaction flows
   - Test responsive design on different screen sizes

3. **End-to-End Tests**
   - Test complete chat conversations
   - Test exit command functionality
   - Test error scenarios and recovery

### Manual Testing Checklist
- [ ] Chat interface loads correctly
- [ ] Messages send and receive properly
- [ ] Streaming responses work smoothly
- [ ] Exit commands end session properly
- [ ] Responsive design works on mobile/tablet/desktop
- [ ] Error messages display appropriately
- [ ] LangSmith monitoring continues to work
- [ ] WebSocket reconnection works after network issues

## Deployment Considerations

### Development Setup
```bash
# Install additional dependencies
pip install fastapi uvicorn websockets

# Run development server
uvicorn web_chatbot:app --reload --host 0.0.0.0 --port 8000
```

### Production Considerations
1. **Security**
   - CORS configuration for production domains
   - Rate limiting for API endpoints
   - Input sanitization and validation
   - HTTPS enforcement

2. **Performance**
   - Static file caching headers
   - WebSocket connection pooling
   - Memory management for long conversations
   - CDN for static assets

3. **Monitoring**
   - Health check endpoint for load balancers
   - Metrics collection for WebSocket connections
   - Error logging and alerting
   - LangSmith integration for conversation monitoring

### File Structure
```
project/
├── chatbot.py                 # Original terminal chatbot
├── web_chatbot.py            # New FastAPI web server
├── static/
│   ├── index.html            # Main chat interface
│   ├── style.css             # Modern chatbot styling
│   └── script.js             # Client-side functionality
├── requirements.txt          # Updated with FastAPI dependencies
└── .env                      # Environment configuration
```