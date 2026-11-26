from collections.abc import Callable
from typing import Protocol

from iris.domain import Entry, Flower, User


class Repository(Protocol):
    def find_user(self, username: str) -> User | None: ...
    def add_user(self, username: str, hashed_password: str) -> int: ...
    def save(self, user_id: int, flower: Flower, prediction: str) -> None: ...
    def history(self, user_id: int) -> list[Entry]: ...


class Predictor(Protocol):
    def predict(self, flower: Flower) -> str: ...


class Accounts:
    def __init__(
        self,
        repo: Repository,
        hash_password: Callable[[str], str],
        check_password: Callable[[str, str], bool],
    ) -> None:
        self.repo = repo
        self.hash_password = hash_password
        self.check_password = check_password

    def register(self, username: str, password: str) -> int:
        username = username.strip()
        if not 3 <= len(username) <= 40 or not 8 <= len(password) <= 128:
            raise ValueError("Логин должен содержать от 3 до 40 знаков, пароль от 8 до 128.")
        return self.repo.add_user(username, self.hash_password(password))

    def login(self, username: str, password: str) -> User:
        user = self.repo.find_user(username.strip())
        if user is None or not self.check_password(user.hashed_password, password):
            raise ValueError("Проверьте логин и пароль.")
        return user


class Predictions:
    def __init__(self, repo: Repository, model: Predictor) -> None:
        self.repo = repo
        self.model = model

    def calculate(self, user_id: int, flower: Flower) -> str:
        result = self.model.predict(flower)
        self.repo.save(user_id, flower, result)
        return result

    def history(self, user_id: int) -> list[Entry]:
        return self.repo.history(user_id)
