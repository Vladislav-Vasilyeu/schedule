# main.py
import asyncio
import logging
from aiogram import Bot, Dispatcher
from config import BOT_TOKEN, LOG_FORMAT
from database.connection import engine, Base, SessionLocal
from database.models import Faculty, Group 
from handlers import onboarding, admin, common

logging.basicConfig(level=logging.INFO, format=LOG_FORMAT)
logger = logging.getLogger(__name__)

def init_basic_data():
    """Автоматически создает факультет и группу, если база пустая"""
    with SessionLocal() as db:
        # Проверяем, есть ли уже факультет ФИТ
        fit = db.query(Faculty).filter_by(name="ФИТ").first()
        if not fit:
            logger.info("База пуста. Создаем факультет ФИТ...")
            fit = Faculty(name="ФИТ")
            db.add(fit)
            db.commit()
            db.refresh(fit)

        # Проверяем, есть ли Группа 1
        group = db.query(Group).filter_by(faculty_id=fit.id, group_number="1").first()
        if not group:
            logger.info("Создаем базовую Группу 1 для 3 курса...")
            # Ставим 3 курс по умолчанию
            group = Group(faculty_id=fit.id, course=3, group_number="1")
            db.add(group)
            db.commit()
            logger.info("Базовые данные успешно добавлены!")

async def main():
    logger.info("Проверка и создание локальной базы данных...")
    Base.metadata.create_all(bind=engine)
    logger.info("База данных готова к работе!")
    
    # 👈 Вызываем заполнение базовых групп сразу после создания таблиц
    init_basic_data()
    
    logger.info("Запуск Telegram-бота...")
    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher()
    
    dp.include_router(admin.router)
    dp.include_router(common.router)
    dp.include_router(onboarding.router)
    
    logger.info("Бот успешно запущен и готов принимать сообщения от студентов!")
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.info("Бот принудительно остановлен.")