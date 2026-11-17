"""Body chapters for the AICC report. Only features that are in the app and the data service."""

COURSES = {
    "BSCS": {
        1: [("CSC101", "Programming Fundamentals"), ("MTH104", "Calculus and Analytical Geometry"), ("ENG101", "English Composition"), ("PHY101", "Applied Physics"), ("HUM111", "Islamic Studies")],
        2: [("CSC201", "Object Oriented Programming"), ("CSC202", "Digital Logic Design"), ("MTH204", "Linear Algebra"), ("STA201", "Statistics and Probability"), ("ENG201", "Technical Writing")],
        3: [("CSC301", "Data Structures and Algorithms"), ("CSC302", "Database Systems"), ("CSC303", "Computer Networks"), ("CSC304", "Operating Systems"), ("MTH301", "Discrete Mathematics")],
        4: [("CSC401", "Software Engineering"), ("CSC402", "Artificial Intelligence"), ("CSC403", "Web Technologies"), ("CSC404", "Final Year Project I"), ("CSC405", "Information Security")],
    },
    "BBA": {
        1: [("BBA101", "Introduction to Business"), ("ACC101", "Financial Accounting"), ("ECO101", "Microeconomics"), ("ENG101", "English Composition"), ("MTH101", "Business Mathematics")],
        2: [("BBA201", "Organizational Behavior"), ("ACC201", "Managerial Accounting"), ("ECO201", "Macroeconomics"), ("MKT201", "Principles of Marketing"), ("STA201", "Business Statistics")],
        3: [("BBA301", "Human Resource Management"), ("FIN301", "Corporate Finance"), ("MKT301", "Consumer Behavior"), ("BBA302", "Business Law"), ("BBA303", "Operations Management")],
        4: [("BBA401", "Strategic Management"), ("BBA402", "Entrepreneurship"), ("BBA403", "International Business"), ("BBA404", "Business Research Methods"), ("BBA405", "Final Year Project")],
    },
    "BSPSY": {
        1: [("PSY101", "Introduction to Psychology"), ("PSY102", "General Psychology"), ("ENG101", "English Composition"), ("BIO101", "Biological Basis of Behavior"), ("STA101", "Statistics for Psychology")],
        2: [("PSY201", "Developmental Psychology"), ("PSY202", "Social Psychology"), ("PSY203", "Research Methods in Psychology"), ("PSY204", "Cognitive Psychology"), ("PSY205", "Psychological Testing")],
        3: [("PSY301", "Abnormal Psychology"), ("PSY302", "Clinical Psychology"), ("PSY303", "Counseling Psychology"), ("PSY304", "Neuropsychology"), ("PSY305", "Health Psychology")],
        4: [("PSY401", "Industrial Psychology"), ("PSY402", "Forensic Psychology"), ("PSY403", "Community Psychology"), ("PSY404", "Psychology Internship"), ("PSY405", "Final Year Research Project")],
    },
}


def _reqs(w, items):
    w.numbered(items)


def chapter_1(w, fig):
    w.chapter(1, "INTRODUCTION")
    w.h2("1.1 Overview")
    w.paragraph(
        "A student on a campus usually needs a small fact, and needs it while walking. The fact might be this semester's attendance, the room where a teacher sits, the way to a lab, or whether the fee challan is ready to open. University portals already store the official record. They are the wrong shape for a question asked in a corridor, in a hurry, sometimes in Roman Urdu."
    )
    w.paragraph(
        "AICC, the AI Campus Companion, is the phone app built for that moment. The student signs in with a registration number. The home screen then shows the name, the programme, the semester, the section, the CGPA, and the courses of the current semester together with attendance. A chat named UniBot sits one tap away. A floor screen draws a route. A teacher list and a notice list cover the rest of the ordinary day. An administrator uses a separate set of screens, and a browser portal, to keep the records those screens read."
    )
    w.paragraph(
        "The work is split the way the running system is split. The phone app is a Flutter project. The data service is a FastAPI application. Academic records live in one Cloud Firestore database: a student document whose id is the registration number, with courses, notices, and documents nested under it. Campus records live in a second Firestore database: accounts, teachers, places, chat, activity, and the indoor sheets. The service reads both. The phone reads the campus database directly for chat history, teachers, and places, and calls the service for academic records, handbook answers, and speech-to-text."
    )
    w.paragraph("From the student's point of view the app offers:")
    w.bullets([
        "a home screen of the stored academic record for the signed-in registration number;",
        "UniBot, which answers from that record, from the teacher list, from the place list, or from the handbook;",
        "voice in and voice out: a recording is transcribed, and a reply can be spoken on the phone;",
        "fee challan and roll-number slip pages, opened only when the stored document is ready;",
        "a teacher directory with room, hours, and status;",
        "notices, including a push message that opens the notice list;",
        "a floor navigator that draws the shortest path and can read the turns;",
        "light and dark appearance; and",
        "an administrator area for students, teachers, notices, activity, and the floor drawing, plus a web page for the cohort dashboard and the student list.",
    ])
    w.h2("1.2 Motivation")
    w.paragraph(
        "The motivation is practical. A handbook answer such as the attendance rule is the same for every student, and it should come out the same way every time. A CGPA is not the same for every student, and it must come from that student's row, not from a language model guessing a plausible number. A room number is a stored field on a teacher or a place. Mixing those three kinds of answer in one chat box is useful only if the app can tell them apart."
    )
    w.paragraph(
        "Two further gaps showed up as soon as classmates tried early builds. People do not ask in one language. The same attendance question arrives in English, in Urdu script, and in Roman Urdu. And people ask while walking, so a map that only shows a pin is weaker than a route with spoken turns. The project was shaped around those two observations: keep the answer tied to a stored sentence or a stored field, and let the student speak and listen."
    )
    w.h2("1.3 Aim and Objectives")
    w.paragraph(
        "The aim is a campus companion that a student can open, sign in to, and use for the academic record, the handbook, the teachers, the notices, and the floor route, with an administrator able to keep the underlying records from the phone and from the web portal. The objectives are to:"
    )
    w.numbered([
        "sign a student in with a registration number of the form FA26-BSCS-001, and open the admin screens when the account is an administrator;",
        "show the stored student, the current semester's courses, CGPA, and the average of those courses' attendance on the home screen;",
        "answer a personal question from the stored record, a teacher question from the faculty list, and a place question from the place list;",
        "answer a campus-rule question from the handbook entry, in the language of the question, and say when the handbook has no entry;",
        "transcribe a short recording and speak a reply on the phone when the speaker is on;",
        "open a fee challan or a roll-number slip only when that document's status is ready;",
        "draw a shortest path on the floor sheet and read the turns, with an option to avoid stairs;",
        "let an administrator edit students, teachers, notices, and the floor, and let the web portal show cohort counts; and",
        "keep each student's courses, chat, and documents separate from every other student's.",
    ])
    w.h2("1.4 Gantt Chart")
    w.paragraph(
        "The work was planned as eight blocks across the two project semesters. Later blocks started only after the record they depend on existed: the home screen after the student documents, the assistant after the handbook, the navigator after the floor sheet, and the report after the screens were usable. Figure 1 shows that order. The blocks overlapped in the way a small project actually overlaps. A fix to registration checking, for example, touched the app, the service, and the admin form in the same week."
    )
    w.figure(fig["gantt"], "Gantt chart of the project blocks")
    w.h2("1.5 Scope")
    w.paragraph(
        "In scope is everything a person can do in the current app and in the data service. That is sign-in and sign-up, the home record, UniBot with voice, chat history, notices and push messages, the teacher directory, appearance, the floor navigator and its voice guide, the fee challan and the roll-number slip, the phone admin (dashboard, students, teachers, broadcast, activity, and the mapping canvas), and the web portal's cohort dashboard and student list. The databases in scope are the academic Firestore database and the campus Firestore database described in Chapter 6."
    )
    w.paragraph(
        "Out of scope is anything the app does not do. The app does not register a student for a course, publish an official result gazette, allocate a hostel, or track a bus. UniBot can repeat the handbook line about which office handles those jobs. It does not perform the job. The fee lines printed on a challan are the lines stored in the data service, not a live accounts-office ledger."
    )
    w.h2("1.6 Report Organization")
    w.paragraph("The rest of the report follows the same chapter order as the department pattern this document copies.")
    w.bullets([
        "Chapter 2 reviews campus assistants, retrieval, indoor routes, and voice, and compares AICC with nearby alternatives.",
        "Chapter 3 states the problem, the difficulties, and the approach that was built.",
        "Chapter 4 is the software requirements specification.",
        "Chapter 5 describes how the handbook, the intent router, the route, and the records were put together.",
        "Chapter 6 is the design: architecture, data, behaviour, and space for the application screenshots.",
        "Chapter 7 describes the implementation and the test cases.",
        "Chapter 8 discusses what the finished system shows.",
        "Chapter 9 concludes and lists future work that is not in the app today.",
    ])


def chapter_2(w):
    w.chapter(2, "LITERATURE REVIEW")
    w.h2("2.1 Campus Information and the Question People Actually Ask")
    w.paragraph(
        "Universities have kept the system of record and the system of conversation apart for a long time. A portal holds registration, attendance, and fees because those facts must be auditable [1]. A handbook holds rules because a rule must be citable. A phone list of the same facts is reliable and silent. It does not help a student who can describe a need but cannot name the menu that holds it. Writing the requirements for that kind of help is a normal software-requirements problem: name the user, name the job, and say what the system shall do [2], [3]."
    )
    w.paragraph(
        "The useful split, which this project keeps, is between a fact that belongs to one student and a rule that belongs to the campus. CGPA, attendance, and a document status are the first kind. The attendance percentage required to sit an exam is the second kind. A campus assistant that writes both kinds of sentence in the same voice is easy to demo and hard to trust. The literature on knowledge-intensive question answering makes the same point in another field: when the answer must be faithful to a source, retrieve the source and show it, rather than asking a model to recall it [4]."
    )
    w.h2("2.2 Retrieval instead of a Free Answer")
    w.paragraph(
        "Retrieval-augmented generation fetches passages and then asks a model to write an answer from those passages [4]. That pattern is attractive, and the data service still ranks handbook entries with the same kind of search: word overlap plus a multilingual sentence embedding [5], [6]. The reply the student sees is not a new paragraph. The service returns the handbook sentence itself, in English, Urdu, or Roman Urdu, matching the language of the question. A broad question receives up to three handbook questions to choose from. A question with no close entry receives a fixed line saying the rule is not in the handbook and should be confirmed with the Registrar or the relevant office."
    )
    w.paragraph(
        "This is stricter than a typical retrieval-augmented chatbot, and it is deliberate. Fees, attendance limits, and exam rules are the sort of sentence where a smooth paraphrase can change a number. The embedding model is paraphrase-multilingual-MiniLM-L12-v2, a distilled transformer small enough to keep in memory on the host that runs the service [5]. Until that model has finished loading, word overlap answers on its own, so a question is never blocked on a download. Personal marks never go through this search. They are read from Firestore."
    )
    w.h2("2.3 Indoor Routes")
    w.paragraph(
        "Outdoor turn-by-turn navigation is a solved product. Indoor navigation is not, because a phone's satellite fix is weak inside a building and a campus floor is a drawing, not a road network. The standard computational answer is still a graph: rooms and doors are nodes, corridors are edges, and a shortest-path algorithm joins the start to the goal [7]. AICC uses that approach on a floor sheet. Nodes and pathways are stored with the map. The search is A*: the cost so far plus the straight-line distance to the goal [7]. A switch for accessible walking drops edges marked as stairs. The path is then turned into short spoken steps (leave, turn, arrive) by looking at the angle at each corner."
    )
    w.paragraph(
        "The administrator does not edit a raw adjacency list. The mapping canvas on the phone has tools for a building, a node, a pathway, and an entry. Publishing a place attaches it to a node so that \"where is the library\" and \"navigate to the library\" use the same id. That link is what stops the chat from inventing a place that is not on the sheet."
    )
    w.h2("2.4 Voice")
    w.paragraph(
        "Speech in this project is two different jobs. Hearing the student is recognition. Whisper, used through the Groq speech API, turns a short recording into text [8]. The recording made on the phone is mono AAC at 16 kHz. The prompt asks the recogniser to write Urdu in Urdu script when the student speaks Urdu, and not to answer the question. Answering stays with the handbook and the stored records. Speaking the reply is synthesis, done on the phone with the platform text-to-speech engine, both in UniBot and on the floor screen. The speaker can be muted. Navigation has its own Voice button so a route can be heard without opening the chat."
    )
    w.h2("2.5 Phone, Service, and Database")
    w.paragraph(
        "Flutter is the UI toolkit for the phone app, with one codebase for the student shell and the admin shell [9]. FastAPI exposes the data service as JSON routes and also serves the small admin web site and the challan and slip pages [10]. Firestore is the document database for both the academic project and the campus project [11]. The phone's own Firebase Authentication holds the session. A registration number is stored as the sign-in identity; the app derives the authentication email from that number so the student never types an email address. Push notices use Firebase Cloud Messaging: the phone registers a token, and a broadcast from the admin path can wake the notice list [12]."
    )
    w.paragraph(
        "Two databases, rather than one, match the two kinds of data. Academic rows (student, course, attendance, document, notice) are the dummy academic set the service administers. Campus rows (login profile, faculty, places, indoor sheets, chat, activity) belong to the mobile project the phone opens directly. The service holds credentials for both, which is why a student save and a place save are different routes even though both end in Firestore."
    )
    w.h2("2.6 Comparison with Nearby Alternatives")
    w.paragraph(
        "Table 1 compares AICC with three things a student might already use. The point of the table is not that those tools are poor. It is that none of them is asked to do this particular mix: a personal record, a cited handbook line, a teacher room, and a spoken indoor route, behind one sign-in."
    )
    w.table(
        "Comparison of AICC with nearby alternatives",
        ["Need", "Portal or handbook", "Generic chatbot", "AICC"],
        [
            ["Personal CGPA and attendance", "Yes, in menus", "Would guess or refuse", "Read from the student row"],
            ["A campus rule", "Yes, as pages", "May paraphrase", "The handbook sentence"],
            ["Same rule in Roman Urdu", "Usually English only", "Varies", "Urdu and Roman Urdu stored"],
            ["Teacher room and status", "A directory, if any", "Not grounded", "Faculty record"],
            ["Indoor spoken route", "No", "No", "Sheet path and voice"],
            ["Fee challan for this student", "Accounts portal", "No", "Opened when status is ready"],
            ["Who may edit the record", "Office staff", "Nobody", "Administrator screens and web portal"],
        ],
        [140, 110, 110, 140],
    )
    w.h2("2.7 Summary")
    w.paragraph(
        "The literature this project actually leans on is small and practical. Requirements are written so a test can fail them [2], [3]. Answers that must stay faithful are retrieved, not invented [4], [5]. Indoor routes are shortest paths on a graph [7]. Speech is recognised by Whisper and spoken by the phone [8]. The rest of the report describes the system that was built on those choices, and not a larger campus-management suite."
    )


def chapter_3(w):
    w.chapter(3, "PROBLEM DEFINITION")
    w.h2("3.1 Problem Statement")
    w.paragraph(
        "A student at Lahore Garrison University can look up rules, teachers, and places, but the lookup is scattered. Rules sit in a handbook. The personal record sits in an office system. Rooms sit in someone's memory or in a list that is out of date by the afternoon. Asking a general chatbot feels faster, and it will happily produce a CGPA, a fee, or a room that was never stored. The problem is to give the student one signed-in place that answers only from data the project actually holds, and to give an administrator a way to keep that data without editing the phone app."
    )
    w.h2("3.2 Challenges")
    w.bullets([
        "One chat box receives many kinds of question. \"What is my attendance\" must not be answered with the campus attendance policy, and \"what is the attendance policy\" must not be answered with one student's percentage.",
        "The same question arrives in English, Urdu script, and Roman Urdu. The number in the answer, such as 80 percent attendance, has to survive that change of language.",
        "A place name in a sentence (\"library\", \"cafe\") has to resolve to a stored place id. If it does not, the app should say it cannot find the place, rather than describe a building it does not have.",
        "A document can exist and still be pending. Showing a challan page in that state would look like a bill that is not issued.",
        "The floor route has to be computable on the phone from the sheet, including a stairs-free option, and it has to be speakable as steps rather than as a list of coordinates.",
        "Two Firebase projects hold the data. A bug that writes a student into the campus project, or a place into the academic project, would show up as a missing record rather than as an error message.",
        "Administrators and students share a sign-in screen. The app has to open the correct shell, and it has to leave that shell if the role changes.",
    ])
    w.h2("3.3 Proposed Solution")
    w.paragraph(
        "The solution that was built is a client, a service, and two databases. On the phone, a small intent classifier runs before any network call. A greeting, a fee-challan request, a roll-slip request, an academic question, a teacher question, and a place question are handled from local data and from the service's record routes. Anything else is sent to the handbook search. The handbook search returns stored sentences. Whisper is used only to obtain text. The floor screen runs A* on the sheet the administrator published. The web portal reads the academic database for cohort counts and the student list. Chapter 4 turns this description into requirements. Chapter 6 draws it."
    )


from report_rest import add_rest  # noqa: E402


def build_body(w, fig):
    chapter_1(w, fig)
    chapter_2(w)
    chapter_3(w)
    add_rest(w, fig, COURSES)
