"""Prüft nur, ob Metaculus unsere Prognosen gespeichert hat. Zeigt keine Inhalte und keinen Kontonamen."""
import os, time, requests

H = {"Authorization": "Token " + os.environ["METACULUS_TOKEN"]}


def get(path, **p):
    time.sleep(1.2)
    r = requests.get("https://www.metaculus.com/api/" + path, headers=H, timeout=60, params=p)
    if not r.ok: print("OUT http", path.split("?")[0][:20], r.status_code)
    return r.json() if r.ok else {}


me = get("users/me/")["id"]
posts = get("posts/", tournaments="minibench", limit=100)["results"]
saved = late = 0
for p in posts:
    q = get(f"posts/{p['id']}/").get("question") or {}
    h = (q.get("my_forecasts") or {}).get("history") or []
    saved += bool(h)
    late += bool(h) and h[0]["start_time"] > __import__("datetime").datetime.fromisoformat(q["scheduled_close_time"].replace("Z", "+00:00")).timestamp()
print("OUT Fragen", len(posts), "gespeichert", saved, "erst nach Schluss", late)
print("OUT mit Filter forecaster_id", get("posts/", tournaments="minibench", forecaster_id=me, limit=100).get("count"))
d = get("leaderboards/project/33234/")
for lb in d if isinstance(d, list) else [d]:
    e = lb.get("entries", [])
    mine = [x for x in e if (x.get("user") or {}).get("id") == me]
    print("OUT Rangliste", len(e), "wir dabei", bool(mine), mine and mine[0]["contribution_count"])
