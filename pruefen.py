import os, time, requests
H = {"Authorization": "Token " + os.environ["METACULUS_TOKEN"]}
def get(path, **p):
    time.sleep(2.5)
    return requests.get("https://www.metaculus.com/api/" + path, headers=H, timeout=60, params=p)
for pid in (33131, 33066, 33013, 32917, 33016):
    r = get(f"leaderboards/project/{pid}/"); j = r.json() if r.ok else []
    for lb in (j if isinstance(j, list) else [j])[:1]:
        e = [y for y in lb.get("entries", []) if y.get("user")]
        pr = [(y["rank"], y["user"]["username"][:18], bool(y["user"]["is_bot"]), round(y["score"]), y["contribution_count"], round(y["prize"])) for y in e if y.get("prize")]
        print("OUT", lb["project_name"], lb.get("score_type"), "teilnehmer", len(e), "bots", sum(bool(y["user"]["is_bot"]) for y in e), "bezahlt", len(pr), "davon bots", sum(p[2] for p in pr), "final", lb.get("finalized"))
        print("OUT   ", pr[:6], pr[-4:])
        print("OUT   metac", [(y["rank"], y["user"]["username"], round(y["score"]), y["contribution_count"]) for y in e if y["user"]["username"].startswith("metac-")][:8])
ps = get("posts/", tournaments="market-pulse-26q4", statuses="open,closed,resolved", limit=30).json()["results"]
for x in ps[:12]:
    g = x.get("group_of_questions") or {}
    q = (g.get("questions") or [{}])
    print("OUT frage", x["title"][:90], len(q), q[0].get("type"), str(q[0].get("open_time"))[:10], str(q[0].get("scheduled_close_time"))[:10], str(q[-1].get("scheduled_close_time"))[:10], q[0].get("default_score_type"), q[0].get("status"))
for slug in ("market-pulse-27q1", "spring-futureeval-2027", "fall-futureeval-2026"):
    r = get(f"projects/tournaments/{slug}/"); print("OUT", slug, r.status_code, {k: r.json().get(k) for k in ("id", "start_date", "forecasting_end_date", "close_date", "prize_pool")} if r.ok else "")
