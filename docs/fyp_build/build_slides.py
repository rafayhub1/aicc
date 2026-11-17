"""Slides whose titles are the report's main headings, using the report's facts."""

import os

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

OUT = r"e:\FYP\docs\AICC_FYP_Presentation.pptx"
FIG = r"e:\FYP\docs\figures"

NAVY = RGBColor(0x0B, 0x3D, 0x66)
INK = RGBColor(0x1A, 0x23, 0x30)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)


def add_text(slide, value, x, y, w, h, size, bold, color, align=PP_ALIGN.LEFT):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    frame = box.text_frame
    frame.word_wrap = True
    frame.auto_size = None
    paragraph = frame.paragraphs[0]
    paragraph.alignment = align
    run = paragraph.add_run()
    run.text = value
    run.font.name = "Calibri"
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    return frame


def bullets(slide, lines, x, y, w, h, size=24):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    frame = box.text_frame
    frame.word_wrap = True
    for index, line in enumerate(lines):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        paragraph.alignment = PP_ALIGN.LEFT
        paragraph.space_after = Pt(10)
        paragraph.level = 0
        run = paragraph.add_run()
        run.text = line
        run.font.name = "Calibri"
        run.font.size = Pt(size)
        run.font.color.rgb = INK
    return frame


def title_slide(prs, heading):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = WHITE
    bar = slide.shapes.add_shape(1, Inches(0), Inches(0), Inches(13.333), Inches(0.18))
    bar.fill.solid()
    bar.fill.fore_color.rgb = NAVY
    bar.line.fill.background()
    add_text(slide, heading, 0.5, 0.35, 12.3, 0.8, 36, True, NAVY)
    return slide


def content(prs, heading, lines, size=24):
    slide = title_slide(prs, heading)
    bullets(slide, lines, 0.6, 1.4, 12.1, 5.6, size)
    return slide


def picture(slide, path, x, y, w):
    if os.path.exists(path):
        slide.shapes.add_picture(path, Inches(x), Inches(y), width=Inches(w))


def build():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    prs.core_properties.author = "Abdul"
    prs.core_properties.title = "AICC: An AI Campus Companion"
    prs.core_properties.subject = "Final year project, Lahore Garrison University"

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = WHITE
    bar = slide.shapes.add_shape(1, Inches(0), Inches(0), Inches(0.28), Inches(7.5))
    bar.fill.solid()
    bar.fill.fore_color.rgb = NAVY
    bar.line.fill.background()
    add_text(slide, "AICC: An AI Campus Companion", 0.7, 1.5, 12, 1.4, 40, True, NAVY)
    add_text(
        slide,
        "Academic Assistance and Campus Navigation",
        0.7,
        2.9,
        12,
        0.6,
        26,
        False,
        INK,
    )
    add_text(
        slide,
        "Department of Computer Science\nLahore Garrison University\n\nSubmitted by  Abdul\nSession 2023-2027",
        0.7,
        3.8,
        10,
        2.2,
        22,
        False,
        INK,
    )

    content(
        prs,
        "Introduction",
        [
            "A campus already publishes rules, rooms, and records. The student in the corridor still has to hunt for them.",
            "AICC is a phone companion for Lahore Garrison University.",
            "A signed-in student sees CGPA, courses, and attendance, asks a question, and follows a walking route inside a prepared building.",
            "An administrator corrects a student, a teacher, a notice, or a place without shipping a new application.",
            "Aim: answer from maintained data, show a stored place when one exists, and route on the university’s own paths.",
            "The model is used only to phrase a retrieved passage. Place lookup and personal records still work when the model is down.",
        ],
        22,
    )

    content(
        prs,
        "Literature Review",
        [
            "Portals store auditable facts. Handbooks store citable rules. A silent list does not answer “where can I eat?”",
            "Retrieval-augmented generation answers from retrieved text instead of the model’s memory (Lewis et al., 2020).",
            "Dijkstra finds a minimum path on a campus graph. A public map knows the city road, not the corridor.",
            "A* searches an indoor floor when the heuristic does not overestimate the remaining cost.",
            "Radio indoor positioning can work, and it needs a survey this project did not have (Zafari, Gkelias, and Leung, 2019).",
            "Gap: a companion that edits like a record and routes only on edges someone drew.",
        ],
        22,
    )

    content(
        prs,
        "Problem Definition",
        [
            "Domain: day-to-day student movement and student information at Lahore Garrison University.",
            "Users: the enrolled student, and the administrator. Teachers appear as directory profiles.",
            "A general chatbot will invent a room or a fee. A public map stops at the road.",
            "Neither can open this student’s challan and then guide the student along a corridor that was actually drawn.",
            "Success here: a place card is a stored place, a personal number matches the student row, and a route is a path on published edges.",
            "A question outside the handbook does not grow a place card. Surveyed GPS error is not claimed.",
        ],
        22,
    )

    content(
        prs,
        "Software Requirement Specification",
        [
            "Student: sign in, dashboard, UniBot with voice, fee challan, roll slip, floor route, voice guide, teacher search, notices, profile.",
            "Administrator: statistics, student edits, teacher profiles, broadcasts.",
            "Map admin: publish a place, edit walkways, edit an indoor area, print a QR start point.",
            "A place question is answered from the place list before any model is called.",
            "A pending document stays a status. The file opens only when it is ready.",
            "The model key stays on the server. A student reads only that student’s record.",
        ],
        22,
    )

    slide = title_slide(prs, "Methodology")
    bullets(
        slide,
        [
            "Short iterations: one student path, then a check, then the next path.",
            "Semester 1: proposal, literature, requirements, design.",
            "Semester 2: Flutter app, FastAPI, Firestore, navigation, testing.",
            "A floor plan becomes a map only through the CAD pipeline: export, mark rooms, place nodes, draw edges by hand, set stair and lift costs, then speak the steps.",
        ],
        0.5,
        1.35,
        6.2,
        5.5,
        20,
    )
    picture(slide, os.path.join(FIG, "fig_5_1_agile.png"), 6.8, 1.45, 6.1)

    content(
        prs,
        "Technology",
        [
            "Mobile application: Flutter and Dart on Android.",
            "Backend: Python, FastAPI, and Pydantic.",
            "Academic store: Cloud Firestore. The document id is the registration number.",
            "Accounts and chat: Firebase Authentication and Cloud Firestore.",
            "Assistant: handbook retrieval, then Groq for wording and speech-to-text.",
            "Indoor route: A* on edges drawn from the CAD floor. Voice: flutter_tts.",
            "Push notices: Firebase Cloud Messaging. Off-campus handoff only: Google Maps.",
        ],
        24,
    )

    slide = title_slide(prs, "Detailed Design and Architecture")
    bullets(
        slide,
        [
            "Phone decides the tap, the place match, and the path.",
            "Service decides which passage is relevant.",
            "Stores decide what is true. The model is not a store.",
        ],
        0.45,
        1.3,
        6.3,
        2.4,
        20,
    )
    picture(slide, os.path.join(FIG, "fig_6_1_architecture.png"), 6.7, 1.35, 6.2)

    content(
        prs,
        "Implementation and Testing",
        [
            "Flutter shell for Home, UniBot, notices, and teachers. The floor map is its own route.",
            "An administrator account opens the admin shell instead of the student shell.",
            "Attendance on Home is the mean of the current course percentages.",
            "Each main use case has a positive check and a negative check.",
            "Examples: a known library name returns the library card; a cricket question is refused.",
            "A registration number whose department code does not match is rejected.",
            "A student cannot publish a place. A ready challan opens. A pending challan does not.",
        ],
        22,
    )

    slide = title_slide(prs, "Results and Discussion")
    bullets(
        slide,
        [
            "The companion answers from records and routes on a drawn floor graph.",
            "Figure 8.1 counts the Chapter 7 acceptance checks. It is not a sampled student poll.",
            "Outdoor coordinates are still a sketch. Say “published path”, not “surveyed distance”.",
        ],
        0.45,
        1.3,
        6.4,
        3.2,
        20,
    )
    picture(slide, os.path.join(FIG, "fig_8_1_survey.png"), 6.6, 1.4, 6.3)

    content(
        prs,
        "Conclusion and Future Work",
        [
            "AICC signs the student in, shows the academic record, answers from places and the handbook, and speaks an indoor direction.",
            "The administrator can change the record the student will read next.",
            "A fluent invention is more damaging on a campus than a short honest answer.",
            "Future work: a measured outdoor graph and a filled GPS-error log.",
            "Future work: the next official floor through the same CAD pipeline.",
            "Future work: a counted student study, an iOS build, and open Urdu speech beyond the prepared phrases.",
        ],
        22,
    )

    prs.save(OUT)
    print(OUT)


if __name__ == "__main__":
    build()
