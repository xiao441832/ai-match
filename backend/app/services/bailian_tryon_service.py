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
    return {
        "task_id": output.get("task_id", task_id),
        "status": output.get("task_status", "UNKNOWN"),
        "result_source_url": output.get("image_url"),
        "error_message": output.get("message"),
        "error_code": output.get("code"),
    }
