# 🤖 Baymax - Medical & Productivity AI Assistant

A multi-platform AI chatbot inspired by Baymax from Big Hero 6. Available on **CLI, Web, Discord, and WhatsApp**. Helps with medical questions, productivity tasks, and daily wellness using the OpenRouter API.

## 🚀 Quick Start (5 minutes)

### Prerequisites
- Python 3.10+
- **Required**: OpenRouter API key ([free here](https://openrouter.ai))
- **Optional**: Discord token, Twilio WhatsApp credentials

### Setup

1. **Clone/Setup**
```bash
cd /home/berlin/Zed/N
```

2. **Add your API key to `.env`**
```bash
nano .env
# Replace: your_openrouter_api_key_here
# With: sk-or-v1-...your_actual_key...
```

3. **Run Baymax**
```bash
# Use the launcher to pick interface:
python launcher.py

# Or run specific interface:
./run.sh                    # CLI
python flask_app.py         # Web (http://localhost:5000)
python discord_bot.py       # Discord
python whatsapp_bot.py      # WhatsApp
```

## 📁 Project Structure

```
N/
├── baymax_cli.py          # 💻 CLI interface
├── flask_app.py           # 🌐 Web interface
├── discord_bot.py         # 💬 Discord bot
├── whatsapp_bot.py        # 📱 WhatsApp bot
├── launcher.py            # 🚀 Multi-launcher
├── llm_engine.py          # AI engine (OpenRouter)
├── memory.py              # Conversation storage
├── medical_data.py        # Medical APIs
├── calendar_integration.py # Calendar sync
├── templates/index.html   # Web UI
├── requirements.txt       # Dependencies
├── .env                   # API keys (DO NOT COMMIT)
└── .gitignore            # Protects .env
```

## 🎯 Features

### All Interfaces
✅ **Chat with Baymax** - Multi-turn conversations with memory  
✅ **Medical Info** - Symptom checker, emergency detection  
✅ **Wellness Tips** - Sleep, nutrition, stress management  
✅ **Calendar Integration** - Schedule-aware context  
✅ **Persistent Memory** - Remember previous conversations  

### CLI (`python baymax_cli.py`)
- Direct terminal chat
- `health <symptom>` - Medical info
- `schedule` - View calendar
- `tips` - Wellness recommendations

### Web (`python flask_app.py`)
- Beautiful chat interface
- Quick command buttons
- Runs on http://localhost:5000

### Discord Bot (`python discord_bot.py`)
- Mention @Baymax to chat
- Works in any Discord server
- Requires: DISCORD_TOKEN in .env

### WhatsApp Bot (`python whatsapp_bot.py`)
- Message Baymax on WhatsApp
- Runs on port 5001
- Requires: Twilio credentials in .env

## 🔧 Configuration

### Required
```bash
OPENROUTER_API_KEY=sk-or-v1-...  # From https://openrouter.ai
OPENROUTER_MODEL=openai/gpt-5-chat
```

### Optional (for Discord)
```bash
DISCORD_TOKEN=your-discord-bot-token  # From Discord Developer Portal
```

### Optional (for WhatsApp)
```bash
TWILIO_ACCOUNT_SID=your-account-sid
TWILIO_AUTH_TOKEN=your-auth-token
TWILIO_WHATSAPP_NUMBER=whatsapp:+1234567890
```

## 📝 Usage Examples

### CLI
```
You: What's a healthy breakfast?
Baymax: A healthy breakfast includes proteins, whole grains...

You: health headache
Baymax: [Shows symptom info, causes, remedies]

You: schedule
Baymax: [Shows upcoming calendar events]
```

### Web
Visit `http://localhost:5000` in your browser

### Discord
```
@Baymax What should I eat for lunch?
@Baymax health fever
@Baymax tips
```

### WhatsApp
Send any message to the WhatsApp number

## ⚠️ Medical Disclaimer

Baymax is an **AI assistant, NOT a replacement for doctors**:
- 🏥 See a doctor for serious symptoms
- 🚨 Call 911 for emergencies
- 🧑‍⚕️ Always verify medical advice with professionals

## 🐛 Troubleshooting

| Problem | Solution |
|---------|----------|
| "API key not found" | Add your key to `.env` (don't commit it!) |
| "Connection error" | Check internet, verify API key at https://openrouter.ai |
| "Discord bot not responding" | Ensure bot has message content intent enabled |
| "Database errors" | Delete `baymax_memory.db` and restart |
| "Port 5000 already in use" | Change port in `flask_app.py` or kill other process |

## 🚀 Deployment

### Local Testing
```bash
python launcher.py  # Choose interface
```

### Production
```bash
# Run web app with gunicorn
gunicorn -w 4 flask_app.py

# Docker (optional - create Dockerfile)
docker build -t baymax .
docker run -p 5000:5000 -e OPENROUTER_API_KEY=... baymax
```

## 📚 Tech Stack

- **Backend**: Python 3.10+, Flask
- **LLM**: OpenRouter API (GPT, Llama, etc.)
- **Database**: SQLite3
- **Bots**: discord.py, Twilio
- **Frontend**: Vanilla JavaScript, HTML/CSS

## 📞 Support

1. Check your `.env` file has all required keys
2. Verify internet connection
3. Test API key: `curl https://openrouter.ai/api/v1/models -H "Authorization: Bearer YOUR_KEY"`
4. Check logs for errors
5. Delete `.db` files and restart if needed

## 🎉 What's Next?

- [ ] Add voice integration (speech-to-text)
- [ ] Google Calendar authentication
- [ ] Medication database integration
- [ ] User profiles & preferences
- [ ] Analytics & conversation insights

---

**Made with ❤️ by Copilot**  
*Inspired by Baymax from Big Hero 6* 🏥
