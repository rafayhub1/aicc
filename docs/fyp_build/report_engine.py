"""Letter-size report engine matching the LGU sample (Times, 1 inch margins)."""

from __future__ import annotations

import math
import os

import pymupdf
from PIL import Image, ImageDraw, ImageFont

TIMES = r"C:\Windows\Fonts\times.ttf"
TIMES_B = r"C:\Windows\Fonts\timesbd.ttf"
TIMES_I = r"C:\Windows\Fonts\timesi.ttf"
TIMES_BI = r"C:\Windows\Fonts\timesbi.ttf"
COURIER = r"C:\Windows\Fonts\cour.ttf"

PAGE_W = 612
PAGE_H = 792
LEFT = 72
RIGHT = 540
WIDTH = RIGHT - LEFT
TOP = 72
BOTTOM = 710

FIG_DIR = r"e:\FYP\docs\figures\white"
os.makedirs(FIG_DIR, exist_ok=True)

F_REG = pymupdf.Font(fontfile=TIMES)
F_BOLD = pymupdf.Font(fontfile=TIMES_B)
F_ITAL = pymupdf.Font(fontfile=TIMES_I)
F_BI = pymupdf.Font(fontfile=TIMES_BI)
F_CODE = pymupdf.Font(fontfile=COURIER)

FONT = {"n": F_REG, "b": F_BOLD, "i": F_ITAL, "bi": F_BI, "c": F_CODE}
FACE = {
    "n": "t",
    "b": "tb",
    "i": "ti",
    "bi": "tbi",
    "c": "tc",
}


def roman(n: int) -> str:
    vals = [
        (10, "x"),
        (9, "ix"),
        (5, "v"),
        (4, "iv"),
        (1, "i"),
    ]
    out = []
    for value, glyph in vals:
        while n >= value:
            out.append(glyph)
            n -= value
    return "".join(out)


def _runs(text: str):
    parts = []
    i = 0
    while i < len(text):
        if text.startswith("**", i):
            j = text.find("**", i + 2)
            if j < 0:
                parts.append((text[i:], "n"))
                break
            parts.append((text[i + 2 : j], "b"))
            i = j + 2
        elif text.startswith("^^", i):
            j = text.find("^^", i + 2)
            if j < 0:
                parts.append((text[i:], "n"))
                break
            parts.append((text[i + 2 : j], "c"))
            i = j + 2
        elif text.startswith("*", i):
            j = text.find("*", i + 1)
            if j < 0:
                parts.append((text[i:], "n"))
                break
            parts.append((text[i + 1 : j], "i"))
            i = j + 1
        else:
            j = i
            while j < len(text) and text[j] not in "*^\n":
                j += 1
            if j == i:
                j = i + 1
            parts.append((text[i:j], "n"))
            i = j
    return parts


def tokens(text: str):
    out = []
    for chunk, style in _runs(text.replace("\n", " ")):
        for word in chunk.split():
            if word:
                out.append((word, style))
    glued = []
    for word, style in out:
        if glued and word[:1] in ".,;:)]":
            previous, previous_style = glued[-1]
            glued[-1] = (previous + word, previous_style)
        else:
            glued.append((word, style))
    return glued


def word_width(word: str, style: str, size: float) -> float:
    return FONT[style].text_length(word, fontsize=size)


class Catalog:
    def __init__(self):
        self.headings = []
        self.figures = []
        self.tables = []
        self.figure_no = 0
        self.table_no = 0


class Writer:
    def __init__(self, catalog: Catalog, leading=16.2, fig_h=168, shot_h=214, numbered="arabic"):
        self.cat = catalog
        self.leading = leading
        self.fig_h = fig_h
        self.shot_h = shot_h
        self.numbering = numbered
        self.pdf = pymupdf.open()
        self.page = None
        self.y = TOP
        self.index = -1
        self.page_no = 0
        self.links = []
        self._chapter_open = False

    def _stamp_fonts(self):
        self.page.insert_font(fontname="t", fontfile=TIMES)
        self.page.insert_font(fontname="tb", fontfile=TIMES_B)
        self.page.insert_font(fontname="ti", fontfile=TIMES_I)
        self.page.insert_font(fontname="tbi", fontfile=TIMES_BI)
        self.page.insert_font(fontname="tc", fontfile=COURIER)

    def new_page(self, show_number=True):
        self.page = self.pdf.new_page(width=PAGE_W, height=PAGE_H)
        self._stamp_fonts()
        self.index += 1
        self.page_no += 1
        self.y = TOP
        self._chapter_open = False
        if show_number and self.numbering:
            label = roman(self.page_no) if self.numbering == "roman" else str(self.page_no)
            width = F_REG.text_length(label, fontsize=12)
            self.page.insert_text(
                (RIGHT - width, 752),
                label,
                fontname="t",
                fontsize=12,
                color=(0, 0, 0),
            )
        return self.page

    def _ensure(self, height):
        if self.page is None or self.y + height > BOTTOM:
            self.new_page()

    def _draw_tokens(self, line, y, size, justify, left, width):
        if not line:
            return
        words_w = sum(word_width(w, s, size) for w, s in line)
        gaps = max(len(line) - 1, 1)
        extra = 0
        if justify and len(line) > 1 and words_w < width:
            extra = (width - words_w) / (len(line) - 1)
            if extra > 14:
                extra = FONT["n"].text_length(" ", fontsize=size)
                justify = False
        elif not justify:
            extra = FONT["n"].text_length(" ", fontsize=size)
        else:
            extra = 0
        if not justify:
            extra = FONT["n"].text_length(" ", fontsize=size)
        x = left
        for i, (word, style) in enumerate(line):
            self.page.insert_text(
                (x, y),
                word,
                fontname=FACE[style],
                fontsize=size,
                color=(0, 0, 0),
            )
            x += word_width(word, style, size)
            if i < len(line) - 1:
                x += extra if justify or True else extra

    def _wrap(self, text, size, width):
        words = tokens(text)
        lines = []
        cur = []
        used = 0
        space = FONT["n"].text_length(" ", fontsize=size)
        for word, style in words:
            ww = word_width(word, style, size)
            add = ww if not cur else space + ww
            if cur and used + add > width:
                lines.append(cur)
                cur = [(word, style)]
                used = ww
            else:
                cur.append((word, style))
                used += add
        if cur:
            lines.append(cur)
        return lines

    def paragraph(self, text, size=12, before=0, after=None, justify=True, left=LEFT, width=WIDTH, italic=False, bold=False):
        if italic:
            text = "*" + text + "*"
        if bold:
            text = "**" + text + "**"
        if after is None:
            after = max(4, self.leading - 10)
        self._ensure(before + self.leading)
        self.y += before
        lines = self._wrap(text, size, width)
        for i, line in enumerate(lines):
            self._ensure(self.leading)
            self._draw_tokens(line, self.y + size, size, justify and i < len(lines) - 1, left, width)
            self.y += self.leading
        self.y += after

    def center(self, text, size=12, bold=False, before=0, after=6):
        style = "b" if bold else "n"
        self._ensure(before + size + after)
        self.y += before
        width = FONT[style].text_length(text, fontsize=size)
        self.page.insert_text(
            ((PAGE_W - width) / 2, self.y + size),
            text,
            fontname=FACE[style],
            fontsize=size,
            color=(0, 0, 0),
        )
        self.y += size + after

    def chapter(self, number, title):
        self.new_page()
        label = f"Chapter {number}"
        lw = F_BOLD.text_length(label, fontsize=14)
        self.page.insert_text((RIGHT - lw, TOP + 14), label, fontname="tb", fontsize=14, color=(0, 0, 0))
        self.y = TOP + 28
        self.center(title, 16, True, before=6, after=12)
        self.cat.headings.append((1, title, self.page_no, self.index))
        self._chapter_open = True

    def h2(self, text):
        self._ensure(self.leading * 3)
        self.y += 8
        self.paragraph(text, size=14, before=2, after=6, justify=False, bold=True)
        self.cat.headings.append((2, text, self.page_no, self.index))

    def h3(self, text):
        self._ensure(self.leading * 2.4)
        self.paragraph(text, size=12, before=4, after=4, justify=False, bold=True)
        self.cat.headings.append((3, text, self.page_no, self.index))

    def bullets(self, items):
        for item in items:
            self._bullet(item, "•")

    def numbered(self, items):
        for i, item in enumerate(items, 1):
            self._bullet(item, f"{i}.")

    def _bullet(self, text, marker):
        left = LEFT + 22
        width = WIDTH - 22
        lines = self._wrap(text, 12, width)
        self._ensure(self.leading * max(1, len(lines)))
        mw = F_REG.text_length(marker, fontsize=12)
        self.page.insert_text((LEFT + 8, self.y + 12), marker, fontname="t", fontsize=12, color=(0, 0, 0))
        for i, line in enumerate(lines):
            self._ensure(self.leading)
            self._draw_tokens(line, self.y + 12, 12, i < len(lines) - 1, left, width)
            self.y += self.leading
        self.y += 2

    def caption(self, text, above=False):
        size = 11
        lines = self._wrap("**" + text + "**", size, WIDTH - 20)
        need = len(lines) * (size + 3) + 8
        self._ensure(need)
        if not above:
            self.y += 4
        for line in lines:
            piece = " ".join(w for w, _ in line)
            tw = F_BOLD.text_length(piece, fontsize=size)
            self.page.insert_text(
                ((PAGE_W - tw) / 2, self.y + size),
                piece,
                fontname="tb",
                fontsize=size,
                color=(0, 0, 0),
            )
            self.y += size + 3
        self.y += 6

    def figure(self, path, caption, height=None):
        self.cat.figure_no += 1
        label = f"Figure {self.cat.figure_no}: {caption}"
        h = height or self.fig_h
        self._ensure(h + 36)
        if self.y + h + 36 > BOTTOM:
            self.new_page()
        rect = pymupdf.Rect(LEFT + 6, self.y, RIGHT - 6, self.y + h)
        self.page.insert_image(rect, filename=path, keep_proportion=True)
        self.y += h
        self.caption(label, above=False)
        self.cat.figures.append((self.cat.figure_no, caption, self.page_no))

    def shot(self, caption, height=None):
        self.cat.figure_no += 1
        label = f"Figure {self.cat.figure_no}: {caption}"
        h = height or self.shot_h
        self._ensure(h + 40)
        if self.y + h + 40 > BOTTOM:
            self.new_page()
        rect = pymupdf.Rect(LEFT + 70, self.y, RIGHT - 70, self.y + h)
        self.page.draw_rect(rect, color=(0.25, 0.25, 0.25), width=1.0)
        note = "Space reserved for the application screenshot"
        tw = F_ITAL.text_length(note, fontsize=12)
        self.page.insert_text(
            ((rect.x0 + rect.x1 - tw) / 2, rect.y0 + h / 2),
            note,
            fontname="ti",
            fontsize=12,
            color=(0.25, 0.25, 0.25),
        )
        self.y += h
        self.caption(label, above=False)
        self.cat.figures.append((self.cat.figure_no, caption, self.page_no))

    def table(self, caption, headers, rows, widths=None):
        self.cat.table_no += 1
        label = f"Table {self.cat.table_no}: {caption}"
        self._ensure(120)
        self.caption(label, above=True)
        if widths is None:
            widths = [WIDTH / len(headers)] * len(headers)
        else:
            scale = WIDTH / sum(widths)
            widths = [w * scale for w in widths]
        size = 10.5
        pad = 4

        def cell_lines(text, col_w):
            return self._wrap(str(text), size, col_w - pad * 2) or [[("", "n")]]

        def row_height(cells, header=False):
            heights = []
            for text, col_w in zip(cells, widths):
                lines = cell_lines("**" + text + "**" if header else str(text), col_w)
                heights.append(max(1, len(lines)) * (size + 3) + pad * 2)
            return max(heights)

        def draw_row(cells, header=False):
            height = row_height(cells, header)
            if self.y + height > BOTTOM:
                self.new_page()
                draw_row(headers, header=True)
                height = row_height(cells, header)
            x = LEFT
            y0 = self.y
            for text, col_w in zip(cells, widths):
                rect = pymupdf.Rect(x, y0, x + col_w, y0 + height)
                if header:
                    self.page.draw_rect(rect, color=(0, 0, 0), fill=(0.93, 0.93, 0.93), width=0.6)
                else:
                    self.page.draw_rect(rect, color=(0, 0, 0), width=0.6)
                raw = str(text)
                lines = cell_lines("**" + raw + "**" if header else raw, col_w)
                ty = y0 + pad + size
                for line in lines:
                    self._draw_tokens(line, ty, size, False, x + pad, col_w - pad * 2)
                    ty += size + 3
                x += col_w
            self.y += height

        draw_row(headers, header=True)
        for row in rows:
            draw_row(row, header=False)
        self.y += 8
        self.cat.tables.append((self.cat.table_no, caption, self.page_no))

    def reference(self, text):
        lines = self._wrap(text, 12, WIDTH - 28)
        for i, line in enumerate(lines):
            self._ensure(self.leading)
            left = LEFT if i == 0 else LEFT + 28
            width = WIDTH if i == 0 else WIDTH - 28
            self._draw_tokens(line, self.y + 12, 12, False, left, width)
            self.y += self.leading - 1
        self.y += 5


def _font(size, bold=False):
    path = r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf"
    return ImageFont.truetype(path, size)


def _canvas(w, h):
    image = Image.new("RGB", (w, h), "white")
    draw = ImageDraw.Draw(image)
    return image, draw


def _box(draw, box, text, face, width=3):
    draw.rounded_rectangle(box, radius=16, outline="black", width=width, fill="white")
    words = text.split("\n")
    line_h = face.size + 6
    y = box[1] + (box[3] - box[1] - len(words) * line_h) / 2
    for line in words:
        tw = draw.textlength(line, font=face)
        draw.text((box[0] + (box[2] - box[0] - tw) / 2, y), line, font=face, fill="black")
        y += line_h


def _arrow(draw, a, b, width=4):
    draw.line([a, b], fill="black", width=width)
    angle = math.atan2(b[1] - a[1], b[0] - a[0])
    length = 16
    left = (b[0] - length * math.cos(angle - 0.4), b[1] - length * math.sin(angle - 0.4))
    right = (b[0] - length * math.cos(angle + 0.4), b[1] - length * math.sin(angle + 0.4))
    draw.polygon([b, left, right], fill="black")


def _save(image, name):
    path = os.path.join(FIG_DIR, name)
    image.save(path, "PNG")
    return path


def _actor(draw, x, y, name, face):
    draw.ellipse((x - 16, y, x + 16, y + 32), outline="black", width=3)
    draw.line((x, y + 32, x, y + 78), fill="black", width=3)
    draw.line((x - 26, y + 50, x + 26, y + 50), fill="black", width=3)
    draw.line((x, y + 78, x - 20, y + 112), fill="black", width=3)
    draw.line((x, y + 78, x + 20, y + 112), fill="black", width=3)
    tw = draw.textlength(name, font=face)
    draw.text((x - tw / 2, y + 118), name, font=face, fill="black")


def build_figures():
    face = _font(28, True)
    small = _font(22, True)
    tiny = _font(20)

    # Gantt
    im, dr = _canvas(1400, 620)
    _box(dr, (40, 30, 1360, 580), "", face)
    labels = [
        "Scope and problem",
        "Requirements",
        "Academic data",
        "Sign-in and home",
        "Assistant and voice",
        "Floor navigation",
        "Admin and web portal",
        "Testing and report",
    ]
    for i, label in enumerate(labels):
        y = 80 + i * 60
        dr.text((70, y), label, font=small, fill="black")
        x0 = 430 + i * 28
        x1 = x0 + 280 + (i % 3) * 40
        dr.rectangle((x0, y, x1, y + 34), outline="black", width=3, fill="black")
    dr.text((430, 40), "Weeks across the two project semesters", font=tiny, fill="black")
    gantt = _save(im, "gantt.png")

    def usecase(groups, name):
        im, dr = _canvas(1400, 860)
        _actor(dr, 150, 300, "User", small)
        y = 36
        for title, items in groups:
            h = 78 + len(items) * 52
            dr.rounded_rectangle((400, y, 1320, y + h), radius=18, outline="black", width=4, fill="white")
            dr.text((430, y + 14), title, font=face, fill="black")
            iy = y + 64
            for item in items:
                dr.ellipse((450, iy, 1240, iy + 40), outline="black", width=3, fill="white")
                dr.text((480, iy + 4), item, font=small, fill="black")
                iy += 52
            y += h + 24
        return _save(im, name)

    student = usecase(
        [("Student", ["Sign in", "Read home record", "Ask UniBot", "Open a document", "Find a teacher", "Walk a floor route", "Read notices"])],
        "usecase_student.png",
    )
    admin = usecase(
        [("Administrator", ["Open the admin home", "Edit students", "Edit teachers", "Send a notice", "Read activity", "Draw a floor", "Use the web portal"])],
        "usecase_admin.png",
    )

    im, dr = _canvas(1400, 420)
    steps = ["Plan", "Build", "Try", "Fix"]
    for i, step in enumerate(steps):
        x = 80 + i * 330
        _box(dr, (x, 140, x + 240, 280), step, face)
        if i < 3:
            _arrow(dr, (x + 250, 210), (x + 310, 210))
    dr.text((80, 40), "Each round keeps the previous screens working", font=small, fill="black")
    agile = _save(im, "agile.png")

    im, dr = _canvas(1400, 720)
    layers = [
        (80, "Phone  ·  Flutter student app and admin screens"),
        (230, "Web portal  ·  cohort dashboard and student list"),
        (380, "Data service  ·  FastAPI routes"),
        (530, "Databases  ·  academic Firestore and campus Firestore"),
    ]
    for y, text in layers:
        _box(dr, (160, y, 1240, y + 110), text, face)
        if y < 530:
            _arrow(dr, (700, y + 116), (700, y + 145))
    arch = _save(im, "architecture.png")

    im, dr = _canvas(1500, 780)
    blocks = [
        (40, 40, "Splash, sign-in"),
        (520, 40, "Home and documents"),
        (1000, 40, "UniBot and voice"),
        (40, 280, "Teachers and notices"),
        (520, 280, "Floor navigator"),
        (1000, 280, "Admin screens"),
        (280, 540, "FastAPI data service"),
        (860, 540, "Firestore databases"),
    ]
    for x, y, text in blocks:
        _box(dr, (x, y, x + 420, y + 160), text, face)
    comp = _save(im, "components.png")

    im, dr = _canvas(1400, 520)
    _actor(dr, 140, 160, "Student", small)
    _box(dr, (460, 150, 980, 340), "AICC\ncampus companion", face)
    _box(dr, (1080, 80, 1340, 200), "Academic\nrecords", small)
    _box(dr, (1080, 280, 1340, 420), "Campus\nmaps", small)
    _arrow(dr, (220, 230), (450, 230))
    _arrow(dr, (990, 200), (1070, 150))
    _arrow(dr, (990, 280), (1070, 330))
    dfd0 = _save(im, "dfd0.png")

    im, dr = _canvas(1500, 860)
    nodes = [
        (40, 40, "Sign-in"),
        (400, 40, "Home"),
        (760, 40, "Assistant"),
        (1120, 40, "Navigator"),
        (40, 320, "Documents"),
        (400, 320, "Teachers"),
        (760, 320, "Notices"),
        (1120, 320, "Admin"),
        (400, 600, "Academic database"),
        (900, 600, "Campus database"),
    ]
    for x, y, text in nodes:
        _box(dr, (x, y, x + 320, y + 150), text, small)
    dfd1 = _save(im, "dfd1.png")

    im, dr = _canvas(1500, 780)
    ents = [
        (40, 40, "Student\nreg. no., name\nsemester, CGPA"),
        (420, 40, "Course\ncode, name\nattendance"),
        (800, 40, "Document\ntype, status"),
        (1180, 40, "Notice\nmessage, read"),
        (40, 360, "Faculty\nroom, status"),
        (420, 360, "Place\nbuilding, floor"),
        (800, 360, "Chat session\ntitle, owner"),
        (1180, 360, "Indoor map\nnodes, paths"),
    ]
    for x, y, text in ents:
        _box(dr, (x, y, x + 280, y + 220), text, small)
    er = _save(im, "er.png")

    def db_fig(title, tables, name):
        im, dr = _canvas(1400, 640)
        dr.text((40, 20), title, font=face, fill="black")
        for i, (name_t, fields) in enumerate(tables):
            x = 40 + (i % 3) * 450
            y = 90 + (i // 3) * 270
            dr.rectangle((x, y, x + 420, y + 240), outline="black", width=3, fill="white")
            dr.rectangle((x, y, x + 420, y + 46), outline="black", width=3, fill="white")
            dr.text((x + 16, y + 8), name_t, font=small, fill="black")
            fy = y + 58
            for field in fields:
                dr.text((x + 16, fy), field, font=tiny, fill="black")
                fy += 28
        return _save(im, name)

    academic = db_fig(
        "Academic Firestore",
        [
            ("students / {reg}", ["name", "department", "semester", "section", "cgpaOverall"]),
            ("courses", ["courseCode", "courseName", "attendancePercent", "semester"]),
            ("documents", ["docType", "status", "fileUrl"]),
            ("notifications", ["type", "message", "timestamp", "read"]),
        ],
        "db_academic.png",
    )
    campus = db_fig(
        "Campus Firestore",
        [
            ("users", ["registration", "role"]),
            ("faculty", ["room", "status", "hours"]),
            ("places", ["building", "floor", "nodeId"]),
            ("chat_sessions", ["user_id", "title"]),
            ("chat_messages", ["role", "content"]),
            ("indoor_maps", ["nodes", "pathways"]),
        ],
        "db_campus.png",
    )

    def sequence(title, actors, messages, name):
        im, dr = _canvas(1500, 210 + len(messages) * 78)
        dr.text((40, 16), title, font=small, fill="black")
        xs = []
        for i, actor in enumerate(actors):
            x = 120 + i * 320
            xs.append(x)
            tw = dr.textlength(actor, font=small)
            dr.rounded_rectangle((x - tw / 2 - 16, 70, x + tw / 2 + 16, 120), radius=10, outline="black", width=3, fill="white")
            dr.text((x - tw / 2, 80), actor, font=small, fill="black")
            dr.line((x, 120, x, im.height - 30), fill="black", width=2)
        for i, (a, b, label) in enumerate(messages):
            y = 180 + i * 78
            x0, x1 = xs[a], xs[b]
            _arrow(dr, (x0, y), (x1 - (8 if x1 > x0 else -8), y))
            tw = dr.textlength(label, font=tiny)
            tx = (x0 + x1) / 2 - tw / 2
            dr.rectangle((tx - 4, y - 36, tx + tw + 4, y - 6), fill="white")
            dr.text((tx, y - 34), label, font=tiny, fill="black")
        return _save(im, name)

    seq_login = sequence(
        "Student sign-in",
        ["Student", "App", "Auth", "Service"],
        [(0, 1, "Registration and password"), (1, 2, "Sign in"), (2, 1, "Session"), (1, 3, "Load student"), (3, 1, "Record and courses")],
        "seq_login.png",
    )
    seq_chat = sequence(
        "Asking UniBot",
        ["Student", "App", "Service", "Handbook"],
        [(0, 1, "Question"), (1, 2, "Text"), (2, 3, "Find rule"), (3, 2, "Stored line"), (2, 1, "Answer"), (1, 0, "Speak")],
        "seq_chat.png",
    )
    seq_nav = sequence(
        "Floor route",
        ["Student", "Navigator", "Sheet", "Voice"],
        [(0, 1, "From and to"), (1, 2, "Shortest path"), (2, 1, "Points"), (1, 3, "Turn script"), (3, 0, "Spoken steps")],
        "seq_nav.png",
    )
    seq_doc = sequence(
        "Opening a fee challan",
        ["Student", "App", "Service", "Page"],
        [(0, 1, "Open documents"), (1, 2, "Document status"), (2, 1, "Ready"), (1, 3, "Challan page"), (3, 0, "Name, fee lines")],
        "seq_doc.png",
    )
    seq_admin = sequence(
        "Saving a student",
        ["Admin", "App", "Service", "Database"],
        [(0, 1, "Edit the form"), (1, 2, "Check registration"), (2, 3, "Write student"), (3, 2, "Saved"), (2, 1, "Updated list")],
        "seq_admin.png",
    )

    im, dr = _canvas(900, 980)
    steps = [
        "Read the question",
        "Is it a greeting?",
        "Fee, slip, marks, or teacher?",
        "Read that record",
        "Else search the handbook",
        "Attach a place card",
        "Show the answer",
        "Speak it if the speaker is on",
    ]
    for i, step in enumerate(steps):
        y = 30 + i * 115
        shape = (120, y, 780, y + 80)
        if i in (1, 2):
            dr.polygon([(450, y), (760, y + 40), (450, y + 80), (140, y + 40)], outline="black", width=3)
            tw = dr.textlength(step, font=small)
            dr.text((450 - tw / 2, y + 24), step, font=small, fill="black")
        else:
            _box(dr, shape, step, small)
        if i < len(steps) - 1:
            _arrow(dr, (450, y + 84), (450, y + 108))
    activity = _save(im, "activity.png")

    im, dr = _canvas(1400, 360)
    states = ["Signed out", "Student home", "Admin home"]
    for i, name_s in enumerate(states):
        x = 80 + i * 440
        dr.rounded_rectangle((x, 120, x + 300, 230), radius=40, outline="black", width=3, fill="white")
        tw = dr.textlength(name_s, font=face)
        dr.text((x + 150 - tw / 2, 155), name_s, font=face, fill="black")
        if i < 2:
            _arrow(dr, (x + 310, 175), (x + 420, 175))
    state = _save(im, "state.png")

    im, dr = _canvas(1400, 560)
    _box(dr, (80, 180, 420, 360), "Android phone\nFlutter app", face)
    _box(dr, (500, 60, 900, 230), "FastAPI service", face)
    _box(dr, (500, 300, 900, 480), "Web admin portal", face)
    _box(dr, (980, 60, 1320, 230), "Academic Firestore", small)
    _box(dr, (980, 300, 1320, 480), "Campus Firestore\nand Auth", small)
    _arrow(dr, (420, 240), (490, 150))
    _arrow(dr, (420, 300), (490, 380))
    _arrow(dr, (900, 140), (970, 140))
    _arrow(dr, (900, 390), (970, 390))
    deploy = _save(im, "deploy.png")

    im, dr = _canvas(1400, 620)
    data = [
        ("Academic policies", 18),
        ("Examinations", 18),
        ("Fees", 19),
        ("Discipline", 11),
        ("Facilities", 10),
        ("Services", 8),
        ("Administration", 16),
    ]
    max_v = 19
    for i, (label, value) in enumerate(data):
        y = 70 + i * 72
        dr.text((40, y), label, font=small, fill="black")
        bar_w = int(700 * value / max_v)
        dr.rectangle((360, y, 360 + bar_w, y + 40), outline="black", width=3, fill="white")
        dr.text((380 + bar_w, y + 4), str(value), font=small, fill="black")
    dr.text((40, 16), "Handbook entries by section (100 in total)", font=face, fill="black")
    bars = _save(im, "handbook.png")

    return {
        "gantt": gantt,
        "student": student,
        "admin": admin,
        "agile": agile,
        "arch": arch,
        "comp": comp,
        "dfd0": dfd0,
        "dfd1": dfd1,
        "er": er,
        "academic": academic,
        "campus": campus,
        "login": seq_login,
        "chat": seq_chat,
        "nav": seq_nav,
        "doc": seq_doc,
        "adminseq": seq_admin,
        "activity": activity,
        "state": state,
        "deploy": deploy,
        "bars": bars,
    }
