import os
from dotenv import load_dotenv

load_dotenv()

# Minimum score before a deal is saved (and later, sent to Telegram)
MIN_DEAL_SCORE = int(os.getenv("MIN_DEAL_SCORE", "60"))