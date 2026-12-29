"""AICC data service entry point.

Starts the FastAPI app, mounts every /api router, warms handbook embeddings
in the background, and serves the static admin site at /admin.
"""

import logging
import os
from contextlib import asynccontextmanager

from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI, Request
from fastapi.responses import RedirectResponse, Response
from fastapi.staticfiles import StaticFiles

from app.routers import (
    admin,
    catalog,
    chat,
    courses,
    docs_pages,
    documents,
    navigation,
    notifications,
    places,
    stats,
    students,
)

log = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Load handbook embeddings when the process starts, then shut down cleanly.

    The free Render instance has 512 MB. Loading the embedding model there
    gets the process killed, and Render then answers 502. Render sets
    RENDER=true, so the model stays off on that host. Chat uses word search.
    """
    disabled = os.getenv("DISABLE_EMBEDDINGS", "").strip().lower() in {"1", "true", "yes"}
    disabled = disabled or os.getenv("RENDER", "").strip().lower() == "true"
    if disabled:
        log.info("Handbook embeddings are disabled. Word search will be used.")
    else:
        try:
            from app.embeddings import warm_handbook
            from app.handbook import HANDBOOK_PATH, load_entries

            warm_handbook(list(load_entries()), HANDBOOK_PATH.stat().st_mtime_ns)
        except Exception:
            log.exception("Handbook embeddings were not started.")
    yield


app = FastAPI(title="AICC Dummy Data Service", version="0.6.0", lifespan=lifespan)

app.include_router(admin.router, prefix="/api")
app.include_router(catalog.router, prefix="/api")
app.include_router(students.router, prefix="/api")
app.include_router(stats.router, prefix="/api")
app.include_router(courses.router, prefix="/api")
app.include_router(notifications.router, prefix="/api")
app.include_router(documents.router, prefix="/api")
app.include_router(chat.router, prefix="/api")
app.include_router(places.router, prefix="/api")
app.include_router(navigation.router)
app.include_router(docs_pages.router)


@app.api_route("/", methods=["GET", "HEAD"], include_in_schema=False)
def root(request: Request):
    """Send browsers to the admin UI. Render's probe uses HEAD and needs 200."""
    if request.method == "HEAD":
        return Response(status_code=200)
    return RedirectResponse(url="/admin")


@app.get("/health")
def health():
    """Liveness check used by the app and by hosting health probes."""
    return {"status": "ok", "version": app.version}


app.mount("/admin", StaticFiles(directory="static", html=True), name="admin")
