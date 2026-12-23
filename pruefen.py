import bot, json, os, requests
c = bot.MetaculusClient()
H = {"Authorization": "Token " + os.environ["METACULUS_TOKEN"]}
me = requests.get("https://www.metaculus.com/api/users/me/", headers=H, timeout=30).json()
print("OUT bot", me.get("is_bot"))
for q in c.get_all_open_questions_from_tournament("bot-testing-area"):
    print("OUT", q.id_of_post, type(q).__name__, q.already_forecasted, q.scheduled_resolution_time)
    if q.id_of_post == 45517:
        print("OUT", bot.describe(q).replace(chr(10), " | ")[:3500])
        print("OUT nominal", q.nominal_lower_bound, q.nominal_upper_bound, q.cdf_size)
    if q.already_forecasted:
        r = requests.get("https://www.metaculus.com/api/comments/", headers=H, timeout=30,
                         params={"post": q.id_of_post, "author": me["id"], "is_private": "true"}).json()
        for k in r.get("results", [])[:1]:
            print("OUT comment", k["text"][:700].replace(chr(10), " | "))
