#!/usr/bin/env python3
"""
Setup script for LangChain Terminal Chatbot
Run this to install all required dependencies
"""

import subprocess
import sys
import os

def install_requirements():
    """Install required packages from requirements.txt"""
    try:
        print("📦 Installing required packages...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ All packages installed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install packages: {e}")
        return False

def check_env_file():
    """Check if .env file exists and guide user to create it"""
    if not os.path.exists(".env"):
        print("\n⚠️  No .env file found!")
        print("📝 Please create a .env file with your OpenAI API key:")
        print("   1. Copy .env.example to .env")
        print("   2. Replace 'your_openai_api_key_here' with your actual API key")
        print("   3. Get your API key from: https://platform.openai.com/api-keys")
        return False
    else:
        print("✅ .env file found!")
        return True

def main():
    print("🚀 LangChain Terminal Chatbot Setup")
    print("=" * 40)
    
    # Install dependencies
    if not install_requirements():
        sys.exit(1)
    
    # Check environment setup
    check_env_file()
    
    print("\n🎉 Setup complete!")
    print("Run 'python test_langchain.py' to start the chatbot")

if __name__ == "__main__":
    main()