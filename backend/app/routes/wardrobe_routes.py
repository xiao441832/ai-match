import json

from flask import Blueprint, current_app, jsonify, request

from app.extensions import db
from app.models import WardrobeItem
from app.services.oss_service import upload_image_to_oss
from app.utils.file_validate import validate_image_file

wardrobe_bp = Blueprint("wardrobe", __name__)

VALID_CATEGORIES = {"top", "bottom", "dress"}


def _json_error(message, status_code):
    return jsonify({"error": message}), status_code


def _parse_tags(raw_tags):
    if not raw_tags:
        return []
    try:
        value = json.loads(raw_tags)
    except json.JSONDecodeError:
        return []
    if not isinstance(value, list):
        return []
    return [str(item).strip() for item in value if str(item).strip()]


@wardrobe_bp.post("/wardrobe/items")
def create_wardrobe_item():
    garment_file = request.files.get("garment_image")
    category = request.form.get("category", "").strip()
    user_account = request.form.get("user_account", "").strip() or None
    item_name = request.form.get("item_name", "").strip() or "未命名单品"

    try:
        validate_image_file(garment_file, label="衣服图片", max_mb=current_app.config["MAX_IMAGE_MB"])
    except ValueError as exc:
        return _json_error(str(exc), 400)

    if category not in VALID_CATEGORIES:
        return _json_error("服装类型只能选择 top、bottom 或 dress", 400)

    try:
        image_oss_url = upload_image_to_oss(garment_file, "wardrobe")
    except Exception as exc:
        return _json_error(str(exc), 502)

    item = WardrobeItem(
        user_account=user_account,
        item_name=item_name,
        category=category,
        image_oss_url=image_oss_url,
    )
    item.tags = _parse_tags(request.form.get("tags", ""))
    db.session.add(item)
    db.session.commit()

    return jsonify({"item": item.to_dict()}), 201


@wardrobe_bp.get("/wardrobe/items")
def list_wardrobe_items():
    user_account = request.args.get("user_account", "").strip()
    query = WardrobeItem.query
    if user_account:
        query = query.filter_by(user_account=user_account)

    items = query.order_by(WardrobeItem.created_at.desc(), WardrobeItem.id.desc()).all()
    return jsonify({"items": [item.to_dict() for item in items]})


@wardrobe_bp.delete("/wardrobe/items/<int:item_id>")
def delete_wardrobe_item(item_id):
    user_account = request.args.get("user_account", "").strip() or None
    item = db.session.get(WardrobeItem, item_id)
    if not item:
        return _json_error("衣橱单品不存在", 404)
    if item.user_account and item.user_account != user_account:
        return _json_error("只能删除自己的衣橱单品", 403)

    db.session.delete(item)
    db.session.commit()
    return jsonify({"ok": True})
