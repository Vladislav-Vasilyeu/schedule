# keyboards/inline.py
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types import InlineKeyboardMarkup

def get_faculties_keyboard(faculties: list) -> InlineKeyboardMarkup:
    """Генерирует кнопки выбора факультета"""
    builder = InlineKeyboardBuilder()
    for faculty in faculties:
        builder.button(text=faculty.name, callback_data=f"fac_{faculty.id}")
    builder.adjust(2) # По 2 кнопки в ряд
    return builder.as_markup()

def get_courses_keyboard(faculty_id: int) -> InlineKeyboardMarkup:
    """Генерирует кнопки выбора курса (1-4)"""
    builder = InlineKeyboardBuilder()
    for course in [1, 2, 3, 4]:
        builder.button(text=f"{course} Курс", callback_data=f"course_{faculty_id}_{course}")
    builder.adjust(2)
    return builder.as_markup()

def get_groups_keyboard(groups: list) -> InlineKeyboardMarkup:
    """Генерирует кнопки для динамического списка групп"""
    builder = InlineKeyboardBuilder()
    for group in groups:
        builder.button(text=f"Группа {group.group_number}", callback_data=f"setgroup_{group.id}")
    builder.adjust(3) # По 3 кнопки в ряд
    return builder.as_markup()

def get_subgroups_keyboard() -> InlineKeyboardMarkup:
    """Генерирует кнопки выбора подгруппы"""
    builder = InlineKeyboardBuilder()
    builder.button(text="1 подгруппа", callback_data="sub_1")
    builder.button(text="2 подгруппа", callback_data="sub_2")
    builder.button(text="Вся группа вместе", callback_data="sub_0")
    builder.adjust(2)
    return builder.as_markup()

def get_main_menu_keyboard() -> InlineKeyboardMarkup:
    """Главное меню после регистрации — выбор дня недели"""
    builder = InlineKeyboardBuilder()
    
    # Кнопки для каждого учебного дня
    days = [
        ("Понедельник", "day_1"),
        ("Вторник", "day_2"),
        ("Среда", "day_3"),
        ("Четверг", "day_4"),
        ("Пятница", "day_5"),
        ("Суббота", "day_6"),
    ]
    
    for text, callback_data in days:
        builder.button(text=text, callback_data=callback_data)
        
    builder.adjust(2) # Выводим по 2 кнопки в ряд
    return builder.as_markup()

def get_back_to_menu_keyboard() -> InlineKeyboardMarkup:
    """Кнопка возврата в главное меню из расписания"""
    builder = InlineKeyboardBuilder()
    builder.button(text="⬅️ Назад к дням недели", callback_data="back_to_days")
    return builder.as_markup()