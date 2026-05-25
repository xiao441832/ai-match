from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer
from flask import current_app

from app.extensions import db
from app.models import User

TOKEN_SALT = "ai-match-auth-token"


def _serializer():
    return URLSafeTimedSerializer(current_app.config["SECRET_KEY"], salt=TOKEN_SALT)


def generate_access_token(user):
    return _serializer().dumps({"user_id": user.id})


def load_user_from_token(token):
    if not token:
        return None
    try:
        data = _serializer().loads(
            token,
            max_age=current_app.config["AUTH_TOKEN_MAX_AGE_SECONDS"],
        )
    except (BadSignature, SignatureExpired):
        return None
    user_id = data.get("user_id")
    if not user_id:
        return None
    return db.session.get(User, user_id)
