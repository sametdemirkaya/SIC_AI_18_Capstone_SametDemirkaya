"""FastAPI uygulaması: /api uç noktaları ve statik arayüz tek serviste (TRD §1)."""

from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

WEB_DIR = Path(__file__).resolve().parent.parent / "web"

app = FastAPI(title="Dijital Risk Paneli")
app.mount("/static", StaticFiles(directory=WEB_DIR), name="static")


@app.get("/api/health")
def health() -> dict[str, str]:
    """Render sağlık kontrolü ve demo öncesi uyandırma için."""
    return {"status": "ok"}


@app.get("/", include_in_schema=False)
def index() -> FileResponse:
    """Tek sayfalık arayüzü döndürür."""
    return FileResponse(WEB_DIR / "index.html")
