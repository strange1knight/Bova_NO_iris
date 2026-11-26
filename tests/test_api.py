from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from iris.api import create_api
from iris.train import train


@pytest.fixture(scope="module")
def client(tmp_path_factory: pytest.TempPathFactory) -> Iterator[TestClient]:
    model: Path = tmp_path_factory.mktemp("iris") / "iris.joblib"
    train(model)
    with TestClient(create_api(model)) as api:
        yield api


def test_info(client: TestClient) -> None:
    assert client.get("/health").json() == {"status": "ok"}
    info = client.get("/model-info").json()
    assert info["name"] == "KNeighborsClassifier" and len(info["features"]) == 4


@pytest.mark.parametrize(
    ("values", "species"),
    [
        ([5.1, 3.5, 1.4, 0.2], "setosa"),
        ([6.0, 2.9, 4.5, 1.5], "versicolor"),
        ([6.5, 3.0, 5.8, 2.2], "virginica"),
    ],
)
def test_predict(client: TestClient, values: list[float], species: str) -> None:
    fields = ["sepal_length", "sepal_width", "petal_length", "petal_width"]
    response = client.post("/predict", json=dict(zip(fields, values, strict=True)))
    assert response.status_code == 200 and response.json()["prediction"] == species


def test_missing_features(client: TestClient) -> None:
    assert client.post("/predict", json={"petal_length": 1.4}).status_code == 422
