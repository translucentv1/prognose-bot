"""Zählt die Fragen der laufenden MiniBench-Runde und sucht die nächste. Zeigt keine Prognosen, sendet nichts."""
import os, time, requests

H = {"Authorization": "Token " + os.environ["METACULUS_TOKEN"]}


def get(path, **p):
    time.sleep(2)
    r = requests.get("https://www.metaculus.com/api/" + path, headers=H, timeout=60, params=p)
    print("OUT http", path, r.status_code)
    return r.json() if r.ok else {}


for slug in ("minibench", "minibench-2026-12-28", "minibench-2027-01-11", "minibench-2027-01-18"):
    t = get(f"projects/tournaments/{slug}/")
    print("OUT", {k: t.get(k) for k in ("id", "name", "slug", "start_date", "close_date", "forecasting_end_date", "questions_count")})
posts = get("posts/", tournaments="minibench", limit=100).get("results", [])
qs = [p["question"] for p in posts if p.get("question")]
print("OUT Fragen", len(qs), "davon mit unserer Prognose", sum(bool((q.get("my_forecasts") or {}).get("latest")) or bool((q.get("my_forecasts") or {}).get("history")) for q in qs))
print("OUT Status", {s: sum(q["status"] == s for q in qs) for s in {q["status"] for q in qs}}, "letzter Schluss", max(q["scheduled_close_time"] for q in qs) if qs else None)
