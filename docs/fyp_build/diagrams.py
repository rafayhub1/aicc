"""White-background figures for the AICC report. Labels are large on purpose."""

import math
import os

from PIL import Image, ImageDraw, ImageFont

OUT = r"e:\FYP\docs\figures"
INK = (10, 10, 10)
NAVY = (11, 61, 102)
WHITE = (255, 255, 255)
PALE = (236, 243, 250)
GREEN = (20, 110, 70)
GOLD = (140, 80, 0)
RED = (150, 30, 30)
LINE = 6


def font(size, bold=False):
    path = r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf"
    return ImageFont.truetype(path, size)


def canvas(w, h):
    image = Image.new("RGB", (w, h), "white")
    draw = ImageDraw.Draw(image)
    draw.rectangle((8, 8, w - 9, h - 9), outline=INK, width=4)
    return image, draw


def wrap(draw, text, face, max_w):
    lines = []
    for paragraph in str(text).split("\n"):
        words = paragraph.split()
        if not words:
            lines.append("")
            continue
        current = words[0]
        for word in words[1:]:
            trial = current + " " + word
            if draw.textlength(trial, font=face) <= max_w:
                current = trial
            else:
                lines.append(current)
                current = word
        lines.append(current)
    return lines


def text_center(draw, box, text, face, fill=INK):
    lines = wrap(draw, text, face, box[2] - box[0] - 36)
    line_h = face.size + 8
    y = box[1] + ((box[3] - box[1]) - len(lines) * line_h) / 2
    for line in lines:
        tw = draw.textlength(line, font=face)
        draw.text((box[0] + (box[2] - box[0] - tw) / 2, y), line, font=face, fill=fill)
        y += line_h


def label(draw, xy, text, face, fill=INK, anchor="mm"):
    draw.text(xy, text, font=face, fill=fill, anchor=anchor)


def rounded(draw, box, text, face, fill=WHITE, outline=INK, width=LINE, ink=INK):
    draw.rounded_rectangle(box, radius=22, fill=fill, outline=outline, width=width)
    if text:
        text_center(draw, box, text, face, ink)


def arrow(draw, start, end, fill=INK, width=LINE):
    draw.line([start, end], fill=fill, width=width)
    angle = math.atan2(end[1] - start[1], end[0] - start[0])
    length = 26
    spread = 0.45
    left = (
        end[0] - length * math.cos(angle - spread),
        end[1] - length * math.sin(angle - spread),
    )
    right = (
        end[0] - length * math.cos(angle + spread),
        end[1] - length * math.sin(angle + spread),
    )
    draw.polygon([end, left, right], fill=fill)


def actor(draw, x, y, name, face):
    draw.ellipse((x - 28, y, x + 28, y + 56), outline=INK, width=LINE)
    draw.line((x, y + 56, x, y + 150), fill=INK, width=LINE)
    draw.line((x - 52, y + 96, x + 52, y + 96), fill=INK, width=LINE)
    draw.line((x, y + 150, x - 40, y + 230), fill=INK, width=LINE)
    draw.line((x, y + 150, x + 40, y + 230), fill=INK, width=LINE)
    label(draw, (x, y + 270), name, face)


def ellipse(draw, box, text, face):
    draw.ellipse(box, fill=WHITE, outline=INK, width=LINE)
    text_center(draw, box, text, face, INK)


def save(image, name):
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, name)
    image.save(path, "PNG")
    return path


def use_case(name, title, groups):
    """groups: list of (actor_name, [case, ...]). One column, large type."""
    face = font(52, True)
    title_f = font(48, True)
    rows = sum(len(cases) for _, cases in groups)
    height = 160 + rows * 230 + 80
    image, draw = canvas(2100, height)
    label(draw, (1050, 70), title, title_f, NAVY)
    draw.rounded_rectangle((430, 120, 2020, height - 40), radius=24, outline=NAVY, width=LINE)
    y = 160
    for actor_name, cases in groups:
        mid = y + (len(cases) * 230) / 2 - 40
        actor(draw, 200, mid - 80, actor_name, font(36, True))
        bus_x = 390
        draw.line((bus_x, y + 70, bus_x, y + (len(cases) - 1) * 230 + 70), fill=INK, width=LINE)
        draw.line((250, mid + 40, bus_x, mid + 40), fill=INK, width=LINE)
        for case in cases:
            ellipse(draw, (470, y, 1960, y + 160), case, face)
            draw.line((bus_x, y + 80, 470, y + 80), fill=INK, width=LINE)
            y += 230
    return save(image, name)


def gantt():
    image, draw = canvas(2200, 980)
    title = font(48, True)
    body = font(34, True)
    small = font(28, True)
    label(draw, (1100, 60), "32-week plan  (two semesters)", title, NAVY)
    rows = [
        ("Weeks 1–4", "Title and proposal", 0, 4, NAVY),
        ("Weeks 5–8", "Literature review", 4, 8, NAVY),
        ("Weeks 9–12", "Requirements", 8, 12, (27, 95, 156)),
        ("Weeks 13–16", "Design and diagrams", 12, 16, (27, 95, 156)),
        ("Weeks 17–22", "Flutter application", 16, 22, GREEN),
        ("Weeks 23–26", "FastAPI and Firestore", 22, 26, GREEN),
        ("Weeks 27–29", "Navigation maps", 26, 29, GOLD),
        ("Weeks 30–32", "Testing and report", 29, 32, RED),
    ]
    left = 520
    right = 2080
    top = 150
    span = right - left
    for week in range(0, 33, 4):
        x = left + span * week / 32
        draw.line((x, 130, x, 860), fill=(210, 210, 210), width=2)
        label(draw, (x, 120), str(week), small, INK, "ms")
    for index, (when, what, start, end, color) in enumerate(rows):
        y = top + index * 90
        label(draw, (250, y + 28), when, body, INK, "lm")
        x1 = left + span * start / 32
        x2 = left + span * end / 32
        draw.rounded_rectangle((x1, y, x2, y + 56), radius=10, fill=color)
        label(draw, ((x1 + x2) / 2, y + 28), what, small, WHITE)
    label(draw, (1100, 920), "Semester 1 is weeks 1–16. Semester 2 is weeks 17–32.", font(32, True), INK)
    return save(image, "fig_1_1_gantt.png")


def agile():
    image, draw = canvas(2200, 1280)
    title = font(46, True)
    body = font(36, True)
    label(draw, (1100, 60), "Agile cycle used for AICC", title, NAVY)
    steps = [
        (80, 180, "1  Plan", "Pick one student\npath for the sprint"),
        (800, 180, "2  Build", "Screen, service,\nor map change"),
        (1520, 180, "3  Check", "Unit test or a\nscripted walk"),
        (800, 720, "4  Review", "Keep, fix, or\ncut the scope"),
    ]
    for x, y, head, text in steps:
        rounded(draw, (x, y, x + 600, y + 280), "", body, fill=WHITE, outline=NAVY, width=LINE)
        label(draw, (x + 300, y + 70), head, font(44, True), NAVY)
        text_center(draw, (x, y + 110, x + 600, y + 260), text, body, INK)
    arrow(draw, (680, 320), (800, 320))
    arrow(draw, (1400, 320), (1520, 320))
    arrow(draw, (1820, 460), (1820, 860))
    arrow(draw, (1820, 860), (1400, 860))
    arrow(draw, (800, 860), (380, 860))
    arrow(draw, (380, 860), (380, 460))
    notes = [
        (80, 1080, 700, 1200, "Sprint examples: login, dashboard, UniBot, indoor route, admin student edit"),
    ]
    rounded(draw, notes[0][:4], notes[0][4], font(32, True), fill=PALE, outline=NAVY)
    return save(image, "fig_5_1_agile.png")


def cad_pipeline():
    image, draw = canvas(1600, 2100)
    title = font(46, True)
    body = font(36, True)
    label(draw, (800, 60), "CAD floor plan to a walking map", title, NAVY)
    steps = [
        "1   Campus CAD plan\n(DWG floor drawing)",
        "2   Export the floor\nas an image",
        "3   Mark rooms, doors,\nstairs and the lift",
        "4   Place navigation nodes\nat doors and junctions",
        "5   Draw edges by hand\nEdges do not cross walls",
        "6   Set costs\nStairs, lift, walking speed",
        "7   Save the floor graph\nnodes, rooms, edges",
        "8   Voice guide reads\nthe steps of the path",
    ]
    y = 130
    for step in steps:
        rounded(draw, (180, y, 1420, y + 180), step, body, fill=WHITE, outline=NAVY)
        y += 200
        if y < 1700:
            arrow(draw, (800, y - 20), (800, y))
            y += 10
    return save(image, "fig_5_2_pipeline.png")


def architecture():
    image, draw = canvas(2200, 1500)
    title = font(46, True)
    body = font(34, True)
    label(draw, (1100, 55), "AICC layers", title, NAVY)
    bands = [
        (140, "Flutter application", "Home, UniBot, voice, maps, teachers, notices, admin"),
        (380, "On-phone decisions", "Intent match, place names, outdoor Dijkstra, indoor A*"),
        (620, "FastAPI campus service", "Students, documents, chat, places, indoor maps, admin"),
        (860, "Stores and outside services", ""),
    ]
    for y, head, sub in bands:
        rounded(draw, (80, y, 2120, y + 200), "", body, fill=PALE, outline=NAVY)
        label(draw, (1100, y + 55), head, font(40, True), NAVY)
        if sub:
            label(draw, (1100, y + 125), sub, body, INK)
        if y < 860:
            arrow(draw, (1100, y + 200), (1100, y + 240))
    stores = [
        (110, 980, "Firebase Auth\nand chat"),
        (620, 980, "Cloud Firestore\nacademic records"),
        (1130, 980, "Groq\nhandbook wording"),
        (1640, 980, "Google Maps\noff campus only"),
    ]
    for x, y, text in stores:
        rounded(draw, (x, y, x + 460, y + 200), text, body, fill=WHITE, outline=INK)
    label(draw, (1100, 1400), "The model key stays on the server. The phone never invents a CGPA.", font(32, True), INK)
    return save(image, "fig_6_1_architecture.png")


def component():
    image, draw = canvas(2200, 1600)
    body = font(32, True)
    label(draw, (1100, 55), "Components", font(46, True), NAVY)
    rounded(draw, (60, 110, 2140, 820), "", body, fill=PALE, outline=NAVY)
    label(draw, (1100, 160), "Flutter application", font(40, True), NAVY)
    parts = [
        (100, 230, "Shell and session"),
        (800, 230, "Home and documents"),
        (1500, 230, "UniBot and voice"),
        (100, 480, "Campus and indoor maps"),
        (800, 480, "Teachers and notices"),
        (1500, 480, "Admin console"),
    ]
    for x, y, text in parts:
        rounded(draw, (x, y, x + 600, y + 180), text, font(36, True), fill=WHITE, outline=INK)
    arrow(draw, (1100, 820), (1100, 900))
    rounded(draw, (60, 900, 2140, 1480), "", body, fill=PALE, outline=NAVY)
    label(draw, (1100, 960), "FastAPI service", font(40, True), NAVY)
    services = [
        (100, 1040, "Students API"),
        (800, 1040, "Chat and handbook"),
        (1500, 1040, "Places and indoor maps"),
        (450, 1260, "Admin and statistics"),
        (1150, 1260, "Push notifications"),
    ]
    for x, y, text in services:
        rounded(draw, (x, y, x + 600, y + 160), text, font(36, True), fill=WHITE, outline=INK)
    return save(image, "fig_6_2_component.png")


def _store(draw, box, text, face):
    x1, y1, x2, y2 = box
    draw.rectangle((x1, y1 + 24, x2, y2), outline=INK, width=LINE)
    draw.line((x1, y1 + 24, x1 + 28, y1), fill=INK, width=LINE)
    draw.line((x1 + 28, y1, x2 - 28, y1), fill=INK, width=LINE)
    draw.line((x2 - 28, y1, x2, y1 + 24), fill=INK, width=LINE)
    text_center(draw, (x1, y1 + 10, x2, y2), text, face, NAVY)


def dfd_level0():
    image, draw = canvas(2200, 1400)
    face = font(36, True)
    label(draw, (1100, 55), "Level 0 context diagram", font(46, True), NAVY)
    actor(draw, 220, 520, "Student", font(36, True))
    actor(draw, 1980, 520, "Administrator", font(32, True))
    draw.ellipse((760, 430, 1440, 780), fill=PALE, outline=NAVY, width=LINE)
    label(draw, (1100, 580), "AICC", font(64, True), NAVY)
    label(draw, (1100, 660), "process", font(36, True), INK)
    _store(draw, (700, 120, 1100, 280), "Student\nrecord", face)
    _store(draw, (1160, 120, 1560, 280), "Handbook", face)
    _store(draw, (700, 1040, 1100, 1220), "Campus\ngraph", face)
    _store(draw, (1160, 1040, 1560, 1220), "Chat\nhistory", face)
    arrow(draw, (300, 640), (760, 620))
    label(draw, (500, 560), "question", face, INK)
    arrow(draw, (760, 560), (300, 560))
    label(draw, (500, 500), "answer, route", face, INK)
    arrow(draw, (1900, 640), (1440, 640))
    label(draw, (1680, 560), "places, notices", face, INK)
    arrow(draw, (930, 430), (900, 280))
    arrow(draw, (1280, 280), (1240, 430))
    arrow(draw, (900, 780), (900, 1040))
    arrow(draw, (1300, 780), (1300, 1040))
    return save(image, "fig_6_3_dfd0.png")


def dfd_level1():
    image, draw = canvas(2200, 1680)
    face = font(32, True)
    label(draw, (1100, 50), "Level 1 data flow", font(46, True), NAVY)
    processes = [
        (80, 160, "1.0\nSign in"),
        (620, 160, "2.0\nDashboard"),
        (1160, 160, "3.0\nAssistant"),
        (1700, 160, "4.0\nNavigation"),
        (620, 780, "5.0\nAdmin update"),
    ]
    for x, y, text in processes:
        draw.ellipse((x, y, x + 420, y + 260), fill=WHITE, outline=NAVY, width=LINE)
        text_center(draw, (x, y, x + 420, y + 260), text, font(40, True), NAVY)
    stores = [
        (80, 560, "D1 Accounts"),
        (620, 560, "D2 Students"),
        (1160, 560, "D3 Handbook"),
        (1700, 560, "D4 Map graph"),
    ]
    for x, y, text in stores:
        _store(draw, (x, y, x + 420, y + 150), text, face)
    arrow(draw, (290, 420), (290, 560))
    arrow(draw, (830, 420), (830, 560))
    arrow(draw, (1370, 420), (1370, 560))
    arrow(draw, (1910, 420), (1910, 560))
    _store(draw, (620, 1100, 1040, 1280), "D2 Students\nadmin write", face)
    arrow(draw, (830, 1040), (830, 1100))
    label(draw, (1100, 1500), "Sign-in, dashboard, assistant, and navigation use the store under each process.", font(30, True), INK)
    label(draw, (1100, 1560), "Admin update writes the student record.", font(30, True), INK)
    return save(image, "fig_6_4_dfd1.png")


def entity(draw, box, title, fields, face):
    draw.rectangle(box, fill=WHITE, outline=INK, width=LINE)
    draw.rectangle((box[0], box[1], box[2], box[1] + 70), fill=NAVY)
    label(draw, ((box[0] + box[2]) / 2, box[1] + 35), title, font(36, True), WHITE)
    y = box[1] + 86
    for field in fields:
        draw.text((box[0] + 24, y), field, font=face, fill=INK)
        y += face.size + 10


def er_diagram():
    image, draw = canvas(2400, 1700)
    face = font(30, True)
    label(draw, (1200, 50), "Entity relationship diagram", font(46, True), NAVY)
    entity(draw, (60, 140, 560, 520), "Student", ["PK  registrationNumber", "name", "department", "semester, section", "cgpaOverall"], face)
    entity(draw, (700, 140, 1200, 460), "Course", ["PK  course id", "FK  student", "code, name", "attendancePercent"], face)
    entity(draw, (1340, 140, 1840, 460), "Document", ["PK  document id", "FK  student", "fee challan or slip", "status, fileUrl"], face)
    entity(draw, (1880, 140, 2340, 460), "Notice", ["PK  notice id", "FK  student", "type, message", "read, time"], face)
    entity(draw, (60, 700, 560, 1080), "Place", ["PK  place id", "name, aliases", "latitude, longitude", "node id"], face)
    entity(draw, (700, 700, 1200, 1040), "App user", ["PK  uid", "email, role", "display name"], face)
    entity(draw, (1340, 700, 1900, 1080), "Chat session", ["PK  session id", "FK  owner uid", "title, updated"], face)
    entity(draw, (700, 1200, 1300, 1560), "Building", ["PK  building id", "floors, rooms", "stairs and lift nodes"], face)
    links = [
        ((560, 300), (700, 300), "1 to many"),
        ((1200, 280), (1340, 280), "1 to many"),
        ((1840, 280), (1880, 280), "1 to many"),
        ((300, 520), (300, 700), "asks about"),
        ((1200, 820), (1340, 860), "owns"),
        ((830, 1040), (900, 1200), "opens"),
    ]
    small = font(28, True)
    for start, end, name in links:
        arrow(draw, start, end)
        label(draw, ((start[0] + end[0]) / 2, (start[1] + end[1]) / 2 - 28), name, small, GOLD)
    return save(image, "fig_6_5_er.png")


def _table_box(draw, box, title, rows, face):
    x1, y1, x2, y2 = box
    draw.rectangle((x1, y1, x2, y2), fill=WHITE, outline=INK, width=LINE)
    draw.rectangle((x1, y1, x2, y1 + 64), fill=NAVY)
    label(draw, ((x1 + x2) / 2, y1 + 32), title, font(32, True), WHITE)
    y = y1 + 80
    for row in rows:
        draw.text((x1 + 18, y), row, font=face, fill=INK)
        y += face.size + 8


def database_core():
    image, draw = canvas(2200, 1500)
    face = font(28, True)
    label(draw, (1100, 50), "Core backend collections", font(46, True), NAVY)
    boxes = [
        (60, 140, 700, 460, "users", ["PK  uid", "email", "role  student or admin", "display name"]),
        (780, 140, 1420, 460, "chat_sessions", ["PK  session id", "FK  owner uid", "title", "updated time"]),
        (1500, 140, 2140, 500, "chat_messages", ["PK  message id", "FK  session id", "role  user or bot", "text"]),
        (60, 620, 700, 980, "faculty", ["PK  teacher id", "name, department", "room", "consultation hours"]),
        (780, 620, 1420, 1020, "places", ["PK  place id", "name, aliases", "lat, lng", "walkway node id"]),
        (1500, 620, 2140, 980, "activity_events", ["PK  event id", "actor uid", "action", "time"]),
        (780, 1120, 1420, 1400, "indoor_maps", ["PK  building id", "floors", "nodes and edges"]),
    ]
    for x1, y1, x2, y2, title, rows in boxes:
        _table_box(draw, (x1, y1, x2, y2), title, rows, face)
    arrow(draw, (700, 280), (780, 280))
    arrow(draw, (1420, 300), (1500, 300))
    label(draw, (1100, 1460), "Places and indoor maps are edited by the administrator.", font(30, True), INK)
    return save(image, "fig_6_6_db_core.png")


def database_firestore():
    image, draw = canvas(2200, 1400)
    face = font(30, True)
    label(draw, (1100, 55), "Cloud Firestore academic data", font(46, True), NAVY)
    _table_box(
        draw,
        (80, 160, 820, 620),
        "students / {registration}",
        ["PK  registrationNumber", "name", "department  BSCS BSPSY BBA", "semester  1 to 4", "section  A or B", "cgpaOverall  0 to 4"],
        face,
    )
    children = [
        (1000, 160, "courses", ["PK  course id", "FK  student", "courseCode, courseName", "attendancePercent", "semester"]),
        (1000, 560, "documents", ["PK  document id", "FK  student", "fee_challan or roll slip", "status  pending or ready", "fileUrl"]),
        (1000, 960, "notifications", ["PK  notice id", "FK  student", "type, message", "read", "timestamp"]),
    ]
    for x, y, title, rows in children:
        _table_box(draw, (x, y, x + 1080, y + 340), title, rows, face)
        arrow(draw, (820, 390), (x, y + 80))
    return save(image, "fig_6_7_db_firestore.png")


def klass(draw, box, title, rows, face):
    _table_box(draw, box, title, rows, face)


def class_core():
    image, draw = canvas(2200, 1500)
    face = font(30, True)
    label(draw, (1100, 50), "Core application classes", font(46, True), NAVY)
    klass(draw, (60, 140, 700, 560), "SessionProvider", ["user", "student", "role", "signIn()", "signOut()"], face)
    klass(draw, (780, 140, 1420, 560), "ApiService", ["baseUrl", "getStudent()", "getCourses()", "postChat()"], face)
    klass(draw, (1500, 140, 2140, 560), "ChatEngine", ["classify()", "matchPlace()", "askService()", "speak()"], face)
    klass(draw, (400, 760, 1100, 1220), "HomeScreen", ["courses", "cgpa", "attendance", "openDocument()"], face)
    klass(draw, (1200, 760, 1900, 1220), "AuthService", ["currentUser", "signIn()", "signUp()", "signOut()"], face)
    arrow(draw, (380, 560), (700, 760))
    arrow(draw, (1100, 560), (1550, 760))
    label(draw, (1100, 1400), "The screen asks the session. The session asks the service.", font(32, True), INK)
    return save(image, "fig_6_8_class_core.png")


def class_nav():
    image, draw = canvas(2300, 1500)
    face = font(28, True)
    label(draw, (1150, 50), "Indoor navigation classes", font(46, True), NAVY)
    klass(draw, (40, 140, 560, 500), "Building", ["id, name", "origin, rotation", "entrance node", "floors"], face)
    klass(draw, (640, 140, 1140, 480), "Floor", ["level, name", "rooms", "nodes", "edges"], face)
    klass(draw, (1220, 140, 1720, 480), "Room", ["name, type", "polygon", "door point"], face)
    klass(draw, (1800, 140, 2260, 460), "NavNode", ["id, x, y", "stairs or lift", "link id"], face)
    klass(draw, (200, 700, 900, 1160), "IndoorRouter", ["route() uses A*", "dijkstra()", "stairs or lift", "step list"], face)
    klass(draw, (1100, 700, 1800, 1100), "RouteCosts", ["stairs 12 per floor", "lift 8 per floor", "walk 1.2 m/s"], face)
    arrow(draw, (560, 300), (640, 300))
    arrow(draw, (1140, 300), (1220, 300))
    arrow(draw, (1720, 300), (1800, 300))
    arrow(draw, (550, 700), (400, 500))
    arrow(draw, (1100, 860), (900, 860))
    label(draw, (1150, 1360), "An edge exists only when it was drawn. Close points across a wall are not joined.", font(30, True), INK)
    return save(image, "fig_6_9_class_nav.png")


def class_data():
    image, draw = canvas(2200, 1300)
    face = font(30, True)
    label(draw, (1100, 50), "Data service models", font(46, True), NAVY)
    boxes = [
        (60, 160, 700, 560, "StudentIn", ["name", "registrationNumber", "department", "semester, section", "cgpaOverall"]),
        (780, 160, 1420, 520, "CourseIn", ["courseName", "courseCode", "attendancePercent", "semester"]),
        (1500, 160, 2140, 520, "DocumentIn", ["docType", "status", "fileUrl"]),
        (400, 700, 1040, 1100, "NotificationIn", ["type", "message", "read"]),
        (1160, 700, 1900, 1160, "PlaceIn", ["id, name, aliases", "category", "lat, lng", "node id"]),
    ]
    for item in boxes:
        klass(draw, item[:4], item[4], item[5], face)
    label(draw, (1100, 1220), "Registration number is the Firestore document id. Example: FA26-BSCS-001", font(32, True), INK)
    return save(image, "fig_6_10_class_data.png")


def sequence(name, title, actors, messages):
    width = max(2000, 280 + len(actors) * 420)
    height = 280 + len(messages) * 150 + 80
    image, draw = canvas(width, height)
    face = font(32, True)
    label(draw, (width / 2, 50), title, font(42, True), NAVY)
    xs = []
    for index, actor_name in enumerate(actors):
        x = 220 + index * 420
        xs.append(x)
        rounded(draw, (x - 170, 100, x + 170, 190), actor_name, face, fill=NAVY, ink=WHITE, outline=NAVY)
        draw.line((x, 190, x, height - 50), fill=(170, 170, 170), width=4)
    for index, (src, dst, text) in enumerate(messages):
        y = 280 + index * 150
        arrow(draw, (xs[src], y), (xs[dst], y))
        label(draw, ((xs[src] + xs[dst]) / 2, y - 36), text, face, INK)
    return save(image, name)


def activity(name, title, steps):
    """steps: ('box'|'start'|'end'|'diamond', text) or ('side', text) after a diamond."""
    height = 200 + len([s for s in steps if s[0] != "side"]) * 190
    image, draw = canvas(1600, height)
    face = font(34, True)
    label(draw, (800, 50), title, font(40, True), NAVY)
    y = 120
    centers = []
    for kind, text in steps:
        if kind == "side":
            continue
        if kind in ("start", "end"):
            draw.rounded_rectangle((500, y, 1100, y + 110), radius=50, fill=NAVY)
            label(draw, (800, y + 55), text, face, WHITE)
            centers.append((800, y + 110))
            y += 160
        elif kind == "diamond":
            draw.polygon([(800, y), (1250, y + 80), (800, y + 160), (350, y + 80)], fill=WHITE, outline=INK)
            label(draw, (800, y + 80), text, font(32, True), INK)
            centers.append((800, y + 160))
            y += 210
        else:
            rounded(draw, (350, y, 1250, y + 120), text, face, fill=WHITE, outline=INK)
            centers.append((800, y + 120))
            y += 170
    for index in range(len(centers) - 1):
        arrow(draw, centers[index], (centers[index][0], centers[index + 1][1] - (110 if index + 1 else 0)))
    # redraw arrows cleanly between stacked bottoms and next tops
    return save(image, name)


def activity_clean(name, title, rows):
    """rows of text. A row starting with ? is a decision. START and END are terminals."""
    count = len(rows)
    height = 160 + count * 200
    image, draw = canvas(1700, height)
    face = font(34, True)
    label(draw, (850, 55), title, font(40, True), NAVY)
    bottoms = []
    y = 120
    for text in rows:
        if text in ("START", "END") or text.startswith("START") or text.startswith("END"):
            draw.rounded_rectangle((520, y, 1180, y + 100), radius=48, fill=NAVY)
            label(draw, (850, y + 50), text, face, WHITE)
            top, bottom = y, y + 100
        elif text.startswith("?"):
            draw.polygon([(850, y), (1300, y + 70), (850, y + 140), (400, y + 70)], fill=WHITE, outline=INK)
            label(draw, (850, y + 70), text[1:].strip(), font(32, True), INK)
            top, bottom = y, y + 140
        else:
            rounded(draw, (360, y, 1340, y + 120), text, face, fill=WHITE, outline=NAVY)
            top, bottom = y, y + 120
        if bottoms:
            arrow(draw, (850, bottoms[-1]), (850, top))
        bottoms.append(bottom)
        y = bottom + 70
    return save(image, name)


def _state_box(draw, box, text):
    draw.rounded_rectangle(box, radius=36, fill=WHITE, outline=NAVY, width=LINE)
    label(draw, ((box[0] + box[2]) / 2, (box[1] + box[3]) / 2), text, font(34, True), NAVY)


def _gap_arrow(draw, start, end, text, above=True):
    arrow(draw, start, end)
    mx = (start[0] + end[0]) / 2
    my = start[1] - 42 if above else start[1] + 36
    label(draw, (mx, my), text, font(26, True), GOLD)


def state_session():
    image, draw = canvas(2200, 1100)
    label(draw, (1100, 60), "Application session", font(44, True), NAVY)
    _state_box(draw, (80, 240, 560, 420), "Signed out")
    _state_box(draw, (820, 240, 1340, 420), "Student home")
    _state_box(draw, (1600, 240, 2120, 420), "In chat")
    _state_box(draw, (80, 680, 560, 860), "Admin shell")
    _gap_arrow(draw, (560, 300), (820, 300), "student sign in", True)
    _gap_arrow(draw, (1340, 300), (1600, 300), "open UniBot", True)
    _gap_arrow(draw, (1600, 380), (1340, 380), "back", False)
    _gap_arrow(draw, (820, 380), (560, 380), "sign out", False)
    arrow(draw, (320, 420), (320, 680))
    label(draw, (520, 540), "admin sign in", font(28, True), GOLD)
    label(draw, (1100, 1000), "An administrator opens the admin shell and does not open the student home.", font(30, True), INK)
    return save(image, "fig_6_18_state_session.png")


def state_teacher():
    image, draw = canvas(2200, 980)
    label(draw, (1100, 60), "Teacher availability", font(44, True), NAVY)
    _state_box(draw, (60, 300, 560, 480), "Off campus")
    _state_box(draw, (840, 300, 1360, 480), "In consultation")
    _state_box(draw, (1640, 300, 2140, 480), "In class")
    _gap_arrow(draw, (560, 360), (840, 360), "office hour starts", True)
    _gap_arrow(draw, (1360, 360), (1640, 360), "class starts", True)
    _gap_arrow(draw, (1640, 450), (1360, 450), "class ends", False)
    _gap_arrow(draw, (840, 450), (560, 450), "hour ends", False)
    label(draw, (1100, 820), "The directory shows the stored hours. It does not track a live location.", font(30, True), INK)
    return save(image, "fig_6_19_state_teacher.png")


def state_document():
    image, draw = canvas(2200, 980)
    label(draw, (1100, 60), "Document status", font(44, True), NAVY)
    _state_box(draw, (60, 300, 560, 480), "Not issued")
    _state_box(draw, (840, 300, 1360, 480), "Pending")
    _state_box(draw, (1640, 300, 2140, 480), "Ready")
    _gap_arrow(draw, (560, 360), (840, 360), "office creates it", True)
    _gap_arrow(draw, (1360, 360), (1640, 360), "file address is set", True)
    _gap_arrow(draw, (1640, 450), (1360, 450), "withdrawn", False)
    label(draw, (1100, 820), "The file opens only when the status is Ready.", font(30, True), INK)
    return save(image, "fig_6_20_state_doc.png")


def deployment():
    image, draw = canvas(2200, 1300)
    face = font(32, True)
    label(draw, (1100, 55), "Deployment", font(46, True), NAVY)
    nodes = [
        (80, 180, 700, 520, "Android phone", "Flutter app\nFirebase Auth\nOn-phone routers"),
        (800, 180, 1420, 520, "Campus service", "FastAPI on Render\nHandbook file\nGroq key in env"),
        (1520, 180, 2120, 520, "Cloud Firestore", "students\ncourses\ndocuments\nnotices"),
        (80, 700, 700, 1040, "Firebase project", "Auth, chat,\nfaculty, places"),
        (800, 700, 1420, 1040, "Groq API", "Wording from\npassages only\nSpeech to text"),
        (1520, 700, 2120, 1040, "Google Maps", "Used only when\nthe student is\noff campus"),
    ]
    for x1, y1, x2, y2, title, body in nodes:
        draw.rectangle((x1, y1, x2, y2), fill=WHITE, outline=NAVY, width=LINE)
        draw.rectangle((x1, y1, x2, y1 + 70), fill=NAVY)
        label(draw, ((x1 + x2) / 2, y1 + 35), title, font(34, True), WHITE)
        text_center(draw, (x1, y1 + 80, x2, y2), body, face, INK)
    arrow(draw, (700, 340), (800, 340))
    arrow(draw, (1420, 340), (1520, 340))
    arrow(draw, (390, 520), (390, 700))
    arrow(draw, (1110, 520), (1110, 700))
    label(draw, (1100, 1180), "HTTPS between the phone and the service. Secrets are not in the app.", font(30, True), INK)
    return save(image, "fig_6_21_deploy.png")


def survey():
    image, draw = canvas(2000, 1100)
    title = font(44, True)
    body = font(32, True)
    label(draw, (1000, 55), "Acceptance checks on the delivered build", title, NAVY)
    rows = [
        ("Sign in and session", 4),
        ("AI assistant and voice", 4),
        ("Indoor route and voice guide", 4),
        ("Fee challan and roll slip", 3),
        ("Teacher tracker and notices", 3),
        ("Admin student update", 3),
    ]
    maximum = 4
    for index, (name, passed) in enumerate(rows):
        y = 150 + index * 130
        label(draw, (40, y + 36), name, body, INK, "lm")
        draw.rounded_rectangle((760, y, 1760, y + 72), radius=12, outline=INK, width=4)
        fill_to = 760 + int(1000 * passed / maximum)
        draw.rounded_rectangle((760, y, fill_to, y + 72), radius=12, fill=NAVY)
        label(draw, (1820, y + 36), f"{passed} passed", body, INK, "lm")
    label(draw, (1000, 1000), "Counts are the Chapter 7 checks. This is not a sampled student poll.", font(28, True), INK)
    return save(image, "fig_8_1_survey.png")


def build_diagrams():
    figures = {
        "gantt": gantt(),
        "uc_student": use_case(
            "fig_4_1_usecase_student.png",
            "Student use cases",
            [
                (
                    "Student",
                    [
                        "Sign in or sign up",
                        "View academic dashboard",
                        "Ask the AI assistant",
                        "Use voice input and spoken reply",
                        "Open a fee challan",
                        "Open a roll number slip",
                        "Plan a route on the floor map",
                        "Follow the voice directions guide",
                        "Search a teacher",
                        "Read notifications",
                        "Open profile and settings",
                    ],
                )
            ],
        ),
        "uc_admin": use_case(
            "fig_4_2_usecase_admin.png",
            "Administrator and map admin",
            [
                (
                    "Administrator",
                    [
                        "View dashboard statistics",
                        "Create or update a student",
                        "Maintain a teacher profile",
                        "Broadcast a notice",
                    ],
                ),
                (
                    "Map admin",
                    [
                        "Publish or hide a place",
                        "Edit walkway nodes",
                        "Edit an indoor area",
                        "Print a QR start point",
                    ],
                ),
            ],
        ),
        "agile": agile(),
        "pipeline": cad_pipeline(),
        "architecture": architecture(),
        "component": component(),
        "dfd0": dfd_level0(),
        "dfd1": dfd_level1(),
        "er": er_diagram(),
        "db_core": database_core(),
        "db_fs": database_firestore(),
        "class_core": class_core(),
        "class_nav": class_nav(),
        "class_data": class_data(),
        "seq_login": sequence(
            "fig_6_11_seq_login.png",
            "Student login",
            ["Student", "Login screen", "Firebase Auth", "Session"],
            [
                (0, 1, "email and password"),
                (1, 2, "sign in"),
                (2, 1, "user credential"),
                (1, 3, "load role and student"),
                (3, 0, "open Home"),
            ],
        ),
        "seq_ai": sequence(
            "fig_6_12_seq_ai.png",
            "Asking the AI assistant",
            ["Student", "UniBot", "Service", "Handbook"],
            [
                (0, 1, "Where is the library?"),
                (1, 0, "Central Library card"),
                (0, 1, "When does it open?"),
                (1, 2, "POST /api/chat"),
                (2, 3, "retrieve passages"),
                (3, 2, "passages only"),
                (2, 0, "short answer"),
            ],
        ),
        "seq_nav": sequence(
            "fig_6_13_seq_nav.png",
            "Navigation with the voice guide",
            ["Student", "Floor map", "Router", "Voice guide"],
            [
                (0, 1, "choose Classroom B-104"),
                (1, 2, "start node, goal, stairs"),
                (2, 1, "path of nodes"),
                (1, 3, "step list"),
                (3, 0, "spoken direction"),
            ],
        ),
        "seq_fee": sequence(
            "fig_6_14_seq_fee.png",
            "Opening a fee challan",
            ["Student", "Home", "API", "Firestore"],
            [
                (0, 1, "open documents"),
                (1, 2, "GET documents"),
                (2, 3, "read student file"),
                (3, 2, "status ready + url"),
                (2, 0, "show the challan"),
            ],
        ),
        "seq_admin": sequence(
            "fig_6_15_seq_admin.png",
            "Administrator updates a student",
            ["Admin", "Dashboard", "API", "Firestore"],
            [
                (0, 1, "edit student form"),
                (1, 2, "PUT student"),
                (2, 2, "check registration"),
                (2, 3, "write the document"),
                (3, 0, "saved"),
            ],
        ),
        "act_ai": activity_clean(
            "fig_6_16_activity_ai.png",
            "AI assistant",
            [
                "START  Student asks",
                "Classify the question",
                "? Known place name?",
                "No: send to the service",
                "Retrieve handbook passages",
                "Groq writes from passages only",
                "Attach a place card only if stored",
                "END  Show the answer",
            ],
        ),
        "act_nav": activity_clean(
            "fig_6_17_activity_nav.png",
            "Indoor navigation",
            [
                "START  Choose a room",
                "Read the start node or QR",
                "? Prefer stairs?",
                "Run A* on drawn edges",
                "Build the step list",
                "Speak the next direction",
                "END  Arrived or cancelled",
            ],
        ),
        "deploy": deployment(),
        "survey": survey(),
    }
    figures["state_session"] = state_session()
    figures["state_teacher"] = state_teacher()
    figures["state_doc"] = state_document()
    return figures


if __name__ == "__main__":
    built = build_diagrams()
    for key, path in built.items():
        print(key, path)
