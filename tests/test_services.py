from dataclasses import dataclass, field
from datetime import UTC, datetime

import pytest
from werkzeug.security import check_password_hash, generate_password_hash

from iris.domain import Entry, Flower, User
from iris.services import Accounts, Predictions


@dataclass
class Memory:
    users: dict[str, User] = field(default_factory=dict)
    rows: list[tuple[int, Entry]] = field(default_factory=list)

    def find_user(self, username: str) -> User | None:
        return self.users.get(username)

    def add_user(self, username: str, hashed_password: str) -> int:
        if username in self.users:
            raise ValueError("Логин занят")
        user = User(len(self.users) + 1, username, hashed_password)
        self.users[username] = user
        return user.id

    def save(self, user_id: int, flower: Flower, prediction: str) -> None:
        self.rows.append((user_id, Entry(datetime.now(UTC), flower, prediction)))

    def history(self, user_id: int) -> list[Entry]:
        return [entry for owner, entry in self.rows if owner == user_id]


class Model:
    def predict(self, flower: Flower) -> str:
        return "setosa"


def test_accounts() -> None:
    repo = Memory()
    accounts = Accounts(repo, generate_password_hash, check_password_hash)
    uid = accounts.register(" anna ", "garden2026")
    user = accounts.login("anna", "garden2026")
    assert user.id == uid and user.hashed_password != "garden2026"
    with pytest.raises(ValueError):
        accounts.login("anna", "another-password")
    with pytest.raises(ValueError):
        accounts.register("anna", "garden2026")


def test_personal_history() -> None:
    predictions = Predictions(Memory(), Model())
    flower = Flower(5.1, 3.5, 1.4, 0.2)
    assert predictions.calculate(1, flower) == "setosa"
    assert predictions.history(1)[0].flower == flower
    assert predictions.history(2) == []


@pytest.mark.parametrize("width", [0, -1, 21, float("nan")])
def test_invalid_measurement(width: float) -> None:
    with pytest.raises(ValueError):
        Flower(5.1, 3.5, 1.4, width)
