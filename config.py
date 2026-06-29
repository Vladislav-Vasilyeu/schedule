import os
from pathlib import Path

# Путь к папке твоего проекта
BASE_DIR = Path(__file__).resolve().parent

# Токен твоего бота (пока можно оставить пустую строку, он нам сейчас не нужен)
BOT_TOKEN = "8127811039:AAGePPWoGPMxXq47_Ld6ncQg6_5mqdeZjXQ"

# Твой Telegram ID (пока просто цифры для примера)
ADMIN_IDS = [1325291643]

# База данных создастся сама в виде файла прямо в папке проекта
DATABASE_URL = f"sqlite:///{BASE_DIR}/university_bot.db"

LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"