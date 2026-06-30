# parser/pdf_parser.py
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

import pdfplumber
from database.connection import SessionLocal
from database.models import Faculty, Group, Schedule

def clean_text(text):
    """Очищает текст от лишних пробелов и переносов строк"""
    if not text:
        return ""
    return " ".join(str(text).split()).strip()

def detect_day_of_week(day_cell: str) -> int:
    """Улучшенное определение дня недели"""
    day_cell = clean_text(day_cell).lower()
    day_map = {
        'понедельник': 1, 'пн': 1,
        'вторник': 2, 'вт': 2,
        'среда': 3, 'ср': 3,
        'четверг': 4, 'чт': 4,
        'пятница': 5, 'пт': 5,
        'суббота': 6, 'сб': 6,
    }
    for key, day_num in day_map.items():
        if key in day_cell:
            return day_num
    return None

def parse_and_save_schedule(file_path: str):
    print(f"🔥 Начинаем полный парсинг расписания: {file_path}")
    
    with pdfplumber.open(file_path) as pdf:
        with SessionLocal() as db:
            # Гарантируем наличие факультета
            faculty = db.query(Faculty).filter_by(name="ФИТ").first()
            if not faculty:
                faculty = Faculty(name="ФИТ")
                db.add(faculty)
                db.commit()
                db.refresh(faculty)

            # Очищаем старое расписание перед перезаписью, чтобы не дублировать
            db.query(Schedule).delete()
            db.commit()

            # Обрабатываем каждую страницу PDF
            for page_num, page in enumerate(pdf.pages, start=1):
                tables = page.extract_tables()
                if not tables:
                    continue
                
                table = tables[0]
                
                # Ищем строку заголовка групп (обычно Строка 1)
                header_row = None
                header_index = 1
                for idx, row in enumerate(table[:3]):
                    if 'Дни' in row or 'Часы' in row:
                        header_row = row
                        header_index = idx
                        break
                
                if not header_row:
                    continue

                # Создаем карту групп: {индекс_столбца: объект_группы_в_бд}
                group_mapping = {}
                current_group_name = None
                
                for col_idx, cell in enumerate(header_row):
                    cell_text = clean_text(cell)
                    if cell_text in ['Дни', 'Часы', '']:
                        # Если ячейка пустая, возможно это второй столбец предыдущей группы (2 подгруппа)
                        if current_group_name and col_idx < len(header_row) - 2:
                            group_mapping[col_idx] = current_group_name
                        continue
                    
                    # Нашли название группы (например, "ИСиТ 1" или "ПИ 6")
                    # Вытаскиваем только номер (последний символ строки)
                    group_num = cell_text.split()[-1]
                    current_group_name = cell_text
                    
                    # Находим или создаем группу в БД
                    group = db.query(Group).filter_by(faculty_id=faculty.id, course=3, group_number=group_num).first()
                    if not group:
                        group = Group(faculty_id=faculty.id, course=3, group_number=group_num)
                        db.add(group)
                        db.commit()
                        db.refresh(group)
                    
                    group_mapping[col_idx] = current_group_name
                    # Соседний правый столбец тоже относится к этой группе (подгруппа 2)
                    group_mapping[col_idx + 1] = current_group_name

                # Текущий день недели по умолчанию
                current_day = 1
                
                # Построчно парсим сами пары (начиная со строки после хедера)
                for row in table[header_index + 1:]:
                    if not row or len(row) < 3:
                        continue
                        
                    # Определяем день недели (улучшенная версия)
                    day_cell = row[0] if len(row) > 0 else ""
                    detected_day = detect_day_of_week(day_cell)
                    if detected_day:
                        current_day = detected_day

                    # Определяем время пары
                    time_slot = clean_text(row[1])
                    if not time_slot or time_slot == '-':
                        continue

                    # Проходим по столбцам с парами для групп
                    for col_idx, cell_content in enumerate(row):
                        if col_idx not in group_mapping:
                            continue
                            
                        cell_text = clean_text(cell_content)
                        if not cell_text or cell_text == '-':
                            continue
                        
                        # Пропускаем общие факультативы, если там нет конкретики, или обрабатываем их
                        if "Физическая культура" in cell_text:
                            continue

                        # Определяем подгруппу по столбцу (обычно четный/нечетный индекс относительно начала группы)
                        # Но надежнее парсить текст или делить пополам. Для начала ставим 0 (вся группа)
                        subgroup = 0
                        
                        # Определяем тип недели (I - числитель, II - знаменатель)
                        week_type = 0 # 0 - каждая неделя
                        if cell_text.startswith('I '):
                            week_type = 1
                            cell_text = cell_text[2:]
                        elif cell_text.startswith('II '):
                            week_type = 2
                            cell_text = cell_text[3:]

                        # Получаем номер группы из маппинга
                        g_name = group_mapping[col_idx]
                        g_num = g_name.split()[-1]
                        group_obj = db.query(Group).filter_by(faculty_id=faculty.id, course=3, group_number=g_num).first()

                        # Сохраняем пару в базу данных
                        new_lesson = Schedule(
                            group_id=group_obj.id,
                            day_of_week=current_day,
                            time_slot=time_slot,
                            subject=cell_text,
                            week_type=week_type,
                            subgroup=subgroup
                        )
                        db.add(new_lesson)
                
                db.commit()
                print(f"Страница {page_num} успешно занесена в базу данных!")

    print("🚀 Расписание успешно загружено в БД!")

if __name__ == "__main__":
    parse_and_save_schedule("3k2s-2025-2026.pdf")