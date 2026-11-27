# Development testing error log

Open http://localhost:3001/diagnostics, or use **Testing error log** under All labs. Refresh an existing app tab once to activate the new browser capture. The log view refreshes every 10 seconds while visible, groups repeated messages, filters severity, shows historical/verification entries on request, opens related native simulation runs, and exports the entries shown as JSON.

## Recorded information

- JavaScript errors, unhandled promise rejections, Vue errors, router failures and console.error calls.
- Failed fetch and Axios requests, including network failures. Expected AbortError/cancelled requests are excluded.
- Image/script/style resource load errors after the browser collector starts; local blob/data previews are excluded.
- Development API errors, handled validation/conflict warnings, recoverable discovery fallbacks, unexpected server exceptions, failed background simulations and failed follow-up discussions.
- Time in UTC, occurrence time for queued browser events, browser session ID, sanitized page/endpoint path, method/status, stack frames where available, simulation ID/lab/stage where applicable. API errors have an X-MiroFish-Error-ID header for correlation with browser events.

Backend and browser entries can describe the same failed request; correlate their IDs rather than assuming two separate bugs. Validation/conflict 4xx entries are warnings. A log entry is diagnostic evidence, not proof of a defect.

The JSON-lines file is backend/logs/diagnostics/errors.jsonl, with five rotating backups of up to 2 MiB each (about 12 MiB total). It is excluded from Git. Existing native-error.log files remain beside their run state. The dashboard reads the latest 100 entries; older entries remain in the bounded rotations. There is no external telemetry service.

## Data minimization and recovery

The logger does not read forms, request/response bodies, uploaded file bytes, credentials, DOM contents, microphone audio or screenshots. Console objects are omitted. Query strings and URL credentials are removed, messages/stacks are bounded, and recognizable keys/tokens/emails are redacted in both browser and server. Redaction is best effort: application-generated error strings may themselves contain sensitive text; inspect an export before sharing it.

Browser errors are collected only in the existing Vite development app on localhost/127.0.0.1. Production bundles do not install browser instrumentation. The loopback development API accepts bounded batches from local origins, limits intake to 120 events/minute, and does not log the diagnostics endpoint's own failures (preventing recursive logging).

Repeated identical browser messages are suppressed for 10 seconds. Up to 50 pending sanitized events are retained in sessionStorage per tab and retried with backoff when storage/API delivery is unavailable; this survives a tab reload, not closing the tab. Client event IDs prevent duplicate delivery on retry, including recent deliveries across API restarts. Extremely noisy pages, queue overflow, rate limits, rotation, browser termination, errors before collector startup, and opaque cross-origin scripts can limit capture. This is broad application error capture, not a guarantee of recovering every browser/OS failure.

Logging failures do not stop simulations. A failed diagnostic disk write returns a retryable collector failure. Intentional simulation cancellation is not recorded as a software error. Failed historical runs are imported once and labeled historical; they are not relabeled as new failures on every restart. Explicit verification sessions and deliberately failing QA jobs are labeled as checks, with records preserved and hidden by default.

## Review of existing failures

The retained simulation state contained: one Concordia MappingProxy serialization failure, two OASIS post_id feed failures, one no-autonomous-actions failure, and an intentional invalid-image failure. The first three failure groups were fixed and verified by real completed native runs before this logging change (see ALL-LABS.md). The invalid image was deliberately unreadable and correctly failed. No historical central browser log existed, so earlier browser-only failures cannot be reconstructed. Those historical records remain inspectable; no production logs/data were changed.

## Verification — 27 November 2026

- 90 backend tests pass, including redaction, allowlisting, atomic invalid-batch rejection, parallel JSON writes, intake limits, delivery deduplication, history import, live-failure indexing and disk-failure isolation/retry.
- Frontend build passes. Existing non-blocking mixed-import notice remains.
- Real Playwright browser checks capture JavaScript, promise, Vue, console, fetch HTTP, Axios, network and resource errors; verify URL/body/secret omission, duplicate suppression and offline/reload delivery recovery.
- Real invalid-media native worker failure is centrally recorded with run ID and stack; uploaded bytes are absent and the deliberate job is labeled verification.
- Dashboard grouping/severity filters and no horizontal overflow verified at 320/390/768/1440px; actual desktop/mobile screenshots inspected.
- Evidence: workspace mirofish-review/error-logging/, including report.json, worker-report.json, browser-events.json and screenshots/.

The collector runs while the app is open, even if this chat is idle. It does not autonomously edit code or watch logs from an inactive assistant session. Ask **review the error log** to investigate new records and implement verified fixes. A scheduled review can be configured separately if requested. Production MiroFish-Offline remains untouched.
