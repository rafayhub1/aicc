---
name: Campus Navigation Plan
overview: Build LGU campus navigation into the AICC Flutter app and FastAPI backend in eight milestones (M0 to M7). It adapts the seniors' hybrid "place router + RAG" idea and adds an interactive map, walking routes on campus, chatbot place cards, and an admin place manager, then indoor navigation on the same base.
todos:
  - id: m0-cleanup
    content: "M0: Remove rooms.json asset and mock indoor/campus map screens, rename tab to Campus Map; user collects places.csv and walkway points"
    status: in_progress
  - id: m1-data
    content: "M1: Firestore places/campus_graph schema, rules, FastAPI places router, seed script, Flutter Place models, repository with offline cache, place search"
    status: pending
  - id: m2-map-ui
    content: "M2: CampusMapScreen with flutter_map, search, category chips, custom pins, place bottom sheet, live location, light/dark tiles, permissions"
    status: pending
  - id: m3-routing
    content: "M3: CampusRouter (Dijkstra, snapping, avoid stairs), turn instructions, navigation mode UI, re-route, arrival, Google Maps handoff off campus"
    status: pending
  - id: m4-chat
    content: "M4: navigation intent, chat PlaceCard, backend place_id tags and place_ids in /chat response, voice path, acceptance tests 1-8"
    status: pending
  - id: m5-admin
    content: "M5: Admin places manager with pin picker and graph editor, home shortcuts, accessibility polish"
    status: completed
  - id: m6-indoor
    content: "M6: DWG conversion, georeferenced floor overlays, floor switcher, indoor graph nodes, QR you-are-here"
    status: completed
  - id: m7-testing
    content: "M7: unit/widget tests, field test log, architecture diagram and viva prep"
    status: completed
isProject: false
---

# AICC Campus Navigation: Implementation Plan

## 1. Idea taken from the seniors' project
Their system is "a hybrid chatbot that uses rules for exact campus navigation and RAG for open-ended questions":
- **Keyword location router.** No AI is involved. The longest keyword match wins, so "LGU cafe" beats "LGU", and the router returns `lat/lng`.
- **RAG for everything else.** Knowledge entries can carry a `location` tag, so a text answer can also come with a map card.
- **Map card.** It has a pin plus "Open in Google Maps" and "Get Directions (walking)" URL buttons.
- **Coordinates by hand.** They are copied with right-click on Google Maps, so places Google doesn't know about still work.
- **Future work they listed:** indoor navigation, live GPS, Urdu, voice.

We keep the hybrid router and the place tags. We replace the static iframe with a real map, add our own walking routes on campus (Google doesn't know LGU's internal paths), and store places in Firestore with admin editing.

## 2. Stack mapping
- React UI becomes Flutter, in [aicc/lib](aicc/lib).
- Express becomes FastAPI, in [aicc-data-service/app](aicc-data-service/app).
- `locations.js` becomes a Firestore `places` collection, plus a matcher in [aicc/lib/chat/intent.dart](aicc/lib/chat/intent.dart).
- LangChain + OpenAI becomes the existing [app/embeddings.py](aicc-data-service/app/embeddings.py) (fastembed MiniLM) + [app/groq_client.py](aicc-data-service/app/groq_client.py).
- The Google Maps iframe becomes `flutter_map` (OpenStreetMap or MapTiler tiles, no billing). Google Maps is opened through `url_launcher` only for getting to campus.

## 3. Architecture

```mermaid
flowchart TD
  User --> ChatScreen
  User --> CampusMapScreen
  ChatScreen --> IntentRouter["classifyIntent (navigation intent)"]
  IntentRouter -->|"place match"| PlaceCard
  IntentRouter -->|"no match"| ChatApi["FastAPI /chat"]
  ChatApi --> Rag["fastembed + Groq"]
  Rag -->|"text + place_ids"| PlaceCard
  PlaceCard -->|"Show on map"| CampusMapScreen
  CampusMapScreen --> PlacesRepo[PlacesRepository]
  CampusMapScreen --> CampusRouter["CampusRouter (Dijkstra)"]
  CampusMapScreen --> Gps[geolocator]
  PlacesRepo --> Firestore["Firestore places + campus_graph"]
  CampusRouter --> Firestore
  AdminPlaces[Admin Places Manager] --> PlacesApi["FastAPI /admin/places"]
  PlacesApi --> Firestore
  CampusMapScreen -->|"off campus"| GoogleMaps[Google Maps app]
```

Data model (Firestore):
- `places/{id}`: `name, aliases[], category, lat, lng, entrance{lat,lng}, building, floor, hours, description, photoUrl, nodeId, isActive, updatedAt`
- `campus_graph/main`: `nodes[{id,lat,lng,label,building?,floor?}]`, `edges[{a,b,stairs,accessible}]`, `campusPolygon[]`, `gates[]`

Routing rules:
- **User inside the campus polygon:** snap to the nearest node, run Dijkstra to `place.nodeId`, then draw the polyline and show distance and ETA (1.3 m/s). Re-route if the user is more than 15 m off the path; show the arrival card within 10 m.
- **User outside the campus:** open Google Maps directions to the nearest gate.
- **No GPS:** a manual "I'm at..." start picker.

## 4. Milestones

Note: The UI is built exactly as written below. If Abdul asks for UI changes later (simplifying, removing effects or buttons), apply them then. Until he asks, keep this scope.

### M0: Cleanup and data collection
- The research folder is already cleaned. Only the guide PDF and `lgu_campus_plan.dwg` remain.
- Delete `aicc/assets/maps/rooms.json` and its asset entry in [aicc/pubspec.yaml](aicc/pubspec.yaml).
- Remove the mock [indoor_navigation_screen.dart](aicc/lib/screens/navigation/indoor_navigation_screen.dart) and [campus_map.dart](aicc/lib/screens/navigation/campus_map.dart). Rename the tab in [main_shell.dart](aicc/lib/screens/shell/main_shell.dart) to "Campus Map".
- You collect `places.csv` and the walkway points (section 5).
- **Exit check:** the app builds with a placeholder map tab, and at least 20 places are collected.

### M1: Places data layer
- Backend: new [app/routers/places.py](aicc-data-service/app/routers/places.py) with `GET /places`, `GET /places/{id}`, and `GET /places/graph`, plus admin `POST/PUT/DELETE /admin/places`. Pydantic models go in [app/models.py](aicc-data-service/app/models.py), and the router is registered in [app/main.py](aicc-data-service/app/main.py).
- `scripts/seed_places.py`: imports `places.csv` and `graph.json` into Firestore, validating coordinates and connected edges.
- [aicc/firestore.rules](aicc/firestore.rules): public read for `places` and `campus_graph`, admin-only write.
- Flutter: `models/place.dart`, `models/campus_graph.dart`, `services/places_repository.dart` (Firestore stream plus an offline cache in `shared_preferences`), and `services/place_search.dart` (normalize text, aliases, longest-match-wins, typo tolerance, Roman Urdu words like "kahan", "kidhar").
- **Exit check:** the seeded places load in the app offline after the first launch, and the search unit tests pass.

### M2: Campus Map screen (core UI)
- Packages: `flutter_map`, `latlong2`, `geolocator`, `flutter_map_animations`, `flutter_compass`.
- New `screens/map/campus_map_screen.dart`:
  - full-screen map locked to campus bounds, with light and dark tiles that follow `ThemeProvider`;
  - campus outline and building footprint polygons, with labels at higher zoom levels;
  - a floating search bar with live results and recent searches;
  - category chips: Academic, Admin, Food, Library, Labs, Prayer, Sports, Parking, Gates, Washrooms;
  - custom category pins; the selected pin scales up and pulses;
  - a blue "you are here" dot with an accuracy circle and heading cone, plus a recenter button;
  - a permission banner when location is denied.
- `widgets/place_sheet.dart` is a draggable bottom sheet with: photo, name, category, building and floor, an Open/Closed pill from `hours`, description, the buttons **Directions** (primary), **Open in Google Maps**, **Share**, and **Ask UniBot**, plus a distance chip.
- Reuse [skeleton.dart](aicc/lib/widgets/skeleton.dart), [error_state.dart](aicc/lib/widgets/error_state.dart), [empty_state.dart](aicc/lib/widgets/empty_state.dart), and [theme.dart](aicc/lib/core/theme.dart).
- Android `ACCESS_FINE_LOCATION` and the iOS `NSLocationWhenInUseUsageDescription` permission entries.
- **Exit check:** search, filtering, opening a place sheet, and live location all run smoothly on a real phone, in both light and dark mode.

### M3: Turn-by-turn navigation on campus
- `services/campus_router.dart` handles graph loading, nearest-node snapping, Dijkstra (with an "avoid stairs" option), conversion to a polyline, and distance and ETA.
- `services/route_instructions.dart` turns bearing changes into instructions ("Turn left at Fountain in 30 m").
- `screens/map/navigation_mode.dart`:
  - a top instruction banner;
  - an animated dashed route;
  - a bottom bar with remaining distance, ETA, and an End button;
  - a follow camera with an optional heading-up mode;
  - automatic re-routing when off the path, and an arrival success card;
  - a step list sheet.
- Off campus: "Get to campus" opens Google Maps with `dir/?api=1&destination=<gate>&travelmode=walking`.
- **Exit check:** three field-tested walks from the Main Gate give correct routes, re-routing, and arrival.

### M4: Chatbot integration (hybrid router)
- Add `ChatIntentKind.navigation` in [intent.dart](aicc/lib/chat/intent.dart). It catches phrases like "where is / how to reach / navigate to / take me to / kahan hai" when a place matches, and answers instantly on the device.
- `widgets/place_card.dart` in [chat_screen.dart](aicc/lib/screens/chat/chat_screen.dart): a non-interactive mini map, the place name, distance from you, and the buttons **Show on map**, **Directions**, and **Open in Google Maps**.
- Backend: add an optional `place_id` to knowledge entries in [app/knowledge.py](aicc-data-service/app/knowledge.py) and the handbook. The `/chat` response in [routers/chat.py](aicc-data-service/app/routers/chat.py) gains `place_ids: list[str]`.
- Voice questions through [voice_service.dart](aicc/lib/services/voice_service.dart) go through the same intent.
- Add navigation suggestions to `suggestedQuestions`, and a debug "answered by: router/rag" tag.
- **Exit check:** acceptance tests 1 to 8 (section 6) pass.

### M5: Admin places manager and polish
- In [screens/admin](aicc/lib/screens/admin): a places list, a place form with a drag-the-pin picker, an aliases editor, photo upload to Firebase Storage, and an active toggle.
- A simple graph editor: tap to add a node, tap two nodes to connect them, toggle the stairs flag.
- Home screen shortcuts in [home_screen.dart](aicc/lib/screens/home/home_screen.dart): "Find a place", "Nearest washroom", "Nearest prayer area".
- Accessibility (semantic labels, large text, contrast) and short haptic cues during navigation.
- **Exit check:** an admin adds a place on a phone, and it appears on the map and in chat without an app update.

### M6: Indoor navigation foundation
- Convert `indoor-nav-research/lgu_campus_plan.dwg` with ODA File Converter, then export one clean floor image per building and floor (walls, doors, and stairs only).
- Georeference each floor image onto the map as an `OverlayImageLayer`, and add a floor switcher when zoomed into a building.
- Extend `campus_graph` with indoor nodes (`building`, `floor`), and add stairs and lift edges between floors. The same Dijkstra router is reused.
- Room places carry `building` and `floor`. Users set their position indoors with a QR code ("You are here") at entrances and stairs.
- **Exit check:** a route from the Main Gate to a first-floor classroom in one block works end to end.

### M7: Testing, evaluation, and viva
- Unit tests: place search, Dijkstra, instructions, campus-polygon check. Widget tests: place sheet, place card, navigation banner.
- A field test log (route, expected, actual, GPS error in meters) and the chatbot test table.
- An architecture diagram, a demo script, and the seniors' viva answers adapted to our stack.

## 5. Steps on your side
1. **Places sheet (needed for M0).** In Google Maps satellite view, right-click each spot and copy its coordinates (use building entrance doors). Columns: `id,name,aliases,category,lat,lng,building,floor,hours,description`. Collect at least 20 rows.
2. **Walkways (needed for M0).** Drop 30 to 60 points at path junctions, corners, and gates, and note which pairs connect and which have stairs.
3. **Photos (optional).** One photo per major place.
4. **Map tiles (optional).** Create a free MapTiler account at cloud.maptiler.com and share the API key for nicer and dark tiles. Otherwise we use OpenStreetMap.
5. **Real Android phone.** Turn on Location (High accuracy) and USB debugging, and grant location "While using the app".
6. **Firebase.** After the rules change, run `firebase deploy --only firestore:rules` in `aicc/`. Enable Firebase Storage if you want photos.
7. **Backend.** Run `python scripts/seed_places.py` in `aicc-data-service` (with the venv active), then redeploy on Render.
8. **Before M6.** Get the university's written permission to use the floor plans, and install ODA File Converter.

## 6. Acceptance tests
1. "LGU" shows the Main Gate/campus card (router).
2. "where is LGU cafe" shows the Cafe card, because the longest keyword wins (router).
3. "where is fountain ground" shows the Fountain Ground card (router).
4. "navigate to canteen" shows the Cafe card through an alias (router).
5. "where can I eat lunch?" gives a RAG text answer plus a Cafe card through `place_id`.
6. "when does the library open?" gives the hours (RAG).
7. "who won the cricket world cup?" gets a polite refusal (RAG).
8. "library kahan hai" shows the Library card (router, Roman Urdu).
9. Directions on campus show an in-app route with ETA and the arrival card.
10. Directions off campus open Google Maps to the nearest gate.
11. With location denied, the banner and the manual start picker appear.
