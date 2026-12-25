"""Draws assets/progress.svg from your GitHub contribution calendar."""
import datetime as dt, json, os, urllib.request

def fetch(user, token):
    q = ("query($u:String!){user(login:$u){contributionsCollection{contributionCalendar"
         "{totalContributions weeks{contributionDays{date contributionCount}}}}}}")
    req = urllib.request.Request("https://api.github.com/graphql",
        json.dumps({"query": q, "variables": {"u": user}}).encode(),
        {"Authorization": f"bearer {token}"})
    data = json.load(urllib.request.urlopen(req, timeout=30))
    if data.get("errors"):
        raise SystemExit(data["errors"])
    cal = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    days = [(d["date"], d["contributionCount"]) for w in cal["weeks"] for d in w["contributionDays"]]
    return cal["totalContributions"], days

def streaks(days):
    best = run = 0
    for _, n in days:
        run = run + 1 if n else 0
        best = max(best, run)
    # an empty today does not break the streak until the day is over
    tail = days[:-1] if days and days[-1][1] == 0 else days
    current = 0
    for _, n in reversed(tail):
        if not n:
            break
        current += 1
    return current, best

def render(total, days):
    current, best = streaks(days)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 250" font-family="Georgia,serif">',
           '<rect width="600" height="250" rx="14" fill="#2b0b0f"/>']
    for x, value, label in ((100, current, "day streak"), (300, best, "best streak this year"),
                            (500, total, "contributions this year")):
        out.append(f'<text x="{x}" y="58" text-anchor="middle" font-size="36" fill="#ffd9a0">{value}</text>'
                   f'<text x="{x}" y="82" text-anchor="middle" font-size="14" fill="#f6e7d3">{label}</text>')
    recent = days[-26 * 7:]
    if recent:
        offset = (dt.date.fromisoformat(recent[0][0]).weekday() + 1) % 7
        for i, (date, n) in enumerate(recent):
            col, row = divmod(i + offset, 7)
            colour = "#4a171c" if not n else "#9d2a20" if n < 3 else "#e0522a" if n < 7 else "#ffc77d"
            out.append(f'<rect x="{34 + col * 20}" y="{102 + row * 19}" width="15" height="14" rx="3" '
                       f'fill="{colour}"><title>{date}: {n}</title></rect>')
    return "".join(out) + "</svg>"

if __name__ == "__main__":
    total, days = fetch(os.environ["GH_USER"], os.environ["GH_TOKEN"])
    with open("assets/progress.svg", "w") as f:
        f.write(render(total, days))
