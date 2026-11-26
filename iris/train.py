import os
from pathlib import Path

import joblib
from sklearn.datasets import load_iris
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


def train(path: Path) -> None:
    data = load_iris()
    model = make_pipeline(StandardScaler(), KNeighborsClassifier(n_neighbors=5))
    model.fit(data.data, data.target_names[data.target])
    joblib.dump(model, path)


if __name__ == "__main__":
    train(Path(os.getenv("MODEL_PATH", "iris.joblib")))
