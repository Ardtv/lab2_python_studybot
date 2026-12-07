from aiogram import Router, F
from aiogram.types import Message

router = Router()


@router.message(F.text == "Задать вопрос")
async def process_question_button(message: Message) -> None:
    """Обрабатывает нажатие кнопки "Задать вопрос" """
    await message.answer("Здесь ты сможешь задавать вопросы по своим учебным материалам")


@router.message(F.text == "Создать тест")
async def process_test_button(message: Message) -> None:
    """Обрабатывает нажатие кнопки "Создать тест" """
    await message.answer("Здесь ты можешь создавать тесты по своим учебным материалам")


@router.message(F.text == "Карточки")
async def process_cards_button(message: Message) -> None:
    """Обрабатывает нажатие кнопки "Карточки" """
    await message.answer("Здесь будут создаваться карточки для запоминания информации")


@router.message(F.text == "Мой прогресс")
async def process_progress_button(message: Message) -> None:
    """Обрабатывает нажатие кнопки "Мой прогресс" """
    await message.answer("Здесь будет отображаться твой прогресс обучения")
