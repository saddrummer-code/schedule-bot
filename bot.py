import os
import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from datetime import datetime, timedelta
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("BOT_TOKEN")
CHAT_ID = -1002103398059  # ID вашей группы

EMPLOYEES = ["Дэнисик", "Ленуся", "Светик", "Жеконечник", "Дашуля"]
STATE_FILE = "state.txt"

bot = Bot(TOKEN)
dp = Dispatcher()
scheduler = AsyncIOScheduler()

# ----------------------
# Функции для хранения индекса дежурного
# ----------------------
def get_current_index():
    if not os.path.exists(STATE_FILE):
        return 0
    try:
        with open(STATE_FILE, "r") as f:
            return int(f.read())
    except:
        return 0

def set_current_index(index):
    with open(STATE_FILE, "w") as f:
        f.write(str(index))

# ----------------------
# Напоминание каждый понедельник
# ----------------------
async def send_monday_reminder():
    index = get_current_index()
    employee = EMPLOYEES[index]
    await bot.send_message(
        CHAT_ID,
        f"🗂 Напоминание: сегодня понедельник!\nРолики скачивает: *{employee}* 🎬",
        parse_mode="Markdown"
    )
    set_current_index((index + 1) % len(EMPLOYEES))

# ----------------------
# Команда /schedule
# ----------------------
@dp.message(Command("schedule"))
async def show_schedule(message: types.Message):
    index = get_current_index()
    text = "📅 График на ближайшие недели:\n\n"

    today = datetime.today()
    days_ahead = 0 - today.weekday()  # понедельник = 0
    if days_ahead <= 0:
        days_ahead += 7
    next_monday = today + timedelta(days=days_ahead)

    for i in range(len(EMPLOYEES)):
        assigned = EMPLOYEES[(index + i) % len(EMPLOYEES)]
        date_str = (next_monday + timedelta(weeks=i)).strftime("%d.%m.%Y")
        text += f"{date_str}: {assigned}\n"

    await message.answer(text)

# ----------------------
# Ответ на слово "график" в группе
# ----------------------

@dp.message()
async def keyword_schedule(message: types.Message):
    # Проверяем, что сообщение из нужной группы
    if message.chat.id != CHAT_ID:
        return

    # Проверяем, что сообщение текстовое
    if not message.text:
        return

    # Проверяем ключевые слова
    if "график" in message.text.lower() or "расписание" in message.text.lower():
        index = get_current_index()
        text = "📅 График на ближайшие недели:\n\n"

        today = datetime.today()
        days_ahead = 0 - today.weekday()
        if days_ahead <= 0:
            days_ahead += 7
        next_monday = today + timedelta(days=days_ahead)

        for i in range(len(EMPLOYEES)):
            assigned = EMPLOYEES[(index + i) % len(EMPLOYEES)]
            date_str = (next_monday + timedelta(weeks=i)).strftime("%d.%m.%Y")
            text += f"{date_str}: {assigned}\n"

        await message.reply(text)

# ----------------------
# Основная функция запуска бота
# ----------------------
async def main():
    # Настраиваем напоминание на каждый понедельник в 9:00
    scheduler.add_job(send_monday_reminder, "cron", day_of_week="mon", hour=9, minute=0)
    scheduler.start()
    
    print("Бот запущен!")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())