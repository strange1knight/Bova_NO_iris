import logging
import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated

from fastapi import FastAPI
from pydantic import BaseModel, Field

from iris.domain import Flower
from iris.infra.model import IrisModel
from iris.services import Predictor

logging.basicConfig(level=logging.INFO)
log = logging.getLogger(__name__)
Size = Annotated[float, Field(gt=0, le=20, allow_inf_nan=False)]


class Measurements(BaseModel):
    sepal_length: Size
    sepal_width: Size
    petal_length: Size
    petal_width: Size


def create_api(model_path: Path) -> FastAPI:
    model: Predictor

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        nonlocal model
        try:
            model = IrisModel(model_path)
        except Exception:
            log.exception("Не удалось загрузить модель")
            raise
        log.info("Модель ирисов загружена")
        yield

    api = FastAPI(title="Виды ирисов", lifespan=lifespan)

    @api.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @api.get("/model-info")
    def info() -> dict[str, object]:
        return {
            "name": "KNeighborsClassifier",
            "version": "1.0",
            "units": "cm",
            "features": dict.fromkeys(Measurements.model_fields, "float"),
            "classes": ["setosa", "versicolor", "virginica"],
        }

    @api.post("/predict")
    def predict(data: Measurements) -> dict[str, str]:
        try:
            result = model.predict(Flower(**data.model_dump()))
        except Exception:
            log.exception("Ошибка расчёта")
            raise
        log.info("Модель определила вид %s", result)
        return {"prediction": result}

    return api


app = create_api(Path(os.environ.get("MODEL_PATH", "iris.joblib")))
