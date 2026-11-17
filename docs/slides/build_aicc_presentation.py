# -*- coding: utf-8 -*-
"""Visual FYP defence deck for AICC. Source: the project report."""
from __future__ import annotations

import os
from pathlib import Path

from lxml import etree
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

ROOT = Path(r"e:\FYP")
FIG = ROOT / "docs" / "figures"
UI = ROOT / "docs" / "slides" / "ui"
CROP = ROOT / "docs" / "slides" / "_crops"
OUT = ROOT / "docs" / "AICC_FYP_Presentation.pptx"
ICON = ROOT / "aicc" / "assets" / "branding" / "app_icon.jpg"

NAVY = RGBColor(0x0B, 0x3D, 0x66)
DEEP = RGBColor(0x06, 0x28, 0x44)
GREEN = RGBColor(0x1B, 0x8A, 0x4C)
GREEN_SOFT = RGBColor(0xE5, 0xF6, 0xEC)
CREAM = RGBColor(0xF3, 0xF6, 0xFA)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
INK = RGBColor(0x14, 0x2A, 0x40)
MUTED = RGBColor(0x5A, 0x6E, 0x82)
LINE = RGBColor(0xD5, 0xE0, 0xEA)
GOLD = RGBColor(0xC4, 0x86, 0x2D)
AMBER_SOFT = RGBColor(0xFB, 0xF3, 0xE4)

SLIDE_W = 13.333
SLIDE_H = 7.5
TOTAL = 19
FONT = "Calibri"

P_NS = "http://schemas.openxmlformats.org/presentationml/2006/main"


def rgb_hex(color: RGBColor) -> str:
    return f"{color[0]:02X}{color[1]:02X}{color[2]:02X}"


def set_bg(slide, color: RGBColor) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def shadow(shape, alpha="22000") -> None:
    sp_pr = shape._element.spPr
    for el in sp_pr.findall(qn("a:effectLst")):
        sp_pr.remove(el)
    effect = etree.SubElement(sp_pr, qn("a:effectLst"))
    shdw = etree.SubElement(effect, qn("a:outerShdw"))
    shdw.set("blurRad", "44450")
    shdw.set("dist", "22860")
    shdw.set("dir", "2700000")
    shdw.set("algn", "tl")
    shdw.set("rotWithShape", "0")
    clr = etree.SubElement(shdw, qn("a:srgbClr"))
    clr.set("val", "0B3D66")
    etree.SubElement(clr, qn("a:alpha")).set("val", alpha)


def no_line(shape) -> None:
    shape.line.fill.background()


def rect(slide, l, t, w, h, fill, line=None, radius=None):
    kind = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
    sh = slide.shapes.add_shape(kind, Inches(l), Inches(t), Inches(w), Inches(h))
    if radius:
        sh.adjustments[0] = radius
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill
    if line is None:
        no_line(sh)
    else:
        sh.line.color.rgb = line
        sh.line.width = Pt(1.25)
    return sh


def card(slide, l, t, w, h, fill=WHITE, line=LINE, radius=0.08):
    sh = rect(slide, l, t, w, h, fill, line, radius)
    shadow(sh)
    return sh


def text(
    slide,
    l,
    t,
    w,
    h,
    content,
    size=18,
    bold=False,
    color=INK,
    align="left",
    anchor="top",
    font=FONT,
    after=0,
    rtl=False,
):
    sh = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    tf = sh.text_frame
    tf.word_wrap = True
    tf.auto_size = None
    tf.margin_left = Inches(0.02)
    tf.margin_right = Inches(0.02)
    tf.margin_top = Inches(0.0)
    tf.margin_bottom = Inches(0.0)
    tf.anchor = {
        "top": MSO_ANCHOR.TOP,
        "middle": MSO_ANCHOR.MIDDLE,
        "bottom": MSO_ANCHOR.BOTTOM,
    }[anchor]
    align_enum = {"left": PP_ALIGN.LEFT, "center": PP_ALIGN.CENTER, "right": PP_ALIGN.RIGHT}[align]
    lines = content if isinstance(content, list) else [content]
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        if isinstance(line, dict):
            p.text = line["text"]
            p.font.size = Pt(line.get("size", size))
            p.font.bold = line.get("bold", bold)
            p.font.color.rgb = line.get("color", color)
            p.font.name = line.get("font", font)
            p.space_after = Pt(line.get("after", after))
        else:
            p.text = line
            p.font.size = Pt(size)
            p.font.bold = bold
            p.font.color.rgb = color
            p.font.name = font
            p.space_after = Pt(after if i < len(lines) - 1 else 0)
        p.alignment = PP_ALIGN.RIGHT if rtl else align_enum
        p.level = 0
        if rtl:
            p._p.get_or_add_pPr().set("rtl", "1")
    return sh


def fit_picture(slide, path, l, t, w, h):
    with Image.open(path) as im:
        iw, ih = im.size
    aspect = iw / ih
    box = w / h
    if aspect > box:
        nw, nh = w, w / aspect
    else:
        nh, nw = h, h * aspect
    nl = l + (w - nw) / 2
    nt = t + (h - nh) / 2
    return slide.shapes.add_picture(str(path), Inches(nl), Inches(nt), Inches(nw), Inches(nh))


def phone(slide, path, l, t, h, bezel=True):
    with Image.open(path) as im:
        iw, ih = im.size
    w = h * iw / ih
    if bezel:
        pad = 0.055
        frame = rect(slide, l - pad, t - pad, w + pad * 2, h + pad * 2, NAVY, radius=0.12)
        shadow(frame, "28000")
        pic = slide.shapes.add_picture(str(path), Inches(l), Inches(t), Inches(w), Inches(h))
        return frame, pic, w
    pic = slide.shapes.add_picture(str(path), Inches(l), Inches(t), Inches(w), Inches(h))
    shadow(pic, "26000")
    return pic, pic, w


def chrome(slide, kicker, title, number):
    set_bg(slide, CREAM)
    rect(slide, 0, 0, SLIDE_W * number / TOTAL, 0.055, GREEN)
    rect(slide, SLIDE_W * number / TOTAL, 0, SLIDE_W * (1 - number / TOTAL), 0.055, RGBColor(0xDE, 0xE7, 0xF0))
    text(slide, 0.48, 0.16, 8, 0.28, kicker.upper(), size=12, bold=True, color=GREEN)
    title_box = text(slide, 0.46, 0.40, 12.2, 0.52, title, size=30, bold=True, color=NAVY)
    text(slide, 0.48, 7.16, 8, 0.26, "AICC  ·  Lahore Garrison University", size=11, color=MUTED)
    text(slide, 11.2, 7.16, 1.7, 0.26, f"{number}  /  {TOTAL}", size=11, color=MUTED, align="right")
    return title_box


def transition(slide, kind="fade", spd="med"):
    el = etree.SubElement(slide._element, f"{{{P_NS}}}transition")
    el.set("spd", spd)
    node = etree.SubElement(el, f"{{{P_NS}}}{kind}")
    if kind == "push":
        node.set("dir", "l")
    elif kind == "wipe":
        node.set("dir", "d")


def animate(slide, groups, step=110, dur=460):
    """Staggered fade-in that starts when the slide appears."""
    items = []
    for i, group in enumerate(groups):
        for shape in group:
            if shape is None:
                continue
            items.append((str(shape.shape_id), i * step))
    if not items:
        return

    nid = 3

    def next_id():
        nonlocal nid
        nid += 1
        return str(nid)

    def fade_par(spid, delay):
        par = etree.Element(qn("p:par"))
        ctn = etree.SubElement(par, qn("p:cTn"))
        ctn.set("id", next_id())
        ctn.set("fill", "hold")
        st = etree.SubElement(ctn, qn("p:stCondLst"))
        etree.SubElement(st, qn("p:cond")).set("delay", str(delay))
        children = etree.SubElement(ctn, qn("p:childTnLst"))

        effect = etree.SubElement(children, qn("p:animEffect"))
        effect.set("transition", "in")
        effect.set("filter", "fade")
        bh = etree.SubElement(effect, qn("p:cBhvr"))
        etree.SubElement(bh, qn("p:cTn")).set("id", next_id())
        bh.find(qn("p:cTn")).set("dur", str(dur))
        tgt = etree.SubElement(bh, qn("p:tgtEl"))
        etree.SubElement(tgt, qn("p:spTgt")).set("spid", spid)

        sett = etree.SubElement(children, qn("p:set"))
        bh2 = etree.SubElement(sett, qn("p:cBhvr"))
        c2 = etree.SubElement(bh2, qn("p:cTn"))
        c2.set("id", next_id())
        c2.set("dur", "1")
        c2.set("fill", "hold")
        st2 = etree.SubElement(c2, qn("p:stCondLst"))
        etree.SubElement(st2, qn("p:cond")).set("delay", "0")
        tgt2 = etree.SubElement(bh2, qn("p:tgtEl"))
        etree.SubElement(tgt2, qn("p:spTgt")).set("spid", spid)
        attr = etree.SubElement(bh2, qn("p:attrNameLst"))
        etree.SubElement(attr, qn("p:attrName")).text = "style.visibility"
        to = etree.SubElement(sett, qn("p:to"))
        etree.SubElement(to, qn("p:strVal")).set("val", "visible")
        return par

    timing = etree.Element(qn("p:timing"))
    tn_lst = etree.SubElement(timing, qn("p:tnLst"))
    root_par = etree.SubElement(tn_lst, qn("p:par"))
    root = etree.SubElement(root_par, qn("p:cTn"))
    root.set("id", "1")
    root.set("dur", "indefinite")
    root.set("restart", "never")
    root.set("nodeType", "tmRoot")
    root_children = etree.SubElement(root, qn("p:childTnLst"))
    seq = etree.SubElement(root_children, qn("p:seq"))
    seq.set("concurrent", "1")
    seq.set("nextAc", "seek")
    seq_ctn = etree.SubElement(seq, qn("p:cTn"))
    seq_ctn.set("id", "2")
    seq_ctn.set("dur", "indefinite")
    seq_ctn.set("nodeType", "mainSeq")
    seq_children = etree.SubElement(seq_ctn, qn("p:childTnLst"))
    step_par = etree.SubElement(seq_children, qn("p:par"))
    step_ctn = etree.SubElement(step_par, qn("p:cTn"))
    step_ctn.set("id", "3")
    step_ctn.set("fill", "hold")
    st = etree.SubElement(step_ctn, qn("p:stCondLst"))
    etree.SubElement(st, qn("p:cond")).set("delay", "0")
    bucket = etree.SubElement(step_ctn, qn("p:childTnLst"))
    for spid, delay in items:
        bucket.append(fade_par(spid, delay))

    prev = etree.SubElement(seq, qn("p:prevCondLst"))
    cond = etree.SubElement(prev, qn("p:cond"))
    cond.set("evt", "onPrev")
    cond.set("delay", "0")
    etree.SubElement(etree.SubElement(cond, qn("p:tgtEl")), qn("p:sldTgt"))
    nxt = etree.SubElement(seq, qn("p:nextCondLst"))
    cond = etree.SubElement(nxt, qn("p:cond"))
    cond.set("evt", "onNext")
    cond.set("delay", "0")
    etree.SubElement(etree.SubElement(cond, qn("p:tgtEl")), qn("p:sldTgt"))

    slide._element.append(timing)


def knockout_icon():
    im = Image.open(ICON).convert("RGBA")
    w, h = im.size
    pix = im.load()
    seen = set()
    stack = [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)]
    while stack:
        x, y = stack.pop()
        if x < 0 or y < 0 or x >= w or y >= h or (x, y) in seen:
            continue
        r, g, b, _a = pix[x, y]
        if r < 246 or g < 246 or b < 246:
            continue
        seen.add((x, y))
        pix[x, y] = (0, 0, 0, 0)
        stack.extend(((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)))
    path = CROP / "icon.png"
    im.save(path)
    return path


def prepare_crops() -> dict:
    CROP.mkdir(parents=True, exist_ok=True)

    def save(im, name):
        path = CROP / name
        im.save(path)
        return path

    def drop_caption(path, name):
        im = Image.open(path).convert("RGB")
        return save(im.crop((0, 0, im.width, 1532)), name)

    def split_pair(path, left_name, right_name):
        im = Image.open(path).convert("RGB")
        w, _h = im.size
        gap_start, gap_end = None, None
        for x in range(w // 2 - 120, w // 2 + 160):
            dark = 0
            for y in range(40, 1450, 30):
                p = im.getpixel((x, y))
                if p[0] < 245 or p[1] < 245 or p[2] < 245:
                    dark += 1
            empty = dark == 0
            if empty and gap_start is None:
                gap_start = x
            if gap_start is not None and not empty:
                gap_end = x
                break
        mid = (gap_start + gap_end) // 2
        left = im.crop((0, 0, mid, 1532))
        right = im.crop((mid, 0, w, 1532))

        def tight(part):
            px = part.load()
            ww, hh = part.size
            xs, ys = [], []
            for y in range(hh):
                for x in range(ww):
                    r, g, b = px[x, y]
                    if r < 248 or g < 248 or b < 248:
                        xs.append(x)
                        ys.append(y)
                        break
                else:
                    continue
                # continue full scan only on edges by a second pass below
            # bounding box via columns
            left_x = 0
            for x in range(ww):
                if any(px[x, y][0] < 248 for y in range(0, hh, 4)):
                    left_x = x
                    break
            right_x = ww - 1
            for x in range(ww - 1, -1, -1):
                if any(px[x, y][0] < 248 for y in range(0, hh, 4)):
                    right_x = x
                    break
            top_y = 0
            for y in range(hh):
                if any(px[x, y][0] < 248 for x in range(0, ww, 4)):
                    top_y = y
                    break
            bot_y = hh - 1
            for y in range(hh - 1, -1, -1):
                if any(px[x, y][0] < 248 for x in range(0, ww, 4)):
                    bot_y = y
                    break
            pad = 6
            return part.crop(
                (
                    max(0, left_x - pad),
                    max(0, top_y - pad),
                    min(ww, right_x + pad),
                    min(hh, bot_y + pad),
                )
            )

        return save(tight(left), left_name), save(tight(right), right_name)

    splash, _login = split_pair(FIG / "fig_6_22_splash_login.png", "splash.png", "login.png")
    unibot, voice = split_pair(FIG / "fig_6_24_assistant.png", "unibot.png", "voice.png")
    return {
        "splash": splash,
        "unibot": unibot,
        "voice": voice,
        "teachers": drop_caption(FIG / "fig_6_26_teachers.png", "teachers.png"),
        "notices": drop_caption(FIG / "fig_6_27_notices.png", "notices.png"),
        "documents": drop_caption(FIG / "fig_6_28_documents.png", "documents.png"),
        "admin": drop_caption(FIG / "fig_6_39_admin.png", "admin.png"),
        "students": drop_caption(FIG / "fig_6_40_students.png", "students.png"),
        "home": UI / "home.png",
        "indoor": UI / "indoor.png",
        "map": UI / "map.png",
        "icon": knockout_icon(),
    }


def slide_title(prs, img):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(s, DEEP)
    rect(s, 0, 0, 0.18, SLIDE_H, GREEN)
    # soft circles
    c1 = rect(s, 9.6, -1.6, 5.2, 5.2, RGBColor(0x0E, 0x4A, 0x78), radius=0.5)
    c2 = rect(s, 10.8, 4.3, 3.6, 3.6, RGBColor(0x0A, 0x34, 0x58), radius=0.5)
    icon = s.shapes.add_picture(str(img["icon"]), Inches(0.72), Inches(1.35), Inches(1.55), Inches(1.55))
    kicker = text(s, 2.55, 1.42, 7, 0.32, "FINAL YEAR PROJECT   ·   SESSION 2023–2027", size=13, bold=True, color=GREEN)
    title = text(s, 2.50, 1.78, 9, 0.95, "AICC", size=66, bold=True, color=WHITE)
    sub = text(s, 2.55, 2.75, 9, 0.5, "An AI campus companion", size=28, color=RGBColor(0xD6, 0xE6, 0xF5))
    rect(s, 2.55, 3.40, 2.1, 0.045, GREEN)
    line = text(
        s,
        2.55,
        3.58,
        8.5,
        0.7,
        "Academic assistance and campus navigation\nfor Lahore Garrison University",
        size=20,
        color=RGBColor(0xC5, 0xD7, 0xE8),
    )
    band = rect(s, 0, 5.85, SLIDE_W, 1.65, RGBColor(0x05, 0x20, 0x38))
    names = text(s, 0.72, 6.05, 8, 0.4, "Abdul Rafay    ·    Pakeezah", size=22, bold=True, color=WHITE)
    meta = text(
        s,
        0.72,
        6.48,
        8.5,
        0.7,
        [
            {"text": "BSCS-SP23-138-C     ·     BSCS-SP23-014-C", "size": 14, "color": RGBColor(0xB7, 0xCB, 0xDE)},
            {"text": "Supervised by Ma’am Khola Farooq", "size": 15, "color": RGBColor(0xD5, 0xE4, 0xF2), "bold": True, "after": 0},
        ],
    )
    dept = text(
        s,
        9.3,
        6.25,
        3.6,
        0.8,
        ["Department of", "Computer Science"],
        size=16,
        color=RGBColor(0xD6, 0xE6, 0xF5),
        align="right",
    )
    transition(s, "fade", "slow")
    animate(s, [[icon], [kicker, title], [sub, line], [band, names, meta, dept]])
    return s


def slide_questions(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    title = chrome(s, "The everyday question", "Smaller than a portal", 2)
    quotes = [
        ("What is my attendance?", "This semester, from the course rows"),
        ("Where is this teacher?", "Room, hours, and status on record"),
        ("Which way to the library?", "A path you can hear while walking"),
    ]
    shapes = []
    for i, (q, hint) in enumerate(quotes):
        x = 0.48 + i * 4.2
        box = card(s, x, 1.45, 3.95, 3.55)
        mark = text(s, x + 0.28, 1.62, 1.2, 0.7, "“", size=54, bold=True, color=GREEN)
        qt = text(s, x + 0.32, 2.45, 3.35, 1.4, q, size=26, bold=True, color=NAVY)
        ht = text(s, x + 0.32, 4.15, 3.35, 0.55, hint, size=14, color=MUTED)
        shapes.append([box, mark, qt, ht])
    note_box = card(s, 0.48, 5.25, 12.35, 1.55, fill=NAVY, line=None, radius=0.08)
    note = text(
        s,
        0.8,
        5.45,
        11.7,
        1.15,
        [
            {"text": "Asked in a corridor. Often in Roman Urdu.", "size": 22, "bold": True, "color": WHITE},
            {"text": "The record already exists. The portal is the wrong shape for the walk.", "size": 16, "color": RGBColor(0xC9, 0xDB, 0xEC)},
        ],
        anchor="middle",
    )
    transition(s, "fade")
    animate(s, [[title], *shapes, [note_box, note]])
    return s


def slide_gap(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    title = chrome(s, "The gap", "Two familiar tools, one missing job", 3)
    cols = [
        (NAVY, "Portal", "The CGPA is in there.", "It sits behind menus a student will not open between classes."),
        (GOLD, "Chatbot", "It answers at once.", "It will also offer a mark, a fee, or a room that was never stored."),
        (GREEN, "AICC", "One sign-in.", "Personal facts, campus rules, teachers, and the floor — only from data we hold."),
    ]
    groups = []
    for i, (accent, name, head, body) in enumerate(cols):
        x = 0.48 + i * 4.2
        box = card(s, x, 1.4, 3.95, 4.55)
        bar = rect(s, x, 1.4, 3.95, 0.1, accent)
        nm = text(s, x + 0.28, 1.7, 3.4, 0.4, name.upper(), size=13, bold=True, color=accent)
        hd = text(s, x + 0.28, 2.25, 3.4, 1.3, head, size=26, bold=True, color=NAVY)
        bd = text(s, x + 0.28, 3.7, 3.4, 1.8, body, size=16, color=INK)
        groups.append([box, bar, nm, hd, bd])
    foot = text(
        s,
        0.55,
        6.15,
        12.2,
        0.7,
        "If the handbook has no line, UniBot says so and names the office. It does not smooth the gap into a new sentence.",
        size=16,
        color=MUTED,
    )
    transition(s, "push")
    animate(s, [[title], *groups, [foot]])
    return s


def slide_parts(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    title = chrome(s, "What was built", "Four parts, one companion", 4)
    parts = [
        ("01", "Phone", "Flutter", "Home, UniBot, voice, teachers, notices, floor, and admin screens."),
        ("02", "Service", "FastAPI", "Records, handbook search, speech-to-text, challan pages, cohort portal."),
        ("03", "Web portal", "/admin", "Department totals, CGPA bands, and the student list."),
        ("04", "Two databases", "Firestore", "Academic rows in one project. Campus chat, maps, and teachers in the other."),
    ]
    groups = []
    for i, (num, name, tech, body) in enumerate(parts):
        y = 1.28 + i * 1.28
        box = card(s, 0.48, y, 8.35, 1.16, radius=0.1)
        bubble = rect(s, 0.7, y + 0.28, 0.62, 0.62, GREEN_SOFT, radius=0.2)
        n = text(s, 0.7, y + 0.38, 0.62, 0.42, num, size=14, bold=True, color=GREEN, align="center")
        nm = text(s, 1.55, y + 0.16, 4.2, 0.4, name, size=20, bold=True, color=NAVY)
        tc = text(s, 5.6, y + 0.2, 2.9, 0.36, tech, size=14, bold=True, color=GREEN, align="right")
        bd = text(s, 1.55, y + 0.58, 6.9, 0.46, body, size=14, color=INK)
        groups.append([box, bubble, n, nm, tc, bd])
    side = card(s, 9.05, 1.28, 3.8, 5.0, fill=NAVY, line=None, radius=0.1)
    side_t = text(
        s,
        9.3,
        1.6,
        3.35,
        4.4,
        [
            {"text": "The promise", "size": 14, "bold": True, "color": GREEN},
            {"text": "The model does not write the answer.", "size": 22, "bold": True, "color": WHITE, "after": 14},
            {"text": "A mark comes from the student row. A rule comes from the handbook. A room comes from the place list.", "size": 15, "color": RGBColor(0xD5, 0xE4, 0xF2)},
        ],
    )
    transition(s, "fade")
    animate(s, [[title], *groups, [side, side_t]])
    return s


def slide_signin(prs, img):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    title = chrome(s, "Sign in", "One door, two shells", 5)
    _frame, pic, w = phone(s, img["splash"], 0.7, 1.28, 5.45, bezel=False)
    points = [
        ("Registration number", "FA26-BSCS-001 is the identity. The app builds the account email from it."),
        ("Right shell", "A student opens Home. An administrator opens the admin screens."),
        ("Role change", "If the role no longer matches the shell, the app leaves that shell."),
    ]
    groups = []
    for i, (head, body) in enumerate(points):
        y = 1.35 + i * 1.75
        box = card(s, 4.55, y, 8.25, 1.58)
        badge = rect(s, 4.8, y + 0.48, 0.12, 0.62, GREEN, radius=0.3)
        hd = text(s, 5.15, y + 0.22, 7.3, 0.42, head, size=20, bold=True, color=NAVY)
        bd = text(s, 5.15, y + 0.72, 7.3, 0.65, body, size=15, color=INK)
        groups.append([box, badge, hd, bd])
    transition(s, "wipe")
    animate(s, [[title], [pic], *groups])
    return s


def slide_home(prs, img):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    title = chrome(s, "Home", "The record, already added up", 6)
    _f, pic, w = phone(s, img["home"], 0.55, 1.22, 5.55, bezel=True)
    items = [
        ("Name and cohort", "Programme, semester, and section sit under the greeting."),
        ("CGPA", "Read from the student row, on the 4-point scale."),
        ("Attendance", "The average of this semester’s course percentages. Not a second field."),
        ("Five courses", "A semester-2 student never sees semester-4 titles."),
    ]
    groups = []
    for i, (head, body) in enumerate(items):
        col = i % 2
        row = i // 2
        x = 4.15 + col * 4.45
        y = 1.45 + row * 2.45
        box = card(s, x, y, 4.25, 2.25)
        hd = text(s, x + 0.25, y + 0.28, 3.75, 0.7, head, size=20, bold=True, color=NAVY)
        bd = text(s, x + 0.25, y + 1.1, 3.75, 0.85, body, size=15, color=INK)
        groups.append([box, hd, bd])
    transition(s, "fade")
    animate(s, [[title], [pic], *groups])
    return s


def slide_unibot(prs, img):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    title = chrome(s, "UniBot", "One box. Three kinds of answer.", 7)
    _f, pic, _w = phone(s, img["unibot"], 0.42, 1.2, 5.55, bezel=False)
    kinds = [
        (GREEN, "Personal", "Attendance, CGPA, and documents come from that student’s rows."),
        (NAVY, "Campus rule", "The handbook sentence, in the language of the question."),
        (GOLD, "Place", "The stored card. Show on map uses the same place id."),
    ]
    groups = []
    for i, (accent, head, body) in enumerate(kinds):
        y = 1.35 + i * 1.75
        box = card(s, 4.35, y, 8.45, 1.6)
        bar = rect(s, 4.35, y, 0.1, 1.6, accent)
        hd = text(s, 4.7, y + 0.2, 7.8, 0.42, head, size=20, bold=True, color=NAVY)
        bd = text(s, 4.7, y + 0.72, 7.8, 0.65, body, size=15, color=INK)
        groups.append([box, bar, hd, bd])
    transition(s, "fade")
    animate(s, [[title], [pic], *groups])
    return s


def slide_router(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    title = chrome(s, "How a question is sorted", "The router decides before any search", 8)
    qbox = card(s, 3.9, 1.22, 5.5, 0.7, fill=NAVY, line=None, radius=0.12)
    qt = text(s, 3.9, 1.32, 5.5, 0.5, "The student’s sentence", size=18, bold=True, color=WHITE, align="center", anchor="middle")
    routes = [
        ("Greeting", "First name"),
        ("My record", "Course rows"),
        ("Teacher", "Faculty list"),
        ("Place", "One card"),
        ("Document", "If ready"),
        ("Anything else", "Handbook"),
    ]
    groups = [[qbox, qt]]
    row = []
    for i, (name, hint) in enumerate(routes):
        x = 0.4 + i * 2.15
        fill = GREEN if i == 5 else WHITE
        fg = WHITE if i == 5 else NAVY
        sub = RGBColor(0xE5, 0xF6, 0xEC) if i == 5 else MUTED
        box = card(s, x, 2.25, 2.02, 1.55, fill=fill, line=None if i == 5 else LINE)
        a = text(s, x + 0.1, 2.42, 1.82, 0.7, name, size=15, bold=True, color=fg, align="center")
        b = text(s, x + 0.1, 3.1, 1.82, 0.45, hint, size=13, color=sub, align="center")
        row.extend([box, a, b])
    groups.append(row)
    calls = [
        ("“My attendance”", "Stays with the course rows."),
        ("“Attendance policy”", "Stays with the handbook."),
        ("Unknown place", "Says it is not on the map."),
    ]
    row2 = []
    for i, (head, body) in enumerate(calls):
        x = 0.4 + i * 4.25
        box = card(s, x, 4.15, 4.05, 1.55, fill=GREEN_SOFT, line=None)
        a = text(s, x + 0.22, 4.32, 3.6, 0.5, head, size=16, bold=True, color=NAVY)
        b = text(s, x + 0.22, 4.88, 3.6, 0.55, body, size=15, color=INK)
        row2.extend([box, a, b])
    groups.append(row2)
    note = text(
        s,
        0.5,
        5.9,
        12.3,
        0.9,
        "A vague question such as “tell me about fees” lists up to three handbook questions. It does not blend two rules into a new one.",
        size=16,
        color=MUTED,
    )
    groups.append([note])
    transition(s, "push")
    animate(s, [[title], *groups])
    return s


def slide_languages(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    title = chrome(s, "Same rule, three writings", "80% stays 80%", 9)
    cards_data = [
        ("English", "How much attendance do I need?", "You need at least 80% attendance in a course to sit its final exam."),
        (
            "Urdu",
            "حاضری کتنی چاہیے؟",
            ["فائنل امتحان دینے کے لیے کورس میں", "کم از کم 80٪ حاضری ضروری ہے۔"],
        ),
        ("Roman Urdu", "hazri kitni chahiye?", "Final exam dene ke liye course mein kam az kam 80% hazri zaroori hai."),
    ]
    groups = []
    for i, (lang, q, a) in enumerate(cards_data):
        x = 0.42 + i * 4.28
        box = card(s, x, 1.28, 4.08, 4.15)
        pill = rect(s, x + 0.22, 1.48, 1.7, 0.38, GREEN_SOFT, radius=0.2)
        lg = text(s, x + 0.22, 1.5, 1.7, 0.34, lang, size=12, bold=True, color=GREEN, align="center", anchor="middle")
        qq = text(s, x + 0.22, 2.05, 3.65, 0.9, q, size=16, bold=True, color=NAVY, rtl=(i == 1), align="right" if i == 1 else "left")
        aa = text(s, x + 0.22, 3.05, 3.65, 2.05, a, size=16, color=INK, rtl=(i == 1), align="right" if i == 1 else "left")
        groups.append([box, pill, lg, qq, aa])
    band = card(s, 0.42, 5.62, 12.48, 1.2, fill=NAVY, line=None)
    bt = text(
        s,
        0.7,
        5.78,
        12.0,
        0.9,
        [
            {"text": "100 entries. Seven sections. MiniLM ranks them. Word overlap covers the gap while the model loads.", "size": 16, "bold": True, "color": WHITE},
            {"text": "No close line: the reply says the rule is not in the handbook, and which office to ask.", "size": 15, "color": RGBColor(0xD0, 0xE2, 0xF0)},
        ],
        anchor="middle",
    )
    transition(s, "fade")
    animate(s, [[title], *groups, [band, bt]])
    return s


def slide_voice(prs, img):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    title = chrome(s, "Voice", "Listening is not a second brain", 10)
    _f, pic, _w = phone(s, img["voice"], 0.4, 1.2, 5.55, bezel=False)
    steps = [
        ("1", "Record", "A short clip, mono, from the phone."),
        ("2", "Transcribe", "Whisper, through Groq, returns text. It is told not to answer."),
        ("3", "Same router", "The transcript joins the path a typed question already uses."),
        ("4", "Speak", "The phone reads the stored reply. The route has its own Voice button."),
    ]
    groups = []
    for i, (num, head, body) in enumerate(steps):
        y = 1.25 + i * 1.32
        box = card(s, 4.15, y, 8.7, 1.2)
        bubble = rect(s, 4.35, y + 0.3, 0.58, 0.58, NAVY, radius=0.2)
        n = text(s, 4.35, y + 0.38, 0.58, 0.42, num, size=16, bold=True, color=WHITE, align="center")
        hd = text(s, 5.15, y + 0.12, 7.4, 0.38, head, size=18, bold=True, color=NAVY)
        bd = text(s, 5.15, y + 0.54, 7.4, 0.52, body, size=14, color=INK)
        groups.append([box, bubble, n, hd, bd])
    transition(s, "wipe")
    animate(s, [[title], [pic], *groups])
    return s


def slide_nav(prs, img):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    title = chrome(s, "Finding the room", "A sheet, a path, a spoken turn", 11)
    h = 4.35
    with Image.open(img["indoor"]) as im:
        pw = h * im.size[0] / im.size[1]
    gap = 1.15
    left = (SLIDE_W - (pw * 2 + gap)) / 2
    _a, p1, _w1 = phone(s, img["indoor"], left, 1.16, h, bezel=True)
    _b, p2, _w2 = phone(s, img["map"], left + pw + gap, 1.16, h, bezel=True)
    transition(s, "fade")
    row = []
    labels = [
        "Shortest path on the sheet",
        "Stairs change which edges remain",
        "Voice says leave, turn, arrive",
        "Chat and map share a place id",
    ]
    for i, label in enumerate(labels):
        x = 0.4 + i * 3.22
        box = rect(s, x, 6.22, 3.08, 0.68, WHITE, LINE, radius=0.12)
        tx = text(s, x + 0.1, 6.3, 2.88, 0.52, label, size=13, bold=True, color=NAVY, align="center", anchor="middle")
        row.extend([box, tx])
    animate(s, [[title], [p1, p2], row])
    return s


def slide_day(prs, img):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    title = chrome(s, "The rest of the day", "Teachers, notices, documents", 12)
    pics = []
    caps = []
    specs = [
        (img["teachers"], "Teachers", "Room, hours, and status. The chat uses the same row."),
        (img["notices"], "Notices", "A section broadcast stays inside that section."),
        (img["documents"], "Documents", "A challan opens only when its status is ready."),
    ]
    for i, (path, cap, sub) in enumerate(specs):
        x = 0.55 + i * 4.25
        _f, pic, w = phone(s, path, x + 0.55, 1.18, 4.15, bezel=False)
        pics.append(pic)
        t1 = text(s, x, 5.5, 4.05, 0.36, cap, size=18, bold=True, color=NAVY, align="center")
        t2 = text(s, x + 0.1, 5.9, 3.85, 0.9, sub, size=14, color=INK, align="center")
        caps.append([t1, t2])
    transition(s, "fade")
    animate(s, [[title], pics, *caps])
    return s


def slide_admin(prs, img):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    title = chrome(s, "Keeping the record true", "Phone admin and the web portal", 13)
    h = 5.05
    with Image.open(img["admin"]) as im:
        pw = h * im.size[0] / im.size[1]
    _a, p1, _w = phone(s, img["admin"], 0.28, 1.32, h, bezel=False)
    _b, p2, _w2 = phone(s, img["students"], 0.28 + pw + 0.16, 1.32, h, bezel=False)
    card_x = 0.28 + pw * 2 + 0.42
    points = [
        ("Save", "Students, teachers, notices, and the floor sheet."),
        ("Reject", "FA26-BBA-001 cannot be saved as BSCS. CGPA stays inside 0 to 4."),
        ("Portal", "Cohort totals and CGPA bands. The statistics route is cached for five minutes."),
        ("Publish", "The mapping canvas drafts on the phone. Students see the published sheet."),
    ]
    groups = []
    for i, (head, body) in enumerate(points):
        y = 1.32 + i * 1.32
        box = card(s, card_x, y, SLIDE_W - card_x - 0.36, 1.18)
        hd = text(s, card_x + 0.2, y + 0.1, SLIDE_W - card_x - 0.7, 0.34, head, size=16, bold=True, color=NAVY)
        bd = text(s, card_x + 0.2, y + 0.46, SLIDE_W - card_x - 0.7, 0.6, body, size=13, color=INK)
        groups.append([box, hd, bd])
    transition(s, "wipe")
    animate(s, [[title], [p1, p2], *groups])
    return s


def slide_architecture(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    title = chrome(s, "How the pieces connect", "The phone never holds the academic key", 14)
    layers = [
        (NAVY, WHITE, "Flutter phone", "Student shell and admin shell"),
        (RGBColor(0x14, 0x5A, 0x8A), WHITE, "Web portal", "Cohort dashboard and student list, served at /admin"),
        (GREEN, WHITE, "FastAPI service", "The only writer of academic rows, and the handbook check"),
    ]
    groups = []
    for i, (bg, fg, head, body) in enumerate(layers):
        y = 1.25 + i * 1.15
        box = rect(s, 0.55, y, 8.3, 1.0, bg, radius=0.1)
        shadow(box, "18000")
        a = text(s, 0.8, y + 0.12, 7.8, 0.38, head, size=18, bold=True, color=fg)
        b = text(s, 0.8, y + 0.5, 7.8, 0.38, body, size=14, color=RGBColor(0xE7, 0xF2, 0xEA) if bg == GREEN else RGBColor(0xD6, 0xE6, 0xF2))
        groups.append([box, a, b])
    d1 = card(s, 0.55, 4.75, 4.0, 1.85)
    d2 = card(s, 4.85, 4.75, 4.0, 1.85)
    t1 = text(s, 0.75, 4.9, 3.6, 1.5, [{"text": "Academic Firestore", "size": 16, "bold": True, "color": NAVY}, {"text": "Student, courses, notices, documents. Id is the registration number.", "size": 13, "color": INK}])
    t2 = text(s, 5.05, 4.9, 3.6, 1.5, [{"text": "Campus Firestore", "size": 16, "bold": True, "color": NAVY}, {"text": "Login, teachers, places, chat, activity, indoor sheets.", "size": 13, "color": INK}])
    side = card(s, 9.15, 1.25, 3.7, 5.35, fill=GREEN_SOFT, line=None)
    side_t = text(
        s,
        9.35,
        1.5,
        3.35,
        4.9,
        [
            {"text": "Direct from the phone", "size": 14, "bold": True, "color": GREEN},
            {"text": "Chat, teachers, and places, under Firestore rules.", "size": 14, "color": INK, "after": 12},
            {"text": "Through the service", "size": 14, "bold": True, "color": NAVY},
            {"text": "Academic reads, handbook answers, and transcription.", "size": 14, "color": INK, "after": 12},
            {"text": "Not a database", "size": 14, "bold": True, "color": GOLD},
            {"text": "The handbook is a file of 100 entries, loaded into memory.", "size": 14, "color": INK},
        ],
    )
    transition(s, "fade")
    animate(s, [[title], *groups, [d1, t1, d2, t2], [side, side_t]])
    return s


def slide_build(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    title = chrome(s, "How it was built", "Short loops, in the order of the data", 15)
    tasks = [
        ("Scope and problem", 0.00, 0.46, NAVY),
        ("Requirements", 0.08, 0.58, NAVY),
        ("Academic data", 0.16, 0.62, RGBColor(0x14, 0x5A, 0x8A)),
        ("Sign-in and home", 0.24, 0.66, RGBColor(0x14, 0x5A, 0x8A)),
        ("Assistant and voice", 0.34, 0.78, GREEN),
        ("Floor navigation", 0.40, 0.96, GREEN),
        ("Admin and web portal", 0.50, 0.98, RGBColor(0x0E, 0x6B, 0x45)),
        ("Testing and report", 0.55, 1.00, GOLD),
    ]
    months = ["Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep"]
    axis_x, axis_w = 3.15, 9.6
    head = []
    for i, m in enumerate(months):
        head.append(text(s, axis_x + i * axis_w / 8, 1.22, axis_w / 8, 0.3, m, size=12, bold=True, color=MUTED, align="center"))
    bars = []
    for i, (name, a, b, color) in enumerate(tasks):
        y = 1.62 + i * 0.52
        lab = text(s, 0.4, y, 2.65, 0.4, name, size=12, bold=True, color=INK, anchor="middle")
        track = rect(s, axis_x, y + 0.08, axis_w, 0.26, RGBColor(0xE6, 0xEE, 0xF4), radius=0.15)
        bar = rect(s, axis_x + a * axis_w, y + 0.08, max(0.15, (b - a) * axis_w), 0.26, color, radius=0.15)
        bars.append([lab, track, bar])
    loop_items = ["Plan", "Build", "Try on the phone", "Fix"]
    loop = []
    for i, name in enumerate(loop_items):
        x = 0.5 + i * 3.2
        box = rect(s, x, 5.95, 2.35, 0.85, NAVY if i % 2 == 0 else GREEN, radius=0.12)
        tx = text(s, x, 6.1, 2.35, 0.55, name, size=15, bold=True, color=WHITE, align="center", anchor="middle")
        loop.extend([box, tx])
        if i < 3:
            loop.append(text(s, x + 2.3, 6.1, 0.9, 0.5, "→", size=18, bold=True, color=GREEN, align="center"))
    transition(s, "push")
    animate(s, [[title], head, *bars, loop])
    return s


def slide_numbers(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    title = chrome(s, "What the running system shows", "The limit is the stored data", 16)
    stats = [
        ("100", "handbook entries"),
        ("24", "cohorts"),
        ("3", "languages"),
        ("60", "course templates"),
    ]
    row = []
    for i, (num, label) in enumerate(stats):
        x = 0.4 + i * 3.22
        box = card(s, x, 1.2, 3.05, 1.35)
        a = text(s, x, 1.28, 3.05, 0.7, num, size=32, bold=True, color=NAVY, align="center")
        b = text(s, x, 1.95, 3.05, 0.4, label, size=13, color=MUTED, align="center")
        row.extend([box, a, b])
    sections = [
        ("Fees and scholarships", 19),
        ("Academic policies", 18),
        ("Examinations", 18),
        ("Academic administration", 16),
        ("Student discipline", 11),
        ("Student facilities", 10),
        ("Student services", 8),
    ]
    chart_bits = []
    max_n = 19
    base_x, bar_w = 3.55, 7.3
    for i, (name, n) in enumerate(sections):
        y = 2.68 + i * 0.42
        lab = text(s, 0.45, y, 2.95, 0.4, name, size=13, color=INK, anchor="middle")
        track = rect(s, base_x, y + 0.08, bar_w, 0.26, RGBColor(0xE6, 0xEE, 0xF4), radius=0.12)
        fill = GREEN if n == 19 else NAVY
        bar = rect(s, base_x, y + 0.08, bar_w * n / max_n, 0.26, fill, radius=0.12)
        val = text(s, base_x + bar_w + 0.1, y, 0.6, 0.4, str(n), size=13, bold=True, color=NAVY, anchor="middle")
        chart_bits.append([lab, track, bar, val])
    band = card(s, 0.4, 5.78, 12.52, 1.15, fill=NAVY, line=None)
    bt = text(
        s,
        0.65,
        5.9,
        12.05,
        0.95,
        [
            {"text": "BSCS  150,000     ·     BSPSY  120,000     ·     BBA  100,000", "size": 18, "bold": True, "color": WHITE},
            {"text": "Fee lines the service will print. Checked at startup. Not a live accounts ledger.", "size": 14, "color": RGBColor(0xD0, 0xE2, 0xF0)},
        ],
        anchor="middle",
    )
    transition(s, "fade")
    animate(s, [[title], row, *chart_bits, [band, bt]])
    return s


def slide_tests(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    title = chrome(s, "Checked on the paths a person walks", "A failure must not sound confident", 17)
    items = [
        "Sign-in opens the matching shell",
        "Home shows this semester only",
        "A personal fact and a campus rule stay apart",
        "A spoken question uses the typed path",
        "A pending challan does not open",
        "The teacher screen and the chat agree",
        "The route does not draw through a wall",
        "A section notice stays in that section",
        "A mismatched registration is rejected",
        "The web portal matches the academic set",
    ]
    groups = []
    for i, item in enumerate(items):
        col = i // 5
        row = i % 5
        x = 0.45 + col * 6.4
        y = 1.28 + row * 1.0
        box = card(s, x, y, 6.15, 0.88)
        dot = rect(s, x + 0.18, y + 0.24, 0.4, 0.4, GREEN, radius=0.5)
        mark = text(s, x + 0.18, y + 0.26, 0.4, 0.36, "✓", size=14, bold=True, color=WHITE, align="center")
        tx = text(s, x + 0.75, y + 0.2, 5.2, 0.5, item, size=15, color=INK, anchor="middle")
        groups.append([box, dot, mark, tx])
    transition(s, "fade")
    animate(s, [[title], *groups])
    return s


def slide_future(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    title = chrome(s, "Still outside this build", "Logged, not claimed", 18)
    items = [
        ("01", "A live accounts feed", "So the challan total does not depend on the fee table shipped with the service."),
        ("02", "Floor voice in Urdu", "Chat already answers in Urdu and Roman Urdu. The walking voice is English only."),
        ("03", "More published floors", "The same nodes and paths, once an administrator publishes the next drawing."),
        ("04", "Password recovery", "A changed password still needs a manual session repair."),
    ]
    groups = []
    for i, (num, head, body) in enumerate(items):
        col = i % 2
        row = i // 2
        x = 0.45 + col * 6.4
        y = 1.4 + row * 2.5
        box = card(s, x, y, 6.15, 2.25)
        n = text(s, x + 0.3, y + 0.25, 1.2, 0.45, num, size=20, bold=True, color=GREEN)
        hd = text(s, x + 0.3, y + 0.8, 5.5, 0.45, head, size=20, bold=True, color=NAVY)
        bd = text(s, x + 0.3, y + 1.3, 5.5, 0.7, body, size=15, color=INK)
        groups.append([box, n, hd, bd])
    transition(s, "push")
    animate(s, [[title], *groups])
    return s


def slide_close(prs, img):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(s, DEEP)
    rect(s, 0, 0, 0.18, SLIDE_H, GREEN)
    icon = s.shapes.add_picture(str(img["icon"]), Inches(0.7), Inches(1.55), Inches(1.35), Inches(1.35))
    kicker = text(s, 2.3, 1.65, 8, 0.3, "LAHORE GARRISON UNIVERSITY", size=14, bold=True, color=GREEN)
    title = text(s, 2.25, 2.05, 9, 0.9, "Thank you", size=60, bold=True, color=WHITE)
    sub = text(s, 2.3, 3.1, 8, 0.5, "Questions", size=28, color=RGBColor(0xD6, 0xE6, 0xF5))
    rect(s, 2.3, 3.75, 1.8, 0.045, GREEN)
    names = text(s, 0.7, 5.15, 10, 0.45, "Abdul Rafay    ·    Pakeezah", size=22, bold=True, color=WHITE)
    meta = text(
        s,
        0.7,
        5.7,
        10,
        0.9,
        [
            {"text": "Department of Computer Science", "size": 16, "color": RGBColor(0xD0, 0xE2, 0xF0)},
            {"text": "AICC answers from the record, the handbook, or the map — or it says it cannot.", "size": 15, "color": RGBColor(0xB7, 0xCB, 0xDE)},
        ],
    )
    transition(s, "fade", "slow")
    animate(s, [[icon, kicker], [title, sub], [names, meta]])
    return s


def build():
    img = prepare_crops()
    prs = Presentation()
    prs.slide_width = Inches(SLIDE_W)
    prs.slide_height = Inches(SLIDE_H)
    prs.core_properties.title = "AICC: An AI Campus Companion"
    prs.core_properties.author = "Abdul Rafay, Pakeezah"
    prs.core_properties.subject = "Final year project, Department of Computer Science, Lahore Garrison University"
    prs.core_properties.category = "FYP presentation"

    slide_title(prs, img)
    slide_questions(prs)
    slide_gap(prs)
    slide_parts(prs)
    slide_signin(prs, img)
    slide_home(prs, img)
    slide_unibot(prs, img)
    slide_router(prs)
    slide_languages(prs)
    slide_voice(prs, img)
    slide_nav(prs, img)
    slide_day(prs, img)
    slide_admin(prs, img)
    slide_architecture(prs)
    slide_build(prs)
    slide_numbers(prs)
    slide_tests(prs)
    slide_future(prs)
    slide_close(prs, img)

    prs.save(OUT)
    print(f"saved {OUT} slides={len(prs.slides)}")


if __name__ == "__main__":
    build()
