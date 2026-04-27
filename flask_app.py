from flask import Flask, render_template, request, jsonify, session
from dotenv import load_dotenv
import os
from datetime import datetime
from llm_engine import OpenRouterEngine
from memory import ConversationMemory
from medical_data import MedicalDataAPI
from calendar_integration import CalendarIntegration

load_dotenv()

app = Flask(__name__)
app.secret_key = os.urandom(24)

# Initialize services
llm = OpenRouterEngine()
memory = ConversationMemory()
medical_api = MedicalDataAPI()
calendar = CalendarIntegration()

@app.route('/')
def index():
    """Main chat page"""
    return render_template('index.html')

@app.route('/api/start-chat', methods=['POST'])
def start_chat():
    """Start new conversation"""
    user_id = request.json.get('user_id', 'web_user')
    conv_id = memory.create_conversation(user_id, "Web Chat")
    session['conversation_id'] = conv_id
    return jsonify({"conversation_id": conv_id, "status": "ok"})

@app.route('/api/message', methods=['POST'])
def send_message():
    """Send message and get response"""
    try:
        data = request.json
        user_message = data.get('message', '').strip()
        conv_id = session.get('conversation_id')
        
        if not user_message or not conv_id:
            return jsonify({"error": "Invalid input"}), 400
        
        # Get conversation history
        history = memory.get_conversation_history(conv_id, limit=10)
        
        # Add user message
        memory.add_message(conv_id, "user", user_message)
        history.append({"role": "user", "content": user_message})
        
        # Get AI response
        response = llm.chat(history)
        
        # Store response
        memory.add_message(conv_id, "assistant", response)
        
        return jsonify({
            "response": response,
            "status": "ok"
        })
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/health/<symptom>', methods=['GET'])
def get_health_info(symptom):
    """Get medical info about symptom"""
    info = medical_api.get_symptom_info(symptom)
    emergency = medical_api.check_emergency_symptoms([symptom])
    
    return jsonify({
        "symptom": symptom,
        "info": info,
        "emergency": emergency
    })

@app.route('/api/schedule', methods=['GET'])
def get_schedule():
    """Get user's calendar"""
    events = calendar.get_upcoming_events(days_ahead=7)
    free_time = calendar.get_free_time(days_ahead=7)
    
    return jsonify({
        "events": events,
        "free_time": free_time
    })

@app.route('/api/tips/<category>', methods=['GET'])
def get_tips(category='general'):
    """Get wellness tips"""
    tips = medical_api.get_wellness_tips(category)
    return jsonify({"category": category, "tips": tips})

@app.route('/api/history', methods=['GET'])
def get_history():
    """Get conversation history"""
    conv_id = session.get('conversation_id')
    if not conv_id:
        return jsonify({"error": "No conversation"}), 400
    
    history = memory.get_conversation_history(conv_id, limit=50)
    return jsonify({"history": history})

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
