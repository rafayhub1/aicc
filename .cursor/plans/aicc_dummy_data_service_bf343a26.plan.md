---
name: AICC dummy data service
overview: A single FastAPI service backed by a new, separate Firebase project that exposes REST endpoints for dummy student data across 3 departments x 4 semesters x 2 sections, and serves a no-build HTML/JS admin CRUD UI from the same origin, deployed to Render for the demo.
todos:
  - id: phase0
    content: "Phase 0: scaffold aicc-data-service, venv, requirements.txt, .gitignore, FastAPI app with /health"
    status: completed
  - id: phase1
    content: "Phase 1: guided Firebase setup - create separate project, Firestore in asia-south1 locked mode, service account key, config.py and firebase.py, verify read/write"
    status: completed
  - id: phase2
    content: "Phase 2: academics.py catalog (3 departments, 4 semesters, 2 sections), student models with validated department/semester/section, students CRUD with cohort filters, GET /api/catalog"
    status: completed
  - id: phase3
    content: "Phase 3: courses (with semester field), notifications, and documents subcollection routers with parent-existence checks and enum validation"
    status: completed
  - id: phase4
    content: "Phase 4: static HTML/JS admin UI with catalog-driven dropdowns and cohort filter bar, mounted at /admin"
    status: completed
  - id: phase5
    content: "Phase 5: idempotent batched seed script covering all 24 cohorts, push to GitHub, deploy to Render with service account JSON as env var, verify public URL"
    status: completed
isProject: false
---

# AICC Dummy Data Service — Build Plan

## Architecture

One deployable unit. FastAPI owns both the API and the admin UI, so there is no CORS setup, no second deploy target, and no Node toolchain.

```mermaid
graph LR
  Admin["Admin UI (static HTML/JS)"] -->|"fetch, same origin"| API
  Flutter["Flutter app (later phase)"] -->|"HTTPS GET"| API
  API["FastAPI on Render"] -->|"firebase-admin SDK"| FS[("Firestore: aicc-dummy-data project")]
```

Verified on your machine: Python 3.14.6, pip 26.1.2, git 2.55 are present; `firebase-admin` + `fastapi` + `uvicorn` resolve cleanly on 3.14, so no Python downgrade is needed. No Node is installed and none is required.

## Academic structure

Three departments, each with semesters 1 through 4, each semester with sections A and B. That is **24 cohorts** total.

- BS Psychology — code `BSPSY`
- BS Computer Science — code `BSCS`
- Bachelor of Business Administration — code `BBA`

```mermaid
graph TD
  Uni[University] --> BSPSY["BS Psychology"]
  Uni --> BSCS["BSCS"]
  Uni --> BBA["BBA"]
  BSCS --> S1["Semester 1"]
  BSCS --> S2["Semester 2"]
  BSCS --> S3["Semester 3"]
  BSCS --> S4["Semester 4"]
  S1 --> A["Section A"]
  S1 --> B["Section B"]
```

**This hierarchy lives in code, not in Firestore.** It is fixed, tiny, and never edited, so `app/academics.py` holds it as a constant and it is exposed read-only through `GET /api/catalog`. Modelling it as Firestore collections would mean building CRUD screens for data that never changes, and would let the admin UI dropdowns drift out of sync with the validators. Students stay a single flat collection carrying `department`, `semester`, and `section` fields, which keeps every cohort query a simple `where` clause.

Registration number convention, assuming the current term is Fall 2026 — cosmetic only, adjust freely:

- Semester 1 → intake `FA26`, e.g. `FA26-BSCS-014`
- Semester 2 → intake `SP26`, e.g. `SP26-BBA-107`
- Semester 3 → intake `FA25`, e.g. `FA25-BSPSY-033`
- Semester 4 → intake `SP25`, e.g. `SP25-BSCS-138`

## Phase 0 — Scaffolding (milestone: `GET /health` returns 200 locally)

1. Create `e:\FYP\aicc-data-service\` as a sibling to where the Flutter app will later live; `git init` inside it.
2. Create a venv: `py -m venv .venv` and activate it.
3. Write `requirements.txt`: `fastapi`, `uvicorn[standard]`, `firebase-admin`, `pydantic-settings`, `python-dotenv`.
4. Write `.gitignore` covering `.venv/`, `__pycache__/`, `.env`, and `secrets/` — the service account key must never be committed.
5. Create `app/main.py` with a FastAPI instance and a `/health` route; confirm `uvicorn app.main:app --reload` and `/docs` both work.

## Phase 1 — Firebase setup, step by step (milestone: backend writes then reads a test doc)

All Firebase console work happens in this phase and nowhere else. Follow it in order; each step names exactly where to click.

### 1a. Create the project

1. Open [console.firebase.google.com](https://console.firebase.google.com) and sign in with the Google account you want to own this project long-term.
2. Click **Create a project** (or **Add project**).
3. Name it `aicc-dummy-data`. Firebase turns this into a globally unique **project ID** by appending a suffix, for example `aicc-dummy-data-4f21`. Write the project ID down — that string, not the display name, is what appears in credentials and error messages.
4. On the Google Analytics step, **turn it off**. It creates a linked Analytics property you will never use and cannot cleanly detach later.
5. Click **Create project** and wait for provisioning, then **Continue**.

Confirm you are inside the new project and not the Flutter app's project. The project name is shown at the top-left of the console; switching projects there is the single easiest mistake to make in this whole phase.

### 1b. Create the Firestore database

6. In the left sidebar choose **Build → Firestore Database**, then click **Create database**.
7. Choose **Production mode** (locked rules). This looks wrong but is correct: the Admin SDK authenticates as a service account and **bypasses security rules entirely**, so your backend is unaffected while every direct client connection is denied.
8. For location choose **`asia-south1` (Mumbai)**. This is the closest region to Pakistan and it is **permanent** — a database's location cannot be changed after creation.
9. Click **Enable**. You land on the **Data** tab of an empty database.
10. Open the **Rules** tab and confirm it reads `allow read, write: if false;`. Leave it that way and click **Publish** if you changed anything.

### 1c. Generate the service account key

11. Click the gear icon next to *Project Overview* → **Project settings** → the **Service accounts** tab.
12. Click **Generate new private key**, confirm, and a JSON file downloads.
13. Move it to `aicc-data-service/secrets/serviceAccountKey.json`.
14. Prove it is ignored before you ever commit: `git check-ignore -v secrets/serviceAccountKey.json` should print the matching `.gitignore` line. If it prints nothing, the file is tracked and you must fix `.gitignore` first.

What is inside the key: `project_id` (which project it talks to), `client_email` (the service account identity), and `private_key` (full read/write authority over this project's Firestore). Treat it like a password. Specifically for an FYP: **do not paste it into your report, slides, or screenshots** — a key visible in a submitted document is a real leak.

If it does leak: **Project settings → Service accounts → Manage service account permissions**, which opens Google Cloud IAM. Delete the compromised key there and generate a fresh one. The old key stops working immediately.

### 1d. Wire it into the backend

15. Create `.env` with `SERVICE_ACCOUNT_PATH=secrets/serviceAccountKey.json`, and `.env.example` with the same key and an empty value, committed as documentation.
16. Write `app/config.py` using pydantic-settings, reading `GOOGLE_SERVICE_ACCOUNT_JSON` (the raw JSON string, used on Render) and falling back to `SERVICE_ACCOUNT_PATH` (the local file). Supporting both now is what makes Phase 5 a five-minute deploy instead of a debugging session.
17. Write `app/firebase.py`: call `firebase_admin.initialize_app()` exactly once, guarded so module reimport or `--reload` does not raise `ValueError: The default Firebase app already exists`, and expose `get_db()` returning the Firestore client.
18. Write `scripts/check_firebase.py` that writes one document to a `_healthcheck` collection, reads it back, prints it, and deletes it.
19. Run it. Then open the console **Data** tab and watch the document appear and disappear. Seeing it in the console is what proves the credential path end to end, not just that the script did not crash.

### 1e. Using Firebase effectively from here on

- **Composite indexes will bite you in Phase 2.** Filtering students by department plus semester plus section, especially combined with ordering, needs a composite index that Firestore does not create automatically. The failing query returns a `FAILED_PRECONDITION` error containing a direct console link that builds the exact index needed. This is normal, not a bug — click the link, wait about a minute for the index to build, and re-run.
- **Free (Spark) plan limits** are roughly 50,000 document reads, 20,000 writes, and 20,000 deletes per day, with 1 GiB stored. The full seed in Phase 5 is around 1,300 writes, so you have ample headroom, but a seed script accidentally run in a loop can burn the daily quota. Watch the **Usage** tab if writes start failing.
- **Do not hand-edit data in the console once seeding starts.** The console skips your Pydantic validation, so a typo'd `department` or a `semester` stored as the string `"3"` instead of the number `3` will silently break cohort filters. Use the admin UI from Phase 4 and keep the console for read-only inspection.
- **Use the Data tab's query builder** for spot checks, for example listing every BSCS semester 3 section A student, before you trust your API's filtering.
- **Skip the Firebase Emulator Suite.** It requires the Firebase CLI and therefore Node, which you do not have installed, and a single throwaway cloud project already gives you an isolated environment.
- **Deleting collections is deliberately awkward** in Firestore — there is no cascading delete. Your `DELETE /api/students/{id}` must explicitly delete the three subcollections first, or you will leave orphaned documents that still consume quota and confuse later queries. This is handled in Phase 2, step 6.

## Phase 2 — Academic catalog and student CRUD (milestone: full student lifecycle plus working cohort filters)

1. Write `app/academics.py` holding the fixed catalog: the three departments with display names and codes, `SEMESTERS = [1, 2, 3, 4]`, `SECTIONS = ["A", "B"]`, and a helper producing all 24 cohort combinations.
2. Write `app/models.py`: `StudentIn` with `name`, `registrationNumber`, `department` (`Literal` over the three department codes), `semester` (`int`, constrained 1–4), `section` (`Literal["A", "B"]`), `cgpaOverall` (`float`, 0.0–4.0), and `StudentOut` adding `id`.
3. Add a validator asserting the department code embedded in `registrationNumber` matches the `department` field, so `SP25-BBA-100` cannot be filed under BSCS.
4. Decide the document ID strategy — see Risk 1. Recommended: the sanitized `registrationNumber` as the Firestore document ID.
5. Write `app/routers/students.py` with list, create, read, update, delete. The list route takes optional `department`, `semester`, and `section` query parameters and translates them into chained Firestore `where` clauses.
6. Make delete cascade: remove the `courses`, `notifications`, and `documents` subcollections before deleting the student document.
7. Add `GET /api/catalog` returning the departments, semesters, and sections, so the admin UI dropdowns and any future client read one source of truth.
8. Add `app/serializers.py` converting Firestore `DatetimeWithNanoseconds` values to ISO-8601 strings, so Dart's `DateTime.parse` works later without special casing.
9. Register routers in `main.py` under `/api`; exercise every route from `/docs`, including a filtered list, and create the composite index when Firestore asks for it.

## Phase 3 — Subcollection APIs (milestone: every endpoint in the list below responds)

1. Add Pydantic models: `Course` (`courseName`, `courseCode`, `attendancePercent`, plus `semester` constrained 1–4), `Notification` (`type`, `message`, `timestamp`, `read`), `Document` (`docType`, `status`, `fileUrl` nullable).
2. The `semester` field on a course is what gives you academic history: a semester 3 student carries courses tagged 1, 2, and 3, and the client asks for whichever term it wants to display.
3. Write `routers/courses.py`, `routers/notifications.py`, `routers/documents.py`, each mounted under `/api/students/{student_id}/...`.
4. `GET .../courses` accepts an optional `?semester=` filter and defaults to returning all of them.
5. Return `404` when the parent student does not exist, rather than silently creating an orphaned subcollection — Firestore will happily write to a path whose parent document is missing.
6. Reject a course whose `semester` exceeds the student's current `semester`; that state is always a data-entry mistake.
7. Default `timestamp` to server time on notification creation; default `fileUrl` to `null` and `status` to `pending` on document creation.
8. Validate `docType` and `status` with `Literal` types so the admin UI cannot introduce typo'd values that break the mobile app later.

## Phase 4 — Admin UI (milestone: build a full student, in any cohort, without opening the Firebase console)

1. Create `static/index.html`: a student list on the left, an edit form on the right, no framework, no build step.
2. Add a filter bar above the list with department, semester, and section dropdowns populated from `GET /api/catalog`, mapping directly to the list endpoint's query parameters.
3. In the student form, render department, semester, and section as dropdowns from the same catalog — never free-text fields. This is the main defence against cohort typos.
4. Create `static/app.js` with plain `fetch` calls against `/api/...` — same origin, so no CORS config needed.
5. Add a student detail view with three tables (courses grouped by semester, notifications, documents), each with inline add and delete.
6. Mount static files in `main.py` (`app.mount("/admin", StaticFiles(directory="static", html=True))`) and redirect `/` to `/admin`.
7. Keep styling to one small `styles.css`. Functional beats polished here, per your constraint.

## Phase 5 — Seed data and deploy (milestone: a public HTTPS URL your phone can hit)

1. Extend `app/academics.py` with a course catalog keyed by `(department, semester)` — about five courses each. For example BSCS semester 1: Programming Fundamentals (`CSC101`), Calculus and Analytical Geometry (`MTH104`), English Composition (`ENG101`), Applied Physics (`PHY101`), Islamic Studies (`HUM111`). Twelve `(department, semester)` pairs need filling in.
2. Write `scripts/seed_data.py` generating **3 students per cohort — 72 students across 24 cohorts**. Each student gets courses for every semester up to and including their current one, with randomised `attendancePercent` between 65 and 98, two or three notifications, and both document types.
3. Use Firestore **batched writes** (500 operations per batch maximum). The seed is roughly 1,300 writes; committing them one at a time over the network is slow enough to feel broken.
4. Make it idempotent — deterministic document IDs and overwrite-on-rerun — so you can reset after a bad demo without duplicating data.
5. Push the repo to GitHub, having double-checked that `secrets/` is absent from `git status`.
6. Create a Render **Web Service** from the repo: build `pip install -r requirements.txt`, start `uvicorn app.main:app --host 0.0.0.0 --port $PORT`.
7. Set `GOOGLE_SERVICE_ACCOUNT_JSON` in Render's environment variables by pasting the key file's contents. Never commit it.
8. Verify the public URL serves `/admin`, `/api/catalog`, and a filtered `/api/students?department=BSCS&semester=3&section=A`.
9. Add permissive CORS (`allow_origins=["*"]`) only if you intend to run the Flutter app on web; native Android and iOS do not enforce CORS.

## Full endpoint list by phase

- Phase 0: `GET /health`
- Phase 2, catalog: `GET /api/catalog`
- Phase 2, students: `GET /api/students` (optional `?department=&semester=&section=`), `POST /api/students`, `GET /api/students/{id}`, `PUT /api/students/{id}`, `DELETE /api/students/{id}` (cascading)
- Phase 3, courses: `GET /api/students/{id}/courses` (optional `?semester=`), `POST /api/students/{id}/courses`, `PUT` and `DELETE /api/students/{id}/courses/{courseId}`
- Phase 3, notifications: `GET` and `POST /api/students/{id}/notifications`, `PATCH` and `DELETE /api/students/{id}/notifications/{notifId}`
- Phase 3, documents: `GET` and `POST /api/students/{id}/documents`, `PUT` and `DELETE /api/students/{id}/documents/{docId}`

`GET /api/students` (list), its cohort filters, and `GET /api/catalog` are not in your original spec, but the admin UI cannot function without them. `PATCH` on a notification is the mark-as-read route — see Risk 3.

## Folder structure

```
e:\FYP\aicc-data-service\
  app\
    __init__.py
    main.py              # FastAPI app, router registration, static mount
    config.py            # env/settings
    firebase.py          # Admin SDK init, get_db()
    academics.py         # departments, semesters, sections, course catalog
    models.py            # Pydantic schemas
    serializers.py       # Firestore doc -> JSON-safe dict
    routers\
      __init__.py
      catalog.py
      students.py
      courses.py
      notifications.py
      documents.py
  static\
    index.html
    app.js
    styles.css
  scripts\
    check_firebase.py
    seed_data.py
  secrets\
    serviceAccountKey.json   # gitignored
  .env                       # gitignored
  .env.example
  requirements.txt
  .gitignore
  README.md
```

## Phase 6 — FUTURE MOBILE INTEGRATION (do NOT build now)

Scoped only, so the API shape does not have to change later:

1. Flutter `http`/`dio` client pointed at the Render base URL, with the URL in a config constant rather than hardcoded at call sites.
2. Dart model classes mirroring `StudentOut`, `Course`, `Notification`, `Document`, parsing ISO-8601 timestamps.
3. A repository layer so the data source can be swapped if real university APIs ever appear.
4. `GET /api/catalog` feeds any department/semester/section pickers in the app, so the cohort list is never hardcoded in Dart.
5. Teacher tracking stays entirely in the mobile app's own Firebase project — no teacher collection, endpoint, or field is added here.
6. Document generation (fee challan, roll number slip PDFs) is a separate later effort once you supply the design; it will likely require Firebase Storage in this project to host the generated files.

## Risks and review notes

1. **Document ID strategy is a now-or-never decision.** Firestore auto-IDs mean the Flutter app must already know an opaque ID it has no way to discover. Using the `registrationNumber` as the document ID makes `GET /api/students/SP25-BSCS-138` work naturally, which is almost certainly what a student-facing app wants. Retrofitting this after seeding 72 students means migrating every subcollection. Decide it in Phase 2, not later.

2. **Open write endpoints on a public URL are a demo-day hazard, not just a theoretical one.** You correctly flagged this as acceptable, but the practical failure mode is someone, or a crawler, issuing `DELETE /api/students/...` against your live URL an hour before the presentation — and with cascading delete now in place, one request destroys a student's entire record tree. A single shared-secret header checked on all non-GET routes is roughly ten lines and is not "complex auth." Strongly recommend it in Phase 2; I'll leave it out if you'd rather not.

3. **`read: true` on notifications implies a mobile write.** Marking a notification read is a `PATCH` from the phone, which contradicts both "mobile only does GETs" and "no auth." Either accept that the mobile app writes to an unauthenticated endpoint, or treat `read` as display-only data you toggle from the admin UI. Decide before Phase 3.

4. **Composite indexes are a scheduling risk, not just a technical one.** The three-way cohort filter needs an index that takes a minute or two to build and cannot be created until the query has failed once. Do not discover this the morning of the demo — trigger it in Phase 2, step 9.

5. **Per-course attendance as a bare percentage may not survive contact with the UI.** If any screen shows "you can miss N more classes" or "3 of 45 absences," a percentage alone cannot produce it. Storing `classesHeld` and `classesAttended` and deriving the percent costs nothing now and is a data migration later.

6. **`cgpaOverall` exists but courses carry no grade or credit hours.** Now that courses are tagged by semester, a per-semester GPA breakdown is an obvious screen to build, and it needs `creditHours` and `grade` per course. Adding both fields in Phase 3 is nearly free; adding them after seeding 900 course documents is not.

7. **Three students per section is thin for a realistic demo but right for a first seed.** A real section holds 30 or more. Seventy-two students already exercises every filter and every cohort; if a screenshot of a class list needs to look plausible, raise the count for one or two sections only rather than all 24, since writes scale linearly against the daily free-tier quota.

8. **The department taxonomy is now hardcoded in three places** — `academics.py`, the Pydantic `Literal` types, and the seed course catalog. That is acceptable for a fixed demo, but derive the `Literal` types from the `academics.py` constants rather than retyping the strings, or adding a fourth department later will fail silently in whichever place you forget.

9. **Render's free tier sleeps after about 15 minutes of inactivity**, and the first request afterward can take 50 or more seconds. Warm the URL immediately before demoing, or set up a simple keep-alive ping.

10. **The Firestore region is permanent.** Choosing the default `us-central1` adds avoidable latency to a demo run in Pakistan.

11. **Scope creep watch.** The document-generation phase is where this project will try to grow — PDF layout, Firebase Storage, signed URLs, and billing changes all arrive together. Keeping `fileUrl` as a plain nullable string, as you specified, is the right call; resist adding a "generate" button to the admin UI until the design exists. The second creep risk is the academic catalog: timetables, course prerequisites, and instructor assignments all feel like natural neighbours of the cohort model and all belong outside this MVP.
