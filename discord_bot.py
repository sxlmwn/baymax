import os

import discord
from discord.ext import commands
from dotenv import load_dotenv

from llm_engine import OpenRouterEngine
from medical_data import MedicalDataAPI
from memory import ConversationMemory

load_dotenv(override=True)

# Initialize
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

llm = OpenRouterEngine()
memory = ConversationMemory()
medical_api = MedicalDataAPI()

# Track user conversations
user_conversations = {}


@bot.event
async def on_ready():
    await bot.change_presence(
        status=discord.Status.online,
        activity=discord.Activity(
            type=discord.ActivityType.watching, name="your health 🏥"
        ),
    )
    print(f"🤖 Baymax Discord Bot logged in as {bot.user}")
    print(f"✅ Ready to help on Discord!")


@bot.event
async def on_message(message):
    # Ignore bot's own messages
    if message.author == bot.user:
        return

    print(f"DEBUG: Received message from {message.author}: {message.content}")

    # Respond to mentions, DMs, or messages in a channel named 'baymax'
    is_dm = isinstance(message.channel, discord.DMChannel)
    is_baymax_channel = (
        hasattr(message.channel, "name") and "baymax" in message.channel.name.lower()
    )

    if bot.user.mentioned_in(message) or is_dm or is_baymax_channel:
        print(f"DEBUG: Triggered response for message: {message.content}")
        async with message.channel.typing():
            user_id = str(message.author.id)

            # Create or get conversation
            if user_id not in user_conversations:
                user_conversations[user_id] = memory.create_conversation(
                    user_id, f"Discord - {message.author.name}"
                )

            conv_id = user_conversations[user_id]

            # Get message content (remove bot mention)
            content = (
                message.content.replace(f"<@{bot.user.id}>", "")
                .replace(f"<@!{bot.user.id}>", "")
                .strip()
            )

            # Handle special commands
            if content.lower().startswith("health "):
                symptom = content[7:].strip()
                info = medical_api.get_symptom_info(symptom)
                response = f"🏥 **{symptom.title()}**\n"
                for key, value in info.items():
                    if isinstance(value, list):
                        response += f"**{key.upper()}**: " + ", ".join(value) + "\n"
                    else:
                        response += f"**{key.upper()}**: {value}\n"

            elif content.lower() == "tips":
                tips = medical_api.get_wellness_tips("general")
                response = "💪 **Wellness Tips**\n"
                for i, tip in enumerate(tips, 1):
                    response += f"{i}. {tip}\n"

            else:
                # Get conversation history
                history = memory.get_conversation_history(conv_id, limit=5)

                # Add current message
                memory.add_message(conv_id, "user", content)
                history.append({"role": "user", "content": content})

                # Get AI response
                response = llm.chat(history)

                # Store response
                memory.add_message(conv_id, "assistant", response)

            # Send response (Discord has 2000 char limit)
            if len(response) > 1990:
                response = response[:1990] + "..."

            await message.reply(response)

    await bot.process_commands(message)


@bot.command(name="baymax_help")
async def baymax_help_cmd(ctx):
    """Show help message"""
    help_text = """
🤖 **Baymax Discord Bot** - Your AI Medical & Productivity Assistant

**How to use:**
• Mention me in any message to chat: `@Baymax Hi, how are you?`

**Special commands:**
• `@Baymax health headache` - Get symptom info
• `@Baymax tips` - Get wellness tips
• `@Baymax schedule` - View your schedule

**Example:**
```
@Baymax What's a healthy breakfast?
@Baymax health fever
@Baymax tips
```

📝 I remember our conversations, so just keep chatting!
⚠️ For medical emergencies, call 911!
    """
    await ctx.send(help_text)


@bot.command(name="ping")
async def ping(ctx):
    """Check bot status"""
    await ctx.send(f"🤖 Baymax is online! Ping: {round(bot.latency * 1000)}ms")


def run_discord_bot():
    """Start the Discord bot"""
    token = os.getenv("DISCORD_TOKEN")
    if not token:
        print("❌ DISCORD_TOKEN not found in .env")
        return

    bot.run(token)


if __name__ == "__main__":
    run_discord_bot()
