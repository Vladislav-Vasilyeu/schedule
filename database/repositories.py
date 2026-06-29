# database/repositories.py
from sqlalchemy.orm import Session
from database.models import User, Group, Faculty

class UserRepository:
    @staticmethod
    def get_or_create(db: Session, telegram_id: int) -> User:
        """Находит пользователя в БД или создает нового, если его нет"""
        user = db.query(User).filter(User.telegram_id == telegram_id).first()
        if not user:
            user = User(telegram_id=telegram_id)
            db.add(user)
            db.commit()
            db.refresh(user)
        return user

    @staticmethod
    def update_user_group(db: Session, telegram_id: int, group_id: int, subgroup: int = 0):
        """Обновляет группу и подгруппу пользователя"""
        user = db.query(User).filter(User.telegram_id == telegram_id).first()
        if user:
            user.group_id = group_id
            user.subgroup = subgroup
            db.commit()
            db.refresh(user)
        return user


class GroupRepository:
    @staticmethod
    def get_groups_by_course(db: Session, faculty_id: int, course: int) -> list[Group]:
        """Возвращает список групп для конкретного факультета и курса"""
        return db.query(Group).filter(
            Group.faculty_id == faculty_id, 
            Group.course == course
        ).order_by(Group.group_number).all()


class FacultyRepository:
    @staticmethod
    def get_all_faculties(db: Session) -> list[Faculty]:
        """Возвращает список всех факультетов вуза"""
        return db.query(Faculty).order_by(Faculty.name).all()