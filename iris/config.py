import os
from pathlib import Path

from sqlalchemy import URL, make_url


def secret(name: str) -> str:
    return os.environ.get(name) or Path(os.environ[name + "_FILE"]).read_text().strip()


def database_url() -> URL:
    url = make_url(os.environ["DATABASE_URL"])
    return (
        url
        if url.password or url.drivername.startswith("sqlite")
        else url.set(password=secret("POSTGRES_PASSWORD"))
    )
