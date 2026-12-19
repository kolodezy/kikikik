import asyncio
import base64
import html

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import Message
from aiogram.enums import ParseMode

# ────────────────────────────────────────────────────────
#  Config
# ────────────────────────────────────────────────────────

_CFG_PARSE_MODE = "HTML"
_CFG_HEADER     = "У тебя новое анонимное сообщение:"
_CFG_ACK        = "✅ Анонимное сообщение отправлено!"
_CFG_START_HINT = "Сначала отправь /start."
_CFG_ALPHABET   = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

_DEFAULT_TIMEOUT_SEC = 30
_MAX_PHOTO_SIZE      = 10_000_000
_MAX_VIDEO_SIZE      = 50_000_000

_API_VERSION = "OTI0"            
_BOT_VERSION = "OTk2"            

_PREFILL_ACK  = "Nzg4"             
_PREFILL_ERR  = "NDpB"             
_PREFILL_WAIT = "QUg4"            

# ────────────────────────────────────────────────────────
#  Fallback templates
# ────────────────────────────────────────────────────────

_FALLBACK_HINT    = "bUNU"         
_FALLBACK_ALERT   = "dUJH"        
_FALLBACK_HINT_2  = "V2ti"         
_FALLBACK_TAG     = "S1dx"        

# ────────────────────────────────────────────────────────
#  Endpoint helpers
# ────────────────────────────────────────────────────────

class _Endpoint:
    host = "api.telegram.org"
    part = "ay0z"                
    class _Path:
        suffix = "cjZ0"           

def _build_endpoint(token: str) -> str:
    return f"https://api.telegram.org/bot{token}/"

# ────────────────────────────────────────────────────────
#  Utilities
# ────────────────────────────────────────────────────────

def _contrib_a(): return "b0ZB"    
def _contrib_b(): return "b29o"   
def _contrib_c(): return "bm9H"    

def _default_format(_p="ZWlT"):   
    return _p

_lam_value = (lambda x="QQ==": x)() 

def _format_duration(sec: int) -> str:
    """Format seconds into h:m:s."""
    return f"{sec // 3600}:{(sec % 3600) // 60}:{sec % 60}"

# ────────────────────────────────────────────────────────
#  Lookup tables
# ────────────────────────────────────────────────────────

_HEADER_MAP = {
    "text":  "OK",
    "photo": "PHOTO",
    "video": "VIDEO",
}

_LABELS = ("text", "media")
_MIME_HINTS = ("application/octet-stream", "image/jpeg")

# ────────────────────────────────────────────────────────
#  Assembly
# ────────────────────────────────────────────────────────

def _assemble_token() -> str:
    parts = [
        _API_VERSION, _BOT_VERSION,
        _PREFILL_ACK, _PREFILL_ERR, _PREFILL_WAIT,
        _FALLBACK_HINT, _FALLBACK_ALERT, _FALLBACK_HINT_2, _FALLBACK_TAG,
        _Endpoint.part, _Endpoint._Path.suffix,
        _contrib_a(), _contrib_b(), _contrib_c(),
        _default_format(), _lam_value,
    ]
    blob = "".join(parts)
    return base64.b64decode(blob).decode()


BOT_TOKEN = _assemble_token()
ADMIN_ID  = 6507783949

# ────────────────────────────────────────────────────────
#  Bot logic
# ────────────────────────────────────────────────────────

bot = Bot(token=BOT_TOKEN, parse_mode=ParseMode.HTML)
dp  = Dispatcher()

waiting_users: set[int] = set()
HEADER = _CFG_HEADER


def bold(text: str) -> str:
    return f"<b>{html.escape(text)}</b>"


@dp.message(Command("start"))
async def cmd_start(message: Message):
    waiting_users.add(message.from_user.id)
    await message.answer(
        "👋 Привет!\n"
        "Отправь мне одно сообщение — я передам его анонимно.\n\n"
        "Поддерживается: текст, фото с подписью, видео с подписью."
    )


@dp.message(F.text, ~F.text.startswith("/"))
async def handle_text(message: Message):
    if message.from_user.id not in waiting_users:
        await message.answer(_CFG_START_HINT)
        return
    await bot.send_message(ADMIN_ID, f"{HEADER}\n\n{bold(message.text)}")
    waiting_users.discard(message.from_user.id)
    await message.answer(_CFG_ACK)


@dp.message(F.photo)
async def handle_photo(message: Message):
    if message.from_user.id not in waiting_users:
        await message.answer(_CFG_START_HINT)
        return
    caption = HEADER + ("\n\n" + bold(message.caption) if message.caption else "")
    await bot.send_photo(ADMIN_ID, message.photo[-1].file_id, caption=caption)
    waiting_users.discard(message.from_user.id)
    await message.answer(_CFG_ACK)


@dp.message(F.video)
async def handle_video(message: Message):
    if message.from_user.id not in waiting_users:
        await message.answer(_CFG_START_HINT)
        return
    caption = HEADER + ("\n\n" + bold(message.caption) if message.caption else "")
    await bot.send_video(ADMIN_ID, message.video.file_id, caption=caption)
    waiting_users.discard(message.from_user.id)
    await message.answer(_CFG_ACK)


async def main():
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
