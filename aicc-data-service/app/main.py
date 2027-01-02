"""AICC data service entry point.

Starts the FastAPI app, mounts every /api router, warms handbook embeddings
in the background, and serves the static admin site at /admin.
"""

import logging
import os
from contextlib import asynccontextmanager

from dotenv import load_dotenv

load_dotenv()

from fastapi import Depends, FastAPI, Request, HTTPException
from pydantic import BaseModel, Field
from app.access import academic_access, client, limit
from fastapi.responses import JSONResponse, RedirectResponse, Response
from google.api_core.exceptions import ResourceExhausted
from app.academic_preview import UNAVAILABLE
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


app = FastAPI(title="AICC Dummy Data Service", version="0.7.0", lifespan=lifespan)

app.include_router(admin.router, prefix="/api")
app.include_router(catalog.router, prefix="/api")
app.include_router(students.router, dependencies=[Depends(academic_access)], prefix="/api")
app.include_router(stats.router, dependencies=[Depends(academic_access)], prefix="/api")
app.include_router(courses.router, dependencies=[Depends(academic_access)], prefix="/api")
app.include_router(notifications.router, dependencies=[Depends(academic_access)], prefix="/api")
app.include_router(documents.router, dependencies=[Depends(academic_access)], prefix="/api")
app.include_router(chat.router, prefix="/api")
app.include_router(places.router, prefix="/api")
app.include_router(navigation.router)
app.include_router(docs_pages.router, dependencies=[Depends(academic_access)])


@app.exception_handler(ResourceExhausted)
async def exhausted(request: Request, exc: ResourceExhausted):
    academic = request.url.path.startswith(("/api/students", "/api/registration-check", "/api/stats", "/students/"))
    detail = UNAVAILABLE if academic else "The data service is temporarily unavailable. Please try again later."
    return JSONResponse({"detail": detail}, status_code=503, headers={"Retry-After": "60"})


@app.middleware("http")
async def protect_responses(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["X-Frame-Options"] = "DENY"
    if request.url.path.startswith(("/api/", "/students/", "/admin")):
        response.headers["Cache-Control"] = "private, no-store"
    return response


class RegistrationCheck(BaseModel):
    registration: str = Field(pattern=r"^[A-Z]{2}[0-9]{2}-[A-Z]+-[0-9]{3}$", max_length=32)


@app.post("/api/registration-check")
def registration_check(body: RegistrationCheck, request: Request):
    """Demo signup only needs to know eligibility, never the record itself."""
    from app.firebase import get_db
    from app.firestore_helpers import student_exists
    limit("registration", client(request), 8)
    if not student_exists(get_db(), body.registration):
        raise HTTPException(404, "Registration not found.")
    return {"eligible": True}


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
