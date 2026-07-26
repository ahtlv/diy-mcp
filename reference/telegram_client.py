"""
Вся работа с Telegram живёт здесь. Про MCP этот файл ничего не знает —
он просто умеет читать Telegram и возвращать текст.

Такое разделение (логика отдельно, MCP-обёртка отдельно) — не формальность:
логику можно проверить обычным скриптом, не поднимая MCP-сервер.
"""
import os
import re
from pathlib import Path

from dotenv import load_dotenv
from telethon import TelegramClient

BASE_DIR = Path(__file__).parent

load_dotenv(BASE_DIR / ".env")

API_ID = int(os.environ["TELEGRAM_API_ID"])
API_HASH = os.environ["TELEGRAM_API_HASH"]

# Telethon сам добавит расширение: получится файл telegram.session
SESSION_FILE = str(BASE_DIR / "telegram")


def get_client() -> TelegramClient:
    """Клиент Telegram. Использовать только через `async with` —
    так соединение гарантированно закроется."""
    return TelegramClient(SESSION_FILE, API_ID, API_HASH)


def _format_message(msg) -> str:
    """Одно сообщение Telegram → строка для агента.

    Агент читает текст, а не объекты Python, поэтому всё лишнее выкидываем,
    а нетекстовое (картинку, голосовое, файл) помечаем словами.
    """
    date = msg.date.strftime("%Y-%m-%d %H:%M") if msg.date else "?"
    text = getattr(msg, "text", "") or ""

    media_note = ""
    if msg.media and not text:
        media_note = f"[вложение: {type(msg.media).__name__}]"
    elif msg.media:
        media_note = "\n[+ вложение]"

    return f"[{date}]\n{text}{media_note}"


def _join(messages) -> str:
    """Список сообщений → один текст с разделителями."""
    return "\n\n---\n\n".join(_format_message(m) for m in messages)


def _parse_tme_url(url: str) -> tuple[str, int] | None:
    """https://t.me/durov/123 → ("durov", 123). Не распознали — None."""
    match = re.match(r"(?:https?://)?t\.me/([^/]+)/(\d+)", url.strip())
    if not match:
        return None
    return match.group(1), int(match.group(2))


async def get_saved(limit: int = 20) -> str:
    """Последние сообщения из Избранного (Saved Messages)."""
    async with get_client() as client:
        # "me" — это и есть Избранное: чат с самим собой
        messages = await client.get_messages("me", limit=min(limit, 100))
    if not messages:
        return "В Избранном пусто"
    return _join(messages)


async def search_saved(query: str, limit: int = 20) -> str:
    """Поиск по тексту в Избранном."""
    async with get_client() as client:
        messages = await client.get_messages("me", search=query, limit=min(limit, 100))
    if not messages:
        return f"В Избранном ничего не найдено по запросу: {query}"
    return _join(messages)


async def get_post(url: str) -> str:
    """Один пост публичного канала по ссылке t.me/..."""
    parsed = _parse_tme_url(url)
    if not parsed:
        return f"Это не похоже на ссылку вида t.me/канал/номер: {url}"
    channel, post_id = parsed

    async with get_client() as client:
        msg = await client.get_messages(channel, ids=post_id)
    if not msg:
        return "Пост не найден — возможно, канал приватный или пост удалён"
    return _format_message(msg)
