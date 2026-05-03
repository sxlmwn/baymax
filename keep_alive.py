import os
import subprocess
import sys
import time


def run_bot():
    print("🚀 Starting Baymax Guard (Keep-Alive)...")
    while True:
        print(f"🤖 Launching Baymax Bot at {time.ctime()}...")
        # Start the bot process
        process = subprocess.Popen([sys.executable, "discord_bot.py"])

        # Wait for the process to finish (or crash)
        process.wait()

        print("⚠️  Bot stopped or crashed! Restarting in 5 seconds...")
        time.sleep(5)


if __name__ == "__main__":
    # Make sure we are in the right directory
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    run_bot()
