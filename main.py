import asyncio
import logging
from aiogram import Bot, Dispatcher
from config import BOT_TOKEN, LOG_FORMAT
from database.connection import engine, Base
from handlers import onboarding

# Настраиваем вывод логов в консоль
logging.basicConfig(level=logging.INFO, format=LOG_FORMAT)
logger = logging.getLogger(__name__)

async def main():
    # 1. Сначала автоматически создаем базу данных и таблицы, если их еще нет
    logger.info("Проверка и создание локальной базы данных...")
    Base.metadata.create_all(bind=engine)
    logger.info("База данных готова к работе!")
    
    # 2. Инициализируем самого бота и его главный диспетчер
    logger.info("Запуск Telegram-бота...")
    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher()
    
    # 3. Подключаем роутер с хэндлерами (команда /start и кнопки), который мы создали в handlers/onboarding.py
    dp.include_router(onboarding.router)
    
    logger.info("Бот успешно запущен и готов принимать сообщения от студентов!")
    
    # 4. Включаем постоянный опрос серверов Telegram (Polling)
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.info("Бот принудительно остановлен.")