# AI Virtual Try-On Phase One Design

## Goal

Build a real first-phase AI virtual try-on workflow for the existing pink-and-white mobile HTML project. The first phase upgrades `aiportrait.html` from a local canvas demo to a Flask API backed by MySQL, Alibaba Cloud OSS, and Alibaba Cloud Model Studio `aitryon-plus`.

## Scope

This phase includes:

- A Flask backend under `backend/`.
- MySQL persistence through Flask-SQLAlchemy.
- OSS upload for the user person image and garment image.
- `aitryon-plus` asynchronous task creation and polling.
- `aiportrait.html` changes for selecting a person image, garment image, and garment type.
- Frontend polling every 5 seconds until the task succeeds or fails.
- Displaying the model output image when the task succeeds.
- A download button that saves the generated image to the user's local machine through a backend download proxy.

This phase does not include:

- Real backend login, JWT, or session management.
- Uploading the generated result image to OSS.
- Saving the generated result image on the backend filesystem.
- Full wardrobe, history, or upload page database migration.
- Admin dashboards, payment, quota, moderation, or batch generation.

## User-Facing Workflow

1. The user opens `aiportrait.html`.
2. The page keeps the current mobile pink-and-white rounded visual style.
3. The user chooses a person image.
4. The user chooses a garment image.
5. The user selects one garment type: `top`, `bottom`, or `dress`.
6. The user clicks `AI 生成试穿效果`.
7. The frontend sends `POST /api/tryon` as `multipart/form-data`.
8. The backend uploads both input images to OSS and gets public URLs.
9. The backend creates an `aitryon-plus` task.
10. The backend saves the task record to MySQL and returns `task_id`.
11. The frontend calls `GET /api/tryon/{task_id}` every 5 seconds.
12. While the task is `PENDING` or `RUNNING`, the page shows a generating state.
13. When the task is `SUCCEEDED`, the page displays `result_source_url` and a download button.
14. When the task is `FAILED`, the page displays the error reason.
15. The download button calls `GET /api/tryon/{task_id}/download`, which streams the model result back with an attachment filename. The backend does not persist the generated image.

## Backend Directory Structure

```text
backend/
  app/
    __init__.py
    config.py
    extensions.py
    models/
      __init__.py
      tryon_task.py
    routes/
      __init__.py
      tryon_routes.py
    services/
      oss_service.py
      bailian_tryon_service.py
    utils/
      file_validate.py
  migrations/
  run.py
  requirements.txt
  .env.example
```

## Backend Responsibilities

### `app/__init__.py`

Creates the Flask app through an app factory, loads configuration, initializes extensions, and registers API routes.

### `app/config.py`

Reads all configuration from environment variables. API keys, OSS secrets, MySQL password, and Model Studio credentials must only exist in `.env` on the backend.

### `app/extensions.py`

Defines shared extension instances:

- `db = SQLAlchemy()`
- `migrate = Migrate()`
- `cors = CORS()`

### `app/models/tryon_task.py`

Defines the `TryonTask` SQLAlchemy model. It stores task metadata only, not generated image files.

### `app/services/oss_service.py`

Uploads validated input images to OSS. It returns public HTTPS URLs usable by `aitryon-plus`.

### `app/services/bailian_tryon_service.py`

Creates and queries asynchronous `aitryon-plus` tasks. It maps backend garment type values into the request body expected by Alibaba Cloud Model Studio.

### `app/routes/tryon_routes.py`

Defines:

- `POST /api/tryon`
- `GET /api/tryon/<task_id>`
- `GET /api/tryon/<task_id>/download`

### `app/utils/file_validate.py`

Validates file presence, extension, MIME family, and size before any OSS upload.

## Database Model

Table name: `tryon_tasks`

Fields:

- `id`: integer primary key.
- `user_account`: string, nullable. Uses the current frontend localStorage account in phase one.
- `bailian_task_id`: string, unique, indexed, not null.
- `cloth_type`: enum-like string, one of `top`, `bottom`, `dress`.
- `person_oss_url`: text, not null.
- `garment_oss_url`: text, not null.
- `status`: string, one of `PENDING`, `RUNNING`, `SUCCEEDED`, `FAILED`.
- `result_source_url`: text, nullable. Stores the model result URL only.
- `error_message`: text, nullable.
- `created_at`: datetime.
- `updated_at`: datetime.

No generated result image file is stored in MySQL, OSS, or the backend filesystem in phase one.

## API Contract

### `POST /api/tryon`

Request content type: `multipart/form-data`

Fields:

- `person_image`: image file, required.
- `garment_image`: image file, required.
- `cloth_type`: required, one of `top`, `bottom`, `dress`.
- `user_account`: optional string, copied from the current demo login state.

Success response:

```json
{
  "task_id": "bailian-task-id",
  "status": "PENDING"
}
```

Validation error response:

```json
{
  "error": "请上传人物图片和衣服图片"
}
```

### `GET /api/tryon/{task_id}`

Success response while processing:

```json
{
  "task_id": "bailian-task-id",
  "status": "RUNNING",
  "result_source_url": null,
  "error_message": null
}
```

Success response after generation:

```json
{
  "task_id": "bailian-task-id",
  "status": "SUCCEEDED",
  "result_source_url": "https://model-output-url.example/result.png",
  "error_message": null
}
```

Failed response:

```json
{
  "task_id": "bailian-task-id",
  "status": "FAILED",
  "result_source_url": null,
  "error_message": "模型生成失败原因"
}
```

### `GET /api/tryon/{task_id}/download`

Streams the generated image to the browser as an attachment. The backend fetches `result_source_url` at request time and forwards the image bytes. The backend does not save the generated file.

Download behavior:

- Return `404` when the task does not exist.
- Return `409` when the task has not succeeded.
- Return `502` when the result URL cannot be fetched.
- Return `Content-Disposition: attachment; filename=tryon-{task_id}.png`.

## Frontend Design

`aiportrait.html` keeps the current styling and replaces the canvas simulation with real API calls.

Changes:

- Store the selected `File` object for the person image.
- Store the selected `File` object for the garment image.
- Add a compact three-option garment type selector: `上装`, `下装`, `连衣裙`.
- On submit, build `FormData`.
- Disable the generate button while a task is being created or polled.
- Show `PENDING` and `RUNNING` as `生成中`.
- Poll every 5 seconds.
- Stop polling on `SUCCEEDED`, `FAILED`, request errors, or retry.
- On success, set `resultImg.src = result_source_url`.
- Show a download button that links to `/api/tryon/{task_id}/download`.

The frontend must not contain API keys, OSS secrets, or Model Studio credentials.

## Error Handling

Backend validation catches:

- Missing person image.
- Missing garment image.
- Invalid garment type.
- Unsupported extension.
- Oversized file.
- OSS upload failure.
- Model task creation failure.
- Model task query failure.
- Result download fetch failure.

Frontend displays readable Chinese messages and keeps the user in the same page.

## Configuration

`.env` will contain:

```text
FLASK_ENV=development
FLASK_DEBUG=1
SECRET_KEY=replace-me

MYSQL_HOST=127.0.0.1
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=replace-me
MYSQL_DATABASE=ai_match

OSS_ACCESS_KEY_ID=replace-me
OSS_ACCESS_KEY_SECRET=replace-me
OSS_ENDPOINT=oss-cn-hangzhou.aliyuncs.com
OSS_BUCKET=replace-me
OSS_PUBLIC_BASE_URL=https://replace-me.oss-cn-hangzhou.aliyuncs.com
OSS_UPLOAD_PREFIX=ai-match/tryon-inputs

BAILIAN_API_KEY=replace-me
BAILIAN_TRYON_MODEL=aitryon-plus
BAILIAN_BASE_URL=https://dashscope.aliyuncs.com/api/v1/services/aigc/image2image/image-synthesis

MAX_IMAGE_MB=10
ALLOWED_ORIGINS=http://127.0.0.1:5500,http://localhost:5500,http://127.0.0.1:8000,http://localhost:8000
```

## Local Startup Expectations

Windows 11 local development will use:

- Python virtual environment under `backend/.venv`.
- `pip install -r requirements.txt`.
- A local MySQL database named `ai_match`.
- `.env` copied from `.env.example`.
- Flask migrations or `db.create_all()` for initial local table creation.
- A static frontend server such as VS Code Live Server, `python -m http.server`, or direct file opening if CORS origin is configured accordingly.

## Self-Review

- The scope is limited to `aiportrait.html` and a first-phase backend API.
- Input images are uploaded to OSS.
- Generated model output is not stored in OSS or the backend filesystem.
- API keys and secrets are backend-only.
- The backend records task metadata in MySQL.
- Polling and local download are covered.
- No second-phase login, wardrobe migration, or generated-result persistence is included.
