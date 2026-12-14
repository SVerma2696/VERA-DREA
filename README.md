# VERA-DREA (ECE 371H Honors Project)

Evidence-guided self-correction for repository-level vulnerability detection.

Team: Saksham Verma, Renan Solak, Tamanna Chandak, Raj Kangriwala.
Final report submitted to the TA on **Mon Dec 14, 2026** (deadline Tue Dec 15).

Built on DREA (Sun & Meng, 2026, https://github.com/huhusmang/DREA); DREA's
original README is in `DREA_README.md`. DREA's license is not finalized
(see `LICENSE`), so keep this repository **private**.

## Start here

- **Final report:** [`report/VERA-DREA_report.pdf`](report/VERA-DREA_report.pdf). Its LaTeX
  sources are in `report/` as `.txt` files (see "Report" below).
- **Main result** (80 held-out test pairs of RepoPairBench, DeepSeek V3.2): DREA gets 19/80
  pairs right; with our verifier feedback it gets **28/80** (McNemar p = 0.016) for
  $17.08 extra over all 80 pairs. Unguided exploration also reaches 28/80, but at
  $58.47. Full table: `code/results/summary_deepseek-v3.2_test.csv`.
- **Where things are:** the pipeline is in `code/` (`feedback_loop.py`, `run_batch.py`), the
  verifier in `code/core/verifier.py`, results and figures in `code/results/`, the benchmark
  list in `data/`, and the report in `report/`.

### Branches and tags

| Branch / tag | What is on it | Status |
|---|---|---|
| `main` | The final version: code, results, README and report. Same as `saksham-pipeline` as of Dec 14. | Final |
| `saksham-pipeline` | The working branch where the pipeline was built and everyone's work was merged (it contains `raj-verifier` and `tamanna-eval`). | Final, same as `main` |
| `raj-verifier` | Raj's verifier tuning: standard-library and method-call filtering (#2) and protection checks for CWE-601/79/502/94 (#5), Nov 28. | Merged into `saksham-pipeline` |
| `tamanna-eval` | Tamanna's lucky-hit script (`lucky_hits.py`) and the first development results, Nov 24. | Merged into `saksham-pipeline` |
| `raj-baseline` | Raj's first prototype (`vera_drea_mvp.py`) on a small hand-made benchmark, Nov 15-16, before we moved to DREA's code and RepoPairBench. | Kept for history, not merged |
| tag `v1-frozen` | The code frozen on Nov 29, before any test pair was run. | Tag |
| tag `v1.1-frozen` | `v1-frozen` plus a fix for a Windows dataset build error; all test runs used it. | Tag |

## Research questions
1. Does verification feedback improve actual **detection**, not just explanations?
2. Can it fix flawed reasoning **without new false positives**?
3. Are the gains **worth the extra compute/inference cost**?

## How to reproduce the results

1. **Setup** (section "Setup (everyone)" below): clone (branch `main`),
   `cd code`, `uv sync`, `uv run smoke_test.py`, and an OpenRouter key in `code/.env`.
2. **Test runs** (section "Shared test runs"): the frozen code is tag `v1.1-frozen`;
   `uv run run_batch.py --split test --build --model deepseek-v3.2 --workers 2` runs all 80
   pairs (we split them 20 each with `--start`). About $107 in API credit at list prices.
3. **Tables, lucky hits, figures and the judge** (section "Final analysis", steps 1-7).
4. **Verifier time** (free): `uv run time_verifier.py --split test --dataset-dir ../dataset`.

Every number in the report comes from `code/results/` and these commands.

## Conditions compared (all start from the same DREA round 0)
| Condition | What it is | Answers |
|---|---|---|
| `drea` | DREA as published (round 0) | baseline |
| `self_refine` | Self-Refine: critique + refine, no new evidence | is new evidence needed? |
| `explore` | more exploration, model picks what to check | is it just more compute? |
| `verified` | **ours**: claim-level audit + targeted Explorer requests | the method |
| `verified+gate` | ours + evidence gate (VULNERABLE needs uncontradicted evidence) | does the gate cut false positives? |
| `filter` | verify-then-discard (RepoAudit/VERA style), no feedback | is correcting better than discarding? |

## Models and OpenRouter
We run every model through **OpenRouter** (openrouter.ai): one account gives us
both models, we pay only per token, and nobody needs a GPU (a local 3B model was
too slow and too weak for repos this size). Same model choices as the DREA paper:

| Role | Model | `--model` id | Price (per 1M input tokens) |
|---|---|---|---|
| Planner + Explorer | DeepSeek V3.2 (`deepseek/deepseek-v3.2`) | `deepseek-v3.2` | about $0.26, much less with caching (we see ~90% cache hits) |
| Judge (reasoning accuracy) | GPT-4.1 (`openai/gpt-4.1`) | `gpt-4.1-judge` | about $2 |

Check that a key works with `uv run check_model.py deepseek-v3.2` (costs a fraction
of a cent). We also tried Azure for Students for the judge, but the student
subscription is not allowed to create Azure OpenAI resources, so OpenRouter is the
only provider.

**One shared account (Saksham's).** We keep using Saksham's OpenRouter account
and his existing key, so there is one balance and one place to see the spending.
Nobody else needs to sign up:
1. **Raj, Renan and Tamanna:** send Saksham your share (see the budget table) so he
   can add it as credit. Everyone has paid: Raj (Nov 23), Tamanna (Nov 24) and Renan
   (Thu Nov 26, a day after the deadline). Saksham has already put in $35 for the setup
   and dev runs. The course has no funding for API credit (Shayan, Nov 24).
2. **Saksham:** keeps using his own key for his runs. In OpenRouter, **Keys**, then
   **Create Key**, once per teammate (name it after them), with the credit limit
   from the budget table, created once that teammate's share has arrived. Each key
   can only spend its own limit, and the Activity page shows each person's spending.
   Send each key **privately (DM)**, never in the server channel.
3. **Everyone:** put your key in `code/.env` in BOTH `OPENROUTER_API_KEY` and
   `VLLM_API_KEY` (see `.env.example`). Never commit `.env` or paste the key anywhere.

**Budget (measured Nov 16-22):** the dev runs cost **$23.43** for 11 pairs
(22 jobs; one job = one pair version with DREA round 0 plus all follow-up
conditions). Without a cap that is about **$0.90 per job**, mostly from the unguided
`explore` condition. From Nov 24 every feedback round has an **Explorer budget of
500,000 tokens** (same for all conditions, as the proposal's "same budget" design
says). **Measured with the budget (Nov 25 dev reruns): $3.08 for 6 jobs, about
$0.51 per job, and 16-47 minutes per job.** So 40 jobs with 2 workers take about
11 hours and cost about $20.

| Plan | Test pairs | Test jobs | Test cost | Judge | Each of Raj, Renan, Tamanna pays | Key limit per teammate |
|---|---|---|---|---|---|---|
| A (full benchmark, same as DREA) | 80 (20 each) | 160 | about $95 | about $10 | about **$31** | $25 |
| B (if the money isn't there) | 40 (10 each) | 80 | about $48 | about $8 | about **$15** | $13 |

Saksham already paid $35 (about $8.50 of it is still unused after the Nov 25 reruns;
he tops up his own share before his test runs). **Decision (Nov 24): Plan A, all 80
test pairs.** The course has no funding for API credit (Shayan, Nov 24), so we split
the cost: **$31 each from Raj, Renan and Tamanna** (all paid by Thu Nov 26). Plan B (40 pairs) is only an
emergency fallback, which
Shayan said is acceptable "with proper justification".

Free options we checked (Nov 24, from Shayan's suggestions):
- **UMass GenAI platform:** a chat interface; we found no API access, and it
  doesn't list DeepSeek V3.2 or GPT-4.1, so our pipeline can't call it.
- **Unity HPC / Google Colab:** can host open-weight models, but not DeepSeek V3.2
  (671B parameters), and Colab sessions time out long before a 10-hour run. Switching
  to a smaller model now would mean redoing the dev runs and tuning, and our results
  would no longer match DREA's setup. We keep the same model for every condition,
  as Shayan asked.

## Status and history (as of Thu Dec 3; the final results are in the report)
- **Test runs (Plan A): all 80 pairs done.** Saksham (`--start 0`, Dec 1), Renan
  (`--start 20`, Dec 1), Raj (`--start 40`, Dec 2) and Tamanna (`--start 60`, Dec 3) each
  have 40/40 jobs complete, checked job by job, with their logs on the shared Drive.
- **Test results (80 pairs, Dec 3)**, from `analyze.py --split test` on all four zips (160
  pair versions, 0 errors). Tamanna's official merge on Fri Dec 4 should give the same table.

  | answer | P-C | recall | FPR | fixed | broken | new FP | McNemar p | extra $ (80 pairs) |
  |---|---|---|---|---|---|---|---|---|
  | drea (round 0) | 19/80 | 0.725 | 0.637 | - | - | - | - | $0 |
  | self_refine | 19/80 | 0.475 | 0.375 | 22 | 21 | 1 | 1.0 | $1.24 |
  | explore | 28/80 | 0.675 | 0.425 | 22 | 9 | 2 | 0.029 | $58.47 |
  | verified | 28/80 | 0.637 | 0.375 | 22 | 8 | 1 | 0.016 | $17.08 |
  | verified+gate | 26/80 | 0.575 | 0.338 | 25 | 13 | 1 | 0.073 | $17.08 |
  | filter | 24/80 | 0.625 | 0.500 | 11 | 8 | 0 | 0.648 | $0 |

  `fixed` and `broken` count pair versions (out of 160) against DREA's round 0. `verified`
  fixes 22 false alarms on patched versions and adds 1, but drops 7 real bugs (recall 0.725
  to 0.637). `explore` gets the same 28 pairs for 3.4 times the extra cost ($6.50 vs $1.90
  per extra correct pair). On the first 60 pairs (Dec 2) `verified` was 18/60 vs DREA's
  13/60; the last 20 added 10 vs 6.
- **Lucky hits, strict check (Dec 5, `lucky_hits.py --split test`):** DREA is lucky on 38 of
  its 58 true positives (0.66), `verified` on 35 of 51 (0.69). So our gain comes from fixing
  false alarms on patched code, not from naming the right bug more often.
- **Lucky hits, GPT-4.1 judge (Dec 5, 400 vulnerable-version traces, $3.93 estimate):** DREA
  13 of 58 (0.224), `filter` 9 of 50 (0.18), `verified` 3 of 51 (0.059), `explore` 2 of 54,
  `self_refine` 0 of 38. Use the judge only for DREA's rate (and `filter`, which keeps DREA's
  text). For the follow-up setups it reads the last round, and it goes easier on it:
  `self_refine` gets no new evidence yet scores 0 lucky, and in all 7 pairs where it rated
  DREA Inaccurate and `verified` Accurate, `verified` kept the same CWE and function.
  Hand-check (all 30 cases, done Mon Dec 7): 14 right, 13 lucky, 3 unsure. The strict
  check agrees on 24 of the 27 decided cases, the judge on only 17 (it called 10 of the 13
  lucky answers Accurate).
- **Final TA check-in (graded): done Mon Dec 7, over Zoom.** Shayan's requirements for the
  report: the baseline (DREA) and what goes wrong with it, and how we found that out; the
  options for improving it (more exploration, Self-Refine, verify-and-discard) and why we
  chose verifier feedback; the key improvement for correctness and efficiency; the
  drawbacks and the overhead, with numbers, and whether the trade-off is worth it; and a
  stated reason for every design choice. He gives notes on the report if we submit by Dec 15.
- Pipeline runs end to end on real RepoPairBench pairs (`saksham-pipeline`).
- Dev runs done: **11 dev pairs** (dev pairs 1-10 + PyDrive2), all jobs OK.
- Fixed: verdict parsing (the answer is the message with the XML report, not
  the trailing summary; same fix in the judge), missing-verdict re-ask, API
  retry, Windows dataset build (symlinks), first evidence gate, the Explorer
  budget, (Nov 24) the function extractor, (Nov 25) tuning fixes #1, #3 and #4, and
  (Nov 28) Raj's tuning fixes #2 and #5. Smoke test: 20 checks, ALL PASS.
- **Tuning is done** (Nov 25-28, dev pairs only). Final dev numbers (Nov 29, after all
  six fixes and the reruns of galaxy, apkleaks, bot and joblib), from `reverify.py` on
  the saved answers:

  | answer | correct | P-C | broken vs DREA |
  |---|---|---|---|
  | drea (round 0) | 13/22 | 3/11 | 0 |
  | verified (no gate) | 15/22 | 4/11 | 0 |
  | verified+gate | 17/22 | 6/11 | 0 |
  | filter | 17/22 | 6/11 | 0 |

  `verified` alone: recall 0.909 (same as DREA), FPR 0.545 (DREA 0.727), 2 fixed and 0
  broken, for $3.47 extra on the 11 pairs (explore: $14.47). No SECURE round-0 answer gets
  a feedback round without a CONTRADICTED claim. Caveat: we tuned on these same 11 pairs,
  so these numbers are optimistic; the 80 test pairs are the real result. The reruns
  also redrew DREA's round 0 for four pairs, which is why DREA's P-C moved from 4/11 to
  3/11.
- Dev results before tuning (Nov 23, 11 pairs): P-C (both versions of a pair right)
  was drea 4/11, self_refine 5/11, explore 4/11, verified 3/11, verified+gate 1/11,
  filter 0/11, so the verifier conditions broke more than they fixed. Extra cost over
  DREA: explore $17.88, verified $3.97. That is what the tuning below fixed.
- What goes wrong on the patched (`sec`) versions (Saksham read them all, Nov 24;
  spreadsheet sent to Raj): the model **sees the fix every time**, then either
  switches to a different bug (apkleaks, ParlAI, bot) or argues the fix is not
  enough (Calendarinho, chuanhuchatgpt, joblib). galaxy is our own verifier's fault:
  it said "quotes no code" for a quote inside a `<code_excerpt>` tag.
- Raj's AST verifier is pushed (`raj-verifier`, Tue Nov 24) and merged into
  `saksham-pipeline`. It has protection checks for SQL injection, command injection,
  path traversal and SSRF.
- `uv run reverify.py --split dev` re-checks the saved dev answers with the current
  verifier for free (no API calls), so we tune the verifier before paying for reruns.
- Tamanna's lucky-hit script is in (`code/lucky_hits.py`, branch `tamanna-eval`, merged
  Nov 24): dev lucky-hit rate for DREA is about 30%. She found that `pred_function` was
  blank or wrong for about a third of answers; the extractor is fixed and the instances
  CSV now also has the raw `pred_location`.
- Shares: Raj (Nov 23) and Tamanna (Nov 24) paid and have their keys. Renan paid on
  Thu Nov 26 (a day late) and got his key on Sat Nov 28.
- The dev logs are on the shared Drive (`logs_dev_saksham.zip`, Nov 24), so Raj can tune on
  the same answers.
- No course funding for API credit (Shayan, Nov 24): we run all 80 test pairs and
  split the cost (see the budget table). Shayan asked us to keep documenting individual
  contributions and to tell him about missed deadlines.
- **Code freeze: Sun Nov 29** (`git tag v1-frozen` on `saksham-pipeline`). Test runs start
  the same day. **Build fix, Sun Nov 29 (`v1.1-frozen`):** on Windows some test pairs
  failed to build with `BUILD FAILED ...: git archive failed` (the dataset builder closed
  the pipe before git had finished writing), so those runs showed 38 jobs instead of 40.
  Only `data/scripts/build_paired_dataset.py` changed; the experiment code is the same and
  pairs that already built are byte-identical, so finished jobs stay valid. Renan posted "ready" on Sun Nov 29. Tamanna is away until Tue Dec 1, as
  planned, and starts her pairs then.
- Tamanna is away from Wed Nov 25 until Tue Dec 1; her tasks are scheduled around that. Her
  OpenRouter key stays valid over the break (keys don't expire; only the $25 limit applies).

## Tuning plan (Wed Nov 25 - Sat Nov 28, dev pairs only): done
Rules: tune on the **dev** pairs only (never look at test pairs before the freeze).
After every change, run the free re-check first:
`uv run reverify.py --split dev --dataset-dir C:\vera-data\dataset` (or `../dataset`).
A change is good if `broken` goes down for `verified+gate` and `filter` and no correct
answer is lost. Only then rerun 2-3 dev pairs in full (about $1-2 each).

| # | Change | File | Owner | Status |
|---|---|---|---|---|
| 1 | Verifier accepts quoted code in every format (triple-backtick and `~~~` fences, `<code_excerpt>`/`<code>`/`<code_lines>` tags, backticks; strips `Line 83:` / `503<tab>` prefixes, `&lt;` entities and comments the model added), and only CONTRADICTS when most quoted lines are missing. Fixes galaxy's "quotes no code" | `core/verdict.py` (`extract_code_quotes`), `core/verifier.py` (check 1 only) | Saksham | Done Nov 25 (`<code_lines>` added Nov 28, from Raj's review) |
| 2 | Don't flag stdlib calls or `self.`/object method calls as undefined symbols (`os.path.normpath`, `self.normpath`, `request.path_info_pop`) | `core/verifier.py` (symbol filters) | Raj | Done Nov 28 (also stopped prose like "payload (e.g., ...)" being read as a call) |
| 3 | No feedback round on a SECURE answer unless a claim is CONTRADICTED (UNRESOLVED alone is not enough); new stop reason `secure_not_contradicted`, and `reverify.py` now shows how many SECURE answers would still get a round | `feedback_loop.py` (`needs_feedback`), `reverify.py` | Saksham | Done Nov 25 |
| 4 | "Same bug" rule, in the feedback prompts only (round 0 stays plain DREA, and all three feedback conditions get the same text): if the code has a check on the path to the reported sink, give a concrete input that gets past it; don't switch bug type or sink without showing attacker input that reaches the new one | `core/prompts/feedback.py` | Saksham | Done Nov 25 |
| 5 | Add an open-redirect (CWE-601) protection check next to the XSS (CWE-79), deserialization (CWE-502) and code-injection (CWE-94/95) checks; find out why apkleaks and chuanhuchatgpt were missed even though CWE-22/78 are covered | `core/verifier.py` | Raj | Done Nov 28 (CWE-601, 79, 502, 94/95, plus `shlex.quote` for CWE-78; the misses came from too-broad bypass keywords) |
| 6 | Write up chuanhuchatgpt (`assert` skipped under `-O`) and Calendarinho (`ALLOWED_HOSTS`) as label disagreements in the report's Limitations | report | Saksham | In the report, by Mon Dec 7 |

The spreadsheet (`VERA-DREA_false_positives.xlsx`, Nov 25, updated by Raj on Nov 28) has one
row per patched pair with the pattern and the fix that targets it.

Full reruns (move each pair's old logs out of `code/logs` first; about $1-2 per pair):
- **Wed Nov 25, after #1, #3 and #4:** galaxy (`95115f47`, fixes 1 and 3), apkleaks
  (`193c77fa`, fix 4) and bot (`0dc2e99d`, fix 4).
- **Sat Nov 28 night, after Raj's #2 and #5 are merged:** joblib (`1b48a788`, fix 5);
  ran Sun Nov 29 (2 jobs, 0 failed).

## Who does what (with deadlines)
Everyone owns one part of the code, runs **a quarter of the test pairs** (20 in
Plan A, 10 in Plan B) on their own laptop with their own key on the shared
OpenRouter account, and writes one report section.

### Raj: verifier
- [x] **Tue Nov 24:** pushed `raj-verifier` (AST checks, failure codes, Explorer requests).
- [x] **Tue Nov 24:** sent his share.
- [x] **Tue Nov 24:** agreed to merge `raj-verifier` into `saksham-pipeline`.
- [x] **Tue Nov 24:** got his OpenRouter key (limit $25).
- [x] **Wed Nov 25:** put your key in `code/.env`; run `uv run check_model.py deepseek-v3.2`.
      Then, on `raj-verifier`, run `git merge origin/saksham-pipeline` **before** you edit
      `core/verifier.py` (fix #1 changed check 1 in that file on Nov 25), and run the smoke
      test (20 checks, ALL PASS).
- [x] **Wed Nov 25:** get the dev runs onto your laptop for tuning: download
      `logs_dev_saksham.zip` from the shared Drive, unzip it into `code/logs`, then build
      the dev pairs (no API calls):
      `uv run run_batch.py --model deepseek-v3.2 --split dev --limit 10 --build --dry-run`
      and `uv run run_batch.py --model deepseek-v3.2 --ids 4f4ba85c --build --dry-run`.
- [x] **Wed Nov 25 - Sat Nov 28:** tune with Saksham on the dev pairs only (see
      "Tuning plan": yours are #2 and #5). Run `uv run reverify.py --split dev` (free)
      after every verifier change: the goal is fewer `broken` for `verified+gate` and
      `filter` without losing correct answers. Hand-check 20 verifier flags in
      `results/reverify_*.csv` (start with Saksham's spreadsheet of the patched pairs)
      and fix false alarms. Push to `raj-verifier`; Saksham merges it.
- [x] **Sat Nov 28 (3:09 PM, on time):** protection checks for XSS (CWE-79), unsafe
      deserialization (CWE-502), code injection (CWE-94/95) and open redirect (CWE-601),
      plus fix #2; pushed to `raj-verifier`. Smoke test ALL PASS.
- [x] **Sun Nov 29 - Wed Dec 2:** your test pairs: 40/40 jobs, logs on the Drive (Dec 2,
      on time).
- [x] **Figure 1** (the pipeline overview, TikZ, `report/pipeline_figure.txt`) and the
      report section "Verifier Design" (checks, failure codes, examples): sent Fri Dec 11,
      1:54 AM; both are in the report.

### Renan: setup, budget, TA check-in and report assembly
- [x] **Sun Nov 22:** shared Google Drive folder for the logs.
- [x] **Thu Nov 26:** sent Saksham his share (due Wed Nov 25).
- [x] **Sun Nov 29, before your test pairs** (was due Fri Nov 27; moved because your key
      came on Sat Nov 28): set up the repo on your laptop (pull `saksham-pipeline`, `uv sync`,
      smoke test ALL PASS), put the key Saksham DMs you in `code/.env`, run
      `uv run check_model.py deepseek-v3.2`, then one cheap real run (about $0.15):
      `uv run run_batch.py --model deepseek-v3.2 --ids 193c77fa --types vul --conditions none --build --workers 1`;
      post "ready" in Discord.
- [x] **Sun Nov 29 - Wed Dec 2:** your test pairs: 40/40 jobs, logs on the Drive (Dec 1).
- [x] **Report sections "Introduction" and "Related Work"** (DREA, VERA, RepoAudit,
      Self-Refine, JITVul): sent Fri Dec 11, 10:10-10:42 PM; both are in the report.
- [x] **Assembling the report** in the shared TeXlyre project: done by Saksham (Dec 6-11).

### Tamanna: evaluation and results (away Wed Nov 25 - Mon Nov 30)
- [x] **Tue Nov 24:** sent her share.
- [x] **Tue Nov 24:** set up the repo on your laptop (see Setup), smoke test ALL PASS.
- [x] **Tue Nov 24:** lucky-hit rate on the dev results (a script added to `analyze.py`
      or a notebook): compare `pred_cwe` and `pred_function` in
      `code/results/instances_*.csv` with RepoPairBench's labels
      (`data/repopairbench_100.jsonl`: `cwe_ids`, `vuln_data`). Wrong CWE or wrong
      root-cause function = lucky hit. Push it on a branch `tamanna-eval`.
- [x] **Tue Nov 24:** got her OpenRouter key by DM (it stays valid over the break).
- [x] **Tue Dec 1:** pull `saksham-pipeline`, put your key in `code/.env`; run the smoke
      test (ALL PASS) and `uv run check_model.py deepseek-v3.2` (done before her test run).
- [x] **Tue Dec 1:** re-run `uv run lucky_hits.py --split dev` on the fixed instances CSV
      (covered by Saksham on Sun Dec 6: DREA 3/10, verified 3/10, filter 2/6).
- [x] **Tue Dec 1 - Thu Dec 3:** your test pairs: 40/40 jobs, logs on the Drive (Dec 3, on
      time).
- [x] **Fri Dec 4 (covered by Saksham on Sun Dec 6):** the results tables and figures
      (steps 1-7 and 9 of "Final analysis"), committed in `code/results`, and her 7
      hand-check cases drafted.
- [x] **Report section "Results":** moved to Saksham (first draft in TeXlyre on Sun
      Dec 6, link in Discord).
- [x] **Wed Dec 9:** check every number in the Results draft against
      `code/results/summary_deepseek-v3.2_test.csv` and tell Saksham about any mismatch.
      Done Tue Dec 8: all numbers match; she also rewrote the hand-check sentence.
- [x] **Report section "Experimental Setup"** (the benchmark, the dev/test split and code
      freeze, the model and runs, and the measures, each with its reason): sent Fri Dec 11,
      10:33 PM; it is in the report.
- [x] **Sat Dec 12:** read the full draft and shared a detailed review, applied on Sun Dec 13.

### Saksham: pipeline and method
- [x] Feedback loop, prompts, batch runner, analysis script, smoke test, Windows fixes,
      the OpenRouter account, and all dev runs (paid $35 so far).
- [x] **Sun Nov 22:** finished the 11 dev pairs. Tried Azure for Students for the
      judge (not allowed on student subscriptions).
- [x] **Mon Nov 23:** Explorer budget (same token budget per feedback round for every
      condition, as the proposal says); dev results committed; emailed Shayan.
- [x] **Tue Nov 24:** Raj's key sent (limit $25).
- [x] **Tue Nov 24:** merged Raj's verifier and Tamanna's lucky-hit branch; fixed the
      function extractor Tamanna found; added `reverify.py`; rebuilt the dev tables.
- [x] **Tue Nov 24:** read the patched-pair mistakes in the dev runs (see Status) and
      sent the spreadsheet to Raj.
- [x] **Tue Nov 24:** uploaded the dev `code/logs` as `logs_dev_saksham.zip` to the shared
      Drive; emailed Shayan back; DMed Renan.
- [x] **Tue Nov 24:** added Raj's and Tamanna's shares as credit; Tamanna's key sent.
- [x] **Wed Nov 25:** tuning fixes #1, #3 and #4 (see "Tuning plan"), checked with
      `reverify.py`; sent Raj the false-positives spreadsheet; reran galaxy, apkleaks and
      bot in full (6 jobs, $3.08); dev results committed.
- [x] **Wed Nov 25 (night):** Renan's share hadn't arrived; logged as missed. It came on
      Thu Nov 26.
- [x] **Sat Nov 28 (night):** added Renan's share as credit and sent his key (limit $25).
- [x] **Sat Nov 28 (night):** merged Raj's new checks; added `<code_lines>` to the quote
      tags (Raj's review); smoke test ALL PASS; pushed. **Sun Nov 29:** reran joblib.
- [x] **Sun Nov 29, before the freeze:** first GPT-4.1 judge run on the dev logs
      (`--model gpt-4.1-judge`), moved from Fri Nov 27 (sick): 125 logs, no errors.
- [x] **Mon Dec 7 (Limitations):** first draft in TeXlyre (`limitations_section.tex`),
      with tuning #6: chuanhuchatgpt's `assert` checks vanish under `python -O`, so the
      model's claim is fair; Calendarinho's label holds, because Django compares
      `ALLOWED_HOSTS` entries literally and `'*'` doesn't match other hosts.
- [x] **Sun Nov 29:** froze the code (`v1-frozen`), fixed the Windows build bug
      (`v1.1-frozen`), added $20 of his own credit and started his test pairs.
- [x] **Mon Nov 30 - Tue Dec 1:** finished his 20 test pairs (reran the 2 jobs that hit an
      API error; 40/40 jobs, logs on the Drive Dec 1); added $10 more of his own credit ($65
      in total).
- [x] **Wed Dec 2:** set the final TA check-in for Mon Dec 7, 12:20-12:40; preliminary results
      on the 60 finished test pairs (see Status); check-in script.
- [x] **Thu Dec 3:** checked Tamanna's logs (40/40) and ran the full 80-pair analysis as a
      check (see Status); check-in script updated.
- [x] **Sat Dec 5:** judge run on the test logs (400/400 vulnerable-version traces on his
      key); `judge_test.zip` on the Drive; hand-check cases committed (`d3d6e6d`).
- [x] **Sun Dec 6:** did Tamanna's results build so it was ready before the check-in
      (short on time): test tables and figures, dev lucky-hit re-run, her hand-check cases, and a
      first draft of the Results section.
- [x] **Mon Dec 7, 12:20-12:40:** presented the system, the results and the wrap-up plan
      at the final TA check-in (over Zoom).
- [x] **Report sections** "Method", "Results", "Discussion", "Limitations", "Conclusion"
      and the abstract; merged everyone's sections into the full draft (Fri Dec 11);
      applied the review (Sun Dec 13); submitted the report to the TA (Mon Dec 14).

### Everyone
- [x] **Mon Dec 7, 12:20-12:40:** final TA check-in with Shayan (graded). All four attend.
- [x] **Sun Dec 6:** hand-check your cases of the 30 sampled ones (step 8 of "Final
      analysis"): all 30 done by Mon Dec 7, 10:10 AM (Saksham 8, Tamanna's 7 by Saksham,
      Renan 7, Raj 8), in the shared Google Sheet (link in Discord);
      `code/results/handcheck_test.csv` is the committed copy.
- [x] **Fri Dec 11 - Mon Dec 14:** full draft shared for comments (Fri Dec 11), revised
      version shared (Sun Dec 13), final report submitted (Mon Dec 14).

## Report

`report/` has a copy of the report's LaTeX as `.txt` files (`main.txt`, one file per
section, Raj's `pipeline_figure.txt` (Figure 1, TikZ) and `references_section.txt`; rename
them to `.tex` to compile) and the result figures (`fig_pairs_right_test.png`,
`fig_cost_test.png`), so everyone can read and edit them without TeXlyre. Sections and
authors: Introduction and Related Work (Renan), Method, Results, Discussion, Limitations
and Conclusion (Saksham), Verifier Design and Figure 1 (Raj), Experimental Setup
(Tamanna). References are a plain `thebibliography` list (no BibTeX
needed): add an entry to `references_section` and cite it with `\cite{key}`. The shared TeXlyre project was the working
copy; the submitted PDF is `report/VERA-DREA_report.pdf`. Overhead of the verifier itself
(free, no API calls): `uv run time_verifier.py --split test --dataset-dir <dataset>`.

## Shared test runs (after the freeze, Sun Nov 29)
Everyone runs the same frozen code on their own 20 test pairs, from the tag
`v1.1-frozen` (`v1-frozen` plus the Windows build fix):
```bash
git fetch --tags
git checkout v1.1-frozen
cd code
uv sync
uv run smoke_test.py   # must print ALL PASS
```
**Plan A (80 pairs, 20 each):**

| Person | Command (from `code/`) |
|---|---|
| Saksham | `uv run run_batch.py --model deepseek-v3.2 --split test --start 0 --limit 20 --build --workers 2` |
| Renan | `uv run run_batch.py --model deepseek-v3.2 --split test --start 20 --limit 20 --build --workers 2` |
| Raj | `uv run run_batch.py --model deepseek-v3.2 --split test --start 40 --limit 20 --build --workers 2` |
| Tamanna | `uv run run_batch.py --model deepseek-v3.2 --split test --start 60 --limit 20 --build --workers 2` |

**Plan B (40 pairs, 10 each):** the same commands with `--limit 10` and
`--start 0` (Saksham), `--start 10` (Renan), `--start 20` (Raj), `--start 30` (Tamanna).

**Status (Thu Dec 3):** all four have finished (40/40 jobs each, logs on the Drive).

Add `--repos <folder> --dataset-dir <folder>` if you keep the data outside the repo
(recommended on Windows, e.g. `C:\vera-data\repos` and `C:\vera-data\dataset`).
Expected: `40 job(s) to run` (Plan A) or `20 job(s) to run` (Plan B), about 11-12
or 6 hours (10-47 minutes per job, 2 at a time), and **about $25-27** or $13 (measured on
Saksham's 20 pairs, Nov 29-30: about $0.67 per job). Your key's limit is your $31 share
(raised from $27 on Nov 30), so tell Saksham if a job fails with `403 Key limit exceeded`. If it stops, run the same
command again: it only redoes unfinished or failed jobs. Keep the laptop plugged in
and awake, and don't close the terminal until you see `done:`.

**Lessons from the first test run (Nov 29-30):**
- **Don't press Ctrl+C.** On Windows it only stops the progress output; the jobs keep
  running in the background and keep spending. To really stop, close the terminal tab.
- **`OK` is not always done.** A job can print `OK` but still have one condition that hit
  an API error (for example `BadRequestError: Error code: 400 - Provider returned error`
  in `code/logs/_batch/<pair>_<type>.out`). When your run ends, run the same command with
  `--dry-run`: it must show `0 job(s) to run`. If it lists jobs, run the command again
  without `--dry-run`; it redoes only those, from round 0. If the same job fails twice,
  post the error in Discord instead of retrying again.

**Already started on `v1-frozen` and saw `BUILD FAILED ...: git archive failed`
(38 jobs instead of 40)?** Let your run finish. Then `git fetch --tags`,
`git checkout v1.1-frozen`, and run the same command again: it skips every finished job,
builds the missing pair and runs only its 2 jobs.

When it finishes, zip your `code/logs` folder as `logs_<yourname>.zip` and upload
it to the shared Drive folder. Tamanna unzips all four into her `code/logs` and
runs `uv run analyze.py --model deepseek-v3.2 --split test`.

**Zip layouts differ:** some zips have the pair folders at the top, others inside a `logs`
folder. Either way, each pair folder (for example `Calendarinho_5b0e19c8`) must end up
directly inside `code/logs`, not in `code/logs/logs`. Saksham's zip also holds the dev pairs;
`--split test` ignores them.

## Final analysis (Dec 5-6)

All of this is free except step 6 (the judge, about $4). Run every command from `code/`,
after `git pull` on `saksham-pipeline`. Only the person building the results (Tamanna,
or Saksham if she can't) commits `code/results`, so two people never commit the same
CSVs.

1. **Merge the four zips.** Download `logs_saksham.zip`, `logs_renan.zip`, `logs_raj.zip`
   and `logs_tamanna.zip` from the Drive (for example to `C:\vera-data\zips`), then:
   `uv run merge_logs.py C:\vera-data\zips\logs_saksham.zip C:\vera-data\zips\logs_renan.zip C:\vera-data\zips\logs_raj.zip C:\vera-data\zips\logs_tamanna.zip`
   It finds the pair folders whatever the zip layout. Expected: four lines like
   `logs_raj.zip: 20 pair folders (20 test), 400 files copied, 0 already there`, then
   `test pairs in ...\code\logs: 80/80`. About 1 minute.
2. **Check nothing is missing:**
   `uv run run_batch.py --model deepseek-v3.2 --split test --dry-run`.
   Expected last line: `0 job(s) to run with 2 worker(s)`.
3. **Results table:** `uv run analyze.py --model deepseek-v3.2 --split test`. It must match
   the table under Status (Verified 28/80, DREA 19/80, 0 errors). Writes
   `results/summary_deepseek-v3.2_test.csv` and `results/instances_deepseek-v3.2_test.csv`.
4. **Lucky hits (strict check):** `uv run lucky_hits.py --split test`. Expected: DREA 58 true
   positives, 38 lucky (LHR 0.66); verified 51, 35 lucky (0.69).
5. **Figures:** `uv run --with matplotlib make_figures.py`. Writes
   `results/fig_pairs_right_test.png` and `results/fig_cost_test.png` (one ACM column wide).
6. **Judge (Saksham, about $4, 15-30 minutes):**
   `uv run judge_test.py --types vul --dry-run` (expected: `to judge: 400`, about $3.93),
   then `uv run judge_test.py --types vul` (expected: `done: {'ok': 400}`; if some fail,
   run it again, since judged traces are skipped). Then
   `uv run judge_test.py --types vul --export C:\vera-data\judge_test.zip` and upload the
   zip to the Drive. Only vulnerable versions are judged, because the lucky-hit rate only
   uses them.
7. **Add the judge outputs to the tables:** download `judge_test.zip`, then
   `uv run merge_logs.py C:\vera-data\zips\judge_test.zip` (expected: `400 files copied`)
   and run steps 3 and 5 again: the `LHR` column is now filled. `uv run lucky_examples.py`
   lists report examples: pairs where DREA was lucky and ours named the right bug (none on
   the test pairs; judge-only flips on an unchanged answer are listed as noise), and the 22
   false alarms that ours fixed. The report example is flask-multipass_6cd43b15.
8. **Hand-check (everyone):** the 30 cases are already committed (Saksham 8, Raj 8, Renan 7,
   Tamanna 7). Read your cases on GitHub in `code/results/handcheck_test/case_NN.md` and put
   `right` (the real bug, for the right reason), `lucky` (right verdict, wrong bug or reason)
   or `unsure`, plus one line, in the shared Google Sheet of `handcheck_test.csv`.
9. **Commit (results person only):** `git add code/results` (the hand-check files are
   already in), then
   `git commit -m "Test results: 80 pairs, all setups"` and `git push`.

## Setup (everyone)
Needs Git and uv. uv installs Python 3.13 by itself.
```bash
git clone https://github.com/rajkangr/VERA-DREA.git
cd VERA-DREA
git checkout saksham-pipeline
cd code
uv sync
uv run smoke_test.py         # should print ALL PASS (fake models, no API keys)
```
Make your own `code/.env` from the template (git-ignored; never commit it):
Windows `copy ..\.env.example .env`, Mac `cp ../.env.example .env`.
Then put the key Saksham DMs you in it (both `OPENROUTER_API_KEY` and `VLLM_API_KEY`).

Windows: run `git config --global core.longpaths true` once, and keep `repos/` and
`dataset/` outside OneDrive (they are large).

## Run experiments (from `code/`)
```bash
# one pair, both versions, all conditions (builds the pair if missing)
uv run run_batch.py --ids 00c73b6e --build --model deepseek-v3.2 --workers 2

# dev split (20 pairs): tune prompts and the verifier here ONLY
uv run run_batch.py --split dev --build --model deepseek-v3.2 --workers 2

# every feedback round is capped at 500,000 Explorer tokens by default;
# change it with --explorer-budget N (0 = no cap; round 0 is never capped)

# re-check the saved answers with the current verifier (free, no API calls)
uv run reverify.py --split dev --dataset-dir ../dataset

# results table (prices default to OpenRouter list prices)
uv run analyze.py --model deepseek-v3.2 --split dev

# reasoning accuracy / lucky hits: DREA's GPT-4.1 judge (costs money, ~$1 per 100 traces),
# then analyze.py again to fill the LHR column
uv run python -m process.eval.assess_logs --logs-root logs --model gpt-4.1-judge --dataset-dir ../dataset
```
`run_batch.py` skips work that is already done, so re-run it after a crash.
Use `feedback_loop.py` / `run_batch.py`, not DREA's `main.py`: `main.py` looks
for the repository snapshot in a folder that `build_paired_dataset.py` never creates.

Outputs: `code/logs/<pair>/<vul|sec>/<model>/<condition>/` holds a `.jsonl`
trace (scored by the judge) and a `.rounds.json` summary per run;
`code/results/` holds the CSV tables.
