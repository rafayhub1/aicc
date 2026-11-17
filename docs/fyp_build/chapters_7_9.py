"""Chapters 7 to 9 and references."""

from styles import add_figure, add_kv_table, add_table, body, caption, chapter_title, heading, screenshot_slot, table_caption


def _case(document, number, title, rows):
    heading(document, f"7.2.{number} {title}", 2)
    table_caption(document, rows[0][1] if False else title)
    add_kv_table(document, rows)


def add_chapter_7(document):
    chapter_title(document, 7, "IMPLEMENTATION AND TESTING")
    heading(document, "7.1 Implementation Phase", 1)
    body(
        document,
        "The phone application is a Flutter project targeting Android. The service is a Python application run with Uvicorn. Firebase is configured with the FlutterFire options for the mobile project. The academic records live in a separate Firebase project so demonstration data is not mixed with chat accounts. The campus service reads its credential from the environment. The model key is not written into the client or into this report.",
    )
    body(
        document,
        "Shared widgets were built before features: buttons, cards, empty states, and error states. The student shell is a tabbed frame for Home, UniBot, history, notifications, and teachers. The floor map is a separate route. When the account is an administrator, the student shell is replaced by the admin shell.",
    )
    body(
        document,
        "Home reads the signed-in student and the courses for the current semester. Average attendance is the mean of those course percentages. UniBot classifies the text on the phone. A place hit renders a card. A remote answer renders the service text. Voice capture uploads a short recording, and the transcript then follows the same classifier. The teacher directory reads faculty profiles. Notifications combine the student’s notice list with push.",
    )
    body(
        document,
        "The indoor screen loads a building from the packaged demonstration file or from the remote indoor repository. The painter draws rooms and the active route. Preference for stairs is a cost change, not a filter that deletes the lift. The service validates registration numbers, bounds CGPA and attendance, and refuses a chat reply that would have to invent a place id. A seed script can create a repeatable set of students across BSCS, BSPSY, and BBA. Re-running it is safe.",
    )
    heading(document, "7.2 Testing Methodologies", 1)
    body(
        document,
        "Testing is layered. Pure functions are unit tested, including place matching and the indoor router. The service is tested for registration checks and document status. Each main use case below has a positive check and a negative check. A scripted walk on a device covers the path that crosses the phone and the service together.",
    )

    cases = [
        (
            "1",
            "Table 4: Validate Sign Up",
            [
                ("Test Case ID", "TC-01"),
                ("Test Case Title", "Validate Sign Up (Use case: Sign Up)"),
                ("Test Case Description", "Checks that a student can create an account with email, password, and a registration number."),
                ("Pre-conditions", "The user is on the sign-up screen and the registration number is not already bound."),
                ("Post-conditions", "The account exists and the student shell opens."),
                ("Test Steps", "1. Open sign up. 2. Enter email, password, and registration number. 3. Submit."),
                ("Positive Test Input", "A new email and FA26-BSCS-001 with department BSCS."),
                ("Negative Test Input", "Empty fields, mismatched passwords, or a registration code that does not match the department."),
                ("Expected Result (Positive)", "The account is created and Home opens."),
                ("Expected Result (Negative)", "An error is shown and no account is created."),
                ("Linked Requirement(s)", "Section 4.4.1"),
            ],
        ),
        (
            "2",
            "Table 5: Validate Log In",
            [
                ("Test Case ID", "TC-02"),
                ("Test Case Title", "Validate Log In (Use case: Sign in)"),
                ("Test Case Description", "Checks that a known student can sign in and that a bad password is rejected."),
                ("Pre-conditions", "An account already exists."),
                ("Post-conditions", "The session is open, or the user remains on the login screen."),
                ("Test Steps", "1. Open login. 2. Enter email and password. 3. Submit."),
                ("Positive Test Input", "The email and password of the seeded student."),
                ("Negative Test Input", "A wrong password or an unknown email."),
                ("Expected Result (Positive)", "Home opens and shows the stored name."),
                ("Expected Result (Negative)", "An error is shown and Home does not open."),
                ("Linked Requirement(s)", "Section 4.4.1"),
            ],
        ),
        (
            "3",
            "Table 6: Validate Ask the AI Assistant",
            [
                ("Test Case ID", "TC-03"),
                ("Test Case Title", "Validate Ask the AI Assistant"),
                ("Test Case Description", "Checks a place question and a question the handbook does not contain."),
                ("Pre-conditions", "The student is signed in and the place list is loaded."),
                ("Post-conditions", "The thread shows a card or a refusal."),
                ("Test Steps", "1. Open UniBot. 2. Ask where the library is. 3. Ask a question outside the handbook."),
                ("Positive Test Input", "Where is the library?"),
                ("Negative Test Input", "What is the cricket score?"),
                ("Expected Result (Positive)", "The Central Library card is shown from the place list."),
                ("Expected Result (Negative)", "The assistant refuses and does not invent a place card."),
                ("Linked Requirement(s)", "Section 4.4.3"),
            ],
        ),
        (
            "4",
            "Table 7: Validate Voice Input and Output",
            [
                ("Test Case ID", "TC-04"),
                ("Test Case Title", "Validate Voice Input and Output"),
                ("Test Case Description", "Checks that speech becomes a transcript and that the reply can be spoken."),
                ("Pre-conditions", "Microphone permission is granted."),
                ("Post-conditions", "The transcript is in the thread, or an error explains the failure."),
                ("Test Steps", "1. Tap the microphone. 2. Ask a short place question. 3. Listen to the reply."),
                ("Positive Test Input", "A clear short question, including a Roman Urdu place phrase."),
                ("Negative Test Input", "A clip that is too short to be speech."),
                ("Expected Result (Positive)", "The transcript is classified like typed text and the reply is spoken."),
                ("Expected Result (Negative)", "The service rejects the clip and no handbook fact is invented."),
                ("Linked Requirement(s)", "Section 4.4.3"),
            ],
        ),
        (
            "5",
            "Table 8: Validate Indoor Navigation",
            [
                ("Test Case ID", "TC-05"),
                ("Test Case Title", "Validate Indoor Navigation with the voice guide"),
                ("Test Case Description", "Checks that a room on the floor graph produces a path and a spoken step."),
                ("Pre-conditions", "The demonstration building is loaded and the start node is known."),
                ("Post-conditions", "The path is drawn and the next direction is spoken, or the screen explains that no path exists."),
                ("Test Steps", "1. Open Navigate. 2. Choose Classroom B-104. 3. Prefer stairs."),
                ("Positive Test Input", "A start node and a room that share the authored graph."),
                ("Negative Test Input", "A goal that has no connecting edge."),
                ("Expected Result (Positive)", "A* returns a node list and the voice guide speaks the first step."),
                ("Expected Result (Negative)", "No line is drawn through a wall. The screen says the path is unavailable."),
                ("Linked Requirement(s)", "Section 4.4.4"),
            ],
        ),
        (
            "6",
            "Table 9: Validate Open Fee Challan",
            [
                ("Test Case ID", "TC-06"),
                ("Test Case Title", "Validate Open Fee Challan"),
                ("Test Case Description", "Checks that a ready challan opens and a pending challan does not."),
                ("Pre-conditions", "The student has a fee-challan document."),
                ("Post-conditions", "The file is shown, or the status remains pending."),
                ("Test Steps", "1. Open Documents. 2. Tap the fee challan."),
                ("Positive Test Input", "Status ready and a file address."),
                ("Negative Test Input", "Status pending, or a missing file address."),
                ("Expected Result (Positive)", "The challan opens with the student’s name and registration number."),
                ("Expected Result (Negative)", "The status is shown and no broken page opens."),
                ("Linked Requirement(s)", "Section 4.4.6"),
            ],
        ),
        (
            "7",
            "Table 10: Validate Teacher Tracker",
            [
                ("Test Case ID", "TC-07"),
                ("Test Case Title", "Validate Teacher Tracker"),
                ("Test Case Description", "Checks search and the consultation hours on a profile."),
                ("Pre-conditions", "Faculty profiles are loaded."),
                ("Post-conditions", "The matching profile is shown, or the list is empty."),
                ("Test Steps", "1. Open Teacher Tracker. 2. Search a name. 3. Open the profile."),
                ("Positive Test Input", "A stored teacher name."),
                ("Negative Test Input", "A name that is not in the directory."),
                ("Expected Result (Positive)", "The profile shows department and consultation hours."),
                ("Expected Result (Negative)", "No profile is invented. The empty state is shown."),
                ("Linked Requirement(s)", "Section 4.4.5"),
            ],
        ),
        (
            "8",
            "Table 11: Validate Notifications",
            [
                ("Test Case ID", "TC-08"),
                ("Test Case Title", "Validate Notifications"),
                ("Test Case Description", "Checks that a notice is listed and can be marked read."),
                ("Pre-conditions", "The student has at least one notice."),
                ("Post-conditions", "The notice remains in the list with the read flag updated."),
                ("Test Steps", "1. Open Notifications. 2. Open a notice. 3. Mark it read."),
                ("Positive Test Input", "A stored campus notice."),
                ("Negative Test Input", "A signed-out user, or a student opening another student’s notices."),
                ("Expected Result (Positive)", "The notice is visible and stays in the list after it is marked read."),
                ("Expected Result (Negative)", "The list is not shown."),
                ("Linked Requirement(s)", "Section 4.4.5"),
            ],
        ),
        (
            "9",
            "Table 12: Validate Administrator Updates a Student",
            [
                ("Test Case ID", "TC-09"),
                ("Test Case Title", "Validate Administrator Updates a Student"),
                ("Test Case Description", "Checks that an administrator can save a student and that a bad registration number is rejected."),
                ("Pre-conditions", "The user is signed in as an administrator."),
                ("Post-conditions", "The student document matches the form, or the form shows an error."),
                ("Test Steps", "1. Open student management. 2. Edit the student. 3. Save."),
                ("Positive Test Input", "A name change and a registration number whose department code matches."),
                ("Negative Test Input", "A registration number such as FA26-BBA-001 with department BSCS."),
                ("Expected Result (Positive)", "The next student fetch shows the new name."),
                ("Expected Result (Negative)", "The service rejects the write."),
                ("Linked Requirement(s)", "Section 4.4.7"),
            ],
        ),
        (
            "10",
            "Table 13: Validate Map Admin Publishes a Place",
            [
                ("Test Case ID", "TC-10"),
                ("Test Case Title", "Validate Map Admin Publishes a Place"),
                ("Test Case Description", "Checks that a published place appears for students and that a student cannot publish one."),
                ("Pre-conditions", "The user is signed in as a map admin."),
                ("Post-conditions", "The place list contains the new alias, or the request is forbidden."),
                ("Test Steps", "1. Add a place pin and an alias. 2. Save. 3. Ask UniBot using the alias."),
                ("Positive Test Input", "A new alias for the LGU Cafe."),
                ("Negative Test Input", "The same save attempted with a student account."),
                ("Expected Result (Positive)", "The alias resolves to the cafe card."),
                ("Expected Result (Negative)", "The student receives an authorization error and the place list is unchanged."),
                ("Linked Requirement(s)", "Section 4.4.7"),
            ],
        ),
    ]
    for number, title, rows in cases:
        heading(document, f"7.2.{number} {title.split(': ', 1)[1]}", 2)
        table_caption(document, title)
        add_kv_table(document, rows)


def _shot(document, caption, note, text):
    screenshot_slot(document, caption, note)
    body(document, text)


def add_chapter_8(document, figures):
    chapter_title(document, 8, "RESULTS AND DISCUSSION")
    heading(document, "8.1 Overview of the Application", 1)
    body(
        document,
        "What we developed is an Android application backed by FastAPI. A new student starts from the splash and login screens and then reaches Home. From there the bottom navigation and the menu open UniBot, the floor map, Teacher Tracker, notifications and documents. An administrator signs into a separate set of screens for counts and student records. The empty boxes below are left on purpose. Paste the screenshot from the running app into each box.",
    )
    heading(document, "8.2 Modules and Screens", 1)
    body(
        document,
        "A short description of each screen is given under its box.",
        first_line=False,
    )
    heading(document, "8.2.1 Splash and Login", 2)
    _shot(
        document,
        "Figure 6.22: Splash and login screens",
        "Paste the splash screen and the login screen here.",
        "If no session is stored, the student sees the splash with the AICC name and then the login screen. Login has the email field, the password field, the Sign in button, and a link to create an account. A wrong password stays on this screen and shows an error. A correct student account opens Home. An administrator account opens the admin screens instead.",
    )
    heading(document, "8.2.2 Home Screen", 2)
    _shot(
        document,
        "Figure 6.23: Home screen",
        "Paste the Home screen here.",
        "Home is the first screen after a student logs in. It shows the name, the registration number, the programme, the semester and the section, then CGPA and attendance. Under that is the list of courses for the current semester. CGPA and attendance are read from the student record. They are not typed by the chatbot.",
    )
    heading(document, "8.2.3 AI Assistant and Voice", 2)
    _shot(
        document,
        "Figure 6.24: AI assistant and voice screens",
        "Paste the UniBot screen and the voice screen here.",
        "On UniBot the student types a normal sentence. The user’s message and the reply sit in the thread, and a known place such as the library comes back as a card with an action to open the map. The microphone starts voice input. The spoken reply uses the same answer the typed question would have received. If the handbook has no passage, the reply says so.",
    )
    heading(document, "8.2.4 Navigate", 2)
    _shot(
        document,
        "Figure 6.25: Navigate tab: route planning on the floor map",
        "Paste the floor-map screen here.",
        "Navigate shows the prepared floor. Rooms are drawn on the plan and the chosen path is a line along the corridors that were saved. Under the map the next direction is written, and the voice guide speaks that step. Preferring stairs changes the cost. It does not remove the lift from the map.",
    )
    heading(document, "8.2.5 Teacher Tracker", 2)
    _shot(
        document,
        "Figure 6.26: Teacher Tracker (faculty directory)",
        "Paste the Teacher Tracker screen here.",
        "Teacher Tracker is a search list of faculty. Each row shows the name, the department and the consultation hours that were saved on the profile. Searching a name that is not in the list leaves the list empty. The hours are not a live location.",
    )
    heading(document, "8.2.6 Notifications", 2)
    _shot(
        document,
        "Figure 6.27: Notifications screen",
        "Paste the Notifications screen here.",
        "Notifications lists the student’s notices, for example a fee challan that is ready, a roll slip that is ready, or a campus message. Opening a notice and marking it read keeps it in the list. Another student’s notices are not shown.",
    )
    heading(document, "8.2.7 Documents", 2)
    _shot(
        document,
        "Figure 6.28: Documents screen",
        "Paste the Documents screen here.",
        "Documents shows the fee challan and the roll number slip, each with a status. Ready opens the file. Pending stays on the screen as a status and does not open an empty page.",
    )
    heading(document, "8.2.8 Profile and Settings", 2)
    _shot(
        document,
        "Figure 6.38: Profile and settings screens",
        "Paste the profile screen and the settings screen here.",
        "Profile repeats the name, the registration number, the department, the semester, the section and the CGPA. Settings holds appearance, whether replies are spoken, the language, notifications, and Sign out. Sign out asks for confirmation so a stray tap does not drop the session.",
    )
    heading(document, "8.2.9 Admin Dashboard", 2)
    _shot(
        document,
        "Figure 6.39: Admin dashboard: overview and statistics",
        "Paste the admin overview screen here.",
        "The admin overview shows counts for students, teachers, places and notices, and a short list of recent edits. These numbers come from the stored records. A student account does not open this screen.",
    )
    heading(document, "8.2.10 Student Management", 2)
    _shot(
        document,
        "Figure 6.40: Admin dashboard: student management",
        "Paste the student-management screen here.",
        "Student management has a search by registration number and a list of students with semester and section. Add student opens a form. Saving a registration number whose department code does not match the department is rejected by the service.",
    )
    heading(document, "8.2.11 Fee Challan and Roll Number Slip", 2)
    _shot(
        document,
        "Figure 6.41: Generated fee challan and roll number slip",
        "Paste the fee challan and the roll number slip here.",
        "When the status is ready, the student sees the challan or the roll slip with the name, the registration number, the programme and the semester stored for that student. The slip also carries the roll number and the section. A document that is still pending is not shown as a finished page.",
    )
    heading(document, "8.3 Discussion", 1)
    body(
        document,
        "The checks were made against the requirements in Chapter 4. A known place name returns that place’s card. A personal number matches the student row. A route is a path on edges an administrator drew. A question the handbook does not contain does not grow a place card. Those are the results that separate this app from a general chatbot and from a public map, which was the comparison in Table 1.",
    )
    body(
        document,
        "Figure 8.1 counts the acceptance checks written in Chapter 7. Each bar is how many checks were written for that area: sign-in, the assistant and voice, the indoor route, documents, the directory and notices, and the admin update. These are the scripted checks from the test cases. We did not run a counted poll of students, so the figure is not a percentage of people who said they liked the app.",
    )
    _fig = add_figure
    _fig(document, figures["survey"], width=6.3)
    caption(document, "Figure 8.1: User acceptance survey results")
    body(
        document,
        "The limit we are not hiding is the outdoor map. The coordinates in the seed data are a sketch of the DHA Phase 6 campus. They are enough to show the screens and the route algorithm. They are not enough to tell a student that the cafe is a measured number of metres from the gate. Until a survey fills the lengths, a demo should say “this is the path we published”.",
    )
    table_caption(document, "Table 14: Implementation status of the SRS requirements")
    add_table(
        document,
        ["Requirement", "Status", "Where it is shown"],
        [
            ["Sign in and sign up", "Implemented", "Figure 6.22, TC-01, TC-02"],
            ["Academic dashboard", "Implemented", "Figure 6.23"],
            ["AI assistant and voice", "Implemented", "Figure 6.24, TC-03, TC-04"],
            ["Indoor route and voice guide", "Implemented", "Figure 6.25, TC-05"],
            ["Teacher tracker and notices", "Implemented", "Figures 6.26 and 6.27, TC-07, TC-08"],
            ["Fee challan and roll slip", "Implemented", "Figures 6.28 and 6.41, TC-06"],
            ["Admin student update", "Implemented", "Figures 6.39 and 6.40, TC-09"],
            ["Map admin place publish", "Implemented", "TC-10"],
            ["Surveyed outdoor GPS error", "Not in this delivery", "Field log left empty"],
        ],
    )
    table_caption(document, "Table 15: Differences between the proposal and the delivered system")
    add_table(
        document,
        ["Proposal idea", "What was delivered"],
        [
            ["A single chatbot for every campus fact", "Places, records, and the handbook are separate stores"],
            ["Live indoor positioning", "A route from a chosen node or a QR code"],
            ["One database for all data", "Firebase for accounts and chat, Firestore for academic records"],
            ["The model on the phone", "The model key stays on the service"],
        ],
    )


def add_chapter_9(document):
    chapter_title(document, 9, "CONCLUSION AND FUTURE WORK")
    body(
        document,
        "AICC gives an LGU student one Android app for the record, the question and the indoor route. The student can sign in, read CGPA and attendance, ask by text or voice, open a challan when it is ready, find a teacher’s hours, and hear the next direction on a floor we drew from the campus plan. The administrator can correct the record that the student will see next. Where the handbook has no answer, the app says so. A made-up room number would be worse than a short “ask the office”.",
    )
    body(
        document,
        "The app works on the data it was given. It is not a surveyed positioning product yet, and the outdoor sketch should not be described as a measured distance.",
    )
    heading(document, "9.1 Future Work", 1)
    heading(document, "9.1.1 Surveyed campus graph", 2)
    body(
        document,
        "If each outdoor edge is measured, the same router can report a distance that someone can check by walking it. The GPS-error log should be filled in at that point. Until then the cells stay empty on purpose.",
    )
    heading(document, "9.1.2 More buildings and official plans", 2)
    body(
        document,
        "Figure 5.2 can take the next official floor when the university releases the drawing. A new room is a new node and new edges. The router does not need a separate case for every room.",
    )
    heading(document, "9.1.3 Richer evaluation and iOS", 2)
    body(
        document,
        "A proper student study can replace the checklist in Figure 8.1 with real scores from users. The same Flutter screens can be built for iOS once Firebase and the speech plugins are checked on that platform. Open Urdu speech, beyond the Roman Urdu phrases we prepared, can come after that.",
    )


def add_references(document):
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.shared import Pt

    from styles import BLACK, _set_run_font

    paragraph = document.add_paragraph()
    paragraph.paragraph_format.page_break_before = True
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.space_after = Pt(12)
    run = paragraph.add_run("REFERENCES")
    _set_run_font(run, size=20, bold=True, color=BLACK)
    items = [
        "[1] P. Lewis, E. Perez, A. Piktus, F. Petroni, V. Karpukhin, N. Goyal, H. Küttler, M. Lewis, W. Yih, T. Rocktäschel, S. Riedel, and D. Kiela, “Retrieval-augmented generation for knowledge-intensive NLP tasks,” in Advances in Neural Information Processing Systems, 2020.",
        "[2] E. W. Dijkstra, “A note on two problems in connexion with graphs,” Numerische Mathematik, vol. 1, pp. 269–271, 1959.",
        "[3] P. E. Hart, N. J. Nilsson, and B. Raphael, “A formal basis for the heuristic determination of minimum cost paths,” IEEE Transactions on Systems Science and Cybernetics, vol. 4, no. 2, pp. 100–107, 1968.",
        "[4] F. Zafari, A. Gkelias, and K. K. Leung, “A survey of indoor localization systems and technologies,” IEEE Communications Surveys & Tutorials, vol. 21, no. 3, pp. 2568–2599, 2019.",
    ]
    for item in items:
        body(document, item, first_line=False)
