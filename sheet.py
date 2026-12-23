import json, os, datetime
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill, Alignment

HEAD = ["تاريخ الإضافة", "النوع", "المسمى", "الشركة", "المكان", "تاريخ الإعلان", "رابط التقديم", "قدمت؟"]
with open("jobs.json", encoding="utf-8") as f:
    jobs = json.load(f)["jobs"]

if os.path.exists("jobs.xlsx"):
    wb = load_workbook("jobs.xlsx")
    ws = wb.active
else:
    wb = Workbook()
    ws = wb.active
    ws.title = "Jobs"
    ws.sheet_view.rightToLeft = True
    ws.append(HEAD)
    for c in ws[1]:
        c.font = Font(name="Arial", bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor="5B2BD6")
        c.alignment = Alignment(horizontal="center")
    for col, width in zip("ABCDEFGH", (15, 10, 50, 28, 24, 15, 16, 10)):
        ws.column_dimensions[col].width = width
    ws.freeze_panes = "A2"

seen = {row[6].hyperlink.target for row in ws.iter_rows(min_row=2) if row[6].hyperlink}
today = datetime.date.today().isoformat()
added = 0
for j in jobs:
    if j["url"] in seen:
        continue
    seen.add(j["url"])
    ws.append([today, "تدريب" if j["type"] == "train" else "وظيفة", j["title"], j["company"],
               j["location"], j["date"], "افتح الإعلان", ""])
    for c in ws[ws.max_row]:
        c.font = Font(name="Arial")
        if c.data_type == "f":  # text from the job board must never run as a formula
            c.data_type = "s"
    link = ws.cell(ws.max_row, 7)
    link.hyperlink = j["url"]
    link.font = Font(name="Arial", color="0563C1", underline="single")
    added += 1

ws.auto_filter.ref = f"A1:H{ws.max_row}"
wb.save("jobs.xlsx")
print(added, "new rows,", ws.max_row - 1, "total")
