"""Phone and document figures. White page, large type, navy app chrome."""

import os

from PIL import Image, ImageDraw, ImageFont

OUT = r"e:\FYP\docs\figures"
NAVY = (11, 61, 102)
INK = (26, 35, 48)
MUTED = (90, 102, 116)
GREEN = (30, 130, 80)
WHITE = (255, 255, 255)
BG = (238, 242, 246)
LINE = (210, 218, 226)
RED = (176, 48, 40)


def font(size, bold=False):
    path = r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf"
    return ImageFont.truetype(path, size)


def phone(title="AICC"):
    image = Image.new("RGB", (780, 1500), WHITE)
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((8, 8, 772, 1492), radius=48, outline=(20, 20, 20), width=8)
    draw.rectangle((8, 8, 772, 160), fill=NAVY)
    draw.rounded_rectangle((8, 8, 772, 1492), radius=48, outline=(20, 20, 20), width=8)
    text(draw, (40, 36), "9:41", font(26, True), WHITE)
    text(draw, (390, 100), title, font(36, True), WHITE, "mm")
    return image, draw


def text(draw, xy, value, face, fill=INK, anchor="lt"):
    draw.text(xy, value, font=face, fill=fill, anchor=anchor)


def card(draw, box, radius=18):
    draw.rounded_rectangle(box, radius=radius, fill=WHITE, outline=LINE, width=3)


def save(image, name):
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, name)
    image.save(path, "PNG")
    return path


def compose(name, images, captions):
    gap = 80
    pad = 50
    width = pad * 2 + sum(im.width for im in images) + gap * (len(images) - 1)
    height = pad + images[0].height + 90
    page = Image.new("RGB", (width, height), WHITE)
    draw = ImageDraw.Draw(page)
    draw.rectangle((6, 6, width - 7, height - 7), outline=(10, 10, 10), width=4)
    x = pad
    for image, caption in zip(images, captions):
        page.paste(image, (x, 30))
        text(draw, (x + image.width / 2, height - 40), caption, font(32, True), NAVY, "mm")
        x += image.width + gap
    return save(page, name)


def splash():
    image, draw = phone()
    draw.rectangle((8, 8, 772, 1492), fill=NAVY)
    draw.rounded_rectangle((8, 8, 772, 1492), radius=48, outline=(20, 20, 20), width=8)
    draw.ellipse((270, 520, 510, 760), outline=WHITE, width=8)
    text(draw, (390, 640), "AICC", font(48, True), WHITE, "mm")
    text(draw, (390, 860), "AI Campus Companion", font(36, True), WHITE, "mm")
    text(draw, (390, 940), "Lahore Garrison University", font(28), (220, 230, 240), "mm")
    return image


def login():
    image, draw = phone("Sign in")
    draw.rectangle((20, 170, 760, 1460), fill=BG)
    text(draw, (60, 220), "Sign in", font(52, True), NAVY)
    text(draw, (60, 300), "Use your university account", font(28), MUTED)
    y = 400
    for label, value in (("Email", "abdul@lgu.edu.pk"), ("Password", "••••••••")):
        text(draw, (60, y), label, font(26, True), MUTED)
        card(draw, (60, y + 40, 720, y + 130))
        text(draw, (84, y + 68), value, font(30), INK)
        y += 180
    draw.rounded_rectangle((60, 820, 720, 920), radius=18, fill=NAVY)
    text(draw, (390, 870), "Sign in", font(34, True), WHITE, "mm")
    text(draw, (390, 980), "Create an account", font(28, True), NAVY, "mm")
    return image


def home():
    image, draw = phone("Home")
    draw.rectangle((20, 170, 760, 1460), fill=BG)
    card(draw, (40, 250, 740, 460))
    draw.rounded_rectangle((40, 250, 740, 460), radius=18, fill=NAVY)
    text(draw, (70, 280), "Good morning", font(26), (220, 230, 240))
    text(draw, (70, 330), "Abdul", font(48, True), WHITE)
    text(draw, (70, 400), "FA26-BSCS-001", font(28), (220, 230, 240))
    chips = ["BSCS", "Semester 4", "Section A"]
    x = 40
    for chip in chips:
        card(draw, (x, 490, x + 210, 560))
        text(draw, (x + 105, 525), chip, font(24, True), NAVY, "mm")
        x += 230
    card(draw, (40, 590, 370, 820))
    text(draw, (70, 620), "CGPA", font(26), MUTED)
    text(draw, (70, 680), "3.62", font(64, True), NAVY)
    text(draw, (70, 760), "out of 4.00", font(24), MUTED)
    card(draw, (400, 590, 740, 820))
    text(draw, (430, 620), "Attendance", font(26), MUTED)
    text(draw, (430, 680), "86%", font(64, True), GREEN)
    text(draw, (430, 760), "this semester", font(24), MUTED)
    text(draw, (48, 860), "This semester", font(32, True), NAVY)
    y = 920
    for name, mark in (("CS-401  Final Year Project", "92%"), ("CS-402  Information Security", "81%")):
        card(draw, (40, y, 740, y + 100))
        text(draw, (64, y + 34), name, font(26, True), INK)
        text(draw, (680, y + 34), mark, font(26, True), GREEN)
        y += 120
    text(draw, (48, 1280), "Home    Chat    Notices    Teachers", font(26, True), NAVY)
    return image


def chat():
    image, draw = phone("UniBot")
    draw.rectangle((20, 170, 760, 1460), fill=BG)
    card(draw, (40, 250, 620, 390))
    text(draw, (64, 280), "Where is the library?", font(28, True), INK)
    card(draw, (140, 420, 740, 680))
    text(draw, (164, 450), "Central Library", font(30, True), NAVY)
    text(draw, (164, 510), "Open until 8:00 pm on weekdays.", font(26), INK)
    text(draw, (164, 580), "Show on map", font(26, True), GREEN)
    card(draw, (40, 720, 620, 820))
    text(draw, (64, 755), "What is my attendance?", font(28, True), INK)
    card(draw, (140, 850, 740, 1040))
    text(draw, (164, 880), "Your attendance is 86%", font(28, True), INK)
    text(draw, (164, 940), "Taken from your course record.", font(26), MUTED)
    draw.rounded_rectangle((40, 1280, 620, 1380), radius=18, fill=WHITE, outline=LINE, width=3)
    text(draw, (70, 1312), "Ask a question", font(28), MUTED)
    draw.ellipse((650, 1280, 740, 1370), fill=NAVY)
    text(draw, (695, 1325), "Mic", font(22, True), WHITE, "mm")
    return image


def voice():
    image, draw = phone("Voice")
    draw.rectangle((20, 170, 760, 1460), fill=BG)
    draw.ellipse((240, 480, 540, 780), outline=NAVY, width=10)
    text(draw, (390, 630), "Listening", font(36, True), NAVY, "mm")
    text(draw, (390, 860), "\"Library kahan hai?\"", font(32, True), INK, "mm")
    card(draw, (80, 980, 700, 1180))
    text(draw, (110, 1020), "Spoken reply", font(26), MUTED)
    text(draw, (110, 1080), "Central Library is in Block A.", font(30, True), INK)
    draw.rounded_rectangle((180, 1260, 600, 1360), radius=18, fill=NAVY)
    text(draw, (390, 1310), "Stop speaking", font(30, True), WHITE, "mm")
    return image


def navigate():
    image, draw = phone("Navigate")
    draw.rectangle((20, 170, 760, 1460), fill=BG)
    card(draw, (40, 240, 740, 980))
    draw.rectangle((70, 280, 710, 860), fill=(232, 236, 230), outline=LINE, width=3)
    draw.rectangle((120, 340, 300, 520), outline=NAVY, width=4)
    draw.rectangle((340, 340, 620, 480), outline=NAVY, width=4)
    draw.rectangle((160, 560, 400, 760), outline=NAVY, width=4)
    draw.line((210, 520, 210, 560), fill=GREEN, width=8)
    draw.line((210, 660, 480, 660), fill=GREEN, width=8)
    draw.line((480, 660, 480, 480), fill=GREEN, width=8)
    text(draw, (150, 400), "Lab", font(24, True), NAVY)
    text(draw, (400, 390), "B-104", font(24, True), NAVY)
    text(draw, (200, 640), "Corridor", font(24, True), NAVY)
    text(draw, (70, 900), "Floor 1    Stairs preferred", font(26, True), NAVY)
    card(draw, (40, 1020, 740, 1220))
    text(draw, (70, 1050), "Next direction", font(26), MUTED)
    text(draw, (70, 1110), "Walk straight, then turn right", font(30, True), INK)
    text(draw, (70, 1165), "to Classroom B-104", font(28), INK)
    return image


def teachers():
    image, draw = phone("Teachers")
    draw.rectangle((20, 170, 760, 1460), fill=BG)
    card(draw, (40, 240, 740, 330))
    text(draw, (70, 268), "Search a teacher", font(28), MUTED)
    people = [
        ("Dr. Hamza Qureshi", "Computer Science", "Mon 10:00 – 12:00"),
        ("Ms. Ayesha Khan", "Computer Science", "Tue 1:00 – 3:00"),
        ("Mr. Bilal Ahmed", "Business", "Wed 11:00 – 1:00"),
    ]
    y = 370
    for name, dept, hours in people:
        card(draw, (40, y, 740, y + 200))
        text(draw, (70, y + 24), name, font(32, True), NAVY)
        text(draw, (70, y + 80), dept, font(26), MUTED)
        text(draw, (70, y + 130), hours, font(28, True), GREEN)
        y += 230
    return image


def notices():
    image, draw = phone("Notices")
    draw.rectangle((20, 170, 760, 1460), fill=BG)
    items = [
        ("Fee challan ready", "Fall fee challan can be opened.", "Today"),
        ("Roll slip ready", "Your roll number slip is ready.", "Today"),
        ("Campus notice", "Library closes at 4:00 pm on Friday.", "Yesterday"),
    ]
    y = 250
    for title, body, when in items:
        card(draw, (40, y, 740, y + 240))
        draw.ellipse((70, y + 36, 110, y + 76), fill=NAVY)
        text(draw, (140, y + 30), title, font(30, True), NAVY)
        text(draw, (70, y + 110), body, font(26), INK)
        text(draw, (70, y + 170), when, font(24), MUTED)
        y += 270
    return image


def documents():
    image, draw = phone("Documents")
    draw.rectangle((20, 170, 760, 1460), fill=BG)
    card(draw, (40, 280, 740, 560))
    text(draw, (70, 320), "Fee challan", font(36, True), NAVY)
    text(draw, (70, 390), "Status", font(24), MUTED)
    text(draw, (70, 440), "Ready", font(40, True), GREEN)
    draw.rounded_rectangle((70, 620, 710, 730), radius=16, fill=NAVY)
    text(draw, (390, 675), "Open fee challan", font(30, True), WHITE, "mm")
    card(draw, (40, 800, 740, 1080))
    text(draw, (70, 840), "Roll number slip", font(36, True), NAVY)
    text(draw, (70, 920), "Status", font(24), MUTED)
    text(draw, (70, 970), "Ready", font(40, True), GREEN)
    draw.rounded_rectangle((70, 1140, 710, 1250), radius=16, fill=NAVY)
    text(draw, (390, 1195), "Open roll slip", font(30, True), WHITE, "mm")
    return image


def profile():
    image, draw = phone("Profile")
    draw.rectangle((20, 170, 760, 1460), fill=BG)
    draw.ellipse((290, 250, 490, 450), fill=NAVY)
    text(draw, (390, 350), "A", font(64, True), WHITE, "mm")
    text(draw, (390, 500), "Abdul", font(40, True), NAVY, "mm")
    text(draw, (390, 560), "FA26-BSCS-001", font(28), MUTED, "mm")
    y = 660
    for row in ("Department    BSCS", "Semester    4", "Section    A", "CGPA    3.62"):
        card(draw, (60, y, 720, y + 100))
        text(draw, (90, y + 32), row, font(30, True), INK)
        y += 120
    return image


def settings():
    image, draw = phone("Settings")
    draw.rectangle((20, 170, 760, 1460), fill=BG)
    rows = [
        ("Appearance", "Light"),
        ("Voice replies", "On"),
        ("Language", "English"),
        ("Notifications", "On"),
    ]
    y = 260
    for title, value in rows:
        card(draw, (40, y, 740, y + 140))
        text(draw, (70, y + 30), title, font(32, True), NAVY)
        text(draw, (70, y + 80), value, font(28), MUTED)
        y += 170
    draw.rounded_rectangle((40, 1100, 740, 1210), radius=16, outline=RED, width=4)
    text(draw, (390, 1155), "Sign out", font(32, True), RED, "mm")
    return image


def admin_home():
    image, draw = phone("Admin")
    draw.rectangle((20, 170, 760, 1460), fill=BG)
    stats = [("Students", "72"), ("Teachers", "18"), ("Places", "24"), ("Notices", "6")]
    positions = [(40, 250), (400, 250), (40, 480), (400, 480)]
    for (x, y), (label, value) in zip(positions, stats):
        card(draw, (x, y, x + 330, y + 200))
        text(draw, (x + 24, y + 24), label, font(26), MUTED)
        text(draw, (x + 24, y + 80), value, font(56, True), NAVY)
    text(draw, (48, 740), "Recent activity", font(30, True), NAVY)
    y = 810
    for line in ("Student FA26-BSCS-014 updated", "Notice sent to BSCS Semester 4", "Place library aliases saved"):
        card(draw, (40, y, 740, y + 110))
        text(draw, (70, y + 36), line, font(26, True), INK)
        y += 130
    return image


def admin_students():
    image, draw = phone("Students")
    draw.rectangle((20, 170, 760, 1460), fill=BG)
    card(draw, (40, 240, 740, 330))
    text(draw, (70, 268), "Search registration number", font(26), MUTED)
    rows = [
        ("Abdul", "FA26-BSCS-001", "Sem 4  A"),
        ("Hina Ali", "FA26-BSCS-014", "Sem 4  A"),
        ("Omar Shah", "FA26-BBA-003", "Sem 2  B"),
    ]
    y = 370
    for name, reg, meta in rows:
        card(draw, (40, y, 740, y + 180))
        text(draw, (70, y + 24), name, font(32, True), NAVY)
        text(draw, (70, y + 78), reg, font(26), INK)
        text(draw, (70, y + 122), meta, font(26), MUTED)
        y += 210
    draw.rounded_rectangle((40, 1280, 740, 1380), radius=16, fill=NAVY)
    text(draw, (390, 1330), "Add student", font(30, True), WHITE, "mm")
    return image


def paper(title, lines, accent):
    image = Image.new("RGB", (900, 1200), WHITE)
    draw = ImageDraw.Draw(image)
    draw.rectangle((20, 20, 880, 1180), outline=INK, width=4)
    draw.rectangle((20, 20, 880, 160), fill=NAVY)
    text(draw, (450, 70), "Lahore Garrison University", font(28, True), WHITE, "mm")
    text(draw, (450, 118), title, font(32, True), WHITE, "mm")
    y = 220
    for line in lines:
        text(draw, (60, y), line, font(30, True), INK)
        y += 70
    draw.rectangle((60, 860, 420, 980), outline=accent, width=4)
    text(draw, (240, 920), "READY", font(36, True), accent, "mm")
    return image


def build_screens():
    return {
        "splash_login": compose("fig_6_22_splash_login.png", [splash(), login()], ["Splash", "Login"]),
        "home": compose("fig_6_23_home.png", [home()], ["Home"]),
        "assistant": compose("fig_6_24_assistant.png", [chat(), voice()], ["AI assistant", "Voice"]),
        "navigate": compose("fig_6_25_navigate.png", [navigate()], ["Floor map"]),
        "teachers": compose("fig_6_26_teachers.png", [teachers()], ["Teacher Tracker"]),
        "notices": compose("fig_6_27_notices.png", [notices()], ["Notifications"]),
        "documents": compose("fig_6_28_documents.png", [documents()], ["Documents"]),
        "profile": compose("fig_6_38_profile.png", [profile(), settings()], ["Profile", "Settings"]),
        "admin_dash": compose("fig_6_39_admin.png", [admin_home()], ["Admin overview"]),
        "admin_students": compose("fig_6_40_students.png", [admin_students()], ["Student management"]),
        "papers": compose(
            "fig_6_41_papers.png",
            [
                paper(
                    "FEE CHALLAN",
                    ["Name    Abdul", "Reg    FA26-BSCS-001", "Program    BSCS", "Semester    4", "Fee    Rs 150,000", "Session    Fall"],
                    GREEN,
                ),
                paper(
                    "ROLL NUMBER SLIP",
                    ["Name    Abdul", "Reg    FA26-BSCS-001", "Roll    BSCS-001", "Semester    4", "Section    A", "Seat    Block B"],
                    NAVY,
                ),
            ],
            ["Fee challan", "Roll number slip"],
        ),
    }


if __name__ == "__main__":
    for key, path in build_screens().items():
        print(key, path)
