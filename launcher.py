#!/usr/bin/env python3
"""
🤖 BAYMAX Multi-Interface Launcher
Run CLI, Web, Discord, or WhatsApp bot
"""

import os
import sys
import subprocess
from dotenv import load_dotenv

load_dotenv()

def main():
    print("\n" + "="*60)
    print("        🤖 BAYMAX - AI Medical Assistant Launcher 🤖")
    print("="*60 + "\n")
    
    print("Choose which interface to run:\n")
    print("1. 💻 CLI Interface (Command Line)")
    print("2. 🌐 Web Interface (Browser on localhost:5000)")
    print("3. 💬 Discord Bot (Requires Discord token)")
    print("4. 📱 WhatsApp Bot (Requires Twilio credentials)")
    print("5. 🚀 Run ALL interfaces (requires all tokens)\n")
    
    choice = input("Enter your choice (1-5): ").strip()
    
    if choice == "1":
        print("\n🚀 Starting CLI Interface...\n")
        os.system("python baymax_cli.py")
    
    elif choice == "2":
        print("\n🚀 Starting Web Interface...\n")
        print("📍 Open your browser at: http://localhost:5000\n")
        os.system("python flask_app.py")
    
    elif choice == "3":
        token = os.getenv("DISCORD_TOKEN")
        if not token:
            print("\n❌ DISCORD_TOKEN not found in .env")
            print("   Add your Discord token to .env and try again")
            return
        print("\n🚀 Starting Discord Bot...\n")
        os.system("python discord_bot.py")
    
    elif choice == "4":
        account_sid = os.getenv("TWILIO_ACCOUNT_SID")
        if not account_sid:
            print("\n❌ Twilio credentials not found in .env")
            print("   Add TWILIO_ACCOUNT_SID and TWILIO_AUTH_TOKEN to .env")
            return
        print("\n🚀 Starting WhatsApp Bot on port 5001...\n")
        print("💡 Configure webhook in Twilio: http://your-ip:5001/whatsapp\n")
        os.system("python whatsapp_bot.py")
    
    elif choice == "5":
        print("\n🚀 Starting ALL interfaces...\n")
        print("📍 Web:     http://localhost:5000")
        print("📍 CLI:     Running in this terminal")
        print("📍 Discord: Running if token configured")
        print("📍 WhatsApp: Running on port 5001 if Twilio configured\n")
        
        # Start web and bots in background
        subprocess.Popen(["python", "flask_app.py"])
        
        if os.getenv("DISCORD_TOKEN"):
            subprocess.Popen(["python", "discord_bot.py"])
        else:
            print("⚠️  Discord bot disabled (no token)")
        
        if os.getenv("TWILIO_ACCOUNT_SID"):
            subprocess.Popen(["python", "whatsapp_bot.py"])
        else:
            print("⚠️  WhatsApp bot disabled (no Twilio credentials)\n")
        
        # Run CLI in foreground
        os.system("python baymax_cli.py")
    
    else:
        print("\n❌ Invalid choice!")

if __name__ == "__main__":
    main()
