# How this repo is built with coding agents

The code is written by Claude Code under the rules below. Every claim links the file that states it.

## 1. Specs

Each change starts as a spec in [specs/](../specs/), copied from [the template](../specs/0000-template.md) and normally reviewed as its own PR before any build (spec 0009 shipped spec and build in one PR to fit a timebox) ([ADR-0009](decisions/0009-spec-driven-workflow.md)). A spec holds:

- **Depends on / frozen inputs**, filled in before the ACs: every model, config, run ID or data version the ACs fix, the open decision that could change it, and one handling per row: decide first, write as a rule, or accepted risk.
- **Acceptance criteria**, numbered AC-n, each testable. Plan steps and tests cite them by ID.
- **Out of scope**, a **Decisions** table (chosen vs rejected, and why), **Open questions** and **Verification**.

A real one: [spec 0015, trajectory evals](../specs/0015-trajectory-evals.md). Its frozen-inputs table writes the baseline as a rule ("the latest run on eval set v1.2 with the same model, retriever config and policy sha. Never a run ID"), because the agent could still change before the run.

## 2. Instructions vs enforcement

[CLAUDE.md](../CLAUDE.md) and the agent's memory are guidance: the agent is asked to follow them. Spending money is enforced instead, in three layers ([spec 0009](../specs/0009-paid-call-guardrails.md)):

- **Dry run by default.** Every target that spends has a `paid-*` twin; the plain target only prints an estimate ([Makefile](../Makefile)). The Python mains also need `HANDBOOK_PAID_RUN=1`, which only the `paid-*` recipes set. `make paid-agent-eval` also refuses to run without `CAP=<usd>`, a hard stop on the run's cost.
- **A PreToolUse hook** ([paid_guard.py](../.claude/hooks/paid_guard.py), registered in [settings.json](../.claude/settings.json)) asks a human before any shell command that names a `paid-*` target or sets `HANDBOOK_PAID_RUN`, in every permission mode. If it can't read the command or the Makefile, it asks.
- **A spend log**: every paid run appends one line to `runs/spend.jsonl`.

The hook matches command text, so it stops accidents, not a determined bypass (accepted risk, spec 0009). It guards only the coding agent's shell: the product agent's own model calls run in-process, approved at the start of the run and then bounded by a budget (spec 0009, Out of scope).

Only spending is enforced: the paid hook is the only hook in [settings.json](../.claude/settings.json). Everything else on this page, including never pushing to main, is instruction only.

## 3. Gates

From [CLAUDE.md](../CLAUDE.md):

1. **Plan gate:** the agent plans the build from the merged spec, each step citing the AC IDs it covers, and waits for a human to approve the plan. Anything not traceable to an AC goes to [follow-ups](follow-ups.md), not into the build.
2. **Tests** reference the AC IDs they cover.
3. **Before a PR:** `make test`, `make lint` and `/code-review`. Correctness, data-integrity, security and AC-breaking findings are fixed by default; the rest wait for a human. What review caught goes in the day's journal.
4. **Clean-room verify** from a fresh clone under `$HOME`.
5. **PR** on a new branch. Never push to main.

## 4. Progress lives outside the model

The agent's context doesn't survive a session; the repo does. State is kept in:

- [specs/](../specs/) and their status; [ADRs](decisions/); the dated [journal](journal/); [follow-ups](follow-ups.md); [NOTES.md](../NOTES.md) as the index; merged PRs.
- Run folders, `runs/eval/<id>/`, which hold the rows and run metadata so a run can be re-scored without the DB or a re-run ([spec 0015 AC-6](../specs/0015-trajectory-evals.md)); and `runs/spend.jsonl`. Both are local: `runs/` is git-ignored, and the committed copies of eval results are in [docs/eval/results/](eval/results/).
- For a parallel build, the plan file's slice-status table ([orchestrate skill](../.claude/skills/orchestrate/SKILL.md)).

Resuming means re-reading that table and `git status` and re-running the tests of finished slices, not trusting what the agent remembers ([orchestrate, Checkpoints](../.claude/skills/orchestrate/SKILL.md#checkpoints-resume-without-redoing-work)).

## 5. Lessons that changed the process

- **An unapproved paid call** (`make ask` chained onto a test command) led to the dry-run default, the hook and the spend log ([journal](journal/2026-10-22-permissions-build.md#accidental-paid-call), [spec 0009](../specs/0009-paid-call-guardrails.md)).
- **A spec froze a baseline while the embedding decision was still open**, and the ADR moved it mid-flight; the template gained the frozen-inputs table ([journal](journal/2026-10-22-spec-0007-amendment.md), [week 2](weekly/week-02.md)).
- **A scorer bug passed review and tests** because the test fixtures had the same wrong data shape; the real run showed every ask row as answered (1.000). Now fixtures match the real data shape, and a missing field fails loudly instead of defaulting ([journal](journal/2026-11-27-trajectory-eval-run.md#build-and-review)).
