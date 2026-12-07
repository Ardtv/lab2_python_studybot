from pathlib import Path
from pypdf import PdfWriter

import pytest

from bot.services.document_processor import extract_text_from_txt, extract_text_from_pdf


def test_extract_text_from_txt_success(tmp_path: Path) -> None:
    """Проверяет успешное извлечение текста из TXT-файла"""
    file_path = tmp_path / "test.txt"
    file_path.write_text("Привет, StudyMind", encoding="utf-8")
    result = extract_text_from_txt(file_path)
    assert result == "Привет, StudyMind"


def test_extract_text_from_txt_file_not_found(tmp_path: Path) -> None:
    """Проверяет обработку отсутствующего TXT-файла"""
    file_path = tmp_path / "missing.txt"
    with pytest.raises(FileNotFoundError):
        extract_text_from_txt(file_path)


def test_extract_text_from_txt_incorrect_coding(tmp_path: Path) -> None:
    """Проверяет обработку неверной версии кодировки TXT-файла"""
    file_path = tmp_path / "incorrect_encoding.txt"
    file_path.write_bytes(b"\xff\xfe\xfa")
    with pytest.raises(ValueError):
        extract_text_from_txt(file_path)


def test_extract_text_from_pdf_success() -> None:
    """Проверяет успешное извлечение текста из PDF-файла"""
    file_path = Path("tests/fixtures/sample.pdf")
    result = extract_text_from_pdf(file_path)
    assert "StudyMind" in result
    assert "тестовый PDF-файл" in result


def test_extract_text_from_pdf_file_not_found(tmp_path: Path) -> None:
    """Проверяет обработку отсутствующего PDF-файла"""
    file_path = tmp_path / "missing.pdf"
    with pytest.raises(FileNotFoundError):
        extract_text_from_pdf(file_path)


def test_extract_text_from_pdf_invalid_format(tmp_path: Path) -> None:
    """Проверяет обработку PDF-файла с неверным форматом"""
    file_path = tmp_path / "invalid.pdf"
    file_path.write_text("Это не PDF-файл", encoding="utf-8")
    with pytest.raises(ValueError):
        extract_text_from_pdf(file_path)


def test_extract_text_from_pdf_empty(tmp_path: Path) -> None:
    """Проверяет обработку PDF-файла без страниц"""
    file_path = tmp_path / "empty.pdf"
    writer = PdfWriter()
    with file_path.open("wb") as file:
        writer.write(file)

    with pytest.raises(ValueError, match="не содержит страниц"):
        extract_text_from_pdf(file_path)


def test_extract_text_from_pdf_encrypted(tmp_path: Path) -> None:
    """Проверяет обработку PDF-файла, защищённого паролем"""
    file_path = tmp_path / "encrypted.pdf"
    writer = PdfWriter()
    writer.add_blank_page(width=200, height=200)
    writer.encrypt("12345")
    with file_path.open("wb") as file:
        writer.write(file)

    with pytest.raises(ValueError, match="защищён паролем"):
        extract_text_from_pdf(file_path)
