from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import Message

from bot.keyboards.main_menu import get_main_menu

router = Router()


@router.message(CommandStart())
async def start_command(message: Message) -> None:
    """Обрабатывает команду /start и отправляет пользователю приветственное сообщение с главным меню"""

    await message.answer("Привет! Я StudyMind - твой AI-помощник "
                         "для подготовки к экзаменам.\n\n"
                         "Загрузи учебные материалы, задавай вопросы "
                         "и проверяй свои знания!",
                         reply_markup=get_main_menu()
                         )
