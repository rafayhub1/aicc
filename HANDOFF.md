# AICC · January FYP handoff

**Target demonstration** — 5 January 2027 · **Budget** — PKR 0 · **Android demo** — 1.2.1+4

The Flutter client uses [our Render service](https://aicc-data-service.onrender.com/health) and Firebase. The service is a university data simulator. LGU has supplied no live API. Use demo records only. The active academic catalog covers four semesters. The independent mobile project stores accounts, chat sessions and messages.

## Start here

Open the [repository](https://github.com/rafayhub1/aicc) on a computer with Git, the Android SDK and Flutter. Start a branch from current main. If using the source archive, extract the entire folder and open it in the editor. Read this file before asking ChatGPT to edit the project. A ChatGPT Plus subscription does not grant access to the GitHub repository, Firebase, Render, or an API.

```powershell
git clone https://github.com/rafayhub1/aicc.git
Set-Location aicc
git switch -c partner/campus-checks
Set-Location aicc
flutter pub get
dart analyze lib test
flutter test
flutter run
```

Local checks used Flutter 3.47.2 and Dart 3.13.2. Run `flutter build apk --release` from the Flutter folder to create `build/app/outputs/flutter-apk/app-release.apk`. The project currently signs Android release builds with a development key. Use this build for the demo. A different computer may sign with a different key. Keep the original installation and local map edits backed up before changing builds.

The default address in `aicc/lib/core/api_config.dart` points to Render. A custom address saved at login takes precedence. A cold start on the free instance can take a while. Open the health link before the demonstration and expect status ok and version 0.6.0. The [admin page](https://aicc-data-service.onrender.com/admin/) requires separate access.

## Three-floor map and API

In the Android app, open **Home → Campus map** or **Navigation Mode** from the drawer. Tap **Try Gate 3 → Senior computer lab** for the same example as the web planner. The original ground plan, admin edits and 2D, 2.5D and 3D views remain available. The bundled route has 11 steps and about 146 metres of walking excluding the stairs. Step 6 leads up the East wing stairs. Step 7 shows the first-floor landing. Step 8 continues on the second floor.

Use the chevrons on the green instruction card to move one step at a time, or tap **Directions** to jump to a numbered instruction. The green marker follows the selected instruction manually. **Fit floor** in the top bar shows the full level. The target button on the map fits the route again. To change your destination, tap another room or use search. Tap **Current location** to change your start. **Clear** resets both selections. The demo shortcut is hidden when step-free routing is enabled because there is no verified lift.

[Open the interactive map](https://aicc-data-service.onrender.com/navigation/). Select a start and destination, or search for a place. Follow the blue arrows and use the floor button when you reach a stairwell. On Ground → Second, the First-floor view shows the intermediate landing. Use Fit floor to see all corridors and zoom in for more labels. The Android app includes the same routing data and works without network access once Navigation Mode opens.

There are 119 Ground, 70 First and 70 Second locations. Names such as “Classroom B east 2” describe a position on the plan. Verify them with actual signs. Some doors, corridors and accessible links need a walk-through. The nine matched stair cores include the library and both east-wing landings. The app avoids inventing a lift connection.

The uploaded FastAPI navigation design is adapted in [navigation.py](aicc-data-service/app/routers/navigation.py). The server reads an exported graph instead of requiring a separate PostgreSQL service. It exposes no additional write endpoint. GET /navigation/locations lists stable place IDs and numerical IDs for this graph version. GET /navigation/plan supplies the floor drawings’ path geometry. POST /navigation/path accepts the original start_id and end_id and the optional step_free flag. Each point has a floor. Always draw the returned legs separately. Coordinates are local to their floor.

```powershell
$api = 'https://aicc-data-service.onrender.com/navigation'
$route = Invoke-RestMethod -Uri "$api/path" -Method Post -ContentType 'application/json' -Body '{"start_id":"gf_gate_02","end_id":"f2_computer"}'
$route.legs | Select-Object floor, from, to, directions
```

After editing the ground JSON or Dart atlas, run `flutter test tool/export_navigation.dart` from the Flutter folder. Commit the refreshed `aicc-data-service/data/navigation.json` with the mobile changes and rerun both suites. Local admin drafts never enter this export.

## What to demonstrate

1. In UniBot ask “What is my attendance?”, then “Which is lowest?” and “Make a study plan”. The plan prioritizes attendance. No grades or timetable are inferred.
2. Say “Set my target to 90%”. Reopen the conversation from History and ask “Which ones are below my goal?” Check that fresh data is used. Start a new chat and verify the default 80% benchmark. A personal target does not change university policy.
3. Ask “How many classes can I miss?” then provide counts such as “17 out of 20”. The scenario assumes equal class weights. Counts entered here do not modify a record.
4. Ask “When does the library open?”, “What about Sundays?” and “In Urdu”. The handbook specifies university timings, without exact hours. Try “Can I skip classes and still sit the final?” and choose one of the offered rules by number.
5. Ask “Take me to the senior computer lab”. Open the route, choose Gate 3, switch between Ground and Second, reverse it and view Directions. Check voice instructions on a phone. Selecting step-free routing must reject floor changes where no accessible link has been verified.

## Where to edit

| Area | Files and behavior |
| --- | --- |
| Student assistance | `aicc/lib/chat/academic_assistant.dart` and `chat_engine.dart`. Course data comes from the AICC service. Inference and planning run on the device. The saved assistant message source carries the selected semester and attendance goal. |
| Memory and UI | `aicc/lib/screens/chat/chat_screen.dart`, `screens/history/chat_history_screen.dart` and `services/chat_repository.dart`. The Firestore query filters by account and session. Chats persist in Firebase, including personal replies. The handbook receives up to three completed handbook exchanges. Use History to delete a chat. |
| Handbook | `aicc-data-service/app/conversation.py` resolves short follow-ups and numbered choices against known entries. BM25 and a character trigram TF-IDF nearest-neighbor classifier operate on 100 multilingual Q&As. The service reads `aicc-data-service/docs/lgu_aicc_qa_knowledge_base (1).md`. Keep the Flutter docs copy synchronized. No hosted generative text model is enabled. Existing speech transcription still requires the configured Groq key and available quota. |
| Navigation | `aicc/assets/navigation/nodes.json` contains the corrected B and C passages and entrances. `aicc/lib/features/navigation_mode/domain/sheet_map.dart` splits paths at doors and runs A*. `campus_atlas.dart` defines the upper corridor networks and matching stairs. The upper diagrams are drawn by `presentation/upper_plan.dart`. |
| Regression checks | `aicc/test/unibot_test.dart`, `aicc/test/navigation_mode/` and `aicc-data-service/tests/test_conversation.py`. |

## Running the service locally

From the repository root, in a fresh PowerShell window with Python installed, run the following. Local validation used Python 3.14.6.

```powershell
Set-Location aicc-data-service
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:DISABLE_EMBEDDINGS='1'
.\.venv\Scripts\python.exe -m unittest discover -s tests
.\.venv\Scripts\python.exe -m uvicorn app.main:app --port 8000
```

The health check, handbook tests and text questions work without a service account. Firebase-backed routes need separately provisioned credentials. Use `.env.example` for variable names only. Never paste private keys, passwords, access tokens or student records into ChatGPT, Git, or the handoff archive. Do not reseed a shared database to run tests. Render deploys the service from main under `aicc-data-service`. Check the deploy commit after merging. Keep the free plan and large embeddings disabled.

## Partner priorities before January 5

- Walk Gate 3 to the library and both computer labs. Check both sides of Block B and the nine mapped stair cores. Record the floor, start, destination, first incorrect turn and a marked-up sketch. Check that the level and direction are correct in reverse.
- The architectural sheets 4–6 supplied the geometry. Upper floors cover selected connected wings. Classroom labels are positional. Verify official room numbers, doors, closures, accessible alternatives and any detached wings before extending coverage. Distances approximate horizontal travel. This is a route preview without live indoor positioning. No lift or third floor was assumed.
- The local admin mapping draft overrides the bundled ground map. Use a clean test device to check the new layout. Preserve custom work before using “Restore original map”, which clears that device’s draft.
- On two separate test accounts check sign-in, chat resume and deletion, document links, record isolation, microphone permissions and offline behavior. Verify Firestore rules and backend authorization before any real student use. Academic routes are for demo data. Avoid adding private records.
- For a new ChatGPT session, share this file and the clean source archive. Ask it to run the tests first, then fix one verified issue per commit and document the physical route or conversation used as evidence.
