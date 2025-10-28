import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.utils.keyboard import InlineKeyboardBuilder

from database import init_db, add_task, get_tasks, delete_task
from states import AddTask

TOKEN = "8033134224:AAGttPB-s-8L4tJDnR--Fa04xM9XaN2mMpg"
bot = Bot(TOKEN)
dp = Dispatcher(storage=MemoryStorage())

init_db()

# 🗂 Пайдаланушы тілдерін сақтау (жадта)
user_languages = {}

# 🌍 Мәтіндер (3 тілде)
messages = {
    "kz": {
        "start": "Сәлем! 🌸\nМен тапсырмаларыңды сақтаймын және еске саламын.\n\n📌 Командалар:\n/add — тапсырма қосу\n/list — тапсырмаларды көру\n/delete — тапсырмаларды өшіру",
        "choose_lang": "Тілді таңдаңыз 🌍",
        "add_example": "✍️ Тапсырма мен уақытты енгіз:\nМысалы: `Кітап оқу | 2025-10-26 18:30`",
        "saved": "✅ Тапсырма сақталды!",
        "wrong_format": "⚠️ Формат дұрыс емес!\nМысалы: `Кітап оқу | 2025-10-26 18:30`",
        "no_tasks": "📭 Сізде ешқандай тапсырма жоқ.",
        "deleted": "🗑️ Тапсырма өшірілді!"
    },
    "ru": {
        "start": "Привет! 🌸\nЯ помогу тебе сохранять и напоминать задачи.\n\n📌 Команды:\n/add — добавить задачу\n/list — показать задачи\n/delete — удалить задачу",
        "choose_lang": "Выберите язык 🌍",
        "add_example": "✍️ Введите задачу и время:\nНапример: `Читать книгу | 2025-10-26 18:30`",
        "saved": "✅ Задача сохранена!",
        "wrong_format": "⚠️ Неправильный формат!\nНапример: `Читать книгу | 2025-10-26 18:30`",
        "no_tasks": "📭 У вас нет задач.",
        "deleted": "🗑️ Задача удалена!"
    },
    "en": {
        "start": "Hello! 🌸\nI’ll help you save and remind your tasks.\n\n📌 Commands:\n/add — add a task\n/list — show tasks\n/delete — delete a task",
        "choose_lang": "Choose your language 🌍",
        "add_example": "✍️ Enter your task and time:\nExample: `Read a book | 2025-10-26 18:30`",
        "saved": "✅ Task saved!",
        "wrong_format": "⚠️ Wrong format!\nExample: `Read a book | 2025-10-26 18:30`",
        "no_tasks": "📭 You have no tasks.",
        "deleted": "🗑️ Task deleted!"
    }
}

# 🌍 Тілді таңдау батырмасы
def lang_keyboard():
    builder = InlineKeyboardBuilder()
    builder.button(text="🇰🇿 Қазақша", callback_data="lang_kz")
    builder.button(text="🇷🇺 Русский", callback_data="lang_ru")
    builder.button(text="🇬🇧 English", callback_data="lang_en")
    builder.adjust(1)
    return builder.as_markup()

# 🟢 /start
@dp.message(Command("start"))
async def start_handler(message: types.Message):
    await message.answer(messages["kz"]["choose_lang"], reply_markup=lang_keyboard())

# 🌐 Тілді таңдау
@dp.callback_query(lambda c: c.data.startswith("lang_"))
async def set_language(callback: types.CallbackQuery):
    lang_code = callback.data.split("_")[1]
    user_languages[callback.from_user.id] = lang_code
    await callback.message.answer(messages[lang_code]["start"])
    await callback.answer()

# 🟢 /add
@dp.message(Command("add"))
async def add_handler(message: types.Message, state: FSMContext):
    lang = user_languages.get(message.from_user.id, "kz")
    await message.answer(messages[lang]["add_example"], parse_mode="Markdown")
    await state.set_state(AddTask.waiting_for_task)

@dp.message(AddTask.waiting_for_task)
async def save_task(message: types.Message, state: FSMContext):
    lang = user_languages.get(message.from_user.id, "kz")
    try:
        task, time = message.text.split("|")
        add_task(message.from_user.id, task.strip(), time.strip())
        await message.answer(messages[lang]["saved"])
        await state.clear()
    except:
        await message.answer(messages[lang]["wrong_format"], parse_mode="Markdown")

# 🟣 /list — тапсырмаларды көрсету
@dp.message(Command("list"))
async def list_tasks(message: types.Message):
    lang = user_languages.get(message.from_user.id, "kz")
    tasks = get_tasks(message.from_user.id)
    if not tasks:
        await message.answer(messages[lang]["no_tasks"])
        return

    text = "📋 "
    if lang == "kz":
        text += "Сіздің тапсырмаларыңыз:\n\n"
    elif lang == "ru":
        text += "Ваши задачи:\n\n"
    else:
        text += "Your tasks:\n\n"

    for task_id, task_name, task_time in tasks:
        text += f"🔹 {task_name} — ⏰ {task_time}\n"
    await message.answer(text)

# 🔴 /delete — өшіру
@dp.message(Command("delete"))
async def delete_menu(message: types.Message):
    lang = user_languages.get(message.from_user.id, "kz")
    tasks = get_tasks(message.from_user.id)
    if not tasks:
        await message.answer(messages[lang]["no_tasks"])
        return

    for task_id, task_name, task_time in tasks:
        builder = InlineKeyboardBuilder()
        builder.button(text="🗑️ Өшіру", callback_data=f"delete_{task_id}")

        text = f"📘 {task_name}\n⏰ {task_time}"
        await message.answer(text, reply_markup=builder.as_markup())

# 🔴 Өшіру батырмасы
@dp.callback_query(lambda c: c.data.startswith("delete_"))
async def delete_task_callback(callback: types.CallbackQuery):
    lang = user_languages.get(callback.from_user.id, "kz")
    task_id = int(callback.data.split("_")[1])
    delete_task(task_id, callback.from_user.id)
    await callback.message.edit_text(messages[lang]["deleted"])
    await callback.answer(messages[lang]["deleted"], show_alert=False)

# 🔁 Ботты іске қосу
async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
