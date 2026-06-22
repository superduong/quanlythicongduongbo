"""Image compression for worklog uploads."""

from io import BytesIO

from PIL import Image


def compress_image(content: bytes, max_width: int = 1920, quality: int = 85) -> tuple[bytes, bytes]:
    """Return (full_image, thumbnail) as JPEG bytes."""
    img = Image.open(BytesIO(content))
    if img.mode in ("RGBA", "P"):
        img = img.convert("RGB")

    if img.width > max_width:
        ratio = max_width / img.width
        new_size = (max_width, int(img.height * ratio))
        img = img.resize(new_size, Image.Resampling.LANCZOS)

    full_buf = BytesIO()
    img.save(full_buf, format="JPEG", quality=quality, optimize=True)
    full_bytes = full_buf.getvalue()

    thumb = img.copy()
    thumb.thumbnail((320, 320), Image.Resampling.LANCZOS)
    thumb_buf = BytesIO()
    thumb.save(thumb_buf, format="JPEG", quality=75, optimize=True)

    return full_bytes, thumb_buf.getvalue()
