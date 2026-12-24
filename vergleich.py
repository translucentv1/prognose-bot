"""Rechnet Testfragen mit einem, drei und geprüften Durchgängen sowie mittlerem Aufwand. Sendet nichts.

Aufruf: python vergleich.py 9001,9002   oder   python vergleich.py A
"""
import json, sys, threading, time
from concurrent.futures import ThreadPoolExecutor
import bot, messen
from bot import BinaryQuestion, MultipleChoiceQuestion, NumericQuestion
from testfragen import FRAGEN

ENDE = time.time() + 45 * 60
STOPP = threading.Event()


def out(**d):
    print("OUT " + json.dumps(d, ensure_ascii=False), flush=True)


def baue(nr, typ, titel, regel, skala):
    base = dict(question_text=titel, resolution_criteria=regel, id_of_post=nr, id_of_question=nr, page_url="eigene Testfrage")
    if typ == "B":
        return BinaryQuestion(**base)
    if typ == "M":
        return MultipleChoiceQuestion(options=skala, **base)
    return NumericQuestion(lower_bound=skala[0], upper_bound=skala[1], open_lower_bound=True, open_upper_bound=True, zero_point=None, cdf_size=201, **base)


def eine(f):
    nr, block, typ, titel, regel, skala = f
    if STOPP.is_set() or time.time() > ENDE:
        return
    q = baue(nr, typ, titel, regel, skala)
    schema = bot.forecast_schema(q)
    out(q=nr, post=nr, typ=type(q).__name__, titel=titel, optionen=skala if typ == "M" else None,
        skala=[*skala, True, True, None, 201] if typ == "N" else [None] * 6, ergebnisse=None, kriterien=regel, block=block)

    def ruf(name, prompt, aufwand):
        if STOPP.is_set():
            return None
        try:
            a, info = messen.rufe(prompt, schema, bot.MODEL, aufwand, True)
        except Exception as error:
            a, info = None, {"fehler": str(error)[-200:]}
        if a and bot.read_run(q, a) is None:
            a, info["fehler"] = None, "Antwort passt nicht zur Frage"
        if "limit" in str(info.get("fehler", "")).lower():
            STOPP.set()
        out(q=nr, v=name, s=info.get("s"), usd=info.get("usd"), **({"a": a} if a else {"fehler": info.get("fehler")}))
        return a

    prompt = bot.draft_prompt(q)
    if MODUS == "tief":  # nur ein Durchgang mit mehr Denkaufwand
        ruf("tief0", prompt, "xhigh")
        return
    if MODUS == "b":  # drei normale, ein sparsamer und ein tiefer Durchgang
        with ThreadPoolExecutor(5) as pool:
            for i in range(3):
                pool.submit(ruf, f"opus{i}", prompt, "high")
            pool.submit(ruf, "tief0", prompt, "xhigh")
            pool.submit(ruf, "mittel0", prompt, "medium")
        return
    with ThreadPoolExecutor(4) as pool:
        jobs = [pool.submit(ruf, f"opus{i}", prompt, "high") for i in range(3)] + [pool.submit(ruf, "mittel0", prompt, "medium")]
        drei = [j.result() for j in jobs][:3]
    if all(drei):
        ruf("kritiker", bot.review_prompt(q, drei), "high")


wahl, _, MODUS = sys.argv[1].partition(":")
liste = [f for f in FRAGEN if f[1] == wahl or str(f[0]) in wahl.split(",")]
with ThreadPoolExecutor(9 if MODUS == "tief" else 3) as pool:
    list(pool.map(eine, liste))
