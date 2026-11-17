"""Chapters 4 and 5."""

from styles import add_figure, add_table, body, bullet, caption, chapter_title, heading, table_caption


def _fig(document, path, text, width=6.2):
    add_figure(document, path, width=width)
    caption(document, text)


def _label(document, text):
    from docx.shared import Pt

    from styles import _set_run_font

    paragraph = document.add_paragraph()
    paragraph.paragraph_format.space_before = Pt(8)
    paragraph.paragraph_format.space_after = Pt(2)
    paragraph.paragraph_format.line_spacing = 1.15
    run = paragraph.add_run(text)
    _set_run_font(run, size=12, bold=True)


def _feature(document, title, description, stimulus, requirements):
    heading(document, title, 2)
    _label(document, "Description and Priority")
    body(document, description)
    _label(document, "Stimulus/Response Sequences")
    body(document, stimulus)
    _label(document, "Functional Requirements")
    for item in requirements:
        body(document, item, first_line=False)


def add_chapter_4(document, figures):
    chapter_title(document, 4, "SOFTWARE REQUIREMENT SPECIFICATION")
    heading(document, "4.1 Introduction", 1)
    body(
        document,
        "The Software Requirements Specification (SRS) of AICC: An AI Campus Companion for Academic Assistance and Campus Navigation is presented in this chapter. It tells the developers, the testers and the supervisor what the system should do. The layout follows IEEE Std 830-1998, which is the structure still used for final-year reports in the department. Live bus tracking and hostel booking are not part of this specification.",
    )
    heading(document, "4.1.1 Purpose", 2)
    body(
        document,
        "In this section we describe the functions AICC must perform. The functional requirements, the non-functional requirements, the external interfaces and the system features are listed here. Design, coding and the test cases in Chapter 7 all come back to a requirement in this chapter.",
    )
    heading(document, "4.1.2 Document Conventions", 2)
    body(
        document,
        "Times New Roman is used for the report. Body text is 12 pt with 1.5 line spacing and one inch margins. A requirement is written as “the system will…”. Each functional requirement has an ID such as 4.4.1.1. A student means a signed-in enrolled user. A map admin is the administrator when the job is a place or a floor. A place card is a stored place, not a sentence made up by the model. Registration numbers look like FA26-BSCS-001.",
    )
    heading(document, "4.1.3 Intended Audience and Reading Suggestions", 2)
    body(
        document,
        "The supervisor and the examiner should read Chapters 1 to 3 first, then this chapter, then the diagrams in Chapter 6. A developer maintaining the app can start at Section 4.4 and Chapter 5. A reader who only wants the screens can go to the figures at the end of Chapter 6.",
    )
    heading(document, "4.1.4 Product Scope", 2)
    body(
        document,
        "In scope: sign-up and sign-in, the home dashboard, UniBot with voice, chat history, notifications, the teacher directory, light and dark appearance, the indoor floor map with a voice guide, and the admin console for students, teachers, notices, places, and indoor areas. Out of scope: official course registration, result gazettes, hostel allocation, and live bus tracking.",
    )
    heading(document, "4.2 Overall Description", 1)
    heading(document, "4.2.1 Product Perspective", 2)
    body(
        document,
        "AICC sits beside the university offices and the public map. It does not replace the student portal. It depends on a campus HTTP service, on Firebase Authentication, on Cloud Firestore for academic records, and on Groq for handbook wording and speech-to-text. If the service is asleep on a free hosting tier, the phone shows a waking state and retries. Place answers and stored records must still be usable when the model is down. The architecture is drawn in Figure 6.1.",
    )
    heading(document, "4.2.2 Product Functions", 2)
    bullet(document, "Create an account and keep a session until sign-out.")
    bullet(document, "Show CGPA, current courses, and average attendance from the student record.")
    bullet(document, "Open a fee challan or a roll-number slip when the document status is ready.")
    bullet(document, "Answer a place question from the place list, including aliases such as canteen for the LGU Cafe.")
    bullet(document, "Answer an open handbook question from retrieved passages only.")
    bullet(document, "Accept speech and speak the reply.")
    bullet(document, "Search a teacher and show consultation hours.")
    bullet(document, "Plan an indoor route and speak the next direction.")
    bullet(document, "Let an administrator edit students, teachers, notices, places, and indoor areas.")
    heading(document, "4.2.3 User Classes and Characteristics", 2)
    body(
        document,
        "The student wants a short answer and a route, and must not edit another student or see the model key. The administrator wants to correct records and publish places, and must not treat a generated sentence as university policy. The map admin is the administrator working on the floor graph. Teachers do not have to operate the application for the scenarios in this report.",
    )
    heading(document, "4.2.4 Operating Environment", 2)
    body(document, "Table 2 gives the minimum hardware and software for using the system and for developing it.")
    table_caption(document, "Table 2: Minimum hardware and software requirements")
    add_table(
        document,
        ["Item", "Mobile device (user)", "Development machine"],
        [
            ["Operating system", "Android 8.0 or later", "Windows 10 or 11"],
            ["Processor", "Dual-core, 1.5 GHz", "Dual-core, 2.0 GHz or better"],
            ["RAM", "2 GB", "8 GB recommended"],
            ["Storage", "About 200 MB free", "2 GB free"],
            ["Peripherals", "Microphone, speaker", "None required"],
            ["Network", "Wi-Fi or mobile data", "Internet connection"],
            ["Software", "AICC application", "Flutter SDK, Python 3, Android Studio"],
        ],
    )
    heading(document, "4.2.5 Design and Implementation Constraints", 2)
    bullet(document, "The Groq key shall remain in the service environment.")
    bullet(document, "A student shall read only that student’s courses, documents, and chat.")
    bullet(document, "Indoor edges shall be authored. The system shall not join two nearby points across a wall.")
    bullet(document, "Department codes in the seed data are BSCS, BSPSY, and BBA. The code inside the registration number shall match the department.")
    bullet(document, "CGPA is on a 4.0 scale. Attendance is a percentage from 0 to 100.")
    heading(document, "4.2.6 User Documentation", 2)
    body(
        document,
        "The student-facing help is the suggested questions on an empty chat, the empty and error states on each screen, and this report. An administrator uses the same report and the field labels on the admin forms.",
    )
    heading(document, "4.2.7 Assumptions and Dependencies", 2)
    bullet(document, "The student has a network connection for the first load of records.")
    bullet(document, "Firebase and the campus service are reachable for sign-in and for open questions.")
    bullet(document, "GPS inside a building is not a reliable position.")
    bullet(document, "Handbook text is an aid. A signed office notice remains authoritative.")
    bullet(document, "Demonstration coordinates are not a surveyed map.")
    heading(document, "4.3 External Interface Requirements", 1)
    heading(document, "4.3.1 User Interfaces", 2)
    body(
        document,
        "The student shell has Home, UniBot, history, notifications, and teachers, plus the floor map. The admin shell has a dashboard, student management, and place tools. Buttons, empty states, and errors use the same widgets. The screens are shown in Figures 6.22 to 6.28 and Figures 6.38 to 6.41.",
    )
    heading(document, "4.3.2 Hardware Interfaces", 2)
    body(
        document,
        "The phone uses the microphone for voice questions, the speaker for spoken directions, and the camera only when a QR start code is scanned. No other custom hardware is required.",
    )
    heading(document, "4.3.3 Software Interfaces", 2)
    body(
        document,
        "The application talks to Firebase Authentication, Cloud Firestore, and the FastAPI service over HTTPS and JSON. The service talks to Groq for wording and transcription. Google Maps is opened only for an off-campus walking handoff.",
    )
    heading(document, "4.3.4 Communications Interfaces", 2)
    body(
        document,
        "Requests use HTTPS. Push notices use Firebase Cloud Messaging. The phone stores the service address and can override it for a local demonstration.",
    )
    heading(document, "4.4 System Features", 1)
    _feature(
        document,
        "4.4.1 Student Authentication and Accounts",
        "Every student and every administrator has an account, so one student’s courses and challan are never mixed with another student’s. The user signs up with an email, a password and a registration number such as FA26-BSCS-001. The department code inside that number has to match the department on the form. Firebase Authentication keeps the password. If the account is an administrator, the app opens the admin screens instead of the student home.",
        "Stimulus: the user enters an email and a password on the login or sign-up screen. Response: the app checks the account, loads the student or the admin role, and opens the matching home screen.",
        [
            "ID 4.4.1.1: The system will let a user sign up and log in with an email and a password.",
            "ID 4.4.1.2: The system will bind a student account to a registration number whose department code matches the department.",
            "ID 4.4.1.3: The system will keep the session until the user signs out.",
            "ID 4.4.1.4: The system will open the admin shell when the account is an administrator.",
        ],
    )
    _feature(
        document,
        "4.4.2 Academic Dashboard",
        "The home screen is the first thing a student sees after login. It shows the name, the registration number, the programme, the semester and the section, then the CGPA and the attendance. Attendance is the average of the current semester’s course percentages. It is not a second number stored beside them, and it is not written by the chatbot.",
        "Stimulus: the student opens Home. Response: the app reads that student’s row and the current courses and shows CGPA, attendance and the course list.",
        [
            "ID 4.4.2.1: The system will show the stored CGPA on a 4.0 scale.",
            "ID 4.4.2.2: The system will list the courses of the student’s current semester.",
            "ID 4.4.2.3: The system will show attendance as the average of those course percentages.",
            "ID 4.4.2.4: The system will not ask the language model for a CGPA or an attendance figure.",
        ],
    )
    _feature(
        document,
        "4.4.3 Interactive AI Assistant",
        "UniBot is the chat screen. The student types or speaks in ordinary English, or in Roman Urdu for a place, and the app works out what is being asked. A known place, such as the library or the canteen, returns that place’s card from the list we maintain. A personal question, such as attendance, is read from the student record. An open question is sent to the server, which first finds handbook passages and only then asks the model to phrase them. If the handbook has nothing, the assistant says so instead of inventing a fine or a room.",
        "Stimulus: the student sends a text or a voice message. Response: the app shows a place card, a record answer, a handbook answer, or a refusal.",
        [
            "ID 4.4.3.1: The system will accept text and voice questions.",
            "ID 4.4.3.2: The system will answer a known place name from the place list before calling a model.",
            "ID 4.4.3.3: The system will answer an open question only from retrieved handbook passages.",
            "ID 4.4.3.4: The system will refuse a question that is outside the handbook.",
            "ID 4.4.3.5: The system will keep the chat history for the signed-in account.",
        ],
    )
    _feature(
        document,
        "4.4.4 Indoor Navigation and the Voice Guide",
        "The Navigate screen shows a floor we prepared from the campus drawing. The student picks a room, for example Classroom B-104. The app runs A* on edges that were drawn by hand, so a line is never guessed across a wall. Stairs and the lift are both kept. Preferring stairs only makes the stairs cheaper. The voice guide then speaks the next step.",
        "Stimulus: the student chooses a room, or scans a QR code at a door. Response: the path is drawn and the next direction is spoken.",
        [
            "ID 4.4.4.1: The system will compute an indoor route on the authored floor graph.",
            "ID 4.4.4.2: The system will change floors by stairs or by lift.",
            "ID 4.4.4.3: The system will let the student prefer stairs without deleting the lift.",
            "ID 4.4.4.4: The system will speak the next direction of the path.",
            "ID 4.4.4.5: The system will not draw a route through a wall when no edge exists.",
        ],
    )
    _feature(
        document,
        "4.4.5 Teacher Tracker and Notifications",
        "Teacher Tracker is a directory. The student searches a name and opens a profile with the department and the consultation hours. Those hours are what was saved. The app does not follow the teacher’s live location. Notifications list campus notices, including a challan or a roll slip that has become ready. Marking a notice as read leaves it in the list.",
        "Stimulus: the student searches a teacher or opens Notifications. Response: the matching profile is shown, or the notice list is shown and a notice can be marked read.",
        [
            "ID 4.4.5.1: The system will let the student search faculty by name.",
            "ID 4.4.5.2: The system will show the stored department and consultation hours.",
            "ID 4.4.5.3: The system will list the student’s notices.",
            "ID 4.4.5.4: The system will mark a notice read without deleting it.",
        ],
    )
    _feature(
        document,
        "4.4.6 Fee Challan and Roll Number Slip",
        "Documents holds the fee challan and the roll number slip for the signed-in student. Each one has a status of pending or ready. The file opens only when the status is ready and a file address is stored. A pending document stays on the screen as a status. It does not open a blank page.",
        "Stimulus: the student taps a document. Response: the challan or the roll slip opens if it is ready, otherwise the status is shown.",
        [
            "ID 4.4.6.1: The system will list the fee challan and the roll number slip of the signed-in student.",
            "ID 4.4.6.2: The system will open the file only when the status is ready.",
            "ID 4.4.6.3: The system will keep a pending document as a status and will not open a broken page.",
        ],
    )
    _feature(
        document,
        "4.4.7 Administrator and Map Admin",
        "The administrator looks after the records the student will read next. From the admin screens they can see counts, edit a student, keep teacher profiles, and send a notice. The same person, when working on the map, can publish a place, edit a walkway, edit an indoor area, and print a QR code that sets the start of a route. A student account cannot do these saves.",
        "Stimulus: the administrator saves a student or a place. Response: the service checks the data, writes it, and the next student fetch shows the change.",
        [
            "ID 4.4.7.1: The system will let an administrator create and update a student, including courses, notices and documents.",
            "ID 4.4.7.2: The system will reject a registration number whose department code does not match the department.",
            "ID 4.4.7.3: The system will let a map admin publish a place, an alias, a walkway and an indoor area.",
            "ID 4.4.7.4: The system will refuse the same save when the account is a student.",
        ],
    )
    heading(document, "4.4.8 Use Cases", 2)
    body(
        document,
        "Figure 4.1 is the student on the mobile app. Figure 4.2 separates the administrator, who edits records, from the map admin, who edits places and floors. Both actors are the same staff role. They are drawn apart so the two jobs stay easy to see.",
    )
    _fig(document, figures["uc_student"], "Figure 4.1: Use case diagram: student (mobile app)", width=6.1)
    _fig(document, figures["uc_admin"], "Figure 4.2: Use case diagram: administrator and map admin", width=6.1)
    heading(document, "4.5 Other Nonfunctional Requirements", 1)
    heading(document, "4.5.1 Performance Requirements", 2)
    body(
        document,
        "Place match and a route on the demonstration graph shall complete on the phone without a visible wait beyond a tap. The first call to a sleeping host may take longer, and the phone shall show that it is waking rather than a blank screen.",
    )
    heading(document, "4.5.2 Security Requirements", 2)
    body(
        document,
        "Passwords are handled by Firebase Authentication. Admin routes require an administrator credential. The model key is not shipped inside the application. A student token does not authorize another student’s documents. Chat history belongs to the signed-in account.",
    )


def add_chapter_5(document, figures):
    chapter_title(document, 5, "METHODOLOGY")
    heading(document, "5.1 Agile Development Methodology", 1)
    body(
        document,
        "The project was built in short iterations. Each iteration took one student path, such as sign-in, the dashboard, a place question, an indoor route, or an admin edit. The path was implemented, checked with a test or a scripted walk, and then kept or corrected. Figure 5.1 shows that cycle. A large up-front specification would have frozen screens before the floor graph and the handbook had been tried together.",
    )
    _fig(document, figures["agile"], "Figure 5.1: Agile development workflow used in the project", width=6.3)
    body(
        document,
        "The first semester fixed the problem and the requirements. The second semester delivered working software every few weeks: the shell, then records, then UniBot, then the floor map, then the admin forms. A feature that could not be shown on a phone was not treated as done.",
    )
    heading(document, "5.2 System Methodology", 1)
    body(
        document,
        "Two methods carry a request. For a question, the phone classifies the text. A known place name never leaves the phone. A personal number is read from the student record. Anything else goes to the service, which retrieves handbook passages and allows the model to phrase only those passages.",
    )
    body(
        document,
        "For a building, the method is the pipeline in Figure 5.2. The campus drawing is a CAD file. The floor is exported as an image. Rooms, doors, stairs, and the lift are marked. Navigation nodes are placed at doors and junctions. Edges are drawn by hand, so two points that are close across a wall are not joined. Costs distinguish stairs, the lift, and walking speed. The saved graph is what the voice guide reads. The guide speaks the steps of the path. It does not invent a corridor that the drawing did not contain.",
    )
    _fig(document, figures["pipeline"], "Figure 5.2: CAD to navigation map conversion pipeline", width=5.4)
    heading(document, "5.3 Tools and Technologies", 1)
    body(document, "Table 3 lists the technologies used in the delivered system.")
    table_caption(document, "Table 3: Technologies implemented in AICC")
    add_table(
        document,
        ["Component", "Selected technology"],
        [
            ["Mobile application", "Flutter and Dart (Android)"],
            ["State on the phone", "Provider and shared preferences"],
            ["Backend", "Python, FastAPI, Pydantic"],
            ["Academic store", "Cloud Firestore"],
            ["Authentication", "Firebase Authentication"],
            ["Chat and faculty", "Cloud Firestore in the app project"],
            ["Assistant wording", "Handbook retrieval and Groq"],
            ["Voice", "Server transcription and flutter_tts"],
            ["Notifications", "Firebase Cloud Messaging"],
            ["Indoor route", "A* on an authored floor graph"],
            ["Outdoor handoff", "Google Maps, off campus only"],
            ["Maps source", "CAD drawing exported to a floor image"],
            ["Version control", "Git"],
            ["Testing", "Flutter tests, service checks, and scripted walks"],
        ],
    )
    heading(document, "5.4 Hardware and Software Requirements", 1)
    heading(document, "5.4.1 Hardware Requirements", 2)
    body(
        document,
        "A student needs an Android phone with a microphone and a speaker. The development machine used Windows with enough memory to run an Android emulator or a USB device. No dedicated server hardware was purchased. The service is deployed on a hosted Python process.",
    )
    heading(document, "5.4.2 Software Requirements", 2)
    body(
        document,
        "Development uses the Flutter SDK, Android Studio, Python 3, and a browser for the API documentation. The running system needs the AICC application, a Firebase project, the Firestore academic project, and the FastAPI service with its environment variables. The handbook file is read by the service at startup.",
    )
