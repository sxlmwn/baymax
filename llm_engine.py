import os
from datetime import datetime
from typing import Dict, List, Optional

import requests
from dotenv import load_dotenv

load_dotenv(override=True)

try:
    from calendar_integration import CalendarIntegration
    from medical_data import MedicalDataAPI
except ImportError:
    MedicalDataAPI = None
    CalendarIntegration = None


class OpenRouterEngine:
    def __init__(self):
        self.api_key = os.getenv("OPENROUTER_API_KEY")
        # Using Gemini 1.5 Flash via OpenRouter - it's fast and often free/cheap
        self.model = os.getenv("OPENROUTER_MODEL", "google/gemini-flash-1.5")
        self.base_url = "https://openrouter.ai/api/v1"
        self.system_prompt = self._get_system_prompt()

        # Initialize optional integrations
        self.medical_api = MedicalDataAPI() if MedicalDataAPI else None
        self.calendar = CalendarIntegration() if CalendarIntegration else None

        if not self.api_key:
            print("⚠️  Warning: OPENROUTER_API_KEY not found in environment variables")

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

        # Add calendar context
        if self.calendar and self.calendar.available:
            try:
                context += "\n" + self.calendar.get_context_for_ai()
            except:
                pass

        # Add medical context if recent health question
        if self.medical_api and messages:
            last_message = messages[-1]["content"].lower()
            health_keywords = [
                "symptom",
                "sick",
                "hurt",
                "pain",
                "health",
                "medical",
                "doctor",
                "fever",
                "cough",
                "medicine",
            ]
            if any(keyword in last_message for keyword in health_keywords):
                context += "\n[Medical context available for this query]"

        return context

    def chat(self, messages: List[Dict[str, str]]) -> str:
        """
        Send messages to OpenRouter API and get response.
        """
        if not self.api_key:
            return (
                "❌ API Key missing. Please add OPENROUTER_API_KEY to your .env file."
            )

        # Enhance system prompt with real-time context
        enhanced_system = self.system_prompt + self._enhance_context(messages)

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://github.com/baymax-ai",
            "X-Title": "Baymax Assistant",
        }

        payload = {
            "model": self.model,
            "messages": [{"role": "system", "content": enhanced_system}, *messages],
            "temperature": 0.7,
            "max_tokens": 1024,
        }

        try:
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json=payload,
                timeout=30,
            )
            response.raise_for_status()
            data = response.json()
            return data["choices"][0]["message"]["content"]

        except Exception as e:
            return f"❌ API Error: {str(e)}. Please check your API key and connection."

    def health_check(self) -> bool:
        """Test if API connection works"""
        if not self.api_key:
            return False
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            }
            response = requests.get(
                f"{self.base_url}/models", headers=headers, timeout=10
            )
            return response.status_code == 200
        except:
            return False
