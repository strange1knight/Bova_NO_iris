from pathlib import Path

import joblib

from iris.domain import Flower


class IrisModel:
    def __init__(self, path: Path) -> None:
        self.model = joblib.load(path)

    def predict(self, flower: Flower) -> str:
        return str(self.model.predict([flower.values()])[0])
