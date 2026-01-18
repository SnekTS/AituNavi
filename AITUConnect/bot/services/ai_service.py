import google.generativeai as genai
import logging
from bot.config import config

genai.configure(api_key=config.GEMINI_API_KEY)

class AIService:
    def __init__(self):
        self.model_name = 'gemini-1.5-flash'
        self._initialize_model()

    def _initialize_model(self):
        try:
            self.model = genai.GenerativeModel(self.model_name)
        except Exception as e:
            logging.error(f"AI: Initial model setup failed: {e}")

    async def get_answer(self, question: str, context: str):
        prompt = f"""
Ты — бот-помощник. Твоя задача — отвечать на вопросы пользователя, основываясь ТОЛЬКО на предоставленной информации (сообщениях из группы).
Если в информации нет ответа, так и скажи, что не нашел данных по этому вопросу.
Отвечай кратко, четко и по делу.

Информация:
{context}

Вопрос: {question}
        """
        try:
            response = await self.model.generate_content_async(prompt)
            if not response or not hasattr(response, 'text'):
                logging.warning(f"AI: Response has no text. Parts: {response.candidates if response else 'None'}")
                return "Ошибка: ИИ не смог сгенерировать текст (возможно, контент заблокирован)."
            return response.text
        except Exception as e:
            import logging
            logging.error(f"AI: Generation failed with {self.model_name}: {e}")
            
            # Fallback: try to find any available model
            if "404" in str(e) or "not found" in str(e).lower():
                try:
                    for m in genai.list_models():
                        if 'generateContent' in m.supported_generation_methods:
                            self.model_name = m.name
                            self.model = genai.GenerativeModel(self.model_name)
                            logging.info(f"AI: Switched to fallback model: {self.model_name}")
                            response = await self.model.generate_content_async(prompt)
                            return response.text
                except Exception as ef:
                    return f"Ошибка ИИ (даже при поиске замены): {str(ef)}"
            
            return f"Ошибка ИИ: {str(e)}"

ai_service = AIService()
