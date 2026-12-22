import shutil
import uvicorn
from pathlib import Path
from fastapi import FastAPI, Request, Form, File, UploadFile
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from starlette.concurrency import run_in_threadpool
from urllib.parse import quote
from datetime import datetime

app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

def save_upload(file: UploadFile, path: Path) -> None:
    with path.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

@app.get("/")
async def main():
    return RedirectResponse("/question")

@app.get("/question")
async def question(
    request: Request,
    result: str | None = None
):
    return templates.TemplateResponse(
        name="question.html",
        request=request,
        context={"result": result}
    )

@app.post("/upload")
async def upload(
    category: str = Form(...),
    username: str = Form(...),
    module1: UploadFile = File(...),
    module2: UploadFile = File(...),
    module22: UploadFile = File(...),
    module3: str = Form(...),
    module4: UploadFile = File(...),
    module5: UploadFile = File(...),
    module6: UploadFile = File(...),
):
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    name = "".join(c for c in username if c.isalnum() or c in (" ", "_", "-")).strip()
    dir = Path("uploads") / category / name.replace(" ", "_")
    await run_in_threadpool(dir.mkdir, parents=True, exist_ok=True)

    files = [ module1, module2, module22, module4, module5, module6 ]
    for index, file in enumerate(files, start=1):
        if file.filename:
            clean_name = Path(file.filename).name
            file_path = dir / f"{index}_{clean_name}"
            await run_in_threadpool(save_upload, file, file_path)

    await run_in_threadpool(
        (dir / f"{stamp}_module3.txt").write_text, module3, encoding="utf-8"
    )

    return RedirectResponse(f"/question?result={quote('Данные сохранены')}", status_code=303)

if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
