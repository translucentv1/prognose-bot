import bot, time
c = bot.MetaculusClient()
qs = {q.id_of_post: q for q in c.get_all_open_questions_from_tournament("bot-testing-area")}
for i in (47238, 47237, 46223, 47236):
    q = qs[i]; t = time.time()
    try:
        r, k = bot.forecast(q); bot.submit(c, q, r, k)
        print("OUT ok", type(q).__name__, round(time.time() - t), k[:700].replace("\n", " | "), flush=True)
    except Exception as e:
        print("OUT FEHLER", type(q).__name__, repr(e)[:500], flush=True)
