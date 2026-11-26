import httpx

from iris.domain import Flower


class ModelUnavailable(Exception):
    pass


class ModelClient:
    def __init__(self, url: str) -> None:
        self.url = url.rstrip("/")

    def predict(self, flower: Flower) -> str:
        try:
            response = httpx.post(f"{self.url}/predict", json=flower.data(), timeout=5)
            response.raise_for_status()
            result = response.json()["prediction"]
            if not isinstance(result, str):
                raise ValueError("invalid prediction")
            return result
        except (httpx.HTTPError, ValueError, KeyError, TypeError) as exc:
            raise ModelUnavailable("Сервис прогноза недоступен. Попробуйте ещё раз.") from exc
