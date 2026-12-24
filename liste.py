"""Sucht offene Fragen, bei denen die Metaculus-API die Gemeinschaftsprognose mitliefert. Sendet nichts."""
import collections, json, os, time, requests

H = {"Authorization": "Token " + os.environ["METACULUS_TOKEN"]}
seen, count = set(), collections.Counter()
for page in range(40):
    r = requests.get("https://www.metaculus.com/api/posts/", headers=H, timeout=60, params=dict(
        statuses="open", with_cp="true", forecast_type="binary", order_by="-forecasts_count", limit=100, offset=page * 100))
    if not r.ok:
        print("OUT fehler", r.status_code, r.text[:200]); time.sleep(20); continue
    posts = r.json().get("results", [])
    if not posts:
        break
    for x in posts:
        q = x.get("question") or {}
        count[q.get("type")] += 1
        agg = (q.get("aggregations") or {}).get("recency_weighted") or {}
        latest = agg.get("latest") or {}
        if x["id"] in seen or not latest.get("centers"):
            continue
        seen.add(x["id"])
        pr = x.get("projects") or {}
        tn = [t.get("slug") or t.get("name") for k in ("tournament", "question_series") for t in pr.get(k) or []]
        print("OUT " + json.dumps(dict(post=x["id"], q=q["id"], t=x["title"], n=x.get("nr_forecasters"), cp=latest["centers"], turnier=tn,
              prob=(pr.get("default_project") or {}).get("slug"), zu=q.get("scheduled_close_time"), aufl=q.get("scheduled_resolve_time")), ensure_ascii=False))
    time.sleep(3)
print("OUT gezaehlt", dict(count), "seiten", page + 1, "mit Prognose", len(seen))
