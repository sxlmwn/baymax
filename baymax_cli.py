#!/usr/bin/env python3
import os
import sys

from dotenv import load_dotenv

from calendar_integration import CalendarIntegration
from llm_engine import OpenRouterEngine
from medical_data import MedicalDataAPI
from memory import ConversationMemory

load_dotenv(override=True)


class BaymaxCLI:
    def __init__(self):
        print("🏥 Initializing Baymax Assistant...")

        self.llm = OpenRouterEngine()
        self.memory = ConversationMemory()
        self.medical_api = MedicalDataAPI()
        self.calendar = CalendarIntegration()
        self.user_id = "cli_user"
        self.conversation_id = None

        # Check API connection
        self.api_available = self.llm.health_check()
        if not self.api_available:
            print("⚠️  Warning: Could not connect to OpenRouter API")
            print(
                "   Chat functionality will be limited. Please check your API key in .env"
            )
        else:
            print("✅ Baymax is ready to help!")
        self.show_welcome()

    def show_welcome(self):
        print("\n" + "=" * 60)
        print("           🤖 BAYMAX - Medical & Productivity Assistant 🤖")
        print("=" * 60)
        print("\n👋 Hello! I'm Baymax, your caring AI assistant.")
        print("   I can help with health questions and productivity tasks.")
        print("\n💡 What I can do:")
        print("   • Answer medical questions (with professional disclaimers!)")
        print("   • Help with university/work tasks")
        print("   • Provide wellness tips and motivation")
        print("   • Access your calendar and schedule")
        print("   • Remember our conversations")
        print("\n📝 Commands:")
        print("   Type 'new' for a new conversation")
        print("   Type 'health <symptom>' for health info")
        print("   Type 'schedule' to see your calendar")
        print("   Type 'tips' for wellness tips")
        print("   Type 'help' for more options")
        print("   Type 'quit' or 'exit' to close")
        print("\n" + "=" * 60 + "\n")

    def start_conversation(self):
        """Start a new CLI conversation"""
        self.conversation_id = self.memory.create_conversation(self.user_id, "CLI Chat")

        print("\n💬 Starting new conversation... (type 'quit' to exit)\n")

        while True:
            try:
                user_input = input("You: ").strip()

                if not user_input:
                    continue

                if user_input.lower() in ["quit", "exit"]:
                    print("\n👋 Goodbye! Take care of yourself!")
                    break

                if user_input.lower() == "help":
                    self.show_help()
                    continue

                if user_input.lower() == "new":
                    print("\n✅ Starting new conversation...")
                    self.start_conversation()
                    return

                if user_input.lower().startswith("health "):
                    symptom = user_input[7:].strip()
                    self.show_symptom_info(symptom)
                    continue

                if user_input.lower() == "schedule":
                    self.show_schedule()
                    continue

                if user_input.lower() == "tips":
                    self.show_wellness_tips()
                    continue

                # Get conversation history
                history = self.memory.get_conversation_history(
                    self.conversation_id, limit=10
                )

                # Add current user message
                self.memory.add_message(self.conversation_id, "user", user_input)
                history.append({"role": "user", "content": user_input})

                # Get response
                print("\nBaymax: ", end="", flush=True)
                if not self.api_available:
                    # Re-check in case they added the key while running
                    self.api_available = self.llm.health_check()

                if self.api_available:
                    response = self.llm.chat(history)
                    print(response + "\n")
                    # Store response
                    self.memory.add_message(self.conversation_id, "assistant", response)
                else:
                    print(
                        "❌ Chat unavailable (API connection failed). You can still use 'health', 'schedule', and 'tips' commands.\n"
                    )

            except KeyboardInterrupt:
                print("\n\n👋 Goodbye! Take care of yourself!")
                break
            except Exception as e:
                print(f"❌ Error: {e}\n")

    def show_symptom_info(self, symptom: str):
        """Show medical info about a symptom"""
        print(f"\n🏥 Looking up info on '{symptom}'...\n")
        info = self.medical_api.get_symptom_info(symptom)

        # Check for emergency
        emergency = self.medical_api.check_emergency_symptoms([symptom])
        if emergency["level"] == "🚨 EMERGENCY":
            print("⚠️  " + emergency["action"])
            print(f"    Reason: {emergency['reason']}\n")
            return

        for key, value in info.items():
            if isinstance(value, list):
                print(f"  {key.upper()}:")
                for item in value:
                    print(f"    • {item}")
            else:
                print(f"  {key.upper()}: {value}")

        print("\n💡 Remember: See a doctor if symptoms persist or worsen!\n")

    def show_schedule(self):
        """Show upcoming calendar events"""
        print("\n📅 Your upcoming schedule:\n")
        events = self.calendar.get_upcoming_events(days_ahead=7)

        if not events:
            print("  No events scheduled!")
        else:
            for i, event in enumerate(events[:5], 1):
                print(f"  {i}. {event['title']}")
                print(f"     {event['start']}")

        # Show free time analysis
        free_time = self.calendar.get_free_time(days_ahead=7)
        print(f"\n📊 Analysis:")
        print(
            f"  Free hours (next 7 days): {free_time.get('estimated_free_hours', 'N/A')}"
        )
        print(f"  💡 {free_time.get('suggestion', '')}\n")

    def show_wellness_tips(self, category: str = "general"):
        """Show wellness tips"""
        print(f"\n💪 Wellness Tips ({category}):\n")
        tips = self.medical_api.get_wellness_tips(category)
        for i, tip in enumerate(tips, 1):
            print(f"  {i}. {tip}")
        print()
        print("""
╔════════════════════════════════════════════╗
║            📖 HELP & COMMANDS              ║
╚════════════════════════════════════════════╝

Available commands:
  new              - Start a new conversation
  health <symptom> - Get info about a symptom (e.g., 'health headache')
  schedule         - Show your upcoming events
  tips             - Get wellness tips
  help             - Show this help message
  quit             - Exit Baymax
  exit             - Exit Baymax

Example questions I can answer:
  "What should I do for a headache?"
  "Help me plan my study schedule"
  "How do I stay healthy?"
  "What's a good morning routine?"
  "I'm feeling stressed, any tips?"

⚠️  Medical Disclaimer:
   I'm an AI assistant, NOT a replacement for doctors.
   For serious symptoms or emergencies, call a doctor or 911!

""")

    def run(self):
        """Main CLI loop"""
        while True:
            print("What would you like to do?")
            print("1. Start chatting")
            print("2. Exit")
            choice = input("\nEnter choice (1 or 2): ").strip()

            if choice == "1":
                self.start_conversation()
            elif choice == "2":
                print("\n👋 Thank you for using Baymax!")
                break
            else:
                print("❌ Invalid choice. Try again.\n")


if __name__ == "__main__":
    cli = BaymaxCLI()
    cli.run()
