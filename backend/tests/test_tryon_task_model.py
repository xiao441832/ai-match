from app.extensions import db
from app.models import TryonTask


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
    assert saved.to_dict()["result_source_url"] is None
