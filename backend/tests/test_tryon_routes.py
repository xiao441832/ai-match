import io

from app.extensions import db
from app.models import TryonTask


def image_tuple(name):
    return (io.BytesIO(b"fake-image"), name)


def test_create_tryon_task_validates_required_files(client):
    response = client.post("/api/tryon", data={"cloth_type": "top"})

    assert response.status_code == 400
    assert "请上传人物图片" in response.get_json()["error"]


def test_create_tryon_task_rejects_invalid_cloth_type(client):
    response = client.post(
        "/api/tryon",
        data={
            "person_image": image_tuple("person.png"),
            "garment_image": image_tuple("garment.png"),
            "cloth_type": "coat",
        },
        content_type="multipart/form-data",
    )

    assert response.status_code == 400
    assert "服装类型" in response.get_json()["error"]


def test_create_tryon_task_returns_task_id(client, monkeypatch):
    monkeypatch.setattr(
        "app.routes.tryon_routes.upload_image_to_oss",
        lambda file, folder: f"https://oss.example/{folder}.png",
    )
    monkeypatch.setattr(
        "app.routes.tryon_routes.create_tryon_task",
        lambda person_url, garment_url, cloth_type: {
            "task_id": "task-001",
            "status": "PENDING",
        },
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
    body = response.get_json()
    assert body["task_id"] == "task-001"
    assert body["status"] == "PENDING"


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


def test_list_tryon_history_filters_by_user_and_orders_newest_first(client, app):
    old_task = TryonTask(
        user_account="demo",
        bailian_task_id="task-old",
        cloth_type="top",
        person_oss_url="https://oss.example/person-old.png",
        garment_oss_url="https://oss.example/top-old.png",
        status="SUCCEEDED",
        result_source_url="https://result.example/old.png",
    )
    new_task = TryonTask(
        user_account="demo",
        bailian_task_id="task-new",
        cloth_type="dress",
        person_oss_url="https://oss.example/person-new.png",
        garment_oss_url="https://oss.example/dress-new.png",
        status="FAILED",
        error_message="图片不够清晰",
    )
    other_task = TryonTask(
        user_account="other",
        bailian_task_id="task-other",
        cloth_type="bottom",
        person_oss_url="https://oss.example/person-other.png",
        garment_oss_url="https://oss.example/bottom-other.png",
        status="SUCCEEDED",
    )
    db.session.add_all([old_task, new_task, other_task])
    db.session.commit()

    response = client.get("/api/tryon/history?user_account=demo&limit=10")

    assert response.status_code == 200
    body = response.get_json()
    task_ids = [item["task_id"] for item in body["items"]]
    assert task_ids == ["task-new", "task-old"]
    assert body["items"][0]["error_message"] == "图片不够清晰"
    assert "created_at" in body["items"][0]
    assert "person_oss_url" not in body["items"][0]
