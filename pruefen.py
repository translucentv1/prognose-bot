import os, re, time, requests
H = {"Authorization": "Token " + os.environ["METACULUS_TOKEN"]}
def get(path, **p):
    time.sleep(3)
    return requests.get("https://www.metaculus.com/api/" + path, headers=H, timeout=60, params=p)
d = get("projects/tournaments/", show_on_homepage="false").json(); d = d if isinstance(d, list) else d.get("results", [])
print("OUT anzahl", len(d))
for t in d:
    if t.get("is_ongoing") and float(t.get("prize_pool") or 0) > 0:
        x = get(f"projects/tournaments/{t['id']}/").json()
        txt = re.sub(r"\s+", " ", (x.get("description") or "") + " " + (x.get("instructions") or ""))
        hits = [txt[max(0, m.start() - 120):m.start() + 200] for m in re.finditer(r"\bbots?\b", txt)][:3]
        print("OUT", t["id"], t.get("slug"), t["name"], t["prize_pool"], str(t.get("start_date"))[:10], str(t.get("forecasting_end_date"))[:10], str(t.get("close_date"))[:10], t["questions_count"], "ausschluss", x.get("bot_leaderboard_status"), hits)
for pid in list(range(33205, 33229)) :
    r = get(f"leaderboards/project/{pid}/")
    j = r.json() if r.ok else []
    for lb in (j if isinstance(j, list) else [j])[:1]:
        e = [y for y in lb.get("entries", []) if y.get("user")]
        if "mini" in (lb.get("project_name") or "").lower():
            pr = [round(y["prize"]) for y in e if y.get("prize")]
            cc = [(y["rank"], round(y["score"]), y["contribution_count"]) for y in e if y["user"]["username"] in ("metac-claude-code-latest", "metac-agent-claude-opus-5-5", "metac-autocast")]
            print("OUT mini", pid, lb.get("finalized"), len(e), len(pr), pr[:10], pr[-3:], cc)
