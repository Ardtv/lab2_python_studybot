from aiogram.types import KeyboardButton, ReplyKeyboardMarkup


def get_main_menu() -> ReplyKeyboardMarkup:
    """Создает клавиатуру главного меню бота"""

    keyboard = [
        [KeyboardButton(text="Задать вопрос")],
        [KeyboardButton(text="Создать тест")],
        [KeyboardButton(text="Мой прогресс")],
    ]

    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)
