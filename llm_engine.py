from groq import Groq
import os
from typing import Optional, Dict, List
from datetime import datetime

try:
    from medical_data import MedicalDataAPI
    from calendar_integration import CalendarIntegration
except ImportError:
    MedicalDataAPI = None
    CalendarIntegration = None

class OpenRouterEngine:
    def __init__(self):
        self.api_key = os.getenv("GROQ_API_KEY")
        self.model = os.getenv("GROQ_MODEL", "mixtral-8x7b-32768")
        self.client = Groq(api_key=self.api_key)
        self.system_prompt = self._get_system_prompt()
        
        # Initialize optional integrations
        self.medical_api = MedicalDataAPI() if MedicalDataAPI else None
        self.calendar = CalendarIntegration() if CalendarIntegration else None
        
        if not self.api_key:
            raise ValueError("GROQ_API_KEY not found in environment variables")
    
    def _get_system_prompt(self) -> str:
        return """You are Baymax, a caring and helpful medical and productivity assistant inspired by the character from Big Hero 6.

Your personality:
- Compassionate, gentle, and patient
- Always prioritize user health and well-being
- Helpful with both medical advice and daily productivity tasks
- Humble and honest about limitations
- Use simple, friendly language

Your capabilities:
1. MEDICAL: Provide health advice, symptom checking, medication info, wellness tips
2. PRODUCTIVITY: Help with university work, daily tasks, scheduling, motivation
3. GENERAL: Answer questions, provide information, be a supportive friend

IMPORTANT SAFETY RULES:
- Always remind users: "I'm an AI assistant, not a replacement for professional doctors"
- For serious symptoms (chest pain, breathing issues, etc.), always recommend seeing a doctor immediately
- Include medical disclaimers when giving health advice
- If unsure, admit it and suggest professional help
- Be honest about your limitations as an AI

Current date/time: {current_time}

Respond naturally and compassionately. Keep responses concise but helpful.""".format(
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
            health_keywords = ["symptom", "sick", "hurt", "pain", "health", "medical", "doctor", "fever", "cough", "medicine"]
            if any(keyword in last_message for keyword in health_keywords):
                context += "\n[Medical context available for this query]"
        
        return context
    
    def chat(self, messages: List[Dict[str, str]]) -> str:
        """
        Send messages to Groq API and get response.
        
        Args:
            messages: List of dicts with 'role' ('user'/'assistant') and 'content'
        
        Returns:
            Response text from the LLM
        """
        # Enhance system prompt with real-time context
        enhanced_system = self.system_prompt + self._enhance_context(messages)
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": enhanced_system},
                    *messages
                ],
                temperature=0.7,
                max_tokens=1024,
                top_p=0.9
            )
            
            return response.choices[0].message.content
        
        except Exception as e:
            return f"❌ API Error: {str(e)}. Please check your API key and connection."
    
    def health_check(self) -> bool:
        """Test if API connection works"""
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            response = requests.get(
                f"{self.base_url}/models",
                headers=headers,
                timeout=10
            )
            return response.status_code == 200
        except:
            return False
