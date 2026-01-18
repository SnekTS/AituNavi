from aiogram import Router, F
from aiogram.types import Message
from bot.database.models import AsyncSessionLocal, ParsedMessage
from bot.config import config

import logging
router = Router()

@router.message(F.from_user.id == config.TARGET_USER_ID, F.chat.type.in_(["group", "supergroup"]))
async def parse_message(message: Message):
    logging.info(f"Parser: Received message from target user {message.from_user.id} in {message.chat.type}")
    if not message.text:
        return
        
    async with AsyncSessionLocal() as session:
        parsed = ParsedMessage(
            user_id=message.from_user.id,
            text=message.text,
            message_link=message.get_url()
        )
        session.add(parsed)
        await session.commit()
    
    # Silence: Bot does NOT reply in the group
    logging.info("Parser: Message saved silently.")
