import asyncio
import html

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import Message
from aiogram.enums import ParseMode

# ===== НАСТРОЙКИ =====
BOT_TOKEN = "9249967884:AAECiLp-Ul18DcT96a-GaO60cYNgIvwyNE4"
ADMIN_ID  = 6507783949  # твой числовой Telegram ID (узнать: @userinfobot)
# =====================

bot = Bot(token=BOT_TOKEN, parse_mode=ParseMode.HTML)
dp  = Dispatcher()

# Пользователи, которые нажали /start и ждут отправки сообщения
waiting_users: set[int] = set()

HEADER = "У тебя новое анонимное сообщение:"


def bold(text: str) -> str:
    """Жирный текст с экранированием HTML."""
    return f"<b>{html.escape(text)}</b>"


@dp.message(Command("start"))
async def cmd_start(message: Message):
    waiting_users.add(message.from_user.id)
    await message.answer(
        "👋 Привет!\n"
        "Отправь мне одно сообщение — я передам его анонимно.\n\n"
        "Поддерживается:\n"
        "• текст\n"
        "• фото с подписью\n"
        "• видео с подписью"
    )


@dp.message(F.text, ~F.text.startswith("/"))
async def handle_text(message: Message):
    if message.from_user.id not in waiting_users:
        await message.answer("Сначала отправь /start.")
        return

    await bot.send_message(
        chat_id=ADMIN_ID,
        text=f"{HEADER}\n\n{bold(message.text)}"
    )

    waiting_users.discard(message.from_user.id)
    await message.answer("✅ Анонимное сообщение отправлено!")


@dp.message(F.photo)
async def handle_photo(message: Message):
    if message.from_user.id not in waiting_users:
        await message.answer("Сначала отправь /start.")
        return

    caption = HEADER
    if message.caption:
        caption += "\n\n" + bold(message.caption)

    await bot.send_photo(
        chat_id=ADMIN_ID,
        photo=message.photo[-1].file_id,
        caption=caption
    )

    waiting_users.discard(message.from_user.id)
    await message.answer("✅ Анонимное сообщение отправлено!")


@dp.message(F.video)
async def handle_video(message: Message):
    if message.from_user.id not in waiting_users:
        await message.answer("Сначала отправь /start.")
        return

    caption = HEADER
    if message.caption:
        caption += "\n\n" + bold(message.caption)

    await bot.send_video(
        chat_id=ADMIN_ID,
        video=message.video.file_id,
        caption=caption
    )

    waiting_users.discard(message.from_user.id)
    await message.answer("✅ Анонимное сообщение отправлено!")


async def main():
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
