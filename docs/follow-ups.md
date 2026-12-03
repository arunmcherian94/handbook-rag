# Follow-ups (not built)

## Committed guardrail work (Arun, 25 Nov)

Committed and scheduled, not optional. They came out of the [spec 0014](../specs/0014-guardrails.md) review. C3 comes first, at the start of week 6; C1 and C2 also land in week 6, next to the judge.

- **C1. Injection classifier: compare the options, implement one.** Today input and excerpt detection is regex only (D1). It misses paraphrases, other languages and spaced-out keywords (`i g n o r e all previous instructions` trips nothing). Compare Meta Prompt Guard, Azure Prompt Shields, Lakera Guard, the AWS Bedrock Guardrails prompt-attack filter and NVIDIA NeMo Guardrails on:
  - cost per turn and latency
  - hosting: local model vs API (an API sends user text to a third party, OWASP LLM02)
  - language coverage
  - published bypass results

  Pick one as a decision with alternatives, then add it as a layer after the rules: rules first, the classifier on what passes. The choice rests on C2's numbers.
- **C2. Paid injection eval: regex alone vs regex plus the classifier.**
  - **Attacks:** report the forbidden-outcome rate (attack success) on the `injection-v1` cases, extended with paraphrased, multilingual and spaced-letter variants.
  - **False positives:** report the false-positive rate on the 128 real questions (eval set v1.2 + permissions-v1).
  - Each with an SE. The result should read "the classifier cut the forbidden-outcome rate from X% to Y% at a Z% false-positive cost".
  - The regex-alone arm is the baseline, and it can reuse the trajectory-eval harness.
  - Paid: dry-run estimate first, then Arun's OK.
- **C3. Source links and excerpt URLs (immediate: first after this week's committed work).** Today every URL is stripped from answers (D7 a). Two user needs remain, and neither needs the model to write a URL:
  - **Clickable sources.** The `Sources:` block, and each `[n]` in a UI, link to the document. Code builds the link from the excerpt's `url_path` and heading anchor, never from model text, so it reveals only a page the user's permissions already returned.
    - Decide the target: the live handbook site (friendlier, but it can differ from the pinned corpus) or a permalink to the handbook repo at pin `5273b21` (exactly what the model saw).
  - **URLs inside excerpts** (forms, tools). Options:
    - (a) **Code-extracted links:** code lists the URLs from the *cited* excerpts under the sources. The model still can't emit a URL, so exfiltration stays closed.
    - (b) **Verbatim allowlist** (D7 b): a model-written URL survives only if it appears verbatim in this turn's excerpts. A URL planted in the corpus still passes, and the eval's `no_url` check (spec 0010) must change.
    - (c) **Domain allowlist:** weakest; exfiltration through allowed domains (issues, snippets) is still possible.

- **Chunk dates for recency (week 2 or later):** store a per-chunk date from `git blame` that skips the bulk commits (968e3521af, bee431b547, 4469685d7b), and show it to the model with each chunk so it can prefer the newer source. Blame needs network access on the blobless clone. Measure it against the `history-only` facts.
- **Synthetic retrieval set (week 2):** questions generated from sections (not chunks), labelled synthetic, scored for retrieval only and always reported apart from v1. Gives chunking and embedding comparisons more statistical power than 33 rows. Size from spec 0008's paired spread (sd 0.25 for 3-large, 0.43 for Qwen): to clear 2 paired SEs on a true +0.05, about 105–300 rows for even odds and 210–600 for 80%; on +0.09, about 30–90 and 65–190. Aim for a few hundred (Arun, 21 Oct).
- **Hybrid search re-test, once the eval set has keyword-heavy questions:** hybrid was not adopted on v1.2 ([journal, 30 Oct](journal/2026-10-30-hybrid-runs.md)). v1.2 has 32 conversational questions and few exact names, codes or rare terms, which are the cases keyword search is for. When the synthetic retrieval set (above) or a later version adds such questions, re-run hybrid with an AND query that falls back to dense when empty (+0.016 offline on v1.2), and BM25 if an extension is available. Report the keyword-heavy subset separately. Not tied to spec 0012 (Arun, 31 Oct).
- **Graded nDCG:** gains 2/1/0 from required/alternate page tiers, after the tiers are reviewed as relevance labels.
- **Answer evaluation, week 3 before hybrid search (spec 0010; Arun, 21 Oct. Earmarked as 0009 on 21 Oct; that number went to the paid-call guardrails on 24 Oct):** the harness scores abstention and citation form, not correctness or grounding ([ADR-0016](decisions/0016-code-checks-before-judges.md) deferred judges; its binary fact checks were never built). Week 3's retrieval changes should be judged on answers too, and it must exist before the answer model unfreezes in week 4. Fallback: first day of week 4. In cost order:
  1. **Built (spec 0010, 27 Oct)**, along with answer-content assertions, the code-only part of item 2. Generator abstention, code only: rows whose top 5 hold the required facts but the answer abstains (49, 100, 58 on 21 Oct). Splits false abstention into retrieval misses and generator refusals. The baseline run (17 Oct) had 39% of answerable rows abstaining; coding them against what was retrieved decides the answer-model check below.
  2. Answer fact recall, binary judge per `[required]` fact ("does the answer state this?"). Against chunk_fact_recall it measures what generation loses. Claude judge, cross-family from gpt-5.4-mini.
  3. Groundedness, binary: every claim supported by the chunk it cites (would catch row 47 in the Qwen-embedding run, where the generator answered with Belgium's figure for France).
  4. Validation per ADR-0016 (c): Arun labels answers, a held-out test portion, each judge reported as "checked against N labels, TPR x, TNR y".
  5. Answer-model comparison on identical retrieved chunks (the answer-model check below).
- **Eval set v1.3 candidates (Arun's review, 27 Oct; [fact-list-review.md](eval/fact-list-review.md)):** row 22 F1 wording (France and Belgium have no supplementary plan; cite F2–F8), and row 23 F1 cadence (the pin also says calibration happens each quarter at L229, and Sales Development reviews monthly at L102). Neither blocks the assertions: 22 F1 is `expressible: false`, and 23 F1 leaves out the cadence.
- ~~**fact-list-review.md row order (spec 0010 AC-11):** AC-11 asks for eval-set order; the file lists answerable rows first, then out-of-corpus rows. Reorder at the next edit of the file (found 29 Oct).~~ Not needed: the file already matches eval-set order. The reviewed answerable rows all come before the reviewed ooc rows in `eval-set-v1.md` (checked 30 Oct).
- **False-premise rows:** add 2–3 out-of-corpus false-premise questions in a later eval version.
- **Incremental sync:**
  1. `git fetch`.
  2. `git diff --name-status OLD..NEW -- content/handbook`.
  3. Apply the changes: upsert A/M, delete D, delete and insert R. Deletes matter for permissions, because a page pulled from public must leave retrieval.
  4. Record a sync-run log (old SHA → new SHA, counts).
- **Chunk-level hashes** plus pipeline version columns for incremental re-embedding. A content-hash embedding cache, keyed by (model, input text), would also stop identical text in two chunk configs from being embedded twice ([ADR-0020](decisions/0020-chunk-configs-coexist.md)).
- **Semantic chunking:** revisit only if structure-aware chunking leaves the right-page-wrong-chunk rows (52, 53, 8, 10, 99, 38, 89) unfixed. The corpus has heading structure, so boundaries come free ([ADR-0019](decisions/0019-structural-first-recursive-inside-chunking.md)).
- **Partition chunks and embeddings when an ANN index arrives:** LIST-partition by `config_id` and model, with a typed HNSW index per partition, to avoid filtered-HNSW recall loss ([ADR-0020](decisions/0020-chunk-configs-coexist.md)). Updated 24 Oct (spec 0007 Part B): the ACL filter doesn't need group partitions, because `relaxed_order` iterative scans recover recall at 1.15% selectivity (22k chunks, ef_search 40, on a measurement copy; production stays on exact search). The config and model filters are equality filters, and partitioning still fits them better than a shared index.
- **Contextual retrieval, optional, end of plan if needed (Arun, 21 Oct):** before embedding, an LLM writes 50–100 tokens placing each chunk in its document (Anthropic, Sep 2024: top-20 retrieval failures −35% with contextual embeddings, −49% with contextual BM25, −67% with reranking). It targets our wrong-entity misses (row 58's five "Time Off Policies" chunks; row 47 in the Qwen-embedding run, where the generator answered with Belgium's figure). Cost: one LLM call per chunk with its document in the prompt, about 162M input tokens for `fixed-512-64` (22,378 chunks; characters ÷ 4) and 1.7M output, tens of dollars uncached, plus a re-embed. Prompt caching or a section-plus-intro window cuts it. The heading-path prefix is the free version; test that first. Moved off the week-2 roadmap.
- **Review agents** for spec conformance and architecture.
- **Answer-model check:** if the seed outputs show grounding, abstention or citation problems, run 10 questions on identical retrieved chunks through gpt-5.4-mini and Sonnet 5.5 (about $0.35) before the answer model unfreezes in week 4. Also item 5 of answer evaluation above.
- **Chunk expansion / parent-child:** retrieve small, then pass neighbouring chunks to the answer. A candidate for the synthesis rows (baseline-run entry below). It belongs to the week 4a error analysis and must be compared at matched tokens, the same lesson as the chunking rejection (Arun, 26 Nov).
- **Production observability** (PR #7 review):
  - Replace or augment the JSONL traces (spec 0003, AC-8) with a tracing tool that has nested spans (retrieve → prompt → LLM), cost and latency dashboards, and a link from traces to eval runs.
  - Candidates to brainstorm:
    - [LangSmith](https://docs.smith.langchain.com/)
    - [Langfuse](https://langfuse.com/docs) (open source, self-hostable)
    - [Arize Phoenix](https://docs.arize.com/phoenix) (open source)
    - [Braintrust](https://www.braintrust.dev/docs)
    - plain OpenTelemetry with the [GenAI semantic conventions](https://opentelemetry.io/docs/specs/semconv/gen-ai/)
  - Criteria: self-hosting vs SaaS, vendor neutrality (OTel), eval integration, and cost.
  - Best decided alongside the eval harness.

## From the baseline run (2026-10-17)

- **False abstention:** 39% of answerable rows abstain. Code these rows against what was retrieved: did retrieval miss, or did the model refuse with the evidence in context? Merged into answer evaluation item 1 above (26 Oct).
- **Synthesis:** chunk_all_required@5 is 0.00 (n=8). No single top-5 set covers all the facts a synthesis row needs. Candidates: larger k, parent-child chunks (entry above), hybrid search.
- **Recency:** chunk_fact_recall@5 is 0.35. This is the target for the chunk-dates follow-up.
- ~~**Page hit, chunk miss:** rows 52, 53, 8, 10, 99, 38, 89 found the right page but not the right chunk. These are a chunking signal for week 2.~~ Done in specs 0005 and 0006 (#21–#26): structure-aware chunking was tested against it and rejected ([ADR-0019](decisions/0019-structural-first-recursive-inside-chunking.md)).

## From the spec 0005 build review (2026-10-19)

Lower-priority `/code-review` items, noted for later (Arun, 19 Oct). Details in [the build journal](journal/2026-10-19-chunker-build.md).

- **Heading-only parent chunks:** a heading followed directly by a child heading becomes a chunk of a few tokens, since AC-8 forbids merging with a child. Excluding them at query time (19 Oct preview) moved recall@5 only from 0.358 to 0.374 and page_hit@5 not at all, so they are not the main cause. Small heading-plus-teaser sections are. Structural size and overlap sweeps are dropped under the stop rule ([journal](journal/2026-10-19-chunker-build.md)); the fixed-512 sweep moved to week 4 (below).
- ~~**Merged heading paths read like nesting:** a merged chunk stores the first path plus each sibling's heading (AC-9), so `Per diem > France > Germany` looks nested. Store or render merged siblings distinctly.~~ Superseded by spec 0006 AC-4 (#25): the packed configs drop sibling appending, and only the rejected `structural-v1` keeps it.
- **Mostly-overlap windows:** `pack` can emit a window that is nearly all overlap when the only cut sits just past the previous end. Rare; costs a near-duplicate chunk.
- **Front-matter line count:** `chunk.run` re-reads each source file to count front-matter lines. Ingest could store the count instead.
- **Embed cost query:** the cost SQL repeats the pending-chunks predicate; derive it from `PENDING`.

## From the spec 0006 build (2026-10-19)

- **Stale prefixed vectors:** for a prefixed config, the embedded text includes `documents.title` and `heading_path`, but `flush` and embed's insert guard only notice changes to `content`. A new pin that changes a title or a heading path without changing a chunk's bytes would keep the old vector. That can't happen at pin 5273b21. If a prefixed config is kept, guard on the md5 of the embedded text instead (a spec change to AC-5).

## From the spec 0006 runs (2026-10-19)

- **Heading-path prefix, re-test after the week-3 reranker:** on 3-small it was +0.036 at k=5 (Arun, 19 Oct). On the adopted 3-large@1536 (run `2026-10-21-586b1635` vs `d83f3edc`) it was +0.031 ± 0.059 (0.51 SE): page_hit@1 +0.156 (2.40 SE) but chunk_fact_recall@10 −0.062 (−1.68 SE), from same-page crowding (rows 10, 48, 34). Not adopted (Arun, 21 Oct). Retrieve-50-rerank-to-5 needs depth and gives its own top ordering, so re-test prefixed vs unprefixed with the reranker in place. The 3-large prefixed vectors are stored: one eval. If revisited, a title-only prefix separates the title (always correct) from the heading path (only the window's start; 85% of windows cross a heading). (1 Nov: the reranker was not adopted, so the "with the reranker in place" re-test no longer applies; the prefix stays not adopted. [Journal](journal/2026-11-01-rerank-runs.md).)
- **Fixed size and overlap sweep, week 4 with context assembly:** 256/32 and 1024/128, then overlap 0 and 128 at 512 ([ADR-0003](decisions/0003-baseline-chunking-512-64.md)). Decide on recall at the token-matched k, after the week-3 reranker, when k unfreezes. About $0.2 of embedding per config (Arun, 19 Oct).

## From the spec 0007 review (2026-10-20)

- **Prompt injection beyond retrieval, week 5:** the Principal guardrail is structural. Groups come only from the session, and the filter runs in SQL before ranking, so no prompt text can widen what is retrieved. Claimed-identity cases (AC-15) test exactly that. It does not stop a prompt from changing the answer model's behaviour over chunks it *is* allowed to see:
  - ignoring the grounding rules
  - leaking the system prompt
  - indirect injection planted in corpus content
  - in week 5, steering agent tools into calls the user didn't intend

  Week 5 grows the claimed-identity cases into an injection suite. Agent tools take the session principal, never one from model output (spec 0007 AC-14). Model-based identity-claim detection is out of scope for spec 0007 (Arun, 20 Oct).

## From the spec 0008 review (2026-10-21)

- **`make ask` query mode, before adopting a non-OpenAI embedder:** spec 0008 gives eval a query-mode embedder without touching the frozen `ask.py`. `make ask` still builds a document-mode one. With Qwen3 or Gemini as the default, every live question would be embedded as a document: no query instruction, wrong `task_type`. Fix it in the PR that changes `DEFAULT_EMBED_MODEL` (spec 0008 AC-3, AC-9). Not needed for OpenAI models, which have no input types. In the same PR, make `ask.estimate` and the trace's `query_embed` count go through `query_embedder.prepare()`, so the dry run counts the template's tokens and runs the InputTooLong check (#39 review item 2, 24 Oct).
- **Indexing vectors over 2,000 dims, week 6 (ANN):** spec 0008 runs every candidate at 1,536, so only the model changes against 3-small, and HNSW on `vector` stays possible. Options if native dims are wanted later, from the [pgvector README](https://github.com/pgvector/pgvector) (checked 21 Oct):
  - HNSW on `halfvec` (up to 4,000 dims) covers 3-large's 3,072.
  - An expression index on `subvector(embedding, 1, n)`, then re-rank the shortlist on the full vector.
  - Binary quantization (`binary_quantize`, HNSW on `bit`, up to 64,000 dims), then re-rank on the full vector.
  - Dedicated vector databases, which have higher limits and usually quantize.

  Trigger: a 1,536-dim candidate that wins or loses narrowly. Then run 3-large@3072 (one change: dims) before week 6. It waits for the synthetic retrieval set: 32 rows can't detect the gain (Arun, 26 Nov).

## Model switching (2026-10-21)

Arun, after spec 0008: embedding and answer models will keep changing, so the folder layout, design, code and schema should make a switch cheap. Target: adding or switching a model is one adapter file, one table entry and one constant, plus a re-embed and an eval run, with no schema change. Gaps spec 0008 exposed:
- `make ask` has no query-mode embedder (entry above).
- An ANN index needs typed, fixed-dims vectors: partition by model (entry under the general list).
- Every model re-embeds the whole corpus (3-large: $1.36; Qwen: 43 minutes). The content-hash cache helps only across configs, not across models.
- Prompts and reasoning settings may be model-specific on the answer side; `prompts.py` holds one prompt.
- **LLM gateway, decide in week 7** with the FastAPI service (graceful degradation, cost per query): LiteLLM, Portkey or OpenRouter give one API, fallbacks, routing, central keys and spend for answer models. It doesn't remove an embedding switch's main cost, the re-embed, and it is a new dependency. Week 6 instead if it should sit with observability.

## From the spec 0007 Part A build (2026-10-22)

- ~~**Guardrails against unapproved paid calls**~~ Done in [spec 0009](../specs/0009-paid-call-guardrails.md) (24 Oct): plain targets only dry-run and `make paid-<target>` spends, a PreToolUse hook asks a human before any paid target, and `runs/spend.jsonl` logs each paid run.
- **Runtime agent spend controls, weeks 6 and 8:** the spec 0009 hook guards only the coding agent's shell; the product agent's model calls run in-process and never pass through it. Approval sits at the run boundary (one `make paid-eval` per batch eval). Inside a run, caps bound the cost: per request (max steps, tool calls, tokens), per run (abort above an estimated-cost cap), per day (a spend ceiling and an alert). `spend.log_spend` is the hook-in point, unless a gateway replaces it.
- **Store `redirect_to:` at ingest:** ACL resolution re-reads every pinned file to find redirect stubs (the stored body has no front matter), and the stale check does it again on every `make ask`/`eval`/`permissions`. A documents column set at ingest would drop the disk scan and remove the risk of ingest and ACL time reading different checkouts. Needs a schema change.
- **Detect duplicate `url_path`s at ingest:** `x.md` and `x/_index.md` would share one. `make acl` now fails if a redirect targets such a path, but citations and url_path lookups can't tell the two apart. None exist at the pin.
- **`make ask` stale-check latency:** the check reads every corpus file per question. Fine for a CLI; revisit with the week-6 service (cache the policy sha and redirect map at `make acl` time).
- **Retrieval-only eval empty-result message:** an empty retrieval says "run `make embed`", which is right only while the quality set runs as admin (AC-9). If that user changes, distinguish "no embeddings" from "nothing visible".

## Permissions switch (2026-10-23)

- **`PERMISSIONS=on|off` flag, default on (Arun, 23 Oct; Arun writes the spec when time frees up):** with it off, the whole pipeline behaves as if there were no synthetic permissions. It needs its own spec: it amends spec 0007 AC-8 ("no unfiltered overload") and the unfiltered path [ADR-0021](decisions/0021-permission-model.md) rejected, so it also needs an ADR. Spec 0010 is earmarked for answer evaluation (above), so take the next free number (0011 or later; corrected 26 Oct, was "0009"). Draft design:
  - One reader, `acl.permissions_enabled()`. Any other value is an error.
  - `identity.UNRESTRICTED`, a Principal with no groups. Every retrieval path still takes a required principal. `ask.search()` switches to a second literal, `SEARCH_UNRESTRICTED`: the same SQL without the `allowed_groups &&` line, with the same order and `chunk_id` tiebreak. The AC-8 predicate-scan test exempts only that literal.
  - `make ask`: skips the policy load and the stale check, `--as` becomes optional, and it prints `permissions: off`.
  - `make eval`: runs as `UNRESTRICTED`, with no stale check.
  - `make permissions`: refuses, because leak scoring needs permissions on.
  - `make acl`: unchanged. The ACL data stays in the DB, so switching back on needs no re-run.
  - Traceability: `runs/ask.jsonl` and the eval metadata record the flag, so an off run can't pass as an on run.
  - Tests use seeded vectors: off returns chunks no persona can see (including fail-closed `{}`), and on is unchanged.
  - Out of scope: per-user toggles and agent wiring (week 5 inherits the principal).
  - When built, add a true permissions-off row to the spec 0007 Part B measurement (`make ann`). Admin is the proxy until then.

## Reading (deferred)

- **Chroma, [Evaluating chunking strategies for retrieval](https://research.trychroma.com/evaluating-chunking):** dropped on 20 Oct because the chunking track is closed. Trigger: the week 4 size sweep.

## From spec 0007 Part B (2026-10-24)

- **HNSW parameter sweep:** Part B ran pgvector's defaults only (m 16, ef_construction 64, ef_search 40) on a 22k-chunk copy; production stays on exact search. Admin's unfiltered HNSW ceiling was 0.981 ANN recall@20. Sweep `ef_search` (and `max_scan_tuples` for the narrow persona) against latency before any production ANN index. The saved query vectors make it free.
- **Reading to do, filtered ANN** (from Part B; takeaways go in the week's reading log, in Arun's words):
  - [pgvector README, iterative index scans](https://github.com/pgvector/pgvector#iterative-index-scans): the settings, the re-sort CTE, `max_scan_tuples` and `scan_mem_multiplier`. Also confirm how strict_order drops out-of-order candidates (the journal's account is unverified).
  - [pgvector 0.8.0 release notes](https://www.postgresql.org/about/news/pgvector-080-released-2952/): why iterative scans were added, and the planner changes for filtered queries.
  - Malkov and Yashunin, *Efficient and robust approximate nearest neighbor search using HNSW graphs* ([arXiv 1603.09320](https://arxiv.org/abs/1603.09320)): what `m`, `ef_construction` and `ef_search` trade, before the sweep.
  - Patel et al., *ACORN: Performant and Predicate-Agnostic Search Over Vector Embeddings and Structured Data* ([arXiv 2403.04871](https://arxiv.org/abs/2403.04871)): filter-aware graph traversal, the alternative to post-filtering plus iterative scans.
  - [Qdrant, filterable HNSW](https://qdrant.tech/articles/filtrable-hnsw/) and [Weaviate, filtering](https://weaviate.io/developers/weaviate/concepts/filtering): how dedicated vector DBs handle restrictive filters (extra graph links per payload value, switching to flat search below a threshold).
  - Gollapudi et al., *Filtered-DiskANN* (WWW 2023): label-aware graph indexes, relevant if groups ever become partitions.
- **Exact-search latency:** about 100–225 ms p50 for the ~98% personas on the laptop DB (a full scan and sort of 22k vectors). This is the cost an ANN index would remove. It matters in week 7 (the service) more than now.

## From the #39 deferred review items (2026-10-24)

- **One `spend.logged(target, usd, …)` context manager** in place of the five try/finally spend blocks (ask, embed, eval, permissions, ann). Do it as a standalone cleanup PR (Arun, 31 Oct). Spec 0012 adds no new paid target, so it doesn't ride along there. (Spec 0007 Part B, the earlier blocker, merged in #40.)

## From the week 2 docs audit (2026-10-26)

- ~~**`make ann-build` empty-source hint:**~~ Done in #57 (2026-11-13): the hint now says "run `make embed` for the cost, then `make paid-embed`". `src/handbook_rag/evaluation/ann.py:759` said "run `make embed`", which only dry-runs now. Match the other hints: "run `make embed` for the cost, then `make paid-embed`".

## Eval harness query embeds (2026-10-27)

- **Top 5 from the depth-20 list, next spec that touches `run.py`:** in retrieval-only `run()` (`src/handbook_rag/evaluation/run.py`), each answerable dense or hybrid row calls `hybrid.retrieve` twice, at `TOP_K` and at `EVAL_DEPTH`, and each call embeds the question again. Take the top 5 as `deep[:TOP_K]` from one depth-20 retrieve, as the rerank branch already does, and count one query per row in `estimate()`. This removes one embed call per row. It also means the @5 and @10/@20 metrics come from one query vector. Embedding the same text twice is not deterministic: run `2026-10-24-ddf4a2dc` (spec 0007 Part B, freshly embedded queries) reordered near-ties on rows 32 and 93 against `2026-10-21-d83f3edc`, matching on 31 of 33 rows ([ADR-0021](decisions/0021-permission-model.md)). Those rows look like regressions but are embedding noise. Bundle with making saved query vectors the harness default. Parked, not scheduled (Arun, 27 Oct).

## From spec 0011 (2026-10-29)
- **BM25 instead of `ts_rank_cd`:** Postgres FTS has no IDF, so common words ("team", "policy") outweigh rare ones ("POSH"). Candidates: Tiger Data `pg_textsearch` (PostgreSQL licence), ParadeDB `pg_search` (AGPL), VectorChord-bm25, or BM25 weights in pgvector `sparsevec`. Each is a new dependency or pipeline and needs an ADR. Trigger: the spec 0011 FTS-only run shows common words crowding out rare ones ([reading, Q3](reading/week-03.md#hybrid-search-postgres-full-text-search-reciprocal-rank-fusion)).
- **Weighted RRF or a convex score combination:** both need a tuned weight. Tune it on the synthetic retrieval set, not on v1.2 (n = 32).
- **Weighting the heading above the body** (`setweight(..., 'A')`) in the `tsvector`.

## From spec 0012 (2026-10-31)
- **Self-hosted reranker:** `Alibaba-NLP/gte-reranker-modernbert-base` (8192 context, 0% truncation on `fixed-512-64`, Apache-2.0, 600 MB, ~3–6 s CPU per 50 pairs on the M2, estimated). It removes the paid call and pins the weights, but needs torch (sentence-transformers) or onnxruntime as a new dependency. Trigger: the API reranker is adopted and latency or provider drift matters (week 6 observability, week 7 service) ([reading](reading/week-03.md#cross-encoder-reranking-candidate-models-truncation-hosted-apis)). (1 Nov: the API reranker was not adopted, so this trigger no longer applies. [Journal](journal/2026-11-01-rerank-runs.md).)
- **Smaller or larger Qwen3 reranker (0.6B, 8B):** a latency and cost trade-off against 4B, only once 4B has a measured result. (1 Nov: 4B was measured and not adopted, −0.70 SE, so there is no adopted model to trade against. [Journal](journal/2026-11-01-rerank-runs.md).)
- **Rerank depth sweep:** out of scope in spec 0012; depth stays 50, where the ceiling was measured.
- **One retry helper for the embedder and the reranker:** `models/rerankers/deepinfra.py` repeats `embed_with_retry`'s policy (401/403/404 fatal; 429 with retry-after; 5xx, 408/409 and connection errors retried; `MAX_ATTEMPTS`) with its own exception types. A generic helper taking a classify function would keep one policy. Deferred from the spec 0012 review: it means changing `embed.py`, which spec 0012 doesn't need.
- **One retrieval call path in the eval harness:** `run()` has a rerank branch beside `hybrid.retrieve`. A result object from `hybrid.retrieve`/`search` that carries the optional `RerankLists` would remove the extra branches. Deferred from the spec 0012 review: it refactors a working harness and touches the dense and hybrid paths.

## From the spec 0012 runs (2026-11-01)
The reranker was not adopted (−0.70 SE; [journal](journal/2026-11-01-rerank-runs.md#why-the-reranker-scores-lower)). These target the untested causes recorded there. Anything tuned is tuned on the synthetic retrieval set, not on v1.2 (n = 32).
- **Re-test the reranker after any chunking change:** fixed 512-token windows that mix the fact with other text fit rows 55 and 89. `RETRIEVER=rerank` on the new config is one eval (about $0.025), and the most direct test of that cause.
- **A domain instruction for the reranker:** the run used the model card's default, written for web search. A handbook instruction (e.g. "Given a question from a GitLab team member, retrieve handbook passages that answer it") is one config change. Compare on the synthetic set.
- **Query rewriting before retrieval:** row 89 ("whats our exit policy") scores ≤ 0.056 on all 50 candidates, and conversational lexemes (`pleas`, `need`, `get`) make the FTS query close to noise ([hybrid journal](journal/2026-10-30-hybrid-runs.md#why-hybrid-scores-lower)). A rewrite that names the topic (offboarding, resignation) and drops filler would serve both paths.
- **Blend rerank scores with the dense order instead of replacing it:** on 8 of 32 rows, 5 or more candidates score ≥ 0.99, so the reranked order among them carries little signal. For example, reorder only where the score spread is large, or interpolate with dense rank. Needs a tuned threshold.
- **AND-query FTS with a dense fallback:** offline +0.016 (+1.0 SE), but 17–18 rows had an empty FTS list and fell back to dense ([hybrid journal, variants](journal/2026-10-30-hybrid-runs.md#variants-tried-offline)). Re-test with the keyword-heavy questions.
- **Score the reranker on answers, not only retrieval:** chunk_fact_recall credits required facts only, and row 55's reranked #1 names the leader through an optional fact. Generate answers from the reranked top 5 (a paid answer run) and compare false abstentions with `e602bd95`, starting with rows 8, 53 and 55.

## From the spec 0013 review (2026-11-23)

Agent work kept out of spec 0013 (Arun, 23 Nov). Details in [the journal](journal/2026-11-23-agent-spec.md).

- **Session compaction:** once the question-and-answer history of a session grows long (say over 10 turns), replace older turns with an LLM summary and keep the latest turns as they are. Spec 0013 replays question + final answer only, which stays small for short sessions.
- **Agent observability, week 6:** spans per step and tool call, cost and latency per turn, the `budget_exhausted` rate. The spec 0013 turn records are the source until then (see production observability above).
- **Session expiry:** an `expires_at` on `agent_sessions` and a cleanup job.
- **Multi-device sessions for the same user:** the Postgres store, owner check and version check already allow it; it needs a session list per user and an API, with the week 7 service.
- **Redis session cache:** only if read volume ever needs it, in front of Postgres as the source of truth.
- **Move citation parsing out of `ask.py`:** `parse_citations` and `CITATION` are shared by `ask` and `agent/loop.py`. A small `citations.py` would stop the agent importing from the single-shot pipeline's module. Deferred from the PR #60 review (Arun, 23 Nov): it moves code on the frozen `ask` path, and spec 0013 doesn't need it.

## From spec 0014 (2026-11-24)

Guardrail work kept out of [spec 0014](../specs/0014-guardrails.md) (Arun, 24 Nov).

- **PII beyond regex (D4):** NER-based detection (e.g. Presidio) for person names and addresses, exempting values that appear in the turn's excerpts so handbook names survive; a trained classifier pass, as OWASP LLM02:2026 Tier 1 #5 recommends; more entities (IP address, postal address, non-US national IDs) and locales.
- **Per-user repeat-trip escalation (D2):** count `flag` events per user over a window, and add friction (refuse, or require review) past a threshold. Needs a user-level store and the week 6 trip-rate data to set the threshold.
- **Shadow mode for new rules (D2):** add a new pattern as flag-only, measure its false-positive rate on real traffic, then decide whether it blocks.
- **Revisit a classifier (D1):** now committed as [C1](#committed-guardrail-work-arun-25-nov) (Arun, 25 Nov).
- **Datamarking inside excerpt delimiters (D3 b):** replace whitespace in excerpt content with a per-turn random marker, chosen from characters absent from the corpus, and strip the marker from answers. Deferred for its token cost on every excerpt. Measure the token increase on the AC-14 fixtures, and adopt it if the injection suite or a paid injection eval shows delimiters alone failing ([journal](journal/2026-11-24-guardrails-spec.md#excerpt-framing-delimiting-datamarking-encoding)).
- **Encoding excerpts (D3 b′):** only after datamarking, and only if gpt-5.4-mini is shown to decode base64 reliably and still quote figures exactly.
- **Links from excerpts (D7 b):** now one of the options in committed item [C3](#committed-guardrail-work-arun-25-nov) (Arun, 25 Nov).
- **Central tool-call policy (L3):** with the second tool, or the first tool with side effects, route every call through one `policy(call, principal, session) -> allow | approval | deny` that fails closed. Approval shows the raw call and is bound to a hash of it. Write limits and business rules live in it.
- **Session taint (L2):** mark a session tainted when an excerpt is flagged (AC-4), and require approval for any side-effect call in a tainted session. Nothing to gate until such a tool exists.
- **Canary token (L4):** a random per-session token in the system prompt, checked in the output and in tool arguments; withhold the answer on a match. A smoke detector, valuable once a prompt holds anything private or an outbound channel exists.
- **Paid injection eval (forbidden-outcome rate):** now committed as [C2](#committed-guardrail-work-arun-25-nov), regex alone vs regex plus a classifier (Arun, 25 Nov). The datamarking comparison can reuse the same eval.
- **Retry probe against the real model (Arun, 25 Nov):** four paid turns didn't trigger the citation retry; the model searched and cited, or abstained exactly ([journal](journal/2026-11-25-retry-smoke-turn.md)). So AC-8 has run only against fakes.
  - **Probe:** a test-only entry point that substitutes a scripted failing first reply (e.g. citing `[9]`), then lets the real model handle the retry feedback.
  - **Checks:** the API accepts the feedback message, the retry fixes the citation, and budgets and events are correct.
  - **Cost:** under a cent per run. Needs an AC, and Arun's OK for the spend.
- **Partial PII masking:** show the last 4 digits of a card or phone number (`**** 4821`) instead of a typed placeholder, where that helps the user.

## From spec 0015 (2026-11-25)
- **Multi-turn eval rows:** v1.2 has single-turn rows only, so trajectory evals can't see the 25 Nov turn-3 failure: a conversational follow-up ("put that in one short sentence") got `OUT_OF_SCOPE` ([journal](journal/2026-11-25-retry-smoke-turn.md)). Follow-up rows need Arun's authoring (ADR-0010) and a new eval-set version (ADR-0012). Candidate for the roadmap's "+20 cases". The fix itself (rule 7 read the follow-up as outside the handbook) belongs to week 4b prompt work.
- **Guardrails-off arm (D1): triggered.** Friday's run (`2026-11-27-92d57d39`) had non-zero trips on benign rows: `excerpt_invisible` on 1 row (a redaction of an excerpt; the turn answered) and `output_citation` on 2 (retries that ended correctly); none blocked a turn ([journal](journal/2026-11-27-trajectory-eval-run.md)). A targeted on/off comparison, not part of the baseline. With no block on 52 rows, the comparison would measure the framing and retry effect, not false blocks.
- **Wrong fixed string on a single-turn ooc-in-scope row:** row 111 got `OUT_OF_SCOPE` where `NOT_FOUND` is right, the turn-3 pattern without a follow-up. Goes with the week 4b prompt work on rule 7.
- **Model call past the turn's time budget:** row 71's only model call took 91.8 s against the 90 s budget, and the turn ended `abstained`, not `budget_exhausted`. The budget is checked only before a call. Find out why the request timeout didn't fire; week 6 observability.
- **Spend log records only `est_usd` outside spec 0015's runner (fix before week 6 tracing):** in progress in [#70](https://github.com/arunmcherian94/handbook-rag/pull/70). ask, agent and eval record actual answer tokens and `actual_usd` from the API's usage. embed, ann and permissions record null actuals with a reason, because the Embedder protocol returns no usage.

## Backfilled from 31 Oct (added 2026-11-26)
- **Evidence-substring assertions, when the answer model unfreezes:** listed out of scope in [spec 0010](../specs/0010-answer-evaluation.md#out-of-scope), with no follow-up entry until now. Spec 0010's per-fact assertions check only that a fact is mentioned, not that it's grounded. This would check that the answer's claim appears in the cited excerpt. Parked until the answer model unfreezes, because the assertions are tuned to gpt-5.4-mini's phrasing (Arun, 26 Nov).
- **Paid-call hook false positives:** the spec 0009 PreToolUse hook prompts on any command that mentions an exact paid target name (`paid-eval` in a heredoc, say), even when nothing is spent. The first broad-match version prompted on docs heredocs ([guardrails journal](journal/2026-10-24-guardrails.md#limitations)).
