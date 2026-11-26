from datetime import datetime

from sqlalchemy import JSON, DateTime, ForeignKey, String, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, sessionmaker

from iris.domain import Entry, Flower, User


class Base(DeclarativeBase):
    pass


class UserRow(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(40), unique=True)
    hashed_password: Mapped[str] = mapped_column(String(256))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class PredictionRow(Base):
    __tablename__ = "predictions"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    input_data: Mapped[dict[str, float]] = mapped_column(JSON)
    prediction: Mapped[str] = mapped_column(String(32))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class Database:
    def __init__(self, sessions: sessionmaker[Session]) -> None:
        self.sessions = sessions

    def find_user(self, username: str) -> User | None:
        with self.sessions() as db:
            row = db.scalar(select(UserRow).where(UserRow.username == username))
            return User(row.id, row.username, row.hashed_password) if row else None

    def add_user(self, username: str, hashed_password: str) -> int:
        try:
            with self.sessions.begin() as db:
                row = UserRow(username=username, hashed_password=hashed_password)
                db.add(row)
                db.flush()
                return row.id
        except IntegrityError as exc:
            raise ValueError("Этот логин уже занят.") from exc

    def save(self, user_id: int, flower: Flower, prediction: str) -> None:
        with self.sessions.begin() as db:
            db.add(PredictionRow(user_id=user_id, input_data=flower.data(), prediction=prediction))

    def history(self, user_id: int) -> list[Entry]:
        with self.sessions() as db:
            rows = db.scalars(
                select(PredictionRow)
                .where(PredictionRow.user_id == user_id)
                .order_by(PredictionRow.id.desc())
            )
            return [Entry(row.created_at, Flower(**row.input_data), row.prediction) for row in rows]
