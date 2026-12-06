import io

import pytest
from docx import Document

from app.document_processing.chunk import chunk_document
from app.document_processing.extract import clean_text, extract_document, validate_upload


def test_rejects_unsupported_and_invalid_files():
    with pytest.raises(ValueError):
        validate_upload("contract.txt", b"text")
    with pytest.raises(ValueError):
        validate_upload("contract.pdf", b"not a pdf")


def test_extracts_docx_paragraphs_tables_and_chunks():
    doc = Document()
    doc.add_paragraph("Section 1 Payment")
    doc.add_paragraph("Customer shall pay fees within thirty days.")
    table = doc.add_table(rows=2, cols=2)
    table.cell(0, 0).text = "Payment date"
    table.cell(0, 1).text = "Amount"
    table.cell(1, 0).text = "Within 30 days"
    table.cell(1, 1).text = "$500"
    buf = io.BytesIO()
    doc.save(buf)

    extracted = extract_document("contract.docx", buf.getvalue())
    combined = extracted.pages[0].text
    assert "Customer shall pay fees" in combined
    assert "Payment date | Amount" in combined
    assert "Within 30 days | $500" in combined
    assert "not a physical page number" in extracted.metadata["locator_note"]

    chunks = chunk_document("doc-1", extracted, max_chars=32)
    assert chunks
    assert all(chunk.document_id == "doc-1" and chunk.page == 1 for chunk in chunks)


def test_empty_document_text_fails_validation():
    with pytest.raises(ValueError):
        extract_document("empty.docx", b"PKinvalid")


def test_clean_text_normalizes_nulls_tabs_and_newlines():
    assert clean_text("alpha\x00\t beta  \n gamma") == "alpha beta\ngamma"
