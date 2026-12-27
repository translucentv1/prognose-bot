import json
import os
import stat
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))
import bot
from forecasting_tools.data_models.questions import (
    BinaryQuestion, DateQuestion, DiscreteQuestion, MultipleChoiceQuestion, NumericQuestion,
)

BASE = dict(question_text="Q?", id_of_post=1, page_url="https://example.test/1")
BINARY = BinaryQuestion(id_of_question=11, **BASE)
CHOICE = MultipleChoiceQuestion(id_of_question=12, options=["A", "B", "C"], **BASE)
BOUNDS = dict(lower_bound=0, upper_bound=100, open_lower_bound=False, open_upper_bound=True)
NUMERIC = NumericQuestion(id_of_question=13, **BOUNDS, **BASE)
DISCRETE = DiscreteQuestion(id_of_question=14, cdf_size=11, **{**BOUNDS, "upper_bound": 10}, **BASE)
SPREAD = [1, 3, 5, 10, 20, 27, 33, 40, 46, 53, 62, 78, 90, 95, 99]
ANSWERS = {
    11: {"probability_yes": 0.7}, 12: {"probabilities": [0.5, 0.5, 0.0]},
    13: {"values": SPREAD}, 14: {"probabilities": [0.0] * 4 + [0.6, 0.3] + [0.0] * 4 + [0.1]},
}


def fake_ask(question, answers=None):
    queue = list(answers or [ANSWERS[question.id_of_question]] * (bot.DRAFTS + 1))

    def ask(prompt, schema, timeout=0):
        answer = queue.pop(0)
        if isinstance(answer, Exception):
            raise answer
        return {"reasoning": "because", **answer}
    return ask


@pytest.fixture
def three_drafts(monkeypatch):
    monkeypatch.setattr(bot, "DRAFTS", 3)


class FakeClient:
    def __init__(self, questions):
        self.questions, self.sent, self.comments = questions, {}, []

    def get_all_open_questions_from_tournament(self, tournament):
        return self.questions

    def _send(self, question_id, value):
        self.sent[question_id] = value

    post_binary_question_prediction = _send
    post_multiple_choice_question_prediction = _send
    post_numeric_question_prediction = _send

    def post_question_comment(self, post_id, text):
        self.comments.append(text)


def test_binary_is_combined_and_capped():
    assert bot.combine_binary([0.7] * 3, [1, 1, 1]) == pytest.approx(0.7)
    assert bot.combine_binary([0.2, 0.8], [1, 1]) == pytest.approx(0.5)
    assert 0.5 < bot.combine_binary([0.2, 0.8], [1, 3]) < 0.8
    assert bot.combine_binary([1.0], [1]) == 0.99
    assert bot.combine_binary([0.0], [1]) == 0.01


def test_options_sum_to_one_and_never_reach_zero():
    result, _ = bot.forecast(CHOICE, fake_ask(CHOICE))
    assert sum(result.values()) == pytest.approx(1)
    assert min(result.values()) > 0


@pytest.mark.parametrize("question,size", [(NUMERIC, 201), (DISCRETE, 11)])
def test_cdf_meets_metaculus_rules(question, size):
    cdf, _ = bot.forecast(question, fake_ask(question))
    assert len(cdf) == size
    assert cdf[0] == 0 and cdf[-1] < 1
    assert all(b - a >= 5e-05 for a, b in zip(cdf, cdf[1:]))


@pytest.mark.parametrize("cdf_size,bounds", [
    (72, (0.095, 0.805)), (201, (0, 100)), (201, (1, 1000)),
])
@pytest.mark.parametrize("open_bounds", [True, False])
@pytest.mark.parametrize("side", ["below", "above"])
def test_forecast_outside_the_range(cdf_size, bounds, open_bounds, side):
    lower, upper = bounds
    question = NumericQuestion(
        id_of_question=15, lower_bound=lower, upper_bound=upper, open_lower_bound=open_bounds,
        open_upper_bound=open_bounds, zero_point=0 if lower == 1 else None, cdf_size=cdf_size, **BASE,
    )
    steps = range(1, 9)
    values = [upper * (2 + i) for i in steps] if side == "above" else [-upper * (10 - i) for i in steps]
    values += [values[-1]] * (len(bot.PERCENTILES) - len(values))
    cdf = bot.combine_numeric([values] * 3, [1, 1, 1], question)
    assert len(cdf) == cdf_size
    assert all(b - a >= 5e-05 for a, b in zip(cdf, cdf[1:]))
    if open_bounds:
        assert cdf[-1] < 0.1 if side == "above" else cdf[0] > 0.9
    else:
        assert cdf[0] == 0 and cdf[-1] == 1


@pytest.mark.parametrize("values", [
    [1.5, 2, 3, 5, 10, 20, 40, 80, 150, 300, 600, 1200, 2500, 5000, 10000],
    [1e6 - v for v in (900, 800, 700, 600, 500, 400, 300, 200, 100, 80, 60, 40, 20, 10, 5)],
])
def test_valid_values_near_closed_bounds_are_kept(values):
    question = NumericQuestion(
        id_of_question=16, lower_bound=1, upper_bound=1_000_000, open_lower_bound=False,
        open_upper_bound=False, zero_point=0, **BASE,
    )
    assert bot.fit_to_range(values, question) == values
    partly = [-5, 0, 1] + values[3:-2] + [2e6, 3e6]
    fitted = bot.fit_to_range(partly, question)
    assert fitted[3:-2] == values[3:-2]
    assert all(a < b for a, b in zip(fitted, fitted[1:]))
    assert fitted[0] >= 1 and fitted[-1] <= 1_000_000
    for run in (values, partly):
        cdf = bot.combine_numeric([run], [1], question)
        assert cdf[0] == 0 and cdf[-1] == 1
        assert all(b - a >= 5e-05 for a, b in zip(cdf, cdf[1:]))


@pytest.mark.parametrize("question,answer", [
    (BINARY, {"probability_yes": 70}), (BINARY, {}),
    (CHOICE, {"probabilities": [0.5, 0.5]}), (CHOICE, {"probabilities": [1, 1, 1]}),
    (DISCRETE, {"probabilities": [1.0]}),
    (NUMERIC, {"values": SPREAD[::-1]}), (NUMERIC, {"values": [1, 2]}),
])
def test_bad_answers_are_rejected(question, answer):
    assert bot.read_run(question, answer) is None


def test_discrete_outcomes_match_the_cdf():
    half_open = DISCRETE.model_copy(update={"lower_bound": -0.5, "upper_bound": 9.5})
    names = bot.outcomes(half_open)
    assert names == [str(i) for i in range(10)] + ["above 9"]
    probabilities = [0.0] * 4 + [0.6, 0.3] + [0.0] * 4 + [0.1]
    cdf = bot.outcomes_to_cdf(probabilities, half_open)
    assert cdf[4] == 0 and cdf[5] == pytest.approx(0.6) and cdf[-1] == pytest.approx(0.9)


def test_both_sides_open_and_closed():
    open_both = DISCRETE.model_copy(update={"open_lower_bound": True})
    assert len(bot.outcomes(open_both)) == 12
    cdf = bot.outcomes_to_cdf([0.1, *[0.08] * 10, 0.1], open_both)
    assert cdf[0] == pytest.approx(0.1) and cdf[-1] == pytest.approx(0.9)
    closed = DISCRETE.model_copy(update={"open_upper_bound": False})
    assert bot.outcomes_to_cdf([0.1] * 10, closed)[-1] == 1.0


def test_disagreement_widens_numeric_forecast():
    low, high = [v / 2 for v in SPREAD], [50 + v / 2 for v in SPREAD]
    agree = bot.combine_numeric([low, low], [1, 1], NUMERIC)
    split = bot.combine_numeric([low, high], [1, 1], NUMERIC)
    assert split[100] < agree[100] - 0.3


def test_one_agent_per_question_by_default():
    calls = []

    def ask(prompt, schema, timeout=0):
        calls.append(prompt)
        return {"reasoning": "r", "probability_yes": 0.4}

    bot.forecast(BINARY, ask)
    assert len(calls) == 1


def test_one_good_draft_is_enough_and_a_failed_review_is_tolerated(three_drafts):
    good, bad = ANSWERS[11], bot.ModelError("x")
    result, _ = bot.forecast(BINARY, fake_ask(BINARY, [bad] * (bot.DRAFTS - 1) + [good, bad]))
    assert result == pytest.approx(0.7)
    with pytest.raises(bot.ModelError):
        bot.forecast(BINARY, fake_ask(BINARY, [bad] * bot.DRAFTS))


def test_review_counts_as_much_as_all_drafts(three_drafts):
    drafts, review = {"probabilities": [1.0, 0.0, 0.0]}, {"probabilities": [0.0, 1.0, 0.0]}
    result, _ = bot.forecast(CHOICE, fake_ask(CHOICE, [drafts] * bot.DRAFTS + [review]))
    assert result["A"] == pytest.approx(result["B"])


def test_used_up_limit_ends_the_run():
    client = FakeClient([BINARY, CHOICE, NUMERIC])
    calls = []

    def ask(prompt, schema, timeout=0):
        calls.append(prompt)
        raise bot.LimitError("limit")

    assert bot.run(client, ["t"], 5, True, ask) == 1
    assert len(calls) == bot.DRAFTS and client.sent == {}


@pytest.mark.parametrize("message", ["You've hit your limit", "Usage Limit reached"])
def test_limit_is_recognised(message):
    assert isinstance(bot.model_error(message), bot.LimitError)
    assert not isinstance(bot.model_error("overloaded"), bot.LimitError)


def test_no_new_question_when_time_is_nearly_up(monkeypatch):
    clock = iter([0, 0, bot.START_BUDGET + 1])
    monkeypatch.setattr(bot.time, "monotonic", lambda: next(clock))
    client = FakeClient([BINARY, CHOICE])
    assert bot.run(client, ["t"], 5, True, fake_ask(BINARY)) == 0
    assert list(client.sent) == [11]


def test_long_open_questions_wait_for_their_last_day():
    now = datetime.now(timezone.utc)
    late = BINARY.model_copy(update={"id_of_question": 30, "close_time": now + timedelta(days=5)})
    soon = BINARY.model_copy(update={"id_of_question": 31, "close_time": now + timedelta(hours=3)})
    client = FakeClient([late, soon])
    assert [q.id_of_question for q in bot.pending(client, ["t"])] == [31]
    assert len(bot.pending(client, ["t"], any_time=True)) == 2


def test_nothing_is_sent_without_submit():
    client = FakeClient([BINARY])
    assert bot.run(client, ["t"], 5, False, fake_ask(BINARY)) == 0
    assert client.sent == {} and client.comments == []


def test_submit_sends_forecast_and_reasoning():
    client = FakeClient([BINARY])
    assert bot.run(client, ["t"], 5, True, fake_ask(BINARY)) == 0
    assert client.sent[11] == pytest.approx(0.7)
    assert "because" in client.comments[0]


def test_comment_is_retried(monkeypatch):
    monkeypatch.setattr(bot.time, "sleep", lambda seconds: None)
    client, calls = FakeClient([BINARY]), []

    def flaky(post_id, text):
        calls.append(text)
        if len(calls) < 3:
            raise RuntimeError("x")

    client.post_question_comment = flaky
    assert bot.run(client, ["t"], 5, True, fake_ask(BINARY)) == 0
    assert len(calls) == 3


def test_answered_questions_are_skipped_and_failures_do_not_stop_the_rest():
    done = BINARY.model_copy(update={"id_of_question": 20, "already_forecasted": True})
    broken = BINARY.model_copy(update={"id_of_question": 21, "question_text": "BROKEN"})
    client = FakeClient([done, broken, BINARY])

    def ask(prompt, schema, timeout=0):
        if "BROKEN" in prompt:
            raise bot.ModelError("x")
        return {"reasoning": "r", "probability_yes": 0.4}

    assert bot.run(client, ["t"], 5, True, ask) == 1
    assert list(client.sent) == [11]


def test_claude_call_hides_secrets_and_reads_structured_output(tmp_path, monkeypatch):
    script = tmp_path / "claude"
    script.write_text(
        f"#!{sys.executable}\nimport json,os,sys\n"
        "print(json.dumps({'type': 'result', 'is_error': False, 'structured_output': {'token': "
        "os.getenv('METACULUS_TOKEN'), 'files': os.listdir('.'), 'prompt': sys.stdin.read()}}))\n"
    )
    script.chmod(script.stat().st_mode | stat.S_IEXEC)
    monkeypatch.setenv("PATH", f"{tmp_path}{os.pathsep}{os.environ['PATH']}")
    monkeypatch.setenv("METACULUS_TOKEN", "geheim")
    answer = bot.ask_claude("hallo", {}, 20)
    assert answer == {"token": None, "files": [], "prompt": "hallo"}


def test_stay_checks_again_and_survives_an_outage(monkeypatch):
    now = [0.0]
    monkeypatch.setattr(bot.time, "monotonic", lambda: now[0])
    monkeypatch.setattr(bot.time, "sleep", lambda seconds: now.__setitem__(0, now[0] + seconds))
    calls = []

    def check():
        calls.append(now[0])
        if len(calls) == 2:
            raise ConnectionError("Metaculus antwortet nicht")
        return 0

    assert bot.stay_and_run(check, 40 * 60) == 1
    assert calls == [0, 600, 1200, 1800, 2400]


def test_without_stay_there_is_one_check():
    calls = []
    assert bot.stay_and_run(lambda: calls.append(1) or 0, 0) == 0
    assert len(calls) == 1


def test_research_is_counted_without_showing_contents(capsys):
    def use(number, name):
        return {"type": "assistant", "message": {"content": [{"type": "tool_use", "id": number, "name": name}]}}

    def result(number, error=False):
        block = {"type": "tool_result", "tool_use_id": number, "is_error": error, "content": "geheimer Inhalt"}
        return {"type": "user", "message": {"content": [block]}}

    events = [
        {"type": "system"}, use("1", "WebSearch"), result("1"), use("2", "WebFetch"), result("2", error=True),
        use("3", "WebFetch"), result("3"), use("4", "StructuredOutput"), result("4"),
        {"type": "user", "message": {"content": "nur Text"}}, {"type": "result", "structured_output": {}},
    ]
    answer, opened, failed = bot.read_stream("\n".join(["keine Zeile JSON", *map(json.dumps, events)]))
    assert answer["type"] == "result"
    assert (opened["WebSearch"], opened["WebFetch"], opened.total(), failed) == (1, 1, 2, 1)
    assert "geheim" not in capsys.readouterr().out


def test_broken_off_call_has_no_answer():
    assert bot.read_stream('{"type": "system"}\n{"type": "assi')[0] is None


def date_question(**changes):
    fields = dict(
        lower_bound=datetime(2027, 1, 1), upper_bound=datetime(2028, 1, 1, tzinfo=timezone.utc),
        open_lower_bound=False, open_upper_bound=True,
    )
    return DateQuestion(id_of_question=15, **{**fields, **changes}, **BASE)


DAYS = [f"2027-{month:02}-01T00:00" for month in range(1, 13)]


@pytest.mark.parametrize("values", [
    DAYS + ["2028-06-01T00:00", "2029-01-01", "2030-01-01T00:00Z"],
    ["2027-03-05"] * 15,
    ["2030-01-01T00:00"] * 15,
    ["2026-01-01T00:00"] * 15,
])
@pytest.mark.parametrize("bounds", [{}, {"open_lower_bound": True}, {"open_upper_bound": False}])
def test_date_forecast_is_a_valid_cdf(values, bounds):
    question = date_question(**bounds)
    result, comment = bot.forecast(question, fake_ask(question, [{"values": values}]))
    assert len(result) == question.cdf_size
    assert all(0 <= a < b <= 1 for a, b in zip(result, result[1:]))
    if not question.open_lower_bound:
        assert result[0] == 0
    if not question.open_upper_bound:
        assert result[-1] == 1
    assert "50%: 20" in comment


def test_date_that_may_never_come_leaves_room_after_the_range():
    question = date_question()
    values = DAYS[:8] + [f"20{year}-01-01T00:00" for year in range(30, 37)]
    result, _ = bot.forecast(question, fake_ask(question, [{"values": values}]))
    assert 0.5 <= result[-1] <= 0.62


@pytest.mark.parametrize("values", [["bald"] * 15, DAYS, DAYS[::-1] + ["2020-01-01"] * 3])
def test_bad_dates_are_rejected(values):
    assert bot.read_run(date_question(), {"values": values}) is None


def test_date_prompt_asks_for_dates():
    question = date_question()
    assert bot.forecast_schema(question)["properties"]["values"]["items"] == {"type": "string"}
    assert "2027-01-01 to 2028-01-01" in bot.draft_prompt(question)
    assert question in bot.pending(FakeClient([question]), ["x"], any_time=True)
