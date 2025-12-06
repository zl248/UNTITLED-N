from aiogram import Router, types
from aiogram.filters import Command
import db

router = Router()


@router.message(Command("help"))
async def help_command(msg: types.Message):
    """Довідка по командам"""
    user = await db.get_user(msg.from_user.id)
    
    if not user:
        text = """
*Довідка по командам*

/start - Почати реєстрацію
/help - Ця довідка

Спочатку пройдіть реєстрацію командою /start
"""
    else:
        if len(user) >= 9:
            role = user[6]
        else:
            role = user[5]
        
        if role == "admin":
            text = """
*Довідка для адміністратора*

/admin - Адміністраторське меню
/student - Пройти тест (якщо потрібно)

*Основні функції:*
📚 Дисципліни - створення та управління дисциплінами
👥 Користувачі - перегляд всіх користувачів
➕ Додати вчителя - призначити вчителя за тегом
👨‍💼 Додати адміна - призначити адміністратора за ID
"""
        elif role == "teacher":
            text = """
*Довідка для вчителя*

/teacher - Меню вчителя
/student - Пройти тест (якщо потрібно)

*Основні функції:*
📝 Мої тести - перегляд створених тестів
➕ Створити тест - створення нового тесту
📊 Результати - перегляд результатів студентів
"""
        else:
            text = """
*Довідка для студента*

/student - Пройти тест

*Основні функції:*
📚 Вибір дисципліни - виберіть предмет
📝 Вибір тесту - виберіть тест за предметом
✏️ Проходження тесту - відповідайте на всі питання
📊 Мої результати - перегляд своїх оцінок
🏆 Рейтинги - перегляд рейтингів студентів
"""
    
    await msg.answer(text, parse_mode="Markdown")


@router.message(Command("commands"))
async def commands_list(msg: types.Message):
    """Повний список команд"""
    user = await db.get_user(msg.from_user.id)
    
    text = """
*Всі доступні команди*

*Основні:*
/start - Почати реєстрацію
/help - Довідка по командам
/commands - Повний список команд

*Для адміністраторів:*
/admin - Адміністраторське меню

*Для вчителів:*
/teacher - Меню вчителя

*Для студентів:*
/student - Пройти тест

*Інші:*
"""
    
    if not user:
        text += "/start - Зареєструватися"
    else:
        text += "(немає додаткових команд)"
    
    await msg.answer(text, parse_mode="Markdown")
