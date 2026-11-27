# MiroFish project audit

> **Independent update — 27 November 2026 (Claude).** Verified state after the independent review and fixes. Details and
> evidence: `CLAUDE-INDEPENDENT-REVIEW.md`, `CLAUDE-IMPLEMENTATION-REPORT.md`. The original audit below is retained
> unchanged as a historical record; where it conflicts with this section, this section reflects the verified current state.
>
> | Area | Verified current state |
> |---|---|
> | Production isolation | The dev UI previously sent classic requests (including mutations) to production :5001. Now `/api` → isolated dev backend 127.0.0.1:5021 (dev Neo4j :17687); 0 requests to :5001 observed. |
> | Ad Lab (TinyTroupe) | Native TinyTroupe agents (persona, memory, action generation) — previously a single custom prompt inside a custom ActionGenerator. Fresh run: 2 images × 2 participants, 239 s. |
> | Idea Lab (Concordia) | Concordia `basic.Entity` agents on the official Ollama model — previously a single custom prompt. Fresh run: 1 × 2, 160 s; inconsistent answers flagged, not corrected. |
> | Expansion Lab (AgentSociety) | AgentSociety PersonAgents answering native questionnaires (qwen3:4b) — previously a custom agent calling a single prompt. Fresh run: Ghana × 3 cohorts × 2 conditions, 36 min. |
> | Market Lab (MiroFish/OASIS) | Unchanged design (native OASIS environment and actions; custom JSON action policy; decision interpretation by prompt). Regression run 67 s, 5 posts/option persisted. |
> | Classic workflow | Live run on the isolated dev backend: ontology, graph (6 nodes/5 edges), profiles, simulation start verified; simulation/report/interaction completion recorded in the implementation report. |
> | Participant counts | Labs honour 1–15 (previously always 4). |
> | Research | Labs query OpenAlex, Crossref, Zenodo, OpenAIRE (+AJOL, AfricArXiv for Africa); metadata/abstracts only; SearXNG sources still unconfigured. |
> | Reliability | Tracebacks no longer returned to browsers (logged server-side); JSON retry; atomic classic run-state writes; dictation resume. |
> | Not established | Real-microphone accuracy, population-scale calibration, real-world predictive accuracy, production deployment. Synthetic results remain exploratory. |


Audit date: November 26, 2026 (America/Chicago). Scope: existing application inventory and review only; no redesign, removal, implementation changes, deployment, or production operations.

## 1. Scope, locations, and evidence limits

- Development application: `/Users/BlessedOne/MiroFish-Design-Dev` (abbreviated **DEV** below).
- Original engine checkout: `/Users/BlessedOne/MiroFish` (abbreviated **ORIGINAL**).
- Protected production installation: `/Users/BlessedOne/MiroFish-Offline`. No files were read inside this directory, modified, or executed; no production containers or services were started, stopped, rebuilt, or queried.
- The supplied workspace, `/Users/BlessedOne/Documents/New project`, contains an unrelated resume-monitor backend, extensions, and Baaraku site. This report is saved there because it is the authorized writable workspace. It describes DEV, not that unrelated application.
- DEV is based on the offline fork; its latest visible commit is `313fe64` (force English report output). It already contains substantial modified and untracked work. Preserve that work. ORIGINAL is a separate Zep-backed implementation, not a drop-in replacement for DEV.
- Reviewed: route map, all source-file inventories, frontend views/components/API clients/state, backend API/service/storage/model/utilities/scripts, project documentation, manifests, Docker and CI configuration, original architecture and differences, screenshot metadata, all 48 actual screenshots via contact sheets, and all three reference storyboards. Source review concentrated on execution boundaries and failure paths; it is not a formal exhaustive correctness proof of every function.
- Fresh checks: Python AST parsing of 44 backend app/script/entry files; Vue SFC script/template compilation of 24 files; isolated validation-engine mocked idea evaluation and early cancellation. These passed. No source files or existing screenshot reports were changed.
- Not executed: live backend, OASIS simulation, external research requests, image/video inference, real model calls, Docker build/start, full Vite production build, Storybook suite, or Playwright rerun. Existing artifacts are historical evidence, not newly reproduced test results. Running a live app without isolating its copied configuration and dependencies could reach shared services.
- Findings labeled **confirmed** follow directly from source/artifacts. Operational consequences identified as **risk** require live reproduction in an isolated development environment.

## 2. Executive assessment

The application has substantial reusable implementation. It consists of two separate product flows: a classic document-to-graph-to-social-simulation engine, and a new business/ad screening journey. The new journey is wired to a real independent scoring backend, but does not invoke the original multi-agent engine. Its live screen and graph preview explicitly disclose that limitation. The classic routes and major components remain present.

The existing screenshots establish screen traversal with fixtures. They do not establish real research retrieval, model execution, social dialogue, report fidelity, or design conformity. Several design-reference screens have no equivalent implementation. The highest-priority concrete defects are missing storage injection at classic simulation start, experiment state leakage/reopening, browser-only history discovery, weak background-job durability, and development Docker configuration that conflicts with production service names and ports.

No acceptance specification has been inferred from the references. Missing concepts below are inventory items awaiting the forthcoming specification, not authorization to build or remove them.

## 3. Application map and preservation baseline

### 3.1 Frontend routing

| URL | Current implementation | Preserve / limitation |
|---|---|---|
| `/`, alias `/validation` | `views/Journey.vue` | New public landing and in-memory journey |
| `/validation/workspace` | Same Journey component | Initially opens local history workbench |
| `/validation/legacy` | `views/Validation.vue` | Older, richer screening UI remains accessible |
| `/classic` | `views/Home.vue` | Original document upload and history entry |
| `/process/:projectId` | `views/MainView.vue` | Ontology / graph construction and transition to environment setup |
| `/simulation/:simulationId` | `views/SimulationView.vue` | Profile/environment preparation |
| `/simulation/:simulationId/start` | `views/SimulationRunView.vue` | Live classic simulation controls |
| `/report/:reportId` | `views/ReportView.vue` | Classic report and graph workspace |
| `/interaction/:reportId` | `views/InteractionView.vue` | Report/agent conversations and surveys |

`views/Process.vue` is a separate older implementation with an unfinished environment-transition TODO; the router imports MainView as Process. Do not assume its TODO blocks the active route. `ValidationIntro.vue`, `ValidationResearch.vue`, and `components/validation/ExperimentLanding.vue` are not active route targets. The landing component has links to `/validation/research`, which the current router does not register. Its Storybook appearance does not establish that the routed application uses it.

### 3.2 Classic frontend features implemented in source

| Area / files | Existing capabilities |
|---|---|
| Home, pendingUpload store | Document selection, simulation requirement, transfer into graph workflow; classic history access |
| MainView, Step1GraphBuild | Project load/create, ontology generation, graph task polling, logs and progress, graph refresh, step transition |
| GraphPanel | D3 graph rendering, node/edge exploration, graph/split/maximized presentation and graph information |
| SimulationView, Step2EnvSetup | Simulation creation/preparation, profile generation progress, realtime profile/config fetch, prepared data reuse |
| SimulationRunView, Step3Simulation | Start/stop, round limits, running status, platform details, actions/posts/timeline/agent statistics, report transition |
| ReportView, Step4Report | Report generation/readback, section progress, agent/console logs, rendered analysis and graph context |
| InteractionView, Step5Interaction | Report-agent chat, individual-agent interviews, batch/survey interactions, profiles and answers |
| HistoryDatabase | Backend simulation history, graph/history detail and navigation |
| API modules | Graph project/task calls, simulation/profile/config/run/status/actions/history calls, report generation/log/chat calls |

These are implemented capabilities, not newly certified working end to end. They must remain in the regression inventory even while the new journey is incomplete.

### 3.3 New journey implemented features

| Stage | Implemented | Incomplete / gap |
|---|---|---|
| Home | Responsive hero, start CTA, experiments/workbench/research navigation, classic link | Single idea hero; no separate routed ad landing; research is an internal screen |
| Choose | Idea/ad branch selection | Idea card always lime; no retained selected-card review state |
| Discover | Free text, browser speech recognition, basic empty check | No adaptive interview, follow-up questions, backend discovery, or locally transcribed voice |
| Define | Goal, market, business problem/solution/customer/revenue plus optional pricing/competition/success; ad audience/success fields | Manual form; fewer structured fields than legacy; no generated living document |
| Materials | Up to 20 files, 190 MiB client total, remove file, HTTPS references; ads require files | No preview, drag/drop, per-creative labeling, MIME inspection, processing preview, or retrieval of links |
| Context | Market, 1–15 participants, three metadata connectors and optional web search | No rich geography/segments, research synthesis panel, or source availability health |
| People | Backend role suggestions/reasons, selection and manual roles, approval | Synthetic roles rather than recruited people; portraits repeat; detailed persona editing absent |
| Overview | Five named stages and classic link | Named stages are not an implemented five-stage social conversation |
| Live | Create experiment, poll status/progress, cancel request, result link | No dialogue stream, stage-by-stage discussion, pause/resume, or participant reactions |
| Insight graph | Brief/role circles and explicit preview disclaimer | No edges, graph data, layout interaction, insights, Neo4j calls, or temporal graph |
| Results | Ranking/score, reasons, objections, raw improvement JSON, evidence/method/warnings, browser print | No individual response identity, visual recommendation editor, report tabs, share/export backend |
| Workbench | Browser history entries and reopen-by-ID, new experiment, classic link | No refinement, document generation, creative variations, experiment comparison, searchable server history |
| Research | Filterable directory of 21 sources | Three implemented metadata connectors; other directory entries marked planned |

### 3.4 Legacy screening functionality to retain

`Validation.vue` offers file image/video previews, drag/drop, thirteen business discovery fields, explicit public research-query disclosure, stakeholder approval, ranking comparison, recommendation copy, structured creative recommendation display, segment scores, decision/evidence views, print/save-PDF, cancellation acknowledgement, retrying polling, and last-experiment recovery. Several are absent or weaker in Journey. Both share `validationHistory`, with different entry schemas. Preserve access and data compatibility; do not remove this screen as an assumed duplicate.

## 4. Backend inventory and integration

### 4.1 Classic backend

- Flask app factory registers `/api/graph`, `/api/simulation`, `/api/report`, `/api/validation`; `/health` reports the process only.
- Graph API: project list/get/delete/reset; document ingestion and ontology generation; asynchronous graph build; task status/list; graph data/delete.
- Simulation API: graph entities/detail/type; create/prepare/status/list/history; profiles and realtime profile/config reads; config/script download; standalone profile generation; run start/stop/status/detail; actions/timeline/stats/posts/comments; single/batch/all interviews and interview history; environment status/close.
- Report API: asynchronous generation/status, report/by-simulation/list/download/delete, report-agent chat, progress/sections, agent and console logs, search/statistics tools.
- Services: ontology generation; text processing; graph building; entity context; OASIS profile generation and platform formats; simulation config generation; process runner, log monitoring and cleanup; file-based IPC; graph-memory updates; graph search/InsightForge/Panorama/interview tools; report agent and file-backed report manager.
- Storage: abstract GraphStorage, Neo4j implementation, schema/index creation, local NER/relation extraction, Ollama embedding client/cache, weighted hybrid vector/fulltext retrieval (0.7 / 0.3).
- Persistence: project metadata/text/files, simulation configs/profiles/run data/SQLite/action logs and reports under backend uploads; task registry in process memory. Neo4j graph data is separate.
- Scripts retain Twitter, Reddit, parallel OASIS execution and structured action logging. Profile-format script exists; it is not a comprehensive test suite.

### 4.2 Validation API contracts

| Endpoint | Behavior | Boundary |
|---|---|---|
| POST `/api/validation/stakeholders` | Query selected research sources and request role/reason JSON from model; returns roles/evidence/warnings | Synchronous, max ten suggested roles; no OASIS |
| POST `/api/validation/experiments` | Multipart config/files validation, one-process active-job check, save files/state, daemon thread; returns ID with 202 | Independent evaluator, not classic project creation |
| GET `/api/validation/experiments/<id>` | Reads JSON state; marks running jobs interrupted when absent from process-local active set | No list/search API or durable worker registry |
| POST `/api/validation/experiments/<id>/cancel` | Sets process-local stop flag | Cooperative cancellation only |

Evaluator behavior (`backend/app/validation/engine.py`):

1. Retrieve OpenAlex, Crossref and Zenodo metadata; optionally query a configured `VALIDATION_SEARCH_URL` search endpoint.
2. Append user URLs as unretrieved references.
3. Use approved roles or model-discovered roles; create a deterministic synthetic panel with seeded budget/attitude/priority variations.
4. Parse each creative/material. Images use a vision model; videos use sampled frames and local speech transcription.
5. For ideas, consolidate objective/discovery/material descriptions into one candidate. For ads, evaluate each uploaded file separately.
6. Run independent model evaluation per persona and candidate, validate score range, average scores and segment means, then request improvements and sort results.
7. Return the fixed decision `VALIDATE FURTHER`, fixed next-test recommendation, evidence and limitations. This decision is not dynamically adjudicated.

No calls connect this evaluator to classic graph build, SimulationManager, SimulationRunner, social action logs, ReportAgent, or agent interviews. A link to `/classic` is navigation, not data handoff.

### 4.3 Original engine comparison

ORIGINAL retains the Zep-backed knowledge graph, async ingestion/memory lifecycle, entity paging and graph tools; CAMEL/OASIS platform simulation; report agent and interviews; and the classic route chain. DEV replaces Zep storage with Neo4j/NER/embeddings and introduces the independent validation layer and new frontend.

ORIGINAL additionally contains a `backend/tests` directory with 18 test modules covering ontology, model JSON handling, profile normalization/platform formats, prepare failures, report sanitization, Zep lifecycle/retries/contracts/paging and report/simulation barriers. DEV has no equivalent tests directory. ORIGINAL also has model-specific OpenAI chat compatibility and graph reader/lifecycle helpers absent from DEV. Their absence is a regression-review item, not evidence that cloud-specific modules should be copied into the offline architecture.

Preserve platform formats, action logs, simulation state transitions, graph-backed context, report tools, and interview IPC when completing the new interface. Any eventual integration needs an explicit mapping between validation experiment IDs and classic project/graph/simulation/report IDs, approved-role/persona semantics, uploaded assets, progress events, cancellation and recovery. That mapping currently does not exist.

## 5. Detailed technical findings

Priority is proposed audit triage, not a new acceptance specification. P1 = correctness/data integrity/isolation; P2 = significant workflow or verification gap; P3 = maintenance/polish.

| ID | Priority / evidence | Finding and consequence |
|---|---|---|
| T01 | P1, confirmed; `backend/app/api/simulation.py` start call; `services/simulation_runner.py` | Start endpoint passes graph_id but omits storage. Runner requires storage for graph-memory updates, catches the resulting error and disables them. API response reports requested enablement rather than actual success. Simulation can proceed with graph memory silently unavailable. |
| T02 | P1, confirmed; Journey `start`, `poll`, New Experiment handlers | Starting a new experiment does not clear old state/result, experiment ID, form, approved roles, files or polling timer. Reusing the same component can show a prior result during a new run or submit old materials. A pending old poll can act on the newly assigned ID. |
| T03 | P1, confirmed; Journey `load` | Reopen changes only ID/screen and polls; it does not restore brief, roles, approved panel, kind or other form state from returned config/result. Reopened graph/live screen can show blank or unrelated brief/participants alongside the fetched result. |
| T04 | P2, confirmed; Journey screen/go/route setup | Most screens are in-memory state with no URL state, draft persistence or active-experiment recovery. Browser refresh loses progress/draft, and back/forward does not model steps. Setup reads route only once; shared-component route changes are not explicitly watched. |
| T05 | P2, confirmed; Journey localStorage initialization | Unguarded JSON.parse can fail component setup on corrupted history. Storage writes are also unguarded. Legacy and Journey share a key but Journey writes entries without kind/date fields expected by legacy. |
| T06 | P2, confirmed; Journey `poll` | Network failure stops polling rather than offering durable retry/resume. No disposed/request-generation guard protects late async responses. Load can switch experiments during active work. Cancel has no acknowledgement state or immediate status refresh. |
| T07 | P1, confirmed; validation API active/stops/thread | Job exclusivity, cancellation and liveness are process-local. Multiple workers can accept concurrent jobs, report another worker's job interrupted, or fail to cancel it. Restart kills daemon work; no durable resume or queue. File state is atomic-renamed but worker ownership is not persisted. |
| T08 | P2, confirmed; validation create/worker | Upload/file/state/thread-start errors lack transactional cleanup. An interrupted request can leave orphan directories; a thread-start failure after registering active can strand that process's slot. No retention/delete/list/recovery API. |
| T09 | P2, confirmed; validation API config parsing | Schema checks are partial; market and nested/collection types are not fully validated before worker use. Direct callers can create accepted jobs that fail later. Integer coercion is looser than UI integer validation. Extension checks do not establish MIME/content validity. |
| T10 | P2, confirmed; engine cancellation checks | In-flight research, inference, image/video parsing and improvement calls are not interruptible by the stop flag. Multiple sequential calls may take minutes; last improvement/completion can race a late cancellation because there is no final cancellation check. |
| T11 | P2, confirmed; `utils/file_parser.py`, `video_parser.py` | Image endpoint and vision model are hardcoded to Docker-host Ollama and qwen2.5vl:3b. Video allows endpoint override but has fixed model and `/app/models/whisper` path. Native setup and alternative LLM configuration do not control all inference paths. |
| T12 | P2, confirmed; engine slicing | Asset descriptions truncate at 4,500 characters; idea aggregation at 12,000; evaluation prompts at 8,500. Evidence supplied to each evaluation is only the first three metadata rows. Long/multiple materials can lose content without a user-facing truncation accounting. |
| T13 | P2, confirmed; validation results schema/UI | Reasons and objections are arrays without stable persona IDs or per-person scores. Segment means exist but Journey does not display them. Individual participant opinions cannot reliably be reconstructed from returned ranking data. |
| T14 | P2, confirmed; research | Academic integration is metadata-only; custom URLs are not fetched; source selection triggers a public query derived in Journey from brief+market. The explicit public-query warning/input in legacy is missing from Journey. Offline/privacy language does not describe this outbound behavior. |
| T15 | P2, confirmed; count/roles | UI permits 15 participants; suggestion endpoint returns at most ten roles and evaluator cycles roles to fill count. Number of role cards is not necessarily number of synthetic participants, while live screen renders approved roles rather than full generated personas. |
| T16 | P1, confirmed source risk; Step4Report/Step5Interaction | Model/report text is converted with regex Markdown and inserted using v-html without an HTML sanitizer/escaping boundary. Untrusted HTML can reach the DOM. Treat as an injection risk; no exploit was executed. |
| T17 | P2, confirmed; app factory/config/run/API errors | No authentication; wildcard API CORS; debug defaults true; several classic errors expose tracebacks; debug request logging can record submitted JSON. Appropriate access/logging policy is unresolved. Loopback Docker ports reduce exposure but do not provide application authorization. |
| T18 | P2, confirmed; health/storage/task code | /health returns ok without checking Neo4j or Ollama. Neo4j initialization can fall back to None, schema/search failures can be warnings/empty results, task status is in-memory. Health does not certify usable graph/search/model execution. |
| T19 | P2, confirmed; graph memory updater/report API | Updater stop flushes buffers before joining worker (10-second bound); report generation has no explicit durable drain/reader barrier equivalent to ORIGINAL's lifecycle helpers. Risk: incomplete graph memory in reports or concurrent graph mutation; requires seeded concurrency testing. |
| T20 | P2, confirmed; dependency manifests | requirements.txt lacks faster-whisper declared in pyproject; pyproject lacks explicit requests used by embedding code (may arrive transitively). Two documented install paths are not equivalent. Python >=3.11 declaration lacks the upper-bound caution mentioned in ROADMAP for CAMEL compatibility. |
| T21 | P2, confirmed; package manifests | Root says Node >=18, while frontend uses Vite 7 and newer tooling; minimum runtime compatibility must be resolved against the actual lockfile. Several frontend dev dependencies use latest. Build imports Storybook/Vitest plugins, coupling ordinary Vite startup/build to test-tool installation. |
| T22 | P3, confirmed; frontend structure | Journey is compressed into 25 long source lines; legacy into 42; classic components reach thousands of lines (Step4Report ~5,150). Duplicate global/inline/public Home styles, legacy views, backups and multiple harness copies complicate safe maintenance. Do not delete before dependency/use review. |
| T23 | P2, confirmed; routing/landing | Unrouted landing/research components and links to unregistered /validation/research; no catch-all route. Classic headers navigate `/`, now new Journey rather than classic home. Navigation behavior changed despite preserved classic route targets. |
| T24 | P2, confirmed; frontend index | Google Fonts requests contradict a strict offline session; Journey's Impact/Arial Narrow fallbacks are not bundled, making typography platform-dependent. Browser speech recognition may use an external service. |
| T25 | P3, confirmed visual/source | Mic is symbol-only without descriptive aria-label; discovery textarea relies on placeholder; progress lacks descriptive labeling; phase navigation lacks current-step semantics; a11y story checks are todo, not enforced failures. Full keyboard/screen-reader testing absent. |

## 6. Docker, runtime, and delivery audit

| Item | Current configuration / problem |
|---|---|
| Isolation | DEV Compose hardcodes `mirofish-offline`, `mirofish-neo4j` and host ports 3000/5001/7474/7687. These are not isolated development identities. Do not start it unchanged beside production. No runtime conflict was intentionally triggered. |
| Services | Compose defines app and Neo4j 5.18 Community only. README describes an Ollama service/container and docker-exec commands that this Compose does not provide. Host/model provisioning is an undocumented operational dependency for this version. |
| Image | python:3.11; apt Node/npm/ffmpeg; uv copied at 0.9.26; npm ci at root/frontend and uv sync; full source copied. No frontend production bundle step; starts npm run dev with concurrently. |
| Serving | Vite dev server and Flask development/debug server are the container runtime; no production WSGI/static-serving arrangement or app healthcheck. Node version is inherited from OS packages rather than explicitly selected for frontend tooling. |
| Environment | Compose requires .env. Did not read secret contents. Dockerfile excludes .env from build context, so runtime injection is necessary. Host loopback defaults in Config would address the app container itself, not Neo4j/host Ollama; actual runtime env correctness is unverified. |
| Persistence | Uploads and Whisper models are bind-mounted; Neo4j data/logs use named volumes. Graph/project/report data need coordinated backups; no tested recovery documented. Logs outside uploads are not explicitly persisted. |
| Build context | .dockerignore excludes deps, git, env, uploads and frontend dist, but does not exclude local models, screenshots, backups or static design artifacts. These can enlarge the image/context; Whisper models are also separately mounted. |
| Startup | App waits for Neo4j HTTP health. That does not validate credentials, schema/index availability, embeddings, models or OASIS. No Ollama readiness dependency or model-preflight step. |
| CI | One workflow builds/pushes Docker image on tags/manual dispatch. No source tests, Playwright, visual comparison or a11y gate precedes publication. |
| Git baseline | Many current features/assets/tests and backups are untracked. A commit-only checkout or CI build will omit them until deliberately incorporated. This is a preservation and reproducibility gap. |

## 7. Design review against approved references

Reference files inspected: `frontend/visual-qa/references/ads.png` (1024×1536), `ideas.png` (1039×1514), `shared.png` (1672×941). These are composite storyboards, not individual full-resolution screen baselines. Their filenames are misleading: ads.png is titled IDEAS JOURNEY; ideas.png is titled Advertising Journey. Compare by visible title/content, not filename alone.

All 48 actual PNGs were reviewed in four labeled contact sheets (12 desktop ads, 12 desktop idea, 12 mobile ads, 12 mobile idea). Contact-sheet viewing establishes composition/content issues; small-text/pixel/a11y findings require focused full-size follow-up. All files are 1440 or 390 pixels wide; full-page heights vary. Idea define reaches 1341 desktop / 1563 mobile; ads/idea people desktop reaches 1016; mobile pages extend to 1290 or more. No approved mobile reference is supplied.

| Screen family | Observed discrepancy / missing concept |
|---|---|
| Home | Paper/lime/editorial portrait and condensed heading broadly match. Journey has rectangular CTA, different proportions/crop/navigation, no secondary how-it-works CTA/profile avatar. Idea and ads runs use identical hero; reference advertising hero uses different subject/dark background. “Virtual people” copy is an intentional truthfulness difference from “real people”; retain accurate synthetic disclosure. |
| Choice | Two cards exist but use diamond/flag symbols instead of illustrated cube/megaphone and lack selection indicators. The idea card remains highlighted in the ad journey. |
| Discover | Mic/text/portrait present. No waveform, conversational question sequence or adaptive brief. Portrait is a low-resolution storyboard crop displayed at large scale. |
| Define | Generic experiment document with vertically stacked form replaces the denser designed configuration/document controls; no title/type selector or illustrated product treatment. Idea form is especially long. |
| Materials | Native file input and link textarea replace designed drop tiles and media thumbnail slots. No actual-upload preview; large skateboard image appears in both branches instead of branch-specific creative context. |
| Research | Dish photo and connector checkboxes exist. No world/map treatment or target-audience segmentation; source checkboxes use connector brands instead of the reference's research-purpose categories. |
| People | Actual desktop portraits are extremely small in the saved images; desktop people screenshot exceeds viewport height despite only two mocked roles. Mobile role cards occupy narrow columns. Avatars are cropped storyboard cards containing baked-in decorations/check marks; names/demographics/persona details and edit-group controls are missing. |
| Overview | Five stage rows and eye image exist, but only the first stage is statically emphasized. Stage copy and simulation controls differ from reference. Backend does not implement the implied five-stage conversation. |
| Live | Two fixture-role portraits and completed progress bar replace split-screen participant discussion, elapsed timer, active speaker, transcript and stage controls. Saved screenshot captures immediate completed fixture response, not a progressing live run. |
| Graph | Dark background and circles approximate the theme, but no connected edges, legend, clusters or side insights exist. In saved mobile images the Back control has no readable contrast against the dark area; source fixes button text to dark. |
| Results | Product image plus single 70/100 fixture card, collapsed reasons/objections and raw JSON improvements. No designed gauge, insight list, participant opinion screen, report tabs or next-step presentation. Do not interpret 70/100 as observed demand or conversion. |
| Workbench/history | Sparse text history buttons replace experiment thumbnails, score/status/date list, filters and menus. Workbench action tools (refine, variations, documents, rerun) are missing. Both “Experiments” and “Workbench” open the same screen. |
| Separate reference screens | No dedicated stage-progress dashboard, participant opinion view, AI business-document generator, rich experiment history, or full tabbed/shareable experiment report in Journey. Some related functionality exists only in classic or legacy flows. |
| Responsive | Main splits/cards stack at 700px. Mobile header wraps and occupies substantial height; hero portrait is below copy. Tall forms and artwork require substantial scrolling. No reference-approved responsive rules, tablet captures, zoom, reduced-motion or intermediate-width testing. |
| Assets/typography | Hero is substantially higher-resolution than other journey art. Portraits/images contain artifacts of storyboard crops and embedded graphic marks. No supplied licensing/provenance inventory establishes production rights. Font appearance depends on host fallback fonts. |

These discrepancies identify work still to specify; no layout or functionality was changed during this audit.

## 8. Automated tests and screenshot evidence

### Existing harnesses

- `frontend/visual-qa/journey-full.mjs`: Playwright script with Node assertions. Two widths (1440×900 and 390×844), two branches, twelve screens each = 48 captures. Validates expected h1, no broken images, and no pageerror seen so far. It mocks **every** `/api/validation/**` request, returning fixed roles, ID and a completed 70-point fixture result. It cannot detect server failures or even prove correct response-schema integration. It does not assert POST config, role count, parsed creative contents, progress/cancel behavior, or reported scores beyond presence of screens.
- `journey-full-actual/report.json`: all 48 entries CAPTURED; 48 actual PNGs exist. CAPTURED is not PASS against design. All screens are fixture screenshots, including live, results and history.
- A root `journey-full.mjs` copy also exists; multiple copies are a maintenance ambiguity.
- `journey.mjs`: first four screens only at two widths; screenshot traversal with fewer assertions. Default port 3001.
- `capture.mjs`: older v0.8.2 selectors/flow; mocks discovery/stakeholders only, defaults 3000. Current Journey does not expose discovery endpoint or “Build my brief”/“Review living brief” controls expected by this harness. Do not treat this script as coverage of current Journey.
- `compare.mjs`: Pixelmatch reads same-size pairs, rejects mismatched dimensions, provisional 1% threshold. `pairs.json` is empty, so comparison intentionally reports BLOCKED. No approved screen-level pixel baselines or conformity pass exists.
- Storybook: Journey homepage story, ExperimentLanding homepage story and scaffold Button/Header/Page stories. No comprehensive state/flow/negative-path story set. a11y checks configured `todo`. Vite has Storybook browser-test configuration but package.json does not provide a normal test command.
- DEV lacks ORIGINAL's 18 backend test modules. Existing QA-README claims prior compilation/mock checks but explicitly leaves production build/live APIs/browser/licensing review pending; this is historical documentation, not fresh certification.

### Fresh audit verification

| Check | Result | Limit |
|---|---|---|
| Python AST parse | 44 files, zero syntax errors | No dependency import/runtime/logic certification; no pycache writes |
| Vue SFC parse + script/template compile | 24 files, zero errors | Not CSS, bundler build, routing or browser execution |
| Engine mocked idea evaluation | Three synthetic persona calls plus improvement; score 70; expected evaluation count 3 | In-memory fake model/search; no external services, assets, Flask or social simulation |
| Early cancellation | InterruptedError observed before research | Does not test cancellation during blocking calls |
| Screenshot inventory | Exactly 48 PNGs and 48 CAPTURED records | Historical fixture artifacts |
| Design conformity | Not established | Composite references, no baseline pairs |

### Coverage gaps to carry into the specification

Real file upload/extraction (PDF/text/image/video), malformed media and size limits; source errors/timeouts/no results; model malformed/truncated JSON; goal/market/persona validation; no/unselected/manual/duplicate roles; failed/interrupted/cancelled states; concurrent requests/multi-worker ownership; page refresh/history corruption; new-run isolation and reopened panel identity; mobile overflow/keyboard/contrast; actual classic ontology/Neo4j/profile/OASIS/report/interview chain; graph-memory drain and report correctness; Docker clean install, model provisioning and recovery. These are suggested verification areas, not a claim that they have failed or been accepted as requirements.

## 9. Documentation inventory and inconsistencies

| Document / artifact | Assessment |
|---|---|
| README.md | Describes offline core and five-step engine, but Docker Ollama instructions do not match Compose; Neo4j 5.15 references differ from 5.18 config; “zero cloud dependencies” does not explain research/Google fonts/browser voice. Current root UX differs from described classic entry. |
| ROADMAP.md | Useful backlog: model/runtime compatibility, health, search, multi-model, live dashboards, persistence, tests/auth. Claims core works; not independent live evidence. Does not define new journey acceptance. |
| docs/progress.md | Migration history; some paths point to nonexistent app/llm files now under storage/utils; claims teardown hook not present in current app factory; publish TODO conflicts with existing fork identity. |
| QA-README.txt | Milestone limits are candid: independent evaluation, metadata-only connectors, no live OASIS/red team/calibration. Some pending QA statements are older than supplied screenshots. |
| README-JOURNEY.md | Accurately distinguishes manual discovery/independent scoring/preview graph and low-resolution crops. First-four-screen harness coverage is superseded only by mocked full traversal, not live E2E. |
| frontend/visual-qa/README.md | Correctly distinguishes capture/conformity and composite references; references older selectors and says actual component stories absent even though two application stories now exist. |
| frontend/CHINESE_TEXT_INVENTORY.md | Translation inventory exists; it is not proof of all generated/copy strings being English or clear. Mixed punctuation/phrasing still visible in classic code/UI text. |
| Backups/archives/preview | Multiple .bak/.backup files, static preview and source/style variants are historical evidence; no documented authoritative patch sequence. Do not promote them over active files without review. |
| Git/versions | Root/backend 0.2.0, frontend 0.1.0, classic display v0.1-preview, QA milestone 0.8 and journey patches describe different maturity labels. No single release specification. |

## 10. Handoff for the forthcoming specification

Preserve the existing classic routes, graph visualization and storage abstraction, OASIS scripts/platform formats, report tools/interview IPC, legacy screening affordances, current validation APIs and saved state formats. Keep the new journey's synthetic/evidence limitations explicit. Retain approved references and original screenshots as immutable evidence.

Before implementation, the forthcoming specification should settle: independent screening versus integrated multi-agent simulation; how approved roles map to real engine profiles; required five-stage behavior and event stream; history/workbench scope; file/link and research semantics; whether voice must be local; required report and participant detail; supported runtimes; development stack isolation; and screen-level/mobile acceptance references. This audit does not choose those product decisions.

The project is ready for specification-led completion, not a rewrite. The above inventory provides the feature-preservation and verification baseline. No redesign or functionality removal has begun.

## 11. User requirements added after the initial audit

The working application at **http://localhost:3001** is the foundation. Completion must use targeted fixes in the existing application; rebuilding or removing working functionality is not authorized by this direction. The production installation at `~/MiroFish-Offline` remains protected.

Apply senior UX design, Wieden+Kennedy-inspired creative direction, frontend engineering, backend engineering and independent QA perspectives. The creative reference is the approved content in DEV `frontend/visual-qa/references/`; this is not permission to invent a new design direction.

Required priorities:

1. High-quality human photography with correct proportions, intentional crops and no stretched faces/bodies or baked-in storyboard UI artifacts.
2. Consistent typography, colors, spacing and layouts throughout the application, retaining the approved paper/black/lime visual language where applicable.
3. Minimal unnecessary text, with concise, accurate synthetic-participant and research-limit disclosures.
4. Intelligent, adaptive voice and text discovery. Ask one or two relevant questions at a time; extract and automatically populate facts already provided; preserve user edits and provide an editable review.
5. Clear navigation and progress, including Back, return to experiments, meaningful selected/completed states, refresh/reopen behavior and keyboard access.
6. Responsive desktop/mobile layouts, readable participant cards and classic graph/workbench panels, without clipped controls or horizontal overflow.
7. Meaningful loading, error and empty states with useful next actions; queued polling, cancellation acknowledgement and recoverable connection failures.
8. Preservation of existing new-journey, legacy validation and classic graph/simulation/report/interaction functionality.
9. Inspect rendered pages with Playwright and compare actual desktop/mobile screenshots against the references. Compilation and successful automated assertions alone do not establish visual quality.
10. Use Storybook, Playwright and Pixelmatch where appropriate. Composite reference storyboards cannot serve as stretched pixel baselines; until same-size screen references are approved, pixel conformity remains unverified.

### Implementation and evidence addendum

The initial sections above remain a historical audit baseline. Subsequent targeted development fixes and their exact verification results are recorded in `mirofish-review/CHANGELOG.md` and the screenshot/test reports beside it. Source backups are retained in `mirofish-review/pre-change-backup/`; applied file hashes are recorded in `mirofish-review/applied-files.json`. Existing `frontend/visual-qa/journey-full-actual/` images were preserved.

## 12. Targeted development corrections and final verification

The existing port-3001 application was retained. Changes were made only in `/Users/BlessedOne/MiroFish-Design-Dev`; the original engine checkout, existing 48 screenshot artifacts, approved references and production installation were not changed.

Implemented corrections:

- Removed People/Graph page-versus-component CSS class collisions; restored full-width participant layouts and readable graph navigation.
- Standardized the active journey's type scale, spacing, controls, completed progress, responsive layouts and actionable state copy within the approved direction.
- Preserved the original hero; added high-resolution illustrative participant photography and a clean black-and-white discovery portrait following the approved beanie/profile concept, with no baked UI badges/frames. Photos use proportion-preserving containment/cropping.
- Added actual uploaded image/video previews, drag/drop and file validation; retained all original upload assets and legacy preview behavior.
- Added model-assisted extraction with editable autofill, one missing question at a time, shared voice/text state, typed fallback and bounded response validation. User-provided values remain authoritative. Required-field completeness and question limits are computed by code, not model claims.
- Added draft/answer persistence, URL-based step navigation, research route, Back/workbench controls, queued polling, connection retry and cancellation feedback; corrected new-run leakage, reopen context, stale async navigation/loading, multiline links and array/object recommendation rendering.
- Repaired classic mobile headers and both levels of split panels so graph/setup/report/interview tools remain readable and accessible. Existing classic and legacy routes/features remain in place.
- Added discovery API/helper tests, host-only discovery adapter and six Storybook states. Fixed missing graph-storage injection at classic simulation start in development source; the existing Docker backend was not restarted/deployed.

Runtime isolation: only the new discovery request is proxied by development Vite to `127.0.0.1:5002`. The adapter imports no Flask application, Neo4j or OASIS, and uses only development model settings. Existing API behavior on port 5001 remains unchanged. The adapter is running for this review; restart command from DEV is `python3 backend/run_discovery.py`. Normal Flask registration is also supplied for a later development-backend deployment. Production was never modified.

Final evidence:

| Verification | Result / qualification |
|---|---|
| Playwright page matrix | 117 passing checks, 111 screenshots, at 1440/768/390 widths; both journey branches, research/history/reopen/reset and every classic/legacy routed page. All API calls intercepted with fixtures. Nested mobile report/interview tools explicitly checked for clipping. |
| Independent QA edge cases | Six passing tests: adaptive questioning; fallback/unavailable voice; corrupt history/refresh; multipart multiline links/new-run isolation; stale discovery request; retry/failed/cancelled states. |
| Backend tests | 17 passing tests for validation, extraction/partial responses, known-field preservation, direct/wrapped model JSON, bounded fallback, adapter environment/body validation and no-model health. No network in unit tests. |
| Live local discovery | Verified through the actual port-3001 UI and isolated adapter using a synthetic coffee brief. Local model extracted all six required fields (goal, market, revenue, customer, problem, solution), returned no follow-up questions, and the editable brief was populated. Response recorded in `mirofish-review/discovery-live.json`. This proves that integration for the supplied synthetic brief, not universal extraction accuracy. |
| Builds | Frontend production build and Storybook build passed; existing non-blocking chunk/deprecation warnings retained. |
| Storybook | Six rendered states passed and were visually inspected. |
| Photography | Dedicated final desktop/mobile checks verify high-resolution discovery asset and `object-fit: contain`; final screenshots recorded separately from the earlier matrix. |
| Pixelmatch | Same-size before/after change maps generated; classic desktop landing has zero changed pixels. Changed dimensions reported without resizing. Approved-reference pixel conformity remains unverified because only composite storyboards exist. |
| Visual review | Actual captures and contact sheets inspected against all three approved references; focused full-size review included people, discovery, graph, mobile report/interview and Storybook. Independent QA confirmed resolved clipping and portrait proportions, then flagged the soft intermediate discovery asset, which was replaced. |

Evidence and source backups live in `/Users/BlessedOne/Documents/New project/mirofish-review/`. `CHANGELOG.md` explains changes, commands and limits; `applied-files.json` records exact copied paths/hashes; `pre-change-backup/` preserves originals. Portable regression scripts are also supplied under DEV `frontend/visual-qa/usability-regression.mjs` and `usability-negative.mjs`.

Remaining verification limits: real OASIS simulation, graph/report execution, external research results, microphone recording and a full keyboard/screen-reader audit were not newly certified. The journey's independent-screening and graph-preview limitations remain accurate. Initial audit issues concerning authentication, durable multi-worker jobs and broader engine resilience remain open. No claim of an approved pixel-perfect result or removal of these limits is made.

## 13. English voice-input correction

Follow-up user feedback reported inaccurate audio-to-text. The discovery implementation forced en-US, used single-utterance recognition and appended only the first speech result. Corrected in development with continuous multi-result handling, replaceable interim captions, final-result handling on Stop, selectable English region, editable transcript review and stale-callback/error protection. Eight focused tests and desktop/mobile Playwright event simulations passed. Real microphone/accent accuracy remains unmeasured; no claim is made that the browser speech provider itself was replaced or acoustically benchmarked. See DEV `AUDIO-INPUT-FIX.md`. Production unchanged.

## 14. Product-specific stakeholders, panel size and Nigerian profiles

Follow-up user issues were addressed in the existing development application, preserving classic/legacy routes and the production installation. This section supersedes the section 12 discovery-only proxy description.

### Implemented

- Product-specific stakeholder planner uses the supplied problem, solution, customer/payer, objective and market, with a direct relationship and a reviewable reason for each role. Generic investors are excluded unless fundraising/investors are relevant to the supplied brief. Invalid/unavailable model output produces a clearly marked provisional customer role rather than invented research.
- People now displays individual synthetic profiles rather than role categories. Changing group size produces exactly 1–15 participants; roles may repeat across different individuals. Adding a role creates an additional profile with the user's optional context. Existing profiles and deselections survive additions; adding after shrinking still includes the new role. Request generations prevent late responses from overwriting a new experiment. Failed group updates have retry and approval guards.
- Nigerian panels contain varied, explicitly fictional adult contexts: cities, budgets, connectivity and decision criteria. These are illustrative test assumptions, not demographic estimates or measured public opinion. Livelihood is tied to the stakeholder role rather than assigning an unrelated occupation. Profiles can be inspected before approval.
- `frontend/src/assets/journey/nigeria/portraits.png` contains 16 AI-generated fictional adult portraits, displayed as square crops without stretching. Portrait selection is presentation only. Images are never supplied to the reasoning model and do not determine opinions.
- Approved profile IDs and context are sent into evaluation, validated before disk writes and evaluated without rebuilding an unseen panel. Reports retain individual profile ID/name/role and reasons/objections. Results remain independent synthetic model evaluations, not real people's thoughts, OASIS interaction or calibrated predictions.
- The research directory contains all 23 requested sources. Seven no-key metadata adapters are available; CORE/FRED require keys, and SearXNG/site-search adapters require configured JSON search. Search-only statistical publishers are explicitly labelled: keyword discovery does not download datasets or select indicators. See `RESEARCH-SOURCES.md` for exact coverage and official documentation. No claim that all 23 services are live or fully integrated is made.
- Normal Flask source now includes the same catalog/panel/stakeholder schema and supplied-profile validation. It has not been deployed to the production Docker backend.

### Development runtime

Vite now proxies `/api/validation` to loopback `127.0.0.1:5003`, which imports existing engine/helpers without Flask app/database initialization. Other API paths retain their existing port-5001 behavior. The isolated runtime writes only DEV `backend/uploads/validation-dev`; historical experiment status can be read from port 5001, but no historical mutations are forwarded. Classic and legacy pages continue using their original API client.

The runtime is running using the isolated virtual environment at `/Users/BlessedOne/Documents/New project/mirofish-review/personas/venv`. Restart with that environment's Python and `/Users/BlessedOne/MiroFish-Design-Dev/backend/run_validation.py`. Dependencies include PyMuPDF, faster-whisper and charset-normalizer, preserving existing text/PDF/image/video parsers. Image/video model endpoints and Whisper cache paths are environment-overridable, with original Docker defaults preserved. No production service was restarted or changed.

### Verification and remaining limits

- 28 backend tests pass: exact/stable panel sizes, direct stakeholders, manual context, profile validation, identical approved panels across creative assets, result identity, source adapters, runtime contracts and Flask helper parity. Tests use fixtures and isolated temporary storage.
- Playwright at 1440/768/390 verifies 8→12→13→15→2 participants, custom role/context, preserved deselections, adding after shrinking, unique square Nigerian crops, exact approved profiles submitted, individual report reasons and no horizontal overflow/browser errors. Experiment responses in this browser suite are fixtures; `/panel` uses the actual new local API.
- Additional browser checks verify delayed-response isolation and the 23-source directory/Africa filter at desktop/mobile using the actual local catalog. Actual screenshots were inspected; retained typography/lime palette/layout follow the existing approved direction. Composite references still do not establish an exact pixel baseline.
- A live two-person local-model experiment completed using a synthetic Nigerian school-software brief, product-specific proprietor/administrator roles and exactly the approved profile IDs. This is integration evidence for one example, not a benchmark of behavioral validity.
- Live bounded research test returned three Crossref and three PubMed records with no warnings. Remaining providers are fixture-tested or configuration-dependent; broad live coverage is not claimed.
- Updated Storybook participant and research examples are supplied. Evidence/scripts/backups are in `/Users/BlessedOne/Documents/New project/mirofish-review/personas/`.

Open work: representative Nigerian research and indicator selection, configured SearXNG/key-backed sources, real-person validation of persona assumptions, real microphone/accent benchmarking, full production deployment acceptance and prior audit concerns (authentication, durable multi-worker jobs, real engine execution) remain separate acceptance items. Production `~/MiroFish-Offline` and original `~/MiroFish` remain untouched.

## 15. Interactive meeting, role opinions and decision follow-ups

The user's three attached screenshots identified a static live-evaluation page, collapsed individual reasons and an unconnected stakeholder preview. Their requested next phase was implemented within the existing development application and approved visual direction. This section supersedes earlier statements that the Journey API supplies only independent evaluations and a static graph preview.

### Implemented interaction

- Selected, stable individual profiles retain their independent opening evaluations. A model-generated discussion then proceeds in directed turns: each participant is given another participant's recorded contribution and asked to respond to its concrete trade-off. The reply-routing relationship is assigned by the moderator, not guessed from model-generated IDs. Moderator questions and actual replies are persisted as they arrive. These are guided synthetic model interactions, not footage, real people or an OASIS social-network run.
- Live meeting and report views include keyboard-accessible role tabs, separate participant opinions and remaining concerns, round/topic filters and a recorded transcript. A contributor's portrait remains illustrative and is not a model input. Completed rounds can be revisited from comparison history.
- Results lead with a concise one-sentence synthesis that preserves disagreement and unanswered questions. Users can question the whole panel, a stakeholder role or an individual. The panel can examine a proposed price/product change without replacing the original brief or independent creative rankings.
- Each completed follow-up saves its question, scenario, responding profile IDs, conclusion, synthetic support score and comparison with those same participants' original scores. Scoped conclusions identify their responding group. Follow-up questions keep the active scenario until a new proposal is submitted. The support meter is labelled as fictional-panel support, not assurance. Progress is a separate task-completion measure; no 100% customer-certainty claim is made.
- The graph connects the product, stakeholder roles, participants and topics actually present in recorded contributions. Directed-reply links use the discussion's routing records. Clicking or keyboard-selecting a node shows its opinions; role/person nodes lead to a scoped question. Zoom, internal panning and a dropdown provide alternate navigation at mobile sizes. It is a discussion-derived map, not a verified external knowledge graph.
- Existing reports with individual profile/evaluation records can start their first discussion without redoing discovery. Historical reports fetched from the other runtime stay read-only. Baseline creative scores, objections, recommendations, research evidence, print/report controls, original-engine routes and previous participant/voice fixes are retained.

### Reliability and runtime

The isolated loopback development service on port 5003 adds an asynchronous discussion endpoint and uses the same existing model configuration. Requests validate question/scenario lengths and role/profile membership. Only one model job runs at a time. Actual live contributions are written atomically; failed/cancelled follow-up rounds restore the last committed result and conclusion. Interrupted jobs are identified on restart. Scenario results do not overwrite original rankings. Dialog is bounded to 30 rounds; invalid/empty model replies fail visibly rather than becoming fabricated opinions. Normal Flask endpoint parity is supplied in development source but was not deployed or restarted in production.

### Verification

- 57 backend tests pass, including 12 new tests for peer-context propagation, immutable baselines, scoped price scenarios, validated reply identity/score/topic, single-sentence synthesis, cancellation, asynchronous persistence/concurrent-job rejection, initial meeting integration and recoverable model failure. Two additional checks cover explicit price overrides, currency/billing-period recognition and rejection/repair of superseded monetary terms; new alternative-price suggestions remain possible. Previous discovery, persona, source and runtime tests remain passing.
- Playwright covers live/results/graph at 1440, 768 and 390 widths: role filtering and arrow-key tabs, role-specific proposed-price questions, unchanged original scores, round comparison/review, graph selection/zoom/dropdown, graph-to-person question, failed requests preserving the conclusion, reload persistence and no horizontal overflow/browser exceptions. Browser interaction scenarios use controlled API fixtures; actual screenshots were inspected and revealed a scoped-style issue in nested form controls, which was corrected.
- Existing participant regressions pass again at all three widths, including 8→12→13→15→2 profiles, custom role/context, retained deselections, additions after shrinking and exact approved-panel submission.
- Four interactive Storybook states (discussion, responding, conclusion, graph) were built and rendered at desktop/mobile sizes. Frontend production build passes with the existing non-blocking chunk warning.
- A real local-model two-person experiment and price-scenario follow-up were executed with a synthetic Nigerian school-software brief, with baseline rankings unchanged. Actual generated replies and the saved graph were also opened in the app without API fixtures. Evidence lives in `mirofish-review/interactive/live-check.json`, `screenshots/real-meeting.png`, `screenshots/real-graph.png` and the accompanying scripts/reports.

Visual review used the attached user screenshots and approved shared reference storyboard; typography, lime accent, paper background, rounded controls and existing portraits remain consistent. Exact pixel conformity to the composite storyboards is not claimed. Real-world customer demand, pricing validity, representative Nigerian opinion and certainty are not established by these tests. The original installation at `~/MiroFish-Offline` and the original engine checkout were not modified.

Post-verification correction: a real local-model reply mixed a proposed annual offer with the original monthly cost. The discussion prompt now prioritizes the active offer and assigned identity, bounds repeated transcript context, masks superseded amounts in inference context without changing saved history, and checks recognizable single-price proposals for superseded amounts or conflicting periods. One bounded correction is attempted; persistent conflicts fail the round and preserve the prior conclusion. This is a narrow consistency check, not a guarantee of correct pricing analysis or support for arbitrary multi-fee arithmetic. Long provider summaries retain their full text behind a concise report headline.


## 16. Fresh-search reset — 26 November 2026

Cleared six saved development validation directories across backend/uploads/validation-dev and backend/uploads/validation. Production and original-engine data were untouched. Restarted only the isolated loopback development validation API on port 5003.

Added a one-time development browser migration removing prior validation history, legacy experiment state and journey drafts. Existing browser tabs must refresh to apply it. Storage belonging to other applications and voice-language preferences remain intact. Future drafts can survive refresh; explicitly starting a new experiment clears the prior brief, panel, answers, result, and generated research query. Explicit idea/ad entry links also start fresh.

Every new search has a unique run ID, included in participant identity generation; IDs remain stable inside that search. Validation GET requests include fresh request identifiers. Automatically generated research queries update with the edited brief while manually edited queries are preserved. No backend model-response cache was found. Identical evidence and inputs may legitimately produce similar opinions; unique searches do not imply guaranteed different findings or increased statistical certainty.

Verification: frontend production build passed; all 57 backend tests passed; Playwright verified seeded old history/draft removal, redirect away from an old result, blank new-search entry, distinct search IDs and zero browser exceptions. Inspected the actual blank discovery screenshot. Direct persona verification confirmed distinct identities between runs and stable identities within a run. Evidence: workspace mirofish-review/fresh-search/.


## 17. Additional simulation engines — 26 November 2026

Installed TinyTroupe 0.8.1, Concordia 2.4.0 and AgentSociety 2.12.0 sequentially, in separate Python 3.12.16 environments under engines/. Core imports and dependency checks passed for all three. AgentSociety replay storage round trip passed. Exact commits and dependency locks are recorded. Production, original MiroFish and existing UI/runtime behavior were preserved. See ENGINE-LABS.md for the user-approved four-lab responsibilities, evidence-first orchestration requirements and explicit integration gaps. These installations are not yet connected to the current simulation UI; native model-backed lab acceptance remains outstanding.


## 18. Four lab journeys — 26 November 2026

Implemented four distinct research-brief journeys at /labs with approved four-card selection, bounded intelligent extraction, two-question clarification, voice/text, local materials previews, editable review and saved browser briefs. Original evaluation and classic routes preserved. Frontend and Storybook builds passed; 62 backend tests passed; all four journeys passed Playwright at desktop/mobile sizes. Real local-model auto-fill passed HTTP and browser checks. Actual screenshots reviewed. Native engine execution and per-lab results remain unconnected and are disclosed in the interface; no substitute generic simulation is labeled as a new engine result. See LAB-JOURNEYS.md for flow, storage, endpoint deployment limits, evidence and outstanding work. Production was not modified.


## 19. UI alignment refinement — 26 November 2026

Standardized lab voice button/select to 48px with matching lower edges; corrected label spacing, transcript caption spacing, action-row geometry, review field heading alignment, card footer alignment, input weight and wide-screen header/content/footer gutters. Tablet lab forms now stack at widths up to 1000px, avoiding cramped action wrapping. Mobile preserved evaluation progress uses five equal columns and no nested pill padding, preventing an orphan Results pill. First form labels and overview cards align with their companion content.

Verification: all four lab flows passed Playwright at 320/390/768/1440/1920px (20 combinations), including measured voice control heights/bottom edges and overflow checks. Thirteen preserved evaluation screens captured at 390/1440px; no document overflow or browser exceptions. Existing meeting/results/graph interactions passed at 390/768/1440px. Inspected actual desktop, tablet and mobile screenshots, and refined the tablet breakpoint based on visual review. Frontend build passed. Evidence in workspace mirofish-review/alignment/ and existing interactive screenshot reports. This covers the lab and evaluation journeys; no claim that every data-dependent state of the separate original engine was exercised. Production and backend behavior untouched.


## 20. Ad Lab native simulation connection — 27 November 2026

Connected Ad Lab review to real multipart submission and isolated native TinyTroupe execution. Actual images/video frames are interpreted by the local vision model; video speech uses existing offline Whisper. Four synthetic consumers evaluate every creative, with complete-coverage validation, ordinal ranking, individual opinions, improvements and inspectable media evidence. Added live progress, cancellation, saved-run links and responsive results. Real image end-to-end, video native evaluation, cancellation and offline no-speech audio checks passed. Fixed PyAV/Whisper incompatibility by pinning av 16.1.0 in the isolated engine environment. All 68 backend tests and frontend build passed; responsive Playwright results passed at four widths. Unreadable assets fail explicitly, not via fabricated scores. See AD-LAB.md for method, operational bounds and test coverage. Other new engine adapters and production deployment remain outstanding. Production untouched.


## 21. Remaining lab connections and reliability fixes — 27 November 2026

Connected the existing Idea, Market Intelligence and Market Expansion forms to dedicated native runtime adapters, progress/cancellation, per-option results, individual decisions, execution traces, evidence/method and revise-and-rerun. Existing Ad Lab and classic evaluation routes remain intact. Every new submission creates independent run state; revising preserves the original report. See ALL-LABS.md for implementation and operational limits.

Resolved Concordia MappingProxy serialization by materializing the component context as a dictionary. Isolated MiroFish/OASIS dependencies from the other engines and pinned mcp 1.30.0 to restore CAMEL imports. Avoided OASIS's broken trace recommender using its supported native random feed. Connected the local model via a bounded, validated JSON action policy because its native OpenAI tool-call output can be empty; actual observations, posts, likes/reposts/inactivity and persistence still execute through OASIS. No generic result substitutes for a failed native run. AgentSociety uses native AgentBase/EnvBase/ReplayWriter locally with hypothetical cohorts, rather than claiming a distributed calibrated population simulation.

Added complete option/participant coverage, finite score and decision validation, duplicate option/country rejection, idempotent country×condition normalization, explicit ties/no-purchase recommendations, meaningful error/retry paths, bounded materials, actual PDF extraction and optional research. Failed/cancelled revisions retain attachment names and request reselection. Missing reports stop indefinite polling. Fixed the oversized research checkbox identified in actual mobile screenshots. No probability or 100% assurance claim was added.

Verification: all 78 backend tests passed; frontend and Storybook builds passed; all four engine core imports passed. Real native Concordia, AgentSociety and MiroFish runs completed with persisted native artifacts and working browser results/revision. A PDF-backed Concordia run and real native cancellation/release passed. Ad Lab's existing real image/video evidence remains valid and its UI regression passed at four widths. All four lab results interfaces passed Playwright at 320/390/768/1440px with individual views, method/trace, rerun, cancellation and no document overflow/JavaScript exceptions; actual desktop/mobile screenshots inspected. Live public research returned official country indicators and research metadata, preserving source warnings. Detailed evidence and IDs: ALL-LABS.md and workspace mirofish-review/all-labs/.

Remaining limits: local small-model quality, bounded excerpts and metadata-only discovery; hypothetical cohorts and an initialized small social graph; no native cross-engine consensus or population-scale calibration; no production deployment. Existing non-blocking build notices remain documented. These are disclosed limits, not silently fabricated capabilities. Production installation and original engine source were not modified.


## 22. Central development diagnostics — 27 November 2026

Added a development-only browser/server error ledger and responsive /diagnostics viewer, linked from All labs. Captures JS/promise/Vue/router/console/resource failures, failed fetch/Axios requests, development HTTP warnings/errors, discovery fallback warnings, unexpected server exceptions, native worker failures and discussion failures. Records bounded, redacted context without collecting request bodies, form input or uploaded bytes; API IDs connect browser/backend events. Rotating local JSONL storage, per-tab bounded retry queues, intake limits and idempotent event IDs prevent unbounded growth and duplicate delivery. Intentional cancellation is excluded. Logging/storage failure does not crash simulations; collector disk failure requests retry.

Reviewed retained failed simulation state: MappingProxy, OASIS post_id and missing autonomous-action issues correspond to already verified fixes; the invalid-image case was intentional. Imported historical failures once and labeled them separately. No previous browser ledger existed, so older browser-only failures cannot be reconstructed. Verification checks are retained and hidden by default. No new unresolved functional defect was exposed by the diagnostics checks.

Verification: all 90 backend tests pass; frontend build passes. Playwright exercised actual browser/Vue/promise/console/HTTP/Axios/network/resource capture, redaction, burst suppression, offline queue/reload retry and responsive grouping/filtering at four widths; screenshots inspected. An actual deliberately invalid-media native worker failure was recorded centrally with stack/run ID and no file bytes. Details, limits and operating instructions: ERROR-LOGGING.md; evidence: workspace mirofish-review/error-logging/. Logging is automatic while the local app is open; unattended diagnosis/code modification requires a separate scheduled task. Production untouched.


## 23. QA code review and targeted reliability/performance fixes — 27 November 2026

Reviewed the existing development code and diagnostic ledger; fixed attachment snapshot/reselection loss, creative-label restoration, old Ad-run recovery, fresh Ad seeds, stale submission callbacks, permanent-error polling, stopped-run captions, stale automatic research/country suggestions, compound country parsing, duplicate-country preflight checks and stale save-success state. Corrected official country evidence being sliced out of model context and required native social reaction coverage for every stakeholder.

Reduced avoidable memory work by bounding text/PDF extraction and filtering framework debug stdout before queuing engine events; hardened process cleanup against exit races. Fixed diagnostic queue loss during overflow/in-flight acknowledgment and added a delivery timeout. Original API retries now avoid unsafe mutation duplication while preserving safe transient-read retries and useful server messages. Replaced an ineffective dynamic pending-upload import; the application build warning is gone.

Verification: 96 backend tests, 14 frontend tests, frontend and Storybook builds; focused browser regressions for reproduced bugs; all four lab interfaces at four widths; preserved classic upload with intercepted API requests; real PDF extraction; fresh completed native runs for all four labs. Actual screenshots reviewed. No new non-test errors in the central ledger. Detailed findings, run IDs, tests and limits: QA-CODE-REVIEW.md; evidence: workspace mirofish-review/qa-pass/. Production and original engine source untouched.


## 24. Simulation execution audit — 27 November 2026

The root URL is the journey landing page, not a simulator itself. Its four lab cards route to native engine adapters. The optional legacy evaluation journey instead dispatches to `app/validation/engine.py`: direct local-model scoring, followed by generated discussion. It does not execute OASIS. Its previous “THE MIROFISH SIMULATION” heading was misleading and has been corrected, with an explicit disclosure before starting. Existing functionality is preserved.

Classic uses ontology generation, graph building, graph-derived agent preparation, then the original OASIS simulation runner and report workflow. The simulation UI requests dual-platform execution and dynamic graph-memory updates. Its round count depends on the configured simulated hours, minutes per round and optional maximum. These additional stages explain why it can take longer; no controlled timing benchmark was performed.

The Market Intelligence Lab invokes the original CSV agent graph/model factory and a native OASIS environment through a custom bounded JSON action policy. It initializes a small fully connected network, uses random native feed recommendations, and executes two reaction rounds per tested option. It does not perform the complete classic ontology/knowledge-graph workflow, and should not be represented as equivalent to it.

Persisted completed development run d7bb4be278724a9bbd303946398553ef contains separate native SQLite databases for two options. Each has 2 users, 5 posts, 2 follow records and 13 trace records. This confirms native platform activity in that saved run, rather than merely an engine label. It does not establish that every historical run used that engine.

Other native adapters: Ad Lab runs TinyTroupe participants/world with a bounded advertising action generator; Idea Lab runs Concordia entities/components with a custom purchasing policy; Expansion Lab runs local AgentSociety agent/environment lifecycle and replay, rather than a distributed, calibrated population simulation. All rely on model-generated decisions. Native framework execution does not make conclusions measured real-world predictions.

Production installations and backend5001 were not modified or restarted during this investigation.


## 25. Four-lab UI/UX polish — 27 November 2026

Completed a rendered-page review of the lab picker, all four journeys, every results tab, run recovery states and linked diagnostics, using the approved design references. Corrected visual spacing, wrapped comparison headings, mobile control/readability issues, contrast, progress/recovery presentation, keyboard access and validation focus. Result-page brief navigation now restores that run rather than an unrelated saved draft. Existing simulation and upload functionality was preserved.

The main matrix covers 220 screen captures at 320/390/768/1440 pixels, with zero horizontal overflow or detected axe WCAG A/AA violations. Additional regression checks exercise adaptive questions, automatic population, upload/submission/revision/cancellation, diagnostics and live existing results from all four native frameworks. The frontend build, 14 unit tests and Storybook build passed. See `LAB-UI-UX-REVIEW.md` for the issue inventory, detailed coverage, evidence paths and limits. Production was untouched.
