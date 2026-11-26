from dataclasses import asdict, dataclass
from datetime import datetime
from math import isfinite


@dataclass(frozen=True)
class Flower:
    sepal_length: float
    sepal_width: float
    petal_length: float
    petal_width: float

    def __post_init__(self) -> None:
        if any(not isfinite(x) or not 0 < x <= 20 for x in self.values()):
            raise ValueError("Введите четыре размера больше 0 и до 20 см.")

    def values(self) -> list[float]:
        return [self.sepal_length, self.sepal_width, self.petal_length, self.petal_width]

    def data(self) -> dict[str, float]:
        return asdict(self)


@dataclass(frozen=True)
class User:
    id: int
    username: str
    hashed_password: str


@dataclass(frozen=True)
class Entry:
    created_at: datetime
    flower: Flower
    prediction: str
