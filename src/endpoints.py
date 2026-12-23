import shutil
from datetime import datetime
from pathlib import Path
from urllib.parse import quote

from fastapi import APIRouter, Request, UploadFile
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from starlette.concurrency import run_in_threadpool

from src.config import FALLBACK_MAX_MB, TEMPLATES_DIR, UPLOADS_DIR
from src.utils import get_max_size, save_upload

router = APIRouter()
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))

MAX_SIZE = get_max_size()


@router.get("/")
async def main_redirect():
    return RedirectResponse("/question")


@router.get("/question")
async def question(request: Request, result: str | None = None, error: bool = False):
    return templates.TemplateResponse(
        name="question.html",
        request=request,
        context={"result": result, "error": error},
    )


@router.post("/upload", max_body_size=MAX_SIZE)
async def upload(request: Request):
    form = await request.form()
    username = str(form.get("username", "")).strip()
    category = str(form.get("category", "")).strip()

    if not username or not category:
        return RedirectResponse(
            f"/question?result={quote('Укажите группу и ФИО')}&error=1",
            status_code=303,
        )

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    name = "".join(c for c in username if c.isalnum() or c in (" ", "_", "-")).strip()
    dir = UPLOADS_DIR / category / name.replace(" ", "_") / stamp
    await run_in_threadpool(dir.mkdir, parents=True, exist_ok=True)

    files: list[tuple[str, UploadFile, int]] = []
    print(form.items())
    for key, value in form.items():
        if key.endswith("_max"):
            continue
        if not hasattr(value, "filename"):
            continue
        try:
            max_mb = int(form.get(f"{key}_max") or FALLBACK_MAX_MB)
        except (TypeError, ValueError):
            max_mb = FALLBACK_MAX_MB
        files.append((key, value, max_mb))

    try:
        for module, file, max_mb in files:
            if file and file.filename:
                clean_name = Path(file.filename).name
                file_path = dir / f"{module}_{clean_name}"
                await run_in_threadpool(save_upload, file, file_path, max_mb)
    except ValueError as e:
        shutil.rmtree(dir, ignore_errors=True)
        return RedirectResponse(
            f"/question?result={quote(str(e))}&error=1", status_code=303
        )

    return RedirectResponse(
        f"/question?result={quote('Данные сохранены')}", status_code=303
    )
