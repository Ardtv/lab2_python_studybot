from aiogram.types import ReplyKeyboardMarkup, KeyboardButton


def get_main_menu() -> ReplyKeyboardMarkup:
    """Создает клавиатуру главного меню бота"""

    keyboard = [
        [KeyboardButton(text="Задать вопрос")],
        [KeyboardButton(text="Создать тест")],
        [KeyboardButton(text="Карточки")],
        [KeyboardButton(text="Мой прогресс")]
    ]

    return ReplyKeyboardMarkup(
        keyboard=keyboard,
        resize_keyboard=True
    )
