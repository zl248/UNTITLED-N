from aiogram import Router, types, F
from aiogram.filters import Command
import json
import random
import db

router = Router()

with open("questions.json", "r", encoding="utf-8") as f:
    QUESTIONS = json.load(f)

current_questions = {}


async def start_quiz(user_id, message_or_callback):
    user = await db.get_user(user_id)
    if not user:
        if hasattr(message_or_callback, 'answer'):
            await message_or_callback.answer("You are not registered. Use /start.")
        return False

    if len(user) >= 9:
        is_banned = user[8] == 1
    else:
        is_banned = user[6] == 1
    
    if is_banned:
        if hasattr(message_or_callback, 'answer'):
            await message_or_callback.answer("You are banned.")
        return False

    q = random.choice(QUESTIONS)
    
    inline_kb = types.InlineKeyboardMarkup(inline_keyboard=[
        [
            types.InlineKeyboardButton(text="A", callback_data=f"answer_{user_id}_A"),
            types.InlineKeyboardButton(text="B", callback_data=f"answer_{user_id}_B")
        ],
        [
            types.InlineKeyboardButton(text="C", callback_data=f"answer_{user_id}_C"),
            types.InlineKeyboardButton(text="D", callback_data=f"answer_{user_id}_D")
        ]
    ])
    
    question_text = f"{q['question']}\n\nA: {q['A']}\nB: {q['B']}\nC: {q['C']}\nD: {q['D']}"
    
    if isinstance(message_or_callback, types.CallbackQuery):
        await message_or_callback.message.edit_text(
            question_text,
            reply_markup=inline_kb
        )
    else:
        await message_or_callback.answer(
            question_text,
            reply_markup=inline_kb
        )

    current_questions[user_id] = q
    return True


@router.message(Command("quiz"))
async def quiz(msg: types.Message):
    await start_quiz(msg.from_user.id, msg)


@router.message(Command("rating"))
async def rating(msg: types.Message):
    r = await db.get_rating()
    text = "🏆 *Rating*\n\n"
    for i, row in enumerate(r, 1):
        text += f"{i}. {row[0]} {row[1]} — {row[2]} coins\n"
    await msg.answer(text)


@router.callback_query(F.data.startswith("answer_"))
async def answer_callback(callback: types.CallbackQuery):
    parts = callback.data.split("_")
    user_id = int(parts[1])
    selected_answer = parts[2]
    
    if callback.from_user.id != user_id:
        await callback.answer("Це не ваше питання!", show_alert=True)
        return
    
    user = await db.get_user(user_id)
    if not user:
        await callback.answer("Користувач не знайдений!", show_alert=True)
        return
    
    if user_id not in current_questions or current_questions[user_id] is None:
        await callback.answer("Питання не знайдено. Використайте /quiz для початку.", show_alert=True)
        return
    
    q = current_questions[user_id]
    correct = q["answer"]
    
    if len(user) >= 9:
        coins = user[5]
        streak = user[7]
    else:
        coins = 0
        streak = 0

    if selected_answer == correct:
        streak += 1
        bonus = (streak // 5) * 5
        coins += (30 + bonus)
        result = f"✅ Правильно! +{30 + bonus} монет!"
    else:
        streak = 0
        if coins >= 20:
            coins -= 20
        result = f"❌ Неправильно! Правильна відповідь: {correct}. -20 монет (не може бути менше 0)."

    await db.update_coins_and_streak(user_id, coins, streak)

    await callback.message.edit_text(
        f"{callback.message.text}\n\n{result}\nВаші монети: {coins}",
        reply_markup=types.InlineKeyboardMarkup(inline_keyboard=[
            [types.InlineKeyboardButton(text="➡️ Наступне питання", callback_data=f"next_quiz_{user_id}")]
        ])
    )
    
    await callback.answer()

    current_questions[user_id] = None


@router.callback_query(F.data.startswith("next_quiz_"))
async def next_quiz_callback(callback: types.CallbackQuery):
    parts = callback.data.split("_")
    user_id = int(parts[2])
    
    if callback.from_user.id != user_id:
        await callback.answer("Це не ваша кнопка!", show_alert=True)
        return
    
    await callback.answer()
    await start_quiz(user_id, callback)
