---
name: Indoor AR milestones
overview: Replace outdoor campus navigation with admin-recorded indoor AR paths. Work stops after every milestone until you verify it and say to continue. Unity is not used.
todos:
  - id: m1-router
    content: "Milestone 1: indoor model, Dijkstra router, indoor_copy.dart, unit tests. Stop for user verification."
    status: completed
  - id: m2-api
    content: "Milestone 2: Firestore indoor_maps, rules, FastAPI CRUD, Flutter repository, backend test. Stop for user verification."
    status: completed
  - id: m3-remove-outdoor
    content: "Milestone 3: delete outdoor map stack, text indoor student screen, typed admin editor. Stop for user verification."
    status: completed
  - id: m4-admin-ar
    content: "Milestone 4: admin ARCore drop, name, English statement, delete, save. Stop for user verification."
    status: completed
  - id: m5-student-ar
    content: "Milestone 5: student pose lock, AR arrows, saved statements, I am here. Stop for user verification."
    status: completed
isProject: false
---

# Indoor AR navigation, milestone by milestone

Unity is not used. The folder `Indoor navigation paths/IndoorNavPlaceNote` stays on disk and is not imported. Android only, Flutter plus ARCore. Chat, login, students, and teachers stay.

After each milestone the work stops. You run the check for that milestone and reply to continue. The next milestone does not start before that.

Fixed English UI lines live in one new file, [aicc/lib/core/indoor_copy.dart](aicc/lib/core/dart). You change wording there only. Sentences the admin types (`Turn left`, `Open the door`) are saved on each point, not in that file.

## How a recording is stored

The first dropped point is the origin, `0, 0, 0`. Every later point stores the phone pose at the tap, in metres from that origin: `x` right, `y` up, `z` forward. These are not GPS coordinates.

A new point is linked only to the point dropped immediately before it. That link is the edge. The walk the admin chose is the only walk students can follow. Two points are never joined just because they are close, so a path cannot jump through a wall.

```mermaid
flowchart LR
  AdminWalk["Admin drops points"] --> IndoorMaps["indoor_maps"]
  IndoorMaps --> StudentPick["Student picks start and destination"]
  StudentPick --> Arrows["AR arrows and saved English line"]
```

## Milestone 1 — Path math and copy

No screens and no deletions.

- Add `IndoorPoint` (`id`, `name`, `statement`, `x`, `y`, `z`) and `IndoorArea` (`id`, `name`, `points`, `edges`) in [aicc/lib/models/indoor_map.dart](aicc/lib/models/indoor_map.dart).
- Add [aicc/lib/services/indoor_router.dart](aicc/lib/services/indoor_router.dart). Dijkstra on edge length in metres. Same start and destination returns an empty path. A missing name returns an empty path.
- Add [aicc/lib/core/indoor_copy.dart](aicc/lib/core/indoor_copy.dart) with the start line `Stand at the start and face along the corridor, then tap Start.` plus button labels (`Drop point`, `Delete point`, `Save area`, `I am here`, `Start`).
- Unit tests: a chain Gate to Hall to Room, a deleted middle point that breaks the chain, and a statement that is returned with its point.

Done when `flutter test` for the new tests passes.

Your check: read the test names and confirm the path cases match how you want to walk. Reply to continue.

## Milestone 2 — Save and load areas

- Firestore collection `indoor_maps/{id}` with `name`, `points`, `edges`. Rules in [aicc/firestore.rules](aicc/firestore.rules): any signed-in user can read, only an admin can write. Mirror the existing `places` rule style.
- FastAPI in a new [aicc-data-service/app/routers/indoor_maps.py](aicc-data-service/app/routers/indoor_maps.py), registered from [aicc-data-service/app/main.py](aicc-data-service/app/main.py): list and get for students, admin create, update, and delete. Same admin check as [aicc-data-service/app/routers/places.py](aicc-data-service/app/routers/places.py).
- Flutter model load/save through the existing API client, plus a repository cache so a saved area opens again without a new mapping walk.
- Backend test: create an area, list it, update a point statement, delete the area.

The outdoor `campus_graph` API stays until Milestone 3 so this step cannot break the current app.

Done when the backend test passes and a round-trip from the Flutter repository returns the same names and statements.

Your check: confirm one sample area can be saved and read back. Reply to continue.

## Milestone 3 — Remove outdoor navigation

The map tab becomes a text indoor screen. No camera yet, so this can be checked on an emulator.

Delete:

- [aicc/lib/screens/map/campus_map_screen.dart](aicc/lib/screens/map/campus_map_screen.dart)
- [aicc/lib/screens/admin/admin_graph_screen.dart](aicc/lib/screens/admin/admin_graph_screen.dart)
- [aicc/lib/services/campus_router.dart](aicc/lib/services/campus_router.dart)
- [aicc/lib/services/route_instructions.dart](aicc/lib/services/route_instructions.dart)
- [aicc/lib/models/campus_graph.dart](aicc/lib/models/campus_graph.dart)
- [aicc/lib/providers/map_request.dart](aicc/lib/providers/map_request.dart) and its use in [aicc/lib/screens/shell/main_shell.dart](aicc/lib/screens/shell/main_shell.dart)
- Outdoor router tests
- Packages once nothing imports them: `flutter_map`, `flutter_map_animations`, `latlong2`, `geolocator`, `mobile_scanner`, `qr_flutter`

Keep chat and the places list. Strip map-only pieces:

- Mini map and Google Maps direction links in [aicc/lib/widgets/place_card.dart](aicc/lib/widgets/place_card.dart) and [aicc/lib/screens/chat/chat_screen.dart](aicc/lib/screens/chat/chat_screen.dart)
- The pin map and the graph button in [aicc/lib/screens/admin/admin_place_form_screen.dart](aicc/lib/screens/admin/admin_place_form_screen.dart) and [aicc/lib/screens/admin/admin_places_screen.dart](aicc/lib/screens/admin/admin_places_screen.dart)
- `/places/graph` and `/admin/places/graph` in [aicc-data-service/app/routers/places.py](aicc-data-service/app/routers/places.py), and the `campus_graph` block in [aicc/firestore.rules](aicc/firestore.rules)

Replace `ShellTab.map` with an indoor screen:

- Choose an area, a start name, and a destination name.
- Show the ordered steps as text: point name plus the admin's English statement.
- Empty areas show a short line from `indoor_copy.dart`.

Admin gets a non-camera editor on the places tab: area name, add point (name, English statement, and metres typed in for this milestone only), delete selected point and its edges, save. Typed metres let you verify the path before a phone camera is required. Milestone 4 fills those metres from the camera instead of the keyboard.

Done when the app builds, the old map is gone, chat still answers, and a typed area shows the correct step list for a student account.

Your check: log in as admin, save a three-point area, log in as a student, and read the steps. Reply to continue.

## Milestone 4 — Admin camera mapping

New admin screen from the places tab. ARCore session on Android.

- Area name.
- Camera preview and the live pose.
- **Drop point** only on tap. The first drop is `0, 0, 0`. Later drops store metres from that first pose.
- Dialog: free name (room, door, gate, hall, or anything else) and the English statement. Both required before the point is kept. The statement may be a short line such as `Turn left`.
- The new point links only to the previous kept point.
- A list selects a point. **Delete point** removes it and its edges.
- **Save area** uses the Milestone 2 API.
- On-screen labels come from `indoor_copy.dart`.

The typed-metres fields from Milestone 3 leave this screen. The student text screen from Milestone 3 still works for areas saved here.

Done when a real Android phone records three points in a corridor, deletes one, saves, and the student text screen shows the remaining names and statements.

Your check: walk one short corridor with your admin account. Reply to continue.

## Milestone 5 — Student AR follow

Replace the text-only student view with the camera. The text steps stay available as a list behind a button, using the same strings.

- Student picks the area, the start name, and the destination name.
- Camera opens with the line from `indoor_copy.dart`.
- **Start** locks the phone to that start point and aims the first edge along the direction the phone is facing.
- The indoor router builds the path. An arrow sits in the direction of the next point. The banner shows that point's saved English statement.
- When the phone is within about 1 metre of the current point, the next arrow and the next statement appear.
- **I am here** opens the area's names. Choosing one locks the pose again and rebuilds the path from there.

Done when the admin recording from Milestone 4 shows arrows along that same corridor for a student account, and **I am here** recenters the path at a chosen name.

Your check: student account, same corridor, start to destination. Reply with what matched and what drifted.

## What the phone cannot guarantee

These stay true after Milestone 5. They are tracking limits, not unfinished screens.

- Arrows match the floor when the student is standing at the chosen start and facing along the first step.
- A long walk shifts the phone's position estimate. **I am here** is the reset.
- Each area is its own recording. Another floor is another area.
- iOS is outside this work.
