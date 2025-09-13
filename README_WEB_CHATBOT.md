# LangChain Web Chatbot

A modern web-based chatbot interface for the LangChain terminal chatbot, built with FastAPI, WebSocket, and a responsive frontend.

## Features

- 🌐 **Modern Web Interface**: Clean, responsive design that works on desktop, tablet, and mobile
- ⚡ **Real-time Streaming**: See AI responses as they're generated, just like the terminal version
- 🔌 **WebSocket Communication**: Fast, real-time bidirectional communication
- 🎯 **Same Functionality**: Preserves all LangChain and LangSmith integration from the original terminal chatbot
- 📱 **Responsive Design**: Optimized for all screen sizes
- 🔄 **Auto-reconnection**: Automatically reconnects if the connection is lost
- ⌨️ **Keyboard Shortcuts**: Press Enter to send messages
- 🚪 **Exit Commands**: Type 'exit', 'quit', or 'bye' to end the chat session

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Set Up Environment

Create a `.env` file with your API keys:

```env
OPENAI_API_KEY=your_openai_api_key_here
LANGCHAIN_API_KEY=your_langsmith_api_key_here  # Optional
LANGCHAIN_PROJECT=web-chatbot                   # Optional
```

### 3. Run the Web Server

```bash
python web_chatbot.py
```

Or using uvicorn directly:

```bash
uvicorn web_chatbot:app --reload --host 0.0.0.0 --port 8000
```

### 4. Open in Browser

Navigate to: http://localhost:8000

## File Structure

```
project/
├── chatbot.py              # Original terminal chatbot
├── web_chatbot.py          # FastAPI web server
├── static/
│   ├── index.html          # Main chat interface
│   ├── style.css           # Modern styling
│   └── script.js           # Client-side functionality
├── requirements.txt        # Python dependencies
├── test_web_chatbot.py     # Test script
└── .env                    # Environment variables
```

## API Endpoints

- `GET /` - Main chat interface
- `GET /health` - Health check endpoint
- `GET /static/{file}` - Static file serving
- `WebSocket /ws` - Real-time chat communication

## WebSocket Message Format

### Client to Server
```json
{
    "type": "user_message",
    "content": "Your message here",
    "metadata": {
        "timestamp": 1234567890
    }
}
```

### Server to Client
```json
{
    "type": "ai_chunk" | "ai_complete" | "error" | "session_end",
    "content": "Response content",
    "metadata": {
        "timestamp": 1234567890,
        "chunk_count": 1,
        "response_time": 2.5
    }
}
```

## Testing

Run the test script to validate functionality:

```bash
python test_web_chatbot.py
```

Make sure the web server is running before running tests.

## Usage

1. **Start Chatting**: Type your message and press Enter or click Send
2. **Real-time Responses**: Watch as the AI responds in real-time
3. **End Session**: Type 'exit', 'quit', or 'bye' to end the chat
4. **Reconnection**: If disconnected, the client will automatically try to reconnect

## Browser Compatibility

- Chrome/Chromium 80+
- Firefox 76+
- Safari 13+
- Edge 80+

## Mobile Support

The interface is fully responsive and optimized for mobile devices with:
- Touch-friendly buttons
- Proper viewport scaling
- Optimized text sizes
- Smooth scrolling

## Troubleshooting

### Connection Issues
- Ensure the server is running on port 8000
- Check that your firewall allows connections to port 8000
- Verify WebSocket support in your browser

### API Errors
- Verify your `OPENAI_API_KEY` is set correctly in `.env`
- Check your OpenAI account has sufficient credits
- Ensure you have access to GPT-3.5 Turbo

### Performance Issues
- Check your internet connection
- Monitor browser console for JavaScript errors
- Verify server logs for backend errors

## Development

### Running in Development Mode

```bash
uvicorn web_chatbot:app --reload --host 0.0.0.0 --port 8000
```

The `--reload` flag automatically restarts the server when code changes.

### Customizing the Interface

- **Styling**: Edit `static/style.css` to customize colors, fonts, and layout
- **Functionality**: Modify `static/script.js` to add new client-side features
- **Backend**: Update `web_chatbot.py` to add new API endpoints or modify chat logic

## Production Deployment

For production deployment, consider:

1. **Security**: Enable HTTPS and configure CORS properly
2. **Performance**: Use a production WSGI server like Gunicorn
3. **Monitoring**: Set up logging and error tracking
4. **Scaling**: Use a reverse proxy like Nginx

Example production command:
```bash
gunicorn web_chatbot:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

## License

Same as the original terminal chatbot project.