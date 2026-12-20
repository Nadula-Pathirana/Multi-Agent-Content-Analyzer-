import re
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from pathlib import Path

from pypdf import PdfReader

from analyzer.models import ParseStatus, SourceDocument


@dataclass(frozen=True)
class ParsedPage:
    text: str
    page: int | None  # None for txt and md; 1, 2, 3... for PDF


@dataclass
class ParsedDocument:
    document: SourceDocument
    pages: list[ParsedPage] = field(default_factory=list)


class DocumentLoader(ABC):
    """Reads one kind of file. Add a new loader here to support a new file type."""

    extensions: tuple[str, ...] = ()

    @abstractmethod
    def read_pages(self, path: Path) -> list[ParsedPage]:
        """Return the pages of the file. Raise an exception if it cannot be read."""


class TextLoader(DocumentLoader):
    extensions = (".txt", ".md")

    def read_pages(self, path: Path) -> list[ParsedPage]:
        text = path.read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n")
        return [ParsedPage(text=text, page=None)]


_HYPHEN_BREAK_RE = re.compile(r"(\w)-\n(\w)")  # "learn-\ning" -> "learning"
_SINGLE_NEWLINE_RE = re.compile(r"(?<!\n)\n(?!\n)")  # line wraps inside a paragraph


def clean_pdf_text(text: str) -> str:
    """Small clean-up of text extracted from a PDF."""
    text = text.replace("\r\n", "\n")
    text = _HYPHEN_BREAK_RE.sub(r"\1\2", text)
    return _SINGLE_NEWLINE_RE.sub(" ", text)


class PdfLoader(DocumentLoader):
    extensions = (".pdf",)

    def read_pages(self, path: Path) -> list[ParsedPage]:
        reader = PdfReader(str(path))
        if reader.is_encrypted:
            raise ValueError("The PDF is password protected.")
        return [
            ParsedPage(text=clean_pdf_text(page.extract_text() or ""), page=number)
            for number, page in enumerate(reader.pages, start=1)
        ]


_LOADERS: dict[str, DocumentLoader] = {
    extension: loader for loader in (TextLoader(), PdfLoader()) for extension in loader.extensions
}

SUPPORTED_EXTENSIONS: tuple[str, ...] = tuple(_LOADERS)


def _failed(path: Path, document_id: str, reason: str) -> ParsedDocument:
    document = SourceDocument(
        document_id=document_id,
        file_name=path.name,
        file_type=path.suffix.lower().lstrip(".") or "unknown",
        parse_status=ParseStatus.FAILED,
        parse_error=reason,
    )
    return ParsedDocument(document=document)


def load_file(path: Path, document_id: str) -> ParsedDocument:
    """Load one file. Never raises for a bad file: it returns a FAILED document instead."""
    loader = _LOADERS.get(path.suffix.lower())
    if loader is None:
        return _failed(path, document_id, f"Unsupported file type: {path.suffix or 'none'}")

    try:
        pages = loader.read_pages(path)
    except Exception as exc:
        return _failed(path, document_id, f"Could not read the file: {exc}")

    pages = [page for page in pages if page.text.strip()]
    if not pages:
        return _failed(path, document_id, "No readable text found in the file.")

    document = SourceDocument(
        document_id=document_id,
        file_name=path.name,
        file_type=path.suffix.lower().lstrip("."),
    )
    return ParsedDocument(document=document, pages=pages)
