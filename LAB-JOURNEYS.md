> Current integration status (27 November 2026): all four lab journeys now run their designated native engines. Historical installation-only statements below are superseded by [ALL-LABS.md](ALL-LABS.md). Production remains untouched.

# Four lab journeys

Development entry: http://localhost:3001/labs. Existing Start an Experiment selection now presents the four lab cards. The original business idea/advertising evaluation remains available under “Existing evaluation journey”; classic MiroFish routes remain intact.

## Journey map

| Lab | Starting question | Captured context | Review outcome |
| --- | --- | --- | --- |
| Ad Lab / TinyTroupe | Which advertisement should I spend money on? | Offer, audience, market, desired action; optional channel and success measure | Named creative files and editable ad research brief |
| Idea Lab / Concordia | Will people buy what I am building? | Product, problem, buyer/payer, market, business model, decision; optional price and alternatives | Editable purchase-decision research brief |
| Market Intelligence / MiroFish | How will the market react? | Event/change, affected stakeholders, geographic market, decision; optional time horizon and information channels | Editable reaction brief and original engine link |
| Market Expansion / AgentSociety | Where and under what conditions could I grow? | Product, current market, target markets, customer segment and decision; optional pricing and constraints | Editable country-comparison research brief |

Each journey follows Brief → Clarify → Materials → Review. Discovery extracts facts from a free-form description, fills only empty fields, preserves manually supplied values and asks at most two missing required questions at a time. Completion is computed from required fields rather than a model's claim that a brief is complete. Unknown information remains blank. All values remain editable; changing a captured value marks it as user-provided.

## Experience and visual decisions

Followed the supplied four-card reference and approved frontend/visual-qa/references/shared.png: warm off-white, black editorial typography, lime primary actions, rounded white cards, simple line icons and consistent spacing. Reused the existing editorial photograph with proportional cropping. Desktop uses two columns; mobile stacks content without horizontal overflow. Progress steps support revisiting completed screens. Loading, disabled actions, inline errors, unavailable voice, extraction failure, empty materials and saved-state feedback are present.

Speech uses the existing continuous dictation utility and English region selection, including Nigeria. Transcripts remain visible and editable. Real microphone recognition accuracy still depends on the browser's speech service; no claim of human-verified audio accuracy is made.

## Materials and persistence

Ad preparation accepts 1–20 image/video files; other journeys accept optional images, video, PDF, text and Markdown. Limit 190 MB total; validate extension, count and size; display proportionate image/video previews and editable names; revoke object URLs on removal/unmount. Links must be complete HTTPS URLs.

Files are **local previews at this stage**, not evidence ingestion or engine analysis. Saved drafts store metadata; file bytes are not written into browser storage. Reopening tells users to reselect materials. A prepared brief does not claim that files were read or sources verified.

Each fresh lab card entry creates a distinct run ID and clears that lab's previous active draft; refresh resumes the current draft. Drafts are separate per lab. Explicit saved-brief links reopen the chosen brief. Session drafts use mirofishLabSession:<lab>; fresh-entry tokens use mirofishLabFresh:<lab>; saved briefs use mirofishLabBriefs in localStorage, capped at 50. These are local browser briefs, not server experiments or syncable accounts. No old experiments were deleted for this change.

## Integration boundary

The new text discovery endpoint is POST /api/validation/labs/discovery in the isolated development service on loopback 5003, using the existing local model. It validates lab IDs, schema keys, text lengths and JSON output, prohibits overwriting known facts, and returns explicit manual fallback when extraction fails. It inherits no-store response headers. No external research is triggered while typing. This endpoint must be ported into a deployed service before deploying these journeys; the existing Docker/production installation was not changed.

The three installed engines are **not yet connected to run simulations from these journeys**. Review screens disclose that boundary and offer saving, not a simulated result. The original MiroFish workbench is linked without claiming that the new brief is automatically transferred. Engine adapters, evidence verification, participant approval, native runs, live interaction and per-lab result screens remain the next integration work; existing evaluation functionality remains accessible.

## Verification

- Frontend build passed.
- Storybook build passed; FourLabs/Mobile selection stories added.
- All 62 backend tests passed, including five new lab discovery tests.
- Playwright completed each of four journeys at 1440 px and 390 px, testing auto-filled values, local file validation/preview, editable review, saved state, immediate reload, unique fresh entry, two-question clarification, empty-answer errors, unavailable-service fallback, zero browser exceptions and no horizontal overflow.
- Real local-model HTTP and browser tests captured Nigeria separately from Ghana/Kenya, retained NGN 5000 monthly, and reached review without a mock. Original evaluation entry also verified in browser.
- Actual picker, brief, clarification and review screenshots inspected against references. Evidence in workspace mirofish-review/lab-journeys/screenshots/ and report.json. Auto-fill is useful extraction, not a guarantee that every model interpretation is correct; review remains required.


## Ad Lab execution update — 27 November 2026

Ad Lab now adds Compare my ads on Review, uploads actual image/video files and runs TinyTroupe with progress and ranked results at /labs/ad/runs/<id>. It is no longer brief-preparation-only. Native execution statements above remain applicable to the other unconnected labs. See AD-LAB.md. Saved briefs from earlier versions still require creative reselection.
