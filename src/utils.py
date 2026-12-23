import re
from pathlib import Path

from fastapi import UploadFile

from src.config import CHUNK_SIZE, EXTRA_MB, TEMPLATES_DIR


def get_max_size() -> int:
    html = (TEMPLATES_DIR / "question.html").read_text(encoding="utf-8")
    total = 0
    for line in html.splitlines():
        if "file_upload(" not in line or "{% macro" in line:
            continue
        mb = re.search("max_mb[ \t]*=[ \t]*([0-9]+)", line)
        if mb:
            total += int(mb.group(1))
    return (total + EXTRA_MB) * 1024 * 1024


def save_upload(file: UploadFile, path: Path, max_mb: int) -> None:
    max_size = max_mb * 1024 * 1024
    total_size = 0
    try:
        with path.open("wb") as buffer:
            while chunk := file.file.read(CHUNK_SIZE):
                total_size += len(chunk)
                if total_size > max_size:
                    raise ValueError(f"Файл {file.filename} превышает {max_mb} МБ")
                buffer.write(chunk)
    except ValueError:
        path.unlink(missing_ok=True)
        raise
