"""Read-only examples for existing demo IDs during an academic read quota outage."""
from datetime import datetime, timezone
from functools import lru_cache, wraps
from inspect import signature
from time import monotonic

from fastapi import HTTPException
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse
from google.api_core.exceptions import ResourceExhausted

from app.academics import DEPARTMENT_CODES, SECTIONS
from app.demo_data import build_student_plans, course_rows

UNAVAILABLE = "Academic records are temporarily unavailable because the database reached its quota. Please try again later."
_retry_at = 0.0


@lru_cache(maxsize=1)
def students():
    return {s["id"]: dict(s, name="Demo · " + s["name"]) for s in build_student_plans()}


def _student(student_id):
    student = students().get(student_id)
    if student is None:
        raise HTTPException(503, UNAVAILABLE)
    return student


def profile(student_id):
    return _student(student_id)


def roster(department=None, semester=None, section=None):
    if department and department not in DEPARTMENT_CODES:
        raise HTTPException(400, "Invalid department")
    if section and section not in SECTIONS:
        raise HTTPException(400, "Invalid section")
    return [s for s in students().values()
            if (not department or s["department"] == department)
            and (semester is None or s["semester"] == semester)
            and (not section or s["section"] == section)]


def courses(student_id, semester=None):
    return [dict(row, id=key) for key, row in course_rows(_student(student_id))
            if semester is None or row["semester"] == semester]


def notices(student_id):
    _student(student_id)
    return [{"id": "demo-preview", "type": "other", "read": True,
             "timestamp": datetime.now(timezone.utc).isoformat(),
             "message": "Read-only demo. Live grades, attendance, notices and documents are temporarily unavailable."}]


def documents(student_id, request):
    _student(student_id)
    # Do not invent payment or issuance status.
    return []


def on_quota(preview):
    """Wrap only authorized read handlers, after FastAPI runs their dependencies."""
    def decorate(read):
        params = signature(read)

        @wraps(read)
        def wrapped(*args, **kwargs):
            global _retry_at
            if monotonic() >= _retry_at:
                try:
                    return read(*args, **kwargs)
                except ResourceExhausted as exc:
                    if "quota" not in str(exc).lower():
                        raise
                    _retry_at = monotonic() + 60
            bound = params.bind(*args, **kwargs)
            result = preview(**bound.arguments)
            return JSONResponse(jsonable_encoder(result), headers={"X-AICC-Source": "demo"})
        return wrapped
    return decorate
