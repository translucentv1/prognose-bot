import json
import os
import stat
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))
import bot
from forecasting_tools.data_models.questions import (
    BinaryQuestion, DiscreteQuestion, MultipleChoiceQuestion, NumericQuestion,
)

BASE = dict(question_text="Q?", id_of_post=1, page_url="https://example.test/1")
BINARY = BinaryQuestion(id_of_question=11, **BASE)
CHOICE = MultipleChoiceQuestion(id_of_question=12, options=["A", "B", "C"], **BASE)
BOUNDS = dict(lower_bound=0, upper_bound=100, open_lower_bound=False, open_upper_bound=True)
NUMERIC = NumericQuestion(id_of_question=13, **BOUNDS, **BASE)
DISCRETE = DiscreteQuestion(id_of_question=14, cdf_size=11, **{**BOUNDS, "upper_bound": 10}, **BASE)
ANSWERS = {
    11: {"probability_yes": 0.7}, 12: {"probabilities": [0.5, 0.5, 0.0]},
    13: {"values": [5, 10, 20, 35, 45, 60, 80, 95]}, 14: {"values": [1, 2, 3, 4, 5, 6, 7, 8]},
}


def fake_ask(question, answers=None):
    queue = list(answers or [ANSWERS[question.id_of_question]] * bot.RUNS)

    def ask(prompt, schema, tools, timeout):
        if tools:
            return {"report": "facts"}
        answer = queue.pop()
        if isinstance(answer, Exception):
            raise answer
        return {"reasoning": "because", **answer}
    return ask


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
    assert bot.combine_binary([0.7] * 5) == pytest.approx(0.7)
    assert bot.combine_binary([1.0] * 5) == 0.98
    assert bot.combine_binary([0.0] * 5) == 0.02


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
    cdf = bot.combine_numeric([values] * 3, question)
    assert len(cdf) == cdf_size
    assert all(b - a >= 5e-05 for a, b in zip(cdf, cdf[1:]))
    if open_bounds:
        assert cdf[-1] < 0.1 if side == "above" else cdf[0] > 0.9
    else:
        assert cdf[0] == 0 and cdf[-1] == 1


@pytest.mark.parametrize("question,answer", [
    (BINARY, {"probability_yes": 70}), (BINARY, {}),
    (CHOICE, {"probabilities": [0.5, 0.5]}), (CHOICE, {"probabilities": [1, 1, 1]}),
    (NUMERIC, {"values": [8, 7, 6, 5, 4, 3, 2, 1]}), (NUMERIC, {"values": [1, 2]}),
])
def test_bad_answers_are_rejected(question, answer):
    assert bot.read_run(question, answer) is None


def test_two_failed_runs_are_tolerated_but_three_are_not():
    good, bad = ANSWERS[11], bot.ModelError("x")
    bot.forecast(BINARY, fake_ask(BINARY, [good] * 3 + [bad] * 2))
    with pytest.raises(bot.ModelError):
        bot.forecast(BINARY, fake_ask(BINARY, [good] * 2 + [bad] * 3))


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

    def ask(prompt, schema, tools, timeout):
        if "BROKEN" in prompt:
            raise bot.ModelError("x")
        return {"report": "r", "reasoning": "r", "probability_yes": 0.4}

    assert bot.run(client, ["t"], 5, True, ask) == 1
    assert list(client.sent) == [11]


def test_claude_call_hides_secrets_and_reads_structured_output(tmp_path, monkeypatch):
    script = tmp_path / "claude"
    script.write_text(
        f"#!{sys.executable}\nimport json,os,sys\n"
        "print(json.dumps({'is_error': False, 'structured_output': {'token': "
        "os.getenv('METACULUS_TOKEN'), 'files': os.listdir('.'), 'prompt': sys.stdin.read()}}))\n"
    )
    script.chmod(script.stat().st_mode | stat.S_IEXEC)
    monkeypatch.setenv("PATH", f"{tmp_path}{os.pathsep}{os.environ['PATH']}")
    monkeypatch.setenv("METACULUS_TOKEN", "geheim")
    answer = bot.ask_claude("hallo", {}, "", 20)
    assert answer == {"token": None, "files": [], "prompt": "hallo"}
