import json

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message
from groq import APIError

from bot.services.database import get_recent_documents, get_recent_results, save_test_result
from bot.services.llm_service import ask_llm
from bot.services.test_generator import generate_test

router = Router()


async def send_long_message(message: Message, text: str) -> None:
    """Отправляет длинный текст несколькими сообщениями"""
    max_length = 4_000
    for start in range(0, len(text), max_length):
        await message.answer(text[start : start + max_length])


class QuestionState(StatesGroup):
    """Состояния взаимодействия пользователя с учебным материалом"""

    waiting_for_question = State()


class TestState(StatesGroup):
    """Состояние прохождения теста"""

    waiting_for_answer = State()


async def send_test_question(message: Message, state: FSMContext) -> None:
    """Отправляет пользователю текущий вопрос теста"""
    data = await state.get_data()
    questions = data["questions"]
    current_question = data["current_question"]
    question = questions[current_question]
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=option, callback_data=f"answer_{current_question}_{index}")]
            for index, option in enumerate(question["options"])
        ]
    )
    await message.answer(question["question"], reply_markup=keyboard)


@router.message(F.text == "Задать вопрос")
async def process_question_button(message: Message, state: FSMContext) -> None:
    """Переводит пользователя в режим вопросов по учебному материалу"""
    data = await state.get_data()
    if not data.get("document_text"):
        await message.answer("Сначала загрузите учебные материалы в формате PDF или TXT")
        return
    await state.set_state(QuestionState.waiting_for_question)
    await message.answer("Напиши свой вопрос по загруженному учебному материалу")


@router.message(F.text == "Создать тест")
async def process_test_button(message: Message, state: FSMContext, groq_api_key: str) -> None:
    """Обрабатывает нажатие кнопки "Создать тест" """
    await state.set_state(None)
    data = await state.get_data()
    document_text = data.get("document_text")
    if not document_text:
        await message.answer("Сначала загрузите учебные материалы в формате PDF или TXT")
        return
    try:
        test = await generate_test(document_text, groq_api_key)
    except APIError:
        await message.answer("Ошибка генерации теста. Повторите попытку или проверьте загруженные материалы")
        return
    try:
        questions = json.loads(test)
    except json.JSONDecodeError:
        await message.answer("Не удалось обработать сгенерированный тест. Попробуйте еще раз")
        return
    if not isinstance(questions, list) or not questions:
        await message.answer("Не удалось создать корректный тест. Попробуйте еще раз")
        return
    await state.update_data(questions=questions, current_question=0, user_answers=[])
    await state.set_state(TestState.waiting_for_answer)
    await send_test_question(message, state)


@router.callback_query(TestState.waiting_for_answer, F.data.startswith("answer_"))
async def process_test_answer(callback: CallbackQuery, state: FSMContext) -> None:
    """Обрабатывает ответ пользователя на вопрос теста"""
    await callback.answer()
    message = callback.message
    if callback.data is None or not isinstance(message, Message):
        return
    callback_data = callback.data.split("_")
    question_index = int(callback_data[1])
    answer_index = int(callback_data[2])
    data = await state.get_data()
    questions = data["questions"]
    current_question = data["current_question"]
    if question_index != current_question:
        return
    if not 0 <= answer_index < len(questions[current_question]["options"]):
        return
    user_answers = data.get("user_answers", [])
    user_answers.append(answer_index)
    await state.update_data(user_answers=user_answers)
    current_question += 1
    await state.update_data(current_question=current_question)
    if current_question < len(questions):
        await send_test_question(message, state)
    else:
        correct_answers = 0
        review_lines: list[str] = []
        for number, (question, user_answer) in enumerate(zip(questions, user_answers), start=1):
            is_correct = user_answer + 1 == question["correct"]
            if is_correct:
                correct_answers += 1
                result = "Верно"
            else:
                result = "Неверно"
            review_lines.append(
                f"Вопрос {number}: {question['question']}\n"
                f"Твой ответ: {question['options'][user_answer]}\n"
                f"Результат: {result}"
            )
            if not is_correct:
                review_lines.append(f"Правильный ответ: {question['options'][question['correct'] - 1]}")
        total_questions = len(questions)
        await message.answer(f"Тест завершен!\nТвой результат: {correct_answers} из {total_questions}")
        await send_long_message(message, "\n\n".join(review_lines))
        save_test_result(
            callback.from_user.id,
            data.get("document_name", "без названия"),
            correct_answers,
            total_questions,
        )
        await state.set_state(None)
        await state.update_data(questions=[], current_question=0, user_answers=[])


@router.message(F.text == "Мой прогресс")
async def process_progress_button(message: Message, state: FSMContext) -> None:
    """Обрабатывает нажатие кнопки "Мой прогресс" """
    await state.set_state(None)
    if message.from_user is None:
        return
    user_id = message.from_user.id
    results = get_recent_results(user_id)
    documents = get_recent_documents(user_id)
    if not results and not documents:
        await message.answer("Пока нет данных. Загрузите материал и пройдите тест")
        return
    else:
        lines = ["Последние тесты:"]
        for name, score, total, date in results:
            lines.append(f"{name}: {score} из {total} ({date})")
        lines.append("\nЗагруженные документы:")
        for name, date in documents:
            lines.append(f"{name} - {date}")
        await send_long_message(message, "\n".join(lines))


@router.message(QuestionState.waiting_for_question, F.text)
async def process_user_question(message: Message, state: FSMContext, groq_api_key: str) -> None:
    """Обрабатывает вопрос пользователя по загруженному документу"""
    data = await state.get_data()
    document_text = data.get("document_text")
    question = message.text
    prompt = (
        "Ответь на вопрос пользователя, используя предоставленный учебный материал.\n"
        "Если ответа в материале нет, сообщи об этом.\n\n"
        f"Учебный материал:\n{document_text}\n\n"
        f"Вопрос пользователя:\n{question}"
    )
    try:
        answer = await ask_llm(prompt, groq_api_key)
    except APIError:
        await message.answer("Не удалось получить ответ. Попробуй ещё раз или загрузи материал поменьше")
        return
    await send_long_message(message, answer)
