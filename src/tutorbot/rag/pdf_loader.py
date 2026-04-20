"""PDF extraction, cleaning, and chunking."""

import logging
import re
from pathlib import Path

from pypdf import PdfReader

from tutorbot.core.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class PDFLoader:
    """Carrega PDFs e retorna chunks prontos para indexação.

    Normaliza espaços duplos do livro_1.pdf (tradução Google Translate)
    e trata páginas sem texto do livro_2.pdf com warning.
    """

    def _clean_text(self, text: str) -> str:
        """Normaliza espaços duplos e quebras de linha excessivas."""
        text = re.sub(r"  +", " ", text)
        text = re.sub(r"\n{3,}", "\n\n", text)
        return text.strip()

    def _chunk_text(self, text: str, source: str, page: int) -> list[dict]:
        """Split text into overlapping chunks with metadata."""
        chunks: list[dict] = []
        start = 0
        index = 0
        while start < len(text):
            end = start + settings.chunk_size
            chunk_text = text[start:end].strip()
            if chunk_text:
                chunks.append(
                    {
                        "text": chunk_text,
                        "source": source,
                        "page": page,
                        "chunk_id": f"{source}_p{page}_c{index}",
                    }
                )
                index += 1
            start += settings.chunk_size - settings.chunk_overlap
        return chunks

    def load_file(self, path: Path) -> list[dict]:
        """Extract and chunk text from a single PDF file.

        Pages with no extractable text are skipped with a warning.
        Returns a list of chunk dicts with text, source, page, chunk_id.
        """
        source = path.name
        all_chunks: list[dict] = []

        try:
            reader = PdfReader(str(path))
        except Exception as e:
            logger.error("Erro ao processar %s: %s", path, e)
            return []

        for page_num, page in enumerate(reader.pages, start=1):
            raw = page.extract_text() or ""
            if not raw.strip():
                logger.warning("Página %d de %s sem texto", page_num, source)
                continue
            cleaned = self._clean_text(raw)
            chunks = self._chunk_text(cleaned, source, page_num)
            all_chunks.extend(chunks)

        return all_chunks

    def load_directory(self, directory: Path | None = None) -> list[dict]:
        """Load all PDFs from a directory.

        Returns a flat list of chunk dicts from all PDFs found.
        Raises FileNotFoundError if the directory does not exist.
        """
        pdf_dir = directory or Path(settings.pdf_data_dir)
        if not pdf_dir.exists():
            raise FileNotFoundError(f"PDF directory not found: {pdf_dir}")

        all_chunks: list[dict] = []
        for pdf_path in sorted(pdf_dir.glob("*.pdf")):
            logger.info("Loading PDF: %s", pdf_path.name)
            chunks = self.load_file(pdf_path)
            all_chunks.extend(chunks)
            logger.info("Loaded %d chunks from '%s'.", len(chunks), pdf_path.name)

        return all_chunks
