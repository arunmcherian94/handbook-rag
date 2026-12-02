"""Spend log: one JSON line per confirmed paid run (spec 0009, AC-3).

Callers write it in a `finally` after the confirm gate, so a run that fails after spending is
still logged. est_usd is the dry-run estimate, not the provider's bill. actual_usd, when a
runner passes it, is that runner's own tally from token counts at the price tables in code (spec
0015 AC-7). Other runners pass actual= (answer_actuals or no_actuals): tokens from the API's usage
at the same price table, or nulls with a reason where usage isn't returned. Never the estimate.
"""

import json
import os
from datetime import UTC, datetime
from pathlib import Path

from handbook_rag.constants import SPEND_LOG
from handbook_rag.models import answer_usd_per_1m

PAID_ENV = "HANDBOOK_PAID_RUN"  # set only by the `make paid-<target>` recipes


def paid(confirm: bool, target: str) -> bool:
    """Spec 0009, AC-1, AC-2: spend only with --confirm and PAID_ENV=1, so every route that spends
    goes through a name the hook matches. Prints the dry-run notice otherwise."""
    if not confirm:
        print(f"Dry run: `make paid-{target}` spends.")
        return False
    if os.environ.get(PAID_ENV) != "1":
        raise SystemExit(f"--confirm spends only via `make paid-{target}` ({PAID_ENV}=1)")
    return True


ANSWER_ONLY = "answer model only; query embedding not included (the Embedder returns no usage)"
ANSWER_ONLY_EVAL = "answer model only; query embeddings and rerank not included"
NO_EMBED_USAGE = "embeddings only; the Embedder protocol returns no usage"
NO_RETRIEVAL_USAGE = "retrieval only (embeddings, rerank); usage not threaded through yet"
NO_USAGE_FAILED = "run failed before the model's usage came back"


def answer_actuals(answer_spec: str, input_tokens: int, output_tokens: int, note: str) -> dict:
    """Actual fields from the answer model's usage, at the ANSWER_MODELS prices the estimates use.
    note says what the figure leaves out. A model with no price gets nulls, not an exception:
    callers run this in a `finally`, and the spend line must still be written."""
    try:
        inp, out = answer_usd_per_1m(answer_spec)
    except ValueError as e:
        return no_actuals(str(e)) | {
            "actual_input_tokens": input_tokens,
            "actual_output_tokens": output_tokens,
        }
    return {
        "actual_input_tokens": input_tokens,
        "actual_output_tokens": output_tokens,
        "actual_usd": (input_tokens * inp + output_tokens * out) / 1_000_000,
        "actual_note": note,
    }


def no_actuals(reason: str) -> dict:
    """Actual fields where usage isn't available: null, with the reason."""
    return {
        "actual_input_tokens": None,
        "actual_output_tokens": None,
        "actual_usd": None,
        "actual_note": reason,
    }


def log_spend(
    target: str,
    est_usd: float,
    *,
    run_id: str | None,
    embed_model: str | None,
    answer_model: str | None,
    status: str,
    path: Path = SPEND_LOG,
    actual_usd: float | None = None,
    actual: dict | None = None,
) -> dict:
    record = {
        "timestamp": datetime.now(UTC).isoformat(),
        "target": target,
        "run_id": run_id,
        "embed_model": embed_model,
        "answer_model": answer_model,
        "est_usd": est_usd,
        "status": status,
    }
    if actual_usd is not None:
        record["actual_usd"] = actual_usd
    if actual is not None:
        record |= actual
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record) + "\n")
    return record
