import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parents[1]
load_dotenv(BASE_DIR / ".env")


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_DATABASE_URI = (
        f"mysql+pymysql://{os.getenv('MYSQL_USER', 'root')}:"
        f"{os.getenv('MYSQL_PASSWORD', '')}@"
        f"{os.getenv('MYSQL_HOST', '127.0.0.1')}:"
        f"{os.getenv('MYSQL_PORT', '3306')}/"
        f"{os.getenv('MYSQL_DATABASE', 'ai_match')}?charset=utf8mb4"
    )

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
