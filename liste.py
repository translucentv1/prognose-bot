"""Sucht gut gehandelte, bald endende Ja/Nein-Fragen bei Manifold als Vergleichsmaßstab. Sendet nichts."""
import json, time, requests

gefunden = {}
for f in ("closing-week", "closing-month", "closing-90-days"):
    for s in ("liquidity", "24-hour-vol", "most-popular"):
        r = requests.get("https://api.manifold.markets/v0/search-markets", timeout=60,
                         params=dict(term="", sort=s, filter=f, contractType="BINARY", limit=300))
        if not r.ok:
            print("OUT fehler", r.status_code, r.text[:200]); continue
        for m in r.json():
            if m.get("uniqueBettorCount", 0) >= 20 and 0.02 <= m.get("probability", 0) <= 0.98 and not m.get("isResolved"):
                gefunden[m["id"]] = m
        time.sleep(1)
for m in sorted(gefunden.values(), key=lambda m: m["closeTime"]):
    print("OUT " + json.dumps([m["id"], time.strftime("%m-%d", time.gmtime(m["closeTime"] / 1000)), m["uniqueBettorCount"],
                               round(m["probability"], 3), round(m.get("volume", 0)), m["question"]], ensure_ascii=False))
