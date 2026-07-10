import os

from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN", "")
ADMIN_IDS = [int(item.strip()) for item in os.getenv("ADMIN_IDS", "").split(",") if item.strip()]
DB_PATH = os.getenv("DB_PATH", "database/zyro.db")
