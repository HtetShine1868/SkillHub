# -*- coding: utf-8 -*-
"""Add right-aligned TOC page numbers to SkillHub Word reports."""
from copy import deepcopy
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor, Twips

# Condensed PDF TOC (42-page report)
NAME_TO_PAGE = {
    "introduction": 3,
    "problem statement": 4,
    "project objectives": 5,
    "scope of the project": 6,
    "technologies used": 7,
    "system overview": 10,
    "system architecture": 11,
    "user roles and responsibilities": 12,
    "main system workflow": 14,
    "module 1 - account and access": 15,
    "module 2 - career guidance": 16,
    "module 3 - skills check and skill profile": 18,
    "module 4 - personal roadmap": 19,
    "module 5 - courses and lessons": 21,
    "module 6 - learning support (ai helper and messaging)": 23,
    "module 7 - progress, certificates, and badges": 24,
    "module 8 - skill exchange": 26,
    "module 9 - instructor system": 27,
    "module 10 - admin system": 29,
    "entity relationship (er) design": 30,
    "system flowchart": 33,
    "how all modules connect": 36,
    "detailed use case scenarios": 37,
    "features summary by role": 38,
    "expected benefits": 39,
    "testing and validation approach": 40,
    "limitations and future improvements": 40,
    "conclusion": 41,
    "references / tools summary": 42,
}

RIGHT_TAB_TWIPS = str(int(6.5 * 1440))  # 1" margins on Letter


def chapter_key(text):
    t = (text or "").strip()
    if "." in t[:4]:
        t = t.split(".", 1)[1].strip()
    return t.lower()


def page_for(text):
    return NAME_TO_PAGE.get(chapter_key(text))


def set_run_font(run, size=12, bold=False):
    run.font.name = "Times New Roman"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = False
    run.font.color.rgb = RGBColor(0, 0, 0)


def set_right_tab(paragraph, pos_twips=RIGHT_TAB_TWIPS):
    pPr = paragraph._p.get_or_add_pPr()
    for old in pPr.findall(qn("w:tabs")):
        pPr.remove(old)
    tabs = OxmlElement("w:tabs")
    tab = OxmlElement("w:tab")
    tab.set(qn("w:val"), "right")
    tab.set(qn("w:leader"), "none")
    tab.set(qn("w:pos"), pos_twips)
    tabs.append(tab)
    pPr.append(tabs)


def clear_runs(paragraph):
    p = paragraph._p
    for child in list(p):
        if child.tag == qn("w:r") or child.tag == qn("w:hyperlink"):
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


def patch_docx(path):
    path = Path(path)
    doc = Document(str(path))
    paras = doc.paragraphs
    # Find TOC block: title then numbered chapter lines until Heading 1
    toc_title_i = None
    for i, p in enumerate(paras):
        if p.text.strip().upper() == "TABLE OF CONTENTS":
            toc_title_i = i
            break
    if toc_title_i is None:
        raise SystemExit(f"No TOC title in {path}")

    p0 = paras[toc_title_i]
    p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
    clear_runs(p0)
    r = p0.add_run("TABLE OF CONTENTS")
    set_run_font(r, 14, True)

    filled = []
    for j in range(toc_title_i + 1, len(paras)):
        p = paras[j]
        if p.style.name.startswith("Heading"):
            break
        text = p.text.strip()
        if not text:
            continue
        if not text[0].isdigit():
            continue
        pg = page_for(text)
        if pg is None:
            print("WARN no page for", repr(text))
            continue
        fill_toc_line(p, text, pg)
        filled.append((text, pg))

    doc.save(str(path))
    return filled


def try_save_copy(src, dest):
    dest = Path(dest)
    if dest.resolve() == Path(src).resolve():
        return True, dest
    try:
        Document(str(src)).save(str(dest))
        return True, dest
    except PermissionError:
        return False, dest


def main():
    targets = [
        Path(r"c:\Users\User\Downloads\SkillHub_Project_Report_Gp1_40pages (1).docx"),
        Path(r"c:\Users\User\Downloads\SkillHub_Project_Report_Gp1_40pages.docx"),
        Path(r"c:\Users\User\Downloads\myProject\SkillHub_Project_Report_Gp1_40pages.docx"),
    ]
    fallback = Path(r"c:\Users\User\Downloads\SkillHub_Project_Report_Gp1_40pages_TOC.docx")
    results = []
    for t in targets:
        if not t.exists():
            print("skip missing", t)
            continue
        try:
            filled = patch_docx(t)
            results.append((str(t), filled, None))
            print("OK", t.name, "entries", len(filled))
        except PermissionError:
            # save to fallback from a temp patched in-memory... reopen from other copy
            print("LOCKED", t)
            results.append((str(t), None, "locked"))
        except Exception as e:
            print("ERR", t, type(e), e)
            results.append((str(t), None, str(e)))

    # If the named (1) file failed, write fallback
    named = targets[0]
    named_res = next((r for r in results if r[0] == str(named)), None)
    if named_res and named_res[1] is None:
        # try patch into fallback using a copy of the locked file... can't read if locked
        alt = targets[1] if targets[1].exists() else None
        if alt:
            import shutil
            shutil.copyfile(alt, fallback)
            filled = patch_docx(fallback)
            print("FALLBACK", fallback, len(filled))

    # reprint sample from named or first success
    for path, filled, err in results:
        if filled:
            print("SAMPLE from", path)
            for row in filled[:3] + filled[-3:]:
                print(" ", row)
            break


if __name__ == "__main__":
    main()
