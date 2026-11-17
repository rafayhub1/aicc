"""Front matter in the shape of the internal-evaluation template."""

from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt

from styles import BLACK, _set_run_font, body, center, heading, page_break, toc_field

TITLE = "AICC: An AI Campus Companion for Academic Assistance and Campus Navigation"


def _line(document, text, size=12, bold=False, italic=False, before=0, after=6):
    return center(document, text, size=size, bold=bold, italic=italic, before=before, after=after, color=BLACK)


def _block(document, text, size=16, bold=True, before=0, after=8):
    paragraph = document.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.space_before = Pt(before)
    paragraph.paragraph_format.space_after = Pt(after)
    paragraph.paragraph_format.line_spacing = 1.0
    run = paragraph.add_run(text)
    _set_run_font(run, size=size, bold=bold, color=BLACK)
    return paragraph


def add_front(document):
    _block(document, TITLE, 18, True, before=24, after=8)
    _line(document, "________________________________", 14, after=10)
    _line(document, "Submitted by", 14, True, before=8, after=10)
    _line(document, "Abdul", 14, True, after=4)
    _line(document, "Session 2023-2027", 14, before=8, after=12)
    _line(document, "Supervised by", 14, True, before=6, after=8)
    _line(document, "_______________________________", 14, after=16)
    _line(document, "Department of Computer Science", 16, True, before=8, after=2)
    _line(document, "Lahore Garrison University", 14, True, after=2)
    _line(document, "Lahore", 14, True, after=8)

    page_break(document)
    _block(document, TITLE, 16, True, before=12, after=12)
    _line(document, "A project submitted to the", 12, before=6)
    _line(document, "Department of Computer Science", 13, True, after=6)
    _line(document, "In", 12, before=4, after=4)
    _line(document, "Partial Fulfillment of the Requirements for the", 12, after=2)
    _line(document, "Bachelor’s Degree in Computer Science", 13, True, after=10)
    _line(document, "By", 12, before=6, after=6)
    _line(document, "Abdul", 13, True, after=12)
    _line(document, "Internal Supervisor", 12, True, before=8, after=6)
    _line(document, "________________________________", 12, after=12)
    _line(document, "External Examiner", 12, True, before=6, after=6)
    _line(document, "________________________________", 12, after=12)
    _line(document, "Chairperson", 12, True, before=6, after=6)
    _line(document, "Dr. Erum Mehmood, Assistant Professor", 12, after=2)
    _line(document, "Department of Computer Science", 12, after=8)

    page_break(document)
    _block(document, "COPYRIGHTS", 16, True, before=6, after=12)
    body(
        document,
        "This is to certify that the project titled “AICC: An AI Campus Companion for Academic Assistance and Campus Navigation” is the academic work of Abdul, a student of BS Computer Science in the Department of Computer Science, Lahore Garrison University, Lahore, during the academic session 2023-2027, in partial fulfilment of the requirements for the degree of Bachelor of Science in Computer Science, and that the project has not formed the basis for the award previously of any other degree, diploma, fellowship, or any other similar title.",
        first_line=False,
    )
    _line(document, "Abdul        ______________________________", 12, before=18, after=8)

    page_break(document)
    _block(document, "DECLARATION", 16, True, before=6, after=12)
    body(
        document,
        "We declare that the report titled “AICC: An AI Campus Companion for Academic Assistance and Campus Navigation” describes the final year project work presented to the Department of Computer Science, Lahore Garrison University. The analysis, design, and system described here were done for this degree. The project has not been submitted to any other college or university. Handbook answers used by the assistant come from student-information material. Where a live office notice disagrees with the handbook, the office notice remains authoritative.",
        first_line=False,
    )
    _line(document, "Group Members", 13, True, before=14, after=8)
    _line(document, "Abdul        ______________________________", 12, after=8)
    _line(document, "Supervisor", 13, True, before=10, after=8)
    _line(document, "________________        ________________", 12, after=8)
    _line(document, "Date        ________________", 12, after=6)

    page_break(document)
    _block(document, "DEDICATION", 16, True, before=6, after=12)
    body(
        document,
        "We dedicate this work to our parents and teachers. They put up with the late nights, and they are the reason we finished. We also kept thinking of students who lose a class period looking for a room, a teacher, or a document that should have taken one question.",
        first_line=False,
    )

    page_break(document)
    _block(document, "ACKNOWLEDGEMENTS", 16, True, before=6, after=12)
    body(
        document,
        "First of all we thank Allah Almighty for the health and the time to finish this project. We thank our supervisor for checking the scope and for sitting with us when the design was still messy. We thank the Department of Computer Science at Lahore Garrison University, and the classmates who tried the chat in English and in Roman Urdu and told us when a place name did not match.",
        first_line=False,
    )
    body(
        document,
        "We built on Flutter, FastAPI and Firebase, and on the graph-search and retrieval papers listed at the end. If a route or a handbook line is still wrong, that is on us. Attendance, fees, exams and conduct still belong to the university offices, not to this app.",
        first_line=False,
    )

    page_break(document)
    _block(document, "Table of Contents", 16, True, before=6, after=12)
    paragraph = document.add_paragraph()
    paragraph.paragraph_format.line_spacing = 1.15
    toc_field(paragraph, ' TOC \\o "1-2" \\h \\z \\u ')

    page_break(document)
    _block(document, "List of Tables", 16, True, before=6, after=10)
    for item in [
        "Table 1: Comparison of AICC with nearby alternatives",
        "Table 2: Minimum hardware and software requirements",
        "Table 3: Technologies implemented in AICC",
        "Table 4: Validate Sign Up",
        "Table 5: Validate Log In",
        "Table 6: Validate Ask the AI Assistant",
        "Table 7: Validate Voice Input and Output",
        "Table 8: Validate Indoor Navigation",
        "Table 9: Validate Open Fee Challan",
        "Table 10: Validate Teacher Tracker",
        "Table 11: Validate Notifications",
        "Table 12: Validate Administrator Updates a Student",
        "Table 13: Validate Map Admin Publishes a Place",
        "Table 14: Implementation status of the SRS requirements",
        "Table 15: Differences between the proposal and the delivered system",
    ]:
        body(document, item, first_line=False)

    page_break(document)
    _block(document, "List of Figures", 16, True, before=6, after=10)
    for item in [
        "Figure 1.1: Gantt chart of the 32-week project plan",
        "Figure 4.1: Use case diagram: student (mobile app)",
        "Figure 4.2: Use case diagram: administrator and map admin",
        "Figure 5.1: Agile development workflow used in the project",
        "Figure 5.2: CAD to navigation map conversion pipeline",
        "Figure 6.1: Overall system architecture of AICC",
        "Figure 6.2: Component diagram",
        "Figure 6.3: Data flow diagram, level 0 (context diagram)",
        "Figure 6.4: Data flow diagram, level 1",
        "Figure 6.5: Entity relationship diagram",
        "Figure 6.6: Database diagram: core backend",
        "Figure 6.7: Database diagram: academic data service (Cloud Firestore)",
        "Figure 6.8: Class diagram: core app modules",
        "Figure 6.9: Class diagram: indoor navigation",
        "Figure 6.10: Class diagram: data service models",
        "Figure 6.11: Sequence diagram: student login",
        "Figure 6.12: Sequence diagram: asking the AI assistant",
        "Figure 6.13: Sequence diagram: navigation with the voice guide",
        "Figure 6.14: Sequence diagram: opening a fee challan",
        "Figure 6.15: Sequence diagram: administrator updates a student record",
        "Figure 6.16: Activity diagram: AI assistant (text and voice)",
        "Figure 6.17: Activity diagram: indoor navigation with the voice directions guide",
        "Figure 6.18: State machine diagram: application session",
        "Figure 6.19: State machine diagram: teacher availability",
        "Figure 6.20: State machine diagram: document status",
        "Figure 6.21: Deployment diagram",
        "Figure 6.22: Splash and login screens",
        "Figure 6.23: Home screen",
        "Figure 6.24: AI assistant and voice screens",
        "Figure 6.25: Navigate tab: route planning on the floor map",
        "Figure 6.26: Teacher Tracker (faculty directory)",
        "Figure 6.27: Notifications screen",
        "Figure 6.28: Documents screen",
        "Figure 6.38: Profile and settings screens",
        "Figure 6.39: Admin dashboard: overview and statistics",
        "Figure 6.40: Admin dashboard: student management",
        "Figure 6.41: Generated fee challan and roll number slip",
        "Figure 8.1: User acceptance survey results",
    ]:
        body(document, item, first_line=False)

    page_break(document)
    _block(document, "List of Abbreviation", 16, True, before=6, after=10)
    from styles import add_table

    add_table(
        document,
        ["Short form", "Stands for"],
        [
            ["AICC", "AI Campus Companion"],
            ["AI", "Artificial Intelligence"],
            ["API", "Application Programming Interface"],
            ["A*", "A-star path search"],
            ["CAD", "Computer-Aided Design"],
            ["CGPA", "Cumulative Grade Point Average"],
            ["DFD", "Data Flow Diagram"],
            ["DWG", "Drawing file used by CAD tools"],
            ["ERD", "Entity Relationship Diagram"],
            ["GPS", "Global Positioning System"],
            ["HTTP", "Hypertext Transfer Protocol"],
            ["LGU", "Lahore Garrison University"],
            ["QR", "Quick Response code"],
            ["RAG", "Retrieval-Augmented Generation"],
            ["REST", "Representational State Transfer"],
            ["SRS", "Software Requirement Specification"],
            ["UI", "User Interface"],
        ],
    )

    page_break(document)
    _block(document, "ABSTRACT", 16, True, before=6, after=12)
    body(
        document,
        "AICC is a mobile app we built for students at Lahore Garrison University. After sign-in, a student can see CGPA, courses and attendance from the stored record, ask a question in English or Roman Urdu, and follow walking directions inside a building we prepared. An admin can correct a student, a teacher, a notice or a place without us having to release a new app.",
        first_line=False,
    )
    body(
        document,
        "A normal chatbot will still answer when the campus has no such fact. Google Maps knows the road and not the corridor, the stair or the classroom door. We kept those jobs separate. Personal numbers come from Cloud Firestore. Place names come from a list we maintain. Other questions are answered from handbook text. A route is only drawn on paths an admin has added. When a language model is used, it only rewrites a passage we already found, and the API key stays on the server.",
        first_line=False,
    )
    body(
        document,
        "We built the app in small steps with Flutter, FastAPI and Firebase. The floor map came from the campus CAD drawing. We checked sign-in, the assistant, voice, indoor navigation, documents and the admin update. The outdoor coordinates are still a rough sketch until the campus is surveyed properly. Until then, the app answers from records the university can edit.",
        first_line=False,
    )
