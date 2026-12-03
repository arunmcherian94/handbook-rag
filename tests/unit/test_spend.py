import json
from types import SimpleNamespace

import pytest

from handbook_rag.spend import (
    NO_PRICE,
    NO_USAGE_FAILED,
    PAID_ENV,
    PARTIAL,
    CountingAnswerer,
    answer_actuals,
    counted_actuals,
    log_spend,
    no_actuals,
    paid,
)


def test_log_spend_appends_one_line_per_call(tmp_path):
    """Spec 0009, AC-3: one JSON line per paid run, with the agreed fields."""
    path = tmp_path / "runs" / "spend.jsonl"
    common = {"embed_model": "openai:m@1536", "answer_model": None, "status": "ok"}
    log_spend("eval", 0.0123, run_id="2026-10-24-abcd1234", **common, path=path)
    log_spend("embed", 0.5, run_id=None, **common, path=path)
    recs = [json.loads(line) for line in path.read_text().splitlines()]
    assert [r["target"] for r in recs] == ["eval", "embed"]
    assert set(recs[0]) == {
        "timestamp",
        "target",
        "run_id",
        "embed_model",
        "answer_model",
        "est_usd",
        "status",
    }
    assert recs[0]["run_id"] == "2026-10-24-abcd1234" and recs[1]["est_usd"] == 0.5


@pytest.mark.parametrize("target", ["ask", "embed", "eval", "permissions"])
def test_paid_gate(monkeypatch, capsys, target):
    """Spec 0009, AC-1, AC-2: no --confirm is a dry run naming the paid target; --confirm without
    the env var refuses; both together spend. One gate serves all four mains."""
    monkeypatch.delenv(PAID_ENV, raising=False)
    assert paid(False, target) is False
    assert f"Dry run: `make paid-{target}` spends." in capsys.readouterr().out
    with pytest.raises(SystemExit, match=f"make paid-{target}"):
        paid(True, target)
    monkeypatch.setenv(PAID_ENV, "0")
    with pytest.raises(SystemExit):
        paid(True, target)
    monkeypatch.setenv(PAID_ENV, "1")
    assert paid(True, target) is True
    assert paid(False, target) is False  # the env var alone never spends


def test_answer_actuals_prices_tokens_from_the_answer_table():
    """Follow-up (spend log actuals): actual tokens from the API's usage, priced at the same
    ANSWER_MODELS table the estimates use: 100 in x $0.75/1M + 20 out x $4.50/1M."""
    a = answer_actuals("openai:gpt-5.4-mini", 100, 20, note="answer model only")
    assert a == {
        "actual_input_tokens": 100,
        "actual_output_tokens": 20,
        "actual_usd": pytest.approx((100 * 0.75 + 20 * 4.50) / 1e6),
        "actual_note": "answer model only",
    }


def test_no_actuals_is_null_with_a_reason_never_the_estimate(tmp_path):
    """Follow-up (spend log actuals): where usage isn't available, the actual fields are null and
    say why; est_usd is not copied into actual_usd."""
    path = tmp_path / "spend.jsonl"
    common = {"embed_model": "openai:m@1536", "answer_model": None, "status": "ok"}
    log_spend("embed", 0.5, run_id=None, **common, path=path, actual=no_actuals("no usage"))
    rec = json.loads(path.read_text())
    assert rec["est_usd"] == 0.5
    assert rec["actual_usd"] is None
    assert rec["actual_input_tokens"] is None and rec["actual_output_tokens"] is None
    assert rec["actual_note"] == "no usage"


def test_log_spend_writes_actuals(tmp_path):
    """Follow-up (spend log actuals): the actual fields land on the spend line."""
    path = tmp_path / "spend.jsonl"
    common = {"embed_model": None, "answer_model": "openai:gpt-5.4-mini", "status": "ok"}
    actual = answer_actuals("openai:gpt-5.4-mini", 100, 20, note="n")
    log_spend("ask", 0.01, run_id=None, **common, path=path, actual=actual)
    rec = json.loads(path.read_text())
    assert {k: rec[k] for k in actual} == actual


class _Answerer:
    name = "openai:gpt-5.4-mini"

    def answer(self, system, user):
        return SimpleNamespace(text="", input_tokens=100, output_tokens=20, truncated=False)


def test_counting_answerer_sums_usage_as_each_call_returns():
    """Follow-up (spend log actuals): the tally grows per returned call, before the caller
    post-processes the answer."""
    a = CountingAnswerer(_Answerer())
    a.answer("s", "u")
    a.answer("s", "u")
    assert (a.name, a.calls, a.input_tokens, a.output_tokens) == (_Answerer.name, 2, 200, 40)


def test_counted_actuals_ok_partial_and_none():
    """Follow-up (spend log actuals): ok prices the tally; a failed run with calls is marked
    partial; a failed run with none is null with a reason."""
    a = CountingAnswerer(_Answerer())
    a.answer("s", "u")
    ok = counted_actuals(_Answerer.name, a, "ok", "n")
    assert ok["actual_usd"] == pytest.approx((100 * 0.75 + 20 * 4.50) / 1e6)
    assert ok["actual_note"] == "n"
    part = counted_actuals(_Answerer.name, a, "failed", "n")
    assert part["actual_input_tokens"] == 100 and part["actual_note"] == f"{PARTIAL}; n"
    none = counted_actuals(_Answerer.name, CountingAnswerer(_Answerer()), "failed", "n")
    assert none["actual_usd"] is None and none["actual_note"] == NO_USAGE_FAILED


def test_answer_actuals_unknown_price_keeps_tokens_and_a_fixed_note():
    """Follow-up (spend log actuals): no price means actual_usd null, never an exception in the
    caller's finally; the note is a fixed string, not the error text."""
    a = answer_actuals("openai:nope", 100, 20, note="n")
    assert a["actual_usd"] is None and a["actual_input_tokens"] == 100
    assert a["actual_note"] == NO_PRICE
