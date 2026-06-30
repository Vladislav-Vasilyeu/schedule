# handlers/admin.py
from aiogram import Router, F, types
from aiogram.filters import Command
from config import ADMIN_IDS
from database.connection import SessionLocal
from database.models import Group, Schedule

router = Router()

@router.message(Command("admin"))
async def cmd_admin(message: types.Message):
    """Проверяет права и выводит инструкцию для админа"""
    if message.from_user.id not in ADMIN_IDS:
        await message.answer("❌ У вас нет прав доступа к этой команде.")
        return

    await message.answer(
        "👋 Добро пожаловать в панель администратора!\n\n"
        "Чтобы добавить пару вручную, отправьте команду в формате:\n"
        "`/add_lesson номерГруппы | день(1-6) | время | название | неделя(0-все, 1-числ, 2-знам)`\n\n"
        "*Пример:*\n"
        "`/add_lesson 1 | 1 | 9.35-11.00 | лк Распределённые информ. системы | 0`",
        parse_mode="Markdown"
    )

@router.message(Command("add_lesson"))
async def process_add_lesson(message: types.Message):
    """Ручное добавление пары в базу данных"""
    if message.from_user.id not in ADMIN_IDS:
        return

    try:
        raw_text = message.text.replace("/add_lesson", "").strip()
        parts = [p.strip() for p in raw_text.split("|")]

        # Теперь требуем 6 параметров (добавилась подгруппа перед неделей)
        if len(parts) < 6:
            await message.answer(
                "❌ Неверный формат! Нужно 6 параметров через черту `|`.\n"
                "Формат: `группа | день | время | название | подгруппа(0-все, 1, 2) | неделя(0, 1, 2)`"
            )
            return

        group_num, day_str, time_slot, subject, subgroup_str, week_str = parts

        with SessionLocal() as db:
            group = db.query(Group).filter_by(group_number=group_num).first()
            if not group:
                await message.answer(f"❌ Группа '{group_num}' не найдена!")
                return

            new_lesson = Schedule(
                group_id=group.id,
                day_of_week=int(day_str),
                time_slot=time_slot,
                subject=subject,
                subgroup=int(subgroup_str),  # 👈 Теперь сохраняем подгруппу
                week_type=int(week_str)
            )
            db.add(new_lesson)
            db.commit()

        await message.answer(f"✅ Пара успешно добавлена для группы {group_num}!")

    except Exception as e:
        await message.answer(f"❌ Ошибка при добавлении: {str(e)}")