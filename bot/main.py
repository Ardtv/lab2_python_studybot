import asyncio
import logging
import os

from aiogram import Bot, Dispatcher
from dotenv import load_dotenv
from bot.services.database import init_db

from bot.handlers.start import router
from bot.handlers.menu import router as menu_router
from bot.handlers.documents import router as documents_router


async def main() -> None:
    """Основная функция приложения.
        Загружает настройки, создаёт бота и диспетчер,
        подключает обработчики и запускает получение
        обновлений от Telegram.
        """

    load_dotenv()
    init_db()
    token = os.getenv("BOT_TOKEN")
    groq_api_key = os.getenv("GROQ_API_KEY")
    if not token:
        raise ValueError("Токен бота не найден")
    if not groq_api_key:
        raise ValueError("Ключ Groq API не найден")
    logging.basicConfig(level=logging.INFO)
    dp = Dispatcher(groq_api_key=groq_api_key)
    dp.include_router(router)
    dp.include_router(menu_router)
    dp.include_router(documents_router)
    async with Bot(token=token) as bot:
        await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
