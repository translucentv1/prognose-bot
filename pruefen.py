import os, time, requests
H = {"Authorization": "Token " + os.environ["METACULUS_TOKEN"]}
def get(path, **p):
    time.sleep(2.5)
    return requests.get("https://www.metaculus.com/api/" + path, headers=H, timeout=60, params=p)
ps = get("posts/", tournaments="market-pulse-26q4", statuses="open,closed,resolved", limit=30).json()["results"]
for x in ps:
    for q in ((x.get("group_of_questions") or {}).get("questions") or [])[:3]:
        print("OUT", x["title"][:60], "|", q.get("label"), q["type"], *[str(q.get(k))[:16] for k in ("open_time", "cp_reveal_time", "spot_scoring_time", "scheduled_close_time", "scheduled_resolve_time")], q.get("default_score_type"))
t = get("projects/tournaments/market-pulse-26q4/").json(); print("OUT", t.get("description", "")[:6000])
