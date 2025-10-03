#!/usr/bin/env python3
"""
Setup script for Twitter Comment Generator
This script helps set up the environment variables.
"""

import os
import sys

def setup_environment():
    """Set up environment variables"""
    print("🔧 Setting up environment variables...")
    
    print("ℹ️ Use a .env file to configure GOOGLE_API_KEYS and EXA_API_KEY.")
    print("   Example .env (do not commit to git):")
    print("   GOOGLE_API_KEYS=key1,key2")
    print("   EXA_API_KEY=your_exa_key")

def install_requirements():
    """Install required packages"""
    print("\n📦 Installing required packages...")
    try:
        import subprocess
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Requirements installed successfully!")
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing requirements: {e}")
        return False
    return True

def main():
    """Main setup function"""
    print("🐦 Twitter Comment Generator Setup")
    print("=" * 40)
    
    # Install requirements
    if not install_requirements():
        print("❌ Setup failed. Please install requirements manually.")
        return
    
    # Set up environment
    setup_environment()
    
    print("\n🎉 Setup complete!")
    print("You can now run: python tweet_comment_generator.py")

if __name__ == "__main__":
    main()


