from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.api.routes import router

WEB_DIR = Path(__file__).parent / "web"

app = FastAPI(title="l(A/B)oratory")
app.include_router(router)
# Mounted last: "/" would otherwise catch the API routes.
app.mount("/", StaticFiles(directory=WEB_DIR, html=True), name="web")
