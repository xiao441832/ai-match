import pytest

from app import create_app
from app.extensions import db


@pytest.fixture()
def app():
    test_app = create_app(
        {
            "TESTING": True,
            "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
            "ALLOWED_ORIGINS": ["*"],
            "MAX_IMAGE_MB": 5,
            "OSS_PUBLIC_BASE_URL": "https://oss.example",
        }
    )
    with test_app.app_context():
        db.create_all()
        yield test_app
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()
