# Lab UI/UX review — 27 November 2026

Reviewed the four existing lab journeys against the approved cream/black/lime references in `frontend/visual-qa/references/` and the approved four-card lab selection supplied in the conversation. Preserved the application, photography, engine adapters, stored results and existing capabilities. The creative target is reference-aligned editorial clarity; this is not an endorsement or certification by Wieden+Kennedy.

## Coverage

| Area | Screens exercised |
| --- | --- |
| Lab selection | Four cards, mobile stacking, desktop grid, keyboard skip navigation |
| Ad / Idea / Market Intelligence / Expansion | Brief, Clarify, Materials and Review for each lab |
| Ad results | Creative ranking, individual opinions, method and next steps |
| Other lab results | Comparison, individual decisions, native trace, expanded trace, evidence and method |
| All four run pages | Running, failed, cancelled, missing run and network unavailable |
| Testing log | Empty, populated/expanded diagnostics and service error |

The main screen matrix captures **220 views** across 320, 390, 768 and 1440 pixel widths. Screenshots were visually inspected individually and in contact sheets; automated checks supplement that review. Controlled error states use request interception and completed real-run payloads. Eight additional live checks loaded existing real results and Ad Lab media through the actual development API. No fresh engine simulation was needed for these presentation changes.

## Problems corrected

| Finding | Change |
| --- | --- |
| Inconsistent result navigation, mobile tab widths and wrapping | Shared tab spacing, separators, selected states and a predictable mobile grid |
| Long option names shifted scores and decision rows | Desktop heading grid with matched title space; verified matching decision-row coordinates in all three real comparison layouts |
| Dense mobile forms and small text | 16px mobile form text, aligned voice controls, consistent control sizes and more readable field spacing |
| Small mobile media tiles | Single-column preview cards with contained media, editable labels and usable removal controls |
| Portrait crops felt cramped | Adjusted crop height and positioning without stretching the source photograph |
| Captions and footer failed contrast checks | Darkened secondary text on lime, cream and upload surfaces; retained the approved palette |
| Validation errors could remain off-screen | Focus and scroll the error into view; flag missing clarification answers |
| Next clarification pair appeared without moving keyboard focus | Focus the first new question; preserve captured facts and ask only two gaps at a time |
| Missing/offline runs resembled active simulation progress | Dedicated unavailable screen with retry and All labs recovery; no fictitious 0% progress |
| Initial connection showed misleading 0% | Explicit connecting text; progress appears only after receiving run state |
| Failed ad run retained active video-processing instructions | Stopped-state guidance points to the preserved brief |
| Native wrong-lab response retried indefinitely | Stop automatic polling for that permanent mismatch |
| Progress styling and button alignment varied by engine | Shared progress appearance and block layout for status help/actions |
| Results and diagnostics lacked skip navigation | Added keyboard skip links and main targets |
| Diagnostics could imply there were no errors when loading failed | Separate loading, service-error and genuine empty states |
| “Your brief” could open a different session draft | Restore the current result’s own configuration, using the same preserved-material recovery as Revise |

## Validation

- Main matrix: 220 captures, no horizontal overflow, no axe WCAG 2 A/AA or 2.1 AA violations detected. Automated checks are not a complete accessibility certification.
- Existing native lab regression suite: 12 viewport/lab combinations passed, covering results, opinions, trace, evidence, revise, multipart submission, progress and cancellation.
- Existing Ad Lab suite: all four viewport combinations passed, covering upload, review, submission, results, opinions, method and reload.
- Adaptive flow: passed at 320 and 768 pixels, including two-question batches, automatic population, next-question focus and visible validation errors.
- Diagnostics: three states at both 320 and 768 pixels, no overflow or detected accessibility violations.
- Real saved-run checks: all four labs at 390 and 1440 pixels; no failed HTTP responses or uncaught page exceptions.
- Final desktop card alignment: all three comparison layouts passed exact row-position and accessibility checks.
- Added a Lab Picker Storybook story with router context. Storybook built successfully and the isolated build rendered four actual lab links. The older server on port 6006 had a stale story index; verification used a temporary local server that was closed afterward.
- Frontend production build and all 14 frontend unit tests passed. Existing Storybook tooling emitted dependency/deprecation and chunk-size notices.

Evidence and reproducible browser scripts are in `/Users/BlessedOne/Documents/New project/mirofish-review/visual-polish/`: `final-report.json`, `interaction-report.json`, `live-report.json`, `alignment-report.json`, `brief-navigation-report.json`, and `final/` screenshots.

Scope: the lab picker, all four lab journeys/results and linked diagnostics. The classic engine and legacy application were preserved. No production source, production data, backend5001 service or production container was modified or restarted. These UI checks do not establish that model-generated recommendations predict real-world outcomes.
