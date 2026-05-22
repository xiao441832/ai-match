from datetime import datetime, timezone

from app.extensions import db


def utc_now():
    return datetime.now(timezone.utc)


def format_datetime(value):
    if value is None:
        return None
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return value.isoformat()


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
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utc_now)
    updated_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=utc_now,
        onupdate=utc_now,
    )

    def to_dict(self):
        return {
            "task_id": self.bailian_task_id,
            "status": self.status,
            "result_source_url": self.result_source_url,
            "error_message": self.error_message,
            "cloth_type": self.cloth_type,
            "created_at": format_datetime(self.created_at),
            "updated_at": format_datetime(self.updated_at),
        }
