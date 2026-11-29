import pymupdf
doc = pymupdf.open(r"c:\Users\User\Downloads\SkillHub_Project_Report (Gp1).pdf")
page = doc[9]
print("drawings", len(page.get_drawings()))
for i, d in enumerate(page.get_drawings()[:15]):
    print(i, "fill", d.get("fill"), "color", d.get("color"), "width", d.get("width"), "rect", d.get("rect"), "items", d.get("items")[:2])
