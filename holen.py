"""Holt die Aufloesungen geschlossener Fragen fuer den Vergleich. Sendet nichts."""
import json, time
from concurrent.futures import ThreadPoolExecutor
from forecasting_tools.helpers.metaculus_client import MetaculusClient

POSTS = {47319: 47068, 47322: 47071, 47325: 47074, 47328: 47077, 47331: 47080, 47334: 47083, 47337: 47086, 47340: 47089, 47343: 47092, 47346: 47095, 47349: 47098, 47352: 47101, 47355: 47104, 47358: 47107, 47361: 47110, 47364: 47113, 47367: 47116, 47370: 47119, 47373: 47122, 47376: 47125, 47320: 47069, 47323: 47072, 47326: 47075, 47329: 47078, 47332: 47081, 47335: 47084, 47338: 47087, 47341: 47090, 47344: 47093, 47347: 47096, 47350: 47099, 47353: 47102, 47356: 47105, 47359: 47108, 47362: 47111, 47365: 47114, 47368: 47117, 47371: 47120, 47374: 47123, 47377: 47126, 47321: 47070, 47324: 47073, 47327: 47076, 47330: 47079, 47333: 47082, 47336: 47085, 47339: 47088, 47342: 47091, 47345: 47094, 47348: 47097, 47351: 47100, 47354: 47103, 47357: 47106, 47360: 47109, 47363: 47112, 47366: 47115, 47369: 47118, 47372: 47121, 47375: 47124, 47378: 47127}
client = MetaculusClient(sleep_seconds_between_requests=1, sleep_jitter_seconds=0.5)


def get(item):
    try:
        q = client.get_question_by_post_id(item[1])
        return item[0], q.resolution_string, str(q.state)
    except Exception as error:
        return item[0], None, repr(error)[:80]


with ThreadPoolExecutor(2) as pool:
    for number, resolution, state in pool.map(get, POSTS.items()):
        print("ERGEBNIS", json.dumps([number, resolution, state], ensure_ascii=False), flush=True)
