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


def test_access_token_loads_user(app):
    user = User(account="demo@example.com", nickname="小美")
    user.set_password("secret123")
    db.session.add(user)
    db.session.commit()

    token = generate_access_token(user)
    loaded_user = load_user_from_token(token)

    assert loaded_user.id == user.id
    assert loaded_user.account == "demo@example.com"
