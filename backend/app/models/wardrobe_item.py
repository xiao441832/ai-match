import json

from app.extensions import db
from app.models.tryon_task import format_datetime, utc_now


class WardrobeItem(db.Model):
    __tablename__ = "wardrobe_items"

    id = db.Column(db.Integer, primary_key=True)
    user_account = db.Column(db.String(128), nullable=True, index=True)
    item_name = db.Column(db.String(128), nullable=False, default="未命名单品")
    category = db.Column(db.String(20), nullable=False, index=True)
    image_oss_url = db.Column(db.Text, nullable=False)
    tags_json = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utc_now)
    updated_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=utc_now,
        onupdate=utc_now,
    )

    @property
    def tags(self):
        if not self.tags_json:
            return []
        try:
            value = json.loads(self.tags_json)
        except json.JSONDecodeError:
            return []
        return value if isinstance(value, list) else []

    @tags.setter
    def tags(self, value):
        self.tags_json = json.dumps(value or [], ensure_ascii=False)

    def to_dict(self):
        return {
            "id": self.id,
            "user_account": self.user_account,
            "item_name": self.item_name,
            "category": self.category,
            "image_oss_url": self.image_oss_url,
            "tags": self.tags,
            "created_at": format_datetime(self.created_at),
            "updated_at": format_datetime(self.updated_at),
        }
