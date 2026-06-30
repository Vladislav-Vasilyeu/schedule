# services/schedule_service.py
from datetime import datetime

def get_current_week_type() -> int:
    """
    Определяет тип текущей недели.
    Возвращает:
    1 — Числитель (нечетная неделя по календарю)
    2 — Знаменатель (четная неделя по календарю)
    """
    # Получаем порядковый номер текущей недели в году (1-53)
    current_week = datetime.now().isocalendar()[1]
    
    # В БГТУ обычно нечетные недели года — это числитель, четные — знаменатель
    if current_week % 2 != 0:
        return 1  # Числитель
    else:
        return 2  # Знаменатель

def get_week_type_name(week_type: int) -> str:
    """Возвращает текстовое название типа недели"""
    if week_type == 1:
        return "Числитель"
    elif week_type == 2:
        return "Знаменатель"
    return "Каждая неделя"