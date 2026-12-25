"""Gibt den Namen des Bot-Kontos nur verschlüsselt aus, weil die Protokolle öffentlich sind."""
import base64, os, requests, subprocess
r = requests.get("https://www.metaculus.com/api/users/me/", headers={"Authorization": "Token " + os.environ["METACULUS_TOKEN"]}, timeout=60)
c = subprocess.run(["openssl", "pkeyutl", "-encrypt", "-pubin", "-inkey", "pub.pem"], input=r.json()["username"].encode(), capture_output=True, check=True).stdout
print("OUT", base64.b64encode(c).decode())
