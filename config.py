import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

BASE_DIR = Path(__file__).resolve().parent

# Bot configuration
BOT_TOKEN = os.getenv("BOT_TOKEN", "8127811039:AAGePPWoGPMxXq47_Ld6ncQg6_5mqdeZjXQ")

# Твой Telegram ID (пока просто цифры для примера)
ADMIN_IDS = [int(x.strip()) for x in os.getenv("ADMIN_IDS", "1325291643").split(",")]

# База данных создастся сама в виде файла прямо в папке проекта
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{BASE_DIR}/university_bot.db")

LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

print(f"✅ Config loaded. Using DB: {DATABASE_URL.split('///')[-1] if 'sqlite' in DATABASE_URL else DATABASE_URL}")