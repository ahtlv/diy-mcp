"""
Одноразовый вход в Telegram. Запускать вручную в терминале: uv run auth.py

Telethon спросит номер телефона и код из Telegram — поэтому это отдельный
скрипт, а не часть сервера: MCP-сервер работает без человека и ответить на
вопросы не сможет.

Результат — файл telegram.session рядом с кодом. Больше вход не потребуется.
"""
import asyncio

from telegram_client import get_client


async def main():
    async with get_client() as client:
        await client.start()
        me = await client.get_me()
        print(f"\nВошли как: {me.first_name} (@{me.username})")
        print("Сессия сохранена в telegram.session ✓")


if __name__ == "__main__":
    asyncio.run(main())
