from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_web_page_and_its_styles_are_served():
    page = client.get("/")
    assert page.status_code == 200
    assert "l(A/B)oratory" in page.text
    assert client.get("/styles.css").status_code == 200
