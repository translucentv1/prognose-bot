import io, json, os, time, zipfile, requests
H = {"Authorization": "Token " + os.environ["METACULUS_TOKEN"]}
def get(path, **p):
    time.sleep(3)
    return requests.get("https://www.metaculus.com/api/" + path, headers=H, timeout=60, params=p)
r = get("posts/", tournaments="minibench", statuses="resolved,closed", with_cp="true", limit=3)
print("OUT", r.status_code)
x = r.json()["results"][0]; q = x["question"]
print("OUT post", {k: (v if not isinstance(v, (dict, list)) else type(v).__name__) for k, v in x.items()})
print("OUT frage", {k: str(v)[:120] for k, v in q.items()})
print("OUT agg", json.dumps(q.get("aggregations"))[:900])
f = get("posts/", tournaments="fall-futureeval-2026", statuses="resolved", limit=1).json()["results"][0]
print("OUT fall", f["id"], f["title"], f["question"]["resolution"])
r = get(f"posts/{f['id']}/download-data/", include_bots="true", include_comments="true", include_scores="true", include_user_data="true", aggregation_methods="recency_weighted,unweighted")
print("OUT dl", r.status_code, r.headers.get("content-type"), len(r.content), "" if r.ok else r.text[:300])
if r.ok:
    z = zipfile.ZipFile(io.BytesIO(r.content))
    for n in z.namelist():
        t = z.read(n).decode("utf8", "replace")
        print("OUT datei", n, len(t), t[:700].replace("\n", " // "))
r = get("leaderboards/project/33121/")
print("OUT lb", r.status_code, r.text[:1500])
r = get("users/me/"); print("OUT me", r.status_code, {k: v for k, v in r.json().items() if k in ("id", "is_bot", "api_access_tier", "is_staff")})
