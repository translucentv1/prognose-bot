"""Liest die öffentliche Rangliste der letzten MiniBench-Runde. Sendet nichts."""
import json, os, statistics, time, requests

H = {"Authorization": "Token " + os.environ["METACULUS_TOKEN"]}


def get(path, **p):
    time.sleep(2)
    r = requests.get("https://www.metaculus.com/api/" + path, headers=H, timeout=60, params=p)
    print("OUT http", path, r.status_code)
    return r.json() if r.ok else {}


t = get("projects/tournaments/minibench-2026-12-14/")
print("OUT", {k: t.get(k) for k in ("id", "name", "start_date", "close_date", "forecasting_end_date", "prize_pool", "score_type", "questions_count")})
d = get(f"leaderboards/project/{t.get('id')}/")
for lb in d if isinstance(d, list) else [d]:
    e = [x for x in lb.get("entries", []) if x.get("user")]
    print("OUT ==", {k: v for k, v in lb.items() if k != "entries" and not isinstance(v, (list, dict))}, "n", len(e))
    for x in sorted(e, key=lambda x: -(x["score"] or 0)):
        if x.get("prize") or x["user"]["username"].startswith("metac-claude"):
            print("OUT", x["rank"], x["user"]["username"], round(x["score"], 1), x["contribution_count"], round(x["coverage"] or 0, 1), x.get("prize") and round(x["prize"]), x["excluded"])
    s = sorted((x["score"] for x in e), reverse=True)
    if s: print("OUT quantile", [round(v) for v in statistics.quantiles(s, n=20)])
    r = [x["score"] for x in e if (x["contribution_count"] or 0) >= 55]
    if len(r) > 2: print("OUT ab 55 Fragen", len(r), [round(v) for v in statistics.quantiles(r, n=20)])
posts = get("posts/", tournaments="minibench-2026-12-14", limit=100, with_cp="true").get("results", [])
print("OUT posts", len(posts))
for p in posts:
    q = p.get("question") or {}
    print("OUT q", q.get("id"), q.get("status"), q.get("open_time"), q.get("scheduled_close_time"), q.get("spot_scoring_time"), q.get("resolution"))
if posts:
    q = posts[0]["question"]
    print("OUT felder", {k: str(v)[:200] for k, v in q.items() if k not in ("description", "resolution_criteria", "fine_print")})
