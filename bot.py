import os
import asyncio
import aiosqlite
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from dotenv import load_dotenv

load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")
if not TOKEN:
    raise RuntimeError("BOT_TOKEN را در Secrets یا فایل .env تنظیم کنید.")

bot = Bot(TOKEN)
dp = Dispatcher()
DB = "adrenaline.db"

MENU = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="موجودی"), KeyboardButton(text="بازار")],
        [KeyboardButton(text="بازی‌ها"), KeyboardButton(text="شهر من")],
        [KeyboardButton(text="بانک"), KeyboardButton(text="قوانین/راهنما")],
    ],
    resize_keyboard=True
)

async def init_db():
    async with aiosqlite.connect(DB) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS players (
                chat_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                cash INTEGER NOT NULL DEFAULT 10000,
                bank INTEGER NOT NULL DEFAULT 0,
                PRIMARY KEY(chat_id, user_id)
            )
        """)
        await db.commit()

async def ensure_player(chat_id, user_id):
    async with aiosqlite.connect(DB) as db:
        await db.execute(
            "INSERT OR IGNORE INTO players(chat_id,user_id) VALUES(?,?)",
            (chat_id, user_id)
        )
        await db.commit()

@dp.message(CommandStart())
async def start(message: Message):
    await ensure_player(message.chat.id, message.from_user.id)
    await message.answer(
        "به بازی گروهی آدرنالین خوش آمدی!\\nبرای نمایش منو روی دکمه‌ها بزن.",
        reply_markup=MENU
    )

@dp.message(F.text == "منو")
async def menu(message: Message):
    await ensure_player(message.chat.id, message.from_user.id)
    await message.answer("منوی اصلی:", reply_markup=MENU)

@dp.message(F.text == "موجودی")
async def balance(message: Message):
    await ensure_player(message.chat.id, message.from_user.id)
    async with aiosqlite.connect(DB) as db:
        cur = await db.execute(
            "SELECT cash, bank FROM players WHERE chat_id=? AND user_id=?",
            (message.chat.id, message.from_user.id)
        )
        cash, bank = await cur.fetchone()
    await message.answer(
        f"💰 پول نقد: {cash:,} آدرنالین\\n🏦 سپرده بانک: {bank:,}\\n"
        f"📊 دارایی کل: {cash + bank:,} آدرنالین"
    )

@dp.message(F.text == "بازار")
async def market(message: Message):
    await message.answer(
        "🛒 بازار (نسخه آغازین)\\n"
        "تفنگ: 50,000 | نقاب: 5,000 | دستکش: 2,000\\n"
        "لباس مبدل: 7,000 | ابزار قفل‌بازکنی: 6,000\\n"
        "بی‌سیم: 4,000 | دوربین دوچشمی: 8,000\\n"
        "چراغ‌قوه: 2,000 | خودروی فرار: 10,000\\n"
        "جعبه کمک‌های اولیه: 5,000 | دودزا: 9,000\\n"
        "کیف مخصوص مأموریت: 3,000\\n"
        "خرید و اثر تجهیزات هنوز در این نسخه پیاده‌سازی نشده است."
    )

@dp.message(F.text == "بازی‌ها")
async def games(message: Message):
    await message.answer(
        "🎲 بازی‌ها\\nحدس تاس، شیر یا خط، حدس عدد\\n"
        "بازی‌های چندنفره و شرط‌بندی در نسخه بعدی تکمیل می‌شوند."
    )

@dp.message(F.text == "شهر من")
async def city(message: Message):
    await message.answer("🏙️ بخش شهر در نسخه آغازین هنوز پیاده‌سازی نشده است.")

@dp.message(F.text == "بانک")
async def bank(message: Message):
    await ensure_player(message.chat.id, message.from_user.id)
    await message.answer("🏦 سپرده و سرمایه‌گذاری در نسخه بعدی تکمیل می‌شوند.")

@dp.message(F.text == "قوانین/راهنما")
async def help_menu(message: Message):
    await message.answer(
        "📘 راهنما\\nاین ربات برای گروه تلگرام طراحی شده است.\\n"
        "اطلاعات هر بازیکن در همان گروه جداگانه نگهداری می‌شود.\\n"
        "برای دیدن منو /start یا منو را بفرست."
    )

async def main():
    await init_db()
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
