import pymupdf
from pathlib import Path
new = pymupdf.open(r"c:\Users\User\Downloads\SkillHub_Project_Report_Gp1_40pages.pdf")
out = Path(r"c:\Users\User\Downloads\myProject\style_preview")
for pi in [1, 16, 30, 32, 41]:
    pix = new[pi].get_pixmap(matrix=pymupdf.Matrix(1.3, 1.3), alpha=False)
    pix.save(str(out / f"new_p{pi+1:02d}.png"))
    t = new[pi].get_text()[:180].replace("\n", " / ")
    print(pi+1, "imgs", len(new[pi].get_images()), t.encode("ascii","replace").decode()[:160])
