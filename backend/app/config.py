import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parents[1]
INSTANCE_DIR = BASE_DIR / "instance"
load_dotenv(BASE_DIR / ".env")


def _is_production_env():
    return any(
        os.getenv(name, "").strip().lower() == "production"
        for name in ("FLASK_ENV", "APP_ENV")
    )


def resolve_secret_key():
    secret_key = os.getenv("SECRET_KEY", "").strip()
    if secret_key:
        return secret_key
    if _is_production_env():
        raise RuntimeError("生产环境必须配置 SECRET_KEY")
    return "dev-secret-key"


def sqlite_database_uri():
    db_path = Path(os.getenv("SQLITE_DB_PATH") or INSTANCE_DIR / "ai_match.sqlite3")
    if not db_path.is_absolute():
        db_path = BASE_DIR / db_path
    db_path.parent.mkdir(parents=True, exist_ok=True)
    return f"sqlite:///{db_path.as_posix()}"


class Config:
    SECRET_KEY = resolve_secret_key()
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL") or sqlite_database_uri()
    AUTH_TOKEN_MAX_AGE_SECONDS = int(os.getenv("AUTH_TOKEN_MAX_AGE_SECONDS", "604800"))
    ADMIN_ACCOUNT = os.getenv("ADMIN_ACCOUNT", "").strip()
    ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "")
    ADMIN_NICKNAME = os.getenv("ADMIN_NICKNAME", "管理员").strip() or "管理员"

    MAX_IMAGE_MB = int(os.getenv("MAX_IMAGE_MB", "5"))
    MAX_CONTENT_LENGTH = MAX_IMAGE_MB * 1024 * 1024 * 2
    ALLOWED_ORIGINS = [
        item.strip()
        for item in os.getenv("ALLOWED_ORIGINS", "").split(",")
        if item.strip()
    ]

    OSS_ACCESS_KEY_ID = os.getenv("OSS_ACCESS_KEY_ID", "")
    OSS_ACCESS_KEY_SECRET = os.getenv("OSS_ACCESS_KEY_SECRET", "")
    OSS_ENDPOINT = os.getenv("OSS_ENDPOINT", "")
    OSS_BUCKET = os.getenv("OSS_BUCKET", "")
    OSS_REGION = os.getenv("OSS_REGION", "cn-hangzhou")
    OSS_PUBLIC_BASE_URL = os.getenv("OSS_PUBLIC_BASE_URL", "").rstrip("/")
    OSS_UPLOAD_PREFIX = os.getenv("OSS_UPLOAD_PREFIX", "ai-match/tryon-inputs").strip("/")
    OSS_OBJECT_ACL = os.getenv("OSS_OBJECT_ACL", "public-read")

    BAILIAN_API_KEY = os.getenv("BAILIAN_API_KEY", "")
    BAILIAN_TRYON_MODEL = os.getenv("BAILIAN_TRYON_MODEL", "aitryon-plus")
    BAILIAN_CREATE_URL = os.getenv(
        "BAILIAN_CREATE_URL",
        "https://dashscope.aliyuncs.com/api/v1/services/aigc/image2image/image-synthesis",
    )
    BAILIAN_TASK_URL_PREFIX = os.getenv(
        "BAILIAN_TASK_URL_PREFIX",
        "https://dashscope.aliyuncs.com/api/v1/tasks",
    ).rstrip("/")
