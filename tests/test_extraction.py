from app.api import fallback_extraction


def test_invoice_fallback_extracts_key_fields():
    result = fallback_extraction("Invoice Number: INV-100\nCustomer: Asha Retail\nDate: 2026-11-01\nTotal: $300.00")
    assert result["document_type"] == "invoice"
    assert result["document_number"] == "INV-100"
    assert result["amount"] == "$300.00"


def test_non_invoice_is_marked_other():
    assert fallback_extraction("A short unstructured note")["document_type"] == "other"
