from aiogram import Router, types, F
from aiogram.filters import Command
from bot.services.search_service import search_service
from bot.services.ai_service import ai_service
import logging
router = Router()

@router.message(Command("start"))
async def start_handler(message: types.Message):
    if message.chat.type != "private":
        return
    logging.info(f"QA: Start command from {message.from_user.id}")
    await message.answer(
        "👋 Привет! Я ваш помощник.\n"
        "Задайте мне любой вопрос в этом чате, и я поищу ответ в сообщениях из группы."
    )

@router.message(Command("faq"))
async def faq_handler(message: types.Message):
    if message.chat.type != "private":
        return
    logging.info(f"QA: FAQ command received")
    await message.answer("Просто напишите свой вопрос сюда, и я поищу ответ в базе сообщений.")

@router.message(F.chat.type == "private")
async def qa_handler(message: types.Message):
    logging.info(f"QA: Processing private message from {message.from_user.id}: {message.text[:50] if message.text else 'None'}")
    if not message.text or message.text.startswith('/'):
        return

    # 1. Search Manual QA
    manual = await search_service.find_manual_qa(message.text)
    if manual:
        logging.info(f"QA: Found manual match")
        return await message.reply(f"📌 <b>База знаний:</b>\n{manual.answer}", parse_mode="HTML")

    # 2. Search Messages
    results = await search_service.search_messages(message.text)
    logging.info(f"QA: Search found {len(results)} records")
    
    if not results:
        return await message.reply("К сожалению, я не нашел нужной информации в базе сообщений.")

    # 3. Contextual AI response
    context = "\n---\n".join([f"Сообщение от {r.timestamp}: {r.text}" for r in results])
    logging.info(f"QA: Requesting AI response for context: {context[:100]}...")
    
    answer = await ai_service.get_answer(message.text, context)
    logging.info(f"QA: AI Answer generated ({len(answer)} chars): {answer[:50]}...")
    
    try:
        import html
        # bot.services.ai_service should already return text. 
        # We wrap in <b> tags, so we must escape the content.
        safe_answer = html.escape(answer)
        await message.reply(f"🤖 <b>Ответ ИИ:</b>\n{safe_answer}", parse_mode="HTML")
        logging.info("QA: Reply sent successfully.")
    except Exception as e:
        logging.error(f"QA: Failed to send reply: {e}")
        # Fallback to plain text if HTML failing
        await message.reply(f"🤖 Ответ ИИ (без форматирования):\n{answer}")
