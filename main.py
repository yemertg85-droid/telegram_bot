import asyncio
import logging
import os
from typing import Any, Callable, Dict

from aiogram import BaseMiddleware, Bot, Dispatcher
from aiogram.client.bot import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import ErrorEvent, TelegramObject
from dotenv import load_dotenv

from config import ADMIN_IDS, BOT_TOKEN
from database.db import Database
from handlers.admin import router as admin_router
from handlers.common import router as common_router
from handlers.products import router as products_router
from utils.logger import setup_logging

load_dotenv()


class DatabaseMiddleware(BaseMiddleware):
    """Middleware to inject database into handlers."""

    def __init__(self, db: Database):
        super().__init__()
        self.db = db

    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Any],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        data["db"] = self.db
        return await handler(event, data)


async def main() -> None:
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN is missing. Set it in the .env file before running the bot.")

    setup_logging()
    logger = logging.getLogger("zyro.bot")

    # Initialize database
    db = Database()
    await db.initialize()
    await db.seed_default_products()
    for admin_id in ADMIN_IDS:
        await db.add_admin(admin_id)

    # Initialize bot and dispatcher
    default_props = DefaultBotProperties(parse_mode=ParseMode.HTML)
    bot = Bot(token=BOT_TOKEN, default=default_props)
    storage = MemoryStorage()
    dp = Dispatcher(storage=storage)

    # Register middleware
    dp.message.middleware(DatabaseMiddleware(db))
    dp.callback_query.middleware(DatabaseMiddleware(db))

    # Include routers
    dp.include_router(common_router)
    dp.include_router(products_router)
    dp.include_router(admin_router)

    # Error handler
    @dp.errors()
    async def handle_errors(event: ErrorEvent) -> None:
        logger.exception("Unhandled error: %s", event.exception)

    try:
        logger.info("🤖 Zyro Creatives & Gaming Center Bot started successfully!")
        logger.info(f"📋 Admin IDs configured: {ADMIN_IDS}")
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    except Exception as e:
        logger.critical(f"❌ Critical error: {e}")
        raise
    finally:
        await db.close()
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
