import io

import pytest
from werkzeug.datastructures import FileStorage

from app.utils.file_validate import validate_image_file


def make_file(filename, content=b"123456", content_type="image/png"):
    return FileStorage(
        stream=io.BytesIO(content),
        filename=filename,
        content_type=content_type,
    )


def test_validate_image_file_accepts_png():
    file = make_file("person.png")

    assert validate_image_file(file, max_mb=5) is None


def test_validate_image_file_rejects_missing_file():
    with pytest.raises(ValueError, match="请上传人物图片"):
        validate_image_file(None, label="人物图片", max_mb=5)


def test_validate_image_file_rejects_unsupported_extension():
    file = make_file("person.gif")

    with pytest.raises(ValueError, match="仅支持"):
        validate_image_file(file, max_mb=5)


def test_validate_image_file_rejects_oversized_file():
    file = make_file("person.png", content=b"x" * (6 * 1024 * 1024))

    with pytest.raises(ValueError, match="不能超过 5MB"):
        validate_image_file(file, max_mb=5)
