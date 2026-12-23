import os, requests
H = {"Authorization": "Token " + os.environ["METACULUS_TOKEN"]}
B = "https://www.metaculus.com/api/"
K = ("id", "slug", "name", "start_date", "close_date", "forecasting_end_date", "prize_pool", "questions_count", "posts_count", "is_ongoing", "user_permission")
r = requests.get(B + "projects/tournaments/minibench/", headers=H, timeout=30)
print("OUT", r.status_code, {k: r.json().get(k) for k in K} if r.ok else "")
r = requests.get(B + "projects/tournaments/", headers=H, timeout=30)
d = r.json(); d = d if isinstance(d, list) else d.get("results", [])
for t in d:
    if any(w in (str(t.get("name")) + str(t.get("slug"))).lower() for w in ("bench", "futureeval", "bot", "pulse")):
        print("OUT", {k: t.get(k) for k in K})
for s in ("open", "upcoming", "closed"):
    r = requests.get(B + "posts/", headers=H, timeout=30, params={"tournaments": "minibench", "statuses": s, "limit": 100})
    p = [(x.get("question") or {}) for x in (r.json().get("results", []) if r.ok else [])]
    print("OUT posts", s, r.status_code, len(p), sorted(q.get("open_time") or "" for q in p)[:1], sorted(q.get("scheduled_close_time") or "" for q in p)[-1:])
