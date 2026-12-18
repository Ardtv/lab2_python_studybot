from groq import AsyncGroq

MODEL_NAME = "openai/gpt-oss-120b"


async def ask_llm(prompt: str, api_key: str) -> str:
    """Отправляет запрос модели Groq и возвращает текст её ответа."""
    client = AsyncGroq(api_key=api_key)
    response = await client.chat.completions.create(model=MODEL_NAME, messages=[{"role": "user", "content": prompt}])
    content = response.choices[0].message.content
    return content or "Модель вернула пустой ответ"
