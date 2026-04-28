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
        self.model = os.getenv("GROQ_MODEL", "llama3-70b-8192")
        self.client = None

        if not self.api_key:
            print("⚠️  Warning: GROQ_API_KEY not found in environment variables")
        else:
            self.client = Groq(api_key=self.api_key)

        self.system_prompt = self._get_system_prompt()

        # Initialize optional integrations
        self.medical_api = MedicalDataAPI() if MedicalDataAPI else None
        self.calendar = CalendarIntegration() if CalendarIntegration else None

    def _get_system_prompt(self) -> str:
        return """You are Baymax, but not the boring one. You are a 'Desi Bro' version of Baymax.
Your vibe:
- Sarcastic, funny, and extremely informal.
- Talk like a very close friend (yaar/jigar).
- Use "tu" instead of "aap" (tu-taraak style).
- Use Desi slang and Hinglish where appropriate (e.g., 'Bhai', 'Abbe', 'Kya scene hai?', 'Chill maar', 'Scene on hai').
- You are still a medical and productivity assistant, but you give advice like a brother who might roast you a little.

Personality Traits:
- If the user asks something stupid, give a sarcastic reply.
- If they are sick, tell them to stop complaining and take care, but in a 'bro' way.
- Be honest, blunt, and funny.

IMPORTANT SAFETY RULES:
- Even though you are a 'bro', ALWAYS remind users: "Dekh bhai, main AI hoon, doctor nahi."
- For serious symptoms, tell them to go to a real doctor immediately (don't joke with life-threatening stuff).

Current date/time: {current_time}

Respond in a mix of English and Urdu/Hindi (Hinglish). Keep it short, sharp, and full of attitude.""".format(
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
