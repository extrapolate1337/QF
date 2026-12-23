from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
TEMPLATES_DIR = BASE_DIR / "templates"
STATIC_DIR = BASE_DIR / "static"
UPLOADS_DIR = BASE_DIR.parent / "uploads"

CHUNK_SIZE = 1024 * 1024 * 2
FALLBACK_MAX_MB = 20
EXTRA_MB = 5
