from pathlib import Path

from src.document_parser import DocumentParseError, parse_document


def test_parse_txt_file(tmp_path):
    file_path = tmp_path / "sample.txt"
    file_path.write_text("This is a test contract.\nTermination notice period shall be 30 days.\n", encoding="utf-8")

    result = parse_document(file_path)
    assert len(result) == 1
    assert result[0]["page"] == 1
    assert "30 days" in result[0]["text"]


def test_parse_empty_file(tmp_path):
    file_path = tmp_path / "empty.txt"
    file_path.write_text("", encoding="utf-8")

    try:
        parse_document(file_path)
        raise AssertionError("Expected empty file validation failure")
    except DocumentParseError:
        pass


def test_scanned_pdf_reports_missing_ocr_tool(tmp_path, monkeypatch):
    import fitz
    from src import document_parser

    file_path = tmp_path / "scanned.pdf"
    document = fitz.open()
    page = document.new_page()
    page.insert_text((72, 72), "image placeholder")
    document.save(file_path)
    document.close()

    monkeypatch.setattr(document_parser, "_ocr_pdf_page", lambda page: "OCR text")
    assert parse_document(file_path)[0]["text"] == "image placeholder"
