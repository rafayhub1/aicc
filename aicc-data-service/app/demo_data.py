"""Deterministic FYP fixtures shared by the seeder and read-only previews."""
import hashlib
from collections import defaultdict
from datetime import datetime, timezone

from app.academics import (
    INTAKE_BY_SEMESTER, all_cohorts, courses_for_department_semester, university_email,
)

FIRST_NAMES = [
    "Abdul",
    "Ayesha",
    "Hamza",
    "Fatima",
    "Usman",
    "Sana",
    "Bilal",
    "Hira",
    "Omar",
    "Zainab",
    "Ali",
    "Maryam",
    "Hassan",
    "Noor",
    "Ahmed",
    "Sara",
    "Imran",
    "Laiba",
    "Kamran",
    "Amna",
    "Rafay",
    "Maha",
    "Danish",
    "Iqra",
]

LAST_NAMES = [
    "Khan",
    "Malik",
    "Sheikh",
    "Butt",
    "Raza",
    "Hussain",
    "Iqbal",
    "Siddiqui",
    "Chaudhry",
    "Mirza",
    "Akram",
    "Tariq",
    "Yousaf",
    "Anwar",
    "Saleem",
    "Farooq",
]


def stable_float(seed: str, lo: float, hi: float) -> float:
    digest = hashlib.sha256(seed.encode()).hexdigest()
    value = int(digest[:8], 16) / 0xFFFFFFFF
    return round(lo + value * (hi - lo), 2)


def stable_int(seed: str, lo: int, hi: int) -> int:
    digest = hashlib.sha256(seed.encode()).hexdigest()
    value = int(digest[:8], 16)
    return lo + (value % (hi - lo + 1))


def student_name(index: int) -> str:
    first = FIRST_NAMES[index % len(FIRST_NAMES)]
    last = LAST_NAMES[(index // len(FIRST_NAMES)) % len(LAST_NAMES)]
    return f"{first} {last}"


def build_student_plans() -> list[dict]:
    plans: list[dict] = []
    reg_counter: dict[tuple[str, int], int] = defaultdict(int)
    global_index = 0

    for cohort in all_cohorts():
        department = cohort["department"]
        semester = cohort["semester"]
        section = cohort["section"]
        intake = INTAKE_BY_SEMESTER[semester]

        for slot in range(1, 41):
            reg_counter[(department, semester)] += 1
            num = reg_counter[(department, semester)]
            registration = f"{intake}-{department}-{num:03d}"
            global_index += 1

            plans.append(
                {
                    "id": registration,
                    "name": student_name(global_index),
                    "registrationNumber": registration,
                    "department": department,
                    "semester": semester,
                    "section": section,
                    "cgpaOverall": stable_float(registration, 2.35, 3.95),
                    "email": university_email(registration),
                }
            )

    return plans


def course_rows(student: dict) -> list:
    ops = []
    current_sem = student["semester"]

    for sem in range(1, current_sem + 1):
        for template in courses_for_department_semester(student["department"], sem):
            course_id = f"{sem}_{template['courseCode']}"
            attendance = stable_float(
                f"{student['id']}-{course_id}", 65.0, 98.0
            )
            ops.append(
                (
                    course_id,
                    {
                        "courseName": template["courseName"],
                        "courseCode": template["courseCode"],
                        "attendancePercent": attendance,
                        "semester": sem,
                    },
                )
            )
    return ops


def notification_rows(student: dict) -> list:
    base_time = datetime(2026, 9, 1, 9, 0, tzinfo=timezone.utc)

    templates = [
        ("notif_1", "fee_challan_ready", "Your fee challan for the current semester is ready."),
        ("notif_2", "roll_slip_ready", "Your roll number slip has been issued."),
        ("notif_3", "sign_in", "Please sign in for today's scheduled class."),
    ]

    ops = []
    for doc_id, ntype, message in templates:
        ts = base_time.replace(day=min(28, 1 + stable_int(student["id"] + doc_id, 0, 20)))
        ops.append(
            (
                doc_id,
                {
                    "type": ntype,
                    "message": message,
                    "timestamp": ts,
                    "read": doc_id == "notif_3",
                },
            )
        )
    return ops


def document_rows(student: dict) -> list:
    ready = stable_int(student["id"], 0, 1) == 1

    return [
        (
            "fee_challan",
            {
                "docType": "fee_challan",
                "status": "ready" if ready else "pending",
                "fileUrl": None,
            },
        ),
        (
            "roll_number_slip",
            {
                "docType": "roll_number_slip",
                "status": "ready",
                "fileUrl": None,
            },
        ),
    ]
