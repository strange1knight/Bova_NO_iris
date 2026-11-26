import logging
import os

from flask import Flask, flash, redirect, render_template, request, session, url_for
from flask_wtf.csrf import CSRFProtect
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.wrappers import Response

from iris.config import database_url, secret
from iris.domain import Flower
from iris.infra.client import ModelClient, ModelUnavailable
from iris.infra.database import Database
from iris.services import Accounts, Predictions

labels = {
    "sepal_length": "Длина чашелистика",
    "sepal_width": "Ширина чашелистика",
    "petal_length": "Длина лепестка",
    "petal_width": "Ширина лепестка",
}


def create_app() -> Flask:
    repo = Database(sessionmaker(create_engine(database_url(), pool_pre_ping=True)))
    accounts = Accounts(repo, generate_password_hash, check_password_hash)
    predictions = Predictions(repo, ModelClient(os.environ["ML_URL"]))
    return make_web(accounts, predictions, secret("SECRET_KEY"))


def make_web(accounts: Accounts, predictions: Predictions, secret_key: str) -> Flask:
    app = Flask(__name__)
    app.config.update(SECRET_KEY=secret_key, SESSION_COOKIE_SAMESITE="Lax")
    CSRFProtect(app)
    logging.basicConfig(level=logging.INFO)

    @app.before_request
    def require_login() -> Response | None:
        if request.endpoint in {"index", "history", "logout"} and "user_id" not in session:
            return redirect(url_for("login"))
        return None

    @app.route("/register", methods=["GET", "POST"])
    def register() -> str | Response:
        if request.method == "POST":
            try:
                accounts.register(
                    request.form.get("username", ""), request.form.get("password", "")
                )
            except ValueError as exc:
                flash(str(exc), "error")
            else:
                app.logger.info("Создан аккаунт")
                flash("Аккаунт создан. Теперь можно войти.", "success")
                return redirect(url_for("login"))
        return render_template("account.html", register=True)

    @app.route("/login", methods=["GET", "POST"])
    def login() -> str | Response:
        if request.method == "POST":
            try:
                user = accounts.login(
                    request.form.get("username", ""), request.form.get("password", "")
                )
            except ValueError as exc:
                flash(str(exc), "error")
            else:
                session.clear()
                session.update(user_id=user.id, username=user.username)
                app.logger.info("Вход пользователя %s", user.id)
                return redirect(url_for("index"))
        return render_template("account.html", register=False)

    @app.post("/logout")
    def logout() -> Response:
        session.clear()
        return redirect(url_for("login"))

    @app.route("/", methods=["GET", "POST"])
    def index() -> str | Response:
        if request.method == "POST":
            values = {}
            try:
                for key in labels:
                    values[key] = float(request.form.get(key, "").replace(",", "."))
            except ValueError:
                flash("Укажите число для каждого измерения.", "error")
            else:
                try:
                    result = predictions.calculate(session["user_id"], Flower(**values))
                except ValueError as exc:
                    flash(str(exc), "error")
                except ModelUnavailable as exc:
                    app.logger.exception("Ошибка обращения к ML API")
                    flash(str(exc), "error")
                else:
                    app.logger.info("Сохранён прогноз для пользователя %s", session["user_id"])
                    flash("Вид ириса: " + result, "success")
                    return redirect(url_for("index"))
        return render_template("index.html", labels=labels)

    @app.get("/history")
    def history() -> str:
        return render_template("history.html", rows=predictions.history(session["user_id"]))

    return app
