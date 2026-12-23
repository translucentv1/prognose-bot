import collections, os, requests
from datetime import datetime
H = {"Authorization": "Token " + os.environ["METACULUS_TOKEN"]}
r = requests.get("https://www.metaculus.com/api/posts/", headers=H, timeout=30, params={"tournaments": "minibench", "statuses": "closed", "limit": 100})
f = lambda s: datetime.fromisoformat(s.replace("Z", "+00:00"))
w, opens, types, res = [], collections.Counter(), collections.Counter(), []
for x in r.json()["results"]:
    q = x.get("question")
    if not q: types["gruppe"] += 1; continue
    w.append(round((f(q["scheduled_close_time"]) - f(q["open_time"])).total_seconds() / 60))
    opens[q["open_time"][5:13]] += 1; types[q["type"]] += 1; res.append(q["scheduled_resolve_time"][:10])
w.sort(); print("OUT minuten offen", w[0], w[len(w)//2], w[-1], collections.Counter(w).most_common(6))
print("OUT je stunde", sorted(opens.items())); print("OUT", types, min(res), max(res))
