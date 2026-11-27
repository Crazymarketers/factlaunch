# QA code review and fixes — 27 November 2026

Scope: the existing development frontend, lab adapters, validation service, document handling, request client, diagnostics and affected original-engine UI paths. Preserved existing functionality and design. No production installation, original engine source, production Docker service or Neo4j was modified.

## Findings fixed

| Finding | Fix and practical effect |
| --- | --- |
| Partly reselecting saved files dropped the remaining filenames from the next snapshot. Clearing missing-file references also did not trigger persistence. | Snapshots retain both actual uploads and pending filenames; removal is watched and persisted. |
| Saved creative display names were used as filenames, breaking reselection after a rename. Ad submission could silently compare only a reselected subset. | Store original filename separately from creative label; restore both and block incomplete reselection until explicitly removed. |
| Retrying an old Ad failure could reopen a newer, unrelated browser draft. | Reconstruct the original brief and creative names from the run's immutable config. Persist actual filenames for new Ad runs too. |
| Late upload responses could redirect after leaving/changing a lab or overwrite its busy/error state. | Guard response/navigation/state updates with route generation and disposal checks; preserve a started run in history even if navigation has changed. |
| Repeated Ad simulations reused the browser draft's participant seed. | Each Ad submission gets a fresh run identifier; original results remain unchanged. |
| Original graph-build failures left an active spinner and only an Error badge; returning to upload lost the visible files/requirement. | Show the actual error and a recovery action, stop the misleading step display, and restore the pending files/requirement when returning. |
| Missing/wrong-lab Ad reports polled forever; stopped runs retained a completion caption. | Stop automatic retry on permanent errors, keep manual retry, reset result tabs on route changes and describe terminal state clearly. |
| Editing product/market facts could leave automatic research queries/target countries stale. Conjunction splitting broke compound country names. | Synchronize automatic suggestions while retaining manual overrides; parse market lists while protecting names such as Trinidad and Tobago. |
| Duplicate target countries were rejected only after submission; a failed save could leave an old success flag. | Validate distinct countries before upload and reset save success before every save attempt. |
| World Bank indicators were appended after research metadata but excluded by the first-six-record model-context slice. | Prioritize official indicators and filter expansion actors to their own country's indicators, retaining bounded metadata context. |
| A social scenario could proceed if any actor reacted, even if others failed. | Require recorded native reactions for every stakeholder; no partial recommendation is produced. Explicit native inactivity remains a valid reaction. |
| Large text/PDF inputs were fully extracted before truncating to an excerpt. | Read a bounded UTF-8 excerpt and stop extracting PDF pages at the character budget; disclose truncation. Keep actual image/video analysis unchanged. |
| Diagnostic acknowledgment removed queue entries by position, losing newer entries if the queue overflowed while a delivery was pending. A hung collector could stop delivery indefinitely. | Acknowledge event IDs rather than queue positions; apply a 10-second delivery timeout and retry while retaining pending events. |
| Original API wrappers automatically retried mutation requests after uncertain failures, potentially duplicating simulations, reports or chat turns. | Retry only known safe GET/HEAD/OPTIONS transient failures; never automatically repeat uncertain mutations, validation failures or cancellations. Keep server error messages available to the UI and preserve Axios request metadata. |
| Framework debug stdout could accumulate in unbounded API-process queues; process-exit races could mask cancellation during cleanup. | Enqueue only structured engine events, always signal stream completion, decode unexpected bytes safely and tolerate an already-exited process group. |
| A dynamic pending-upload import was ineffective because the same module was already statically imported. | Use the shared static import, preserving the upload flow and removing the application build warning. |

## Verification

- 96 backend unit/contract tests pass.
- 14 frontend tests pass, including dictation, compound-country parsing and safe retry rules.
- Frontend and Storybook builds pass; the application mixed-import warning is removed. Storybook still reports tooling/dependency notices; these are not functional errors.
- Focused Playwright checks reproduce and verify partial file reselection/reload, creative-label preservation, explicit removal, old-run recovery, stopped missing-report polling, navigation races, queue-overflow acknowledgment and hung-delivery timeout/retry.
- Original classic upload test verifies that file bytes and requirement reach the original UI API call, a mutation receives exactly one attempt on a simulated 503, and the UI presents the server's message. All API requests in that test are intercepted; production is not invoked.
- All four lab interfaces pass existing 320/390/768/1440px result/submission/regression checks. Actual screenshots of attachment recovery, classic error recovery, expansion review and real engine results were inspected.
- Real PDF extraction succeeds. Contract tests verify bounded large UTF-8 text, early PDF page termination, official-indicator inclusion/country filtering and rejection of partial social reactions.
- Fresh native runs completed: Concordia b2c4e5cf0d364cf7b474171e9f9b490c; AgentSociety 0186de6a5bf648379504de8c10fd58f5; MiroFish d7bb4be278724a9bbd303946398553ef; TinyTroupe image comparison b3d7648f0ebf4cb386c72e62cc0ff86a. Browser results/revision or opinions/reload passed as applicable.
- No new non-historical, non-verification errors appeared in the central diagnostic ledger during the checks. Expected deliberately failing browser fixtures are verification data.

Evidence is in workspace mirofish-review/qa-pass/, plus the fresh native results under all-labs/ and ad-lab/. Existing audit/engine guides remain applicable. This is a targeted correctness and reliability review, not a claim that every possible input/state, real microphone transcript, population-scale model or production deployment has been exhaustively tested. Synthetic scores remain exploratory rather than business-success probabilities.
