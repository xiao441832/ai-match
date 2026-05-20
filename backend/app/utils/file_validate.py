ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "webp", "bmp", "heic"}


def _extension(filename):
    if not filename or "." not in filename:
        return ""
    return filename.rsplit(".", 1)[1].lower()


def validate_image_file(file, label="图片", max_mb=5):
    if file is None or not file.filename:
        raise ValueError(f"请上传{label}")

    ext = _extension(file.filename)
    if ext not in ALLOWED_EXTENSIONS:
        allowed = "、".join(sorted(ALLOWED_EXTENSIONS))
        raise ValueError(f"{label}格式不支持，仅支持 {allowed}")

    file.stream.seek(0, 2)
    size = file.stream.tell()
    file.stream.seek(0)

    max_bytes = max_mb * 1024 * 1024
    if size > max_bytes:
        raise ValueError(f"{label}不能超过 {max_mb}MB")

    return None
