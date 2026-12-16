import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    # Database file is created inside the server/instance folder
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URI", "sqlite:///" + os.path.join(BASE_DIR, "app.db")
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Secret used to sign tokens. Change this in real projects!
    JWT_SECRET_KEY = os.environ.get("JWT_SECRET_KEY", "dev-secret-change-me")
