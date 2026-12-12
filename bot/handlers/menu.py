from aiogram import Router, F
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from bot.services.llm_service import ask_llm
from groq import APIError

router = Router()


async def send_too_long_message(message: Message, text: str) -> None:
    """Отправляет длинный текст несколькими сообщениями"""
    max_length = 4_000
    for start in range(0, len(text), max_length):
        await message.answer(text[start: start + max_length])


class QuestionState(StatesGroup):
    """Состояния взаимодействия пользователя с учебным материалом."""

    waiting_for_question = State()


@router.message(F.text == "Задать вопрос")
async def process_question_button(message: Message, state: FSMContext) -> None:
    """Переводит пользователя в режим вопросов по учебному материалу."""
    data = await state.get_data()
    if not data.get("document_text"):
        await message.answer("Сначала загрузите учебные материалы в формате PDF или TXT")
        return
    await state.set_state(QuestionState.waiting_for_question)
    await message.answer("Напиши свой вопрос по загруженному учебному материалу")


@router.message(F.text == "Создать тест")
async def process_test_button(message: Message, state: FSMContext) -> None:
    """Обрабатывает нажатие кнопки "Создать тест" """
    await state.set_state(None)
    await message.answer("Здесь ты можешь создавать тесты по своим учебным материалам")


@router.message(F.text == "Карточки")
async def process_cards_button(message: Message, state: FSMContext) -> None:
    """Обрабатывает нажатие кнопки "Карточки" """
    await state.set_state(None)
    await message.answer("Здесь будут создаваться карточки для запоминания информации")


@router.message(F.text == "Мой прогресс")
async def process_progress_button(message: Message, state: FSMContext) -> None:
    """Обрабатывает нажатие кнопки "Мой прогресс" """
    await state.set_state(None)
    await message.answer("Здесь будет отображаться твой прогресс обучения")


@router.message(QuestionState.waiting_for_question, F.text)
async def process_user_question(message: Message, state: FSMContext, groq_api_key: str) -> None:
    """Обрабатывает вопрос пользователя по загруженному документу"""
    data = await state.get_data()
    document_text = data.get("document_text")
    question = message.text
    prompt = ("Ответь на вопрос пользователя, используя предоставленный учебный материал.\n"
              "Если ответа в материале нет, сообщи об этом.\n\n"
              f"Учебный материал:\n{document_text}\n\n"
              f"Вопрос пользователя:\n{question}")
    try:
        answer = await ask_llm(prompt, groq_api_key)
    except APIError:
        await message.answer("Не удалось получить ответ. Попробуй ещё раз или загрузи материал поменьше")
        return
    await send_too_long_message(message, answer)
