import asyncio
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext

API_TOKEN = "8781038316:AAGxEErVwgTocRhVLJx6a2pRVGB3-DDAJXU"
ADMIN_ID = 1463600614  # <-- вставь свой Telegram ID

bot = Bot(token=API_TOKEN)
dp = Dispatcher()

# ======================
# 🧠 БАЗА ЗАПИСЕЙ (в памяти)
# ======================
bookings = []

# ======================
# 📦 FSM (запись клиента)
# ======================
class Booking(StatesGroup):
    name = State()
    time = State()
    comment = State()

# ======================
# 🔘 МЕНЮ
# ======================
main_menu = types.InlineKeyboardMarkup(inline_keyboard=[
    [types.InlineKeyboardButton(text="📅 Записаться", callback_data="book")],
    [types.InlineKeyboardButton(text="📸 Услуги", callback_data="services")],
    [types.InlineKeyboardButton(text="👑 Админ", callback_data="admin")]
])

services_menu = types.InlineKeyboardMarkup(inline_keyboard=[
    [types.InlineKeyboardButton(text="📷 Портреты", callback_data="portraits")],
    [types.InlineKeyboardButton(text="🌆 Улица", callback_data="street")],
    [types.InlineKeyboardButton(text="🔙 Назад", callback_data="back")]
])

back_menu = types.InlineKeyboardMarkup(inline_keyboard=[
    [types.InlineKeyboardButton(text="🔙 Назад", callback_data="back")]
])

# ======================
# 🚀 START
# ======================
@dp.message(Command("start"))
async def start(message: types.Message):
    await message.answer(
        "👋 Привет! Это AleVye Bot\nВыбери действие:",
        reply_markup=main_menu
    )

# ======================
# 📅 ЗАПИСЬ СТАРТ
# ======================
@dp.callback_query(F.data == "book")
async def book_start(call: types.CallbackQuery, state: FSMContext):
    await state.set_state(Booking.name)
    await call.message.answer("✍️ Введи своё имя:")
    await call.answer()

@dp.message(Booking.name)
async def get_name(message: types.Message, state: FSMContext):
    await state.update_data(name=message.text)
    await state.set_state(Booking.time)
    await message.answer("📅 Введи дату и время (пример: 25.04 15:00)")

@dp.message(Booking.time)
async def get_time(message: types.Message, state: FSMContext):
    await state.update_data(time=message.text)
    await state.set_state(Booking.comment)
    await message.answer("💬 Комментарий (или '-')")

@dp.message(Booking.comment)
async def get_comment(message: types.Message, state: FSMContext):
    data = await state.get_data()

    booking = {
        "name": data["name"],
        "time": data["time"],
        "comment": message.text,
        "user_id": message.from_user.id
    }

    bookings.append(booking)

    await message.answer("✅ Запись создана!")

    # уведомление админу
    await bot.send_message(
        ADMIN_ID,
        f"📥 НОВАЯ ЗАПИСЬ\n\n"
        f"👤 {booking['name']}\n"
        f"📅 {booking['time']}\n"
        f"💬 {booking['comment']}"
    )

    await state.clear()

# ======================
# 📸 УСЛУГИ
# ======================
@dp.callback_query(F.data == "services")
async def services(call: types.CallbackQuery):
    await call.message.edit_text(
        "📸 Услуги:\nВыбери категорию:",
        reply_markup=services_menu
    )
    await call.answer()

@dp.callback_query(F.data == "portraits")
async def portraits(call: types.CallbackQuery):
    await call.message.edit_text(
        "📷 Портреты:\n— студия\n— улица\n— стиль",
        reply_markup=services_menu
    )
    await call.answer()

@dp.callback_query(F.data == "street")
async def street(call: types.CallbackQuery):
    await call.message.edit_text(
        "🌆 Уличные фото:\n— город\n— лайфстайл\n— атмосфера",
        reply_markup=services_menu
    )
    await call.answer()

# ======================
# 👑 АДМИН ПАНЕЛЬ
# ======================
@dp.callback_query(F.data == "admin")
async def admin(call: types.CallbackQuery):

    if call.from_user.id != ADMIN_ID:
        await call.answer("⛔ Нет доступа", show_alert=True)
        return

    if not bookings:
        await call.message.answer("📭 Записей пока нет")
        return

    text = "📋 ВСЕ ЗАПИСИ:\n\n"

    for i, b in enumerate(bookings, 1):
        text += (
            f"{i}. 👤 {b['name']}\n"
            f"📅 {b['time']}\n"
            f"💬 {b['comment']}\n\n"
        )

    await call.message.answer(text)
    await call.answer()

# ======================
# 🔙 НАЗАД
# ======================
@dp.callback_query(F.data == "back")
async def back(call: types.CallbackQuery):
    await call.message.edit_text(
        "🏠 Главное меню:",
        reply_markup=main_menu
    )
    await call.answer()

# ======================
# ▶️ RUN
# ======================
async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())