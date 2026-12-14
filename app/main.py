"""FastAPI uygulaması: /api uç noktaları ve statik arayüz tek serviste (TRD §1)."""

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from app import artifacts
from app.api import router

WEB_DIR = Path(__file__).resolve().parent.parent / "web"


@asynccontextmanager
async def lifespan(_: FastAPI):
    artifacts.load()  # model ve test verisi açılışta bir kez belleğe alınır
    yield


app = FastAPI(title="Dijital Risk Paneli", lifespan=lifespan)
app.mount("/static", StaticFiles(directory=WEB_DIR), name="static")
app.include_router(router)


@app.exception_handler(RequestValidationError)
async def validation_error(_: Request, exc: RequestValidationError) -> JSONResponse:
    """FastAPI'nin İngilizce doğrulama mesajı yerine Türkçe, eyleme yönelik mesaj (TRD §4)."""
    fields = ", ".join(sorted({".".join(str(p) for p in e["loc"][1:]) or "istek" for e in exc.errors()}))
    return JSONResponse(
        status_code=422,
        content={"detail": f"İstek geçersiz ({fields}). Uygulama 6 seçenekten biri, dakika 1–240 arası olmalı."},
    )


@app.get("/api/health")
def health() -> dict[str, str]:
    """Render sağlık kontrolü ve demo öncesi uyandırma için."""
    return {"status": "ok"}


@app.get("/", include_in_schema=False)
def index() -> FileResponse:
    """Tek sayfalık arayüzü döndürür."""
    return FileResponse(WEB_DIR / "index.html")
