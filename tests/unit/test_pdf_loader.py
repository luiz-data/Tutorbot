"""Unit tests for pdf_loader.py."""

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from tutorbot.rag.pdf_loader import PDFLoader


@pytest.fixture
def loader() -> PDFLoader:
    return PDFLoader()


# ---------------------------------------------------------------------------
# _clean_text
# ---------------------------------------------------------------------------


def test_double_spaces_normalized(loader: PDFLoader) -> None:
    assert loader._clean_text("a  b") == "a b"
    assert loader._clean_text("texto  com   espaços") == "texto com espaços"


def test_clean_text_removes_extra_newlines(loader: PDFLoader) -> None:
    text = "linha 1\n\n\n\nlinha 2"
    result = loader._clean_text(text)
    assert "\n\n\n" not in result


# ---------------------------------------------------------------------------
# _chunk_text / chunk_size_respected
# ---------------------------------------------------------------------------


def test_chunk_size_respected(loader: PDFLoader) -> None:
    text = "x" * 5000
    chunks = loader._chunk_text(text, source="livro_1.pdf", page=1)
    assert all(len(c["text"]) <= 800 for c in chunks)
    assert len(chunks) > 1


def test_metadata_present(loader: PDFLoader) -> None:
    chunks = loader._chunk_text("word " * 200, source="livro_1.pdf", page=3)
    assert chunks
    for c in chunks:
        assert "text" in c
        assert c["source"] == "livro_1.pdf"
        assert c["page"] == 3
        assert "chunk_id" in c


# ---------------------------------------------------------------------------
# load_file
# ---------------------------------------------------------------------------


def test_empty_page_skipped(tmp_path: Path, loader: PDFLoader) -> None:
    page_with_text = MagicMock()
    page_with_text.extract_text.return_value = "Pipeline de dados é essencial."

    page_empty = MagicMock()
    page_empty.extract_text.return_value = ""

    mock_reader = MagicMock()
    mock_reader.pages = [page_with_text, page_empty, page_with_text]

    with patch("tutorbot.rag.pdf_loader.PdfReader", return_value=mock_reader):
        pdf_file = tmp_path / "livro_1.pdf"
        pdf_file.write_bytes(b"%PDF-1.4 fake")
        chunks = loader.load_file(pdf_file)

    assert len(chunks) > 0
    assert all(c["source"] == "livro_1.pdf" for c in chunks)


def test_corrupted_pdf_skipped(tmp_path: Path, loader: PDFLoader) -> None:
    with patch(
        "tutorbot.rag.pdf_loader.PdfReader", side_effect=Exception("corrupt PDF")
    ):
        pdf_file = tmp_path / "corrupt.pdf"
        pdf_file.write_bytes(b"not a pdf")
        result = loader.load_file(pdf_file)
    assert result == []


# ---------------------------------------------------------------------------
# load_directory
# ---------------------------------------------------------------------------


def test_directory_not_found(loader: PDFLoader) -> None:
    with pytest.raises(FileNotFoundError, match="not found"):
        loader.load_directory(Path("/nonexistent/path/to/pdfs"))
