from bot.services.llm_service import ask_llm

TEST_FORMAT_EXAMPLE = """[
  {
    "question": "Текст вопроса",
    "options": ["Вариант 1", "Вариант 2", "Вариант 3", "Вариант 4"],
    "correct": 1
  }
]"""


async def generate_test(document_text: str, api_key: str) -> str:
    """Генерирует тест по прикрепленному материалу"""
    document_text = document_text[:15000]
    prompt = ("Составь тест по учебному материалу ниже\n"
              "Нужно 5-7 вопросов, у каждого по 3-4 варианта ответа, правильный только 1\n"
              "В поле correct укажи номер правильного варианта, начиная с 1\n"
              "Верни только JSON без пояснений и лишнего текста\n\n"
              f"Формат ответа: {TEST_FORMAT_EXAMPLE}\n\n"
              f"Учебный материал: {document_text}")
    answer = await ask_llm(prompt, api_key)
    return answer.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
