# handlers/common.py
from aiogram import Router, F, types
from database.connection import SessionLocal
from database.models import User, Schedule
from keyboards import inline
from services.schedule_service import get_current_week_type, get_week_type_name

router = Router()

@router.callback_query(F.data.startswith("day_"))
async def show_schedule_for_day(callback: types.CallbackQuery):
    day_num = int(callback.data.split("_")[1])
    
    days_names = {
        1: "Понедельник", 2: "Вторник", 3: "Среда", 
        4: "Четверг", 5: "Пятница", 6: "Суббота"
    }

    current_week_type = get_current_week_type()
    week_name = get_week_type_name(current_week_type)

    with SessionLocal() as db:
        user = db.query(User).filter_by(telegram_id=callback.from_user.id).first()
        
        if not user or not user.group_id:
            await callback.message.edit_text("⚠️ Сначала настройте свой профиль с помощью команды /start")
            await callback.answer()
            return

        # Исправленный фильтр без вызова ворнингов SQLAlchemy
        lessons = db.query(Schedule).filter(
            Schedule.group_id == user.group_id,
            Schedule.day_of_week == day_num,
            Schedule.week_type.in_([0, current_week_type]),
            Schedule.subgroup.in_([0, user.subgroup])
        ).order_by(Schedule.time_slot).all()

    response_text = f"📅 *Расписание на {days_names[day_num]}* ({week_name})\n\n"
    
    if not lessons:
        response_text += "🎉 Пар нет, можно отдыхать!"
    else:
        for index, lesson in enumerate(lessons, start=1):
            # Заменили опасные квадратные скобки на обычные маркеры
            type_tag = ""
            if lesson.week_type == 1: type_tag = " ⚡ (I неделя)"
            elif lesson.week_type == 2: type_tag = " 🌀 (II неделя)"
                
            response_text += f"{index}. *{lesson.time_slot}* — {lesson.subject}{type_tag}\n"

    await callback.message.edit_text(
        response_text,
        parse_mode="Markdown",
        reply_markup=inline.get_back_to_menu_keyboard()
    )
    await callback.answer()

@router.callback_query(F.data == "back_to_days")
async def back_to_days(callback: types.CallbackQuery):
    current_week_type = get_current_week_type()
    week_name = get_week_type_name(current_week_type)
    
    await callback.message.edit_text(
        f"📅 Выбери день недели (Сейчас: *{week_name}*):",
        parse_mode="Markdown",
        reply_markup=inline.get_main_menu_keyboard()
    )
    await callback.answer()