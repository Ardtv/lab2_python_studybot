import asyncio
import logging
import os

from aiogram import Bot, Dispatcher
from dotenv import load_dotenv

from bot.handlers.start import router


async def main() -> None:
    """Основная функция приложения.
        Загружает настройки, создаёт бота и диспетчер,
        подключает обработчики и запускает получение
        обновлений от Telegram.
        """

    load_dotenv()
    token = os.getenv("BOT_TOKEN")
    if not token:
        raise ValueError("Токен бота не найден")
    logging.basicConfig(level=logging.INFO)
    dp = Dispatcher()
    dp.include_router(router)
    async with Bot(token=token) as bot:
        await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
