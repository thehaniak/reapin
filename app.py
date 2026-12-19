import asyncio
import sys
import shutil
from pathlib import Path
from fastapi import FastAPI, Form
from fastapi.responses import HTMLResponse, StreamingResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from fastapi.requests import Request
from config_loader import get_downloads_dir, get_beets_config_file, get_beets_database

app = FastAPI()
templates = Jinja2Templates(directory="templates")


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={"request": request},
    )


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
            stdin=asyncio.subprocess.DEVNULL,
        )
        async for chunk in process.stdout:
            yield chunk
        await process.wait()

    return StreamingResponse(stream_output(), media_type="text/plain; charset=utf-8")


@app.post("/list")
async def list_downloads():
    try:
        downloads_dir = get_downloads_dir()
        tree_lines = []

        if downloads_dir.exists():
            tree_lines.append(f"{downloads_dir.name}/")

            # Get first level directories
            first_level = sorted([d for d in downloads_dir.iterdir() if d.is_dir()])

            for i, first_dir in enumerate(first_level):
                is_last_first = i == len(first_level) - 1
                prefix_first = "└── " if is_last_first else "├── "
                tree_lines.append(f"{prefix_first}{first_dir.name}/")

                # Get second level directories
                second_level = sorted([d for d in first_dir.iterdir() if d.is_dir()])

                for j, second_dir in enumerate(second_level):
                    is_last_second = j == len(second_level) - 1
                    prefix_sub = "    " if is_last_first else "│   "
                    prefix_second = "└── " if is_last_second else "├── "
                    # Count files in second level directory
                    file_count = sum(1 for p in second_dir.rglob('*') if p.is_file())
                    tree_lines.append(f"{prefix_sub}{prefix_second}{second_dir.name}/ ({file_count})")

        tree_output = "\n".join(tree_lines) if tree_lines else "No directories found."
        return JSONResponse({"status": "success", "tree": tree_output})
    except Exception as e:
        return JSONResponse({"status": "error", "message": str(e)}, status_code=500)


@app.post("/list-imports")
async def list_imports():
    try:
        imports_dir = Path("/opt/reapin/import")
        tree_lines = []

        if imports_dir.exists():
            tree_lines.append(f"{imports_dir.name}/")

            # Get first level directories
            first_level = sorted([d for d in imports_dir.iterdir() if d.is_dir()])

            for i, first_dir in enumerate(first_level):
                is_last_first = i == len(first_level) - 1
                prefix_first = "└── " if is_last_first else "├── "
                tree_lines.append(f"{prefix_first}{first_dir.name}/")

                # Get second level directories
                second_level = sorted([d for d in first_dir.iterdir() if d.is_dir()])

                for j, second_dir in enumerate(second_level):
                    is_last_second = j == len(second_level) - 1
                    prefix_sub = "    " if is_last_first else "│   "
                    prefix_second = "└── " if is_last_second else "├── "
                    # Count files in second level directory
                    file_count = sum(1 for p in second_dir.rglob('*') if p.is_file())
                    tree_lines.append(f"{prefix_sub}{prefix_second}{second_dir.name}/ ({file_count})")

        tree_output = "\n".join(tree_lines) if tree_lines else "No directories found."
        return JSONResponse({"status": "success", "tree": tree_output})
    except Exception as e:
        return JSONResponse({"status": "error", "message": str(e)}, status_code=500)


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


@app.post("/delete-database")
async def delete_database():
    try:
        db_path = get_beets_database()
        if db_path.exists():
            db_path.unlink()
        return JSONResponse({"status": "success", "message": "Database deleted"})
    except Exception as e:
        return JSONResponse({"status": "error", "message": str(e)}, status_code=500)
