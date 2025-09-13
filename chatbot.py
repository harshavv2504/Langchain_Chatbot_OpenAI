#!/usr/bin/env python3
"""
LangChain Terminal Chatbot with LangSmith Integration
A terminal chatbot using LangChain, OpenAI GPT-3.5 Turbo, and LangSmith monitoring
"""

import os
import sys
import time
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain.schema import HumanMessage, AIMessage
from openai import OpenAIError, RateLimitError, APIError, AuthenticationError

# LangSmith imports for tracing and monitoring
from langsmith import Client
from langchain.callbacks.tracers import LangChainTracer

class TerminalChatBot:
    """Terminal chatbot with LangChain, streaming, and LangSmith monitoring"""
    
    def __init__(self):
        """Initialize the chatbot with LangSmith integration"""
        load_dotenv()
        
        # OpenAI API key (required)
        self.api_key = os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            print("❌ Error: OPENAI_API_KEY not found!")
            print("Please set your OpenAI API key in a .env file:")
            print("OPENAI_API_KEY=your_key_here")
            sys.exit(1)
        
        # LangSmith configuration (optional)
        self.setup_langsmith()
        
        # Initialize LangChain ChatOpenAI with streaming
        self.chat_model = ChatOpenAI(
            model="gpt-3.5-turbo",
            temperature=0.7,
            streaming=True,
            openai_api_key=self.api_key
        )
        
        # Store conversation history for context
        self.conversation_history = []
        
        # Initialize LangSmith client if available
        self.langsmith_client = None
        if os.getenv("LANGCHAIN_API_KEY"):
            try:
                self.langsmith_client = Client()
                print("✅ LangSmith monitoring enabled")
            except Exception as e:
                print(f"⚠️  LangSmith setup failed: {e}")
    
    def setup_langsmith(self):
        """Setup LangSmith tracing if API key is provided"""
        langsmith_key = os.getenv("LANGCHAIN_API_KEY")
        
        if langsmith_key:
            # Enable LangSmith tracing
            os.environ["LANGCHAIN_TRACING_V2"] = "true"
            
            # Set project name
            project_name = os.getenv("LANGCHAIN_PROJECT", "terminal-chatbot")
            os.environ["LANGCHAIN_PROJECT"] = project_name
            
            print(f"🔍 LangSmith tracing enabled for project: {project_name}")
        else:
            print("💡 LangSmith not configured (optional)")
            print("   Add LANGCHAIN_API_KEY to .env for monitoring")
    
    def chat_with_user(self, user_message: str):
        """Process user message and return streaming response with LangSmith tracking"""
        start_time = time.time()
        
        try:
            # Add user message to history
            human_msg = HumanMessage(content=user_message)
            messages = self.conversation_history + [human_msg]
            
            print("🤖 AI: ", end="", flush=True)
            
            # Stream the response (LangSmith automatically traces this)
            response_content = ""
            chunk_count = 0
            
            for chunk in self.chat_model.stream(messages):
                if chunk.content:
                    print(chunk.content, end="", flush=True)
                    response_content += chunk.content
                    chunk_count += 1
            
            print("\n")  # New line after response
            
            # Calculate metrics
            response_time = time.time() - start_time
            
            # Add both messages to conversation history
            self.conversation_history.append(human_msg)
            self.conversation_history.append(AIMessage(content=response_content))
            
            # Log metrics to LangSmith if available
            if self.langsmith_client:
                try:
                    self.log_conversation_metrics(
                        user_message, response_content, response_time, chunk_count
                    )
                except Exception as e:
                    # Don't fail the conversation if logging fails
                    pass
            
            return response_content
            
        except RateLimitError:
            print("\n⏱️ Rate limit exceeded. Please wait a moment and try again.")
            self.log_error("rate_limit_error", user_message)
            return None
        except AuthenticationError:
            print("\n🔐 Authentication error. Please check your API key.")
            self.log_error("auth_error", user_message)
            return None
        except APIError:
            print("\n🌐 OpenAI API error. Please try again later.")
            self.log_error("api_error", user_message)
            return None
        except Exception as e:
            print(f"\n❌ Error: {e}")
            self.log_error("general_error", user_message, str(e))
            return None
    
    def log_conversation_metrics(self, user_input: str, ai_response: str, response_time: float, chunk_count: int):
        """Log conversation metrics to LangSmith"""
        if not self.langsmith_client:
            return
        
        try:
            # Create a simple run for tracking
            metadata = {
                "response_time": response_time,
                "chunk_count": chunk_count,
                "response_length": len(ai_response),
                "input_length": len(user_input),
                "conversation_turn": len(self.conversation_history) // 2
            }
            
            # This would be logged automatically by LangSmith tracing
            # but we can add custom metadata here
            print(f"📊 Response time: {response_time:.2f}s, Chunks: {chunk_count}")
            
        except Exception as e:
            # Silently fail - don't interrupt the conversation
            pass
    
    def log_error(self, error_type: str, user_input: str, error_details: str = ""):
        """Log errors to LangSmith"""
        if not self.langsmith_client:
            return
        
        try:
            # Log error for analysis
            metadata = {
                "error_type": error_type,
                "user_input": user_input,
                "error_details": error_details,
                "conversation_turn": len(self.conversation_history) // 2
            }
            # Error logging would be handled by LangSmith tracing
            
        except Exception:
            # Silently fail
            pass
    
    def show_conversation_stats(self):
        """Show current conversation statistics"""
        total_messages = len(self.conversation_history)
        user_messages = len([m for m in self.conversation_history if isinstance(m, HumanMessage)])
        ai_messages = len([m for m in self.conversation_history if isinstance(m, AIMessage)])
        
        print(f"\n📊 Conversation Statistics:")
        print(f"   💬 Total messages: {total_messages}")
        print(f"   👤 Your messages: {user_messages}")
        print(f"   🤖 AI responses: {ai_messages}")
        
        if self.langsmith_client:
            project = os.getenv("LANGCHAIN_PROJECT", "terminal-chatbot")
            print(f"   🔍 LangSmith project: {project}")
            print(f"   📈 View detailed traces at: https://smith.langchain.com/")
        
        # Show recent conversation
        if self.conversation_history:
            print(f"\n📜 Recent messages:")
            recent = self.conversation_history[-4:]  # Last 2 exchanges
            for i, msg in enumerate(recent):
                role = "👤 You" if isinstance(msg, HumanMessage) else "🤖 AI"
                content = msg.content[:60] + "..." if len(msg.content) > 60 else msg.content
                print(f"   {role}: {content}")
    
    def show_final_stats(self):
        """Show final statistics when ending the chat"""
        if len(self.conversation_history) > 0:
            print(f"\n📊 Final Statistics:")
            print(f"   💬 Total exchanges: {len(self.conversation_history) // 2}")
            
            if self.langsmith_client:
                project = os.getenv("LANGCHAIN_PROJECT", "terminal-chatbot")
                print(f"   🔍 All interactions logged to LangSmith project: {project}")
                print(f"   📈 View traces at: https://smith.langchain.com/")
    
    def start_chat(self):
        """Start the interactive chat session"""
        print("🤖 LangChain Terminal Chatbot with LangSmith")
        print("=" * 50)
        print("Chat with GPT-3.5 Turbo using LangChain!")
        
        # Show LangSmith status
        if self.langsmith_client:
            project = os.getenv("LANGCHAIN_PROJECT", "terminal-chatbot")
            print(f"🔍 LangSmith monitoring: ON (Project: {project})")
        else:
            print("🔍 LangSmith monitoring: OFF")
        
        print("Type 'quit', 'exit', or 'bye' to end the conversation.")
        print("Type 'stats' to see conversation statistics.")
        print("=" * 50)
        
        while True:
            try:
                # Get user input
                user_input = input("\n👤 You: ").strip()
                
                # Check for exit commands
                if user_input.lower() in ['quit', 'exit', 'bye', 'q']:
                    self.show_final_stats()
                    print("\n👋 Thanks for chatting! Goodbye!")
                    break
                
                # Check for stats command
                elif user_input.lower() == 'stats':
                    self.show_conversation_stats()
                    continue
                
                # Skip empty messages
                elif not user_input:
                    print("💭 Please enter a message.")
                    continue
                
                # Process the message
                response = self.chat_with_user(user_input)
                
                if response is None:
                    print("⚠️ Sorry, I encountered an error. Please try again.")
                
            except KeyboardInterrupt:
                print("\n\n👋 Chat interrupted. Goodbye!")
                break
            except Exception as e:
                print(f"\n❌ Unexpected error: {e}")
                break

def main():
    """Main entry point"""
    try:
        chatbot = TerminalChatBot()
        chatbot.start_chat()
    except Exception as e:
        print(f"❌ Failed to start chatbot: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()