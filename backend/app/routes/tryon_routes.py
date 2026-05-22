import requests
from flask import Blueprint, Response, current_app, jsonify, request, stream_with_context

from app.extensions import db
from app.models import TryonTask, WardrobeItem
from app.services.bailian_tryon_service import create_tryon_task, query_tryon_task
from app.services.oss_service import upload_image_to_oss
from app.utils.file_validate import validate_image_file

tryon_bp = Blueprint("tryon", __name__)

VALID_CLOTH_TYPES = {"top", "bottom", "dress"}
FINAL_STATUSES = {"SUCCEEDED", "FAILED"}


def _json_error(message, status_code):
    return jsonify({"error": message}), status_code


def _history_limit():
    raw_limit = request.args.get("limit", "30")
    try:
        limit = int(raw_limit)
    except ValueError:
        limit = 30
    return max(1, min(limit, 100))


@tryon_bp.post("/tryon")
def create_tryon():
    person_file = request.files.get("person_image")
    garment_file = request.files.get("garment_image")
    cloth_type = request.form.get("cloth_type", "").strip()
    user_account = request.form.get("user_account", "").strip() or None
    wardrobe_item_id = request.form.get("wardrobe_item_id", "").strip()

    try:
        validate_image_file(person_file, label="人物图片", max_mb=current_app.config["MAX_IMAGE_MB"])
        if not wardrobe_item_id:
            validate_image_file(garment_file, label="衣服图片", max_mb=current_app.config["MAX_IMAGE_MB"])
    except ValueError as exc:
        return _json_error(str(exc), 400)

    wardrobe_item = None
    if wardrobe_item_id:
        try:
            wardrobe_item = db.session.get(WardrobeItem, int(wardrobe_item_id))
        except ValueError:
            wardrobe_item = None
        if not wardrobe_item:
            return _json_error("衣橱单品不存在", 404)
        if wardrobe_item.user_account and wardrobe_item.user_account != user_account:
            return _json_error("只能使用自己的衣橱单品", 403)
        cloth_type = cloth_type or wardrobe_item.category

    if cloth_type not in VALID_CLOTH_TYPES:
        return _json_error("服装类型只能选择 top、bottom 或 dress", 400)

    try:
        person_oss_url = upload_image_to_oss(person_file, "persons")
        garment_oss_url = (
            wardrobe_item.image_oss_url
            if wardrobe_item
            else upload_image_to_oss(garment_file, "garments")
        )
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


@tryon_bp.get("/tryon/history")
def list_tryon_history():
    user_account = request.args.get("user_account", "").strip()
    query = TryonTask.query
    if user_account:
        query = query.filter_by(user_account=user_account)

    tasks = (
        query.order_by(TryonTask.created_at.desc(), TryonTask.id.desc())
        .limit(_history_limit())
        .all()
    )

    return jsonify({"items": [task.to_dict() for task in tasks]})


@tryon_bp.get("/tryon/<task_id>")
def get_tryon(task_id):
    task = TryonTask.query.filter_by(bailian_task_id=task_id).first()
    if not task:
        return _json_error("任务不存在", 404)

    if task.status not in FINAL_STATUSES:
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
    headers = {"Content-Disposition": f"attachment; filename=tryon-{task_id}.png"}

    return Response(
        stream_with_context(upstream.iter_content(chunk_size=8192)),
        content_type=content_type,
        headers=headers,
    )
