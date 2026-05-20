from datetime import datetime
from uuid import uuid4

import oss2
from flask import current_app
from werkzeug.utils import secure_filename


def _make_bucket():
    auth = oss2.Auth(
        current_app.config["OSS_ACCESS_KEY_ID"],
        current_app.config["OSS_ACCESS_KEY_SECRET"],
    )
    return oss2.Bucket(
        auth,
        current_app.config["OSS_ENDPOINT"],
        current_app.config["OSS_BUCKET"],
        region=current_app.config["OSS_REGION"],
    )


def _guess_content_type(filename):
    ext = filename.rsplit(".", 1)[-1].lower()
    mapping = {
        "jpg": "image/jpeg",
        "jpeg": "image/jpeg",
        "png": "image/png",
        "webp": "image/webp",
        "bmp": "image/bmp",
        "heic": "image/heic",
    }
    return mapping.get(ext, "application/octet-stream")


def upload_image_to_oss(file, folder):
    if not current_app.config["OSS_PUBLIC_BASE_URL"]:
        raise RuntimeError("请配置 OSS_PUBLIC_BASE_URL")

    safe_name = secure_filename(file.filename)
    ext = safe_name.rsplit(".", 1)[-1].lower()
    today = datetime.utcnow().strftime("%Y%m%d")
    object_key = (
        f"{current_app.config['OSS_UPLOAD_PREFIX']}/"
        f"{folder}/{today}/{uuid4().hex}.{ext}"
    )

    headers = {"Content-Type": _guess_content_type(safe_name)}
    if current_app.config["OSS_OBJECT_ACL"]:
        headers["x-oss-object-acl"] = current_app.config["OSS_OBJECT_ACL"]

    file.stream.seek(0)
    bucket = _make_bucket()
    result = bucket.put_object(object_key, file.stream, headers=headers)
    if result.status not in (200, 201):
        raise RuntimeError("OSS 上传失败")

    return f"{current_app.config['OSS_PUBLIC_BASE_URL']}/{object_key}"
