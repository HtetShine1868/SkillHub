import pymupdf
from pathlib import Path

new = pymupdf.open(r"c:\Users\User\Downloads\SkillHub_Project_Report_Gp1_40pages.pdf")
out = Path(r"c:\Users\User\Downloads\myProject\style_preview")
print("pages", new.page_count, "size", new[0].rect)

# fonts
fonts=set()
for i in [0,2,min(8,new.page_count-1), min(14,new.page_count-1)]:
    d=new[i].get_text("dict")
    for b in d["blocks"]:
        if b.get("type")!=0: continue
        for l in b["lines"]:
            for s in l["spans"]:
                fonts.add((s["font"], round(s["size"],1), s.get("color")))
print("fonts:")
for f in sorted(fonts, key=lambda x: (-x[1], x[0])):
    print(" ", f)

for pi in [0, 2, 8, 14]:
    pix = new[pi].get_pixmap(matrix=pymupdf.Matrix(1.35, 1.35), alpha=False)
    pix.save(str(out / f"new_p{pi+1:02d}.png"))
    print("saved new", pi+1)

print("images", sum(len(p.get_images()) for p in new))
# last page preview
pix = new[-1].get_pixmap(matrix=pymupdf.Matrix(1.2, 1.2), alpha=False)
pix.save(str(out / "new_last.png"))
