# Implementation report — Claude, 27 November 2026

Companion to `CLAUDE-INDEPENDENT-REVIEW.md` (findings F1–F6). Changes are in the development repository only and are
**uncommitted** (the repository already held ~98 uncommitted changes from the previous agent, which were preserved).
Production (`~/MiroFish-Offline`, containers `mirofish-offline` / `mirofish-neo4j`, API :5001) was not modified or restarted.

## Fixes

### F1 (Critical) — development classic UI wrote to production — FIXED and verified
* Root cause: `frontend/src/api/index.js` defaulted axios `baseURL` to `http://localhost:5001`; `vite.config.js` proxied
  `/api` to :5001. Inherited configuration (the offline fork targeted a single local backend) that became dangerous once
  production and development ran side by side.
* Fix:
  * `frontend/src/api/index.js` — relative `baseURL` (proxy decides).
  * `frontend/vite.config.js` — `/api` → `CLASSIC_API_TARGET` or `http://127.0.0.1:5021` (isolated classic dev backend).
  * `backend/app/config.py` — honours `MIROFISH_ENV_FILE` so an isolated backend never loads the shared `.env`
    (which carries production service names and credentials).
  * `backend/dev-classic/classic-dev.env`, `backend/dev-classic/start.sh` — starts this repository's backend on
    127.0.0.1:5021 with the dev Neo4j container `mirofish-sim-neo4j` (:17687), local Ollama, storage `backend/uploads`.
    Environment `backend/.venv-classic-dev` (from the existing `uv.lock`, `--frozen`; gitignored).
* Verification: through :3001 the project list now returns the dev backend's 2 projects (production has 4);
  `frontend/visual-qa/claude-review/no-production-requests.mjs` loads `/classic` and `/process/:id` and records
  **0 requests to :5001**. Backend log: `Neo4jStorage initialized (connected to bolt://127.0.0.1:17687)`.
* Acceptance: no browser request from any dev route reaches :5001; classic mutations land in the dev backend only.

### F2 (High) — Ad, Idea and Expansion labs replaced framework cognition with one custom prompt — FIXED (verification below)
* Idea/Concordia — `backend/native_cognition.py::concordia_participant`, wired in `run_native_lab.py::concordia`.
  Each participant is a Concordia `basic.Entity` (associative memory, SituationPerception, SelfPerception,
  PersonBySituation, ConcatActComponent) on the official `OllamaLanguageModel` (`simlab-qwen2.5:3b-8k`), with
  `nomic-embed-text` memory embeddings. It observes its profile and the bounded brief/materials/research context, then
  per offer makes Concordia **choice** actions for appeal, ability to act and purchase decision, and a free action
  explaining reason / barrier / condition. Memories are saved per participant (`concordia-<profile>.json`).
* Expansion/AgentSociety — `native_cognition.py::agentsociety_cohorts`, wired in `run_native_lab.py::agentsociety`.
  One AgentSociety 2 `PersonAgent` per hypothetical budget cohort inside an `AgentSociety` with `SimpleSocialSpace`
  (Ray local); every country × condition is answered through native `run_questionnaire` (choice / integer / text items,
  built-in parse retry). Responses persisted with `ReplayWriter`. Requires `simlab-qwen3:4b-8k` as AgentSociety's code
  model (qwen2.5:3b's generated environment code fails) and longer timeouts.
* Ad/TinyTroupe — `run_ad_lab.py::native_evaluation` + `install_json_shim`, config in `ad_lab.py`. The custom
  `ActionGenerator` was removed. A fresh `TinyPerson` per participant × creative (independent evaluation) is defined from
  the profile, perceives the creative via `TinyPerson.see()` (the existing vision/transcript description), reacts through
  TinyTroupe's own `listen_and_act` action generation, then self-reports 0–10 ratings, strongest hook and suggested changes.
  Compatibility measures (documented, vendor code untouched): 16k-context model tag, merge of a second JSON object that
  small models append, images perceived as their description (re-attaching images routes TinyTroupe actions to the vision
  model, which does not follow TinyTroupe's action schema), `MAX_IMAGE_STIMULI_TO_RECALL=0`.
* Honesty measures: contradictory choices (e.g. "proceed" while stating it cannot act) are **kept as recorded** and
  flagged per decision (`consistency_flag`) with a run-level warning; missing explanation parts are labelled
  "Not stated by the participant"; incomplete answers still fail the run with "No substitute result was generated".
* Result contract unchanged (`option_id/decision/interest/feasibility/reason/barrier/condition`; Ad `metrics/reason/hook/improvements`),
  so `LabResults.vue`, `AdResults.vue`, saved runs and ranking (`lab_common.aggregate`) keep working.
* Trade-off: runs are slower because the frameworks now actually reason (measurements below). Agent counts and options
  were not reduced.

### F4 (Medium) — `/classic` horizontal overflow on phones — FIXED and verified
* `frontend/src/components/HistoryDatabase.vue` (inherited upstream layout): cards-per-row and card width now follow the
  viewport and the existing CSS breakpoints instead of a fixed 4 × 280 px grid; the decorative fan uses `overflow-x: clip`.
* Verification: Playwright `/classic` at 320/390/768/1440 — no horizontal overflow (was overflowing at 320).

### F5 (Low) — unlabeled classic controls — FIXED and verified
* `frontend/src/views/Home.vue`: `aria-label` on the file input and simulation-prompt textarea. Playwright: 0 unlabeled controls.

### F7 (High) — lab participant count ignored (always 4) — FIXED and verified
* Root cause: `frontend/src/views/LabJourney.vue` hard-coded `count:4` in both `startNative` and `startAds`; the labs had no
  participant-count control although the API accepts 1–15 (`run_validation.py:100-107`, `personas.build_personas`).
  Introduced with the lab journeys.
* Fix: review-step control "Synthetic participants" (1–15, hidden for Expansion, whose cohorts are fixed per country),
  saved with the draft (`participantCount`), restored on reopen, validated before submission, sent as `count`.
  Styles in `frontend/src/assets/native-results.css`.
* Verification: `frontend/visual-qa/claude-review/participant-count.mjs` (intercepted POST) at 390 and 1440 px — invalid 0
  rejected with message and no request; value 7 submitted as `count:7`; double click → exactly 1 submission; draft
  persists 7. Review-step screenshots at 320/390/1440 without overflow (`review-step-*.png`).

### F8 (Medium) — dictation cut off after browser-initiated pauses — FIXED and verified (simulated events)
* `frontend/src/utils/dictation.js`: browsers end continuous recognition by themselves after silence/~60 s. Recognition
  now resumes (bounded: 20 restarts / 10 min) unless the user pressed Stop, carrying captured text forward as the base
  (no loss, no repetition); `no-speech` timeouts are no longer reported as errors. Real errors still stop and keep text.
* Tests: 3 added to `frontend/tests/dictation.test.mjs` (17/17 pass). Real microphone/accent accuracy not measured.

### F6 (Medium) — research limited to Crossref + Zenodo for labs — IMPROVED and verified live
* Direct no-key adapters for OpenAIRE (Graph API v2), AJOL (Crossref prefix 10.4314), AfricArXiv (Crossref prefix
  10.31730), UK Data Service ReShare (DataCite prefix 10.5255) in `app/validation/research_sources.py`, with fixtures in
  `tests/test_research_sources.py`. Labs (`lab_common.evidence`) now query OpenAlex, Crossref, Zenodo, OpenAIRE (+AJOL,
  AfricArXiv for African markets). The review-step disclosure text was updated to match. Live results in RESEARCH-SOURCES.md.

### F9 (Operational) — dev services had no start procedure and died with the Codex session
* The :5003 validation API had been started from the previous agent's session and stopped when that app closed, causing
  HTTP 500s on `/`, `/validation/*` and `/diagnostics` (the diagnostics page correctly showed "check the development API").
* Added `backend/dev-start-services.sh` (idempotent: :5003 validation, :5021 classic dev backend, :3001 Vite).

### F10 (Medium) — results UI did not expose engine choices or inconsistent answers — FIXED and verified
* `frontend/src/views/LabResults.vue`: each individual decision now shows the engine's own choices
  ("Engine choices: interest “…” · feasibility “…” · decision “…”") and, when present, an amber
  "Inconsistent answer: … Recorded as given." note (`consistency_flag`). Styles in `assets/native-results.css`.
* Verification: `frontend/visual-qa/claude-review/native-results-render.mjs` replays the **real** Idea, Expansion and
  Market results captured today (plus a labelled copy of the Idea result with flags computed by the backend rule) through
  the results page at 320/390/768/1440 — 16 renders, no page errors, no overflow, flags rendered 2/2.

### Market Lab regression (MiroFish/OASIS) — PASSED, 67 s
* 2 profiles × 2 options × 2 rounds; research on → 13 records from OpenAlex, Crossref, OpenAIRE, AJOL, AfricArXiv
  (new sources in use). Each option's `social.db`: 5 posts, 13 trace rows (CREATE_POST/FOLLOW). Both options scored 25
  (0 proceed / 2 defer) → shown as a tie with "No tested option received a synthetic proceed decision".

## Tests added
* `backend/tests/test_native_cognition.py` — explanation parsing (no invented parts), contradiction flags, choice scales,
  AST regression that Idea/Expansion adapters call native cognition and not `decide`, Ad Lab has no custom
  `ActionGenerator`, Ad config uses the local long-context model without cache.
* `frontend/visual-qa/claude-review/capture.mjs` — 4-width capture with overflow, labels, distorted images, console
  errors, failed requests, and abort-and-record of any non-GET to :5001.
* `frontend/visual-qa/claude-review/no-production-requests.mjs` — production-isolation check.

## Verification log
(see sections below; updated as runs complete)

### Fresh native engine runs (27 Nov 2026, local Ollama, other heavy apps closed)

| Engine / lab | Run | Workload | Wall time | Outcome |
|---|---|---|---|---|
| Concordia / Idea | `/tmp/cc_native` (job from saved run 26e0a4cc…) | 1 profile × 2 offers, research off | 160 s | Completed. Native choices recorded (`native_choices`), memories saved (`concordia-<profile>.json`). Second run of the same job gave different choices — the 3B model is stochastic; contradictions were flagged (e.g. "Not at all appealing" + "Buy"). |
| AgentSociety / Expansion | `/tmp/as_native` attempt 1 | Ghana × 3 cohorts × 2 conditions | 406 s | **Failed honestly** on an unparseable answer ("No substitute result was generated"). → raw-text fallback + diagnostic error added. |
| AgentSociety / Expansion | attempt 2 (agents on qwen2.5:3b) | same | 1048 s | **Failed honestly**: PersonAgent ReAct loop returned a tool schema instead of an answer. → agents switched to `simlab-qwen3:4b-8k` (thinking off), one native retry, schema-echo guard. |
| AgentSociety / Expansion | attempt 3 (agents on qwen3:4b) | same | **2142 s** | **Completed.** All 6 answers parsed by AgentSociety itself, no retries, no contradictions. Current conditions: 0 adopt / 3 wait; affordability worsens: 0 / 1 / 2 decline. Appeal/feasibility rise with budget (3/2 → 4/4 → 6/5). ReplayWriter: 6 decision shards in `agentsociety-replay/`. |
| TinyTroupe / Ad | `/tmp/ad_native` (images from saved run b3d7648f…) | 2 images × 2 participants | **239 s** | **Completed.** clear.png 68.2 > vague.png 64.5 (relevance 8.0 vs 5.5, CTA 8.5 vs 6.5); reasons in participants' own words. Defect found: one "improvement" was an echo of the rating line → echo detection + plain-language re-ask added (`is_rating_echo`). |

Before (single-prompt adapters, previous agent's runs): Concordia 4×2, AgentSociety 3×2, TinyTroupe 4×2 each completed in a few minutes because each participant made one model call. After: one participant-option takes ≈80 s (Concordia), ≈6 min (AgentSociety questionnaire, plus 2.5–6 min environment code generation), ≈60 s (TinyTroupe). This is the cost of the frameworks actually reasoning; no counts were reduced. Performance target proposed: report per-participant progress (already emitted) and keep a single experiment at a time; do not trade fidelity for speed.

### F11 (Medium, inherited) — classic API leaked tracebacks and failed on one malformed model reply — FIXED, tested
* 51 classic endpoints returned `traceback` to the browser and never logged it. `app/__init__.py` now logs it server-side and strips it from responses (`MIROFISH_EXPOSE_TRACEBACKS=1` to opt in). `app/utils/llm_client.py::chat_json` retries once on malformed JSON (observed intermittent ontology 500).
* Tests: `backend/tests_classic/test_error_hygiene.py` (2 pass, classic dev env).

### Classic live workflow on the isolated dev backend — IN PROGRESS at handover
* Attempt 1: ontology HTTP 500 (malformed model JSON; led to F11). Attempt 2 (after fix): ontology 76 s, graph 6 nodes / 5 edges in 20 s, simulation created, profile preparation running. Record: `backend/dev-classic/live-check-result.json`, log `backend/logs/classic-live-check.log`.
* Observed (inherited, unchanged): classic prepare uses Person, Organization and Company entities as social accounts — upstream MiroFish design.
* Found: `uploads/simulations/sim_83bd904e3fff/run_state.json` is invalid JSON (control character); the loader logs an error on every poll. Existing data left untouched.

### F12 (Medium, inherited) — classic run_state.json corrupted by concurrent non-atomic writes — FIXED, tested
* Evidence: `uploads/simulations/sim_83bd904e3fff/run_state.json` line 415 contains interleaved fragments
  ("enhance t: 18,"), the signature of overlapping in-place writes; the loader logged an error on every poll.
* Fix (`app/services/simulation_runner.py`): saves write a temp file and `os.replace` it under a lock; unreadable files
  fall back to the in-memory state and are logged once per file. Existing data untouched.
* Tests: `tests_classic/test_run_state_atomic.py` (8 threads × 40 concurrent saves → valid JSON; unreadable file logged once).
  Takes effect when the classic dev backend restarts.

### F13 (High, inherited) — short classic simulations produced no activity and never completed — FIXED, tested; live re-run in progress
* Reproduction: classic live run with `max_rounds=2`. After 20+ minutes: round 0/2, 0 actions, simulation process idle (0% CPU, no model loaded).
* Root cause: `scripts/run_*_simulation.py` always started the simulated clock at 00:00. Agents are only activated in their
  configured `active_hours` (here 19–22 and 9–17), so rounds at 00:00 and 01:00 selected no agents, every round was
  skipped, and the script entered command-wait mode. The backend never saw a completion.
* Fix: `_clock_start_minutes(config)` in all three scripts — use `time_config.start_hour` if set, else the earliest hour
  any agent is active (default 08:00). Tests: `tests_classic/test_sim_clock.py`.
* Cancellation verified live: `POST /api/simulation/stop` on the dev backend terminated the stuck process (pid 40948).
* Live evidence after the clock fix (run 3, `sim_d8618a4d492c`): the simulation now issues LLM actions; OASIS
  `reddit_simulation.db` recorded create_post 5, like_post 1, refresh 3, search_posts 1, search_user 1, sign_up 5.
* **Known inherited gap (not fixed):** `POST /api/simulation/start` also accepts `platform: "reddit" | "twitter"`, which
  launch `run_reddit_simulation.py` / `run_twitter_simulation.py`. Those scripts do not write `<platform>/actions.jsonl`,
  which is what `SimulationRunner` reads for progress and completion, so such runs report round 0 and never complete. The
  classic UI always sends `platform: "parallel"` (`Step3Simulation.vue:397`), which does log actions. Fix options: add
  `ActionLogger` to the single-platform scripts, or reject those values at the API.

### F14 (Medium, inherited) — classic action log double-counted initial posts — FIXED, tested
* Evidence (run 4, `sim_8a5cf3df7ae9`, parallel platform as the UI): `reddit/actions.jsonl` listed 12 CREATE_POST, the
  OASIS database only 6 posts — round 1 repeated round 0's six seed posts verbatim.
* Root cause: `scripts/run_parallel_simulation.py` logs initial posts explicitly but left the DB cursor `last_rowid` at 0,
  so the first round re-fetched and re-logged the same rows. Inflated action counts in progress, UI and report input.
* Fix: advance the cursor right after initial posts (Twitter and Reddit functions). Test: `tests_classic/test_initial_posts_not_doubled.py`.
* Honest result of run 4: the 2 LLM rounds (simulated 08:00 and 09:00) produced 2 `refresh` actions and no new posts —
  the classic engine executes genuinely, but with qwen2.5:3b and 2 rounds the social activity is thin. Longer runs or a
  larger model are needed for meaningful classic dynamics.

### Classic live workflow — COMPLETED end to end on the isolated dev backend (run 4)
| Stage | Time | Result |
|---|---|---|
| Upload + ontology | 49 s | ok (`proj_a67933b7adfe`) |
| Graph build | 15 s | ok (6 nodes / 5 edges on run 3) |
| Simulation create + prepare (5 profiles) | 100 s | ok |
| Simulation (parallel, 2 rounds) | 20 s | completed and tracked; 2 agent `refresh` actions, 6 seed posts (`sim_8a5cf3df7ae9`) |
| Report | 615 s | 21,359 chars (`report_dbd680495553`) — quality defect, see F15 |
| Interaction (report chat) | 13 s | answered |
Record: `backend/dev-classic/live-check-result.json`. Production was not contacted.

### F15 (High, inherited) — classic report contained 35 unexecuted tool calls — FIXED, tested
* The report agent only parsed `<tool_call>` tags or trailing bare JSON. qwen2.5:3b wrote tool calls inside ```json fences
  within "Final Answer" text, so they were neither executed nor removed: 35 blocks of raw tool JSON
  (insight_forge, panorama_search, quick_search, interview_agents) appeared in the delivered report.
* Fix (`app/services/report_agent.py`): parse fenced JSON tool calls (existing conflict handling then re-asks when they
  appear with a Final Answer); `_strip_tool_markup` removes any tool-call markup from section text on all three completion
  paths, keeps ordinary JSON, logs how much was removed, and marks a section that contained only tool requests.
* Tests: `tests_classic/test_report_tool_markup.py` on the real generated report (fixture): 35 → 0 tool blocks,
  findings retained; fenced call parsed; non-tool JSON untouched.
* Fresh regeneration after the fix (`report_5fa267bfbc9d`, same simulation, 330 s): **0 tool-call blocks, 0 code fences**,
  11,105 chars / 5 sections; the sanitizer removed nothing (tool calls were parsed and executed, "tool calls: 3 times" per
  section in the log). Content quality remains limited by qwen2.5:3b (parts restate the brief).

### Journey checks (browser, 27 Nov 2026)
* Live adaptive clarification (`discovery-live.mjs`, real discovery on :5003): a complete brief → all 8 facts extracted,
  **no questions asked**, journey went straight to Materials (nothing already stated re-asked). Extraction errors seen:
  solution placed in "problem", price copied into "revenue".
* Review step (`review-facts.mjs`, live): every extracted fact is labelled "Captured from your description · review for
  accuracy" and editable ("Edit anything before running") — model output is not silently confirmed.
* Ad Lab 20 creatives (`ad-20-upload.mjs`, intercepted POST): 21 files refused ("Choose up to 20 files."); exactly 20
  files and 20 creative names submitted; participant count honoured.
* Final capture (`final/`): 11 routes × 4 widths = 44 renders, 0 page errors, 0 failed requests, 0 overflow,
  0 unlabeled controls; all loads < 0.75 s at 1440 px. Production isolation re-checked: 0 requests to :5001.
* Suites at handover: backend 109 unit tests OK (stdlib), classic 11 (pytest, classic dev env), frontend 17.

### F16 (High, inherited) — classic simulation page had no way to cancel a running simulation — FIXED, tested
* `Step3Simulation.vue` contained `handleStopSimulation` (present in upstream HEAD) but no control called it; a running
  classic simulation could only be stopped indirectly by navigating back. Added a "Stop simulation" button (visible while
  running, disabled while stopping, outlined style beside the report button; `.action-controls` now a flex row).
* Test `frontend/visual-qa/claude-review/classic-stop-ui.mjs` (all `/api/` calls intercepted): progress visible while
  running; one click → exactly 1 `POST /api/simulation/stop` (second click sends nothing); log shows "Simulation stopped";
  button disappears; report generation enabled. Backend stop verified live earlier (pid 40948 terminated).

### Revision restore — verified
* `revision-restore.mjs` (intercepted run): "← Your brief" on a completed Expansion result opens the review step with
  that run's own facts (Bookkeeping service / Ghana) from its immutable config; an unrelated saved draft is neither opened
  nor overwritten; the original run remains viewable; no page errors.

## Remaining work (not done)
Coverage matrices are in `CLAUDE-INDEPENDENT-REVIEW.md` §5. Open items:
1. Single-platform classic API runs (`platform: reddit|twitter`) do not report progress or completion (F13 note); the UI always uses `parallel`.
2. Lab custom roles beyond the single audience role are not exercised.
3. Real-microphone dictation accuracy, population-scale calibration and real-world predictive validity are not established.
4. All changes are uncommitted in the development repository (alongside the previous agent's ~98 uncommitted changes).
