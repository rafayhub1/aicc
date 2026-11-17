"""Chapters 4 to 9 and the references."""

EXTRA = 0

NOTES = [
    "A registration number has three parts: an intake such as FA26, a department code such as BSCS, and a three-digit serial. The service rejects the row when the middle part does not match the department on the form. That one check removes a class of mistakes in which a Business student is filed under Computer Science and then cannot see the right course list.",
    "Semester in this data set runs from 1 to 4, and section is A or B. The home screen asks the service for courses of the student's own semester, so a semester-2 student does not see semester-4 titles. Attendance on the home card is the mean of the percentages on those course rows. It is not a second field that an editor could set to a different number.",
    "CGPA is stored as cgpaOverall between 0 and 4. The admin dashboard groups those values into bands of 0.5, from 0.0-0.5 up to 3.5-4.0, and also shows the average. The bands are a reading of the stored column. They are not a grade the chat is allowed to invent.",
    "The fee challan is an HTML page. It prints the student name, registration number, department, semester, section, session, challan number, issue date, and due date, then the fee lines for that department. BSCS lines total 150,000 rupees, BSPSY lines total 120,000, and BBA lines total 100,000. Each total is checked when the service starts, so a line that no longer adds up fails loudly instead of printing a quiet wrong bill.",
    "A document row is either pending or ready, and it is either a fee challan or a roll-number slip. The student sheet and UniBot both refuse to open the page while the status is pending. When the status is ready, the page is loaded in the app. The slip carries the roll number and the section as well as the identity fields.",
    "Notices have a type: fee challan ready, roll slip ready, sign-in, or other. A broadcast can be limited to one department, one semester, or one section. The phone registers a push token against the student. A message that arrives in the foreground shows a snack bar with a View action. A message that opens the app lands on the notice list. Unread count is the number of inbox rows still marked unread.",
    "Chat history is a campus-database collection. A session stores the signed-in user id and a title taken from the first question, trimmed to a short line. Messages store the role and the text. Firestore rules allow the owner to read and write, and an administrator to read. One student cannot open another's transcript by guessing an id, because the rule checks the user id on the document.",
    "Places are public to read and private to write. A place has an id in lowercase with hyphens, a name, aliases, a category, coordinates, an optional entrance, building, floor, hours, description, photo, and the node id used by the navigator. Aliases are how \"library\" and a longer official name resolve to the same card. The chat will not attach a place id that is not in this list.",
    "The floor sheet stores nodes, links, and door entries. A route between two rooms tries the doors first. If a room has no door entry, the search uses the node's own link onto the corridor graph. Stairs are ordinary edges with a flag. Avoiding stairs removes those edges rather than pretending the lift is the only path when a lift edge is missing. If no path remains, the screen says so.",
    "Spoken directions are built from the corners of the polyline. The first step is \"leave\" plus a distance along the pathway. Later steps are left, right, slight, sharp, or a U-turn, based on the turn angle. Straight stretches are not announced, so a long corridor stays one step. The last step is arrival at the destination name. The Voice button reads \"Step 1\" onwards and can be stopped.",
    "The mapping canvas is the editor for that sheet. The tools are select, building, node, pathway, and entry. An administrator can save the draft on the phone and publish it. Students then read the published sheet. This is the path by which a renamed room starts appearing in UniBot: the place's node id has to point at a node that exists on the published sheet.",
    "The web portal is a static page served by the same FastAPI process at /admin. Its sidebar has the cohort dashboard and the student list. The dashboard shows total students, counts by department, mean CGPA, attendance, pending documents, and CGPA bands, using Chart.js. It reads GET /api/stats, which caches the aggregate for five minutes so a refresh does not scan every course document on every click.",
    "The phone admin is wider than the web portal. From the dashboard the administrator opens students, teachers, broadcast, activity, or mapping. Student search is by registration number. Saving a student runs the same validation as the service. Teacher rows hold designation, subjects, class schedule, consultation hours, days off, email, phone, office building, office room, and current status. Activity is the list of events the app writes, such as sign-in and sign-out.",
    "Sign-out asks for confirmation, then writes a logout activity event, clears the session, and returns to the sign-in screen. If a signed-in administrator is somehow bound as a student, the student shell leaves for the admin shell, and the reverse is also true. The splash screen waits for Firebase. If Firebase is not configured, the app shows a setup screen instead of a broken home.",
    "Appearance is light, dark, or the phone setting. The choice is kept on the device. It does not change any record in Firestore. The speaker preference for UniBot is also kept on the device. Navigation voice is a button on that screen, not the same switch, so muting chat replies does not mute a route the student explicitly asked to hear.",
    "Suggested questions on the chat screen are the ones the intent router knows how to classify: the fee challan, the roll slip, attendance, a place, a teacher, and the attendance policy. They are examples, not a limit. A paraphrase still goes through the handbook search. A greeting uses the student's first name when the record is loaded.",
    "When the handbook search is unsure, it does not average two rules into a new sentence. If the top two scores are very close, both stored answers are shown, one after the other. If the question is only broad, the reply lists up to three matching handbook questions and asks the student to pick. That keeps a vague \"tell me about fees\" from being answered with a single scholarship line.",
    "Speech-to-text rejects a clip shorter than a brief utterance and a clip larger than eight megabytes. The failure text is the one the service returns, for example that the recording was too short. A missing API key, a rejected key, and a used-up quota are separate messages, so the student is not told that the handbook is empty when the problem is the recogniser.",
    "The seed data can rebuild a repeatable academic set: three departments, four semesters, two sections, twenty-four cohorts, and five courses in each department-semester pair from the catalog in Chapter 5. Re-running the seed does not have to create duplicate students if the registration number is the document id. The catalog itself is also available from GET /api/catalog for the admin form.",
    "Security on the campus database is declared in the Firestore rules rather than only in the user interface. Users may read and write their own profile. Activity, chat sessions, and chat messages are created with the caller's user id and may be read by that user or an administrator. Faculty can be read by any signed-in user; creating a row is allowed to a signed-in user and deleting it is limited to an administrator. Places can be read without sign-in and written only by an administrator. Indoor maps can be read by a signed-in user and written by an administrator.",
    "The academic database is reached only through the service, using a service account. The phone does not hold that credential. Student routes check the registration pattern and the numeric bounds before a write. Course attendance is a percentage from 0 to 100. Deleting a student deletes the nested courses, notices, and documents, so a removed registration does not leave orphan pages that a challan link could still open.",
    "A health route, GET /health, returns a simple status for hosting checks. The service root redirects a browser to the admin portal. Handbook embeddings start loading in the background when the process starts. A chat request does not wait for that load. If the vectors are not ready, the word-overlap ranker still returns a handbook line.",
    "Tests that travel with the code cover the pieces that are easy to get wrong and expensive to notice on a screen: registration format, intent classification, place matching, the sheet editor, the stairs flag, theme mode, and the rule that a place id in a reply has to be a real place. They are checks of functions. The tables in Chapter 7 are the end-to-end cases a person can also walk with a finger.",
    "Nothing in the assistant writes back into CGPA, attendance, or a document status. Those change when an administrator saves them. The chat can open a ready document. It cannot mark a pending document ready. That separation is the whole reason the intent router exists.",
    "The project name on the phone is AICC. The chat is UniBot. Both refer to the same companion. The splash, the header, and the floating shortcut all open the same chat. History keeps earlier sessions so a student can leave and come back without losing the question that was just asked.",
]


def _reqs(w, items):
    w.numbered(items)


def add_rest(w, fig, courses):
    chapter_4(w, fig)
    chapter_5(w, fig, courses)
    chapter_6(w, fig)
    chapter_7(w)
    chapter_8(w, fig)
    chapter_9(w)
    references(w)


def chapter_4(w, fig):
    w.chapter(4, "SOFTWARE REQUIREMENT SPECIFICATION")
    w.h2("4.1 Introduction")
    w.h3("4.1.1 Purpose")
    w.paragraph(
        "This specification describes what AICC shall do. It covers the Flutter phone app, the FastAPI data service, the admin web portal, and the two Firestore databases. It follows the shape recommended by IEEE Std 830 [2] and the chapter order used in the department's project reports. It describes the system that is present in the project, not features that were discussed and then left out."
    )
    w.h3("4.1.2 Document Conventions")
    w.paragraph(
        "A requirement uses \"shall\". Screens and routes are named in ordinary words, with a path such as /api/chat when the path itself matters. A student means a signed-in person bound to a registration number. An administrator means an account that the app routes to the admin shell. A place means a document in the places collection. A handbook entry means one question and answer triple (English, Urdu, Roman Urdu) in the bundled file of 100 entries."
    )
    w.h3("4.1.3 Intended Audience")
    w.paragraph(
        "The specification is written for the supervisor, the examiner, and a developer who has to keep the app and the service in step. Section 4.2 says what a person can do. Section 4.4 lists the requirements those screens have to meet. Chapters 5 to 7 say how the requirements were met and how they were checked."
    )
    w.h3("4.1.4 Product Scope")
    w.paragraph(
        "AICC shall help a signed-in student read the academic record, ask UniBot, open a ready challan or slip, find a teacher, read notices, and follow a floor route. It shall help an administrator maintain the records those screens depend on. It shall not register courses, issue an official gazette, or track transport."
    )
    w.h2("4.2 Overall Description")
    w.h3("4.2.1 Product Perspective")
    w.paragraph(
        "AICC is a new application. The phone talks to Firebase Authentication and to the campus Firestore project for profile, chat, faculty, places, and activity. It talks to the data service for students, courses, documents, notices, handbook answers, transcription, statistics, and admin writes. The service talks to both Firestore projects. The web portal is static files mounted at /admin on the same service. Figure 2 and Figure 3 name the people. Figure 4 is the way the work was iterated, and it is repeated here only as the context for the requirements: each requirement was expected to be demonstrable on a screen before the next block started."
    )
    w.figure(fig["student"], "Use case diagram for the student")
    w.figure(fig["admin"], "Use case diagram for the administrator")
    w.h3("4.2.2 Product Functions")
    w.bullets([
        "Sign up and sign in with a registration number, and sign in an administrator by username.",
        "Show the home record and the current semester's courses.",
        "Answer in UniBot by intent: record, document, teacher, place, or handbook.",
        "Transcribe speech and speak replies.",
        "Open a fee challan or roll-number slip when it is ready.",
        "List teachers and notices, and receive a push notice.",
        "Plan and speak a floor route, with stairs optional.",
        "Administer students, teachers, notices, activity, and the floor sheet.",
        "Show cohort statistics and the student list in the browser.",
    ])
    w.h3("4.2.3 User Classes")
    w.paragraph("Three people use the system. Their expectations are different, which is why the sign-in screen branches.")
    w.table(
        "User classes",
        ["Class", "What they know", "What they need"],
        [
            ["Student", "A registration number and a password", "Record, chat, route, documents, notices"],
            ["Administrator", "An admin account", "Edits, broadcasts, the floor canvas, activity"],
            ["Office reader", "A browser on the service", "Cohort counts and the student list"],
        ],
        [120, 180, 200],
    )
    w.h3("4.2.4 Operating Environment")
    w.paragraph(
        "The phone app runs on Android in the build used for this project. Flutter also contains the usual desktop and iOS shells, but the exercised environment is a phone with a microphone, a speaker, and a network connection. The service runs under Python 3 with FastAPI, and it needs credentials for both Firebase projects plus a Groq key for transcription. The web portal needs a current browser."
    )
    w.h3("4.2.5 Constraints")
    w.bullets([
        "Passwords are held by Firebase Authentication. The app does not store a raw password.",
        "The academic service account stays on the server. It is not compiled into the phone.",
        "Handbook numbers are copied from the entry. The chat model is not allowed to replace them.",
        "CGPA shall be from 0 to 4. Attendance shall be from 0 to 100. Semester shall be from 1 to 4. Section shall be A or B.",
        "A place id shall match the pattern used by the service: lowercase letters, digits, and hyphens.",
        "A recording shall be long enough to contain speech and shall not exceed eight megabytes.",
    ])
    w.h3("4.2.6 Assumptions")
    w.paragraph(
        "The handbook file is present beside the service or in the app's docs folder. Firebase projects are configured. The Groq key is present when a student uses the microphone. If the key is missing, typed questions still follow the handbook path, and the microphone returns a clear error. Push delivery depends on the phone granting notification permission."
    )
    w.h2("4.3 External Interface Requirements")
    w.h3("4.3.1 User Interfaces")
    w.paragraph(
        "The student shell has a drawer: Home, Chat, Chat History, Notifications, Teacher Tracking, and Navigation, then Appearance and Log out. The home screen adds shortcuts for chat, documents, and teachers. UniBot is also a floating shortcut on every student tab except the chat itself. The admin shell has dashboard, students, teachers, broadcast, and activity, and the dashboard opens the mapping canvas. Empty, loading, and error states are visible: a missing student record says to pull to refresh once the account is linked; a missing course list says courses will show up here; a failed load offers retry."
    )
    w.paragraph(
        "Screenshot spaces are reserved in Chapter 6, one caption for each surface, so the printed screens can be pasted without renumbering the figures. The captions name the surface exactly: splash and sign-in, home, UniBot, voice, documents, teachers, notices, navigation, history and appearance, phone admin, and the web portal."
    )
    w.h3("4.3.2 Hardware Interfaces")
    w.paragraph(
        "The phone needs a microphone for voice questions and a speaker for spoken replies and spoken routes. There is no dedicated indoor-positioning hardware. The route is a path on a drawing, not a live blue dot from a satellite. The service needs no special hardware beyond the host that runs Python and can reach Firebase and the speech API."
    )
    w.h3("4.3.3 Software Interfaces")
    w.paragraph("Table 3 lists the software the running system actually calls.")
    w.table(
        "Software interfaces",
        ["Piece", "Role in AICC"],
        [
            ["Flutter and Dart", "Phone UI, navigation, and local intent routing"],
            ["Firebase Authentication", "Student and administrator sessions"],
            ["Cloud Firestore", "Academic records and campus records"],
            ["Firebase Cloud Messaging", "Push notices to the signed-in student"],
            ["FastAPI", "JSON API, challan pages, and the web portal"],
            ["Groq Whisper", "Speech to text only"],
            ["MiniLM embeddings", "Rank handbook entries across languages"],
            ["Platform text to speech", "Speak a reply or a route on the phone"],
            ["Chart.js", "Cohort charts on the web dashboard"],
        ],
        [180, 320],
    )
    w.h3("4.3.4 Communications")
    w.paragraph(
        "The phone calls the service over HTTP with JSON. Admin writes that the service protects expect the configured administrator credential. The phone's Firebase SDK talks to Google's servers for auth, Firestore, and push. Transcription is an HTTPS upload of the audio file. None of these calls are used to pull a record the signed-in student does not own, except the public place list and the handbook, which are campus-wide on purpose."
    )
    w.h2("4.4 System Features")
    w.h3("4.4.1 Accounts and Session")
    w.paragraph(
        "The splash screen leads to sign-in. A student enters a registration number such as FA26-BSCS-001 and a password of at least six characters. Sign-up collects the registration number and the password, and the department code inside the number has to match the department. The app derives the authentication email from the registration number so the form does not ask for a separate email. An administrator signs in with a username and is taken to the admin shell. Signing out asks for confirmation."
    )
    _reqs(w, [
        "The system shall accept a registration number of the form intake-department-serial.",
        "The system shall reject a registration number whose department code does not match the department.",
        "The system shall reject a password shorter than six characters.",
        "The system shall open the student shell for a student and the admin shell for an administrator.",
        "The system shall require confirmation before sign-out.",
    ])
    w.paragraph("Priority: high.")
    w.h3("4.4.2 Home Record")
    w.paragraph(
        "After a student session is bound, the home screen shows a greeting, the name, the registration number, the department, the semester, and the section. It shows CGPA and the average attendance of the current semester's courses. It lists those courses by code, name, and attendance. Pull to refresh reloads the student and the courses. Quick actions open chat, the document sheet, and teachers."
    )
    _reqs(w, [
        "The system shall load the student document whose id is the signed-in registration number.",
        "The system shall list courses for that student's semester only.",
        "The system shall compute home attendance as the average of those course percentages.",
        "The system shall show an empty state when no courses are stored, and an error state when the load fails.",
    ])
    w.paragraph("Priority: high.")
    w.h3("4.4.3 UniBot")
    w.paragraph(
        "UniBot classifies the text first. A greeting uses the student's first name. A challan or slip request follows the document rules in Section 4.4.4. An academic question is answered from the student and course rows. A teacher question is answered from the faculty list. A place question returns that place's card and does not invent another. Any other question is sent to the handbook. The visible answer is the stored handbook sentence in the language of the question, a short list of handbook questions when the ask is too broad, or the fixed line that the rule is not in the handbook."
    )
    _reqs(w, [
        "The system shall not answer a personal academic question from the handbook.",
        "The system shall not answer a policy question with the signed-in student's own CGPA or attendance.",
        "The system shall return the handbook sentence rather than a freshly written paragraph.",
        "The system shall answer in English, Urdu, or Roman Urdu according to the question.",
        "The system shall attach only place ids that exist in the place list.",
        "The system shall keep chat sessions and messages under the signed-in user.",
    ])
    w.paragraph("Priority: high.")
    w.h3("4.4.4 Documents")
    w.paragraph(
        "The document sheet lists the fee challan and the roll-number slip. Each row has a status. A pending document is not opened as a finished page. A ready document opens the HTML page produced by the service. UniBot uses the same rule when the student asks for \"my fee challan\" or \"my roll number slip\"."
    )
    _reqs(w, [
        "The system shall store a document as pending or ready.",
        "The system shall open the challan or the slip only when the status is ready.",
        "The challan shall show the stored identity and the fee lines for that department.",
        "The slip shall show the stored identity, roll number, and section.",
    ])
    w.paragraph("Priority: high.")
    w.h3("4.4.5 Teachers")
    w.paragraph(
        "Teacher Tracking lists faculty from the campus database. A teacher row shows the name, department, designation, subjects, schedule, consultation hours, days off, email, phone, office, and current status. Search matches the typed name. UniBot uses the same records when the question is about a teacher."
    )
    _reqs(w, [
        "The system shall list faculty for any signed-in student.",
        "The system shall show the stored room and status, and shall not invent a location.",
        "An administrator shall be able to add, edit, and remove a teacher.",
    ])
    w.paragraph("Priority: high.")
    w.h3("4.4.6 Notices")
    w.paragraph(
        "The notice list mixes the academic notifications for the student with activity the app recorded. Unread items show a badge on the drawer. Marking an item read updates that row. An administrator can broadcast a message to all students or to one department, semester, or section. The phone registers for push and opens the notice list when a push is tapped."
    )
    _reqs(w, [
        "The system shall show notices for the signed-in student only.",
        "The system shall let the student mark a notice read.",
        "The system shall deliver an administrator broadcast to the selected cohort.",
        "The system shall open the notice list from a push notification.",
    ])
    w.paragraph("Priority: medium.")
    w.h3("4.4.7 Floor Navigation")
    w.paragraph(
        "The navigator loads the published sheet. The student picks a start and a goal. The screen draws the shortest path. A control avoids stairs. Another control speaks the turn list. The sheet can be shown flat, tilted, or solid. If the two places are not both chosen, the screen says the path appears after both are selected. If the graph has no path, it does not draw a line through walls."
    )
    _reqs(w, [
        "The system shall compute the route with A* on the stored sheet.",
        "The system shall omit stair edges when accessible routing is on.",
        "The system shall speak steps derived from the corners of the path.",
        "The system shall use the same place ids as UniBot.",
    ])
    w.paragraph("Priority: high.")
    w.h3("4.4.8 Administration")
    w.paragraph(
        "The phone dashboard shows student count, teacher count, pending documents, and average CGPA, and it links to the other admin jobs. Student create and edit use the same checks as the service. The mapping canvas edits the sheet. The web portal shows the cohort dashboard and the student list for a reader at the service. Place create, update, and delete on the service require the administrator credential."
    )
    _reqs(w, [
        "The system shall validate a student write before it is stored.",
        "The system shall delete nested courses, notices, and documents when a student is deleted.",
        "The system shall restrict place writes and indoor-map writes to an administrator.",
        "The web portal shall show counts from the academic database.",
    ])
    w.paragraph("Priority: high.")
    w.h2("4.5 Other Requirements")
    w.h3("4.5.1 Performance")
    w.paragraph(
        "Home and chat should feel immediate on a normal campus network. The statistics route may cache for five minutes. Handbook embeddings load in the background and shall not block a typed question. Transcription depends on the speech API and is allowed to be slower than a typed question; the chat shows that it is working."
    )
    w.h3("4.5.2 Safety and Security")
    w.paragraph(
        "A student shall read only that student's academic row, chat, and notices. Passwords stay in Firebase Authentication. Administrator-only writes are rejected without the administrator credential or the admin claim, depending on the path. The service does not return the API key in an error message. Sign-out clears the session on the device."
    )
    w.h3("4.5.3 Quality")
    w.paragraph(
        "The qualities that matter here are faithfulness and recoverability. A wrong-but-fluent answer is a defect, not a style choice. A failed load has a retry. A pending document stays pending. A missing handbook entry is said out loud as missing. Those are the qualities Chapter 7 checks."
    )


def chapter_5(w, fig, courses):
    w.chapter(5, "METHODOLOGY")
    w.paragraph(
        "This chapter describes how the system was built: the order of work, the academic catalog, the handbook, the way a question is routed, the floor search, the fee lines, and the tools. It stays with the methods that are still in the code."
    )
    w.h2("5.1 Development Methodology")
    w.paragraph(
        "The project was built in short loops. A loop added one visible job, tried it on a phone, and fixed what the trial showed, before the next job started. Figure 4 is that loop: plan, build, try, fix. The order of the jobs followed the data. Accounts came before the home screen, because the home screen has nothing to show without a registration number. The handbook came before open-ended chat, because open-ended chat was not allowed to answer without it. The sheet came before the spoken route. Admin forms came after the same validation existed on the service, so the form could not save a row the service would later reject."
    )
    w.figure(fig["agile"], "Iterative loop used to build AICC")
    w.h2("5.2 Academic Catalog and Cohorts")
    w.paragraph(
        "The academic set is deliberate and small enough to explain. There are three departments, BSCS, BBA, and BSPSY. Each has semesters 1 to 4 and sections A and B, which is 24 cohorts. Each department-semester pair has five courses. The document id of a student is the registration number. Intake codes used with the semesters are FA26, SP26, FA25, and SP25 for semesters 1 to 4. Table 4 is the full catalog the seed script and the catalog route share. Attendance on a course row is a percentage. CGPA on the student row is on the 4-point scale."
    )
    rows = []
    for dept, semesters in courses.items():
        for semester, items in semesters.items():
            for code, name in items:
                rows.append([dept, str(semester), code, name])
    w.table("Course catalog stored for the three departments", ["Department", "Semester", "Code", "Course"], rows, [80, 70, 90, 260])
    w.h2("5.3 Handbook Preparation")
    w.paragraph(
        "The handbook is a single markdown file of 100 entries in seven sections. Each entry has a question and answer in English, in Urdu script, and in Roman Urdu. Table 5 counts them. At startup the service reads the file into memory. Each entry becomes a bag of words and, when the embedding model is ready, a vector. The text that is embedded includes the three questions and the answer, so a paraphrase in any of the three languages can land on the same rule."
    )
    w.paragraph(
        "Ranking adds word overlap to the embedding score. A question that names one rule returns that rule's answer in the detected language. Detection is simple and sufficient for this file: Urdu letters select Urdu, two or more Roman-Urdu markers select Roman Urdu, and everything else stays in English. A very close second rule is included only when its score is at least 92 percent of the first, and even then the text is still the stored answer, not a blend. A broad question returns up to three questions to choose from. No match returns the fixed missing-handbook sentence."
    )
    w.table(
        "Handbook sections",
        ["Section", "Entries"],
        [
            ["Academic policies", "18"],
            ["Examinations", "18"],
            ["Fees and scholarships", "19"],
            ["Student discipline", "11"],
            ["Student facilities", "10"],
            ["Student services", "8"],
            ["Academic administration", "16"],
            ["Total", "100"],
        ],
        [320, 120],
    )
    w.h2("5.4 Question Routing")
    w.paragraph(
        "The phone routes before the service sees the text. The order is fixed, because a sentence can contain more than one clue. Greetings are recognised only when the whole message is a greeting, so \"hello, where is the library\" is not swallowed as small talk. Challan and slip phrases are next. Teacher phrasing and academic phrasing follow, with a guard so that the word \"policy\" is not treated as a personal mark. Place matching uses the name and the aliases. Only then does the leftover text go to the service."
    )
    w.paragraph(
        "On the service, answer_question ignores any instruction to let a model rewrite the line. The function loads the plan from the retriever and either asks a clarifying list or speaks the stored entries. History is not used to change the rule that is fetched. Place ids for the cards are chosen by a separate linker over the same handbook text and the place list, still limited to known ids. Transcription is the only call that leaves text generation to an external model, and that model is asked to transcribe, not to answer."
    )
    w.h2("5.5 Floor Search")
    w.paragraph(
        "A sheet is a set of nodes, corridor links, and optional doors on rooms. The search is A*. The score of a node is the distance walked so far plus the straight-line distance to the goal, which keeps the search pointed at the destination without giving up the shortest path [7]. Stair links carry a flag. Accessible mode skips them. When a room has doors, the route may enter and leave through those doors; otherwise it uses the room's own link to the corridor. The polyline is then simplified into walk steps. Collinear points do not produce a \"continue straight\" announcement."
    )
    w.h2("5.6 Fee Lines and Documents")
    w.paragraph(
        "The challan is drawn from two inputs: the student document, and a fee table kept in the service. Table 6 is that table. The module checks that each department's lines add up to the published total, so a later edit cannot print a total that disagrees with the rows. Dates, the challan number, and the session are filled when the page is rendered. The roll slip uses the same student identity. Neither page is a file uploaded by the student. The document row only says whether the page is allowed to open."
    )
    w.table(
        "Fee lines printed by the data service (PKR)",
        ["Line", "BSPSY", "BSCS", "BBA"],
        [
            ["Tuition", "95,000", "115,000", "78,000"],
            ["Examination", "8,000", "8,000", "8,000"],
            ["Laboratory", "7,000", "15,000", "4,000"],
            ["Library and IT", "6,000", "8,000", "6,000"],
            ["Student activity", "4,000", "4,000", "4,000"],
            ["Total", "120,000", "150,000", "100,000"],
        ],
        [150, 100, 100, 100],
    )
    w.h2("5.7 Voice Pipeline")
    w.paragraph(
        "The phone records mono AAC at 16 kHz into a temporary file. On stop, the file is posted to /api/chat/transcribe. The service forwards it to Whisper with a prompt that asks for a transcript only. The returned text is then treated exactly as if the student had typed it, so voice and typing share one router. Speaking uses the platform engine at a slightly slow rate so a rule with numbers can be followed in a corridor. The student can mute chat speech. The navigator's Voice button is separate and reads the step script."
    )
    w.h2("5.8 Tools")
    w.paragraph("Table 7 names the tools that are actually used to build and run the system, rather than a longer list of tools that were only considered.")
    w.table(
        "Tools used to build and run AICC",
        ["Tool", "Use"],
        [
            ["Flutter and Dart", "Phone application"],
            ["Python and FastAPI", "Data service and web portal"],
            ["Cloud Firestore and Firebase Auth", "Both databases and sessions"],
            ["Firebase Cloud Messaging", "Push notices"],
            ["fastembed MiniLM", "Handbook vectors"],
            ["Groq speech API", "Transcription"],
            ["Chart.js", "Web dashboard charts"],
            ["Flutter test and pytest", "Automated checks of routing and records"],
        ],
        [220, 280],
    )


def chapter_6(w, fig):
    w.chapter(6, "DETAILED DESIGN AND ARCHITECTURE")
    w.h2("6.1 System Architecture")
    w.paragraph(
        "The system has four layers, shown in Figure 5. The phone presents the student shell and the admin shell. The web portal presents the cohort dashboard and the student list. The data service is the only writer of academic rows and the checker of handbook answers. The two Firestore databases sit underneath. The phone is allowed to read and write campus collections directly, under security rules, because chat and teachers have to stay responsive and because those rules already express ownership. It is not allowed to hold the academic service account."
    )
    w.figure(fig["arch"], "Layered architecture of AICC")
    w.paragraph(
        "Figure 6 names the blocks inside those layers. Splash and sign-in sit in front of everything else. Home, documents, UniBot, teachers, notices, and the navigator are the student blocks. Admin screens and the mapping canvas are the administrator blocks. They all meet the service or the campus database, and they do not call each other's private state except through the signed-in session."
    )
    w.figure(fig["comp"], "Main components of the phone app and the service")
    w.h2("6.2 Data Flow")
    w.paragraph(
        "Figure 7 is the context. A student sends a question or a tap. AICC returns a screen. Academic records and campus maps are the two stores outside the conversation. Figure 8 opens that context. Sign-in produces a session. The session unlocks home, documents, teachers, notices, the assistant, the navigator, or the admin shell. Academic reads and writes go to the academic database. Place, chat, faculty, and sheet reads go to the campus database. The assistant additionally reads the handbook file, which is not a third database. It is a file loaded by the service."
    )
    w.figure(fig["dfd0"], "Context diagram (data flow, level 0)")
    w.figure(fig["dfd1"], "Data flow inside AICC (level 1)")
    w.h2("6.3 Data Design")
    w.paragraph(
        "Figure 9 is the entity picture. A student owns courses, documents, and notices. Those four live in the academic database, and the student id is the registration number. Faculty, places, chat sessions, chat messages, users, activity, and indoor maps live in the campus database. A place may point at a node on an indoor map. A chat message belongs to a session, and a session belongs to a user. That ownership is what the security rules check."
    )
    w.figure(fig["er"], "Entity relationship diagram")
    w.paragraph("Figure 10 and Figure 11 are the same split drawn as collections. Table 8 and Table 9 list the fields a developer has to keep stable, because the phone and the service both read them.")
    w.figure(fig["academic"], "Academic Firestore collections")
    w.figure(fig["campus"], "Campus Firestore collections")
    w.table(
        "Fields in the academic database",
        ["Collection", "Important fields"],
        [
            ["students/{registration}", "name, registrationNumber, department, semester, section, cgpaOverall"],
            ["courses", "courseCode, courseName, attendancePercent, semester"],
            ["documents", "docType (fee_challan or roll_number_slip), status, fileUrl"],
            ["notifications", "type, message, timestamp, read"],
        ],
        [180, 320],
    )
    w.table(
        "Fields in the campus database",
        ["Collection", "Important fields"],
        [
            ["users", "Profile for the signed-in account"],
            ["faculty", "name, department, designation, schedule, hours, office, status"],
            ["places", "name, aliases, category, building, floor, nodeId, hours"],
            ["indoor_maps", "Nodes, pathways, and entries for a sheet"],
            ["chat_sessions", "user_id and title"],
            ["chat_messages", "user_id, role, and content"],
            ["activity_events", "user_id and the action, such as logout"],
        ],
        [160, 340],
    )
    w.h2("6.4 Behaviour")
    w.paragraph("The sequences below are the five paths a demonstration usually follows. They are drawn from the code paths, not from a wished-for design.")
    w.figure(fig["login"], "Sequence: student sign-in and home load")
    w.paragraph("Sign-in exchanges the registration number and password for a Firebase session. The app then asks the service for that student and for the courses of the current semester. A failure stays on an error state with retry. An administrator session never paints this home screen.")
    w.figure(fig["chat"], "Sequence: a UniBot question")
    w.paragraph("Typed text is classified on the phone. Handbook questions are posted to the service, which reads the file and returns sentences and any place ids. The phone stores the turn in chat history and, if the speaker is on, speaks the text. A voice question inserts one extra step: the recording is transcribed, and the transcript comes back as the text to classify.")
    w.figure(fig["nav"], "Sequence: a spoken floor route")
    w.paragraph("The navigator never asks the handbook how to walk. It asks the sheet for a path, turns the path into steps, and speaks those steps. UniBot can still open the same place as a card, because both sides share the place id.")
    w.figure(fig["doc"], "Sequence: opening a fee challan")
    w.paragraph("The app reads the document row first. Only a ready challan requests the HTML page. The page is rendered from the student row and Table 6. A pending row stops before that request.")
    w.figure(fig["adminseq"], "Sequence: an administrator saves a student")
    w.paragraph("The form posts the student. The service checks the registration pattern, the department code, the semester, the section, and the CGPA range. Only then is the document written. The list the administrator is looking at reloads from that write.")
    w.h2("6.5 Activity and State")
    w.paragraph("Figure 17 is the decision path inside UniBot. Personal branches leave the diagram into a database read. The handbook branch is the only one that ranks text. Figure 18 is the session. There is no third mode. A signed-in user is either on the student shell or the admin shell, and signing out returns to the signed-out screen.")
    w.figure(fig["activity"], "Activity: how UniBot chooses an answer")
    w.figure(fig["state"], "Session states")
    w.paragraph(
        "Document status is a smaller machine with two states, pending and ready, and it only moves when an administrator updates the row. Teacher status is a field on the faculty document, shown as stored. It is not inferred from the timetable. If the stored status says the teacher is in class, that is because someone saved that status."
    )
    w.h2("6.6 Deployment")
    w.paragraph(
        "Figure 19 is the deployment. The phone holds the Flutter app. The host runs one FastAPI process, which serves both the JSON API and the web portal, and which renders challan and slip HTML. That process uses two service accounts. Students never see those accounts. Firebase hosts the two databases and Authentication, and it delivers push messages."
    )
    w.figure(fig["deploy"], "Deployment of the phone, the service, and the databases")
    w.h2("6.7 Application Screens")
    w.paragraph(
        "The figures in this section are reserved for screenshots of the running app and the web portal. Each box is intentionally blank so the captured screen can be placed there without changing the caption or the numbering. The captions match the surfaces that exist today."
    )
    w.shot("Splash screen and sign-in")
    w.paragraph("The splash leads into sign-in. The form asks for the registration number, or an administrator username, and the password. Sign-up is the same registration pattern. Errors from a short password or a bad pattern are shown on the form.")
    w.shot("Home screen with the academic record")
    w.paragraph("Home shows the welcome line, department, semester, section, CGPA, average attendance, the course list, and the three quick actions. A student with no course rows sees the empty state rather than a zero that looks like a real attendance.")
    w.shot("UniBot conversation")
    w.paragraph("The chat shows the student's words and the reply, plus a place card when the answer is a place. Suggested questions sit at the start of a new chat. History is a separate drawer item, not a second assistant.")
    w.shot("Voice input on UniBot")
    w.paragraph("Holding the microphone records. Stopping the recording sends the clip. The transcript is what gets answered. The speaker control mutes or unmutes spoken replies.")
    w.shot("Documents, fee challan, and roll-number slip")
    w.paragraph("The document sheet is opened from Home. A ready challan or slip fills the web view. A pending row stays on the sheet with its status.")
    w.shot("Teacher Tracking")
    w.paragraph("The list is the faculty collection. Opening a teacher shows the room, the hours, the schedule, and the status that were saved.")
    w.shot("Notifications")
    w.paragraph("Notices show type, message, and time. The drawer badge is the unread count. A broadcast from an administrator appears here for the students it was addressed to.")
    w.shot("Floor navigation and the voice guide")
    w.paragraph("The sheet shows the path after both ends are chosen. The Voice control reads the steps. The stairs control changes the graph, not only the colour of the line.")
    w.shot("Chat history and appearance")
    w.paragraph("History lists past sessions by the title taken from the first question. Appearance changes light and dark and does not write to the database.")
    w.shot("Administrator dashboard and students")
    w.paragraph("The dashboard counts students, teachers, pending documents, and average CGPA. Student management searches by registration number and opens the form whose checks match the service.")
    w.shot("Teachers, broadcast, activity, and the mapping canvas")
    w.paragraph("These are the other phone-admin jobs: faculty editing, a cohort notice, the activity list, and the canvas with select, building, node, pathway, and entry.")
    w.shot("Web admin portal")
    w.paragraph("The browser portal shows the cohort dashboard and the student list. Charts use the statistics route. It does not replace the mapping canvas, which stays on the phone.")


def _case(w, title, rows):
    w.h3(title)
    w.table(title, ["Item", "Detail"], rows, [160, 340])


def chapter_7(w):
    w.chapter(7, "IMPLEMENTATION AND TESTING")
    w.h2("7.1 Implementation")
    w.h3("7.1.1 Phone Application")
    w.paragraph(
        "The phone starts at the splash route, then sign-in or sign-up, then either the student shell or the admin shell. The student shell is one scaffold with a drawer. Tabs are home, chat, history, notices, and teachers. Navigation is a separate route so the sheet can use the full screen. Appearance is pushed on top of the shell. Session state is shared, which is why a role change can replace the shell instead of hiding a button."
    )
    w.paragraph(
        "UniBot's classifier lives beside the chat screen and is covered by unit tests for greetings, documents, academic wording, teachers, and places. The chat engine calls the service only for the handbook branch and for transcription. Documents, courses, and students go through the API client. Faculty, places, chat, and activity go through the campus Firestore client. Push registration is sent to the service so a later broadcast can target the device."
    )
    w.h3("7.1.2 Data Service")
    w.paragraph(
        "The service mounts routers for admin, catalog, students, statistics, courses, notices, documents, chat, and places, and it mounts the HTML routes for the challan and the slip. The academic client and the campus client are created from two credentials and kept under different names so a collection access cannot silently hit the wrong project. Student writes use a single validation model: the registration shape, the department list, semesters 1 to 4, sections A and B, and CGPA from 0 to 4. Course attendance is bounded from 0 to 100."
    )
    w.paragraph(
        "Handbook loading is cached on the file's modification time. Embeddings warm on a background thread. The chat route returns text plus place ids. The transcribe route returns text only. Statistics walk the students and the course collection-group, count pending documents, and cache the JSON. Place writes require the administrator dependency used by the other admin routes."
    )
    w.h3("7.1.3 Rules and Pages")
    w.paragraph(
        "Firestore rules on the campus project encode the ownership described in Chapter 6. The challan and slip templates extend one base page and add a meta tag for the document type and the ready state, which the app can read. Fee lines are not typed into the template. The template loops over the lines from the fee module."
    )
    w.h2("7.2 Testing Methodology")
    w.paragraph(
        "Testing is in two layers. Automated tests lock the decisions that are easy to break with a one-line change: the registration pattern, the intent order, place matching, sheet editing, and the refusal to emit an unknown place id. The cases in Section 7.3 are the paths a person walks on a device. Each case has a success input and a failure input. A failure input is expected to be rejected or to produce the empty, pending, or missing-handbook outcome. It is not expected to produce a confident wrong fact."
    )
    w.h2("7.3 Test Cases")
    _case(w, "7.3.1 Sign up", [
        ["Description", "Create an account from a registration number and a password."],
        ["Pre-conditions", "The registration number is not already bound."],
        ["Steps", "Open sign up. Enter the number and the password twice. Submit."],
        ["Success input", "FA26-BSCS-001 with department BSCS and a password of six or more characters."],
        ["Failure input", "An empty form, mismatched passwords, or FA26-BBA-001 with department BSCS."],
        ["Expected success", "The account exists and the student shell can bind the record."],
        ["Expected failure", "The form explains the pattern, the password, or the department mismatch."],
    ])
    _case(w, "7.3.2 Sign in and sign out", [
        ["Description", "Enter with an existing account and leave it again."],
        ["Pre-conditions", "An account from 7.3.1, or an administrator username."],
        ["Steps", "Sign in. Confirm the shell. Open the drawer and log out. Confirm."],
        ["Success input", "The same registration number and password."],
        ["Failure input", "A wrong password, or cancelling the sign-out dialog."],
        ["Expected success", "A student reaches Home. An administrator reaches the dashboard. Sign-out returns to the sign-in screen."],
        ["Expected failure", "A wrong password stays on sign-in. Cancelling sign-out leaves the session in place."],
    ])
    _case(w, "7.3.3 Home record", [
        ["Description", "The home screen matches the stored student and courses."],
        ["Pre-conditions", "The student has semester courses with attendance."],
        ["Steps", "Sign in. Read CGPA, attendance, and the course titles. Pull to refresh."],
        ["Success input", "A student in semester 3 of BSCS."],
        ["Failure input", "A registration with no student document, or a failed network call."],
        ["Expected success", "Attendance equals the average of the listed percentages. Only this semester's courses appear."],
        ["Expected failure", "The empty or error state appears, with retry where the load failed."],
    ])
    _case(w, "7.3.4 UniBot personal and policy questions", [
        ["Description", "Personal facts and campus rules stay apart."],
        ["Pre-conditions", "The student record and the handbook are both available."],
        ["Steps", "Ask for attendance. Ask for the attendance policy. Ask a rule that is not in the file."],
        ["Success input", "\"What is my attendance?\" and \"What is the attendance policy?\""],
        ["Failure input", "A made-up rule, such as a hostel allocation that the app does not store."],
        ["Expected success", "The first answer uses the course rows. The second quotes the handbook line, including the 80 percent figure stored there."],
        ["Expected failure", "The reply says the rule is not in the handbook and names the office."],
    ])
    _case(w, "7.3.5 Voice", [
        ["Description", "A spoken question becomes text and is then answered as typed text."],
        ["Pre-conditions", "Microphone permission is granted and the speech key is configured."],
        ["Steps", "Start recording, speak, stop, and wait for the reply. Then mute the speaker and ask again."],
        ["Success input", "A short question such as \"Where is the library?\""],
        ["Failure input", "A tap that produces an almost empty clip, or a denied microphone permission."],
        ["Expected success", "The transcript is shown and answered. With the speaker on, the reply is spoken."],
        ["Expected failure", "A too-short clip or a missing permission produces an error, not a handbook guess."],
    ])
    _case(w, "7.3.6 Documents", [
        ["Description", "A challan or slip opens only when it is ready."],
        ["Pre-conditions", "One document is ready and one is pending for the same student."],
        ["Steps", "Open Documents from Home. Tap each row. Ask UniBot for the challan."],
        ["Success input", "A fee challan whose status is ready."],
        ["Failure input", "A roll slip whose status is pending."],
        ["Expected success", "The ready page shows the student's name and registration number."],
        ["Expected failure", "The pending document does not open as a finished bill or slip."],
    ])
    _case(w, "7.3.7 Teachers and places", [
        ["Description", "A teacher and a place resolve to stored rows."],
        ["Pre-conditions", "Faculty and places are loaded."],
        ["Steps", "Search a teacher by name. Ask UniBot for that teacher. Ask for a place alias. Ask for a place that is not stored."],
        ["Success input", "A stored teacher name, and a stored alias such as the library."],
        ["Failure input", "A room name that is not in the place list."],
        ["Expected success", "The teacher screen and the chat agree on the room and the status. The place reply includes that place's card."],
        ["Expected failure", "The chat says the place is not on the campus map."],
    ])
    _case(w, "7.3.8 Floor route", [
        ["Description", "A path is drawn and can be spoken, including the stairs option."],
        ["Pre-conditions", "A published sheet links the two chosen nodes."],
        ["Steps", "Choose a start and a goal. Read the line. Turn on Voice. Turn on avoid-stairs and repeat."],
        ["Success input", "Two places whose nodes connect along the corridor."],
        ["Failure input", "Only one end chosen, or two nodes with no remaining edge once stairs are removed."],
        ["Expected success", "A path is drawn and the voice lists steps that end at the destination name."],
        ["Expected failure", "The screen waits for both ends, or it reports that no path exists. It does not draw through a wall."],
    ])
    _case(w, "7.3.9 Notices", [
        ["Description", "A student sees only that student's notices, and a broadcast reaches the chosen cohort."],
        ["Pre-conditions", "Two students in different sections, and an administrator."],
        ["Steps", "Broadcast to one section. Sign in as a student in that section and as a student outside it."],
        ["Success input", "A broadcast limited to section A of a department."],
        ["Failure input", "A student in section B looking for that notice."],
        ["Expected success", "Section A sees the notice. The badge counts it until it is marked read."],
        ["Expected failure", "Section B does not see the section A notice."],
    ])
    _case(w, "7.3.10 Administrator edits", [
        ["Description", "An administrator can save a valid student and cannot save an invalid one."],
        ["Pre-conditions", "An administrator session."],
        ["Steps", "Edit a name and save. Then enter a registration number whose department code disagrees, and save again."],
        ["Success input", "A matching registration number and a CGPA inside 0 to 4."],
        ["Failure input", "FA26-BBA-001 with department BSCS, or a CGPA above 4."],
        ["Expected success", "The student list shows the saved name."],
        ["Expected failure", "The service rejects the write and the previous row remains."],
    ])
    _case(w, "7.3.11 Web portal", [
        ["Description", "The browser dashboard agrees with the academic database."],
        ["Pre-conditions", "The service is running and the academic project has students."],
        ["Steps", "Open /admin. Read the student total and open the student list."],
        ["Success input", "A service with the seeded cohorts."],
        ["Failure input", "A service without academic credentials."],
        ["Expected success", "Totals, department splits, and the student list render."],
        ["Expected failure", "The page shows the error returned by the statistics or student route."],
    ])
    w.h2("7.4 Evaluation against the Specification")
    w.paragraph("Table 18 maps each feature in Section 4.4 to the part of the system that carries it. The point of the table is traceability. A requirement that cannot be pointed at a screen or a route is not claimed.")
    w.table(
        "Where each requirement lives",
        ["Requirement", "Where it is carried out"],
        [
            ["4.4.1 Accounts", "Splash, sign-in, sign-up, Firebase Authentication, session switch"],
            ["4.4.2 Home", "Home screen, student route, course route"],
            ["4.4.3 UniBot", "Intent router, handbook search, chat history"],
            ["4.4.4 Documents", "Document sheet, challan and slip pages"],
            ["4.4.5 Teachers", "Teacher Tracking and faculty collection"],
            ["4.4.6 Notices", "Notice list, broadcast route, push token"],
            ["4.4.7 Navigation", "Sheet search, voice steps, mapping canvas"],
            ["4.4.8 Administration", "Phone admin, web portal, statistics route"],
        ],
        [140, 360],
    )


def chapter_8(w, fig):
    w.chapter(8, "RESULTS AND DISCUSSION")
    w.paragraph(
        "This chapter describes what the finished system contains and how the pieces behave together. It does not report a survey, and it does not report an accuracy percentage for a model that is not allowed to write the answer. The result is the behaviour in Chapters 4 to 7, measured against the data the project actually stores."
    )
    w.h2("8.1 Handbook Coverage")
    w.paragraph(
        "The assistant's campus-rule memory is the 100-entry handbook. Figure 20 shows how those entries are spread. Fees and scholarships are the largest section, with 19 entries. Student services is the smallest, with 8. The split matters because a question about a quiet topic has fewer sentences to land on, and the missing-handbook reply is the correct result when the file has nothing close. The three languages are not three different policies. They are the same policy written out three times, which is why a Roman Urdu question can return the Roman Urdu answer without changing the number in it."
    )
    w.figure(fig["bars"], "Handbook entries in each section")
    w.h2("8.2 Records the Screens Can Show")
    w.paragraph(
        "The academic catalog in Table 4 is 3 departments by 4 semesters by 5 courses, which is 60 course templates, offered to 24 cohorts when both sections are seeded. The home screen never shows all 60. It shows the five for the signed-in semester, and the attendance card averages those five when they exist. CGPA is whatever was saved on the student, drawn on a 0 to 4 scale and, on the admin dashboard, counted into bands of 0.5."
    )
    w.paragraph(
        "The challan result is the page in Table 6. A BSCS challan itemises 115,000 tuition, 8,000 examination, 15,000 laboratory, 8,000 library and IT, and 4,000 student activity, totalling 150,000. BSPSY totals 120,000 and BBA totals 100,000. Those are the figures the service is willing to print. They are not fetched from an external accounts ledger at the moment the page opens."
    )
    w.h2("8.3 Routing Results")
    w.paragraph(
        "The useful result of the intent router is what it refuses to mix. A question that names attendance and also names a policy is treated according to the guards in the classifier: policy wording stays with the handbook, and a plain \"my attendance\" stays with the course rows. Place wording that matches an alias returns one place id. Place wording that matches nothing does not borrow a nearby building. Voice does not create a second answer path. After Whisper returns text, the text joins the same router, so a spoken policy question and a typed policy question are the same case."
    )
    w.paragraph(
        "On the floor, the result of A* is a polyline that stays on stored edges. Avoiding stairs changes the edge set before the search, so the spoken steps change when the path changes, and they do not change when the path cannot. The voice script is deterministic for a given polyline: the same corners produce the same \"leave\", \"turn\", and \"arrive\" lines."
    )
    w.h2("8.4 What the Administrator Sees")
    w.paragraph(
        "The phone dashboard and the web dashboard are two views of the same academic students, plus the campus faculty count on the phone. Pending documents are a count of document rows whose status is still pending, which is also why test 7.3.6 and the dashboard agree on the meaning of the word. Broadcasts are visible as notices on the student phone, filtered by the department, semester, and section that were selected. Activity shows the events the app wrote for that user, and an administrator can read across users because the security rules allow that read."
    )
    w.h2("8.5 Discussion")
    w.paragraph(
        "The design choice that most affects the result is the refusal to let a language model write the final sentence. The project still uses a neural model in two narrow places: MiniLM ranks handbook lines, and Whisper hears the student. Neither of those models is the author of a fee, a mark, or a room. That makes the system less flexible than a general chatbot and more predictable than one. A student who asks a question the handbook does not contain gets a short, slightly disappointing sentence. That sentence is the correct product behaviour."
    )
    w.paragraph(
        "The second choice is the pair of databases. It costs an extra credential and an extra mental model, and it matches the way the data is owned. Academic rows are a curated set with a strict shape. Campus rows are the live app: chat, maps, teachers, presence. Putting chat transcripts in the academic project would not have made them safer. The safety is the rule that checks user id, and that rule sits on the campus project where the transcripts are."
    )
    w.paragraph(
        "The limit of the result is the limit of the stored data. A teacher status is only as fresh as the last save. A route is only as good as the published sheet. A handbook line is only as right as the file. The app is built to show those sources, not to outgrow them. Where the university's live notice disagrees with a line in the file, the live notice wins, and the app does not pretend otherwise."
    )
    if EXTRA:
        w.h2("8.6 Notes from the Running System")
        for text in NOTES[:EXTRA]:
            w.paragraph(text)


def chapter_9(w):
    w.chapter(9, "CONCLUSION AND FUTURE WORK")
    w.h2("9.1 Conclusion")
    w.paragraph(
        "AICC set out to be a campus companion for the questions a student actually asks between classes, and to answer them from records the project holds. The finished phone app signs the student in, shows the academic home, talks through UniBot, opens a ready challan or slip, lists teachers and notices, and walks a floor route aloud. The data service checks those records, serves the handbook, transcribes speech, renders the documents, and hosts the cohort portal. Two Firestore databases keep the academic set and the campus set apart, with rules so one student's chat and notices stay theirs."
    )
    w.paragraph(
        "The objective that most changed the shape of the work was faithfulness. Personal numbers come from the student and the courses. Campus rules come from one of the 100 handbook entries, in the language of the question. Places and teachers come from their collections. If none of those sources has the answer, the app says so. That is a smaller claim than a general assistant, and it is the claim this system can keep."
    )
    w.h2("9.2 Future Work")
    w.paragraph("The following items are not in the app today. They are recorded so the boundary stays clear.")
    w.bullets([
        "A closer tie to a live office feed, if the university later offers one, so a challan total would not depend on the fee table shipped with the service.",
        "Spoken routes in Urdu and Roman Urdu. The chat already answers in those languages. The floor voice is English only.",
        "A richer sheet for more floors, using the same node and pathway tools, once those drawings are published by an administrator.",
        "Stronger session recovery on a changed password, which today is a manual sign-in again.",
    ])


def references(w):
    w.new_page()
    w.center("REFERENCES", 16, True, before=8, after=14)
    w.cat.headings.append((1, "REFERENCES", w.page_no, w.index))
    refs = [
        '[1] I. Sommerville, *Software Engineering*, 10th ed. Boston, MA, USA: Pearson, 2016.',
        '[2] *IEEE Recommended Practice for Software Requirements Specifications*, IEEE Std 830-1998, 1998.',
        '[3] K. E. Wiegers and J. Beatty, *Software Requirements*, 3rd ed. Redmond, WA, USA: Microsoft Press, 2013.',
        '[4] P. Lewis et al., "Retrieval-augmented generation for knowledge-intensive NLP tasks," in *Advances in Neural Information Processing Systems*, vol. 33, 2020, pp. 9459-9474.',
        '[5] W. Wang, F. Wei, L. Dong, H. Bao, N. Yang, and M. Zhou, "MiniLM: Deep self-attention distillation for task-agnostic compression of pre-trained transformers," in *Advances in Neural Information Processing Systems*, vol. 33, 2020, pp. 5776-5788.',
        '[6] N. Reimers and I. Gurevych, "Sentence-BERT: Sentence embeddings using Siamese BERT-networks," in *Proc. 2019 Conf. Empirical Methods in Natural Language Processing*, 2019, pp. 3982-3992.',
        '[7] P. E. Hart, N. J. Nilsson, and B. Raphael, "A formal basis for the heuristic determination of minimum cost paths," *IEEE Trans. Systems Science and Cybernetics*, vol. 4, no. 2, pp. 100-107, 1968.',
        '[8] A. Radford, J. W. Kim, T. Xu, G. Brockman, C. McLeavey, and I. Sutskever, "Robust speech recognition via large-scale weak supervision," in *Proc. 40th Int. Conf. Machine Learning*, 2023, pp. 28492-28518.',
        '[9] Flutter team, "Flutter documentation." [Online]. Available: https://docs.flutter.dev',
        '[10] S. Ramirez, "FastAPI documentation." [Online]. Available: https://fastapi.tiangolo.com',
        '[11] Google, "Cloud Firestore documentation." [Online]. Available: https://firebase.google.com/docs/firestore',
        '[12] Google, "Firebase Cloud Messaging." [Online]. Available: https://firebase.google.com/docs/cloud-messaging',
        '[13] R. T. Fielding, "Architectural styles and the design of network-based software architectures," Ph.D. dissertation, Univ. of California, Irvine, CA, USA, 2000.',
        '[14] Chart.js contributors, "Chart.js documentation." [Online]. Available: https://www.chartjs.org',
        '[15] Python Software Foundation, "Python 3 documentation." [Online]. Available: https://docs.python.org/3/',
        '[16] S. Ramirez and contributors, "Pydantic documentation." [Online]. Available: https://docs.pydantic.dev',
        '[17] Google, "Material Design." [Online]. Available: https://m3.material.io',
        '[18] Dart team, "Dart documentation." [Online]. Available: https://dart.dev/guides',
        '[19] A. Cockburn, *Writing Effective Use Cases*. Boston, MA, USA: Addison-Wesley, 2001.',
        '[20] J. Nielsen, "10 usability heuristics for user interface design," Nielsen Norman Group, 1994. [Online]. Available: https://www.nngroup.com/articles/ten-usability-heuristics/',
    ]
    for item in refs:
        w.reference(item)
