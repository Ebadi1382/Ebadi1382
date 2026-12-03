from collections import defaultdict
from pathlib import Path
import json,re
from lxml import html
qa=Path(__file__).parent
doc=html.parse(str(qa/"calendar.html"))
tips={t.get("for"): " ".join(t.text_content().split()) for t in doc.xpath("//tool-tip[@for]")}
levels=["NONE","FIRST_QUARTILE","SECOND_QUARTILE","THIRD_QUARTILE","FOURTH_QUARTILE"]
weeks=defaultdict(list)
for td in doc.xpath("//td[@data-date][@data-level]"):
    week=int(td.get("data-ix"))
    count_text=re.match(r"^(No|[\d,]+) contributions? on ",tips[td.get("id")]).group(1)
    count=0 if count_text=="No" else int(count_text.replace(",",""))
    level=int(td.get("data-level"))
    assert (count==0) == (level==0)
    weeks[week].append({"date":td.get("data-date"),"contributionCount":count,"contributionLevel":levels[level]})
data=[{"contributionDays":sorted(days,key=lambda d:d["date"])} for _,days in sorted(weeks.items())]
days=[day for week in data for day in week["contributionDays"]]
assert len({d["date"] for d in days})==len(days) and len(days)>=365
total=sum(d["contributionCount"] for d in days)
assert total>0
print("GitHub calendar:",len(days),"days,",total,"contributions,",days[0]["date"],"to",days[-1]["date"])
(qa/"calendar.json").write_text(json.dumps(data),encoding="utf-8")
(qa/"maze-generator.mjs").write_bytes((qa/"maze-generator.cjs").read_bytes())
