"""
MCP-сервер: тонкая обёртка над telegram_client.

Здесь НЕТ логики Telegram — только объявление инструментов. Каждая функция
под @mcp.tool() становится инструментом, который видит агент.

⚠️ Ничего не печатать в stdout (никаких print) — по stdout идёт сам протокол MCP,
и любой лишний вывод его сломает.
"""
from mcp.server.fastmcp import FastMCP

import telegram_client as tg

mcp = FastMCP("my-telegram")


@mcp.tool()
async def tg_get_saved(limit: int = 20) -> str:
    """Прочитать последние сообщения из Избранного (Saved Messages) в Telegram.
    limit — сколько сообщений вернуть, по умолчанию 20."""
    return await tg.get_saved(limit=limit)


@mcp.tool()
async def tg_search_saved(query: str, limit: int = 20) -> str:
    """Найти сообщения в Избранном (Saved Messages) по тексту.
    query — что искать. limit — сколько результатов вернуть."""
    return await tg.search_saved(query=query, limit=limit)


@mcp.tool()
async def tg_get_post(url: str) -> str:
    """Прочитать пост публичного Telegram-канала по ссылке вида
    https://t.me/название_канала/номер_поста."""
    return await tg.get_post(url=url)


if __name__ == "__main__":
    mcp.run(transport="stdio")
