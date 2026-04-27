from flask import Flask, request
from twilio.rest import Client
from twilio.twiml.messaging_response import MessagingResponse
import os
from dotenv import load_dotenv
from llm_engine import OpenRouterEngine
from memory import ConversationMemory
from medical_data import MedicalDataAPI

load_dotenv()

app = Flask(__name__)

# Initialize Twilio
ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID")
AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN")
WHATSAPP_NUMBER = os.getenv("TWILIO_WHATSAPP_NUMBER", "whatsapp:+14155552671")

if ACCOUNT_SID and AUTH_TOKEN:
    twilio_client = Client(ACCOUNT_SID, AUTH_TOKEN)
else:
    twilio_client = None

# Initialize Baymax services
llm = OpenRouterEngine()
memory = ConversationMemory()
medical_api = MedicalDataAPI()

# Track conversations
whatsapp_conversations = {}

@app.route('/whatsapp', methods=['POST'])
def whatsapp_webhook():
    """Handle incoming WhatsApp messages"""
    from_number = request.values.get('From')
    message_body = request.values.get('Body', '').strip()
    
    # Create conversation if needed
    if from_number not in whatsapp_conversations:
        whatsapp_conversations[from_number] = memory.create_conversation(
            from_number,
            f"WhatsApp - {from_number}"
        )
    
    conv_id = whatsapp_conversations[from_number]
    
    # Handle special commands
    if message_body.lower().startswith('health '):
        symptom = message_body[7:].strip()
        info = medical_api.get_symptom_info(symptom)
        response = f"🏥 *{symptom.title()}*\n"
        for key, value in info.items():
            if isinstance(value, list):
                response += f"*{key.upper()}:* " + ", ".join(value) + "\n"
            else:
                response += f"*{key.upper()}:* {value}\n"
    
    elif message_body.lower() == 'tips':
        tips = medical_api.get_wellness_tips('general')
        response = "💪 *Wellness Tips*\n"
        for i, tip in enumerate(tips, 1):
            response += f"{i}. {tip}\n"
    
    elif message_body.lower() == 'help':
        response = """🤖 *BAYMAX - AI Medical Assistant*

*How to use:*
• Send any message to chat
• Type "health <symptom>" for medical info
• Type "tips" for wellness tips

*Examples:*
• What's a healthy diet?
• health headache
• tips

⚠️ For emergencies, call 911!"""
    
    else:
        # Get conversation history
        history = memory.get_conversation_history(conv_id, limit=5)
        
        # Add user message
        memory.add_message(conv_id, "user", message_body)
        history.append({"role": "user", "content": message_body})
        
        # Get AI response
        response = llm.chat(history)
        
        # Store response
        memory.add_message(conv_id, "assistant", response)
    
    # Create response
    resp = MessagingResponse()
    
    # Twilio has character limits, so truncate if needed
    if len(response) > 1600:
        response = response[:1600] + "\n..."
    
    resp.message(response)
    
    return str(resp)

@app.route('/whatsapp/send', methods=['POST'])
def send_whatsapp_message():
    """Send WhatsApp message (optional endpoint for testing)"""
    if not twilio_client:
        return {"error": "Twilio not configured"}, 400
    
    to_number = request.json.get('to')
    message_text = request.json.get('message')
    
    try:
        message = twilio_client.messages.create(
            from_=WHATSAPP_NUMBER,
            to=f"whatsapp:{to_number}",
            body=message_text
        )
        return {"status": "sent", "sid": message.sid}
    except Exception as e:
        return {"error": str(e)}, 500

@app.route('/whatsapp/status', methods=['GET'])
def whatsapp_status():
    """Check WhatsApp bot status"""
    status = "✅ WhatsApp bot is running"
    if not twilio_client:
        status = "⚠️ Twilio not configured"
    
    return {
        "status": status,
        "webhook": "/whatsapp",
        "active_conversations": len(whatsapp_conversations)
    }

def run_whatsapp_bot(port=5001):
    """Start WhatsApp bot"""
    if not ACCOUNT_SID or not AUTH_TOKEN:
        print("⚠️  Twilio credentials not found in .env")
        print("   Configure TWILIO_ACCOUNT_SID and TWILIO_AUTH_TOKEN to enable WhatsApp bot")
        return
    
    print(f"🤖 WhatsApp Bot starting on port {port}")
    print(f"   Webhook: http://localhost:{port}/whatsapp")
    app.run(port=port, debug=False)

if __name__ == "__main__":
    run_whatsapp_bot()
