"""Exercise the public chat contract without accessing Firebase or Groq."""
import json
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from app import access, groq_client, rag
from app.handbook import load_entries
from app.main import app
from export_handbook import snapshot


class HandbookContract(unittest.TestCase):
    def test_every_question_in_all_three_languages(self):
        for entry in load_entries():
            for question, language, answer in (
                ("q", "en", "answer"), ("uq", "ur", "ua"), ("rq", "roman", "ra")
            ):
                with self.subTest(rule=entry["id"], language=language):
                    result = rag.reply(entry[question], [])
                    self.assertEqual(result["language"], language)
                    self.assertIn(entry[answer], result["text"])
                    self.assertEqual(result["sources"], [{
                        "id": entry["id"], "question": entry["q"], "excerpt": entry["answer"]
                    }])

    def test_bundled_handbook_is_current(self):
        path = Path(__file__).resolve().parents[2] / "aicc/assets/handbook/rules.json"
        self.assertEqual(json.loads(path.read_text(encoding="utf-8")), snapshot())
        for rule in snapshot():
            for language, aliases in rule["aliases"].items():
                for alias in aliases:
                    with self.subTest(alias=alias):
                        output = rag.reply(alias, [])
                        self.assertEqual(output["sources"][0]["id"], rule["id"])
                        self.assertEqual(output["language"], language)

    def test_similar_rules_and_missing_formula(self):
        for question, key in [
            ("75% attendance exception", "ACP-06"),
            ("Can the dean relax my attendance?", "ACP-06"),
            ("I was absent due to illness", "ACP-03"),
            ("medical certificate for absence", "ACP-03"),
            ("how can I withdraw a course?", "ACP-12"),
            ("how do i pay my fee challan?", "FEE-01"),
            ("لائبریری کدوں کھلدی اے؟", "FAC-02"),
            ("ਕਿੰਨੀ ਹਾਜ਼ਰੀ ਚਾਹੀਦੀ ਹੈ?", "ACP-01"),
        ]:
            with self.subTest(question=question):
                self.assertEqual(rag.reply(question, [])["sources"][0]["id"], key)
        self.assertEqual(rag.reply("how is CGPA calculated?", [])["sources"], [])

    def test_compound_and_conjunction(self):
        result = rag.reply("What is the attendance policy and library hours?", [])
        self.assertEqual([s["id"] for s in result["sources"]], ["ACP-01", "FAC-02"])
        self.assertEqual(result["place_ids"], ["library"])
        self.assertIn("Monday to Sunday", result["text"])
        self.assertIn("80%", result["text"])
        self.assertEqual(len(rag.reply("What are the library rules and timings?", [])["sources"]), 1)

    def test_followups_use_citation_instead_of_generated_prose(self):
        history = [{"role": "assistant", "rule": "FAC-02", "content": "Invented time 10:55"}]
        for q, lang in [("In Urdu", "ur"), ("in Punjabi", "pa-PK"),
                        ("ਪੰਜਾਬੀ ਵਿੱਚ", "pa-IN"), ("Translate that in Roman Urdu", "roman")]:
            with self.subTest(q=q):
                result = rag.reply(q, history)
                self.assertEqual(result["language"], lang)
                self.assertEqual(result["sources"][0]["id"], "FAC-02")
                self.assertNotIn("10:55", result["text"])
        self.assertEqual(rag.reply("In Urdu", [])["sources"], [])
        self.assertEqual(rag.reply("How do I withdraw from a course?", [], "pa-IN")["language"], "en")

    def test_ai_opt_in_and_filtered_inputs(self):
        with patch.object(rag.settings, "groq_api_key", "test"), patch.object(rag, "_prompt") as prompt:
            rag.reply("Attendance policy", [])
            for text in ("my attendance", "my CGPA is 3.56", "FA26-BSCS-001 attendance",
                         "my email is test@example.org", "میری حاضری", "password 123456"):
                rag.reply(text, [], generate=True)
            prompt.assert_not_called()

    def test_generation_does_not_forward_history(self):
        history = [{"role": "user", "content": "private previous question"},
                   {"role": "assistant", "content": "private previous reply"}]
        answer = {"ids": ["ACP-01"], "answer": "Each course requires at least 80% attendance for finals."}
        with patch.object(rag.settings, "groq_api_key", "test"), \
             patch.object(rag.settings, "groq_chat_model", "qwen3.8-27b"), \
             patch.object(groq_client, "_post_json", return_value={
                 "choices": [{"message": {"content": json.dumps(answer)}}]
             }) as send:
            result = rag.reply("attendance policy", history, generate=True)
            self.assertEqual(result["mode"], "generated")
            self.assertEqual(result["text"], answer["answer"])
            payload = send.call_args.args[1]
            self.assertNotIn("private previous", str(payload))
            self.assertEqual(payload["model"], "qwen/qwen3.8-27b")

    def test_urdu_library_prompt_uses_translation_and_separate_citations(self):
        answer = {"ids": ["FAC-02"], "answer": "لائبریری پیر سے اتوار تک یونیورسٹی کے اوقات میں کھلی ہے۔"}
        with patch.object(rag.settings, "groq_api_key", "test"), \
             patch.object(rag, "_prompt", return_value=answer) as prompt:
            result = rag.reply("library hours", [], language="ur", generate=True)
        self.assertEqual(result["mode"], "generated")
        self.assertEqual(result["language"], "ur")
        self.assertEqual(result["sources"][0]["id"], "FAC-02")
        task, data = prompt.call_args.args
        self.assertIn("Urdu in Urdu script", task)
        self.assertEqual(data["numbers"], [])
        self.assertEqual(data["sources"][0]["translation"],
                         rag.reply("library hours", [], language="ur")["text"])

    def test_explicit_languages_keep_the_attendance_rule_and_number(self):
        for lang, script in (("roman", "Latin"), ("pa-PK", "Shahmukhi"), ("pa-IN", "Gurmukhi")):
            with self.subTest(lang=lang):
                rule = rag.reply("minimum attendance", [], language=lang)
                answer = {"ids": ["ACP-01"], "answer": rule["text"]}
                with patch.object(rag.settings, "groq_api_key", "test"), \
                     patch.object(rag, "_prompt", return_value=answer) as prompt:
                    result = rag.reply("minimum attendance", [], language=lang, generate=True)
                task, data = prompt.call_args.args
                self.assertIn(script, task)
                self.assertEqual(data["numbers"], ["80%"])
                self.assertEqual(data["sources"][0]["translation"], rule["text"])
                self.assertEqual(result["mode"], "generated")
                self.assertEqual(result["sources"], rule["sources"])

    def test_urdu_generation_keeps_safe_fallback_for_invalid_content(self):
        for answer in ("Open Monday through Sunday.", "لائبریری صبح 9 بجے کھلتی ہے۔"):
            with self.subTest(answer=answer), patch.object(rag.settings, "groq_api_key", "test"), \
                 patch.object(rag, "_prompt", return_value={"answer": answer, "ids": ["FAC-02"]}):
                result = rag.reply("library hours", [], language="ur", generate=True)
                self.assertEqual(result, rag.reply("library hours", [], language="ur"))

    def test_bad_generation_or_quota_falls_back_to_the_cited_rule(self):
        for response in [
            {"ids": ["ACP-01"], "answer": "You need 85%."},
            {"ids": ["FEE-01"], "answer": "You need 80%."},
            {"ids": ["ACP-01"], "answer": "Visit https://example.org for 80%."},
            {}, groq_client.GroqError(429, "busy"), TimeoutError(),
        ]:
            with self.subTest(response=response), patch.object(rag.settings, "groq_api_key", "test"), \
                 patch.object(rag, "_prompt", side_effect=[response]):
                reply = rag.reply("minimum attendance", [], generate=True)
                self.assertEqual(reply["mode"], "handbook")
                self.assertEqual(reply["text"], reply["sources"][0]["excerpt"])

    def test_translation_retrieves_locally_and_checks_numbers(self):
        translated = {"query": "minimum attendance", "locale": "es"}
        answer = {"ids": ["ACP-01"], "answer": "Se exige un mínimo de 80% de asistencia."}
        with patch.object(rag.settings, "groq_api_key", "test"), \
             patch.object(rag, "_prompt", side_effect=[translated, answer]) as prompt:
            result = rag.reply("¿Cuánta asistencia necesito?", [], generate=True)
            self.assertEqual(result["language"], "es")
            self.assertEqual(result["mode"], "generated")
            self.assertEqual(result["sources"][0]["id"], "ACP-01")
            self.assertEqual(prompt.call_args.args[1]["language"], "es")

    def test_malformed_provider_response_uses_canonical_answer(self):
        with patch.object(rag.settings, "groq_api_key", "test"), \
             patch.object(groq_client, "_post_json", return_value={"choices": {"invalid": True}}):
            result = rag.reply("attendance policy", [], generate=True)
            self.assertEqual(result["mode"], "handbook")
            self.assertEqual(result["text"], result["sources"][0]["excerpt"])


class ApiContract(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)
        self.addCleanup(self.client.close)
        self.windows = patch.object(access, "_windows", {})
        self.windows.start()
        self.addCleanup(self.windows.stop)

    def test_real_routes_and_validation(self):
        self.assertEqual(self.client.get("/health").json()["version"], app.version)
        post = lambda **body: self.client.post("/api/chat", json=body)
        response = post(message="Library hours")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["sources"][0]["id"], "FAC-02")
        self.assertEqual(response.headers["cache-control"], "private, no-store")
        response = post(message="what about Sundays?",history=[
            {"role":"assistant","content":"earlier explanation","rule":"FAC-02"}])
        self.assertEqual(response.json()["place_ids"], ["library"])
        self.assertEqual(post(message="hi", language="<invalid>").status_code, 422)
        self.assertEqual(post(message="a"*1001).status_code, 422)
        self.assertEqual(post(message="  ").status_code, 422)
        self.assertEqual(post(message="hi", generate=True).status_code, 401)
        self.assertEqual(self.client.get("/api/students/FA26-BSCS-001/courses").status_code, 401)

    def test_personal_record_access_with_demo_accounts(self):
        with patch("app.access.mobile", return_value={"email": "fa26-bscs-001@lgu.edu.pk"}), \
             patch("app.routers.courses.get_db") as database, \
             patch("app.routers.courses.get_student_data", return_value={"semester": 3}):
            denied = self.client.get("/api/students/FA26-BSCS-002/courses")
            self.assertEqual(denied.status_code, 403)
            database.assert_not_called()
            owned = self.client.get("/api/students/FA26-BSCS-001/courses")
            self.assertEqual(owned.status_code, 200)
            self.assertEqual(owned.json(), [])

    def test_speech_requires_auth_and_valid_audio(self):
        def upload(data):
            return self.client.post("/api/chat/transcribe",
                files={"file": ("speech.m4a", data, "audio/mp4")})

        self.assertEqual(upload(b"").status_code, 401)
        with patch.dict(app.dependency_overrides, {access.mobile: lambda: {"uid": "test"}}), \
             patch("app.routers.chat.transcribe_audio", return_value="library hours") as transcribe:
            self.assertEqual(upload(b"short").status_code, 400)
            self.assertEqual(upload(bytes(900)).status_code, 415)
            result = upload(b"\x00\x00\x00\x20ftyp" + bytes(900))
            self.assertEqual(result.json()["text"], "library hours")
            transcribe.assert_called_once()

    def test_authenticated_ai_and_request_limit(self):
        with patch("app.routers.chat.mobile", return_value={"uid": "test"}), \
             patch.object(rag.settings, "groq_api_key", None):
            for _ in range(8):
                response = self.client.post("/api/chat", json={"message":"library hours","generate":True})
                self.assertEqual(response.json()["mode"], "handbook")
            self.assertEqual(self.client.post("/api/chat", json={
                "message":"library hours","generate":True}).status_code, 429)
            self.assertEqual(self.client.post("/api/chat", json={"message":"library hours"}).status_code, 200)
