"""The API around the engine. A stand-in distribution keeps engine maths out of these tests."""
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.services import distributions

client = TestClient(app)


class Stub:
    result = ([0, 1], [0.5, 0.25])

    def get_distribution_parameters(self):
        return {"a": "First parameter"}

    def get_distribution_description(self):
        return "A stand-in"

    def draw_distribution(self, a, n):
        if isinstance(self.result, Exception):
            raise self.result
        return self.result


@pytest.fixture
def stub(monkeypatch):
    monkeypatch.setattr(distributions, "_registry", lambda: {"Stub": Stub})
    return monkeypatch


def draw(parameters, name="Stub"):
    return client.post(f"/api/distributions/{name}/draw", json={"parameters": parameters})


def test_engine_distributions_are_listed_with_parameter_descriptions():
    listed = {d["name"]: d for d in client.get("/api/distributions").json()}
    names = [p["name"] for p in listed["ZeroInflatedLognormal"]["parameters"]]
    assert names == ["p", "mu", "sigma"]
    assert all(p["description"] for p in listed["ZeroInflatedLognormal"]["parameters"])


def test_draw_returns_points(stub):
    response = draw({"a": 1})
    assert response.status_code == 200
    assert response.json() == {"x": [0, 1], "y": [0.5, 0.25]}


def test_wrong_requests_are_rejected(stub):
    assert draw({"b": 1}).status_code == 422
    assert draw({"a": "text"}).status_code == 422
    assert draw({"a": 1}, name="Missing").status_code == 404


@pytest.mark.parametrize("result, status, message", [
    (ValueError("a must be positive"), 422, "a must be positive"),
    (TypeError("broken"), 500, "TypeError: broken"),
    (([0, 1], [1]), 500, "2 x values and 1 y values"),
    (([0], [float("nan")]), 500, "not finite"),
])
def test_engine_problems_are_reported(stub, result, status, message):
    stub.setattr(Stub, "result", result)
    response = draw({"a": 1})
    assert response.status_code == status
    assert message in response.json()["detail"]
