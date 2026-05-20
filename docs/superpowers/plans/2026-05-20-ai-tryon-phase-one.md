# AI 虚拟试衣第一阶段 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 将现有 `aiportrait.html` 从前端模拟试衣改造成 Flask + MySQL + OSS + 百炼 `aitryon-plus` 的真实异步试衣闭环。

**Architecture:** 后端采用 Flask app factory、Blueprint、Flask-SQLAlchemy 和服务层拆分。前端继续保留现有粉白圆角移动端风格，只替换上传、生成、轮询、展示、下载逻辑。输入图片上传 OSS，模型输出图不进 OSS、不落后端文件系统，只通过下载代理保存到用户本地。

**Tech Stack:** Python Flask, Flask-SQLAlchemy, Flask-Migrate, MySQL, PyMySQL, python-dotenv, oss2, requests, pytest, 原生 HTML/CSS/JavaScript。

---

## 文件结构

- Create: `backend/requirements.txt`，后端依赖。
- Create: `backend/.env.example`，后端环境变量示例。
- Create: `backend/run.py`，本地启动入口。
- Create: `backend/app/__init__.py`，Flask app factory。
- Create: `backend/app/config.py`，环境变量配置。
- Create: `backend/app/extensions.py`，扩展实例。
- Create: `backend/app/models/__init__.py`，模型导出。
- Create: `backend/app/models/tryon_task.py`，试衣任务模型。
- Create: `backend/app/routes/__init__.py`，路由包占位。
- Create: `backend/app/routes/tryon_routes.py`，试衣 API。
- Create: `backend/app/services/oss_service.py`，OSS 上传服务。
- Create: `backend/app/services/bailian_tryon_service.py`，百炼任务服务。
- Create: `backend/app/utils/file_validate.py`，上传文件校验。
- Create: `backend/tests/conftest.py`，测试 app fixture。
- Create: `backend/tests/test_file_validate.py`，文件校验测试。
- Create: `backend/tests/test_tryon_routes.py`，路由行为测试。
- Modify: `aiportrait.html`，增加服装类型、真实 API 调用、轮询、下载。

## Task 1: 后端依赖和配置骨架

**Files:**
- Create: `backend/requirements.txt`
- Create: `backend/.env.example`
- Create: `backend/app/extensions.py`
- Create: `backend/app/config.py`
- Create: `backend/run.py`

- [ ] **Step 1: 写依赖文件**

```txt
Flask==3.0.3
Flask-Cors==4.0.1
Flask-Migrate==4.0.7
Flask-SQLAlchemy==3.1.1
PyMySQL==1.1.1
python-dotenv==1.0.1
oss2==2.18.6
requests==2.32.3
pytest==8.3.2
```

- [ ] **Step 2: 写 `.env.example`**

```text
FLASK_ENV=development
FLASK_DEBUG=1
SECRET_KEY=请替换为随机字符串

MYSQL_HOST=127.0.0.1
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=请填写你的MySQL密码
MYSQL_DATABASE=ai_match

OSS_ACCESS_KEY_ID=请填写你的OSS AccessKey ID
OSS_ACCESS_KEY_SECRET=请填写你的OSS AccessKey Secret
OSS_ENDPOINT=https://oss-cn-hangzhou.aliyuncs.com
OSS_BUCKET=请填写你的Bucket名称
OSS_REGION=cn-hangzhou
OSS_PUBLIC_BASE_URL=https://你的Bucket名称.oss-cn-hangzhou.aliyuncs.com
OSS_UPLOAD_PREFIX=ai-match/tryon-inputs
OSS_OBJECT_ACL=public-read

BAILIAN_API_KEY=请填写你的百炼API Key
BAILIAN_TRYON_MODEL=aitryon-plus
BAILIAN_CREATE_URL=https://dashscope.aliyuncs.com/api/v1/services/aigc/image2image/image-synthesis
BAILIAN_TASK_URL_PREFIX=https://dashscope.aliyuncs.com/api/v1/tasks

MAX_IMAGE_MB=5
ALLOWED_ORIGINS=http://127.0.0.1:5500,http://localhost:5500,http://127.0.0.1:8000,http://localhost:8000,null
```

- [ ] **Step 3: 写扩展实例**

```python
from flask_cors import CORS
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()
migrate = Migrate()
cors = CORS()
```

- [ ] **Step 4: 写配置类**

```python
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
```

- [ ] **Step 5: 写启动入口**

```python
from app import create_app

app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
```

## Task 2: TDD 校验上传文件

**Files:**
- Create: `backend/app/utils/file_validate.py`
- Create: `backend/tests/test_file_validate.py`

- [ ] **Step 1: 写失败测试**

```python
import io

import pytest
from werkzeug.datastructures import FileStorage

from app.utils.file_validate import validate_image_file


def make_file(filename, content=b"123456"):
    return FileStorage(stream=io.BytesIO(content), filename=filename, content_type="image/png")


def test_validate_image_file_accepts_png():
    file = make_file("person.png")
    assert validate_image_file(file, max_mb=5) is None


def test_validate_image_file_rejects_missing_file():
    with pytest.raises(ValueError, match="请上传人物图片"):
        validate_image_file(None, label="人物图片", max_mb=5)


def test_validate_image_file_rejects_unsupported_extension():
    file = make_file("person.gif")
    with pytest.raises(ValueError, match="仅支持"):
        validate_image_file(file, max_mb=5)


def test_validate_image_file_rejects_oversized_file():
    file = make_file("person.png", content=b"x" * (6 * 1024 * 1024))
    with pytest.raises(ValueError, match="不能超过 5MB"):
        validate_image_file(file, max_mb=5)
```

- [ ] **Step 2: 运行测试确认失败**

Run: `cd backend; pytest tests/test_file_validate.py -q`

Expected: FAIL，因为 `app.utils.file_validate` 尚未实现。

- [ ] **Step 3: 写最小实现**

```python
ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "webp", "bmp", "heic"}


def _extension(filename):
    if not filename or "." not in filename:
        return ""
    return filename.rsplit(".", 1)[1].lower()


def validate_image_file(file, label="图片", max_mb=5):
    if file is None or not file.filename:
        raise ValueError(f"请上传{label}")

    ext = _extension(file.filename)
    if ext not in ALLOWED_EXTENSIONS:
        allowed = "、".join(sorted(ALLOWED_EXTENSIONS))
        raise ValueError(f"{label}格式不支持，仅支持 {allowed}")

    file.stream.seek(0, 2)
    size = file.stream.tell()
    file.stream.seek(0)
    max_bytes = max_mb * 1024 * 1024
    if size > max_bytes:
        raise ValueError(f"{label}不能超过 {max_mb}MB")

    return None
```

- [ ] **Step 4: 运行测试确认通过**

Run: `cd backend; pytest tests/test_file_validate.py -q`

Expected: PASS。

- [ ] **Step 5: 中文提交说明**

```bash
git add backend/app/utils/file_validate.py backend/tests/test_file_validate.py
git commit -m "测试并实现图片上传校验"
```

如果当前目录不是 Git 仓库，跳过提交并在最终说明中注明。

## Task 3: 数据模型和 app factory

**Files:**
- Create: `backend/app/models/tryon_task.py`
- Create: `backend/app/models/__init__.py`
- Create: `backend/app/__init__.py`
- Create: `backend/tests/conftest.py`

- [ ] **Step 1: 写模型和 app factory 测试**

```python
import pytest

from app import create_app
from app.extensions import db
from app.models import TryonTask


@pytest.fixture()
def app():
    test_app = create_app({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        "WTF_CSRF_ENABLED": False,
        "ALLOWED_ORIGINS": ["*"],
    })
    with test_app.app_context():
        db.create_all()
        yield test_app
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()


def test_tryon_task_model_can_be_saved(app):
    task = TryonTask(
        user_account="demo",
        bailian_task_id="task-001",
        cloth_type="top",
        person_oss_url="https://example.com/person.png",
        garment_oss_url="https://example.com/top.png",
        status="PENDING",
    )
    db.session.add(task)
    db.session.commit()

    saved = TryonTask.query.filter_by(bailian_task_id="task-001").one()
    assert saved.user_account == "demo"
    assert saved.status == "PENDING"
```

- [ ] **Step 2: 运行测试确认失败**

Run: `cd backend; pytest tests/conftest.py -q`

Expected: FAIL，因为模型和 app factory 尚未实现。

- [ ] **Step 3: 写模型**

```python
from datetime import datetime

from app.extensions import db


class TryonTask(db.Model):
    __tablename__ = "tryon_tasks"

    id = db.Column(db.Integer, primary_key=True)
    user_account = db.Column(db.String(128), nullable=True, index=True)
    bailian_task_id = db.Column(db.String(128), nullable=False, unique=True, index=True)
    cloth_type = db.Column(db.String(20), nullable=False)
    person_oss_url = db.Column(db.Text, nullable=False)
    garment_oss_url = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(32), nullable=False, default="PENDING", index=True)
    result_source_url = db.Column(db.Text, nullable=True)
    error_message = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(
        db.DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )

    def to_dict(self):
        return {
            "task_id": self.bailian_task_id,
            "status": self.status,
            "result_source_url": self.result_source_url,
            "error_message": self.error_message,
            "cloth_type": self.cloth_type,
        }
```

- [ ] **Step 4: 写模型导出**

```python
from app.models.tryon_task import TryonTask

__all__ = ["TryonTask"]
```

- [ ] **Step 5: 写 app factory**

```python
from flask import Flask

from app.config import Config
from app.extensions import cors, db, migrate


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)

    db.init_app(app)
    migrate.init_app(app, db)
    cors.init_app(app, resources={r"/api/*": {"origins": app.config["ALLOWED_ORIGINS"] or "*"}})

    from app.routes.tryon_routes import tryon_bp

    app.register_blueprint(tryon_bp, url_prefix="/api")

    return app
```

- [ ] **Step 6: 运行测试确认通过**

Run: `cd backend; pytest tests/conftest.py -q`

Expected: PASS。

- [ ] **Step 7: 中文提交说明**

```bash
git add backend/app backend/tests/conftest.py
git commit -m "搭建Flask应用工厂和试衣任务模型"
```

如果当前目录不是 Git 仓库，跳过提交并在最终说明中注明。

## Task 4: OSS 和百炼服务

**Files:**
- Create: `backend/app/services/oss_service.py`
- Create: `backend/app/services/bailian_tryon_service.py`

- [ ] **Step 1: 写 OSS 上传服务**

```python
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
```

- [ ] **Step 2: 写百炼服务**

```python
import requests
from flask import current_app


PROCESSING_STATUSES = {"PENDING", "PRE-PROCESSING", "RUNNING", "POST-PROCESSING"}


def _headers(async_request=False):
    headers = {
        "Authorization": f"Bearer {current_app.config['BAILIAN_API_KEY']}",
        "Content-Type": "application/json",
    }
    if async_request:
        headers["X-DashScope-Async"] = "enable"
    return headers


def _input_payload(person_url, garment_url, cloth_type):
    payload = {"person_image_url": person_url}
    if cloth_type in ("top", "dress"):
        payload["top_garment_url"] = garment_url
    elif cloth_type == "bottom":
        payload["bottom_garment_url"] = garment_url
    else:
        raise ValueError("服装类型只能是 top、bottom 或 dress")
    return payload


def create_tryon_task(person_url, garment_url, cloth_type):
    body = {
        "model": current_app.config["BAILIAN_TRYON_MODEL"],
        "input": _input_payload(person_url, garment_url, cloth_type),
        "parameters": {
            "resolution": -1,
            "restore_face": True,
        },
    }
    response = requests.post(
        current_app.config["BAILIAN_CREATE_URL"],
        json=body,
        headers=_headers(async_request=True),
        timeout=30,
    )
    data = response.json()
    if response.status_code >= 400:
        raise RuntimeError(data.get("message", "百炼任务创建失败"))

    output = data.get("output", {})
    task_id = output.get("task_id")
    if not task_id:
        raise RuntimeError("百炼未返回 task_id")

    return {
        "task_id": task_id,
        "status": output.get("task_status", "PENDING"),
    }


def query_tryon_task(task_id):
    url = f"{current_app.config['BAILIAN_TASK_URL_PREFIX']}/{task_id}"
    response = requests.get(url, headers=_headers(), timeout=30)
    data = response.json()
    if response.status_code >= 400:
        raise RuntimeError(data.get("message", "百炼任务查询失败"))

    output = data.get("output", {})
    status = output.get("task_status", "UNKNOWN")
    return {
        "task_id": output.get("task_id", task_id),
        "status": status,
        "result_source_url": output.get("image_url"),
        "error_message": output.get("message"),
        "error_code": output.get("code"),
    }
```

- [ ] **Step 3: 中文提交说明**

```bash
git add backend/app/services
git commit -m "接入OSS上传和百炼试衣任务服务"
```

如果当前目录不是 Git 仓库，跳过提交并在最终说明中注明。

## Task 5: TDD 路由行为

**Files:**
- Create: `backend/app/routes/__init__.py`
- Create: `backend/app/routes/tryon_routes.py`
- Create: `backend/tests/test_tryon_routes.py`

- [ ] **Step 1: 写路由测试**

```python
import io

from app.extensions import db
from app.models import TryonTask


def image_tuple(name):
    return (io.BytesIO(b"fake-image"), name)


def test_create_tryon_task_validates_required_files(client):
    response = client.post("/api/tryon", data={"cloth_type": "top"})
    assert response.status_code == 400
    assert "请上传人物图片" in response.get_json()["error"]


def test_create_tryon_task_returns_task_id(client, monkeypatch):
    monkeypatch.setattr(
        "app.routes.tryon_routes.upload_image_to_oss",
        lambda file, folder: f"https://oss.example/{folder}.png",
    )
    monkeypatch.setattr(
        "app.routes.tryon_routes.create_tryon_task",
        lambda person_url, garment_url, cloth_type: {"task_id": "task-001", "status": "PENDING"},
    )

    response = client.post(
        "/api/tryon",
        data={
            "person_image": image_tuple("person.png"),
            "garment_image": image_tuple("garment.png"),
            "cloth_type": "top",
            "user_account": "demo",
        },
        content_type="multipart/form-data",
    )

    assert response.status_code == 201
    assert response.get_json()["task_id"] == "task-001"


def test_query_tryon_task_updates_result(client, monkeypatch, app):
    task = TryonTask(
        user_account="demo",
        bailian_task_id="task-002",
        cloth_type="dress",
        person_oss_url="https://oss.example/person.png",
        garment_oss_url="https://oss.example/dress.png",
        status="PENDING",
    )
    db.session.add(task)
    db.session.commit()

    monkeypatch.setattr(
        "app.routes.tryon_routes.query_tryon_task",
        lambda task_id: {
            "task_id": task_id,
            "status": "SUCCEEDED",
            "result_source_url": "https://result.example/out.png",
            "error_message": None,
        },
    )

    response = client.get("/api/tryon/task-002")
    assert response.status_code == 200
    body = response.get_json()
    assert body["status"] == "SUCCEEDED"
    assert body["result_source_url"] == "https://result.example/out.png"


def test_download_requires_succeeded_task(client, app):
    task = TryonTask(
        bailian_task_id="task-003",
        cloth_type="top",
        person_oss_url="https://oss.example/person.png",
        garment_oss_url="https://oss.example/top.png",
        status="RUNNING",
    )
    db.session.add(task)
    db.session.commit()

    response = client.get("/api/tryon/task-003/download")
    assert response.status_code == 409
```

- [ ] **Step 2: 运行测试确认失败**

Run: `cd backend; pytest tests/test_tryon_routes.py -q`

Expected: FAIL，因为路由尚未实现。

- [ ] **Step 3: 写路由实现**

```python
import requests
from flask import Blueprint, Response, jsonify, request, stream_with_context

from app.extensions import db
from app.models import TryonTask
from app.services.bailian_tryon_service import create_tryon_task, query_tryon_task
from app.services.oss_service import upload_image_to_oss
from app.utils.file_validate import validate_image_file

tryon_bp = Blueprint("tryon", __name__)
VALID_CLOTH_TYPES = {"top", "bottom", "dress"}


def _json_error(message, status_code):
    return jsonify({"error": message}), status_code


@tryon_bp.post("/tryon")
def create_tryon():
    person_file = request.files.get("person_image")
    garment_file = request.files.get("garment_image")
    cloth_type = request.form.get("cloth_type", "").strip()
    user_account = request.form.get("user_account", "").strip() or None

    try:
        validate_image_file(person_file, label="人物图片", max_mb=request.app.config["MAX_IMAGE_MB"])
        validate_image_file(garment_file, label="衣服图片", max_mb=request.app.config["MAX_IMAGE_MB"])
    except AttributeError:
        from flask import current_app

        try:
            validate_image_file(person_file, label="人物图片", max_mb=current_app.config["MAX_IMAGE_MB"])
            validate_image_file(garment_file, label="衣服图片", max_mb=current_app.config["MAX_IMAGE_MB"])
        except ValueError as exc:
            return _json_error(str(exc), 400)
    except ValueError as exc:
        return _json_error(str(exc), 400)

    if cloth_type not in VALID_CLOTH_TYPES:
        return _json_error("服装类型只能选择 top、bottom 或 dress", 400)

    try:
        person_oss_url = upload_image_to_oss(person_file, "persons")
        garment_oss_url = upload_image_to_oss(garment_file, "garments")
        remote_task = create_tryon_task(person_oss_url, garment_oss_url, cloth_type)
    except Exception as exc:
        return _json_error(str(exc), 502)

    task = TryonTask(
        user_account=user_account,
        bailian_task_id=remote_task["task_id"],
        cloth_type=cloth_type,
        person_oss_url=person_oss_url,
        garment_oss_url=garment_oss_url,
        status=remote_task.get("status", "PENDING"),
    )
    db.session.add(task)
    db.session.commit()

    return jsonify({"task_id": task.bailian_task_id, "status": task.status}), 201


@tryon_bp.get("/tryon/<task_id>")
def get_tryon(task_id):
    task = TryonTask.query.filter_by(bailian_task_id=task_id).first()
    if not task:
        return _json_error("任务不存在", 404)

    if task.status not in {"SUCCEEDED", "FAILED"}:
        try:
            remote_task = query_tryon_task(task_id)
            task.status = remote_task["status"]
            task.result_source_url = remote_task.get("result_source_url")
            task.error_message = remote_task.get("error_message")
            db.session.commit()
        except Exception as exc:
            return _json_error(str(exc), 502)

    return jsonify(task.to_dict())


@tryon_bp.get("/tryon/<task_id>/download")
def download_tryon_result(task_id):
    task = TryonTask.query.filter_by(bailian_task_id=task_id).first()
    if not task:
        return _json_error("任务不存在", 404)
    if task.status != "SUCCEEDED" or not task.result_source_url:
        return _json_error("任务尚未生成完成，暂时不能下载", 409)

    try:
        upstream = requests.get(task.result_source_url, stream=True, timeout=30)
        upstream.raise_for_status()
    except Exception:
        return _json_error("结果图片下载失败，请稍后重试", 502)

    content_type = upstream.headers.get("Content-Type", "image/png")
    headers = {
        "Content-Disposition": f"attachment; filename=tryon-{task_id}.png"
    }

    return Response(
        stream_with_context(upstream.iter_content(chunk_size=8192)),
        content_type=content_type,
        headers=headers,
    )
```

- [ ] **Step 4: 修正 `request.app` 为 `current_app`**

路由实现中统一使用 `current_app`，不要保留兼容分支：

```python
from flask import Blueprint, Response, current_app, jsonify, request, stream_with_context
```

并将校验段改为：

```python
try:
    validate_image_file(person_file, label="人物图片", max_mb=current_app.config["MAX_IMAGE_MB"])
    validate_image_file(garment_file, label="衣服图片", max_mb=current_app.config["MAX_IMAGE_MB"])
except ValueError as exc:
    return _json_error(str(exc), 400)
```

- [ ] **Step 5: 运行测试确认通过**

Run: `cd backend; pytest tests/test_tryon_routes.py -q`

Expected: PASS。

- [ ] **Step 6: 中文提交说明**

```bash
git add backend/app/routes backend/tests/test_tryon_routes.py
git commit -m "实现试衣任务创建查询和结果下载接口"
```

如果当前目录不是 Git 仓库，跳过提交并在最终说明中注明。

## Task 6: 改造 `aiportrait.html`

**Files:**
- Modify: `aiportrait.html`

- [ ] **Step 1: 新增服装类型样式**

在现有 `<style>` 中加入：

```css
.type-options {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 10px;
  margin: 10px 0 18px;
}

.type-option {
  border: 1.5px solid #FFD5DE;
  background: #FFF7F9;
  color: #C25E78;
  border-radius: 18px;
  padding: 10px 6px;
  font-size: 13px;
  font-weight: 700;
  cursor: pointer;
}

.type-option.active {
  background: #F25E7A;
  color: white;
  border-color: #F25E7A;
}

.status-text {
  font-size: 13px;
  color: #D9869C;
  margin-top: 12px;
  line-height: 1.6;
}

.download-btn {
  display: none;
  text-decoration: none;
  text-align: center;
}
```

- [ ] **Step 2: 新增服装类型 HTML**

放在衣服上传区域和生成按钮之间：

```html
<div class="section-label" style="margin-top: 10px;">🧩 步骤3：选择服装类型</div>
<div class="type-options" id="clothTypeOptions">
  <button type="button" class="type-option active" data-type="top">上装</button>
  <button type="button" class="type-option" data-type="bottom">下装</button>
  <button type="button" class="type-option" data-type="dress">连衣裙</button>
</div>
```

- [ ] **Step 3: 新增下载按钮 HTML**

在 `retryBtn` 前加入：

```html
<a class="btn-pink btn-outline download-btn" id="downloadBtn">⬇️ 下载结果图</a>
```

- [ ] **Step 4: 替换脚本中的模拟生成逻辑**

将原有 `<script>` 中 canvas 模拟生成部分替换为真实 API 逻辑。关键实现：

```javascript
const API_BASE = "http://127.0.0.1:5000/api";
let personImageFile = null;
let clothImageFile = null;
let selectedClothType = "top";
let pollingTimer = null;
let currentTaskId = null;

function getCurrentUserAccount() {
  try {
    const raw = localStorage.getItem("lookie_current_user");
    return raw ? JSON.parse(raw).account || "" : "";
  } catch (error) {
    return "";
  }
}

function setGenerating(message) {
  resultArea.style.display = "block";
  resultImg.style.display = "none";
  resultImg.src = "";
  downloadBtn.style.display = "none";
  retryBtn.style.display = "none";
  resultNote.innerHTML = `<div class="loading-spinner"></div> ${message}`;
}

function setError(message) {
  resultArea.style.display = "block";
  resultImg.style.display = "none";
  downloadBtn.style.display = "none";
  retryBtn.style.display = "block";
  resultNote.textContent = message;
  generateBtn.disabled = false;
  generateBtn.textContent = "✨ AI 生成试穿效果";
}

function stopPolling() {
  if (pollingTimer) {
    clearInterval(pollingTimer);
    pollingTimer = null;
  }
}

async function pollTask(taskId) {
  try {
    const response = await fetch(`${API_BASE}/tryon/${taskId}`);
    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.error || "查询任务失败");
    }

    if (["PENDING", "PRE-PROCESSING", "RUNNING", "POST-PROCESSING"].includes(data.status)) {
      setGenerating("AI 正在生成中，请稍候...");
      return;
    }

    stopPolling();
    generateBtn.disabled = false;
    generateBtn.textContent = "✨ AI 生成试穿效果";

    if (data.status === "SUCCEEDED") {
      resultArea.style.display = "block";
      resultImg.src = data.result_source_url;
      resultImg.style.display = "block";
      resultNote.textContent = "试穿效果已生成，结果图有效期有限，请及时下载到本地。";
      downloadBtn.href = `${API_BASE}/tryon/${taskId}/download`;
      downloadBtn.style.display = "block";
      retryBtn.style.display = "block";
      return;
    }

    setError(data.error_message || "生成失败，请换一张更清晰的图片重试。");
  } catch (error) {
    stopPolling();
    setError(error.message || "查询任务失败，请稍后重试。");
  }
}
```

- [ ] **Step 5: 接入上传和创建任务**

```javascript
async function generateTryOn() {
  if (!personImageFile || !clothImageFile) {
    alert("请先上传人物照片和衣服照片！");
    return;
  }

  stopPolling();
  generateBtn.disabled = true;
  generateBtn.textContent = "生成中...";
  setGenerating("正在上传图片并创建试衣任务...");

  const formData = new FormData();
  formData.append("person_image", personImageFile);
  formData.append("garment_image", clothImageFile);
  formData.append("cloth_type", selectedClothType);
  formData.append("user_account", getCurrentUserAccount());

  try {
    const response = await fetch(`${API_BASE}/tryon`, {
      method: "POST",
      body: formData
    });
    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.error || "创建试衣任务失败");
    }

    currentTaskId = data.task_id;
    await pollTask(currentTaskId);
    pollingTimer = setInterval(() => pollTask(currentTaskId), 5000);
  } catch (error) {
    stopPolling();
    setError(error.message || "创建试衣任务失败，请稍后重试。");
  }
}
```

- [ ] **Step 6: 保持预览逻辑但保存 File 对象**

人物图和衣服图 change handler 中分别设置：

```javascript
personImageFile = file;
clothImageFile = file;
```

保留 FileReader 预览。

- [ ] **Step 7: 中文提交说明**

```bash
git add aiportrait.html
git commit -m "改造AI写真页接入真实试衣接口"
```

如果当前目录不是 Git 仓库，跳过提交并在最终说明中注明。

## Task 7: 本地启动和验证

**Files:**
- Verify only

- [ ] **Step 1: 安装依赖**

Run:

```powershell
cd D:\Github\ai-match\backend
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

- [ ] **Step 2: 准备 MySQL**

Run:

```sql
CREATE DATABASE ai_match DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

- [ ] **Step 3: 初始化表**

Run:

```powershell
copy .env.example .env
flask --app run.py db init
flask --app run.py db migrate -m "创建试衣任务表"
flask --app run.py db upgrade
```

如果只是本地快速验证，也可以进入 Python 执行 `db.create_all()`。

- [ ] **Step 4: 运行后端测试**

Run: `cd D:\Github\ai-match\backend; pytest -q`

Expected: PASS。

- [ ] **Step 5: 启动后端**

Run:

```powershell
cd D:\Github\ai-match\backend
.\.venv\Scripts\Activate.ps1
python run.py
```

Expected: Flask 服务监听 `http://127.0.0.1:5000`。

- [ ] **Step 6: 启动前端**

Run:

```powershell
cd D:\Github\ai-match
python -m http.server 8000
```

Open: `http://127.0.0.1:8000/aiportrait.html`

- [ ] **Step 7: 手动验证**

验证清单：

- 上传人物图后有预览。
- 上传衣服图后有预览。
- 可以选择上装、下装、连衣裙。
- 点击生成后按钮禁用并显示生成中。
- 后端 MySQL 新增一条 `tryon_tasks` 记录。
- 任务成功后展示模型结果图。
- 点击下载按钮会下载结果图到用户本地。
- API Key 未出现在 `aiportrait.html`。

## Self-Review

- 覆盖了规格中的后端目录结构、依赖、环境变量、模型、OSS、百炼、路由和前端改造。
- 百炼字段按官方文档使用：`person_image_url`、`top_garment_url`、`bottom_garment_url`、`output.image_url`。
- 代码注释和计划中的提交说明均使用中文。
- 结果图只走前端展示和下载代理，不上传 OSS、不落后端磁盘。
- 当前项目不是 Git 仓库时提交步骤需要跳过并说明。
