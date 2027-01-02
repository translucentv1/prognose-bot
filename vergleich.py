"""Vergleicht den Denkaufwand an geschlossenen, noch nicht aufgelösten Fragen der letzten Runde. Sendet nichts.

Aufruf: python vergleich.py <von> <bis>. Je Frage laufen alle Stufen gleichzeitig, damit sie denselben Nachrichtenstand sehen.
"""
import asyncio, json, random, subprocess, sys, tempfile, os, threading, time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
import bot
from forecasting_tools.helpers.metaculus_client import ApiFilter, MetaculusClient

STUFEN = {"mittel": "medium", "hoch": "high"}  # "tief" kostet das Doppelte und passt nicht ins Wochenlimit
von, bis = int(sys.argv[1]), int(sys.argv[2])


def out(**data):
    print("OUT " + json.dumps(data, ensure_ascii=False, default=str), flush=True)


def rufe(q, stufe):
    env = {k: v for k, v in os.environ.items() if k not in bot.SECRETS}
    command = [
        "claude", "-p", "--model", bot.MODEL, "--effort", STUFEN[stufe], "--output-format", "stream-json", "--verbose",
        "--json-schema", json.dumps(bot.forecast_schema(q)), "--tools", bot.WEB_TOOLS, "--allowedTools", bot.WEB_TOOLS,
        "--setting-sources", "", "--no-session-persistence",
    ]
    start = time.time()
    try:
        with tempfile.TemporaryDirectory() as leer:
            done = subprocess.run(command, input=bot.draft_prompt(q), capture_output=True, text=True, timeout=1200, cwd=leer, env=env)
        antwort, offen, fehl = bot.read_stream(done.stdout)
        antwort = antwort or {}
        a = antwort.get("structured_output")
        out(q=q.id_of_question, v=stufe, s=round(time.time() - start), usd=round(antwort.get("total_cost_usd") or 0, 3),
            web=offen.total(), a=a, **({} if a else {"fehler": str(antwort.get("result"))[:200]}))
    except Exception as error:
        out(q=q.id_of_question, v=stufe, fehler=type(error).__name__)


client = MetaculusClient()
SCHLOSS = threading.Lock()


def frage(q):
    with SCHLOSS:
        q = client.get_question_by_post_id(q.id_of_post)
    if str(q.state).endswith("RESOLVED"):
        return out(q=q.id_of_question, uebersprungen="aufgelöst")
    out(q=q.id_of_question, post=q.id_of_post, typ=type(q).__name__, titel=q.question_text, optionen=getattr(q, "options", None),
        skala=[getattr(q, k, None) for k in ("lower_bound", "upper_bound", "open_lower_bound", "open_upper_bound", "zero_point", "cdf_size")],
        aufloesung=q.scheduled_resolution_time)
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(lambda s: rufe(q, s), STUFEN))


f = ApiFilter(allowed_statuses=["closed"], allowed_tournaments=["minibench"], group_question_mode="exclude")
qs = asyncio.run(client.get_questions_matching_filter(f, num_questions=100, error_if_question_target_missed=False))
FERTIG = [47587, 47591, 47592, 47594, 47595, 47596, 47597, 47599, 47600, 47601, 47603, 47605, 47607, 47608, 47609, 47610, 47614, 47616, 47618, 47620, 47623, 47624, 47626, 47629, 47630, 47635, 47636, 47639, 47640, 47642, 47644, 47646]
grenze = datetime.now(timezone.utc) + timedelta(hours=18)
qs = [q for q in qs if q.id_of_question not in FERTIG and q.scheduled_resolution_time and bot._aware(q.scheduled_resolution_time) > grenze]
qs.sort(key=lambda q: random.Random(q.id_of_question).random())
out(gesamt=len(qs), fragen=[q.id_of_question for q in qs], spaeteste=max(bot._aware(q.scheduled_resolution_time) for q in qs) if qs else None)
with ThreadPoolExecutor(4) as pool:
    list(pool.map(frage, qs[von:bis]))
