"""
Idempotent seed: 960 students (40 per cohort × 24 cohorts) with courses,
notifications, and documents. Safe to re-run (deterministic document IDs).
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from dotenv import load_dotenv

load_dotenv(ROOT / ".env")

from google.cloud import firestore

from app.academics import COURSE_CATALOG
from app.demo_data import build_student_plans, course_rows, document_rows, notification_rows
from app.firebase import get_db

BATCH_LIMIT = 500

def commit_batches(db, operations: list[tuple]) -> int:
    committed = 0
    batch = db.batch()
    count_in_batch = 0

    for ref, data in operations:
        batch.set(ref, data, merge=True)
        count_in_batch += 1
        committed += 1

        if count_in_batch >= BATCH_LIMIT:
            batch.commit()
            print(f"Committed {committed} writes...")
            batch = db.batch()
            count_in_batch = 0

    if count_in_batch:
        batch.commit()

    return committed


def wipe_students(db) -> None:
    """Remove all students and subcollections (use before full re-seed if needed)."""
    from app.firestore_helpers import delete_subcollections

    for doc in db.collection("students").stream():
        delete_subcollections(db, doc.id)
        doc.reference.delete()
    print("Wiped existing students collection.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Seed AICC dummy Firestore data")
    parser.add_argument(
        "--wipe",
        action="store_true",
        help="Delete all existing students before seeding",
    )
    args = parser.parse_args()

    db = get_db()

    if args.wipe:
        wipe_students(db)

    students = build_student_plans()
    operations: list[tuple] = []

    for student in students:
        student_ref = db.collection("students").document(student["id"])
        payload = {k: v for k, v in student.items() if k != "id"}
        operations.append((student_ref, payload))
        for name, rows in (("courses", course_rows), ("notifications", notification_rows),
                           ("documents", document_rows)):
            collection = student_ref.collection(name)
            operations.extend((collection.document(key), data) for key, data in rows(student))

    total = commit_batches(db, operations)

    print(f"Seeded {len(students)} students.")
    print(f"Committed {total} Firestore writes (batched, max {BATCH_LIMIT} per batch).")
    print(f"Course catalog entries: {len(COURSE_CATALOG)} department-semester pairs.")


if __name__ == "__main__":
    main()
