---
name: AICC Mobile App Build
overview: Build the AICC Flutter student app one milestone at a time. The work starts by creating and connecting a second, mobile-only Firebase project, then splits the original 15 milestones into 21 smaller ones with a strong focus on UI/UX. After each milestone I stop for you to check it on the phone.
todos:
  - id: m0
    content: "M0: Create second Firebase project (aicc-mobile), flutterfire configure, add packages, init Firebase"
    status: completed
  - id: m1
    content: "M1: Verify Railway backend URL with temporary /health + /api/catalog button"
    status: completed
  - id: m2
    content: "M2: Design tokens and ThemeData in core/theme.dart"
    status: completed
  - id: m3
    content: "M3: Reusable widget kit + temporary gallery screen"
    status: completed
  - id: m4
    content: "M4: Animated splash, shared transitions, routing, AuthGate stub"
    status: completed
  - id: m5
    content: "M5: Backend models + ApiService with typed errors/timeouts"
    status: completed
  - id: m6
    content: "M6: Mobile Firestore models/repositories + security rules"
    status: completed
  - id: m7
    content: "M7: Shared document WebView viewer"
    status: completed
  - id: m8
    content: "M8: Sign up against backend + Firebase Auth + signup event"
    status: completed
  - id: m9
    content: "M9: Login, session persistence, SessionProvider"
    status: completed
  - id: m10
    content: "M10: Drawer navigation shell with placeholders and logout"
    status: completed
  - id: m11
    content: "M11: Home dashboard with CGPA ring, attendance average, courses"
    status: completed
  - id: m12
    content: "M12: Chat UI + rule-based engine + knowledge base"
    status: completed
  - id: m13
    content: "M13: Live-data chat routing + session/message persistence"
    status: completed
  - id: m14
    content: "M14: Voice input (speech_to_text) and output (flutter_tts) with permissions"
    status: completed
  - id: m15
    content: "M15: Chat history list, replay, delete, clear all"
    status: completed
  - id: m16
    content: "M16: Merged notifications with mark-read and document open"
    status: completed
  - id: m17
    content: "M17: Seed faculty + teacher search and detail"
    status: completed
  - id: m18
    content: "M18: Polish pass (states, transitions, accessibility)"
    status: in_progress
  - id: m19
    content: "M19: Indoor navigation CustomPainter map"
    status: pending
  - id: m20
    content: "M20: Final QA against definition of done + release APK"
    status: pending
isProject: false
---

# AICC Mobile App: Revised Milestone Build Plan

## What the code shows today

- [aicc/pubspec.yaml](aicc/pubspec.yaml) and [aicc/lib/main.dart](aicc/lib/main.dart) are still the default Flutter counter template. Firebase is **not** set up yet: there are no Firebase packages, no `firebase_options.dart` and no `google-services.json`. Your doc says this is already done, so Milestone 0 below covers creating that second Firebase project for the mobile app.
- The backend in [aicc-data-service/app/models.py](aicc-data-service/app/models.py) differs from the doc in a few places. The Dart models will use the backend's real names:
  - Student: `id`, `name` (already exists, so no reseed is needed), `registrationNumber`, `department`, `semester`, `section`, `cgpaOverall`. The `id` equals the registration number, for example `FA26-BSCS-001`.
  - Course: `id`, `courseName`, `courseCode`, `attendancePercent`, `semester`
  - Notification: `id`, `type`, `message` (not title/body), `read`, `timestamp` (an ISO date string)
  - Document: `id`, `docType`, `status`, `fileUrl` (can be null)
  - Marking a notification read uses `PATCH /api/students/{id}/notifications/{nid}` with the body `{"read": true}`.

## Architecture

```mermaid
flowchart LR
  App[AICC Flutter App]
  App -->|"http (read only, plus PATCH read)"| Api[aicc-data-service on Render]
  Api --> DummyFs[(Firestore aicc-dummy-data)]
  App -->|"firebase_auth + cloud_firestore"| MobileFb[Firebase project aicc-mobile]
  MobileFb --> Coll["users, activity_events, chat_sessions, chat_messages, faculty"]
```



## Folder layout

```
lib/
  main.dart, app.dart              // app root, theme, route setup, auth check
  core/      theme.dart, api_config.dart, transitions.dart, formatters.dart
  models/    student, course, app_notification, student_document, faculty, chat_session, chat_message, activity_event
  services/  api_service.dart, auth_service.dart, activity_service.dart, chat_repository.dart, faculty_repository.dart, voice_service.dart
  chat/      chat_engine.dart (rule-based), knowledge_base.dart
  providers/ session_provider.dart (holds the current student)
  widgets/   app_button, app_card, skeleton, empty_state, error_state, status_pill, app_text_field, document_webview
  screens/   splash, auth/, home/, chat/, history/, notifications/, teachers/, navigation/
```

State is managed with `provider`, since it is simple and was already in your original plan.

## UI/UX standards for every milestone

- Brand palette, Inter font, 8pt spacing grid, 12-16px rounded cards, 24px pill shapes.
- No blank screens: skeleton loaders while data loads, a friendly empty state with an icon, and an error state with a Retry button.
- Render's free tier sleeps when idle. The first request after a sleep shows "Waking up server..." with a longer timeout (about 60 seconds).
- Fade and slide page transitions, tap feedback on everything tappable, and subtle animations (staggered list entry, chat typing indicator).
- Keyboard-safe forms, show/hide password, inline validation, and touch targets of at least 48dp.

## Rules carried over from your doc

- I build **one milestone at a time**, run it on the phone, summarize it, then ask "Ready to continue to Milestone N?"
- I stop and give numbered, plain-language steps for every manual step: console clicks, installs, URLs, permissions.

---

## Milestones

### Setup and foundations

**M0: Create and connect the mobile Firebase project.** These are manual steps; I'll walk you through each one.

1. In the Firebase Console, create a new project, `aicc-mobile`. This is separate from `aicc-dummy-data`.
2. Turn on Authentication with the Email/Password sign-in method.
3. Create a Firestore database in `asia-south1`, starting in test mode.
4. Install Node.js and the Firebase command-line tool (`npm i -g firebase-tools`), then run `firebase login`.
5. Install the FlutterFire tool (`dart pub global activate flutterfire_cli`), then run `flutterfire configure --project=aicc-mobile --platforms=android`.
6. On the code side, I run `flutter pub add firebase_core firebase_auth cloud_firestore provider intl google_fonts http`, set Android `minSdk` to 23, and call `Firebase.initializeApp()` in `main.dart`.

To verify, the app launches on the phone and logs "Firebase initialized".

**M1: Backend connectivity.** Confirm the public Render URL works; if the backend isn't deployed yet, I'll walk you through the Render deploy steps. A temporary button calls `/health` and `/api/catalog`. Once both respond, I remove the button.

**M2: Design tokens and theme.** `core/theme.dart` holds the colors, text styles, spacing, corner radius and shadow values, plus `ThemeData` for the app bar, inputs, buttons and the drawer.

**M3: Reusable widget kit.** Primary and secondary buttons (with a loading state), card, text field, a shimmer skeleton, empty-state and error-state widgets, and a status pill. A temporary "widget gallery" screen lets you check them visually, then I remove it.

**M4: Splash screen, transitions and routing.** An animated branded splash screen, shared page transitions in `core/transitions.dart`, named routes, and an auth check (placeholder for now).

### Data plumbing

**M5: Models and API client.** All backend models with `fromJson`. `api_config.dart` holds the base URL. `ApiService` gets typed errors (`NotFound`, `Offline`, `ServerAsleep`, `Unknown`), timeouts and one retry.

**M6: Mobile Firestore layer.** Firestore models, plus `ActivityService`, `ChatRepository` and `FacultyRepository`. I'll give you Firestore security rules to paste in the console (each user can only access their own data, and `faculty` is read-only), and any composite indexes needed (also manual).

**M7: Shared document viewer.** `widgets/document_webview.dart` opens the challan and roll-slip pages with a progress bar, an error state with Retry, and a refresh button. This needs `flutter pub add webview_flutter`.

### Authentication

**M8: Sign up.** The registration number is converted to uppercase and its format is checked, then looked up with `GET /api/students/{reg}`. If the lookup returns 404, the app shows "not found in university records". If it's found, the app creates an account with the email `{reg-lowercase}@aicc-demo.local`, saves a `users/{uid}` profile with `{registrationNumber}`, and writes a `signup` event. I'll give you multiple real seeded registration number to test with.

**M9: Login and session persistence.** Login shows one generic error message on failure and writes a `login` event. The auth check sends signed-in users straight to Home, and `SessionProvider` loads the student once.

### App shell and content

**M10: Navigation drawer.** The drawer header shows an avatar with initials, the name and the registration number. Items appear in the order from your doc. Indoor Navigation shows a "Coming soon" badge. Log Out asks for confirmation, writes a `logout` event and signs out. Each item opens a placeholder screen with the right title and icon.

**M11: Home dashboard.** A greeting header card, then info chips (department, semester, section), an animated CGPA ring, and attendance averaged across the current semester's courses (calculated in the app). Below that are a course list with progress bars, quick-action tiles (New Chat, Documents, Teachers), pull-to-refresh and skeleton loaders.

### AI chat and voice (core feature)

**M12: Chat UI and the rule-based engine.** Chat bubbles, a typing indicator, suggested-question chips, auto-scroll and a mic button that is only a visual toggle for now. `chat_engine.dart` matches keywords against `knowledge_base.dart` for FAQs and policies.

**M13: Live-data answers and saving chats.**

- Fee and roll-slip questions call the backend and show a "View document" card that opens M7's viewer.
- Course and attendance questions call the backend.
- Teacher questions read the Firestore faculty collection.

Each chat is saved as a `ChatSession` with its `ChatMessage`s, and leaving a chat writes a `chat_completed` event.

**M14: Voice input and output.** Run `flutter pub add speech_to_text flutter_tts`. As a manual step, add the `RECORD_AUDIO` permission (and a speech-recognition `<queries>` entry) to `AndroidManifest.xml`. The app asks for microphone permission on first use, shows an animated listening wave with live transcription, and offers a speaker toggle that reads replies aloud. If permission is denied, it shows a clear message.

**M15: Chat history.** Sessions are listed newest first and grouped by Today, Yesterday and Earlier. Tapping one replays it read-only. Swipe to delete with Undo, select several to delete together, and "Clear all" with a confirmation dialog.

### Remaining modules

**M16: Notifications.** Backend notifications and the app's own activity events are merged and sorted by time, with relative times ("2h ago"), unread dots, an unread count in the drawer, and filter chips (All / Unread / Documents). Tapping a document notification opens the viewer. Marking read uses PATCH for backend items and a Firestore update for the app's own events.

**M17: Faculty seed data and teacher tracking.** As a manual step, you run a one-off seed of 30-40 fictional faculty, 10-12 per department suppose for generic subjects like english composition or maths stas teachers from department cs can teach the similar course in department of bba or psy and some teachers who taught a subject in first semester can also teach an advace subject similerr to tht one in 3rd or 4rth semester some teachers teach multiple sections or departments  or semsters (I'll give the exact steps). The screen has instant search in the app, department filter chips, cards with status pills, and a detail page with tap-to-call show number and tap-to-email show email 

**M18: Polish pass.** Consistency checks across every screen (spacing, icons, transitions), no-internet and server-asleep states, accessibility (contrast, readable text sizes, semantic labels), and haptic feedback.

**M19: Indoor navigation.** A `CustomPainter` map on a 1000x800 canvas, From/To pickers, buildings colored by category, an animated dashed route line between fixed walkway points, and pinch-to-zoom.

**M20: Final QA and release APK.** Walk through the full "definition of done" checklist from your doc on the phone, then build `flutter build apk --release` for the demo.