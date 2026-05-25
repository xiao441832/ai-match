# 多用户系统与轻量管理后台 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 将 AI Match 从前端模拟账号升级为真实多用户系统，并增加管理员可用的轻量后台。

**Architecture:** 后端新增 `User` 模型、密码哈希、基于 `itsdangerous` 的 Bearer Token、认证装饰器和管理员接口；现有衣橱与试衣接口改为从 token 获取当前用户并用 `user_id` 隔离数据。前端新增统一 API 客户端，登录注册调用后端，业务页统一携带 token，新增粉白风格 `admin.html` 管理页面。

**Tech Stack:** Python Flask, Flask-SQLAlchemy, Flask-Migrate, Werkzeug password hashing, itsdangerous signed token, HTML/CSS/JavaScript, pytest, Playwright smoke test.

---

## 文件结构

- Create: `backend/app/models/user.py`，用户模型、密码哈希、角色判断和序列化。
- Modify: `backend/app/models/__init__.py`，导出 `User`。
- Modify: `backend/app/models/wardrobe_item.py`，新增 `user_id` 外键和用户关系。
- Modify: `backend/app/models/tryon_task.py`，新增 `user_id` 外键和用户关系。
- Create: `backend/app/services/auth_service.py`，token 生成与解析。
- Create: `backend/app/utils/auth.py`，认证装饰器、管理员装饰器和当前用户读取。
- Create: `backend/app/routes/auth_routes.py`，注册、登录、当前用户接口。
- Create: `backend/app/routes/admin_routes.py`，用户、衣橱、试衣任务管理接口。
- Create: `backend/app/cli.py`，管理员初始化命令。
- Modify: `backend/app/__init__.py`，注册 auth/admin 蓝图和 CLI。
- Modify: `backend/app/config.py`，新增 token 有效期和管理员初始化配置。
- Modify: `backend/.env.example`，新增管理员配置和 token 有效期。
- Modify: `backend/app/routes/wardrobe_routes.py`，改为 token 鉴权和 `user_id` 数据隔离。
- Modify: `backend/app/routes/tryon_routes.py`，改为 token 鉴权和 `user_id` 数据隔离。
- Create: `backend/tests/test_auth_routes.py`，认证接口测试。
- Create: `backend/tests/test_admin_routes.py`，管理员接口测试。
- Modify: `backend/tests/conftest.py`，增加创建用户和认证头测试夹具。
- Modify: `backend/tests/test_wardrobe_routes.py`，改为认证请求并补充跨用户隔离。
- Modify: `backend/tests/test_tryon_routes.py`，改为认证请求并补充跨用户隔离。
- Create: `frontend/assets/js/api-client.js`，统一 API 基础路径、登录态、认证 fetch。
- Create: `frontend/assets/js/login-page.js`，登录注册页面逻辑。
- Create: `frontend/assets/js/home-page.js`，首页用户展示、退出登录、管理员入口控制。
- Create: `frontend/assets/js/admin-page.js`，管理后台列表加载和删除。
- Modify: `frontend/pages/login.html`，移除本地模拟账号脚本并引入后端登录脚本。
- Modify: `frontend/pages/index.html`，引入首页脚本并增加管理员入口容器。
- Modify: `frontend/pages/aiportrait.html`，引入 `api-client.js`。
- Modify: `frontend/pages/wardrobe.html`，引入 `api-client.js`。
- Modify: `frontend/pages/upload.html`，引入 `api-client.js`。
- Modify: `frontend/pages/history.html`，引入 `api-client.js`。
- Create: `frontend/pages/admin.html`，轻量管理后台页面。
- Create: `frontend/assets/css/pages/admin.css`，后台页面样式。
- Modify: `frontend/assets/js/tryon-page.js`，使用 `authFetch`，下载结果改为带 token 的 blob 下载。
- Modify: `frontend/assets/js/wardrobe-page.js`，使用 `authFetch`。
- Modify: `frontend/assets/js/wardrobe-upload-page.js`，使用 `authFetch`。
- Modify: `frontend/assets/js/tryon-history-page.js`，使用 `authFetch`，下载结果改为带 token 的 blob 下载。
- Modify: `frontend/scripts/check-frontend-structure.js`，把新增核心页面和脚本纳入检查。
- Modify: `frontend/README.md`，说明真实登录态和后台页面。
- Modify: `README.md`，更新多用户、管理员初始化、接口说明。
- Modify: `backend/README.md`，更新认证、管理员和迁移步骤。

## Task 1: 后端用户模型和 token 服务

**Files:**
- Create: `backend/app/models/user.py`
- Create: `backend/app/services/auth_service.py`
- Modify: `backend/app/models/__init__.py`
- Modify: `backend/app/config.py`
- Modify: `backend/.env.example`
- Modify: `backend/tests/conftest.py`
- Create: `backend/tests/test_auth_routes.py`

- [ ] **Step 1: 写用户模型和 token 的失败测试**

Add to `backend/tests/test_auth_routes.py`:

```python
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
```

- [ ] **Step 2: 运行测试确认失败**

Run:

```powershell
cd D:\Github\ai-match\backend
python -m pytest tests\test_auth_routes.py -q
```

Expected: FAIL，错误包含 `cannot import name 'User'` 或 `No module named 'app.services.auth_service'`。

- [ ] **Step 3: 实现用户模型**

Create `backend/app/models/user.py`:

```python
from app.extensions import db
from app.models.tryon_task import format_datetime, utc_now
from werkzeug.security import check_password_hash, generate_password_hash


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    account = db.Column(db.String(128), nullable=False, unique=True, index=True)
    nickname = db.Column(db.String(64), nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="user", index=True)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utc_now)
    updated_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=utc_now,
        onupdate=utc_now,
    )

    @property
    def is_admin(self):
        return self.role == "admin"

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        return {
            "id": self.id,
            "account": self.account,
            "nickname": self.nickname,
            "role": self.role,
            "created_at": format_datetime(self.created_at),
            "updated_at": format_datetime(self.updated_at),
        }
```

Modify `backend/app/models/__init__.py`:

```python
from app.models.tryon_task import TryonTask
from app.models.user import User
from app.models.wardrobe_item import WardrobeItem

__all__ = ["TryonTask", "User", "WardrobeItem"]
```

- [ ] **Step 4: 实现 token 服务和配置**

Modify `backend/app/config.py` inside `Config`:

```python
    AUTH_TOKEN_MAX_AGE_SECONDS = int(os.getenv("AUTH_TOKEN_MAX_AGE_SECONDS", "604800"))
    ADMIN_ACCOUNT = os.getenv("ADMIN_ACCOUNT", "").strip()
    ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "")
    ADMIN_NICKNAME = os.getenv("ADMIN_NICKNAME", "管理员").strip() or "管理员"
```

Create `backend/app/services/auth_service.py`:

```python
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
```

Modify `backend/.env.example`:

```env
AUTH_TOKEN_MAX_AGE_SECONDS=604800
ADMIN_ACCOUNT=admin@example.com
ADMIN_PASSWORD=admin123456
ADMIN_NICKNAME=管理员
```

- [ ] **Step 5: 运行测试确认通过**

Run:

```powershell
cd D:\Github\ai-match\backend
python -m pytest tests\test_auth_routes.py -q
```

Expected: PASS，2 passed.

- [ ] **Step 6: 提交**

```powershell
git add backend/app/models/user.py backend/app/models/__init__.py backend/app/services/auth_service.py backend/app/config.py backend/.env.example backend/tests/test_auth_routes.py
git commit -m "新增用户模型和认证令牌服务"
```

## Task 2: 注册、登录、当前用户接口和认证装饰器

**Files:**
- Create: `backend/app/utils/auth.py`
- Create: `backend/app/routes/auth_routes.py`
- Modify: `backend/app/__init__.py`
- Modify: `backend/tests/test_auth_routes.py`

- [ ] **Step 1: 写认证接口失败测试**

Append to `backend/tests/test_auth_routes.py`:

```python
def test_register_creates_user_and_returns_token(client):
    response = client.post(
        "/api/auth/register",
        json={
            "account": "new@example.com",
            "nickname": "新用户",
            "password": "secret123",
        },
    )

    assert response.status_code == 201
    body = response.get_json()
    assert body["access_token"]
    assert body["user"]["account"] == "new@example.com"
    assert body["user"]["nickname"] == "新用户"
    assert body["user"]["role"] == "user"


def test_register_rejects_duplicate_account(client):
    payload = {
        "account": "same@example.com",
        "nickname": "用户",
        "password": "secret123",
    }
    assert client.post("/api/auth/register", json=payload).status_code == 201

    response = client.post("/api/auth/register", json=payload)

    assert response.status_code == 409
    assert "账号已注册" in response.get_json()["error"]


def test_login_returns_token(client):
    client.post(
        "/api/auth/register",
        json={
            "account": "login@example.com",
            "nickname": "登录用户",
            "password": "secret123",
        },
    )

    response = client.post(
        "/api/auth/login",
        json={"account": "login@example.com", "password": "secret123"},
    )

    assert response.status_code == 200
    body = response.get_json()
    assert body["access_token"]
    assert body["user"]["account"] == "login@example.com"


def test_login_rejects_wrong_password(client):
    client.post(
        "/api/auth/register",
        json={
            "account": "wrong@example.com",
            "nickname": "用户",
            "password": "secret123",
        },
    )

    response = client.post(
        "/api/auth/login",
        json={"account": "wrong@example.com", "password": "bad-password"},
    )

    assert response.status_code == 401
    assert "账号或密码错误" in response.get_json()["error"]


def test_me_requires_token(client):
    response = client.get("/api/auth/me")

    assert response.status_code == 401


def test_me_returns_current_user(client):
    login_response = client.post(
        "/api/auth/register",
        json={
            "account": "me@example.com",
            "nickname": "本人",
            "password": "secret123",
        },
    )
    token = login_response.get_json()["access_token"]

    response = client.get(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    assert response.get_json()["user"]["account"] == "me@example.com"
```

- [ ] **Step 2: 运行测试确认失败**

Run:

```powershell
cd D:\Github\ai-match\backend
python -m pytest tests\test_auth_routes.py -q
```

Expected: FAIL，`/api/auth/register` 返回 404。

- [ ] **Step 3: 实现认证装饰器**

Create `backend/app/utils/auth.py`:

```python
from functools import wraps

from flask import g, jsonify, request

from app.services.auth_service import load_user_from_token


def json_error(message, status_code):
    return jsonify({"error": message}), status_code


def get_bearer_token():
    header = request.headers.get("Authorization", "")
    if not header.startswith("Bearer "):
        return None
    return header.removeprefix("Bearer ").strip()


def get_current_user():
    return getattr(g, "current_user", None)


def require_auth(view_func):
    @wraps(view_func)
    def wrapper(*args, **kwargs):
        user = load_user_from_token(get_bearer_token())
        if not user:
            return json_error("请先登录", 401)
        g.current_user = user
        return view_func(*args, **kwargs)

    return wrapper


def require_admin(view_func):
    @wraps(view_func)
    @require_auth
    def wrapper(*args, **kwargs):
        user = get_current_user()
        if not user or not user.is_admin:
            return json_error("需要管理员权限", 403)
        return view_func(*args, **kwargs)

    return wrapper
```

- [ ] **Step 4: 实现认证路由**

Create `backend/app/routes/auth_routes.py`:

```python
from flask import Blueprint, jsonify, request

from app.extensions import db
from app.models import User
from app.services.auth_service import generate_access_token
from app.utils.auth import get_current_user, json_error, require_auth

auth_bp = Blueprint("auth", __name__)


def _payload():
    return request.get_json(silent=True) or {}


def _clean_text(value):
    return str(value or "").strip()


def _session_payload(user, status_code=200):
    return (
        jsonify(
            {
                "access_token": generate_access_token(user),
                "user": user.to_dict(),
            }
        ),
        status_code,
    )


@auth_bp.post("/auth/register")
def register():
    data = _payload()
    account = _clean_text(data.get("account"))
    nickname = _clean_text(data.get("nickname"))
    password = str(data.get("password") or "")

    if not account:
        return json_error("请填写账号", 400)
    if not nickname:
        return json_error("请填写昵称", 400)
    if len(password) < 6:
        return json_error("密码长度至少 6 位", 400)
    if User.query.filter_by(account=account).first():
        return json_error("账号已注册，请直接登录", 409)

    user = User(account=account, nickname=nickname[:64], role="user")
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    return _session_payload(user, 201)


@auth_bp.post("/auth/login")
def login():
    data = _payload()
    account = _clean_text(data.get("account"))
    password = str(data.get("password") or "")
    user = User.query.filter_by(account=account).first()
    if not user or not user.check_password(password):
        return json_error("账号或密码错误", 401)
    return _session_payload(user)


@auth_bp.get("/auth/me")
@require_auth
def me():
    return jsonify({"user": get_current_user().to_dict()})
```

Modify `backend/app/__init__.py`:

```python
    from app.routes.auth_routes import auth_bp
    from app.routes.tryon_routes import tryon_bp
    from app.routes.wardrobe_routes import wardrobe_bp

    app.register_blueprint(auth_bp, url_prefix="/api")
    app.register_blueprint(tryon_bp, url_prefix="/api")
    app.register_blueprint(wardrobe_bp, url_prefix="/api")
```

- [ ] **Step 5: 运行测试确认通过**

Run:

```powershell
cd D:\Github\ai-match\backend
python -m pytest tests\test_auth_routes.py -q
```

Expected: PASS，8 passed.

- [ ] **Step 6: 提交**

```powershell
git add backend/app/utils/auth.py backend/app/routes/auth_routes.py backend/app/__init__.py backend/tests/test_auth_routes.py
git commit -m "新增用户注册登录接口"
```

## Task 3: 衣橱接口按登录用户隔离

**Files:**
- Modify: `backend/app/models/wardrobe_item.py`
- Modify: `backend/app/routes/wardrobe_routes.py`
- Modify: `backend/tests/conftest.py`
- Modify: `backend/tests/test_wardrobe_routes.py`

- [ ] **Step 1: 增加测试夹具**

Modify `backend/tests/conftest.py`:

```python
@pytest.fixture()
def make_user(app):
    from app.models import User

    def _make_user(account="demo@example.com", nickname="测试用户", password="secret123", role="user"):
        user = User(account=account, nickname=nickname, role=role)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        return user

    return _make_user


@pytest.fixture()
def auth_headers(app):
    from app.services.auth_service import generate_access_token

    def _auth_headers(user):
        return {"Authorization": f"Bearer {generate_access_token(user)}"}

    return _auth_headers
```

- [ ] **Step 2: 改写衣橱测试为认证请求**

Modify `backend/tests/test_wardrobe_routes.py` so each request includes `headers=auth_headers(user)`. Add these tests:

```python
def test_wardrobe_items_require_login(client):
    response = client.get("/api/wardrobe/items")

    assert response.status_code == 401


def test_list_wardrobe_items_only_returns_current_user(client, app, make_user, auth_headers):
    demo = make_user(account="demo@example.com")
    other = make_user(account="other@example.com")
    db.session.add_all(
        [
            WardrobeItem(
                user_id=demo.id,
                user_account=demo.account,
                item_name="白衬衫",
                category="top",
                image_oss_url="https://oss.example/top.png",
            ),
            WardrobeItem(
                user_id=other.id,
                user_account=other.account,
                item_name="半裙",
                category="bottom",
                image_oss_url="https://oss.example/bottom.png",
            ),
        ]
    )
    db.session.commit()

    response = client.get("/api/wardrobe/items", headers=auth_headers(demo))

    assert response.status_code == 200
    body = response.get_json()
    assert len(body["items"]) == 1
    assert body["items"][0]["item_name"] == "白衬衫"


def test_delete_wardrobe_item_rejects_other_logged_in_user(client, app, make_user, auth_headers):
    owner = make_user(account="owner@example.com")
    other = make_user(account="other@example.com")
    item = WardrobeItem(
        user_id=owner.id,
        user_account=owner.account,
        item_name="连衣裙",
        category="dress",
        image_oss_url="https://oss.example/dress.png",
    )
    db.session.add(item)
    db.session.commit()

    response = client.delete(f"/api/wardrobe/items/{item.id}", headers=auth_headers(other))

    assert response.status_code == 404
    assert WardrobeItem.query.count() == 1
```

- [ ] **Step 3: 运行测试确认失败**

Run:

```powershell
cd D:\Github\ai-match\backend
python -m pytest tests\test_wardrobe_routes.py -q
```

Expected: FAIL，错误包含 `user_id is an invalid keyword argument` 或未登录请求没有返回 401。

- [ ] **Step 4: 增加 `WardrobeItem.user_id`**

Modify `backend/app/models/wardrobe_item.py` inside `WardrobeItem`:

```python
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True, index=True)
    user = db.relationship("User", backref=db.backref("wardrobe_items", lazy="dynamic"))
```

Keep `user_account` for compatibility.

- [ ] **Step 5: 改造衣橱路由**

Modify `backend/app/routes/wardrobe_routes.py`:

```python
from app.utils.auth import get_current_user, json_error, require_auth
```

Replace local `_json_error` calls with `json_error`.

Decorate all wardrobe endpoints:

```python
@wardrobe_bp.post("/wardrobe/items")
@require_auth
def create_wardrobe_item():
    user = get_current_user()
```

When creating:

```python
    item = WardrobeItem(
        user_id=user.id,
        user_account=user.account,
        item_name=item_name,
        category=category,
        image_oss_url=image_oss_url,
    )
```

List only current user:

```python
@wardrobe_bp.get("/wardrobe/items")
@require_auth
def list_wardrobe_items():
    user = get_current_user()
    items = (
        WardrobeItem.query.filter_by(user_id=user.id)
        .order_by(WardrobeItem.created_at.desc(), WardrobeItem.id.desc())
        .all()
    )
    return jsonify({"items": [item.to_dict() for item in items]})
```

Delete only current user item:

```python
@wardrobe_bp.delete("/wardrobe/items/<int:item_id>")
@require_auth
def delete_wardrobe_item(item_id):
    user = get_current_user()
    item = WardrobeItem.query.filter_by(id=item_id, user_id=user.id).first()
    if not item:
        return json_error("衣橱单品不存在", 404)
    db.session.delete(item)
    db.session.commit()
    return jsonify({"ok": True})
```

- [ ] **Step 6: 运行衣橱测试**

Run:

```powershell
cd D:\Github\ai-match\backend
python -m pytest tests\test_wardrobe_routes.py -q
```

Expected: PASS.

- [ ] **Step 7: 提交**

```powershell
git add backend/app/models/wardrobe_item.py backend/app/routes/wardrobe_routes.py backend/tests/conftest.py backend/tests/test_wardrobe_routes.py
git commit -m "按登录用户隔离衣橱数据"
```

## Task 4: 试衣接口按登录用户隔离

**Files:**
- Modify: `backend/app/models/tryon_task.py`
- Modify: `backend/app/routes/tryon_routes.py`
- Modify: `backend/tests/test_tryon_routes.py`

- [ ] **Step 1: 改写试衣测试为认证请求并新增隔离测试**

Modify `backend/tests/test_tryon_routes.py` so protected requests include `headers=auth_headers(user)`. Add:

```python
def test_tryon_requires_login(client):
    response = client.post("/api/tryon", data={"cloth_type": "top"})

    assert response.status_code == 401


def test_list_tryon_history_only_returns_current_user(client, app, make_user, auth_headers):
    demo = make_user(account="demo@example.com")
    other = make_user(account="other@example.com")
    db.session.add_all(
        [
            TryonTask(
                user_id=demo.id,
                user_account=demo.account,
                bailian_task_id="task-demo",
                cloth_type="top",
                person_oss_url="https://oss.example/person-demo.png",
                garment_oss_url="https://oss.example/top-demo.png",
                status="SUCCEEDED",
            ),
            TryonTask(
                user_id=other.id,
                user_account=other.account,
                bailian_task_id="task-other",
                cloth_type="dress",
                person_oss_url="https://oss.example/person-other.png",
                garment_oss_url="https://oss.example/dress-other.png",
                status="SUCCEEDED",
            ),
        ]
    )
    db.session.commit()

    response = client.get("/api/tryon/history?limit=10", headers=auth_headers(demo))

    assert response.status_code == 200
    task_ids = [item["task_id"] for item in response.get_json()["items"]]
    assert task_ids == ["task-demo"]


def test_get_tryon_rejects_other_logged_in_user(client, app, make_user, auth_headers):
    owner = make_user(account="owner@example.com")
    other = make_user(account="other@example.com")
    db.session.add(
        TryonTask(
            user_id=owner.id,
            user_account=owner.account,
            bailian_task_id="task-owner",
            cloth_type="top",
            person_oss_url="https://oss.example/person.png",
            garment_oss_url="https://oss.example/top.png",
            status="SUCCEEDED",
        )
    )
    db.session.commit()

    response = client.get("/api/tryon/task-owner", headers=auth_headers(other))

    assert response.status_code == 404
```

- [ ] **Step 2: 运行测试确认失败**

Run:

```powershell
cd D:\Github\ai-match\backend
python -m pytest tests\test_tryon_routes.py -q
```

Expected: FAIL，错误包含 `user_id is an invalid keyword argument` 或未登录请求没有返回 401。

- [ ] **Step 3: 增加 `TryonTask.user_id`**

Modify `backend/app/models/tryon_task.py` inside `TryonTask`:

```python
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True, index=True)
    user = db.relationship("User", backref=db.backref("tryon_tasks", lazy="dynamic"))
```

Keep `user_account` for compatibility.

- [ ] **Step 4: 改造试衣路由**

Modify `backend/app/routes/tryon_routes.py` imports:

```python
from app.utils.auth import get_current_user, json_error, require_auth
```

Replace local `_json_error` calls with `json_error`.

Decorate all tryon endpoints:

```python
@tryon_bp.post("/tryon")
@require_auth
def create_tryon():
    user = get_current_user()
```

Create task with current user:

```python
    task = TryonTask(
        user_id=user.id,
        user_account=user.account,
        bailian_task_id=remote_task["task_id"],
        cloth_type=cloth_type,
        person_oss_url=person_oss_url,
        garment_oss_url=garment_oss_url,
        status=remote_task.get("status", "PENDING"),
    )
```

Wardrobe item lookup must include current user:

```python
        wardrobe_item = WardrobeItem.query.filter_by(
            id=int(wardrobe_item_id),
            user_id=user.id,
        ).first()
```

History:

```python
@tryon_bp.get("/tryon/history")
@require_auth
def list_tryon_history():
    user = get_current_user()
    tasks = (
        TryonTask.query.filter_by(user_id=user.id)
        .order_by(TryonTask.created_at.desc(), TryonTask.id.desc())
        .limit(_history_limit())
        .all()
    )
    return jsonify({"items": [task.to_dict() for task in tasks]})
```

Task lookup:

```python
def _get_current_user_task(task_id):
    user = get_current_user()
    return TryonTask.query.filter_by(
        bailian_task_id=task_id,
        user_id=user.id,
    ).first()
```

Use `_get_current_user_task` in `get_tryon` and `download_tryon_result`; if missing, return `json_error("任务不存在", 404)`.

- [ ] **Step 5: 运行试衣测试**

Run:

```powershell
cd D:\Github\ai-match\backend
python -m pytest tests\test_tryon_routes.py -q
```

Expected: PASS.

- [ ] **Step 6: 提交**

```powershell
git add backend/app/models/tryon_task.py backend/app/routes/tryon_routes.py backend/tests/test_tryon_routes.py
git commit -m "按登录用户隔离试衣数据"
```

## Task 5: 管理员初始化命令和管理接口

**Files:**
- Create: `backend/app/cli.py`
- Create: `backend/app/routes/admin_routes.py`
- Modify: `backend/app/__init__.py`
- Create: `backend/tests/test_admin_routes.py`

- [ ] **Step 1: 写管理员接口失败测试**

Create `backend/tests/test_admin_routes.py`:

```python
from app.extensions import db
from app.models import TryonTask, WardrobeItem


def test_admin_routes_require_admin(client, make_user, auth_headers):
    user = make_user(account="user@example.com")

    response = client.get("/api/admin/users", headers=auth_headers(user))

    assert response.status_code == 403


def test_admin_can_list_users(client, make_user, auth_headers):
    admin = make_user(account="admin@example.com", role="admin")
    make_user(account="user@example.com", nickname="普通用户")

    response = client.get("/api/admin/users", headers=auth_headers(admin))

    assert response.status_code == 200
    accounts = [item["account"] for item in response.get_json()["items"]]
    assert "admin@example.com" in accounts
    assert "user@example.com" in accounts


def test_admin_can_list_and_delete_wardrobe_item(client, make_user, auth_headers):
    admin = make_user(account="admin@example.com", role="admin")
    owner = make_user(account="owner@example.com", nickname="物主")
    item = WardrobeItem(
        user_id=owner.id,
        user_account=owner.account,
        item_name="测试衣服",
        category="top",
        image_oss_url="https://oss.example/top.png",
    )
    db.session.add(item)
    db.session.commit()

    list_response = client.get("/api/admin/wardrobe-items", headers=auth_headers(admin))
    assert list_response.status_code == 200
    assert list_response.get_json()["items"][0]["user"]["account"] == "owner@example.com"

    delete_response = client.delete(f"/api/admin/wardrobe-items/{item.id}", headers=auth_headers(admin))
    assert delete_response.status_code == 200
    assert WardrobeItem.query.count() == 0


def test_admin_can_list_and_delete_tryon_task(client, make_user, auth_headers):
    admin = make_user(account="admin@example.com", role="admin")
    owner = make_user(account="owner@example.com", nickname="物主")
    task = TryonTask(
        user_id=owner.id,
        user_account=owner.account,
        bailian_task_id="task-admin",
        cloth_type="dress",
        person_oss_url="https://oss.example/person.png",
        garment_oss_url="https://oss.example/dress.png",
        status="FAILED",
        error_message="测试失败",
    )
    db.session.add(task)
    db.session.commit()

    list_response = client.get("/api/admin/tryon-tasks", headers=auth_headers(admin))
    assert list_response.status_code == 200
    assert list_response.get_json()["items"][0]["user"]["account"] == "owner@example.com"

    delete_response = client.delete(f"/api/admin/tryon-tasks/{task.id}", headers=auth_headers(admin))
    assert delete_response.status_code == 200
    assert TryonTask.query.count() == 0
```

- [ ] **Step 2: 运行测试确认失败**

Run:

```powershell
cd D:\Github\ai-match\backend
python -m pytest tests\test_admin_routes.py -q
```

Expected: FAIL，`/api/admin/users` 返回 404。

- [ ] **Step 3: 实现管理员接口**

Create `backend/app/routes/admin_routes.py`:

```python
from flask import Blueprint, jsonify, request

from app.extensions import db
from app.models import TryonTask, User, WardrobeItem
from app.utils.auth import json_error, require_admin

admin_bp = Blueprint("admin", __name__)


def _limit():
    try:
        value = int(request.args.get("limit", "50"))
    except ValueError:
        value = 50
    return max(1, min(value, 100))


def _user_summary(user):
    if not user:
        return None
    return {
        "id": user.id,
        "account": user.account,
        "nickname": user.nickname,
        "role": user.role,
    }


@admin_bp.get("/admin/users")
@require_admin
def list_users():
    users = User.query.order_by(User.created_at.desc(), User.id.desc()).limit(_limit()).all()
    items = []
    for user in users:
        data = user.to_dict()
        data["wardrobe_count"] = user.wardrobe_items.count()
        data["tryon_count"] = user.tryon_tasks.count()
        items.append(data)
    return jsonify({"items": items})


@admin_bp.get("/admin/wardrobe-items")
@require_admin
def list_wardrobe_items():
    query = WardrobeItem.query
    user_id = request.args.get("user_id", "").strip()
    category = request.args.get("category", "").strip()
    if user_id.isdigit():
        query = query.filter_by(user_id=int(user_id))
    if category:
        query = query.filter_by(category=category)
    items = query.order_by(WardrobeItem.created_at.desc(), WardrobeItem.id.desc()).limit(_limit()).all()
    return jsonify(
        {
            "items": [
                {
                    **item.to_dict(),
                    "user": _user_summary(item.user),
                }
                for item in items
            ]
        }
    )


@admin_bp.delete("/admin/wardrobe-items/<int:item_id>")
@require_admin
def delete_wardrobe_item(item_id):
    item = db.session.get(WardrobeItem, item_id)
    if not item:
        return json_error("衣橱单品不存在", 404)
    db.session.delete(item)
    db.session.commit()
    return jsonify({"ok": True})


@admin_bp.get("/admin/tryon-tasks")
@require_admin
def list_tryon_tasks():
    query = TryonTask.query
    user_id = request.args.get("user_id", "").strip()
    status = request.args.get("status", "").strip()
    if user_id.isdigit():
        query = query.filter_by(user_id=int(user_id))
    if status:
        query = query.filter_by(status=status)
    tasks = query.order_by(TryonTask.created_at.desc(), TryonTask.id.desc()).limit(_limit()).all()
    return jsonify(
        {
            "items": [
                {
                    **task.to_dict(),
                    "id": task.id,
                    "user": _user_summary(task.user),
                }
                for task in tasks
            ]
        }
    )


@admin_bp.delete("/admin/tryon-tasks/<int:task_id>")
@require_admin
def delete_tryon_task(task_id):
    task = db.session.get(TryonTask, task_id)
    if not task:
        return json_error("试衣任务不存在", 404)
    db.session.delete(task)
    db.session.commit()
    return jsonify({"ok": True})
```

Modify `backend/app/__init__.py`:

```python
    from app.routes.admin_routes import admin_bp
    from app.routes.auth_routes import auth_bp
    from app.routes.tryon_routes import tryon_bp
    from app.routes.wardrobe_routes import wardrobe_bp

    app.register_blueprint(admin_bp, url_prefix="/api")
```

- [ ] **Step 4: 实现管理员初始化命令**

Create `backend/app/cli.py`:

```python
import click

from app.extensions import db
from app.models import User


def register_cli(app):
    @app.cli.command("create-admin")
    @click.option("--reset-password", is_flag=True, help="使用 .env 中的 ADMIN_PASSWORD 重置管理员密码")
    def create_admin(reset_password):
        account = app.config["ADMIN_ACCOUNT"]
        password = app.config["ADMIN_PASSWORD"]
        nickname = app.config["ADMIN_NICKNAME"]

        if not account:
            raise click.ClickException("请先配置 ADMIN_ACCOUNT")
        if not password:
            raise click.ClickException("请先配置 ADMIN_PASSWORD")

        user = User.query.filter_by(account=account).first()
        if user:
            user.nickname = nickname
            user.role = "admin"
            if reset_password:
                user.set_password(password)
            click.echo(f"管理员已更新：{account}")
        else:
            user = User(account=account, nickname=nickname, role="admin")
            user.set_password(password)
            db.session.add(user)
            click.echo(f"管理员已创建：{account}")
        db.session.commit()
```

Modify `backend/app/__init__.py` after blueprint registration:

```python
    from app.cli import register_cli

    register_cli(app)
```

- [ ] **Step 5: 运行管理员测试**

Run:

```powershell
cd D:\Github\ai-match\backend
python -m pytest tests\test_admin_routes.py -q
```

Expected: PASS.

- [ ] **Step 6: 提交**

```powershell
git add backend/app/routes/admin_routes.py backend/app/cli.py backend/app/__init__.py backend/tests/test_admin_routes.py
git commit -m "新增轻量管理后台接口"
```

## Task 6: 前端统一认证 API 客户端和登录页

**Files:**
- Create: `frontend/assets/js/api-client.js`
- Create: `frontend/assets/js/login-page.js`
- Modify: `frontend/pages/login.html`
- Modify: `frontend/scripts/check-frontend-structure.js`

- [ ] **Step 1: 扩展结构检查脚本**

Modify `frontend/scripts/check-frontend-structure.js`:

```javascript
const coreScripts = [
  'api-client.js',
  'login-page.js',
  'home-page.js',
  'tryon-page.js',
  'wardrobe-page.js',
  'wardrobe-upload-page.js',
  'tryon-history-page.js',
  'admin-page.js'
].filter((script) => fs.existsSync(path.join(scriptsDir, script)));
```

- [ ] **Step 2: 写前端结构失败检查**

Run:

```powershell
cd D:\Github\ai-match
node frontend\scripts\check-frontend-structure.js
```

Expected: PASS before editing, then after adding script references still PASS. This task uses the script as a regression gate because frontend logic is browser-verified in Task 8.

- [ ] **Step 3: 新增 API 客户端**

Create `frontend/assets/js/api-client.js`:

```javascript
(function () {
  const API_BASE = window.TRYON_API_BASE || 'http://127.0.0.1:5000/api';
  const TOKEN_KEY = 'lookie_access_token';
  const USER_KEY = 'lookie_current_user';

  function getToken() {
    return localStorage.getItem(TOKEN_KEY) || '';
  }

  function getCurrentUser() {
    try {
      return JSON.parse(localStorage.getItem(USER_KEY)) || null;
    } catch (error) {
      return null;
    }
  }

  function saveSession(accessToken, user) {
    localStorage.setItem(TOKEN_KEY, accessToken);
    localStorage.setItem(USER_KEY, JSON.stringify(user));
  }

  function clearSession() {
    localStorage.removeItem(TOKEN_KEY);
    localStorage.removeItem(USER_KEY);
  }

  function requireLogin() {
    if (!getToken() || !getCurrentUser()) {
      window.location.href = 'login.html';
      return false;
    }
    return true;
  }

  function buildUrl(path) {
    return path.startsWith('http') ? path : `${API_BASE}${path}`;
  }

  async function readJson(response) {
    try {
      return await response.json();
    } catch (error) {
      return {};
    }
  }

  async function authFetch(path, options = {}) {
    const headers = new Headers(options.headers || {});
    const token = getToken();
    if (token) {
      headers.set('Authorization', `Bearer ${token}`);
    }
    const response = await fetch(buildUrl(path), {...options, headers});
    if (response.status === 401) {
      clearSession();
      if (!window.location.pathname.endsWith('/login.html')) {
        window.location.href = 'login.html';
      }
    }
    return response;
  }

  window.AiMatchApi = {
    API_BASE,
    getToken,
    getCurrentUser,
    saveSession,
    clearSession,
    requireLogin,
    authFetch,
    readJson
  };
}());
```

- [ ] **Step 4: 新增登录页脚本**

Create `frontend/assets/js/login-page.js`:

```javascript
(function () {
  const loginForm = document.getElementById('loginForm');
  const registerForm = document.getElementById('registerForm');
  const loginError = document.getElementById('loginError');
  const regError = document.getElementById('regError');
  const regSuccess = document.getElementById('regSuccess');

  function showMessage(element, message) {
    element.textContent = message;
    element.style.display = 'block';
    setTimeout(() => {
      element.style.display = 'none';
    }, 3000);
  }

  async function postJson(path, payload) {
    const response = await fetch(`${window.AiMatchApi.API_BASE}${path}`, {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify(payload)
    });
    const data = await window.AiMatchApi.readJson(response);
    if (!response.ok) {
      throw new Error(data.error || '请求失败，请稍后重试');
    }
    return data;
  }

  function finishLogin(data) {
    window.AiMatchApi.saveSession(data.access_token, data.user);
    window.location.href = 'index.html';
  }

  document.getElementById('loginBtn').addEventListener('click', async () => {
    try {
      const data = await postJson('/auth/login', {
        account: document.getElementById('loginUser').value.trim(),
        password: document.getElementById('loginPass').value
      });
      finishLogin(data);
    } catch (error) {
      showMessage(loginError, error.message);
    }
  });

  document.getElementById('registerConfirmBtn').addEventListener('click', async () => {
    try {
      const data = await postJson('/auth/register', {
        nickname: document.getElementById('regName').value.trim(),
        account: document.getElementById('regAccount').value.trim(),
        password: document.getElementById('regPass').value
      });
      window.AiMatchApi.saveSession(data.access_token, data.user);
      showMessage(regSuccess, '注册成功，正在进入首页...');
      setTimeout(() => {
        window.location.href = 'index.html';
      }, 600);
    } catch (error) {
      showMessage(regError, error.message);
    }
  });

  document.getElementById('showRegisterBtn').addEventListener('click', () => {
    loginForm.style.display = 'none';
    registerForm.style.display = 'block';
    loginError.style.display = 'none';
    regError.style.display = 'none';
  });

  document.getElementById('showLoginBtn').addEventListener('click', () => {
    registerForm.style.display = 'none';
    loginForm.style.display = 'block';
    regError.style.display = 'none';
    loginError.style.display = 'none';
  });
}());
```

- [ ] **Step 5: 改造登录页引用**

Modify `frontend/pages/login.html`:

```html
<script src="../assets/js/api-client.js"></script>
<script src="../assets/js/login-page.js"></script>
```

Remove the old inline script that reads and writes `lookie_users`.

- [ ] **Step 6: 运行前端检查**

Run:

```powershell
cd D:\Github\ai-match
node frontend\scripts\check-frontend-structure.js
```

Expected: PASS.

- [ ] **Step 7: 提交**

```powershell
git add frontend/assets/js/api-client.js frontend/assets/js/login-page.js frontend/pages/login.html frontend/scripts/check-frontend-structure.js
git commit -m "前端登录接入后端认证"
```

## Task 7: 前端业务页接入 token 和首页管理员入口

**Files:**
- Create: `frontend/assets/js/home-page.js`
- Modify: `frontend/pages/index.html`
- Modify: `frontend/pages/aiportrait.html`
- Modify: `frontend/pages/wardrobe.html`
- Modify: `frontend/pages/upload.html`
- Modify: `frontend/pages/history.html`
- Modify: `frontend/assets/js/tryon-page.js`
- Modify: `frontend/assets/js/wardrobe-page.js`
- Modify: `frontend/assets/js/wardrobe-upload-page.js`
- Modify: `frontend/assets/js/tryon-history-page.js`

- [ ] **Step 1: 新增首页脚本**

Create `frontend/assets/js/home-page.js`:

```javascript
(function () {
  if (!window.AiMatchApi.requireLogin()) return;

  const user = window.AiMatchApi.getCurrentUser();
  const displayName = user.nickname || user.account || '朋友';
  document.getElementById('userNameDisplay').textContent = `你好，${displayName}`;

  const adminEntry = document.getElementById('adminEntry');
  if (adminEntry && user.role === 'admin') {
    adminEntry.classList.remove('is-hidden');
  }

  const logoutBtn = document.getElementById('logoutBtn');
  if (logoutBtn) {
    logoutBtn.addEventListener('click', () => {
      window.AiMatchApi.clearSession();
      window.location.href = 'login.html';
    });
  }
}());
```

- [ ] **Step 2: 改造首页**

Modify `frontend/pages/index.html`:

```html
<button class="logout-btn" id="logoutBtn" type="button">退出登录</button>
<button class="admin-entry is-hidden" id="adminEntry" type="button" onclick="window.location.href='./admin.html'">管理后台</button>
```

Add scripts before `</body>`:

```html
<script src="../assets/js/api-client.js"></script>
<script src="../assets/js/home-page.js"></script>
```

Remove the old inline script that directly parses `lookie_current_user`.

- [ ] **Step 3: 业务页引入 API 客户端**

Add before business page scripts:

```html
<script src="../assets/js/api-client.js"></script>
```

Apply to:

- `frontend/pages/aiportrait.html`
- `frontend/pages/wardrobe.html`
- `frontend/pages/upload.html`
- `frontend/pages/history.html`

- [ ] **Step 4: 改造 `tryon-page.js`**

Replace login check:

```javascript
  if (!window.AiMatchApi.requireLogin()) {
    return;
  }
```

Remove `getCurrentUserAccount`.

Replace wardrobe load:

```javascript
      const response = await window.AiMatchApi.authFetch('/wardrobe/items');
```

Remove `formData.append('user_account', getCurrentUserAccount());`.

Replace create tryon fetch:

```javascript
      const response = await window.AiMatchApi.authFetch('/tryon', {
        method: 'POST',
        body: formData
      });
```

Replace polling fetch:

```javascript
      const response = await window.AiMatchApi.authFetch(`/tryon/${taskId}`);
```

Replace direct download link with authenticated blob download:

```javascript
  async function downloadCurrentResult(event) {
    event.preventDefault();
    if (!currentTaskId) return;
    const response = await window.AiMatchApi.authFetch(`/tryon/${currentTaskId}/download`);
    if (!response.ok) {
      const data = await readJson(response);
      alert(data.error || '下载失败，请稍后重试。');
      return;
    }
    const blob = await response.blob();
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `tryon-${currentTaskId}.png`;
    document.body.appendChild(link);
    link.click();
    link.remove();
    URL.revokeObjectURL(url);
  }

  downloadBtn.addEventListener('click', downloadCurrentResult);
```

When success:

```javascript
        downloadBtn.href = '#';
```

- [ ] **Step 5: 改造衣橱、上传、历史脚本**

In `frontend/assets/js/wardrobe-page.js`:

```javascript
  if (!window.AiMatchApi.requireLogin()) return;
```

Replace:

```javascript
const response = await fetch(`${API_BASE}/wardrobe/items${query}`);
```

with:

```javascript
const response = await window.AiMatchApi.authFetch('/wardrobe/items');
```

Replace delete fetch with:

```javascript
const response = await window.AiMatchApi.authFetch(`/wardrobe/items/${itemId}`, {
  method: 'DELETE'
});
```

In `frontend/assets/js/wardrobe-upload-page.js`, remove `user_account` from `FormData` and replace upload fetch:

```javascript
const response = await window.AiMatchApi.authFetch('/wardrobe/items', {
  method: 'POST',
  body: formData
});
```

In `frontend/assets/js/tryon-history-page.js`, replace history fetch:

```javascript
const response = await window.AiMatchApi.authFetch('/tryon/history?limit=50');
```

Change history cards to use a button:

```javascript
? `<button class="btn-pink btn-outline download-history" type="button" data-task-id="${item.task_id}">下载结果图</button>`
```

Add delegated download handler:

```javascript
historyList.addEventListener('click', async (event) => {
  const button = event.target.closest('.download-history');
  if (!button) return;
  const taskId = button.dataset.taskId;
  const response = await window.AiMatchApi.authFetch(`/tryon/${taskId}/download`);
  if (!response.ok) {
    const data = await readJson(response);
    alert(data.error || '下载失败，请稍后重试。');
    return;
  }
  const blob = await response.blob();
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = `tryon-${taskId}.png`;
  document.body.appendChild(link);
  link.click();
  link.remove();
  URL.revokeObjectURL(url);
});
```

- [ ] **Step 6: 运行前端语法和结构检查**

Run:

```powershell
cd D:\Github\ai-match
node frontend\scripts\check-frontend-structure.js
node -e "const fs=require('fs'); const vm=require('vm'); const path=require('path'); const pageDir=path.join('frontend','pages'); for (const file of fs.readdirSync(pageDir).filter(f=>f.endsWith('.html'))) { const html=fs.readFileSync(path.join(pageDir,file),'utf8'); const re=/<script(?![^>]*src=)[^>]*>([\s\S]*?)<\/script>/g; let m,i=0; while ((m=re.exec(html))) { i++; new vm.Script(m[1], {filename:file+'#script'+i}); } } const jsDir=path.join('frontend','assets','js'); for (const file of fs.readdirSync(jsDir).filter(f=>f.endsWith('.js'))) { new vm.Script(fs.readFileSync(path.join(jsDir,file),'utf8'), {filename:file}); } console.log('frontend JS syntax OK');"
```

Expected:

```text
frontend structure OK
frontend JS syntax OK
```

- [ ] **Step 7: 提交**

```powershell
git add frontend/assets/js/home-page.js frontend/pages/index.html frontend/pages/aiportrait.html frontend/pages/wardrobe.html frontend/pages/upload.html frontend/pages/history.html frontend/assets/js/tryon-page.js frontend/assets/js/wardrobe-page.js frontend/assets/js/wardrobe-upload-page.js frontend/assets/js/tryon-history-page.js
git commit -m "前端业务请求接入登录令牌"
```

## Task 8: 管理后台页面

**Files:**
- Create: `frontend/pages/admin.html`
- Create: `frontend/assets/css/pages/admin.css`
- Create: `frontend/assets/js/admin-page.js`
- Modify: `frontend/scripts/check-frontend-structure.js`

- [ ] **Step 1: 创建后台页面**

Create `frontend/pages/admin.html` with:

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
  <title>管理后台 | AI Match</title>
  <link rel="stylesheet" href="../assets/css/base.css">
  <link rel="stylesheet" href="../assets/css/components.css">
  <link rel="stylesheet" href="../assets/css/pages/admin.css">
</head>
<body>
<main class="admin-page">
  <section class="admin-header">
    <div>
      <div class="admin-title">管理后台</div>
      <div class="admin-subtitle" id="adminUserText">正在验证管理员身份...</div>
    </div>
    <button class="admin-back" type="button" onclick="window.location.href='./index.html'">返回首页</button>
  </section>

  <section class="admin-tabs">
    <button class="admin-tab active" type="button" data-panel="usersPanel">用户</button>
    <button class="admin-tab" type="button" data-panel="wardrobePanel">衣橱</button>
    <button class="admin-tab" type="button" data-panel="tasksPanel">任务</button>
  </section>

  <section class="admin-panel" id="usersPanel">
    <div class="panel-head">
      <h2>用户列表</h2>
      <button class="admin-refresh" type="button" data-refresh="users">刷新</button>
    </div>
    <div class="admin-list" id="usersList"></div>
  </section>

  <section class="admin-panel is-hidden" id="wardrobePanel">
    <div class="panel-head">
      <h2>衣橱单品</h2>
      <button class="admin-refresh" type="button" data-refresh="wardrobe">刷新</button>
    </div>
    <div class="admin-list" id="wardrobeList"></div>
  </section>

  <section class="admin-panel is-hidden" id="tasksPanel">
    <div class="panel-head">
      <h2>试衣任务</h2>
      <button class="admin-refresh" type="button" data-refresh="tasks">刷新</button>
    </div>
    <div class="admin-list" id="tasksList"></div>
  </section>
</main>

<script src="../assets/js/api-client.js"></script>
<script src="../assets/js/admin-page.js"></script>
</body>
</html>
```

- [ ] **Step 2: 创建后台样式**

Create `frontend/assets/css/pages/admin.css` with classes used above and the existing pink-white style:

```css
body {
  min-height: 100vh;
  background: #FFF5F7;
  color: #332B31;
  padding-bottom: 40px;
}

.admin-page {
  width: min(1080px, 100%);
  margin: 0 auto;
  padding: 22px 18px;
}

.admin-header,
.admin-panel,
.admin-tabs {
  background: #fff;
  border: 1px solid #FFE3EA;
  border-radius: 28px;
  box-shadow: 0 16px 36px rgba(242, 94, 122, 0.06);
}

.admin-header {
  display: flex;
  justify-content: space-between;
  gap: 16px;
  align-items: center;
  padding: 20px;
  margin-bottom: 16px;
}

.admin-title {
  color: #F25E7A;
  font-size: 24px;
  font-weight: 900;
}

.admin-subtitle {
  margin-top: 6px;
  color: #9B7782;
  font-size: 13px;
}

.admin-back,
.admin-refresh,
.danger-btn {
  border: none;
  border-radius: 999px;
  cursor: pointer;
  font-weight: 800;
}

.admin-back,
.admin-refresh {
  background: #FFE4EA;
  color: #E25C78;
  padding: 10px 14px;
}

.admin-tabs {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 8px;
  padding: 10px;
  margin-bottom: 16px;
}

.admin-tab {
  border: none;
  background: transparent;
  color: #C2768A;
  border-radius: 18px;
  padding: 12px;
  font-weight: 800;
}

.admin-tab.active {
  background: #F25E7A;
  color: #fff;
}

.admin-panel {
  padding: 18px;
}

.panel-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 14px;
}

.panel-head h2 {
  color: #F25E7A;
  font-size: 18px;
}

.admin-list {
  display: grid;
  gap: 12px;
}

.admin-card {
  border: 1px solid #FFE3EA;
  border-radius: 22px;
  padding: 14px;
  background: #FFF9FA;
}

.admin-card-title {
  font-weight: 900;
  color: #3B3036;
}

.admin-meta {
  margin-top: 6px;
  color: #9B7782;
  font-size: 13px;
  line-height: 1.6;
}

.admin-thumb {
  width: 92px;
  height: 92px;
  object-fit: cover;
  border-radius: 18px;
  background: #FFEAF0;
  margin-top: 10px;
}

.danger-btn {
  background: #FFE4EA;
  color: #D94E6C;
  padding: 9px 14px;
  margin-top: 12px;
}
```

- [ ] **Step 3: 创建后台脚本**

Create `frontend/assets/js/admin-page.js`:

```javascript
(function () {
  if (!window.AiMatchApi.requireLogin()) return;

  const user = window.AiMatchApi.getCurrentUser();
  const adminUserText = document.getElementById('adminUserText');
  const usersList = document.getElementById('usersList');
  const wardrobeList = document.getElementById('wardrobeList');
  const tasksList = document.getElementById('tasksList');

  if (user.role !== 'admin') {
    adminUserText.textContent = '当前账号没有管理员权限';
    document.querySelectorAll('.admin-panel').forEach((panel) => panel.classList.add('is-hidden'));
    return;
  }

  adminUserText.textContent = `${user.nickname || user.account}，欢迎回来`;

  function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text || '';
    return div.innerHTML;
  }

  function userLabel(item) {
    return item.user ? `${item.user.nickname}（${item.user.account}）` : '未绑定用户';
  }

  async function requestJson(path, options) {
    const response = await window.AiMatchApi.authFetch(path, options);
    const data = await window.AiMatchApi.readJson(response);
    if (!response.ok) {
      throw new Error(data.error || '请求失败');
    }
    return data;
  }

  async function loadUsers() {
    usersList.innerHTML = '<div class="admin-card">正在加载用户...</div>';
    const data = await requestJson('/admin/users');
    usersList.innerHTML = data.items.map((item) => `
      <article class="admin-card">
        <div class="admin-card-title">${escapeHtml(item.nickname)} · ${escapeHtml(item.role)}</div>
        <div class="admin-meta">账号：${escapeHtml(item.account)}</div>
        <div class="admin-meta">衣橱：${item.wardrobe_count} 件 · 试衣：${item.tryon_count} 次</div>
      </article>
    `).join('') || '<div class="admin-card">暂无用户</div>';
  }

  async function loadWardrobe() {
    wardrobeList.innerHTML = '<div class="admin-card">正在加载衣橱...</div>';
    const data = await requestJson('/admin/wardrobe-items');
    wardrobeList.innerHTML = data.items.map((item) => `
      <article class="admin-card">
        <div class="admin-card-title">${escapeHtml(item.item_name)} · ${escapeHtml(item.category)}</div>
        <div class="admin-meta">用户：${escapeHtml(userLabel(item))}</div>
        <img class="admin-thumb" src="${escapeHtml(item.image_oss_url)}" alt="${escapeHtml(item.item_name)}">
        <button class="danger-btn" type="button" data-delete-wardrobe="${item.id}">删除单品</button>
      </article>
    `).join('') || '<div class="admin-card">暂无衣橱单品</div>';
  }

  async function loadTasks() {
    tasksList.innerHTML = '<div class="admin-card">正在加载任务...</div>';
    const data = await requestJson('/admin/tryon-tasks');
    tasksList.innerHTML = data.items.map((item) => `
      <article class="admin-card">
        <div class="admin-card-title">${escapeHtml(item.task_id)} · ${escapeHtml(item.status)}</div>
        <div class="admin-meta">用户：${escapeHtml(userLabel(item))}</div>
        <div class="admin-meta">类型：${escapeHtml(item.cloth_type)} · 错误：${escapeHtml(item.error_message || '无')}</div>
        ${item.result_source_url ? `<img class="admin-thumb" src="${escapeHtml(item.result_source_url)}" alt="试衣结果">` : ''}
        <button class="danger-btn" type="button" data-delete-task="${item.id}">删除任务</button>
      </article>
    `).join('') || '<div class="admin-card">暂无试衣任务</div>';
  }

  document.querySelectorAll('.admin-tab').forEach((tab) => {
    tab.addEventListener('click', () => {
      document.querySelectorAll('.admin-tab').forEach((item) => item.classList.remove('active'));
      document.querySelectorAll('.admin-panel').forEach((panel) => panel.classList.add('is-hidden'));
      tab.classList.add('active');
      document.getElementById(tab.dataset.panel).classList.remove('is-hidden');
    });
  });

  document.body.addEventListener('click', async (event) => {
    const wardrobeButton = event.target.closest('[data-delete-wardrobe]');
    const taskButton = event.target.closest('[data-delete-task]');
    if (wardrobeButton && confirm('确定删除这个衣橱单品吗？')) {
      await requestJson(`/admin/wardrobe-items/${wardrobeButton.dataset.deleteWardrobe}`, {method: 'DELETE'});
      await loadWardrobe();
    }
    if (taskButton && confirm('确定删除这个试衣任务记录吗？')) {
      await requestJson(`/admin/tryon-tasks/${taskButton.dataset.deleteTask}`, {method: 'DELETE'});
      await loadTasks();
    }
  });

  document.querySelectorAll('[data-refresh]').forEach((button) => {
    button.addEventListener('click', () => {
      if (button.dataset.refresh === 'users') loadUsers();
      if (button.dataset.refresh === 'wardrobe') loadWardrobe();
      if (button.dataset.refresh === 'tasks') loadTasks();
    });
  });

  loadUsers();
  loadWardrobe();
  loadTasks();
}());
```

- [ ] **Step 4: 检查脚本纳入 `admin.html`**

Modify `frontend/scripts/check-frontend-structure.js`:

```javascript
const corePages = [
  'index.html',
  'aiportrait.html',
  'wardrobe.html',
  'upload.html',
  'history.html',
  'colortest.html',
  'login.html',
  'admin.html'
];
```

- [ ] **Step 5: 运行前端检查**

Run:

```powershell
cd D:\Github\ai-match
node frontend\scripts\check-frontend-structure.js
```

Expected: PASS.

- [ ] **Step 6: 提交**

```powershell
git add frontend/pages/admin.html frontend/assets/css/pages/admin.css frontend/assets/js/admin-page.js frontend/scripts/check-frontend-structure.js
git commit -m "新增轻量管理后台页面"
```

## Task 9: 数据库迁移、文档和全量验证

**Files:**
- Modify/Create: `backend/migrations/versions/*.py`
- Modify: `README.md`
- Modify: `backend/README.md`
- Modify: `frontend/README.md`

- [ ] **Step 1: 生成数据库迁移**

Run:

```powershell
cd D:\Github\ai-match\backend
flask --app run.py db migrate -m "增加用户和权限字段"
```

Expected: A new file appears under `backend/migrations/versions/`. It must contain:

- `op.create_table('users', ...)`
- `op.add_column('tryon_tasks', sa.Column('user_id', ...))`
- `op.add_column('wardrobe_items', sa.Column('user_id', ...))`
- indexes for `users.account`, `users.role`, `tryon_tasks.user_id`, `wardrobe_items.user_id`

- [ ] **Step 2: 运行迁移**

Run:

```powershell
cd D:\Github\ai-match\backend
flask --app run.py db upgrade
```

Expected: Command exits 0 and local SQLite schema includes `users`, `tryon_tasks.user_id`, `wardrobe_items.user_id`.

- [ ] **Step 3: 初始化管理员**

After `.env` has `ADMIN_ACCOUNT`, `ADMIN_PASSWORD`, and `ADMIN_NICKNAME`, run:

```powershell
cd D:\Github\ai-match\backend
flask --app run.py create-admin
```

Expected:

```text
管理员已创建：admin@example.com
```

If the account already exists, expected:

```text
管理员已更新：admin@example.com
```

- [ ] **Step 4: 更新 README**

Update `README.md`, `backend/README.md`, `frontend/README.md` with:

```markdown
## 多用户与管理员

- 前端注册和登录调用后端真实接口。
- 登录成功后前端保存访问令牌，普通用户只能访问自己的衣橱和试衣记录。
- 管理员通过 `flask --app run.py create-admin` 初始化。
- 管理后台入口：`http://127.0.0.1:8000/pages/admin.html`
- 管理后台可查看用户、衣橱单品、试衣任务，并删除衣橱单品或任务记录。
```

Update API sections to remove `user_account` from normal frontend usage and document `Authorization: Bearer <token>`.

- [ ] **Step 5: 全量后端测试**

Run:

```powershell
cd D:\Github\ai-match\backend
python -m pytest -q
```

Expected: all tests pass.

- [ ] **Step 6: 全量前端检查**

Run:

```powershell
cd D:\Github\ai-match
node frontend\scripts\check-frontend-structure.js
node -e "const fs=require('fs'); const vm=require('vm'); const path=require('path'); const pageDir=path.join('frontend','pages'); for (const file of fs.readdirSync(pageDir).filter(f=>f.endsWith('.html'))) { const html=fs.readFileSync(path.join(pageDir,file),'utf8'); const re=/<script(?![^>]*src=)[^>]*>([\s\S]*?)<\/script>/g; let m,i=0; while ((m=re.exec(html))) { i++; new vm.Script(m[1], {filename:file+'#script'+i}); } } const jsDir=path.join('frontend','assets','js'); for (const file of fs.readdirSync(jsDir).filter(f=>f.endsWith('.js'))) { new vm.Script(fs.readFileSync(path.join(jsDir,file),'utf8'), {filename:file}); } console.log('frontend JS syntax OK');"
```

Expected:

```text
frontend structure OK
frontend JS syntax OK
```

- [ ] **Step 7: 浏览器冒烟**

Start backend:

```powershell
cd D:\Github\ai-match\backend
python run.py
```

Start frontend:

```powershell
cd D:\Github\ai-match\frontend
python -m http.server 8000
```

Use browser to verify:

- `http://127.0.0.1:8000/pages/login.html` can register a new user.
- New user enters homepage and sees nickname.
- New user can open wardrobe/history/tryon pages without redirect.
- Ordinary user opening `admin.html` sees no permission content.
- Admin user can log in and load user, wardrobe, task panels.

- [ ] **Step 8: Git clean check and final commit**

Run:

```powershell
cd D:\Github\ai-match
git diff --check
git status --short --branch
```

Expected: no whitespace errors. Then commit docs and migration:

```powershell
git add backend/migrations README.md backend/README.md frontend/README.md
git commit -m "完善多用户系统文档和迁移"
```

## Self-Review

- Spec coverage: Tasks 1-2 cover真实用户、密码哈希、token；Tasks 3-4 cover普通用户数据隔离；Task 5 cover管理员接口和管理员初始化；Tasks 6-8 cover前端登录态、业务请求 token、管理后台页面；Task 9 cover迁移、文档和验证。
- 占位内容扫描: 本计划没有开放式占位工作；每个任务都包含文件路径、具体命令、预期结果和关键代码片段。
- Type consistency: Token key is `lookie_access_token`; user key is `lookie_current_user`; frontend helper namespace is `window.AiMatchApi`; backend user ownership field is consistently `user_id`; admin role is consistently `admin`.
