"""Front matter in the same order as the uploaded LGU report."""

from report_engine import BOTTOM, F_BOLD, F_REG, LEFT, RIGHT, Writer


def _entry(writer: Writer, title, page_no, level, body_index, upper=False):
    size = 12
    indent = LEFT + (0 if level <= 1 else 16 if level == 2 else 32)
    label = title.upper() if upper else title
    pn = str(page_no)
    pn_w = F_REG.text_length(pn, fontsize=size)
    pn_x = RIGHT - pn_w
    face = F_BOLD if level == 1 else F_REG
    fontname = "tb" if level == 1 else "t"
    max_title = pn_x - indent - 28
    shown = label
    while face.text_length(shown, fontsize=size) > max_title and len(shown) > 12:
        shown = shown[:-2].rstrip()
    if shown != label:
        shown += "..."
    step = 16 if level == 1 else 15
    if writer.y + step > BOTTOM:
        return False
    y = writer.y + size
    writer.page.insert_text((indent, y), shown, fontname=fontname, fontsize=size, color=(0, 0, 0))
    writer.page.insert_text((pn_x, y), pn, fontname="t", fontsize=size, color=(0, 0, 0))
    dot = F_REG.text_length(".", fontsize=size)
    x = indent + face.text_length(shown, fontsize=size) + 5
    while x + dot < pn_x - 3:
        writer.page.insert_text((x, y), ".", fontname="t", fontsize=size, color=(0, 0, 0))
        x += dot
    if body_index is not None:
        writer.links.append((writer.index, (indent, writer.y, RIGHT, writer.y + step), body_index))
    writer.y += step
    return True


def _list_page(writer, heading, rows, kind):
    writer.new_page()
    writer.center(heading, 16, True, before=4, after=12)
    for number, caption, page in rows:
        ok = _entry(writer, f"{kind} {number}: {caption}", page, 2, page - 1, upper=False)
        if not ok:
            break


def build_front(catalog):
    w = Writer(catalog, leading=16, numbered="roman")

    w.new_page(show_number=False)
    w.y = 100
    for line in (
        "AICC – An AI Campus Companion for",
        "Academic Assistance and Campus",
        "Navigation",
    ):
        w.center(line, 20, True, before=1, after=2)
    w.center("Submitted by", 12, True, before=36, after=10)
    w.center("Abdul", 16, True, before=2, after=6)
    w.center("Session 2023-2027", 14, False, before=10, after=18)
    w.center("Supervised by", 12, True, before=6, after=10)
    w.center("_______________________________", 14, False, before=4, after=36)
    w.center("Department of Computer Science", 16, True, before=10, after=4)
    w.center("Lahore Garrison University", 16, True, before=2, after=2)
    w.center("Lahore", 16, True, before=2, after=2)

    w.new_page()
    w.y = 86
    for line in (
        "AICC – An AI Campus Companion",
        "for Academic Assistance and",
        "Campus Navigation",
    ):
        w.center(line, 18, True, before=1, after=2)
    w.center("A project submitted to the", 14, False, before=18, after=2)
    w.center("Department of Computer Science", 14, False, before=2, after=2)
    w.center("In", 14, False, before=10, after=2)
    w.center("Partial Fulfillment of the Requirements for the", 14, False, before=2, after=2)
    w.center("Bachelor's Degree in Computer Science", 14, False, before=2, after=12)
    w.center("By", 14, False, before=8, after=4)
    w.center("Abdul", 14, True, before=2, after=18)
    w.paragraph("**Internal Supervisor**", justify=False, before=6, after=2)
    w.paragraph("________________________________", justify=False, after=2)
    w.paragraph("Department of Computer Science", justify=False, after=8)
    w.paragraph("**External Examiner**", justify=False, after=2)
    w.paragraph("________________________________", justify=False, after=8)
    w.paragraph("**Chairperson**", justify=False, after=2)
    w.paragraph("**Dr. Erum Mehmood**", justify=False, after=1)
    w.paragraph("Assistant Professor", justify=False, after=1)
    w.paragraph("Department of Computer Science", justify=False, after=2)

    w.new_page()
    w.center("COPYRIGHTS", 16, True, before=6, after=14)
    w.paragraph(
        "This is to certify that the project titled \"AICC: An AI Campus Companion for Academic Assistance and Campus Navigation\" is the academic work of Abdul, a student of BS Computer Science in the Department of Computer Science, Lahore Garrison University, Lahore, during the academic session 2023-2027, in partial fulfilment of the requirements for the degree of Bachelor of Science in Computer Science. The project has not been used as the basis for any other degree, diploma, fellowship, or similar title."
    )
    w.paragraph("Abdul        ______________________________", justify=False, before=22)

    w.new_page()
    w.center("DECLARATION", 16, True, before=6, after=14)
    w.paragraph(
        "I declare that this report, \"AICC: An AI Campus Companion for Academic Assistance and Campus Navigation,\" describes the final-year project presented to the Department of Computer Science, Lahore Garrison University. The analysis, the design, and the system described here were done for this degree. The same project has not been submitted to any other college or university."
    )
    w.paragraph(
        "Handbook answers used by the assistant come from the question-and-answer file shipped with the data service. Personal figures such as CGPA, attendance, and document status are read from the stored student record. Where a live office notice disagrees with a handbook line, the office notice remains the one to follow."
    )
    w.paragraph("**Group Members**", justify=False, before=14, after=6)
    w.paragraph("Abdul        ______________________________", justify=False, after=8)
    w.paragraph("**Supervisor**", justify=False, before=8, after=6)
    w.paragraph("________________        ________________", justify=False, after=8)
    w.paragraph("Date        ________________", justify=False)

    w.new_page()
    w.center("DEDICATION", 16, True, before=6, after=14)
    w.paragraph(
        "I dedicate this work to my parents and teachers. They made room for the late nights, and they are the reason the work was finished. I also kept thinking of the student who loses a class period looking for a room, a teacher, or a document that should have taken one question."
    )

    w.new_page()
    w.center("ACKNOWLEDGEMENTS", 16, True, before=6, after=14)
    w.paragraph(
        "First of all I thank Allah Almighty for the health and the time to finish this project. I thank my supervisor for checking the scope when the design was still messy, and for insisting that the assistant answer from stored rules rather than from a sentence it made up. I thank the Department of Computer Science at Lahore Garrison University."
    )
    w.paragraph(
        "The phone app is built with Flutter. The data service is built with FastAPI. Accounts, chat, teachers, and maps are kept in Cloud Firestore, and a second Firestore project holds the academic records the home screen reads. Classmates who tried questions in English and in Roman Urdu told me when a place name did not match. Any route or handbook line that is still wrong is my responsibility."
    )

    headings = [h for h in catalog.headings if h[0] <= 2]
    w.new_page()
    w.center("Table of Contents", 16, True, before=2, after=10)
    started_second = False
    for level, title, page_no, body_index in headings:
        if not _entry(w, title, page_no, level, body_index, upper=(level == 1)):
            if started_second:
                break
            w.new_page()
            w.center("Table of Contents", 16, True, before=2, after=10)
            started_second = True
            _entry(w, title, page_no, level, body_index, upper=(level == 1))

    _list_page(w, "List of Tables", catalog.tables, "Table")
    _list_page(w, "List of Figures", catalog.figures, "Figure")

    w.new_page()
    w.center("List of Abbreviations", 16, True, before=4, after=12)
    abbrev = [
        ("A*", "A-star shortest-path search"),
        ("AICC", "AI Campus Companion"),
        ("API", "Application Programming Interface"),
        ("CGPA", "Cumulative Grade Point Average"),
        ("DFD", "Data Flow Diagram"),
        ("ERD", "Entity Relationship Diagram"),
        ("FCM", "Firebase Cloud Messaging"),
        ("HTTP", "Hypertext Transfer Protocol"),
        ("JSON", "JavaScript Object Notation"),
        ("LGU", "Lahore Garrison University"),
        ("REST", "Representational State Transfer"),
        ("SRS", "Software Requirements Specification"),
        ("TTS", "Text to speech"),
        ("UI", "User interface"),
    ]
    for short, full in abbrev:
        w.paragraph(f"**{short}:** {full}", justify=False, before=1, after=1)

    w.new_page()
    w.center("ABSTRACT", 16, True, before=4, after=12)
    w.paragraph(
        "AICC, the AI Campus Companion, is a campus system for students at Lahore Garrison University. It answers the question a student asks between classes: what is my attendance, where is this teacher, or which way to the library. The student carries a Flutter phone app. A FastAPI data service supplies the records. Administrators work in a small web portal and on a set of phone screens. Two Cloud Firestore databases hold the data. One stores the academic record. The other stores the account, the chat, and the floor drawing."
    )
    w.paragraph(
        "The student signs in with a registration number. The home screen then shows the name, the programme, the semester, the section, and the CGPA, together with attendance taken from the courses of the current semester. UniBot, the assistant, answers in three ways. A personal fact, such as attendance, a mark, or a fee, is read from the stored record. A campus rule is taken from a handbook of 100 questions, each stored in English, Urdu, and Roman Urdu. The student can type the question or speak it. A place question returns the matching place card. The floor navigator draws a shortest path on that floor and can read the turns aloud. A teacher directory and a notice list cover the rest of the ordinary day."
    )
    w.paragraph(
        "Administrators keep students, teachers, notices, and the floor drawing. The phone admin and the web portal read the same academic records, so a saved change is what the student sees next. A mark, a fee, or a room is given only when it is stored. When a rule is not in the handbook, UniBot says so and names the office to ask."
    )
    return w
