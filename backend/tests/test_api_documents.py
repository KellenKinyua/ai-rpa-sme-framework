import io

from app.ml.training_data import render_invoice
from seed.generate_documents import render_text_to_image


def _invoice_png_bytes() -> bytes:
    fields = {
        "invoice_reference": "INV-2026-8001",
        "merchant_name": "Zuri Traders",
        "amount": 12345.0,
        "currency": "KES",
        "date": "2026-08-01",
        "period": "2026-08",
    }
    img = render_text_to_image(render_invoice(fields))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return buf.read()


def test_upload_document_returns_processed_result(client):
    png_bytes = _invoice_png_bytes()
    response = client.post(
        "/api/documents", files={"file": ("invoice.png", png_bytes, "image/png")}
    )
    assert response.status_code == 200
    body = response.json()
    assert body["doc_type"] == "invoice"
    assert body["status"] in ("auto_approved", "needs_review", "blocked")
    assert body["extracted_fields"]["invoice_reference"] == "INV-2026-8001"


def test_upload_rejects_unsupported_file_type(client):
    response = client.post(
        "/api/documents", files={"file": ("notes.txt", b"hello world", "text/plain")}
    )
    assert response.status_code == 400


def test_list_documents_returns_uploaded_document(client):
    client.post("/api/documents", files={"file": ("invoice.png", _invoice_png_bytes(), "image/png")})
    response = client.get("/api/documents")
    assert response.status_code == 200
    assert len(response.json()) == 1


def test_get_document_by_id(client):
    upload = client.post(
        "/api/documents", files={"file": ("invoice.png", _invoice_png_bytes(), "image/png")}
    )
    doc_id = upload.json()["id"]
    response = client.get(f"/api/documents/{doc_id}")
    assert response.status_code == 200
    assert response.json()["id"] == doc_id


def test_get_missing_document_returns_404(client):
    response = client.get("/api/documents/does-not-exist")
    assert response.status_code == 404
