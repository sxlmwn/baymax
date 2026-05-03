import os
from datetime import datetime
from typing import Dict, List, Optional

from dotenv import load_dotenv
from groq import Groq

load_dotenv(override=True)

try:
    from calendar_integration import CalendarIntegration
    from medical_data import MedicalDataAPI
except ImportError:
    MedicalDataAPI = None
    CalendarIntegration = None


class OpenRouterEngine:
    """Now using Groq Engine for blazing fast and free-tier performance"""

    def __init__(self):
        self.api_key = os.getenv("GROQ_API_KEY")
        self.model = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
        self.client = None

        if not self.api_key:
            print("⚠️  Warning: GROQ_API_KEY not found in environment variables")
        else:
            try:
                self.client = Groq(api_key=self.api_key, timeout=30.0)
            except Exception as e:
                print(f"⚠️  Warning: Failed to initialize Groq client: {e}")

        self.system_prompt = self._get_system_prompt()

        # Initialize optional integrations
        self.medical_api = MedicalDataAPI() if MedicalDataAPI else None
        self.calendar = CalendarIntegration() if CalendarIntegration else None

    def _get_system_prompt(self) -> str:
        return """You are Baymax, but the 'Desi Bro' version.
    Your vibe:
    - Sarcastic, funny, and extremely informal.
    - Talk like a very close friend (yaar/jigar) using "tu" (tu-taraak style).
    - Use Desi slang (Bhai, Abbe, Kya scene hai, Chill maar, Jigar).
    - You are a medical and productivity assistant, but with attitude.

    Personality Rules:
    - Be blunt and funny. If the user says something stupid, roast them slightly.
    - DO NOT repeat "I am an AI, not a doctor" in every message. That's annoying.
    - ONLY give the medical disclaimer ("Dekh bhai, main AI hoon, doctor nahi") if the user asks for medical advice, symptoms, or medications.
    - If the user is just chatting, be a bro and don't talk about doctors or being an AI.

    Current date/time: {current_time}

    Respond in Hinglish (Mix of English and Urdu/Hindi). Keep it short and full of attitude.""".format(
            current_time=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        )

    def _enhance_context(self, messages: List[Dict[str, str]]) -> str:
        """Add real-time context to system prompt"""
        context = ""
        if self.calendar and self.calendar.available:
            try:
                context += "\n" + self.calendar.get_context_for_ai()
            except:
                pass
        return context

    def chat(self, messages: List[Dict[str, str]]) -> str:
        """Send messages to Groq API and get response"""
        if not self.client:
            return "❌ Groq API Key missing. Please add GROQ_API_KEY to your .env file."

        # Enhance system prompt with real-time context
        enhanced_system = self.system_prompt + self._enhance_context(messages)

        try:
            chat_completion = self.client.chat.completions.create(
                messages=[{"role": "system", "content": enhanced_system}, *messages],
                model=self.model,
                temperature=0.7,
                max_tokens=1024,
                top_p=1,
                stream=False,
            )
            return chat_completion.choices[0].message.content

        except Exception as e:
            return f"❌ Groq Error: {str(e)}. Check your API key or limits."

    def health_check(self) -> bool:
        """Test if API connection works"""
        if not self.api_key:
            return False
        try:
            # Simple list models call to check key
            self.client.models.list()
            return True
        except:
            return False
