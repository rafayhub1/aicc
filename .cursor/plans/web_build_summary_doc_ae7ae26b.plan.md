---
name: Web build summary doc
overview: Create one handover markdown file that documents everything built so far in aicc-data-service (backend, data model, API, admin portal, document pages, seed data), written so it can be pasted into a Claude conversation to plan the Flutter mobile app.
todos:
  - id: write-doc
    content: Write e:/FYP/AICC_WEB_BUILD_SUMMARY.md with all 13 sections, based on the actual code
    status: pending
  - id: verify-facts
    content: Cross-check endpoints, fields, allowed values, fees, and seed numbers in the doc against the source files
    status: pending
isProject: false
---

# Web Build Summary Doc (handover for mobile planning)

## Output

One new file: [e:/FYP/AICC_WEB_BUILD_SUMMARY.md](e:/FYP/AICC_WEB_BUILD_SUMMARY.md). It sits at the repo root, so it covers both `aicc-data-service/` and the `aicc/` Flutter folder. It is written to stand alone: someone reading it in Claude, without the code, should understand the whole system. No code changes are involved.

Every fact below comes from reading the actual code, not the plan files. Where the plans and the code disagree, the doc follows the code.

## Sections the file will contain

1. **Project snapshot**: what AICC (Campus Companion) is, the two folders, the tech stack (Python 3.14, FastAPI 0.4.0, firebase-admin, Jinja2, Chart.js, and a separate Firestore project `aicc-dummy-data` in region `asia-south1`), and an architecture mermaid diagram showing the admin UI, the future Flutter app, FastAPI, and Firestore.

2. **Current status, honestly stated**:
   - Built and working locally: the API, the admin portal, the dashboard, both document pages, and the seed script.
   - Not done yet: the `aicc-data-service` git repo has no commits and no remote, so the Render deploy (set up in [render.yaml](e:/FYP/aicc-data-service/render.yaml)) has not actually happened, even though the first plan marks it complete.
   - The Flutter app at `aicc/` is still the default `flutter create` template: only `cupertino_icons` in its dependencies and the counter demo in `lib/main.dart`.

3. **Academic structure**, taken from [app/academics.py](e:/FYP/aicc-data-service/app/academics.py):
   - The three departments (`BSPSY`, `BSCS`, `BBA`), semesters 1 to 4, and sections A and B, giving 24 cohorts.
   - The intake prefix for each semester (1 is `FA26`, 2 is `SP26`, 3 is `FA25`, 4 is `SP25`) and the registration number format `FA26-BSCS-014`.
   - The full course catalog: all 60 course codes and names, grouped by department and semester.

4. **Firestore data model**:
   - The `students/{registrationNumber}` document and its three subcollections: `courses`, `notifications`, and `documents`.
   - Every field with its type and validation rules, from [app/models.py](e:/FYP/aicc-data-service/app/models.py).
   - The allowed values for the fixed-choice fields:
     - Notification `type`: `fee_challan_ready`, `roll_slip_ready`, `sign_in`, `other`.
     - Document `docType`: `fee_challan`, `roll_number_slip`.
     - Document `status`: `pending`, `ready`.
   - The document ID rules: a student's ID is its registration number; seeded courses use IDs like `3_CSC301`; seeded notifications are `notif_1` to `notif_3`; and document records use `fee_challan` and `roll_number_slip` as their IDs.

5. **Complete API reference**, with sample JSON for each endpoint:
   - `GET /health` and `GET /api/catalog`.
   - Students: list (with `department`, `semester`, and `section` filters), `POST`, `GET`, `PUT`, `PATCH`, and a `DELETE` that also removes all three subcollections. A `PUT` that changes the registration number moves the document to a new ID, and returns 409 if that ID is already taken.
   - Courses: `GET` with an optional `?semester=` filter, `POST`, `PUT`, and `DELETE`. A course cannot have a semester later than the student's current semester.
   - Notifications: `GET`, `POST` (the timestamp is set by the server), `PATCH` to change `read`, and `DELETE`.
   - Documents: `GET`, `POST`, `PUT`, `PATCH`, and `DELETE`. When no `fileUrl` is stored, the API fills it in from the request's base URL.
   - `GET /api/stats`: every field in the response, the 5-minute cache, the `?refresh=true` option, and the rule that a student is "at risk" below 75% average attendance (the response lists at most 12).
   - Error behaviour: 400, 404, 409, and 422 codes, with errors returned in a `detail` field.

6. **Public document pages**, from [app/routers/docs_pages.py](e:/FYP/aicc-data-service/app/routers/docs_pages.py):
   - The two URLs: `/students/{id}/fee-challan` and `/students/{id}/roll-slip`.
   - Fee challan: three copies on one page, itemised fees from [app/fees.py](e:/FYP/aicc-data-service/app/fees.py) totalling 120k for BSPSY, 150k for BSCS, and 100k for BBA, the amount in words, a fixed challan number per student (`AICC-2026-######`), and issue and due dates based on the session.
   - Roll number slip: a table of the current semester's courses, falling back to the course catalog when none are stored.
   - States: the page returns 200 with "Not issued yet" when a document is pending and a styled 404 when the student doesn't exist. The `<meta name="aicc-document-state">` and `aicc-document-type` tags let a webview detect which state it is showing.
   - Printing uses A4 sizing and a "Print / Save as PDF" button.

7. **Admin portal**, at `/admin` (files in `static/`):
   - A sidebar with Dashboard and Students views, dark mode, and a collapsible sidebar, both remembered in `localStorage`.
   - The dashboard: four headline numbers, four charts, and the at-risk table.
   - The Students view: filters, search, a student list, profile, courses, notifications, and documents tabs, add, edit, and delete throughout, a confirm dialog before deleting, and pop-up status messages.

8. **Seed data**, from [scripts/seed_data.py](e:/FYP/aicc-data-service/scripts/seed_data.py):
   - 72 students, 3 per cohort, with CGPAs between 2.35 and 3.95.
   - Courses for every semester up to the student's current one, with attendance between 65% and 98%.
   - Three notifications each, where only `notif_3` is marked read.
   - The fee challan is ready or pending depending on the student (fixed per student); the roll slip is always ready.
   - The script is safe to re-run, supports `--wipe`, and writes in batches of up to 500.

9. **Configuration and running it**: the `.env` variables `SERVICE_ACCOUNT_PATH` and `GOOGLE_SERVICE_ACCOUNT_JSON`, the local run commands, `scripts/check_firebase.py`, the Render steps, and the free-tier limits (the service sleeps when idle, and Spark plan quotas apply).

10. **Design tokens for visual consistency**: the accent greens (`#1f9d62`, `#127246`), neutrals, the danger, warning, and info colours, the four chart colours, the dark-mode surfaces, the Inter and Plus Jakarta fonts, and a 14px border radius. These let the mobile app match the portal's look.

11. **Known gaps and decisions still open for the mobile app**:
   - The API has no authentication, and all write endpoints are open.
   - There is no student login or identity mapping yet. Teacher tracking lives in the mobile app's own Firebase project.
   - The notification `PATCH` would be the phone's only write.
   - Courses have no credit hours, no grades, and no classes held or attended counts; only a percentage is stored.
   - CORS is not configured. That only matters for Flutter web.
   - Nothing is deployed and there are no commits.
   - The fees and catalog are hardcoded in Python.

12. **Mobile integration contract**: which endpoints the app would call on each likely screen (profile, courses and attendance by semester, notifications, document list, and a webview for the challan and slip), the Dart models the app needs (`Student`, `Course`, `AppNotification`, `StudentDocument`, `Catalog`), how to parse the ISO-8601 timestamps, and the base URL kept in a single config setting.

13. **Suggested questions to discuss with Claude**: a short list of open decisions, such as how students log in, whether the app can write anything, offline caching, and push notifications versus polling.

## Style

Plain markdown headers and bullet lists, with tables only for the endpoint list and field definitions. It includes one architecture diagram and one data-model diagram in mermaid, with no emojis.
