import asyncio
import sys
import shutil
from fastapi import FastAPI, Form
from fastapi.responses import HTMLResponse, StreamingResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from fastapi.requests import Request
from config_loader import get_downloads_dir, get_beets_config_file, get_beets_extra_params

app = FastAPI()
templates = Jinja2Templates(directory="templates")


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.post("/run")
async def run(url: str = Form(...)):
    async def stream_output():
        process = await asyncio.create_subprocess_exec(
            sys.executable, "downloader/main.py", url,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.STDOUT,
        )
        async for chunk in process.stdout:
            yield chunk
        await process.wait()

    return StreamingResponse(stream_output(), media_type="text/plain; charset=utf-8")


@app.post("/import")
async def import_music():
    async def stream_output():
        process = await asyncio.create_subprocess_exec(
            "beet", "-c", str(get_beets_config_file()), "import", str(get_downloads_dir()),
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.STDOUT,
        )
        async for chunk in process.stdout:
            yield chunk
        await process.wait()


@app.post("/delete")
async def delete_downloads():
    try:
        downloads_dir = get_downloads_dir()
        if downloads_dir.exists():
            for item in downloads_dir.iterdir():
                if item.is_file():
                    item.unlink()
                elif item.is_dir():
                    shutil.rmtree(item)
        return JSONResponse({"status": "success", "message": "Downloads deleted"})
    except Exception as e:
        return JSONResponse({"status": "error", "message": str(e)}, status_code=500)
    return StreamingResponse(stream_output(), media_type="text/plain; charset=utf-8")
