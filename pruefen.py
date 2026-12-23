import collections, json, os, requests
H = {"Authorization": "Token " + os.environ["METACULUS_TOKEN"]}
def posts(**p):
    r = requests.get("https://www.metaculus.com/api/posts/", headers=H, timeout=60, params={"limit": 100, **p})
    return r.json().get("results", []) if r.ok else print("OUT fehler", r.status_code, r.text[:200]) or []
for t in ("fall-futureeval-2026", "market-pulse-26q4", "minibench"):
    for s in ("upcoming", "open", "closed", "resolved"):
        p = posts(tournaments=t, statuses=s)
        o = sorted(((x.get("question") or {}).get("open_time") or "") for x in p)
        c = sorted(((x.get("question") or {}).get("scheduled_close_time") or "") for x in p)
        print("OUT", t, s, len(p), o[-1:], c[-1:], collections.Counter((x.get("question") or {}).get("type") or "gruppe" for x in p))
x = posts(tournaments="minibench", statuses="closed", with_cp="true")[0]
print("OUT post", {k: (v if not isinstance(v, (dict, list)) else type(v).__name__) for k, v in x.items()})
q = x["question"]
print("OUT frage", {k: str(v)[:160] for k, v in q.items()})
print("OUT agg", json.dumps(q.get("aggregations"))[:1200])
