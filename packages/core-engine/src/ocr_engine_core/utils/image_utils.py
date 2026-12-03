"""Shared image and environment utilities."""

from __future__ import annotations

import base64
import mimetypes
import os
from pathlib import Path

import cv2
import numpy as np
from PIL import ExifTags, Image, ImageOps

_EXIF_ORIENTATION_TAG = int(ExifTags.Base.Orientation)
_ROTATE_CW_CODES: dict[int, int] = {
    90: cv2.ROTATE_90_CLOCKWISE,
    180: cv2.ROTATE_180,
    270: cv2.ROTATE_90_COUNTERCLOCKWISE,
}


def encode_file(path: Path) -> str:
    """Encode a file to base64 ASCII string."""
    return base64.b64encode(path.read_bytes()).decode("ascii")


def guess_mime_type(path: Path) -> str:
    """Guess MIME type from filename, defaulting to image/jpeg."""
    mime_type, _ = mimetypes.guess_type(path.name)
    return mime_type or "image/jpeg"


def read_image(path: Path) -> np.ndarray:
    """Read an image using OpenCV (color mode)."""
    buffer = np.frombuffer(path.read_bytes(), dtype=np.uint8)
    image = cv2.imdecode(buffer, cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError(f"No se pudo abrir la imagen: {path}")
    return image


def write_png(path: Path, image: np.ndarray) -> None:
    """Write an image as PNG."""
    ok, encoded = cv2.imencode(".png", image)
    if not ok:
        raise ValueError(f"No se pudo codificar el recorte: {path.name}")
    path.write_bytes(encoded.tobytes())


def normalize_exif_orientation(input_path: Path, output_path: Path) -> bool:
    """Materialize EXIF orientation into real pixels and save without EXIF tags.

    Always writes a clean image to ``output_path`` for downstream consistency.
    Returns ``True`` if a non-identity EXIF Orientation tag (!= 1) was applied.
    """
    with Image.open(input_path) as img:
        exif = img.getexif()
        orientation = exif.get(_EXIF_ORIENTATION_TAG, 1) if exif else 1
        transposed = orientation != 1
        normalized = ImageOps.exif_transpose(img)
        if normalized is img:
            normalized = img.copy()
        else:
            normalized.load()

    output_path.parent.mkdir(parents=True, exist_ok=True)
    if output_path.suffix.lower() == ".png":
        normalized.save(output_path, format="PNG")
    else:
        if normalized.mode != "RGB":
            normalized = normalized.convert("RGB")
        normalized.save(output_path, format="JPEG", quality=95)
    return bool(transposed)


def rotate_image_cw(
    image_path: Path,
    degrees_cw: int,
    output_path: Path | None = None,
) -> Path:
    """Rotate an image deterministically by 0, 90, 180, or 270 degrees clockwise."""
    if isinstance(degrees_cw, bool) or degrees_cw not in (0, 90, 180, 270):
        raise ValueError(
            f"Ángulo de rotación inválido: {degrees_cw!r}. Valores permitidos: 0, 90, 180, 270"
        )

    target = output_path if output_path is not None else image_path
    if degrees_cw == 0:
        if output_path is not None and target.resolve() != image_path.resolve():
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(image_path.read_bytes())
        return target

    image = read_image(image_path)
    rotated = cv2.rotate(image, _ROTATE_CW_CODES[degrees_cw])

    target.parent.mkdir(parents=True, exist_ok=True)
    if target.suffix.lower() == ".png":
        write_png(target, rotated)
    else:
        ok, encoded = cv2.imencode(".jpg", rotated, [int(cv2.IMWRITE_JPEG_QUALITY), 95])
        if not ok:
            raise ValueError(f"No se pudo codificar la imagen rotada: {target.name}")
        target.write_bytes(encoded.tobytes())
    return target


def create_orientation_thumbnail(
    image_path: Path,
    output_path: Path,
    max_side: int = 768,
) -> Path:
    """Create a JPEG thumbnail (longest side <= ``max_side``) for orientation checks."""
    if isinstance(max_side, bool) or max_side < 1:
        raise ValueError(f"max_side debe ser un entero positivo, recibido: {max_side!r}")

    with Image.open(image_path) as img:
        thumb = ImageOps.exif_transpose(img)
        if thumb is img:
            thumb = img.copy()
        else:
            thumb.load()

    if thumb.mode != "RGB":
        thumb = thumb.convert("RGB")
    thumb.thumbnail((max_side, max_side), Image.Resampling.LANCZOS)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    thumb.save(output_path, format="JPEG", quality=85)
    return output_path


def load_dotenv(path: Path) -> None:
    """Load environment variables from a .env file (does not override existing)."""
    if not path.exists():
        return
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


# ---------------------------------------------------------------------------
# API key resolution
# ---------------------------------------------------------------------------

# Single source of truth: provider name → candidate env var names (in priority
# order). Both image utilities and PipelineConfig resolve keys through this.
PROVIDER_API_KEY_ENV_NAMES: dict[str, tuple[str, ...]] = {
    "interfaze": ("INTERFAZE_API_KEY", "INTERFAZE_KEY"),
    "gemini": ("GOOGLE_API_KEY", "GEMINI_API_KEY", "GOOGLE_GENAI_API_KEY"),
    "glm": ("GLM_API_KEY", "ZAI_API_KEY"),
    "docstrange": ("DOCSTRANGE_API_KEY",),
    "qubrid": ("QUBRID_API_KEY",),
    "openrouter": ("OPENROUTER_API_KEY",),
}

# Provider used when an unknown detector name is given (matches legacy behavior).
_DEFAULT_PROVIDER = "interfaze"


def env_names_for_provider(provider: str) -> tuple[str, ...]:
    """Candidate env var names for a provider (falls back to the default)."""
    return PROVIDER_API_KEY_ENV_NAMES.get(
        provider, PROVIDER_API_KEY_ENV_NAMES[_DEFAULT_PROVIDER]
    )


def resolve_provider_api_key(provider: str) -> str | None:
    """Resolve a provider's API key from its candidate env vars."""
    for name in env_names_for_provider(provider):
        value = os.environ.get(name)
        if value:
            return value
    return None


def get_api_key(api_key_env: str | None, detector: str) -> str | None:
    """Resolve an API key from environment variables.

    If ``api_key_env`` is given it takes precedence; otherwise the provider's
    canonical env var names are tried in order.
    """
    if api_key_env:
        return os.environ.get(api_key_env)
    return resolve_provider_api_key(detector)
