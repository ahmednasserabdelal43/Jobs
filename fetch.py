import json, os, re, urllib.request, datetime

KEY = os.environ["JOOBLE_KEY"]
PLACES = ["Egypt", "Saudi Arabia", "United Arab Emirates", "Qatar", "Kuwait", "Oman", "Bahrain", "Jordan", "Morocco", "Iraq"]
WANT = re.compile(r"\bsoc\b|cyber|security (analyst|operations|monitoring|engineer|specialist|officer|administrator|consultant)|أمن (المعلومات|سيبراني|الشبكات)|الأمن السيبراني|information security|network security|incident response|blue team", re.I)
SKIP = re.compile(r"senior|\bsr\b|lead|manager|head|director|principal|architect|\bl3\b|tier ?3|sales|guard", re.I)
TRAIN = re.compile(r"\bintern(ship)?\b|trainee|training program", re.I)

jobs, ok = {}, 0
# One keyword per day saves the API quota; jobs.xlsx keeps everything found on earlier days.
KEYWORDS = ["SOC analyst", "cyber security", "information security", "network security", "security operations"]
today_kw = KEYWORDS[datetime.date.today().toordinal() % len(KEYWORDS)]
searches = [(today_kw, p) for p in PLACES] + [("cyber security internship", ""), ("SOC intern", "")]
for keywords, place in searches:
    body = json.dumps({"keywords": keywords, "location": place}).encode()
    req = urllib.request.Request(f"https://jooble.org/api/{KEY}", body, {"Content-Type": "application/json"})
    try:
        result = json.load(urllib.request.urlopen(req, timeout=30))
        ok += 1
    except Exception as e:
        print("failed:", keywords, place, type(e).__name__)
        continue
    for j in result.get("jobs", []):
        title = re.sub("<.*?>", "", j.get("title", ""))
        if not WANT.search(title) or SKIP.search(title):
            continue
        kind = "train" if TRAIN.search(title) else "job"
        if kind == "job" and not place:
            continue
        jobs[j["link"]] = {"title": title, "company": j.get("company", ""), "location": j.get("location", ""),
                           "url": j["link"], "date": j.get("updated", "")[:10], "type": kind}

if not ok:
    raise SystemExit("All requests failed; keeping the old jobs.json")
out = {"updated": datetime.date.today().isoformat(), "jobs": sorted(jobs.values(), key=lambda x: x["date"], reverse=True)}
with open("jobs.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print(len(jobs), "jobs")
