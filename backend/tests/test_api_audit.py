import io

from app.ml.training_data import render_invoice
from seed.generate_documents import render_text_to_image


def test_audit_log_grows_after_document_processed(client):
    response = client.get("/api/audit")
    assert response.status_code == 200
    assert response.json() == []

    fields = {
        "invoice_reference": "INV-2026-6001",
        "merchant_name": "Zuri Traders",
        "amount": 1000.0,
        "currency": "KES",
        "date": "2026-08-01",
        "period": "2026-08",
    }
    img = render_text_to_image(render_invoice(fields))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)

    client.post("/api/documents", files={"file": ("invoice.png", buf.read(), "image/png")})

    response = client.get("/api/audit")
    entries = response.json()
    assert len(entries) >= 3  # received, OCR complete, classified, decision
    actors = {e["actor"] for e in entries}
    assert "system" in actors
    assert "ocr_engine" in actors
