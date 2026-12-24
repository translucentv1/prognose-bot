"""Zwei selbst erfundene Fragen, nichts wird gesendet. Prüft nur die Zählung der Web-Zugriffe."""
import time
from forecasting_tools.data_models.questions import BinaryQuestion, NumericQuestion
import bot
base = dict(id_of_post=1, page_url="x", resolution_criteria="Official data as published by the source named in the question.", fine_print="", background_info="")
for q in (
    BinaryQuestion(question_text="Will the USGS list at least one earthquake of magnitude 7.0 or higher worldwide between 26 December 2026 and 2 January 2027?", id_of_question=1, **base),
    NumericQuestion(question_text="What will be the ECB euro reference rate for the US dollar on 30 December 2026?", id_of_question=2, unit_of_measure="USD per EUR", lower_bound=0.9, upper_bound=1.5, open_lower_bound=True, open_upper_bound=True, zero_point=None, cdf_size=201, **base),
):
    start = time.time()
    result, comment = bot.forecast(q)
    print(type(q).__name__, comment.split("\n")[0], f"{time.time()-start:.0f} s")
