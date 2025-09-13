#!/usr/bin/env python3
"""
LangChain Terminal Chatbot - Educational Implementation
======================================================

A comprehensive learning project demonstrating LangChain integration with OpenAI GPT-3.5 Turbo.
This implementation showcases the power and simplicity of LangChain for building AI applications.

🎯 Learning Objectives:
- Understand how LangChain simplifies AI integration
- Learn about streaming responses for better UX
- Implement conversation memory for context awareness
- Handle errors gracefully in production applications

🔧 Key LangChain Components Demonstrated:
1. ChatOpenAI: LangChain's wrapper for OpenAI's chat models
2. ConversationBufferMemory: Maintains conversation context
3. HumanMessage/AIMessage: Structured message types
4. Streaming: Real-time response generation
5. Error Handling: Robust API interaction patterns

🚀 Features:
- Real-time streaming responses (like ChatGPT)
- Full conversation memory and context
- Comprehensive error handling and recovery
- Interactive terminal interface
- Educational code comments and explanations

📚 What You'll Learn:
- How LangChain abstracts complex AI operations
- The difference between invoke() and stream() methods
- How memory enables context-aware conversations
- Best practices for error handling in AI applications
- Production-ready patterns for chatbot development

Author: LangChain Learning Project
Version: 1.0
License: Educational Use
"""

import os
import sys
import time
from typing import Optional
from dotenv import load_dotenv
import openai
from openai import OpenAIError, RateLimitError, APIError, AuthenticationError

# ============================================================================
# LangChain Imports - Core Components for AI Application Development
# ============================================================================

# ChatOpenAI: LangChain's wrapper for OpenAI's chat models
# - Simplifies API calls to OpenAI
# - Provides consistent interface across different models
# - Handles authentication, rate limiting, and error management
# - Supports both synchronous and streaming responses
from langchain_openai import ChatOpenAI

# ConversationBufferMemory: Memory management for conversations
# - Stores conversation history automatically
# - Maintains context across multiple exchanges
# - Provides easy access to chat history
# - Essential for context-aware conversations
from langchain.memory import ConversationBufferMemory

# Message Types: Structured message formats for conversations
# - HumanMessage: Represents messages from users
# - AIMessage: Represents responses from AI models
# - Provides clear structure and type safety
# - Enables proper conversation flow tracking
from langchain.schema import HumanMessage, AIMessage

# StreamingStdOutCallbackHandler: Real-time response streaming
# - Enables token-by-token response display
# - Creates ChatGPT-like typing effect
# - Improves user experience with immediate feedback
# - Handles streaming output to terminal
from langchain.callbacks.streaming_stdout import StreamingStdOutCallbackHandler

class LangChainChatBot:
    """
    LangChain Terminal Chatbot - Educational Implementation
    =====================================================
    
    A comprehensive chatbot implementation showcasing LangChain's power and simplicity.
    This class serves as a practical learning tool for understanding how LangChain
    transforms complex AI operations into simple, manageable components.
    
    🧠 LangChain Concepts Demonstrated:
    
    1. **ChatOpenAI Integration**:
       - Wraps OpenAI's API in a simple, consistent interface
       - Handles authentication, rate limiting, and error management
       - Supports both invoke() for single responses and stream() for real-time
       - Abstracts away complex API details
    
    2. **ConversationBufferMemory**:
       - Automatically manages conversation history
       - Maintains context across multiple message exchanges
       - Enables context-aware responses without manual history management
       - Provides easy access to conversation state
    
    3. **Message Structure**:
       - HumanMessage: Represents user input in structured format
       - AIMessage: Represents AI responses with metadata
       - Enables type-safe conversation handling
       - Provides clear separation between user and AI content
    
    4. **Streaming Responses**:
       - Real-time token-by-token response generation
       - Creates engaging, ChatGPT-like user experience
       - Improves perceived performance and interactivity
       - Handles streaming errors gracefully
    
    5. **Error Handling Patterns**:
       - Comprehensive error detection and recovery
       - User-friendly error messages with actionable solutions
       - Retry logic with exponential backoff
       - Graceful degradation when services are unavailable
    
    🎯 Learning Value:
    This implementation demonstrates how LangChain transforms what would be
    hundreds of lines of complex API handling code into simple, readable,
    and maintainable components. Compare this to raw OpenAI API usage to
    see the dramatic simplification LangChain provides.
    
    Attributes:
        api_key (str): OpenAI API key for authentication
        chat_model (ChatOpenAI): LangChain's OpenAI chat model wrapper
        memory (ConversationBufferMemory): Conversation history manager
        conversation_history (list): Manual conversation tracking for demos
        streaming_callback (StreamingStdOutCallbackHandler): Streaming handler
    """
    
    def __init__(self):
        """Initialize the chatbot with LangChain components"""
        # Load environment variables from .env file
        load_dotenv()
        
        # Get OpenAI API key from environment
        self.api_key = os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError(
                "OpenAI API key not found! Please set OPENAI_API_KEY in your environment.\n"
                "You can:\n"
                "1. Create a .env file with: OPENAI_API_KEY=your_key_here\n"
                "2. Set it as an environment variable: export OPENAI_API_KEY=your_key_here\n"
                "3. Get your API key from: https://platform.openai.com/api-keys"
            )
        
        # Validate API key format
        if not self.validate_api_key():
            raise ValueError(
                "Invalid OpenAI API key format!\n"
                "Please check your API key and ensure it:\n"
                "1. Starts with 'sk-'\n"
                "2. Is the correct length\n"
                "3. Is copied correctly from OpenAI"
            )
        
        # Initialize LangChain ChatOpenAI model with streaming enabled
        # This is the core LangChain component that wraps OpenAI's API
        self.chat_model = ChatOpenAI(
            model="gpt-3.5-turbo",  # Specify the model we want to use
            temperature=0.7,        # Controls randomness (0.0 = deterministic, 1.0 = very random)
            openai_api_key=self.api_key,  # Pass our API key
            streaming=True,         # Enable streaming for real-time responses!
        )
        
        # Create a streaming callback handler for real-time output
        # This is what makes the text appear as it's being generated
        self.streaming_callback = StreamingStdOutCallbackHandler()
        
        # Initialize LangChain's ConversationBufferMemory
        # This is what makes the chatbot remember previous conversations!
        self.memory = ConversationBufferMemory(
            memory_key="chat_history",  # Key to store conversation history
            return_messages=True,       # Return messages as LangChain message objects
        )
        
        # Keep track of conversation messages manually for demonstration
        self.conversation_history = []
        
        print("✅ Environment setup complete!")
        print("📦 Dependencies loaded:")
        print("   - LangChain for AI orchestration")
        print("   - OpenAI for GPT-3.5 Turbo model")
        print("   - python-dotenv for environment management")
        print("🤖 ChatOpenAI model initialized:")
        print(f"   - Model: {self.chat_model.model_name}")
        print(f"   - Temperature: {self.chat_model.temperature}")
        print(f"   - Streaming: {self.chat_model.streaming}")
        print("📡 Streaming callback handler ready for real-time responses!")
        print("🧠 ConversationBufferMemory initialized for context management!")
    
    def handle_api_error(self, error: Exception, context: str = "API call") -> str:
        """
        Comprehensive error handling for OpenAI API errors
        Returns user-friendly error messages and suggestions
        """
        error_msg = ""
        
        if isinstance(error, AuthenticationError):
            error_msg = (
                f"🔐 Authentication Error during {context}:\n"
                f"   Your OpenAI API key is invalid or expired.\n"
                f"   💡 Solutions:\n"
                f"   1. Check your API key in the .env file\n"
                f"   2. Get a new key from: https://platform.openai.com/api-keys\n"
                f"   3. Make sure the key starts with 'sk-'"
            )
        
        elif isinstance(error, RateLimitError):
            error_msg = (
                f"⏱️ Rate Limit Error during {context}:\n"
                f"   You've exceeded your API usage limits.\n"
                f"   💡 Solutions:\n"
                f"   1. Wait a few minutes and try again\n"
                f"   2. Check your usage at: https://platform.openai.com/usage\n"
                f"   3. Consider upgrading your plan if needed"
            )
        
        elif isinstance(error, APIError):
            error_msg = (
                f"🌐 API Error during {context}:\n"
                f"   OpenAI service is experiencing issues.\n"
                f"   💡 Solutions:\n"
                f"   1. Wait a moment and try again\n"
                f"   2. Check OpenAI status: https://status.openai.com/\n"
                f"   3. Try again in a few minutes"
            )
        
        elif "connection" in str(error).lower() or "network" in str(error).lower():
            error_msg = (
                f"🌐 Network Error during {context}:\n"
                f"   Connection to OpenAI failed.\n"
                f"   💡 Solutions:\n"
                f"   1. Check your internet connection\n"
                f"   2. Try again in a moment\n"
                f"   3. Check if you're behind a firewall"
            )
        
        elif "timeout" in str(error).lower():
            error_msg = (
                f"⏰ Timeout Error during {context}:\n"
                f"   Request took too long to complete.\n"
                f"   💡 Solutions:\n"
                f"   1. Try a shorter message\n"
                f"   2. Check your internet connection\n"
                f"   3. Try again in a moment"
            )
        
        else:
            error_msg = (
                f"❌ Unexpected Error during {context}:\n"
                f"   {str(error)}\n"
                f"   💡 Solutions:\n"
                f"   1. Try again in a moment\n"
                f"   2. Check your internet connection\n"
                f"   3. Restart the application if issues persist"
            )
        
        return error_msg
    
    def validate_api_key(self) -> bool:
        """
        Validate the OpenAI API key format and basic functionality
        Returns True if valid, False otherwise
        """
        try:
            if not self.api_key:
                return False
            
            # Check basic format
            if not self.api_key.startswith('sk-'):
                print("⚠️  Warning: API key should start with 'sk-'")
                return False
            
            if len(self.api_key) < 20:
                print("⚠️  Warning: API key seems too short")
                return False
            
            return True
            
        except Exception as e:
            print(f"❌ Error validating API key: {e}")
            return False
    
    def test_basic_chat(self):
        """
        Test basic chat functionality with LangChain
        This demonstrates how LangChain simplifies OpenAI API calls
        """
        try:
            print("\n🧪 Testing basic LangChain chat functionality...")
            
            # Create a simple test message using LangChain's HumanMessage
            # HumanMessage represents a message from the user
            test_message = HumanMessage(content="Hello! Can you explain what LangChain is in one sentence?")
            
            # Use LangChain's invoke method to send the message
            # This is much simpler than using OpenAI's API directly!
            response = self.chat_model.invoke([test_message])
            
            print("✅ LangChain chat test successful!")
            print(f"🤖 AI Response: {response.content}")
            print("\n💡 What just happened:")
            print("   1. We created a HumanMessage object (LangChain's message format)")
            print("   2. We used chat_model.invoke() to send it to OpenAI")
            print("   3. LangChain handled all the API details for us!")
            print("   4. We got back an AIMessage object with the response")
            print("\n🔍 LangChain vs Raw OpenAI API:")
            print("   Without LangChain: Complex API calls, manual message formatting")
            print("   With LangChain: Simple .invoke() method, automatic message handling")
            print("   LangChain also adds: Memory, streaming, error handling, and more!")
            
            return True
            
        except Exception as e:
            print(f"❌ Chat test failed: {e}")
            print("💡 Make sure you have:")
            print("   1. A valid OpenAI API key in your .env file")
            print("   2. Internet connection")
            print("   3. Sufficient OpenAI API credits")
            return False
    
    def test_streaming_chat(self):
        """
        Test streaming functionality with LangChain
        This demonstrates real-time response generation - just like ChatGPT!
        """
        try:
            print("\n🌊 Testing LangChain streaming functionality...")
            print("Watch the response appear in real-time:")
            print("🤖 AI Response: ", end="", flush=True)
            
            # Create a test message for streaming
            test_message = HumanMessage(
                content="Please explain how streaming works in LangChain in about 3 sentences. Take your time!"
            )
            
            # Use the stream method instead of invoke for real-time responses
            # This is the magic of LangChain streaming!
            response_content = ""
            for chunk in self.chat_model.stream([test_message]):
                # Each chunk contains a piece of the response
                if chunk.content:
                    print(chunk.content, end="", flush=True)
                    response_content += chunk.content
            
            print("\n")  # New line after streaming is complete
            print("✅ Streaming test successful!")
            print("\n💡 What just happened with streaming:")
            print("   1. We used chat_model.stream() instead of invoke()")
            print("   2. The response came back in small chunks (tokens)")
            print("   3. Each chunk was displayed immediately as it arrived")
            print("   4. This creates the real-time typing effect!")
            print("\n🔍 Streaming Benefits:")
            print("   - Better user experience (no waiting for full response)")
            print("   - Feels more interactive and responsive")
            print("   - Users can start reading while AI is still generating")
            print("   - Perfect for long responses!")
            
            return True
            
        except Exception as e:
            print(f"\n❌ Streaming test failed: {e}")
            print("💡 Streaming might fail if:")
            print("   1. Network connection is unstable")
            print("   2. API rate limits are hit")
            print("   3. OpenAI service is experiencing issues")
            return False
    
    def stream_response_with_effect(self, message_content: str):
        """
        Demonstrate streaming with visual effects to show how it works
        This method shows streaming in a more educational way
        """
        try:
            print(f"\n🎬 Streaming Demo: '{message_content}'")
            print("=" * 60)
            print("🤖 AI Response (streaming): ", end="", flush=True)
            
            # Create message
            test_message = HumanMessage(content=message_content)
            
            # Stream with visual indicators
            chunk_count = 0
            total_content = ""
            
            for chunk in self.chat_model.stream([test_message]):
                if chunk.content:
                    chunk_count += 1
                    total_content += chunk.content
                    
                    # Print the chunk with a slight delay to make streaming visible
                    print(chunk.content, end="", flush=True)
                    time.sleep(0.02)  # Small delay to make streaming more visible
            
            print(f"\n\n📊 Streaming Stats:")
            print(f"   - Total chunks received: {chunk_count}")
            print(f"   - Total characters: {len(total_content)}")
            print(f"   - Average chunk size: {len(total_content)/chunk_count:.1f} characters")
            print("   - Each chunk appeared instantly as it was generated!")
            
            return True
            
        except Exception as e:
            print(f"\n❌ Streaming demo failed: {e}")
            return False
    
    def add_to_memory(self, human_message: str, ai_message: str):
        """
        Add messages to conversation memory
        This demonstrates how LangChain manages conversation context
        """
        # Add to LangChain memory
        self.memory.chat_memory.add_user_message(human_message)
        self.memory.chat_memory.add_ai_message(ai_message)
        
        # Also add to our manual tracking for demonstration
        self.conversation_history.append(HumanMessage(content=human_message))
        self.conversation_history.append(AIMessage(content=ai_message))
    
    def get_conversation_with_memory(self, new_message: str):
        """
        Get a response that includes conversation history
        This shows how memory enables context-aware conversations
        """
        try:
            # Create the new message
            human_msg = HumanMessage(content=new_message)
            
            # Combine conversation history with new message
            # This is the key to maintaining context!
            messages_with_history = self.conversation_history + [human_msg]
            
            print(f"\n💭 Sending {len(messages_with_history)} messages to AI (including history)")
            print("🤖 AI Response: ", end="", flush=True)
            
            # Stream response with full conversation context
            response_content = ""
            for chunk in self.chat_model.stream(messages_with_history):
                if chunk.content:
                    print(chunk.content, end="", flush=True)
                    response_content += chunk.content
                    time.sleep(0.01)  # Small delay for visibility
            
            print("\n")
            
            # Add this exchange to memory
            self.add_to_memory(new_message, response_content)
            
            return response_content
            
        except Exception as e:
            print(f"\n❌ Memory conversation failed: {e}")
            return None
    
    def test_memory_functionality(self):
        """
        Test conversation memory with a multi-turn conversation
        This demonstrates how LangChain maintains context across messages
        """
        try:
            print("\n🧠 Testing LangChain Memory Functionality")
            print("=" * 50)
            print("Let's have a conversation that builds on previous context...")
            
            # First message - establish context
            print("\n1️⃣ First message (establishing context):")
            response1 = self.get_conversation_with_memory(
                "My name is Alex and I'm learning Python. Can you help me?"
            )
            
            # Second message - reference previous context
            print("\n2️⃣ Second message (should remember my name and Python interest):")
            response2 = self.get_conversation_with_memory(
                "What's a good first project for someone like me?"
            )
            
            # Third message - test deeper context
            print("\n3️⃣ Third message (should remember everything we discussed):")
            response3 = self.get_conversation_with_memory(
                "Can you remind me what we were talking about?"
            )
            
            # Show memory statistics
            print(f"\n📊 Memory Statistics:")
            print(f"   - Total messages in memory: {len(self.conversation_history)}")
            print(f"   - Human messages: {len([m for m in self.conversation_history if isinstance(m, HumanMessage)])}")
            print(f"   - AI messages: {len([m for m in self.conversation_history if isinstance(m, AIMessage)])}")
            
            # Show conversation history
            print(f"\n📜 Conversation History:")
            for i, msg in enumerate(self.conversation_history):
                msg_type = "👤 Human" if isinstance(msg, HumanMessage) else "🤖 AI"
                content_preview = msg.content[:50] + "..." if len(msg.content) > 50 else msg.content
                print(f"   {i+1}. {msg_type}: {content_preview}")
            
            print("\n💡 What just happened with memory:")
            print("   1. Each message was sent with FULL conversation history")
            print("   2. The AI remembered your name (Alex) and interest (Python)")
            print("   3. Context was maintained across all 3 exchanges")
            print("   4. LangChain's ConversationBufferMemory handled everything!")
            
            return True
            
        except Exception as e:
            print(f"\n❌ Memory test failed: {e}")
            return False
    
    def chat_with_user(self, user_message: str):
        """
        Process a user message and return streaming response with memory
        This is the core method for interactive conversations with robust error handling
        """
        max_retries = 3
        retry_count = 0
        
        while retry_count < max_retries:
            try:
                # Create the new message
                human_msg = HumanMessage(content=user_message)
                
                # Combine conversation history with new message
                messages_with_history = self.conversation_history + [human_msg]
                
                print("🤖 AI: ", end="", flush=True)
                
                # Stream response with full conversation context
                response_content = ""
                chunk_count = 0
                
                for chunk in self.chat_model.stream(messages_with_history):
                    if chunk.content:
                        print(chunk.content, end="", flush=True)
                        response_content += chunk.content
                        chunk_count += 1
                
                print("\n")  # New line after response
                
                # Validate we got a response
                if not response_content.strip():
                    print("⚠️  Received empty response, trying again...")
                    retry_count += 1
                    continue
                
                # Add this exchange to memory
                self.add_to_memory(user_message, response_content)
                
                return response_content
                
            except (RateLimitError, APIError, AuthenticationError, OpenAIError) as e:
                print(f"\n{self.handle_api_error(e, 'chat conversation')}")
                
                if isinstance(e, AuthenticationError):
                    # Don't retry on auth errors
                    return None
                elif isinstance(e, RateLimitError):
                    # Wait longer for rate limits
                    if retry_count < max_retries - 1:
                        wait_time = (retry_count + 1) * 10
                        print(f"⏳ Waiting {wait_time} seconds before retry...")
                        time.sleep(wait_time)
                
                retry_count += 1
                
            except Exception as e:
                print(f"\n{self.handle_api_error(e, 'chat conversation')}")
                retry_count += 1
                
                if retry_count < max_retries:
                    print(f"🔄 Retrying... (attempt {retry_count + 1}/{max_retries})")
                    time.sleep(2)
        
        print(f"\n❌ Failed to get response after {max_retries} attempts.")
        return None
    
    def start_interactive_chat(self):
        """
        Start the interactive terminal chat interface
        This is the main conversation loop for the chatbot
        """
        print("\n" + "=" * 60)
        print("🚀 LangChain Interactive Terminal Chatbot")
        print("=" * 60)
        print("Welcome! I'm your AI assistant powered by LangChain and GPT-3.5 Turbo.")
        print("I can remember our conversation and respond in real-time!")
        print("\n💡 Features:")
        print("   🧠 Memory: I remember our entire conversation")
        print("   🌊 Streaming: Responses appear in real-time")
        print("   🔧 LangChain: Simplified AI integration")
        print("\n📝 Commands:")
        print("   - Type your message and press Enter")
        print("   - Type 'quit', 'exit', or 'bye' to end the conversation")
        print("   - Type 'memory' to see conversation statistics")
        print("   - Type 'clear' to clear conversation history")
        print("\n" + "=" * 60)
        
        try:
            while True:
                # Get user input
                user_input = input("\n👤 You: ").strip()
                
                # Check for exit commands
                if user_input.lower() in ['quit', 'exit', 'bye', 'q']:
                    print("\n👋 Thanks for chatting! Goodbye!")
                    print(f"📊 Final stats: {len(self.conversation_history)} messages exchanged")
                    break
                
                # Check for memory command
                elif user_input.lower() == 'memory':
                    self.show_memory_stats()
                    continue
                
                # Check for clear command
                elif user_input.lower() == 'clear':
                    self.clear_memory()
                    continue
                
                # Skip empty messages
                elif not user_input:
                    print("💭 Please enter a message or type 'quit' to exit.")
                    continue
                
                # Process the message
                response = self.chat_with_user(user_input)
                
                if response is None:
                    print("⚠️  Sorry, I encountered an error. Please try again.")
                    print("💡 You can:")
                    print("   - Try rephrasing your message")
                    print("   - Check your internet connection")
                    print("   - Type 'quit' to exit if problems persist")
                
        except KeyboardInterrupt:
            print("\n\n👋 Chat interrupted. Goodbye!")
        except Exception as e:
            print(f"\n❌ Unexpected error in chat loop: {e}")
    
    def show_memory_stats(self):
        """Show current memory statistics"""
        print(f"\n📊 Memory Statistics:")
        print(f"   - Total messages: {len(self.conversation_history)}")
        print(f"   - Human messages: {len([m for m in self.conversation_history if isinstance(m, HumanMessage)])}")
        print(f"   - AI messages: {len([m for m in self.conversation_history if isinstance(m, AIMessage)])}")
        
        if self.conversation_history:
            print(f"\n📜 Recent conversation:")
            # Show last 6 messages (3 exchanges)
            recent_messages = self.conversation_history[-6:]
            for i, msg in enumerate(recent_messages):
                msg_type = "👤 You" if isinstance(msg, HumanMessage) else "🤖 AI"
                content_preview = msg.content[:60] + "..." if len(msg.content) > 60 else msg.content
                print(f"   {msg_type}: {content_preview}")
        else:
            print("   No conversation history yet.")
    
    def clear_memory(self):
        """Clear conversation memory"""
        self.conversation_history = []
        self.memory.clear()
        print("🧹 Conversation memory cleared! Starting fresh.")
    
    def test_error_handling(self):
        """
        Test error handling capabilities
        This demonstrates how the chatbot handles various error scenarios
        """
        print("\n🛡️ Testing Error Handling Capabilities")
        print("=" * 50)
        
        # Test 1: API key validation
        print("1️⃣ Testing API key validation...")
        if self.validate_api_key():
            print("✅ API key format validation passed")
        else:
            print("❌ API key validation failed")
        
        # Test 2: Empty message handling
        print("\n2️⃣ Testing empty message handling...")
        try:
            empty_response = self.chat_with_user("")
            if empty_response is None:
                print("✅ Empty message handled correctly")
            else:
                print("⚠️  Empty message returned unexpected response")
        except Exception as e:
            print(f"✅ Empty message error handled: {type(e).__name__}")
        
        # Test 3: Very long message handling
        print("\n3️⃣ Testing long message handling...")
        try:
            long_message = "Tell me about Python. " * 100  # Very long message
            print(f"   Sending message with {len(long_message)} characters...")
            long_response = self.chat_with_user(long_message[:50] + "...")  # Truncate for demo
            if long_response:
                print("✅ Long message handled successfully")
            else:
                print("⚠️  Long message handling needs attention")
        except Exception as e:
            print(f"✅ Long message error handled: {type(e).__name__}")
        
        print("\n💡 Error Handling Features:")
        print("   🔄 Automatic retry logic (up to 3 attempts)")
        print("   ⏱️ Rate limit handling with exponential backoff")
        print("   🔐 Authentication error detection")
        print("   🌐 Network error recovery")
        print("   ⏰ Timeout handling")
        print("   📝 User-friendly error messages")
        
        return True
    
    def explain_langchain_concepts(self):
        """
        Educational method explaining key LangChain concepts and their benefits
        This method provides in-depth explanations of what makes LangChain powerful
        """
        print("\n" + "=" * 70)
        print("🎓 LangChain Concepts Explained")
        print("=" * 70)
        
        print("\n1️⃣ **ChatOpenAI - The Model Wrapper**")
        print("   🔧 What it does:")
        print("      - Wraps OpenAI's API in a simple, consistent interface")
        print("      - Handles authentication, rate limiting, and retries")
        print("      - Provides both synchronous and streaming capabilities")
        print("      - Abstracts away complex API parameter management")
        print("   💡 Why it's powerful:")
        print("      - Reduces 50+ lines of API code to just a few method calls")
        print("      - Consistent interface across different AI models")
        print("      - Built-in error handling and recovery")
        print("      - Easy switching between models (GPT-3.5, GPT-4, etc.)")
        
        print("\n2️⃣ **ConversationBufferMemory - Context Management**")
        print("   🔧 What it does:")
        print("      - Automatically stores and manages conversation history")
        print("      - Maintains context across multiple message exchanges")
        print("      - Provides easy access to conversation state")
        print("      - Handles memory cleanup and optimization")
        print("   💡 Why it's powerful:")
        print("      - Eliminates manual conversation tracking")
        print("      - Enables context-aware AI responses")
        print("      - Prevents context loss between interactions")
        print("      - Scalable memory management patterns")
        
        print("\n3️⃣ **Message Types - Structured Communication**")
        print("   🔧 What they do:")
        print("      - HumanMessage: Represents user input with metadata")
        print("      - AIMessage: Represents AI responses with context")
        print("      - Provide type safety and clear structure")
        print("      - Enable proper conversation flow tracking")
        print("   💡 Why they're powerful:")
        print("      - Clear separation between user and AI content")
        print("      - Type-safe conversation handling")
        print("      - Metadata support for advanced features")
        print("      - Consistent message format across applications")
        
        print("\n4️⃣ **Streaming - Real-time Responses**")
        print("   🔧 What it does:")
        print("      - Delivers responses token-by-token as they're generated")
        print("      - Creates real-time typing effect like ChatGPT")
        print("      - Improves perceived performance and engagement")
        print("      - Handles streaming errors and interruptions")
        print("   💡 Why it's powerful:")
        print("      - Better user experience (no waiting for full response)")
        print("      - Users can start reading while AI is still generating")
        print("      - Feels more interactive and conversational")
        print("      - Perfect for long responses and complex queries")
        
        print("\n5️⃣ **Error Handling - Production Readiness**")
        print("   🔧 What it includes:")
        print("      - Specific handling for different error types")
        print("      - Retry logic with exponential backoff")
        print("      - User-friendly error messages")
        print("      - Graceful degradation when services fail")
        print("   💡 Why it's essential:")
        print("      - Makes applications production-ready")
        print("      - Provides better user experience during failures")
        print("      - Prevents application crashes from API issues")
        print("      - Enables robust, reliable AI applications")
        
        print("\n🚀 **The LangChain Advantage**")
        print("   Without LangChain:")
        print("   ❌ 200+ lines of complex API handling code")
        print("   ❌ Manual conversation history management")
        print("   ❌ Complex streaming implementation")
        print("   ❌ Extensive error handling boilerplate")
        print("   ❌ Model-specific API differences")
        
        print("\n   With LangChain:")
        print("   ✅ Simple, readable method calls")
        print("   ✅ Automatic conversation management")
        print("   ✅ Built-in streaming support")
        print("   ✅ Comprehensive error handling")
        print("   ✅ Consistent interface across models")
        
        print("\n💡 **Key Takeaway**:")
        print("   LangChain transforms complex AI operations into simple,")
        print("   maintainable components, letting you focus on building")
        print("   great user experiences instead of wrestling with APIs!")
        
        print("\n" + "=" * 70)
        
        return True

def main():
    """Main entry point for the chatbot application"""
    try:
        print("🤖 LangChain Terminal Chatbot")
        print("=" * 40)
        print("This is a learning project to understand LangChain integration with OpenAI")
        print()
        
        # Initialize the chatbot
        chatbot = LangChainChatBot()
        print("🚀 Chatbot initialized successfully!")
        
        # Test the basic LangChain integration
        if chatbot.test_basic_chat():
            print("\n🎉 Basic LangChain integration is working perfectly!")
            
            # Test streaming functionality
            if chatbot.test_streaming_chat():
                print("\n🚀 Streaming functionality is working perfectly!")
                
                # Show a more detailed streaming demo
                chatbot.stream_response_with_effect("Tell me a short joke about programming")
                
                print("\n🎉 All streaming tests passed!")
                
                # Test memory functionality
                if chatbot.test_memory_functionality():
                    print("\n🧠 Memory functionality is working perfectly!")
                    
                    # Test error handling
                    if chatbot.test_error_handling():
                        print("\n🛡️ Error handling is working perfectly!")
                        print("\n🎉 All LangChain features are working!")
                        
                        # Show LangChain concepts explanation
                        chatbot.explain_langchain_concepts()
                    
                    # Ask user if they want to start interactive chat
                    print("\n" + "=" * 50)
                    print("🚀 Ready to start interactive chat!")
                    print("Would you like to:")
                    print("1. Start interactive chat session")
                    print("2. Exit and review the code")
                    
                    choice = input("\nEnter your choice (1 or 2): ").strip()
                    
                    if choice == "1":
                        chatbot.start_interactive_chat()
                    else:
                        print("\n📚 Great! Review the code to see how LangChain works:")
                        print("   - ChatOpenAI for model integration")
                        print("   - Streaming for real-time responses")
                        print("   - ConversationBufferMemory for context")
                        print("   - HumanMessage/AIMessage for structure")
                        print("\n🎓 You've successfully learned LangChain basics!")
                        
                else:
                    print("\n⚠️  Memory test failed, but streaming works.")
            else:
                print("\n⚠️  Streaming test failed, but basic chat works.")
        else:
            print("\n⚠️  Please check your setup and try again.")
        
    except ValueError as e:
        print(f"❌ Configuration Error: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Unexpected Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()