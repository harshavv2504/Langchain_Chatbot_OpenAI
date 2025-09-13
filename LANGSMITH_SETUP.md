# LangSmith Setup Guide

LangSmith provides monitoring, tracing, and debugging for your LangChain applications. Here's how to set it up with your terminal chatbot.

## 🚀 Quick Setup

### 1. Get LangSmith API Key
1. Go to [LangSmith](https://smith.langchain.com/)
2. Sign up or log in
3. Go to Settings → API Keys
4. Create a new API key

### 2. Update Your .env File
Add these lines to your `.env` file:

```bash
# LangSmith Configuration
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=your_langsmith_api_key_here
LANGCHAIN_PROJECT=terminal-chatbot
```

### 3. Install LangSmith
```bash
pip install langsmith
```

### 4. Run Your Chatbot
```bash
python chatbot.py
```

You should see: `🔍 LangSmith monitoring: ON`

## 📊 What You'll Get

### Automatic Tracing
- Every conversation is automatically traced
- See the flow of messages through your chatbot
- Track response times and token usage
- Monitor errors and failures

### Real-time Monitoring
- View conversations as they happen
- See performance metrics
- Track user interactions
- Monitor system health

### Debugging Tools
- Detailed traces of each LLM call
- Input/output inspection
- Error analysis and debugging
- Performance bottleneck identification

## 🎯 Using LangSmith Dashboard

### View Your Traces
1. Go to [smith.langchain.com](https://smith.langchain.com/)
2. Select your project: `terminal-chatbot`
3. View real-time traces of your conversations

### Key Metrics to Watch
- **Latency**: How fast responses are generated
- **Token Usage**: Cost tracking and optimization
- **Success Rate**: Percentage of successful interactions
- **Error Patterns**: Common failure points

### Trace Details
Each conversation shows:
- User input and AI response
- Processing time
- Token counts
- Model parameters
- Error details (if any)

## 🔧 Chatbot Commands

### New Commands Available:
- `stats` - Show conversation statistics
- `quit` - Exit with final statistics

### What Gets Tracked:
- Every user message and AI response
- Response times and chunk counts
- Errors and their types
- Conversation flow and context

## 💡 Benefits for Development

### Debugging
- See exactly what's happening in your chatbot
- Identify slow responses or errors
- Understand conversation flow

### Optimization
- Find performance bottlenecks
- Optimize prompt engineering
- Reduce costs by monitoring token usage

### Monitoring
- Track user satisfaction
- Monitor system reliability
- Analyze usage patterns

## 🎓 Learning Opportunities

### Understanding LLM Behavior
- See how context affects responses
- Understand token usage patterns
- Learn about streaming performance

### Production Readiness
- Monitor real-world usage
- Track errors and edge cases
- Optimize for scale and cost

## 🔒 Privacy & Security

- LangSmith only logs what you configure
- You control what data is sent
- Secure API key management
- Data retention controls available

## 🚀 Next Steps

Once you have LangSmith running:

1. **Experiment**: Try different conversation patterns
2. **Analyze**: Look at the traces to understand behavior
3. **Optimize**: Use insights to improve your chatbot
4. **Scale**: Apply learnings to larger applications

## 📚 Resources

- [LangSmith Documentation](https://docs.smith.langchain.com/)
- [LangSmith Python SDK](https://github.com/langchain-ai/langsmith-sdk)
- [LangChain Tracing Guide](https://python.langchain.com/docs/langsmith/walkthrough)

---

**Happy Monitoring!** 🎉

Your terminal chatbot now has professional-grade monitoring and debugging capabilities!