from datetime import date

WEIGHT = {"Easy": 1, "Medium": 2, "Hard": 3}

def make_plan(subjects, hours, studied={}):
    today = date.today()
    rows = []
    for s in subjects:
        days = (s["exam_date"] - today).days
        if days < 0:
            continue
        score = WEIGHT[s["difficulty"]] / (days + 1)
        score /= 1 + studied.get(s["name"], 0) / 10   # আগে পড়লে priority কমে
        rows.append({**s, "days_left": days, "score": score})

    total = sum(r["score"] for r in rows)
    for r in rows:
        r["study_hours"] = round(hours * r["score"] / total, 1)
        r["score"] = round(r["score"], 3)

    return sorted(rows, key=lambda r: r["score"], reverse=True)