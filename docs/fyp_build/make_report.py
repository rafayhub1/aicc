"""Build the 65-page AICC report."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import pymupdf

import report_rest
from report_body import build_body
from report_engine import Catalog, Writer, build_figures
from report_front import build_front

OUT = r"e:\FYP\docs\AICC_FYP_Documentation.pdf"
FIGS = None


def render_body(extra, leading, fig_h, shot_h):
    report_rest.EXTRA = extra
    catalog = Catalog()
    writer = Writer(catalog, leading=leading, fig_h=fig_h, shot_h=shot_h, numbered="arabic")
    build_body(writer, FIGS)
    return writer


def assemble(body, front):
    out = pymupdf.open()
    out.insert_pdf(front.pdf)
    out.insert_pdf(body.pdf)
    offset = front.pdf.page_count
    for src, rect, dest in front.links:
        out[src].insert_link(
            {
                "kind": pymupdf.LINK_GOTO,
                "from": pymupdf.Rect(*rect),
                "page": offset + dest,
                "to": pymupdf.Point(72, 64),
            }
        )
    toc = []
    for level, title, _page, index in body.cat.headings:
        if level <= 2:
            toc.append([level, title, offset + index + 1])
    out.set_toc(toc)
    out.set_metadata(
        {
            "title": "AICC: An AI Campus Companion for Academic Assistance and Campus Navigation",
            "author": "Abdul",
            "subject": "Final year project report, Department of Computer Science, Lahore Garrison University",
        }
    )
    return out


def main():
    global FIGS
    FIGS = build_figures()
    # The first full build was 66 pages at extra=24, leading=16.4.
    # Drop a few closing notes so the body lands on 53 pages (12 + 53 = 65).
    extra, leading, fig_h, shot_h = 18, 16.2, 168, 206
    body = front = None
    total = 0
    for _ in range(4):
        body = render_body(extra, leading, fig_h, shot_h)
        front = build_front(body.cat)
        total = front.pdf.page_count + body.pdf.page_count
        print(
            f"extra={extra} leading={leading} fig={fig_h} shot={shot_h} "
            f"front={front.pdf.page_count} body={body.pdf.page_count} total={total}",
            flush=True,
        )
        if total == 65:
            break
        if total > 65:
            extra = max(0, extra - (total - 65) * 3)
            shot_h = max(170, shot_h - 8)
        else:
            extra = min(len(report_rest.NOTES), extra + (65 - total) * 3)
            shot_h += 8
    out = assemble(body, front)
    out.save(OUT, garbage=4, deflate=True)
    print("saved", OUT, "pages", out.page_count)


if __name__ == "__main__":
    main()
