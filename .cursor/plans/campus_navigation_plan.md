# AICC Campus Navigation Plan (outdoor first, indoor later)

## 1. What the seniors built (the idea we are taking)

Their guide: "A hybrid chatbot that uses rules for exact campus navigation and RAG for open-ended
university questions." Stack: MERN + LangChain JS + OpenAI embeddings + MongoDB Atlas + Google Maps embeds.

How it works:
1. User types a message.
2. **Location router (no AI):** if the message contains a known place keyword or synonym
   ("cafe", "canteen", "fountain ground"), the longest matching keyword wins and the backend returns
   that place's `lat/lng`.
3. **RAG path:** everything else is embedded, the top 3 chunks are retrieved, and the LLM answers
   only from them (temperature 0, "say I don't know" prompt). Chunks carry a `location` metadata tag,
   so "where can I eat lunch?" returns a text answer **and** a map card.
4. **Map card:** a Google Maps iframe with a red pin, plus "Open in Google Maps" and
   "Get Directions (walking)" URL buttons. No API key needed.
5. Coordinates come from right-clicking a spot on Google Maps, so unregistered places still work.
6. They listed indoor navigation, live GPS, and Urdu/voice as future work.

Where we go beyond them:
- **Real map screen, not only a card.** They only had an iframe. We get an interactive map
  with all places, search, categories, live "you are here", and in-app routes.
- **On-campus walking routes.** Google does not know the internal walkways, so we draw our own path
  graph and route on it (Dijkstra). Google Maps is only used to *reach* the campus.
- **Places live in Firestore and are editable from the admin panel**, not hard-coded in `locations.js`.
- **We already have voice, Urdu-capable embeddings, and RAG**, so their "future work" is partly done.
- The same map widget and graph router later host **indoor floor plans**, so nothing is thrown away.

## 2. Mapping their stack to ours

| Seniors | AICC (ours) |
|---|---|
| React (Vite) chat + `LocationCard.jsx` | Flutter app `aicc/` (chat screen + new map screen + place card widget) |
| Express `/api/chat` | FastAPI `aicc-data-service/app/routers/chat.py` + new `places.py` router |
| `locations.js` keyword list | Firestore `places` collection + client-side matcher in `lib/chat/intent.dart` |
| LangChain + OpenAI embeddings | Existing `fastembed` MiniLM (`app/embeddings.py`) + Groq LLM (`app/groq_client.py`) |
| MongoDB Atlas vector index | Existing in-memory vector matrix over handbook entries |
| Google Maps iframe | `flutter_map` (OpenStreetMap tiles) in-app + `url_launcher` to Google Maps for directions |

### Map provider decision
**Recommended: `flutter_map` + OpenStreetMap/MapTiler tiles.**
- No Google Cloud billing account or card needed (the seniors' guide hit card problems in Pakistan).
- Full UI control: custom markers, polylines, dark-mode tiles, animated camera.
- Indoor later: floor-plan images and room polygons are just extra layers on the same map.

Alternative: `google_maps_flutter` needs a Google Cloud project, billing enabled, and an API key restricted
to the app's SHA-1. That's more setup for less control. Either way, the "Directions" button opens Google Maps.

## 3. Architecture

```
Flutter app
 ├─ CampusMapScreen (flutter_map)
 │    markers ← PlacesRepository (Firestore `places`, cached offline)
 │    route    ← CampusRouter (Dijkstra over `campus_graph` nodes/edges)
 │    you-are-here ← geolocator (GPS + heading)
 ├─ ChatScreen
 │    classifyIntent() → ChatIntentKind.navigation → PlaceCard (mini map + buttons)
 │    otherwise → POST /chat → answer + optional place_ids → PlaceCard(s)
 └─ Admin → Places manager (CRUD + drag pin on map)

FastAPI
 ├─ /places            list, get (public read)
 ├─ /admin/places      create/update/delete (admin auth)
 ├─ /places/graph      walkway nodes + edges
 └─ /chat              returns { text, place_ids[] } (place tag from handbook metadata)

Firestore
 ├─ places/{id}        name, aliases[], category, lat, lng, entrance{lat,lng}, building,
 │                     floor, description, hours, photoUrl, nodeId, isActive
 └─ campus_graph/main  nodes[{id,lat,lng,type}], edges[{a,b,accessible,stairs}]
```

Routing rules:
- **Off campus:** button opens `https://www.google.com/maps/dir/?api=1&destination=<gate lat,lng>&travelmode=walking`
  (route to the nearest gate, not the room).
- **On campus** (GPS inside the campus polygon): snap the user to the nearest graph node, run Dijkstra to the place's
  `nodeId`, draw the polyline, show distance and ETA (walking ~1.3 m/s), and recompute when the user strays more than 15 m.
- **No GPS / permission denied:** the user picks a start ("I'm at Main Gate"), as in the seniors' manual approach.

## 4. Milestones

### M0: Cleanup and data collection (done in code; you do the campus walk)
- [x] `indoor-nav-research/` cleaned. Only `RAG_Chatbot_LGU_Navigation_Guide.pdf` and `lgu_campus_plan.dwg` remain
      (the DWG is the only copy of the campus CAD and is needed for M6).
- [ ] Remove the Blender-derived `aicc/assets/maps/rooms.json` and hide the current mock `IndoorNavigationScreen`
      and the fake-rectangle `campus_map.dart`. The tab becomes "Campus Map".
- [ ] You: collect the places sheet (see section 5, step 1).
- **Done when:** a `places.csv` with at least 20 real places and a walkway sketch exists.

### M1: Places data layer
- Firestore `places` + `campus_graph` schema (above); security rules: public read, admin write.
- `aicc-data-service/scripts/seed_places.py` imports `places.csv` + `graph.json` into Firestore.
- FastAPI `routers/places.py`: `GET /places`, `GET /places/{id}`, `GET /places/graph`, admin CRUD.
- Flutter: `models/place.dart`, `services/places_repository.dart` (Firestore stream + `shared_preferences`
  cache so the map works offline), `services/place_search.dart` (aliases, longest-keyword-wins, fuzzy).
- **Done when:** the app lists all seeded places offline after the first load.

### M2: Campus Map screen (main UI work)
Packages: `flutter_map`, `latlong2`, `geolocator`, `flutter_map_animations`, optionally `flutter_compass`.
- Full-screen map locked to campus bounds; min/max zoom; light and dark tiles follow `ThemeProvider`.
- Campus outline polygon and building footprints (tinted by category), labels at zoom ≥ 18.
- Floating **search bar** (top), with results grouped by category and recent searches.
- **Category chips** row: Academic, Admin, Food, Library, Labs, Prayer, Sports, Parking, Gates.
- Custom pin markers (category icon + color); selected pin scales up with a pulse.
- **Draggable place sheet**: photo, name, category, building/floor, hours (open/closed pill), description,
  buttons **Directions** (primary), **Open in Google Maps**, **Share**, **Ask UniBot about this**.
- "You are here" blue dot with heading cone and accuracy circle; recenter FAB; permission-denied banner.
- Skeleton loading, empty and error states using the existing widgets (`skeleton.dart`, `error_state.dart`).
- **Done when:** you can search "cafe", tap it, and see the sheet, all smooth at 60 fps on a mid-range phone.

### M3: Navigation (routing and guidance)
- `services/campus_router.dart`: graph load, nearest-node snap, Dijkstra, path to polyline, distance and ETA.
- **Navigation mode UI:** top banner with the next instruction ("Walk 40 m, turn left at Fountain"),
  animated dashed polyline, bottom bar with remaining distance, ETA, and End. The camera follows the user and
  rotates with heading (toggle).
- Turn instructions are generated from the bearing change between edges (left/right/straight) plus node landmarks.
- Off-route detection triggers a re-route; arrival within 10 m shows a success card ("You've arrived at LGU Cafe").
- Option to avoid stairs (edge flag), which is useful for accessibility and reused indoors later.
- Off campus: "Get to campus" uses the Google Maps walking/driving URL to the nearest gate.
- **Done when:** a walk from the Main Gate to 3 different places gives correct routes and arrival.

### M4: Chatbot integration (the seniors' hybrid router, our version)
- Add `ChatIntentKind.navigation` in `lib/chat/intent.dart`: "where is / how do I get to / navigate to / take me to
  / kahan hai" plus a place match. Answers instantly with no backend call.
- `widgets/place_card.dart` in chat: a non-interactive mini map with the pin, name, distance from you,
  and the buttons **Show on map** (opens the Campus Map with the place selected), **Directions**, and **Open in Google Maps**.
- Backend: add an optional `place_id` to handbook/knowledge entries; `/chat` returns `place_ids` from the
  retrieved entries ("where can I eat?" gives the RAG text plus a cafe card).
- An "answered by: router / rag" tag in debug mode (useful for the viva, as the seniors suggested).
- Voice: "Where is the library?" via the existing `voice_service.dart` flows through the same intent.
- **Done when:** all of the seniors' 7 test cases pass in our app (section 6).

### M5: Admin places manager and polish
- Admin screens: places list, a form with **drag-the-pin** location picker, aliases editor, photo upload,
  and active toggle. A simple graph editor (tap to add a node, tap two nodes to connect them).
- Home screen shortcut cards: "Find a place", "Nearest washroom", "Nearest prayer area".
- Accessibility: semantic labels, large-text layouts, high-contrast pins.
- **Done when:** the admin adds a new place on a phone and it appears on the map and in chat without an app update.

### M6: Indoor navigation foundation (later)
- Convert `lgu_campus_plan.dwg` to DXF/SVG with ODA File Converter, export one clean floor image per
  building/floor (walls, doors, stairs only), and georeference each image onto the map (`OverlayImageLayer`).
- Room polygons and indoor nodes are added to the same `campus_graph` with `building` and `floor` fields;
  stairs and lift edges connect floors. The same Dijkstra router is used.
- Floor switcher appears when zoomed into a building.
- Positioning indoors: user picks a start or scans a **QR code** at entrances and stairs (GPS fails indoors).
- **Done when:** a route from the Main Gate to a classroom on the 1st floor of one block works end to end.

### M7: Testing, evaluation and viva prep
- Unit tests: place matcher, Dijkstra, turn-instruction generator. Widget tests: place sheet, chat place card.
- Field test table (route, expected, actual, GPS error in m), plus chatbot test table.
- Architecture diagram and the seniors' viva Q&A, adapted to our stack.

## 5. What you must do yourself (step by step)

1. **Collect places (for M0 and M1).** Open Google Maps on a PC, satellite view, and zoom to LGU. Right-click each spot
   and click the coordinates to copy them. Fill a sheet with the columns
   `id, name, aliases (semicolon separated), category, lat, lng, building, floor, hours, description`.
   Use the **entrance door** as lat/lng for buildings. Aim for at least 20 places (gates, every block, cafe,
   library, masjid, admin, labs, ground, parking, washrooms).
2. **Walkway points (for M3).** On the same satellite view, drop points at every path junction, corner, and gate (about
   30 to 60 points). Note which points connect and mark steps/stairs. A paper sketch plus coordinates is enough;
   I'll turn it into `graph.json`.
3. **Photos (optional, for M2).** One clear photo per major place; we upload them to Firebase Storage.
4. **Map tiles (for M2).** OpenStreetMap needs no account. For nicer and dark tiles, create a free
   MapTiler account (cloud.maptiler.com), copy the API key, and give it to me for `api_config.dart`.
5. **Real Android phone for testing.** Turn on Location (High accuracy), enable USB debugging, and allow location
   "While using the app" when asked. Emulators can't test walking routes.
6. **Firebase.** After I update `firestore.rules`, run `firebase deploy --only firestore:rules` from `aicc/`.
   Make sure your admin account has the admin role (already used by the admin panel).
7. **Backend.** Nothing new to configure; after M1 run `python scripts/seed_places.py` inside
   `aicc-data-service` with the venv active, then redeploy on Render.
8. **For M6 only.** Get the university's permission to use the floor plans (the drawings carry an architect's
   "reproduction unlawful" notice) and install the free **ODA File Converter** to convert the DWG.
9. **If you choose Google Maps instead of flutter_map:** create a Google Cloud project, enable "Maps SDK for Android",
   attach billing, create an API key restricted to package name + SHA-1 (`cd android; ./gradlew signingReport`),
   and paste it into `AndroidManifest.xml`.

## 6. Acceptance tests (seniors' table, extended)

| # | Input | Path | Expected |
|---|---|---|---|
| 1 | "LGU" | router | Card for main campus / Main Gate |
| 2 | "where is LGU cafe" | router | Cafe card (longest keyword wins over "LGU") |
| 3 | "where is fountain ground" | router | Fountain Ground card |
| 4 | "navigate to canteen" | router | Cafe card via alias |
| 5 | "where can I eat lunch?" | RAG | Text answer + cafe card from `place_id` metadata |
| 6 | "when does the library open?" | RAG | Hours from knowledge base |
| 7 | "who won the cricket world cup?" | RAG | Polite refusal, no hallucination |
| 8 | "library kahan hai" | router | Library card (Roman Urdu) |
| 9 | Tap Directions on campus | map | In-app route + ETA, arrival card |
| 10 | Tap Directions off campus | map | Google Maps opens to the nearest gate |
| 11 | Location permission denied | map | Banner + manual "I'm at" start picker |
