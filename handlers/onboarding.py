# handlers/onboarding.py
from aiogram import Router, F, types
from aiogram.filters import CommandStart
from database.connection import SessionLocal
from database.repositories import UserRepository, FacultyRepository, GroupRepository
from keyboards import inline

router = Router()

@router.message(CommandStart())
async def cmd_start(message: types.Message):
    """Ловит команду /start, создает юзера и предлагает выбрать факультет"""
    with SessionLocal() as db:
        # Регистрируем юзера, если его нет в системе
        UserRepository.get_or_create(db, message.from_user.id)
        faculties = FacultyRepository.get_all_faculties(db)
        
    if not faculties:
        await message.answer("Привет! В базе данных пока нет факультетов. Попроси администратора загрузить расписание.")
        return

    await message.answer(
        "Привет! Я бот расписания. Давай настроим твой профиль.\nВыбери свой факультет:",
        reply_markup=inline.get_faculties_keyboard(faculties)
    )

@router.callback_query(F.data.startswith("fac_"))
async def process_faculty_choice(callback: types.CallbackQuery):
    """Пользователь выбрал факультет -> показываем курсы"""
    faculty_id = int(callback.data.split("_")[1])
    await callback.message.edit_text(
        "Отлично! Теперь укажи свой курс:",
        reply_markup=inline.get_courses_keyboard(faculty_id)
    )
    await callback.answer()

@router.callback_query(F.data.startswith("course_"))
async def process_course_choice(callback: types.CallbackQuery):
    """Пользователь выбрал курс -> вытягиваем из БД группы для этого курса"""
    _, faculty_id, course = callback.data.split("_")
    
    with SessionLocal() as db:
        groups = GroupRepository.get_groups_by_course(db, int(faculty_id), int(course))
        
    if not groups:
        await callback.message.edit_text(
            f"На {course} курсе выбранного факультета пока нет активных групп. Попробуй позже."
        )
        await callback.answer()
        return

    await callback.message.edit_text(
        f"Выбери свою академическую группу:",
        reply_markup=inline.get_groups_keyboard(groups)
    )
    await callback.answer()

@router.callback_query(F.data.startswith("setgroup_"))
async def process_group_choice(callback: types.CallbackQuery):
    """Пользователь выбрал группу -> сохраняем её и спрашиваем подгруппу"""
    group_id = int(callback.data.split("_")[1])
    
    with SessionLocal() as db:
        UserRepository.update_user_group(db, callback.from_user.id, group_id=group_id)
        
    await callback.message.edit_text(
        "И последний шаг: выбери свою подгруппу (если лабораторные делятся):",
        reply_markup=inline.get_subgroups_keyboard()
    )
    await callback.answer()

@router.callback_query(F.data.startswith("sub_"))
async def process_subgroup_choice(callback: types.CallbackQuery):
    """Пользователь выбрал подгруппу -> настройка завершена!"""
    subgroup = int(callback.data.split("_")[1])
    
    with SessionLocal() as db:
        # Получаем текущего пользователя чтобы взять group_id
        user = UserRepository.get_or_create(db, callback.from_user.id)
        UserRepository.update_user_group(db, callback.from_user.id, group_id=user.group_id, subgroup=subgroup)

    await callback.message.edit_text(
        "🎉 Профиль успешно настроен!\n\n📅 Выбери день недели для просмотра расписания:",
        reply_markup=inline.get_main_menu_keyboard() # 👈 Меняем клавиатуру на главное меню
    )
    await callback.answer()