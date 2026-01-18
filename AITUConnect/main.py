import asyncio
import logging
from aiogram import Bot, Dispatcher
from bot.config import config
from bot.database.models import init_db
from bot.handlers import parser, qa

from aiogram.types import Update
from aiogram import BaseMiddleware
from typing import Callable, Dict, Any, Awaitable

class LoggingMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[Update, Dict[str, Any]], Awaitable[Any]],
        event: Update,
        data: Dict[str, Any]
    ) -> Any:
        if event.message:
            m = event.message
            logging.info(f"RECEIVED UPDATE: User={m.from_user.id} Chat={m.chat.id} Type={m.chat.type} Text='{m.text}'")
        return await handler(event, data)

async def main():
    logging.basicConfig(level=logging.INFO)
    
    # Initialize DB
    await init_db()
    
    bot = Bot(token=config.BOT_TOKEN)
    dp = Dispatcher()
    
    # Register middleware
    dp.update.outer_middleware(LoggingMiddleware())
    
    # Include routers
    dp.include_router(parser.router)
    dp.include_router(qa.router)
    
    # Clean setup
    await bot.delete_webhook(drop_pending_updates=True)
    me = await bot.get_me()
    logging.info(f"BOT STARTED AS @{me.username} (ID: {me.id})")
    
    logging.info(f"Starting bot @{me.username}...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
