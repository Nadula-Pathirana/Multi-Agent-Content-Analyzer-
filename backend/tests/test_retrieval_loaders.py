from collections.abc import Callable
from pathlib import Path

from analyzer.models import ParseStatus
from analyzer.retrieval.loaders import clean_pdf_text, load_file


def test_load_txt_file(tmp_path: Path) -> None:
    path = tmp_path / "a.txt"
    path.write_text("Hello world.\r\nSecond line.", encoding="utf-8")

    parsed = load_file(path, "doc1")

    assert parsed.document.parse_status == ParseStatus.OK
    assert parsed.document.file_type == "txt"
    assert parsed.pages[0].page is None
    assert "\r" not in parsed.pages[0].text


def test_load_markdown_file(tmp_path: Path) -> None:
    path = tmp_path / "a.md"
    path.write_text("# Title\n\nSome text.", encoding="utf-8")
    assert load_file(path, "doc1").document.file_type == "md"


def test_unsupported_file_type_is_reported_not_raised(tmp_path: Path) -> None:
    path = tmp_path / "a.docx"
    path.write_text("x", encoding="utf-8")

    parsed = load_file(path, "doc1")

    assert parsed.document.parse_status == ParseStatus.FAILED
    assert "Unsupported" in (parsed.document.parse_error or "")
    assert parsed.pages == []


def test_empty_file_is_reported(tmp_path: Path) -> None:
    path = tmp_path / "empty.txt"
    path.write_text("   \n\n", encoding="utf-8")
    assert load_file(path, "doc1").document.parse_status == ParseStatus.FAILED


def test_pdf_pages_are_numbered(tmp_path: Path, make_pdf: Callable[[list[str]], bytes]) -> None:
    path = tmp_path / "two_pages.pdf"
    path.write_bytes(make_pdf(["Hello first page", "Hello second page"]))

    parsed = load_file(path, "doc1")

    assert parsed.document.parse_status == ParseStatus.OK
    assert [page.page for page in parsed.pages] == [1, 2]
    assert "first page" in parsed.pages[0].text
    assert "second page" in parsed.pages[1].text


def test_corrupt_pdf_is_reported_not_raised(tmp_path: Path) -> None:
    path = tmp_path / "broken.pdf"
    path.write_bytes(b"this is not a pdf")

    parsed = load_file(path, "doc1")

    assert parsed.document.parse_status == ParseStatus.FAILED
    assert parsed.document.parse_error


def test_clean_pdf_text_joins_hyphenated_words_and_line_wraps() -> None:
    raw = "Adaptive learn-\ning tools help\nstudents.\n\nNew paragraph."
    assert clean_pdf_text(raw) == "Adaptive learning tools help students.\n\nNew paragraph."
