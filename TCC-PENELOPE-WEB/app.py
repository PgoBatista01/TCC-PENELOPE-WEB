import os

from flask import Flask

from controllers.api import api
from controllers.routes import init_app
from models.database import db
from catalogo import carregar_catalogo_no_banco


def create_app() -> Flask:
    app = Flask(__name__, template_folder="views", static_folder="static")

    database_url = os.getenv("DATABASE_URL", "sqlite:///penelope.db")
    if database_url.startswith("mysql://"):
        database_url = database_url.replace("mysql://", "mysql+pymysql://", 1)

    app.config.from_mapping(
        SQLALCHEMY_DATABASE_URI=database_url,
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        SECRET_KEY=os.getenv("SECRET_KEY", "penelope-chave-local"),
        MAX_CONTENT_LENGTH=16 * 1024 * 1024,
    )

    db.init_app(app)
    app.register_blueprint(api)
    init_app(app)
    return app


app = create_app()


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
        carregar_catalogo_no_banco()

    app.run(debug=os.getenv("FLASK_DEBUG", "1") == "1")
