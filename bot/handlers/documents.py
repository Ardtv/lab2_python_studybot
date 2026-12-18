from aiogram import Router, F
from aiogram.types import Message
from pathlib import Path
from bot.services.document_processor import extract_text_from_pdf, extract_text_from_txt
from aiogram.fsm.context import FSMContext
from bot.services.database import save_document

router = Router()

MAX_FILE_SIZE = 20 * 1024 * 1024
UPLOAD_DIR = Path(__file__).resolve().parents[2] / "data" / "uploads"

@router.message(F.document)
async def process_document(message: Message, state: FSMContext) -> None:
    """Обрабатывает отправленный пользователем документ"""
    document = message.document
    if not document.file_name.lower().endswith((".pdf", ".txt")):
        await message.answer("Поддерживаются только файлы PDF и TXT")
        return
    if document.file_size > MAX_FILE_SIZE:
        await message.answer("Размер файла не должен превышать 20 МБ")
        return
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    file_name = Path(document.file_name).name
    file_path = UPLOAD_DIR / file_name
    telegram_file = await message.bot.get_file(document.file_id)
    await message.bot.download_file(telegram_file.file_path, destination=file_path)
    try:
        if document.file_name.lower().endswith(".pdf"):
            extracted_text = extract_text_from_pdf(file_path)
        elif document.file_name.lower().endswith(".txt"):
            extracted_text = extract_text_from_txt(file_path)
    except (FileNotFoundError, ValueError) as error:
        await message.answer(str(error))
        return
    await state.update_data(document_text=extracted_text, document_name=file_name)
    save_document(message.from_user.id, file_name)
    await message.answer(
        f"Файл {file_name} успешно сохранен!\n"
        f"Размер: {document.file_size} байт"
    )