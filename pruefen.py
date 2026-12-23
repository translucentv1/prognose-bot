import os, time, requests, statistics
H = {"Authorization": "Token " + os.environ["METACULUS_TOKEN"]}
def get(path, **p):
    time.sleep(3)
    return requests.get("https://www.metaculus.com/api/" + path, headers=H, timeout=60, params=p)
for pid in (33121, 33228, 33022):
    d = get(f"leaderboards/project/{pid}/").json()
    for lb in (d if isinstance(d, list) else [d])[:1]:
        e = [x for x in lb["entries"] if x.get("user")]
        print("OUT ==", lb["project_name"], len(e), "bezahlt", sum((x.get("prize") or 0) > 0 for x in e), "max_cov", lb.get("max_coverage"))
        for x in e:
            u = x["user"]["username"]; n = x["contribution_count"]; c = x["coverage"] or 1
            if (x["rank"] or 999) <= 15 or u.startswith("metac-") and x["score"] / c > 4:
                print("OUT", x["rank"], u, round(x["score"]), n, round(x["score"] / c, 2), x.get("prize") and round(x["prize"]), x["excluded"])
        half = [x["score"] / x["coverage"] for x in e if x["coverage"] and x["coverage"] > (lb.get("max_coverage") or 0) / 2]
        if half: print("OUT schnitt je frage bei >= halber abdeckung", len(half), [round(v, 1) for v in statistics.quantiles(half, n=10)])
        pr = [x for x in e if x.get("prize")]
        if pr: print("OUT kleinster preis", min((x["prize"], x["score"], x["rank"]) for x in pr))
