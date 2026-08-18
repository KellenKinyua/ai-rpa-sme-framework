import io

from app import models
from app.ml.training_data import render_invoice
from seed.generate_documents import render_text_to_image


def _invoice_png_bytes(fields) -> bytes:
    img = render_text_to_image(render_invoice(fields))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return buf.read()


def test_list_reconciliation_records(client):
    fields = {
        "invoice_reference": "INV-2026-7001",
        "merchant_name": "Unknown Merchant",
        "amount": 1000.0,
        "currency": "KES",
        "date": "2026-08-01",
        "period": "2026-08",
    }
    client.post("/api/documents", files={"file": ("invoice.png", _invoice_png_bytes(fields), "image/png")})

    response = client.get("/api/reconciliation")
    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["status"] == "blocked"


def test_resolve_reconciliation_exception(client, db_session):
    fields = {
        "invoice_reference": "INV-2026-7002",
        "merchant_name": "Unknown Merchant Two",
        "amount": 2000.0,
        "currency": "KES",
        "date": "2026-08-01",
        "period": "2026-08",
    }
    upload = client.post(
        "/api/documents", files={"file": ("invoice.png", _invoice_png_bytes(fields), "image/png")}
    )
    doc_id = upload.json()["id"]
    assert upload.json()["status"] == "blocked"

    response = client.post(
        f"/api/reconciliation/{doc_id}/resolve",
        json={"status": "posted", "actor": "ops.tester", "note": "Confirmed with merchant"},
    )
    assert response.status_code == 200
    assert response.json()["status"] == "posted"
    assert response.json()["notes"].endswith("Confirmed with merchant")

    document = db_session.query(models.Document).filter(models.Document.id == doc_id).first()
    assert document.status == "resolved"
    assert document.resolved_at is not None


def test_resolve_missing_reconciliation_returns_404(client):
    response = client.post(
        "/api/reconciliation/does-not-exist/resolve",
        json={"status": "posted", "actor": "ops.tester"},
    )
    assert response.status_code == 404
