import warnings
from io import BytesIO

from PIL import Image, ImageOps, UnidentifiedImageError

from app.core.config import settings


class InvalidReportPhoto(ValueError):
    """The supplied photo could not be safely stored."""


def normalize_report_photo(content: bytes) -> bytes:
    """Return a small, metadata-free JPEG for authorized case review."""
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            with Image.open(BytesIO(content), formats=("JPEG", "PNG", "WEBP")) as source:
                if source.width * source.height > min(settings.MAX_IMAGE_PIXELS, 16_000_000):
                    raise InvalidReportPhoto("The evidence photo exceeds the allowed pixel count.")
                image = ImageOps.exif_transpose(source).convert("RGB")
                image.thumbnail((1280, 1280))
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError, Image.DecompressionBombWarning) as exc:
        raise InvalidReportPhoto("Use a readable JPG, PNG, or WEBP image within the allowed size.") from exc

    output = BytesIO()
    # Copy pixels to a fresh canvas so saved bytes never retain source metadata.
    sanitized = Image.new("RGB", image.size)
    sanitized.paste(image)
    sanitized.save(output, format="JPEG", quality=76, optimize=True)
    if output.tell() > 350_000:
        raise InvalidReportPhoto("The evidence photo is too detailed to store. Use a smaller image.")
    return output.getvalue()
