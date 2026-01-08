import asyncio
import os
from aiogram import Bot, Dispatcher
from aiogram.filters import CommandStart
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from aiogram.fsm.state import StatesGroup, State
from aiogram.fsm.context import FSMContext
from aiogram.fsm.storage.memory import MemoryStorage

TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID"))

MANAGER_NAME = "Norboyev Anvar Eshmo'minovich"
MANAGER_PHONE = "+998971091984"
MANAGER_TG = "@a_norboyev1984a"

bot = Bot(token=TOKEN)
dp = Dispatcher(storage=MemoryStorage())

# ===== STATES =====
class Register(StatesGroup):
    service = State()
    name = State()
    phone = State()

# ===== KEYBOARDS =====
main_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="📘 Energiya audit kursi")],
        [KeyboardButton(text="🏭 Energiya audit xizmati")],
        [KeyboardButton(text="📞 Bog‘lanish")]
    ],
    resize_keyboard=True
)

course_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="🏢 Bino va inshootlar energiya auditorlari")],
        [KeyboardButton(text="⚡ Yoqilg‘i-energetika resurslari auditorlari")],
        [KeyboardButton(text="⬅️ Orqaga")]
    ],
    resize_keyboard=True
)

phone_kb = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="📱 Telefon raqamni yuborish", request_contact=True)]
    ],
    resize_keyboard=True
)

# ===== HANDLERS =====
@dp.message(CommandStart())
async def start_handler(message: Message, state: FSMContext):
    await state.clear()

    source = message.text.split(maxsplit=1)
    await state.update_data(source=source[1] if len(source) > 1 else "To‘g‘ridan-to‘g‘ri")

    await message.answer(
        "Assalomu alaykum!\n\n"
        "Energo Control Lab – Energiya auditi markazi botiga xush kelibsiz.\n\n"
        "Bo‘limni tanlang:",
        reply_markup=main_menu
    )

@dp.message(lambda m: m.text == "📘 Energiya audit kursi")
async def show_courses(message: Message):
    await message.answer("Kursni tanlang:", reply_markup=course_menu)

@dp.message(lambda m: m.text in [
    "🏢 Bino va inshootlar energiya auditorlari",
    "⚡ Yoqilg‘i-energetika resurslari auditorlari",
    "🏭 Energiya audit xizmati"
])
async def start_register(message: Message, state: FSMContext):
    await state.set_state(Register.name)
    await state.update_data(service=message.text)
    await message.answer("Ismingizni kiriting:")

@dp.message(lambda m: m.text == "📞 Bog‘lanish")
async def contact_info(message: Message):
    await message.answer(
        f"📞 Bog‘lanish:\n\n"
        f"👤 {MANAGER_NAME}\n"
        f"☎️ {MANAGER_PHONE}\n"
        f"💬 {MANAGER_TG}",
        reply_markup=main_menu
    )

@dp.message(Register.name)
async def get_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text)
    await state.set_state(Register.phone)
    await message.answer("Telefon raqamingizni yuboring:", reply_markup=phone_kb)

@dp.message(Register.phone)
async def get_phone(message: Message, state: FSMContext):
    phone = message.contact.phone_number if message.contact else message.text
    data = await state.get_data()

    admin_text = (
        "📥 Yangi murojaat\n\n"
        f"Manba: {data.get('source')}\n"
        f"Xizmat/Kurs: {data.get('service')}\n"
        f"Ism: {data.get('name')}\n"
        f"Telefon: {phone}"
    )

    await bot.send_message(ADMIN_ID, admin_text)

    await message.answer(
        "✅ Rahmat! Tez orada siz bilan bog‘lanamiz.",
        reply_markup=main_menu
    )

    await state.clear()

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
