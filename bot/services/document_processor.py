from pathlib import Path
from pypdf import PdfReader
from pypdf.errors import PdfReadError, FileNotDecryptedError


def extract_text_from_txt(file_path: Path) -> str:
    """Извлечение текста из txt-файла"""
    try:
        return file_path.read_text(encoding="utf-8")
    except FileNotFoundError as error:
        raise FileNotFoundError(f"Файл отсутствует: {file_path}") from error
    except UnicodeDecodeError as error:
        raise ValueError("Не удалось прочитать файл: неподдерживаемая кодировка") from error


def extract_text_from_pdf(file_path: Path) -> str:
    """Извлекает текст из pdf-файла"""
    try:
        pdf = PdfReader(file_path)
        if len(pdf.pages) == 0:
            raise ValueError("PDF-файл не содержит страниц")
        result = ""
        for page in pdf.pages:
            result += page.extract_text() or ""

        return result
    except FileNotFoundError as error:
        raise FileNotFoundError(f"Файл не найден: {file_path}") from error
    except FileNotDecryptedError as error:
        raise ValueError("Не удалось прочитать PDF-файл: документ защищён паролем") from error
    except PdfReadError as error:
        raise ValueError(f"Не удалось прочитать PDF-файл: файл повреждён или имеет неверный формат") from error
