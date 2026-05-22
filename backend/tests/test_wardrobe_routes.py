import io

from app.extensions import db
from app.models import WardrobeItem


def image_tuple(name):
    return (io.BytesIO(b"fake-image"), name)


def test_create_wardrobe_item_uploads_image_and_saves_record(client, monkeypatch):
    monkeypatch.setattr(
        "app.routes.wardrobe_routes.upload_image_to_oss",
        lambda file, folder: f"https://oss.example/{folder}.png",
    )

    response = client.post(
        "/api/wardrobe/items",
        data={
            "garment_image": image_tuple("shirt.png"),
            "item_name": "粉色衬衫",
            "category": "top",
            "tags": '["通勤", "粉白"]',
            "user_account": "demo",
        },
        content_type="multipart/form-data",
    )

    assert response.status_code == 201
    body = response.get_json()
    assert body["item"]["item_name"] == "粉色衬衫"
    assert body["item"]["category"] == "top"
    assert body["item"]["tags"] == ["通勤", "粉白"]
    assert body["item"]["image_oss_url"] == "https://oss.example/wardrobe.png"


def test_list_wardrobe_items_filters_by_user(client, app):
    db.session.add_all(
        [
            WardrobeItem(
                user_account="demo",
                item_name="白衬衫",
                category="top",
                image_oss_url="https://oss.example/top.png",
            ),
            WardrobeItem(
                user_account="other",
                item_name="半裙",
                category="bottom",
                image_oss_url="https://oss.example/bottom.png",
            ),
        ]
    )
    db.session.commit()

    response = client.get("/api/wardrobe/items?user_account=demo")

    assert response.status_code == 200
    body = response.get_json()
    assert len(body["items"]) == 1
    assert body["items"][0]["item_name"] == "白衬衫"


def test_delete_wardrobe_item_removes_record(client, app):
    item = WardrobeItem(
        user_account="demo",
        item_name="连衣裙",
        category="dress",
        image_oss_url="https://oss.example/dress.png",
    )
    db.session.add(item)
    db.session.commit()

    response = client.delete(f"/api/wardrobe/items/{item.id}?user_account=demo")

    assert response.status_code == 200
    assert WardrobeItem.query.count() == 0


def test_delete_wardrobe_item_rejects_other_user(client, app):
    item = WardrobeItem(
        user_account="demo",
        item_name="连衣裙",
        category="dress",
        image_oss_url="https://oss.example/dress.png",
    )
    db.session.add(item)
    db.session.commit()

    response = client.delete(f"/api/wardrobe/items/{item.id}?user_account=other")

    assert response.status_code == 403
    assert WardrobeItem.query.count() == 1
