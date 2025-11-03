import asyncio
import os
import logging
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton, FSInputFile
from aiogram.enums import ChatMemberStatus
from dotenv import load_dotenv

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")

load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN")
CHANNEL_ID = os.getenv("CHANNEL_ID")          # @hairvlada
MATERIALS_PATH = os.getenv("MATERIALS_PATH")  # составы.pdf по умолчанию

if not BOT_TOKEN:
    raise RuntimeError("Не задан BOT_TOKEN в .env")

bot = Bot(BOT_TOKEN)
dp = Dispatcher()

WELCOME_TEXT = (
    "Привет! Меня зовут Влада Вахромеева, и сегодня я хочу дать тебе еще больше пользы! "
    "Но сначала, пожалуйста, подпишись на мой канал!"
)

SUCCESS_TEXT = "Спасибо за подписку! Вот твои материалы 💌"

def subscribe_keyboard() -> InlineKeyboardMarkup:
    buttons = [[
        InlineKeyboardButton(
            text="Перейти в канал",
            url=f"https://t.me/{CHANNEL_ID[1:]}" if CHANNEL_ID and CHANNEL_ID.startswith("@") else "https://t.me/"
        ),
        InlineKeyboardButton(text="Проверить подписку", callback_data="check_sub"),
    ]]
    return InlineKeyboardMarkup(inline_keyboard=buttons)

async def is_subscribed(user_id: int) -> bool:
    try:
        cm = await bot.get_chat_member(CHANNEL_ID, user_id)
        return cm.status in {
            ChatMemberStatus.MEMBER,
            ChatMemberStatus.ADMINISTRATOR,
            ChatMemberStatus.CREATOR,
        }
    except Exception as e:
        logging.warning(f"Не удалось проверить подписку: {e}")
        return False

async def send_materials(chat_id: int):
    # Корректный способ в aiogram 3: FSInputFile или путь строкой
    if MATERIALS_PATH and os.path.isfile(MATERIALS_PATH):
        try:
            doc = FSInputFile(MATERIALS_PATH)
            await bot.send_document(chat_id, document=doc)
        except Exception as e:
            await bot.send_message(chat_id, f"Не удалось отправить файл: {e}")
    else:
        await bot.send_message(
            chat_id,
            "Файл с материалами не найден. Проверь имя и расположение файла в переменной MATERIALS_PATH."
        )

@dp.message(F.text == "/start")
async def on_start(m: Message):
    if await is_subscribed(m.from_user.id):
        await m.answer(SUCCESS_TEXT)
        await send_materials(m.chat.id)
    else:
        await m.answer(WELCOME_TEXT, reply_markup=subscribe_keyboard())

@dp.callback_query(F.data == "check_sub")
async def on_check_sub(cb: CallbackQuery):
    if await is_subscribed(cb.from_user.id):
        await cb.message.edit_text(SUCCESS_TEXT)
        await send_materials(cb.message.chat.id)
    else:
        await cb.answer("Подписка не найдена. Подпишись и нажми «Проверить подписку».", show_alert=True)

async def main():
    logging.info("Бот запускается (long polling)…")
    await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())

if __name__ == "__main__":
    asyncio.run(main())
