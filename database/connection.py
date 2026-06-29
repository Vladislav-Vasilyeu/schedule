from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from config import DATABASE_URL

# Настраиваем движок базы данных
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})

# Настройка для создания сессий (запросов к БД)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Базовый класс, от которого будут строиться таблицы
Base = declarative_base()