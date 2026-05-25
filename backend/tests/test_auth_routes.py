import pytest

from app import config as config_module
from app.extensions import db
from app.models import User
from app.services.auth_service import generate_access_token, load_user_from_token


def test_user_password_is_hashed(app):
    user = User(account="demo@example.com", nickname="小美")
    user.set_password("secret123")
    db.session.add(user)
    db.session.commit()

    assert user.password_hash != "secret123"
    assert user.check_password("secret123") is True
    assert user.check_password("bad-password") is False


def test_user_is_admin_reflects_role():
    admin = User(account="admin@example.com", nickname="管理员", role="admin")
    user = User(account="user@example.com", nickname="用户")

    assert admin.is_admin is True
    assert user.is_admin is False


def test_user_to_dict_excludes_password_hash():
    user = User(account="demo@example.com", nickname="小美")
    user.set_password("secret123")

    data = user.to_dict()

    assert data["account"] == "demo@example.com"
    assert "password_hash" not in data


def test_access_token_loads_user(app):
    user = User(account="demo@example.com", nickname="小美")
    user.set_password("secret123")
    db.session.add(user)
    db.session.commit()

    token = generate_access_token(user)
    loaded_user = load_user_from_token(token)

    assert loaded_user.id == user.id
    assert loaded_user.account == "demo@example.com"


def test_invalid_access_token_returns_none(app):
    assert load_user_from_token("not-a-valid-token") is None


def test_access_token_returns_none_after_user_deleted(app):
    user = User(account="demo@example.com", nickname="小美")
    user.set_password("secret123")
    db.session.add(user)
    db.session.commit()
    token = generate_access_token(user)

    db.session.delete(user)
    db.session.commit()

    assert load_user_from_token(token) is None


def test_production_secret_key_requires_explicit_value(monkeypatch):
    monkeypatch.delenv("SECRET_KEY", raising=False)
    monkeypatch.setenv("FLASK_ENV", "production")
    monkeypatch.delenv("APP_ENV", raising=False)

    with pytest.raises(RuntimeError, match="SECRET_KEY"):
        config_module.resolve_secret_key()


def test_env_example_uses_placeholder_admin_password():
    env_example = (config_module.BASE_DIR / ".env.example").read_text(encoding="utf-8")

    assert "ADMIN_PASSWORD=admin123456" not in env_example
    assert "ADMIN_PASSWORD=请替换为强密码" in env_example
