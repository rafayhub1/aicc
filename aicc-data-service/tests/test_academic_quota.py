"""Regression tests for dashboard reads and academic quota handling."""
import time
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient
from google.api_core.exceptions import ResourceExhausted

from app import access, academic_preview
from app.main import app
from app.routers import stats


class AcademicQuota(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)
        self.addCleanup(self.client.close)
        for obj, key, value in (
            (academic_preview, "_retry_at", 0.0),
            (stats, "_cache", {"payload": None, "expires": 0}),
            (access.settings, "admin_password", "mock-password"),
            (access.settings, "admin_username", "mock-admin"),
            (access, "_windows", {}),
        ):
            guard = patch.object(obj, key, value)
            guard.start()
            self.addCleanup(guard.stop)
        self.login = dict(auth=("mock-admin", "mock-password"),
                          headers={"X-AICC-Dashboard": "1"})

    def fail_reads(self):
        with patch.object(stats, "get_db", side_effect=ResourceExhausted("Quota exceeded.")):
            r = self.client.get("/api/stats", **self.login)
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.headers["x-aicc-source"], "demo")
        return r.json()

    def test_quota_overview_and_filters(self):
        summary = self.fail_reads()
        self.assertEqual(summary["source"], "demo")
        self.assertEqual(summary["totalStudents"], 960)
        self.assertEqual(sum(g["count"] for g in summary["byDepartment"]), 960)
        self.assertEqual(len(summary["bySemesterSection"]), 8)  # Four semesters by two sections.
        self.assertEqual(sum(g["count"] for g in summary["bySemesterSection"]), 960)
        r = self.client.get("/api/students?department=BSCS&semester=1&section=A", **self.login)
        self.assertEqual(len(r.json()), 40)
        self.assertTrue(all(s["name"].startswith("Demo") for s in r.json()))
        self.assertEqual(self.client.get("/api/students?section=X", **self.login).status_code, 400)

    def test_student_preview_keeps_auth_and_documents_private(self):
        self.fail_reads()
        path = "/api/students/FA26-BSCS-033"
        self.assertEqual(self.client.get(path).status_code, 401)
        self.assertEqual(self.client.get("/api/stats").status_code, 401)
        with patch.object(access, "mobile", return_value={"email": "fa26-bscs-033@lgu.edu.pk"}):
            self.assertEqual(self.client.get("/api/students/FA26-BSCS-034").status_code, 403)
            self.assertEqual(self.client.get("/api/stats").status_code, 403)
            self.assertTrue(self.client.get(path).json()["name"].startswith("Demo"))
            courses = self.client.get(path + "/courses?semester=1").json()
            self.assertTrue(courses and all(c["semester"] == 1 for c in courses))
            self.assertEqual(self.client.get(path + "/documents").json(), [])
            self.assertIn("demo", self.client.get(path + "/notifications").json()[0]["message"])
        unknown = self.client.get("/api/students/FA26-BSCS-999", **self.login)
        self.assertEqual(unknown.status_code, 503)
        self.assertIn("quota", unknown.json()["detail"])

    def test_registration_never_uses_seed_for_authorization(self):
        self.fail_reads()
        with patch("app.firebase.get_db", side_effect=ResourceExhausted("Quota exceeded.")):
            response = self.client.post("/api/registration-check", json={"registration": "FA26-BSCS-033"})
        self.assertEqual(response.status_code, 503)
        self.assertNotIn("eligible", response.json())

    def test_refresh_and_cold_start_reuse_snapshot(self):
        with patch.object(stats, "get_db") as database, patch.object(stats, "_compute", return_value={"totalStudents": 42}) as compute:
            ref = database.return_value.collection.return_value.document.return_value
            ref.get.return_value.to_dict.return_value = None
            first = self.client.get("/api/stats", **self.login).json()
            self.assertEqual(first["totalStudents"], 42)
            self.assertFalse(first["cached"])
            self.assertTrue(self.client.get("/api/stats?refresh=true", **self.login).json()["cached"])
            ref.get.return_value.to_dict.return_value = ref.set.call_args.args[0]
            stats._cache["payload"] = None
            again = self.client.get("/api/stats?refresh=true", **self.login).json()
            self.assertTrue(again["cached"])
            compute.assert_called_once()
            ref.set.assert_called_once()

    def test_live_reads_resume_after_cooldown(self):
        self.fail_reads()
        self.assertIsNone(stats._cache["payload"])
        with patch.object(academic_preview, "monotonic", return_value=time.monotonic() + 90), \
             patch.object(stats, "_snapshot", return_value=({"totalStudents": 25}, False, 300)):
            data = self.client.get("/api/stats", **self.login).json()
            self.assertEqual(data["totalStudents"], 25)
            self.assertNotIn("source", data)
