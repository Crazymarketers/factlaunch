# Development UX corrections — November 26, 2026

Foundation: the existing app at http://localhost:3001, in `/Users/BlessedOne/MiroFish-Design-Dev`. No rebuild of the application and no production installation/container changes.

## Changes

- Fixed People and Graph page/component selector collisions. Participant cards no longer occupy a fraction of the desktop width, and Graph navigation is readable.
- Preserved the approved paper/black/lime direction, aligned typography/spacing, and kept original hero art. Replaced soft discovery artwork with a high-resolution black-and-white editorial portrait following the approved beanie/profile concept, and added clean illustrative synthetic participant portraits with correct square proportions. No real participant identities or reactions are implied.
- Added actual image/video upload previews, drag/drop and filename/error handling. Removed unrelated decorative upload imagery from the active journey; original assets remain.
- Added discovery extraction, editable autofilled fields, and one missing question at a time. Voice and typed answers use the same state. A bounded fallback works when the local model or browser voice is unavailable. Optional brief details are collapsed.
- Added URL-based screen navigation, completed-step indicators, Back/workbench links, text-draft persistence, refresh/reopen handling, empty states and clear error/retry/cancellation feedback.
- Fixed new-run state leakage, stale request navigation/loading, queued polling, multiline HTTPS links and recommendation rendering for object/array model output.
- Added responsive repairs to the existing classic headers, graph/workbench panels and nested report/interview tools. Existing classic and legacy routes/components remain accessible.
- Added missing research route. Preserved legacy screening previews/copy/reports and classic graph/simulation/report/interview functionality in source and fixture-based navigation checks.
- Fixed missing graph-storage dependency at classic simulation start in development source. This backend change is not deployed to the existing container.

## Isolated development discovery

The existing API backend on port 5001 is served by Docker. It was not restarted or changed. A narrow Vite proxy sends only `/api/validation/discovery` to the added host-only adapter at `127.0.0.1:5002`.

The adapter imports the pure discovery helper without initializing Flask, Neo4j or OASIS. It reads only model settings from the development `.env`, maps Docker's host alias to loopback on the host, bounds request size/model time, and does not log briefs or credentials. The normal Flask validation API also has the additive discovery endpoint for an eventual development backend deployment.

Run from the development root if needed:

```bash
python3 backend/run_discovery.py
```

Keep the existing frontend on port 3001. The discovery adapter is running for this review. Browser speech recognition depends on browser support and may use an external browser service; typing remains available. Uploaded file bytes cannot survive refresh and must be reselected; text answers are preserved.

## Verification evidence

- `after/report.json`: 117 passing Playwright checks, including 111 full-page captures across 1440, 768 and 390 widths; both idea/ad branches; classic, process, simulation, run, report, interaction and legacy routes; research, reopen and new-run states. Every API request is fulfilled with fixtures. Nested report/interview panel visibility, horizontal overflow, broken images, runtime errors and graph Back contrast are checked.
- `negative/report.json`: six passing independent QA scenarios covering adaptive extraction, fallback/unsupported voice, corrupt history and refresh, multiline links/multipart config/new-run reset, stale async responses and failed/cancelled/retry states.
- `storybook-captures/report.json`: six rendered journey stories passed and were visually inspected: home, choice, discovery, follow-up question, participants and empty workbench.
- Frontend production build and Storybook build passed. Existing bundler notices about pendingUpload chunking and Storybook bundle size/deprecation remain warnings.
- 17 backend discovery/helper/adapter tests passed without network. Live local-model verification through port 3001 populated all six required fields from a synthetic brief and asked no repeated questions; see discovery-live.json. A final dedicated desktop/mobile portrait check supplements earlier matrix captures.
- `pixel-review/report.json`: before/after change maps only for same-sized captures. Classic desktop landing has zero changed pixels. Changed-size captures are reported without resizing. Approved-reference pixel conformity is BLOCKED because only composite storyboards are supplied.
- Actual screenshots were visually inspected, including full-size participant, mobile report/interview, discovery and Storybook views. Original approved references and all original 48 screenshot artifacts remain unchanged.

## Limits

Fixture browser tests certify interface behavior under the supplied responses; they do not certify actual OASIS, graph generation, research quality or reports. No live simulation, production upload, external research call, browser microphone recording or production database operation was performed. Independent screening and the graph preview retain their honest limitations. Authentication, durable worker ownership and broader engine issues in the initial audit remain outside this targeted UX correction.

Original files are backed up in `pre-change-backup/`. `applied-files.json` records applied paths/hashes. The working tree already contained other modifications before this task; no unrelated changes were reverted.

Final independent visual QA confirmed the replacement discovery portrait resolves the intermediate softness/frame issue. Dedicated desktop/mobile captures passed. Final backend unit count: **17**. Final live extraction returned `mode: model`, populated all six required fields and returned an empty follow-up question list for the supplied synthetic brief. Browser microphone recording and real classic-engine execution remain untested.
