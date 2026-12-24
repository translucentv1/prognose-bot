import sys, time
import bot

class OneQuestion(bot.MetaculusClient):
    def get_all_open_questions_from_tournament(self, tournament):
        found = [q for q in super().get_all_open_questions_from_tournament(tournament) if q.id_of_post == 47237]
        for q in found:
            q.already_forecasted = False
            print("OUT", type(q).__name__, q.lower_bound, q.upper_bound, q.open_lower_bound, q.open_upper_bound, q.zero_point)
        return found

start = time.time()
failures = bot.run(OneQuestion(), ["bot-testing-area"], 1, True, any_time=True)
print("OUT Fehler:", failures, "Sekunden:", round(time.time() - start))
sys.exit(1 if failures else 0)
