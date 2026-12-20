import re

from analyzer.models import Chunk
from analyzer.retrieval.loaders import ParsedDocument

_PARAGRAPH_RE = re.compile(r"\n\s*\n")
_SENTENCE_RE = re.compile(r"(?<=[.!?])\s+")


def _split_long(text: str, max_len: int) -> list[str]:
    """Cut text that is longer than max_len, preferably at a space."""
    pieces: list[str] = []
    while len(text) > max_len:
        cut = text.rfind(" ", 0, max_len)
        if cut <= 0:
            cut = max_len
        pieces.append(text[:cut].strip())
        text = text[cut:].strip()
    if text:
        pieces.append(text)
    return pieces


def split_into_units(text: str, max_len: int) -> list[str]:
    """Paragraphs -> sentences. Every unit is at most max_len characters."""
    units: list[str] = []
    for paragraph in _PARAGRAPH_RE.split(text):
        flat = " ".join(paragraph.split())  # collapse all whitespace
        if not flat:
            continue
        for sentence in _SENTENCE_RE.split(flat):
            units.extend(_split_long(sentence, max_len))
    return units


def _overlap_tail(units: list[str], overlap: int) -> list[str]:
    """The last units of a chunk, as many as fit in `overlap` characters."""
    tail: list[str] = []
    total = 0
    for unit in reversed(units):
        total += len(unit) + (1 if tail else 0)
        if total > overlap:
            break
        tail.insert(0, unit)
    return tail


def pack_units(units: list[str], chunk_size: int, overlap: int) -> list[str]:
    chunks: list[str] = []
    current: list[str] = []
    for unit in units:
        if current and len(" ".join([*current, unit])) > chunk_size:
            chunks.append(" ".join(current))
            current = _overlap_tail(current, overlap)
            if current and len(" ".join([*current, unit])) > chunk_size:
                current = []  # the overlap would make the chunk too big, so skip it
        current.append(unit)
    if current:
        chunks.append(" ".join(current))
    return chunks


def chunk_document(
    parsed: ParsedDocument, *, chunk_size: int = 800, overlap: int = 150
) -> list[Chunk]:
    """Split a document into chunks. Chunks never cross a page boundary."""
    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive")
    if not 0 <= overlap < chunk_size:
        raise ValueError("overlap must be 0 or more, and smaller than chunk_size")

    document_id = parsed.document.document_id
    chunks: list[Chunk] = []
    position = 0
    for page in parsed.pages:
        units = split_into_units(page.text, chunk_size)
        for text in pack_units(units, chunk_size, overlap):
            chunks.append(
                Chunk(
                    chunk_id=f"{document_id}-{position:04d}",
                    document_id=document_id,
                    text=text,
                    position=position,
                    page=page.page,
                )
            )
            position += 1
    return chunks
