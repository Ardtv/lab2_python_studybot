from pathlib import Path

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from bot.services.database import save_document
from bot.services.document_processor import extract_text_from_pdf, extract_text_from_txt

router = Router()

MAX_FILE_SIZE = 20 * 1024 * 1024
UPLOAD_DIR = Path(__file__).resolve().parents[2] / "data" / "uploads"


@router.message(F.document)
async def process_document(message: Message, state: FSMContext) -> None:
    """Обрабатывает отправленный пользователем документ"""
    document = message.document
    bot = message.bot
    if document is None or bot is None or message.from_user is None:
        return
    file_name = document.file_name
    if file_name is None:
        await message.answer("Не удалось получить имя файла")
        return
    if not file_name.lower().endswith((".pdf", ".txt")):
        await message.answer("Поддерживаются только файлы PDF и TXT")
        return
    if document.file_size is not None and document.file_size > MAX_FILE_SIZE:
        await message.answer("Размер файла не должен превышать 20 МБ")
        return
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    file_name = Path(file_name).name
    file_path = UPLOAD_DIR / file_name
    telegram_file = await bot.get_file(document.file_id)
    if telegram_file.file_path is None:
        await message.answer("Не удалось получить файл")
        return
    await bot.download_file(telegram_file.file_path, destination=file_path)
    try:
        if file_name.lower().endswith(".pdf"):
            extracted_text = extract_text_from_pdf(file_path)
        elif file_name.lower().endswith(".txt"):
            extracted_text = extract_text_from_txt(file_path)
    except (FileNotFoundError, ValueError) as error:
        await message.answer(str(error))
        return
    await state.update_data(document_text=extracted_text, document_name=file_name)
    save_document(message.from_user.id, file_name)
    await message.answer(f"Файл {file_name} успешно сохранен!\nРазмер: {document.file_size} байт")
