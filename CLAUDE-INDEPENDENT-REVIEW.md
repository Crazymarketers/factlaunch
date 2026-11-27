# Independent review — MiroFish-Design-Dev (root, labs, classic)

Reviewer: Claude (independent of the agent that built the labs). Date: 27 November 2026.
Method: code tracing from browser to engine, existing test runs, Playwright captures of every main route at
320/390/768/1440 px, read-only inspection of production (:5001 GET only, non-GET requests aborted).
Evidence directory: `frontend/visual-qa/claude-review/`.

Evidence types are labelled: **[code]** static inspection · **[test]** existing automated tests · **[pw]** Playwright
capture/interception · **[run]** fresh native execution · **[prod-ro]** read-only production GET.

## 1. Highest-impact findings

| # | Severity | Status | Finding |
|---|---|---|---|
| F1 | **Critical** | **Fixed** (see implementation report) | The development classic UI sent every request — including mutations — to the shared **production** backend. `frontend/src/api/index.js:5` defaulted `baseURL` to `http://localhost:5001`; `vite.config.js:24` proxied `/api` to `:5001`. Uploading, building a graph, starting a simulation or deleting a project in the dev app would have changed production data. |
| F2 | **High** | Confirmed → being fixed | **Three of four "native" lab adapters do not use their framework's cognition.** TinyTroupe (Ad), Concordia (Idea) and AgentSociety (Expansion) each wrap a single custom LLM prompt (`lab_common.decide` / `run_ad_lab.infer`) inside framework objects. The framework contributes object lifecycles and persistence, not the reasoning that produces the result. |
| F3 | Medium | Confirmed | Market Lab (MiroFish/OASIS) runs genuine OASIS environments and persisted platform actions, but replaces OASIS's LLM agent action selection with a custom JSON prompt, uses a fully connected 2–N agent network and two rounds, then derives the decision via the same `decide()` prompt. Bounded but genuinely native; the documentation describes this accurately. |
| F4 | Medium | Confirmed | `/classic` overflows horizontally at 320 px (fanned "Simulation records" cards). [pw] `baseline/_classic_320.png` |
| F5 | Low | Confirmed | Two form controls on `/classic` have no accessible label. [pw] `baseline/report.json` |
| F6 | Medium | Confirmed | Research for labs uses only Crossref + Zenodo metadata (+ World Bank for Expansion). The 23-source catalog is mostly SearXNG-dependent and `SEARXNG_URL` is not configured, so most listed sources are inert. Accurately disclosed in RESEARCH-SOURCES.md; not a hidden defect but a capability gap. |

### F2 detail — what actually executes [code]

| Lab | Framework objects created | What produces the decision | Framework cognition used? |
|---|---|---|---|
| Ad — TinyTroupe | `TinyPerson` with a custom `ActionGenerator` subclass; `TinyWorld` created | `AdResearchGenerator.generate_next_actions` → one `infer()` call returning JSON scores (`run_ad_lab.py:73-90`). TinyTroupe's prompt, persona specification, cognitive state and action generation are bypassed. `TinyWorld.run` is never called. The persona's `define()` attributes are not part of the prompt; the profile JSON is. | **No** |
| Idea — Concordia | `EntityAgent` with a custom `ActingComponent` and a `Constant` profile | `Purchasing.get_action_attempt` → `lab_common.decide()` (one prompt for all offers) (`run_native_lab.py:19-23`). No Concordia language model, no perception components (situation/self/person-by-situation), no scenario sequence. | **No** |
| Expansion — AgentSociety | Custom `AgentBase` subclass, custom `EnvBase`, `ReplayWriter` | `ExpansionAgent.step` → `decide()` (`run_native_lab.py:43-47`). No `AgentSociety` society, env router, `PersonAgent`, questionnaire or tool use; the declared `market_context` tool is never called. Three hard-coded budget cohorts per country, no interaction between agents. | **No** (storage only) |
| Market — MiroFish/OASIS | Original OASIS profile graph, `oasis.make` environment, platform | OASIS observation feed + validated native platform actions persisted in SQLite; action *choice* by custom JSON prompt; final decision by `decide()` | **Partly** (environment, feed, actions) |

User impact: results labelled "Native TinyPerson observation, action and episodic-memory lifecycle", "Concordia EntityAgent
observe/act/update lifecycle", "AgentSociety … lifecycle" are, in substance, direct model scoring with framework
bookkeeping. The output is not wrong in format, but it is not the behavioural simulation the labs claim and the brief
requires. Attribution: introduced by the lab implementation (27 Nov); the installation-only state before that had no adapters.

Root cause: the frameworks' native cognition is slow and brittle with 3B local models (TinyTroupe's 66k-character prompt
overflows Ollama's default 4k context; its action JSON is malformed; Concordia acts need ~4 LLM calls; AgentSociety 2
requires LLM code generation). The adapters avoided those problems by replacing cognition rather than solving them.
Each problem has a working solution on this machine (see `~/MiroFish-Sim-Dev/ENGINE-COMPATIBILITY.md`): 8k/16k context
model tags, a JSON-merge shim, description-based perception, Concordia's `basic.Entity` prefab on the official Ollama
wrapper, AgentSociety `PersonAgent` + `run_questionnaire` with qwen3:4b as coder.

Fix (in progress): replace the custom cognition with the frameworks' own agents while keeping each lab's result contract
(`option_id / decision / interest / feasibility / reason / barrier / condition`, Ad creative metrics) so the UI, tests and
saved runs keep working. Expected cost: substantially longer runs (measured: TinyTroupe ≈25–45 s per participant ×
creative; Concordia ≈85 s per participant × scenario; AgentSociety 2.5–6 min environment initialisation). This is
disclosed rather than hidden; agent counts are not silently reduced.

## 2. Architecture and dispatch [code]

| Route | Frontend | Backend | Engine / execution |
|---|---|---|---|
| `/`, `/validation`, `/validation/workspace`, `/validation/research` | `Journey.vue` | `/api/validation/*` → `run_validation.py` on 127.0.0.1:5003 (stdlib, dev) | Legacy screening: direct model scoring (`app/validation/engine.py`), not OASIS — documentation is accurate |
| `/validation/legacy` | `Validation.vue` | :5003 | same |
| `/labs`, `/labs/:lab` | `LabJourney.vue` | :5003 discovery + experiment endpoints | dispatch by lab |
| `/labs/ad/runs/:id` | `AdResults.vue` | :5003 → `ad_lab.py` subprocess → `run_ad_lab.py` (TinyTroupe venv) | see F2 |
| `/labs/{idea,market,expansion}/runs/:id` | `LabResults.vue` | :5003 → `lab_runtime.py` subprocess → `run_native_lab.py` (engine venv) | see F2/F3 |
| `/diagnostics` | `Diagnostics.vue` | `dev_errors.py` ledger via :5003 | – |
| `/classic`, `/process/:id`, `/simulation/:id`, `/simulation/:id/start`, `/report/:id`, `/interaction/:id` | `Home.vue`, `Process.vue`, … | **was** production :5001 (F1); **now** isolated dev backend 127.0.0.1:5021 (`backend/dev-classic/start.sh`, dev Neo4j :17687) | Original MiroFish five-stage workflow (graph → env → OASIS simulation → report → interaction) |
| port 5002 | – | `run_discovery.py` (dev) | discovery helper |

Model: all labs call Ollama `simlab-qwen2.5:3b-16k` (qwen2.5 3B Q4, 16k context tag); vision `qwen2.5vl:3b`;
transcription faster-whisper `base`.

## 3. Baseline evidence

* Existing tests: backend 96 passed, frontend 14 passed. [test] They are contract/unit tests; none executes an engine.
* Playwright, 11 routes × 4 widths = 44 captures: no page errors, no failed requests, all loads < 1 s at 1440 px; one
  horizontal overflow (F4); two unlabeled controls (F5). [pw] `frontend/visual-qa/claude-review/baseline/`
* After F1 fix: `/classic` and `/process/:id` issue zero requests to :5001. [pw] `no-production-requests.mjs`
* Production read-only check: :5001 lists 4 projects; the dev backend lists the dev repo's 2. [prod-ro]

## 4. Coverage status (initial)

| Area | Status |
|---|---|
| A. Root application (journey, labs UI) | Rendered at 4 widths; lab journeys not yet re-exercised end to end by this reviewer |
| B. Classic | Rendered; production coupling fixed; full live workflow on the dev backend pending |
| C. Integration | Dispatch mapped (§2) |
| D–G. Engines | Code-traced (F2/F3); fresh native runs pending after adapter fixes |

Machine constraint observed during this work: with Docker (production + dev Neo4j), Ollama models, Chrome, Codex and
Firefox open, the 16 GB Mac exhausted swap (14.9 / 15.4 GB) and runs slowed by orders of magnitude. Engine
verification must run with other heavy applications closed; this is an operational limit, not a code defect.

The implementation report (`CLAUDE-IMPLEMENTATION-REPORT.md`) records fixes, verification and remaining limits.

## 5. Final coverage and verification status (updated at handover, 27 Nov 2026)

Evidence types: **[run]** fresh native execution · **[pw]** Playwright (live or intercepted) · **[test]** automated test · **[code]** inspection.
Full details per finding: `CLAUDE-IMPLEMENTATION-REPORT.md` (F1–F16).

### A. Updated root application
| Area | Status | Evidence |
|---|---|---|
| Homepage, legacy journey, workspace, research, diagnostics render (4 widths) | Verified | [pw] `final/` 44 captures, 0 errors/overflow |
| Legacy journey labelled as direct AI evaluation, not OASIS | Verified | [code] `Journey.vue` copy |
| Adaptive clarification (complete brief → no repeat questions) | Verified once, live | [pw] `discovery-live.mjs` |
| Extracted facts reviewable and editable before running | Verified, live | [pw] `review-facts.mjs` |
| Participant count 1–15 honoured, persisted, validated; double-click safe | Verified (fixed F7) | [pw] `participant-count.mjs` |
| Ad Lab 20 creatives; 21st refused | Verified | [pw] `ad-20-upload.mjs` (intercepted) |
| Results pages with real native outputs, flags, engine choices | Verified (fixed F10) | [pw] `native-results-render.mjs` 16 renders |
| Revision restores the run's own brief; unrelated drafts untouched | Verified | [pw] `revision-restore.mjs` |
| Dictation resume / silence handling | Verified with simulated events (fixed F8) | [test] `dictation.test.mjs`; real microphone **not** tested |
| Research sources (labs) | Improved (F6); live adapters checked | live calls, RESEARCH-SOURCES.md |
| Custom roles beyond the single audience role | **Unverified** | labs submit one `audience` role |

### B. Classic application (isolated dev backend :5021)
| Area | Status | Evidence |
|---|---|---|
| Production isolation | Verified (fixed F1) | [pw] 0 requests to :5001 |
| Upload → ontology → graph → profiles → simulation → report → interaction | Verified end to end | [run] `live-check-result.json` (run 4) |
| Short runs produce activity / complete | Verified (fixed F13) | [run] + [test] `test_sim_clock.py` |
| Action counts correct | Fixed F14 | [test] `test_initial_posts_not_doubled.py` |
| Report free of tool-call markup | Fixed F15 and verified | [test] on real report; [run] regenerated report: 0 leaked calls (was 35) |
| Cancel from the simulation page | Fixed F16 | [pw] `classic-stop-ui.mjs`; [run] API stop |
| Run-state persistence | Fixed F12 | [test] `test_run_state_atomic.py` |
| Error responses (no tracebacks to browser; server logging) | Fixed F11 | [test] `test_error_hygiene.py` |
| Classic mobile layout / labels | Fixed F4/F5 | [pw] |
| Single-platform API runs (`reddit`/`twitter`) report progress | **Open (inherited)** | UI unaffected (always `parallel`) |
| Classic social activity quality on qwen2.5:3b | Thin (2 refreshes in 2 rounds) | [run]; needs longer runs / larger model |

### C. Integration
| Area | Status |
|---|---|
| Route → backend → engine mapping (§2) | Verified [code] |
| Labs use :5003, classic uses :5021, nothing uses :5001 | Verified [pw] |
| Dev services start reliably | Added `backend/dev-start-services.sh` (F9) |

### D–G. Engines
| Engine | Path | Status | Fresh run |
|---|---|---|---|
| TinyTroupe — Ad Lab | native TinyPerson cognition (fixed F2) | **Verified** | 2 images × 2 participants, 239 s |
| Concordia — Idea Lab | basic.Entity perception/act on Ollama (fixed F2) | **Verified** (noisy small-model choices, flagged) | 1 × 2 offers, 160 s |
| MiroFish/OASIS — Market Lab | native OASIS env/actions; custom action policy; decision by prompt (unchanged, disclosed) | **Partially native, verified** | 2 × 2 × 2 rounds, 67 s |
| MiroFish/OASIS — Classic | original five-stage workflow | **Verified end to end** (after F13–F16) | run 4 above |
| AgentSociety — Expansion Lab | PersonAgent questionnaires, qwen3:4b (fixed F2) | **Verified** after 2 honest failures | Ghana × 3 × 2, 36 min |

### Readiness for further user testing
Ready for supervised user testing on this machine with other heavy apps closed, provided testers understand that runs
take minutes (labs) to tens of minutes (Expansion, classic report) and that outputs are exploratory synthetic
judgements from a 3–4B local model. Not established: real-microphone accuracy, population calibration, real-world
predictive validity, production deployment. All changes remain uncommitted in the development repository.
