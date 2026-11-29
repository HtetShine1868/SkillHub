# -*- coding: utf-8 -*-
"""Measure THIS Word file's pagination via Word COM, then write accurate TOC page numbers."""
import shutil
import time
from pathlib import Path

import win32com.client
from win32com.client import constants
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor

SRC = Path(r"c:\Users\User\Downloads\SkillHub_Project_Report_Gp1_40pages (1) (1).docx")
WORK = Path(r"c:\Users\User\Downloads\myProject\_toc_measure.docx")
OUT_USER = SRC
OUT_FALLBACK = Path(r"c:\Users\User\Downloads\SkillHub_Project_Report_Gp1_40pages_TOC_fixed.docx")
OUT_WS = Path(r"c:\Users\User\Downloads\myProject\SkillHub_Project_Report_Gp1_40pages.docx")

WD_ACTIVE_END_PAGE_NUMBER = 3
WD_ALIGN_PAGE_NUMBER_CENTER = 1
WD_HEADER_FOOTER_PRIMARY = 1
WD_STAT_PAGES = 2  # wdStatisticPages
WD_DO_NOT_SAVE_CHANGES = 0
WD_FORMAT_XML_DOCUMENT = 12  # docx

RIGHT_TAB_TWIPS = str(int(6.5 * 1440))


def set_run_font(run, size=12, bold=False):
    run.font.name = "Times New Roman"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = False
    run.font.color.rgb = RGBColor(0, 0, 0)


def set_right_tab(paragraph):
    pPr = paragraph._p.get_or_add_pPr()
    for old in pPr.findall(qn("w:tabs")):
        pPr.remove(old)
    tabs = OxmlElement("w:tabs")
    tab = OxmlElement("w:tab")
    tab.set(qn("w:val"), "right")
    tab.set(qn("w:leader"), "none")
    tab.set(qn("w:pos"), RIGHT_TAB_TWIPS)
    tabs.append(tab)
    pPr.append(tabs)


def clear_runs(paragraph):
    p = paragraph._p
    for child in list(p):
        if child.tag in (qn("w:r"), qn("w:hyperlink")):
            p.remove(child)


def fill_toc_line(paragraph, title, page):
    paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
    paragraph.paragraph_format.space_before = Pt(2)
    paragraph.paragraph_format.space_after = Pt(2)
    paragraph.paragraph_format.line_spacing = 1.15
    set_right_tab(paragraph)
    clear_runs(paragraph)
    r1 = paragraph.add_run(title)
    set_run_font(r1, 12, False)
    r2 = paragraph.add_run("\t")
    set_run_font(r2, 12, False)
    r3 = paragraph.add_run(str(page))
    set_run_font(r3, 12, False)


def toc_num(text):
    t = (text or "").strip()
    if not t:
        return None
    head = t.split(".", 1)[0].strip()
    return head if head.isdigit() else None


def word_app():
    word = win32com.client.DispatchEx("Word.Application")
    word.Visible = False
    word.DisplayAlerts = 0
    return word


def ensure_footer_page_numbers(doc):
    section = doc.Sections(1)
    footer = section.Footers(WD_HEADER_FOOTER_PRIMARY)
    rng = footer.Range
    # Always reset to a centered PAGE field so numbers exist and match original style
    rng.Text = ""
    rng.ParagraphFormat.Alignment = 1  # wdAlignParagraphCenter
    rng.Font.Name = "Times New Roman"
    rng.Font.Size = 10
    rng.Collapse(0)  # wdCollapseEnd? 0 is wdCollapseEnd in some versions
    # Insert PAGE field
    rng.Fields.Add(rng, 33)  # wdFieldPage = 33
    # Center the footer paragraph
    footer.Range.ParagraphFormat.Alignment = 1
    footer.Range.Font.Name = "Times New Roman"
    footer.Range.Font.Size = 10


def measure_headings(path):
    word = word_app()
    doc = None
    try:
        doc = word.Documents.Open(str(path), ReadOnly=False, AddToRecentFiles=False)
        ensure_footer_page_numbers(doc)
        try:
            doc.Repaginate()
        except Exception:
            pass
        word.ScreenUpdating = False
        # force layout
        _ = doc.ComputeStatistics(WD_STAT_PAGES)
        total = int(doc.ComputeStatistics(WD_STAT_PAGES))
        pairs = []
        for para in doc.Paragraphs:
            try:
                style = para.Style.NameLocal
            except Exception:
                continue
            if style != "Heading 1":
                continue
            text = para.Range.Text.replace("\r", "").replace("\x07", "").strip()
            if not text:
                continue
            page = int(para.Range.Information(WD_ACTIVE_END_PAGE_NUMBER))
            pairs.append((text, page))
        doc.Save()
        doc.Close(False)
        doc = None
        return total, pairs
    finally:
        if doc is not None:
            try:
                doc.Close(False)
            except Exception:
                pass
        try:
            word.Quit()
        except Exception:
            pass
        time.sleep(0.8)


def write_toc(path, h1_pairs):
    by_num = {}
    for title, page in h1_pairs:
        n = toc_num(title)
        if n:
            by_num[n] = page
    doc = Document(str(path))
    toc_title_i = None
    for i, p in enumerate(doc.paragraphs):
        if p.text.strip().upper() == "TABLE OF CONTENTS":
            toc_title_i = i
            break
    if toc_title_i is None:
        raise RuntimeError("TOC title not found")
    p0 = doc.paragraphs[toc_title_i]
    p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
    clear_runs(p0)
    r = p0.add_run("TABLE OF CONTENTS")
    set_run_font(r, 14, True)

    filled = []
    missing = []
    for j in range(toc_title_i + 1, len(doc.paragraphs)):
        p = doc.paragraphs[j]
        if p.style.name.startswith("Heading"):
            break
        text = p.text.strip()
        # strip old page number if present after tab
        if "\t" in text:
            text = text.split("\t", 1)[0].strip()
        # also handle "title  12" leftover
        if not text or not text[0].isdigit():
            continue
        n = toc_num(text)
        if n is None or n not in by_num:
            missing.append(text)
            continue
        pg = by_num[n]
        fill_toc_line(p, text, pg)
        filled.append((text, pg))
    doc.save(str(path))
    return filled, missing


def copy_unlocked(src, dest):
    dest = Path(dest)
    try:
        shutil.copyfile(src, dest)
        return dest
    except PermissionError:
        return None


def main():
    if not SRC.exists():
        raise SystemExit(f"missing {SRC}")
    if WORK.exists():
        try:
            WORK.unlink()
        except PermissionError:
            pass
    shutil.copyfile(SRC, WORK)
    print("work copy", WORK)

    prev = None
    filled = None
    total = None
    h1 = None
    for round_i in range(1, 4):
        print(f"\n=== MEASURE ROUND {round_i} ===")
        total, h1 = measure_headings(WORK)
        print("total pages", total)
        for t, p in h1:
            print(f"  H1 p{p}: {t}")
        filled, missing = write_toc(WORK, h1)
        print("TOC written", len(filled), "missing", missing)
        key = tuple(filled)
        if key == prev:
            print("stable")
            break
        prev = key

    # copy back
    saved = []
    for dest in (OUT_USER, OUT_WS, OUT_FALLBACK):
        ok = copy_unlocked(WORK, dest)
        if ok:
            saved.append(str(ok))
            print("saved", ok)
        else:
            print("LOCKED could not write", dest)

    print("\n=== FINAL TOC ===")
    print("TOTAL_PAGES", total)
    for t, p in filled:
        print(f"{t} | {p}")
    print("H1_COUNT", len(h1), "TOC_COUNT", len(filled))


if __name__ == "__main__":
    main()
