from pathlib import Path

import pymupdf
import pytesseract
from PIL import Image


def extract_text_from_txt(file_path: Path) -> str:
    """Извлекает текст из TXT-файла"""
    try:
        return file_path.read_text(encoding="utf-8")
    except FileNotFoundError as error:
        raise FileNotFoundError(f"Файл отсутствует: {file_path}") from error
    except UnicodeDecodeError as error:
        raise ValueError("Не удалось прочитать файл: неподдерживаемая кодировка") from error


def is_text_readable(text: str) -> bool:
    """Проверяет, достаточно ли читаемого текста извлечено из PDF"""
    characters = [char for char in text if not char.isspace()]
    if len(characters) < 30:
        return False
    letters = sum(char.isalpha() for char in characters)
    return letters / len(characters) >= 0.35


def recognize_page(page: pymupdf.Page) -> str:
    """Распознаёт текст страницы PDF с помощью OCR"""
    pixmap = page.get_pixmap(matrix=pymupdf.Matrix(3, 3), alpha=False)
    image = Image.frombytes("RGB", (pixmap.width, pixmap.height), pixmap.samples)
    return pytesseract.image_to_string(image, lang="rus+eng", config="--psm 6")


def extract_text_from_pdf(file_path: Path) -> str:
    """Извлекает текст из PDF с автоматическим использованием OCR"""
    try:
        if not file_path.exists():
            raise FileNotFoundError(f"Файл не найден: {file_path}")
        with pymupdf.open(file_path) as pdf:
            if pdf.needs_pass:
                raise ValueError("Не удалось прочитать PDF-файл: документ защищён паролем")
            if len(pdf) == 0:
                raise ValueError("PDF-файл не содержит страниц")
            result = []
            for page in pdf:
                extracted_text = page.get_text("text")
                if is_text_readable(extracted_text):
                    result.append(extracted_text)
                else:
                    recognized_text = recognize_page(page)
                    result.append(recognized_text)
            return "\n".join(result)
    except FileNotFoundError as error:
        raise FileNotFoundError(f"Файл не найден: {file_path}") from error
    except pymupdf.FileDataError as error:
        raise ValueError("Не удалось прочитать PDF-файл: файл повреждён или имеет неверный формат") from error
