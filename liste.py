"""Prüft nur, ob der Name des Bot-Kontos einer der vermuteten ist. Gibt den Namen selbst nicht aus."""
import os, requests
r = requests.get("https://www.metaculus.com/api/users/me/", headers={"Authorization": "Token " + os.environ["METACULUS_TOKEN"]}, timeout=60)
me = r.json(); n = me.get("username", ""); v = "translucentv1"
print("OUT", r.status_code, "bot", me.get("is_bot"), "gleich", n == v, "gleich ohne Gross/Klein", n.lower() == v,
      "beginnt damit", n.lower().startswith(v), "Zusatz", n[len(v):] if n.lower().startswith(v) else "-")
