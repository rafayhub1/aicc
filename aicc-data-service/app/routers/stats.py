"""Campus-wide counts and CGPA bands for the admin dashboard. GET /api/stats."""

import time
from functools import lru_cache
from threading import Lock

from google.api_core.exceptions import GoogleAPICallError

from fastapi import APIRouter

from app.academics import DEPARTMENTS, SECTIONS, SEMESTERS
from app.firebase import get_db
from app import academic_preview
from app.demo_data import course_rows, document_rows

router = APIRouter(tags=["stats"])

# An uncached overview reads about 15,000 Firestore documents. Keep the
# summary across Render cold starts and never let Refresh bypass the scan limit.
_SNAPSHOT_SECONDS = 86400
_CACHE_TTL_SECONDS = 300
_lock = Lock()
_cache: dict = {"expires": 0.0, "payload": None}


def _round(value: float) -> float:
    return round(value, 2)


def _mean(values: list[float]) -> float | None:
    if not values:
        return None
    return _round(sum(values) / len(values))


def _cgpa_band(cgpa: float) -> int:
    if cgpa >= 4.0:
        return 7
    return min(int(cgpa / 0.5), 7)


def _compute() -> dict:
    db = get_db()
    students = []
    for doc in db.collection("students").stream():
        data = doc.to_dict() or {}
        data["id"] = doc.id
        students.append(data)

    def attendance():
        for doc in db.collection_group("courses").stream():
            parent = doc.reference.parent.parent
            if parent is not None:
                yield parent.id, (doc.to_dict() or {}).get("attendancePercent")

    pending = sum(1 for doc in db.collection_group("documents").stream()
                  if (doc.to_dict() or {}).get("status") == "pending")
    return _summarize(students, attendance(), pending)


@lru_cache(maxsize=1)
def _demo_summary():
    students = list(academic_preview.students().values())
    attendance = ((s["id"], row["attendancePercent"]) for s in students
                  for _, row in course_rows(s))
    pending = sum(row["status"] == "pending" for s in students for _, row in document_rows(s))
    return {**_summarize(students, attendance, pending), "source": "demo", "cached": False}


def _summarize(students, attendance, pending_documents):
    dept_of = {student["id"]: student.get("department") for student in students}
    attendance_by_student: dict[str, list[float]] = {}
    attendance_by_dept: dict[str, list[float]] = {}
    for student_id, raw in attendance:
        percent = float(raw or 0)
        attendance_by_student.setdefault(student_id, []).append(percent)
        department = dept_of.get(student_id)
        if department:
            attendance_by_dept.setdefault(department, []).append(percent)

    cgpa_values = [
        float(student["cgpaOverall"])
        for student in students
        if student.get("cgpaOverall") is not None
    ]
    bands = [{"label": f"{index * 0.5:.1f}–{(index + 1) * 0.5:.1f}", "count": 0} for index in range(8)]
    for cgpa in cgpa_values:
        bands[_cgpa_band(cgpa)]["count"] += 1

    by_department = []
    for department in DEPARTMENTS:
        code = department["code"]
        cohort = [student for student in students if student.get("department") == code]
        cohort_cgpa = [
            float(student["cgpaOverall"])
            for student in cohort
            if student.get("cgpaOverall") is not None
        ]
        by_department.append(
            {
                "code": code,
                "name": department["name"],
                "count": len(cohort),
                "averageCgpa": _mean(cohort_cgpa),
                "averageAttendance": _mean(attendance_by_dept.get(code, [])),
            }
        )

    by_semester_section = []
    for semester in SEMESTERS:
        for section in SECTIONS:
            count = sum(
                1
                for student in students
                if student.get("semester") == semester and student.get("section") == section
            )
            by_semester_section.append(
                {"semester": semester, "section": section, "count": count}
            )

    at_risk = []
    for student in students:
        percents = attendance_by_student.get(student["id"], [])
        average = _mean(percents)
        if average is None or average >= 75:
            continue
        at_risk.append(
            {
                "id": student["id"],
                "name": student.get("name") or student["id"],
                "registrationNumber": student.get("registrationNumber") or student["id"],
                "department": student.get("department"),
                "semester": student.get("semester"),
                "section": student.get("section"),
                "attendancePercent": average,
            }
        )
    at_risk.sort(key=lambda row: row["attendancePercent"])

    all_attendance = [value for values in attendance_by_student.values() for value in values]
    return {
        "totalStudents": len(students),
        "averageCgpa": _mean(cgpa_values),
        "averageAttendance": _mean(all_attendance),
        "pendingDocuments": pending_documents,
        "byDepartment": by_department,
        "bySemesterSection": by_semester_section,
        "cgpaBands": bands,
        "atRisk": at_risk[:12],
    }


def _snapshot():
    ref = get_db().collection("_aicc_cache").document("cohort_v1")
    saved = ref.get().to_dict() or {}
    if (saved.get("asOf", 0) > time.time() - _SNAPSHOT_SECONDS
            and "totalStudents" in saved):
        return saved, True, _CACHE_TTL_SECONDS
    payload = {**_compute(), "asOf": int(time.time())}
    try:
        ref.set(payload)
    except GoogleAPICallError:
        # If the write budget is exhausted, keep this instance from rescanning.
        return payload, False, _SNAPSHOT_SECONDS
    return payload, False, _CACHE_TTL_SECONDS


@router.get("/stats")
def get_stats(refresh: bool = False):
    with _lock:
        cached = _cache["payload"]
        if cached is not None and time.monotonic() < _cache["expires"]:
            return {**cached, "cached": True}
        return _load_summary()


@academic_preview.on_quota(_demo_summary)
def _load_summary():
    payload, reused, ttl = _snapshot()
    _cache.update(payload=payload, expires=time.monotonic() + ttl)
    return {**payload, "cached": reused}
