import os
from dotenv import load_dotenv

load_dotenv()

# Minimum score before a deal is saved (and later, sent to Telegram)
MIN_DEAL_SCORE = int(os.getenv("MIN_DEAL_SCORE", "60"))
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")
MIN_ALERT_SCORE = int(os.getenv("MIN_ALERT_SCORE", "75"))