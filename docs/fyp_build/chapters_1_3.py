"""Chapters 1 to 3, following the internal-evaluation template."""

from styles import add_figure, add_table, body, bullet, caption, chapter_title, heading, table_caption


def _fig(document, path, text, width=6.3):
    add_figure(document, path, width=width)
    caption(document, text)


def add_chapter_1(document, figures):
    chapter_title(document, 1, "INTRODUCTION", break_before=True)
    heading(document, "1.1 Overview", 1)
    body(
        document,
        "Students at Lahore Garrison University already know this problem. A class moves, a fee challan appears, or someone asks where Classroom B-104 is, and the answer is usually a friend, a notice, or a guess. The university has the information. It just does not travel with the student who is standing in the corridor.",
    )
    body(
        document,
        "AICC, the AI Campus Companion, was made for that. The student signs in and can see the stored CGPA, courses and attendance, ask a question by typing or by speaking, and follow a route inside a building we prepared. An administrator can correct a student, a teacher, a notice or a place without us shipping a new application. The app does not replace the registrar, and it does not replace Google Maps on the road.",
    )
    body(
        document,
        "A general chatbot will still answer when our handbook has no such fact, and it will happily invent a room or a fine. A public map stops at the gate. AICC only shows a number when that number is in the student record, and it only draws a corridor when someone drew that corridor.",
    )
    heading(document, "1.2 Aim and Objective", 1)
    body(
        document,
        "The goal of this project is to build a campus companion that helps an LGU student find a record, a place and a walking route without guessing. Place lookup and the student’s own record must keep working even when the language model is down. The objectives are:",
    )
    bullet(document, "To show CGPA, current courses, attendance, the fee challan and the roll-number slip from the campus record.")
    bullet(document, "To answer place questions from a list we maintain, including names such as canteen for the LGU Cafe.")
    bullet(document, "To answer handbook questions from retrieved passages, and to let the model phrase only those passages.")
    bullet(document, "To refuse a question that is not in the handbook, instead of inventing a mark, a fee or a coordinate.")
    bullet(document, "To compute an indoor route, including stairs and the lift, and to speak the steps.")
    bullet(document, "To give an administrator screens for students, teachers, notices, places and indoor areas.")
    body(document, "Some behaviour was fixed during development and is part of the delivered app:", first_line=False)
    bullet(document, "English and Roman Urdu for prepared place names and handbook questions.")
    bullet(document, "The language-model key stays on the server and is not placed inside the phone app.")
    bullet(document, "A pending challan stays a status. The file opens only when it is ready.")
    bullet(document, "Live bus tracking, hostel allocation, course registration and official results stay outside the app. The assistant can say which office does them. It does not do them itself.")
    heading(document, "1.3 Gantt Chart", 1)
    body(
        document,
        "Figure 1.1 spreads the work over 32 weeks, which is two semesters of 16 weeks each. In the first semester the title, proposal, literature review, requirements, and design were prepared. In the second semester the Flutter application, the FastAPI service, Cloud Firestore, and the navigation maps were built. The final weeks were used for testing and this report.",
    )
    _fig(document, figures["gantt"], "Figure 1.1: Gantt chart of the 32-week project plan", width=6.4)
    heading(document, "1.4 Report Organization", 1)
    body(document, "The following chapters are organised as follows:")
    body(document, "Chapter 1 (Introduction) begins with an overview, followed by the aim, the objectives, the Gantt chart and this outline.")
    body(document, "Chapter 2 (Literature Review) reviews earlier work on campus assistants, grounded question answering, and indoor navigation, and ends with the gap this project fills.")
    body(document, "Chapter 3 (Problem Definition) states the domain, the problems with existing tools, and how AICC answers them.")
    body(document, "Chapter 4 (Software Requirement Specification) holds the SRS: purpose and scope, overall description, interfaces, system features, use cases, and non-functional requirements.")
    body(document, "Chapter 5 (Methodology) describes the Agile process, the CAD-to-map pipeline, and the tools, hardware, and software that were used.")
    body(document, "Chapter 6 (Detailed Design and Architecture) shows the architecture and then the design diagrams: component, data flow, ERD, database, class, sequence, activity, state, deployment, and the application screens.")
    body(document, "Chapter 7 (Implementation and Testing) describes how the system was built and gives a test case for every main use case, each with a positive and a negative check.")
    body(document, "Chapter 8 (Results and Discussion) discusses the screens and the acceptance checks, then compares the delivery with the requirements.")
    body(document, "Chapter 9 (Conclusion and Future Work) closes the report and lists future work. The references follow at the end.")


def add_chapter_2(document):
    chapter_title(document, 2, "LITERATURE REVIEW")
    heading(document, "2.1 Related Literature", 1)
    body(
        document,
        "Universities have long separated the system of record from the system of conversation. Portals hold registration, attendance, and fees because those facts must be auditable. Handbooks hold rules because those rules must be citable. A phone list of the same facts is reliable and silent. It does not help a student who can describe a need but cannot name the menu that holds it.",
    )
    body(
        document,
        "Later campus applications added search and chat. The gain is that “where can I eat?” is a real question. The loss is that a generative model will answer even when the store has no passage. Lewis and colleagues showed that retrieval-augmented generation reduces this failure by conditioning the model on retrieved text rather than on the model’s memory alone [1]. AICC retrieves handbook passages before it asks a model to speak. The handbook and the student record remain the sources. The chat text is a view.",
    )
    body(
        document,
        "Outdoor walking on a campus is a graph problem. Dijkstra’s algorithm finds a minimum path on a graph with non-negative edge weights [2]. Public mapping services are strong on city roads and weak on the paved paths, lawns, and indoor stairs that join campus places. AICC therefore keeps its own walkway graph for the campus and uses a public map only when the student is outside the gate.",
    )
    body(
        document,
        "Indoor search adds floors. A* search uses a heuristic to reach a goal faster than blind Dijkstra when the heuristic does not overestimate the remaining cost [3]. Indoor nodes in this project are local metres on a floor. A stair or a lift is an edge with its own cost, not a fake outdoor coordinate. GPS indoors is a poor position because the satellite signal is blocked. Zafari, Gkelias, and Leung survey radio maps, inertial sensors, and visual methods that can work in a prepared building, and all of them need a survey and calibration [4]. This project does not claim that kind of positioning. An indoor route starts from a chosen node or from a QR code at a door.",
    )
    heading(document, "2.2 Research Gap", 1)
    body(
        document,
        "A student at this campus can already open a general chatbot or a public map. The chatbot has no duty to the handbook and will invent a room or a fine. The public map does not contain the corridor. A radio indoor system can locate a phone, and it needs a survey this project did not have. The gap is a companion that answers from records an administrator can edit, and that draws a route only on edges someone drew.",
    )
    body(
        document,
        "Table 1 compares AICC with those alternatives. The comparison is about fit to this campus problem.",
    )
    table_caption(document, "Table 1: Comparison of AICC with nearby alternatives")
    add_table(
        document,
        ["Need", "General chatbot", "Public map", "AICC"],
        [
            ["Place answer", "May invent a place", "City pin, not a room", "Stored place list"],
            ["Personal CGPA", "May invent a number", "Not in scope", "Student record"],
            ["Indoor route", "A sentence, not a path", "No corridor", "A* on drawn edges"],
            ["Update a fact", "Retrain or hope", "Vendor update", "Edit the record or the place"],
            ["Model key", "Often on the client", "Not applicable", "Stays on the server"],
        ],
    )


def add_chapter_3(document):
    chapter_title(document, 3, "PROBLEM DEFINITION")
    body(
        document,
        "This project sits in campus information systems. It is for an enrolled student at Lahore Garrison University who needs a record, a room or a rule while walking, and for the administrator who keeps those records correct. Teachers appear as directory profiles. A person who is not signed in is not a full user.",
    )
    body(
        document,
        "The information is usually already written down. Attendance, library hours, the fee challan and the teacher’s consultation hour all exist somewhere. What the student actually does is ask a friend, open a general chatbot, or open Google Maps. A reminder app waits for the student to type every detail. A general chatbot does not know this campus and will still produce an answer. Google Maps knows the road and stops at the gate. None of them can open this student’s challan and then take the student along a corridor that was actually drawn.",
    )
    body(
        document,
        "AICC is the Android app we built to cover that. The phone decides what the question is and draws the route. The server looks up the handbook and, when needed, asks a model to phrase only that text. Cloud Firestore holds the academic record. If the handbook has nothing on the question, the assistant names the office to ask. We are not claiming a surveyed GPS error. The outdoor map is still a working sketch of the DHA Phase 6 campus until a proper survey replaces it.",
    )
