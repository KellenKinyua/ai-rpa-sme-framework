import io

from app.ml.training_data import render_national_id
from seed.generate_documents import render_text_to_image


def _id_png_bytes(fields) -> bytes:
    img = render_text_to_image(render_national_id(fields))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return buf.read()


def test_list_kyc_records(client):
    fields = {
        "full_name": "Peter Otieno",
        "id_number": "22334455",
        "date_of_birth": "1985-05-05",
        "date_of_issue": "2015-01-01",
        "date_of_expiry": "2005-01-01",  # expired
    }
    client.post("/api/documents", files={"file": ("id.png", _id_png_bytes(fields), "image/png")})

    response = client.get("/api/kyc")
    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["risk_level"] in ("medium", "high")


def test_resolve_kyc_exception(client):
    fields = {
        "full_name": "Grace Njeri",
        "id_number": "99887766",
        "date_of_birth": "1992-02-02",
        "date_of_issue": "2015-01-01",
        "date_of_expiry": "2005-01-01",  # expired
    }
    upload = client.post("/api/documents", files={"file": ("id.png", _id_png_bytes(fields), "image/png")})
    doc_id = upload.json()["id"]

    response = client.post(
        f"/api/kyc/{doc_id}/resolve",
        json={"status": "approved", "actor": "ops.tester", "note": "Verified in person"},
    )
    assert response.status_code == 200
    assert response.json()["status"] == "approved"
