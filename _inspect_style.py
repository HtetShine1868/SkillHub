# -*- coding: utf-8 -*-
import pymupdf
from pathlib import Path

doc = pymupdf.open(r"c:\Users\User\Downloads\SkillHub_Project_Report (Gp1).pdf")
out = Path(r"c:\Users\User\Downloads\myProject\style_preview")
out.mkdir(exist_ok=True)

# render a few original pages
for pi in [0, 1, 2, 9, 13, 23, 27, 44, 47]:
    page = doc[pi]
    pix = page.get_pixmap(matrix=pymupdf.Matrix(1.4, 1.4), alpha=False)
    pix.save(str(out / f"orig_p{pi+1:02d}.png"))
    print("saved", pi + 1)

# margins
for pi in [0, 2, 9, 23]:
    page = doc[pi]
    d = page.get_text("dict")
    xs, ys, ye = [], [], []
    for b in d["blocks"]:
        if b.get("type") != 0:
            continue
        for l in b["lines"]:
            for s in l["spans"]:
                if not s["text"].strip():
                    continue
                xs.append(s["bbox"][0])
                ys.append(s["bbox"][1])
                ye.append(s["bbox"][3])
    print(f"page {pi+1} xmin={min(xs):.1f} xmax={max(s['bbox'][2] for b in d['blocks'] if b.get('type')==0 for l in b['lines'] for s in l['spans'] if s['text'].strip()):.1f} ymin={min(ys):.1f} ymax={max(ye):.1f}")

# dump detailed layout page 1 and 3
log = Path(r"c:\Users\User\Downloads\myProject\_style_dump.txt")
with log.open("w", encoding="utf-8") as f:
    for pi in [0, 2, 9, 13, 23]:
        page = doc[pi]
        f.write(f"\n\n===== PAGE {pi+1} =====\n")
        d = page.get_text("dict")
        n = 0
        for b in d["blocks"]:
            if b.get("type") != 0:
                f.write(f"IMG block bbox={b.get('bbox')}\n")
                continue
            for l in b["lines"]:
                parts = []
                for s in l["spans"]:
                    parts.append(
                        f"{s['font']}|sz={s['size']:.1f}|x={s['bbox'][0]:.1f}|y={s['bbox'][1]:.1f}|w={s['bbox'][2]-s['bbox'][0]:.1f}|{s['text']}"
                    )
                f.write(" || ".join(parts) + "\n")
                n += 1
print("wrote dump")
