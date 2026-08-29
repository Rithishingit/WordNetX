from __future__ import annotations

import time
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, Request, UploadFile
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field

from wordnetx import __version__
from wordnetx.core import workspace
from wordnetx.core.wordnet import (
    analyze_text,
    concept,
    graph,
    installed,
    lexicon_description,
    search,
)


ROOT = Path(__file__).resolve().parents[1]
templates = Jinja2Templates(directory=str(ROOT / "templates"))

app = FastAPI(title="WordNetX", version=__version__)
app.mount("/static", StaticFiles(directory=str(ROOT / "static")), name="static")


class AnalyzeRequest(BaseModel):
    text: str = Field(min_length=1, max_length=50000)


class NoteRequest(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    body: str = Field(min_length=1, max_length=20000)


def page(request: Request, template: str, **context):
    return templates.TemplateResponse(
        request=request,
        name=template,
        context={"request": request, **context},
    )


@app.on_event("startup")
def startup() -> None:
    workspace.init()


@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return page(request, "index.html", title="WordNetX")


@app.get("/explore", response_class=HTMLResponse)
def explore_page(request: Request):
    return page(request, "explore.html", title="Explore")


@app.get("/analyze", response_class=HTMLResponse)
def analyze_page(request: Request):
    return page(request, "analyze.html", title="Analyze")


@app.get("/workspace", response_class=HTMLResponse)
def workspace_page(request: Request):
    return page(request, "workspace.html", title="Workspace")


@app.get("/api/health")
def health():
    return {
        "name": "WordNetX",
        "version": __version__,
        "wordnet": {
            "installed": installed(),
            "lexicon": "oewn:2025",
            "description": lexicon_description() if installed() else None,
        },
    }


@app.get("/api/search")
def api_search(q: str = "", pos: str | None = None):
    if not installed():
        return JSONResponse(
            status_code=503,
            content={
                "error": "wordnet_not_installed",
                "message": "Open English WordNet 2025 is not installed. Run `wordnetx setup`.",
            },
        )

    started = time.perf_counter()
    try:
        results = search(q, pos=pos)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    return {
        "query": q,
        "results": results,
        "elapsed_ms": round((time.perf_counter() - started) * 1000, 2),
    }


@app.get("/api/concept/{synset_id:path}")
def api_concept(synset_id: str):
    if not installed():
        raise HTTPException(status_code=503, detail="WordNet is not installed")
    try:
        return concept(synset_id)
    except Exception as exc:
        raise HTTPException(status_code=404, detail="Concept not found") from exc


@app.get("/api/graph/{synset_id:path}")
def api_graph(synset_id: str, depth: int = 1, limit: int = 24):
    if not installed():
        raise HTTPException(status_code=503, detail="WordNet is not installed")
    try:
        return graph(synset_id, depth=depth, limit=limit)
    except Exception as exc:
        raise HTTPException(status_code=404, detail="Graph root not found") from exc


@app.post("/api/analyze")
def api_analyze(payload: AnalyzeRequest):
    if not installed():
        raise HTTPException(status_code=503, detail="WordNet is not installed")
    started = time.perf_counter()
    result = analyze_text(payload.text)
    result["elapsed_ms"] = round((time.perf_counter() - started) * 1000, 2)
    return result


@app.get("/api/workspace/notes")
def api_notes():
    return {"notes": workspace.list_notes()}


@app.post("/api/workspace/notes")
def api_create_note(payload: NoteRequest):
    return workspace.create_note(payload.title, payload.body)


@app.post("/api/workspace/import")
async def api_import(file: UploadFile = File(...)):
    allowed = {".txt", ".md", ".markdown", ".json", ".csv"}
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in allowed:
        raise HTTPException(status_code=400, detail="Only TXT, Markdown, JSON and CSV files are supported.")

    content_bytes = await file.read()
    if len(content_bytes) > 2_000_000:
        raise HTTPException(status_code=413, detail="Import is limited to 2 MB.")

    try:
        content = content_bytes.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise HTTPException(status_code=400, detail="Import must be UTF-8 text.") from exc

    # JSON is validated but never executed.
    if suffix == ".json":
        import json
        try:
            json.loads(content)
        except json.JSONDecodeError as exc:
            raise HTTPException(status_code=400, detail="Invalid JSON.") from exc

    return workspace.save_import(
        filename=file.filename or "unnamed",
        media_type=file.content_type or "text/plain",
        size_bytes=len(content_bytes),
        content=content,
    )
