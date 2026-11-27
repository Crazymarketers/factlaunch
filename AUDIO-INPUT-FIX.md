# English voice-input correction — November 26, 2026

The existing discovery microphone used single-utterance recognition, forced en-US, and appended only `event.results[0][0]`. Cumulative speech-result events could repeat the first phrase while losing later phrases. Interim corrections were not displayed and stopping did not wait for the final result.

The existing flow now uses continuous recognition, every returned segment, a stable recording-start text prefix and replaceable interim text. Final corrections on Stop are retained. Language follows a supported English browser region by default and is selectable. The transcript stays editable after recording and Continue waits for recording to finish. Navigation aborts stale recording callbacks; errors keep captured text and show recovery instructions. No model rewrites the spoken text or invents missing words.

Verification: eight focused Node tests passed; Playwright desktop (1440) and mobile (390) scenarios passed for language, multi-segment capture, interim replacement, final correction, transcript review, error retention and overflow. Actual screenshots were inspected. Frontend production build passed.

These tests simulate browser recognition events. Real microphone/accent/noise recognition accuracy has not been measured. Recognition still uses the browser's speech provider, which may require a network connection. The English region should match the speaker. Production and the backend were unchanged.

Run regression tests from frontend with `node --test tests/dictation.test.mjs`. Evidence and source backups: `/Users/BlessedOne/Documents/New project/mirofish-review/audio-fix/`.
