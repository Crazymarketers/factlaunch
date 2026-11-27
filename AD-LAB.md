# Ad Lab — connected TinyTroupe simulation

## Use it

Open http://localhost:3001/labs/ad, complete the brief, add your image/video creatives, and press **Compare my ads →** on Review. A saved brief is not a simulation: the comparison button uploads the files and starts a real job. Briefs saved before this integration store filenames only, so reselect their files first.

The progress/results URL is /labs/ad/runs/<experiment-id>. Reopen comparisons from All labs → Your ad comparisons. Refreshing a run restores server-side progress/results. Cancellation stops the owned process group. Failed/cancelled runs preserve the brief and do not fabricate rankings.

## What runs

The isolated development API on loopback 5003 accepts multipart creative files, validates 1–20 supported image/video assets, persists them under backend/uploads/validation-dev/<unique-id>, generates four fictional audience-context profiles and launches the installed TinyTroupe environment in a separate process. Existing generic evaluation and original MiroFish routes remain intact. Production was not modified.

Images are decoded with Pillow, orientation-corrected and proportionally resized, then read by local qwen2.5vl:3b. Videos use the existing ffprobe/ffmpeg parser: maximum five minutes, at most six timestamped sampled frames, and offline Whisper speech transcription when an audio track is present. Missing/unreadable media or dependencies fail the run rather than substituting filename-based opinions.

Native TinyPerson agents in TinyWorld receive the actual extracted creative evidence through listen(), then execute act() with a custom advertising-research ActionGenerator. Their answers are committed through TinyTroupe's native episodic-memory/action lifecycle. This is a bounded task-specific extension, not the unmodified default TinyTroupe prompt. A local OpenAI-compatible model powers those actions; default AD_LAB_MODEL is the already installed simlab-qwen2.5:3b-16k. No hosted provider keys are required, no source evidence is fabricated, and no cross-run answer cache is reused. Each run starts a fresh process. Persistent long-term memory consolidation/embedding retrieval are disabled for this independent creative-evaluation task.

Every participant evaluates every creative in batches of at most three. Results must cover all IDs exactly once per batch and include five numeric 0–10 metrics, a concrete reason, an observed hook and suggested improvements. One bounded correction attempt is permitted; invalid/incomplete results fail the job. The aggregate is produced only after all required evaluations exist.

## Results

Ranked creatives show original media, a synthetic score, participant range, five criterion scores, reasons and improvements. Users can inspect each participant, compare individual perspectives, review what the vision model extracted, inspect limitations and print the report. Tied leaders have no unique winner. A single submitted creative is labeled an evaluation, not a comparative winner.

Weighted ordinal score: hook 25%, engagement 20%, hypothetical memorability 15%, audience relevance 25%, CTA 15%. Each participant's weighted score is averaged across the panel. These are synthetic preferences, not click-through rates, conversion probabilities, real human recall or measured advertising performance. Use the leading creative and a challenger in a controlled campaign before increasing spend. Small synthetic panels and batch context limit generalizability. Participants evaluate model-generated descriptions, so incorrect text/image interpretation can affect opinions; extracted evidence is visible for review.

## Operational limits

- Four participants from the UI; backend validates the existing 1–15 participant range.
- 1–20 creatives, 190 MB total in the UI; 200 MB multipart request ceiling in the API.
- Five minutes per video, six sampled frames; speech transcription omits music and sound effects.
- One active development simulation at a time; two-hour job deadline; bounded model/media subprocess timeouts.
- Python environments remain isolated. TinyTroupe additionally uses faster-whisper 1.2.1 with **av 16.1.0**: av 19.0.2 was incompatible with Whisper's metadata_errors argument. Updated dependency lock records the tested combination.
- This integration belongs to the isolated development runtime. Docker/production deployment and the other new engine adapters remain separate work.

## Verification — 27 November 2026

- Real browser multipart upload of two fictional image ads → actual local vision interpretation → four native TinyTroupe participants per creative → persisted rankings, individual opinions and successful reload. Test scores were 49.1 and 36.1; assertions did not prescribe a winner or score.
- Real video upload → sampled timestamped frames → native TinyTroupe evaluation completed with the 16k model. Single-creative limitation displayed. Separate real video decode/frame analysis passed.
- Real native process cancellation passed.
- Offline Whisper model loaded from existing models/whisper and handled no-speech audio. This is an integration test, not a speech-accuracy benchmark.
- Playwright at 320/390/768/1440px verified multipart submission, progress, rankings, individual opinions, method, reload, no browser exceptions and no horizontal overflow. Actual screenshots, including the real image ranking, were inspected.
- Backend suite: 68 passing tests, including complete 20-ID coverage, ties, metric bounds, reasoning requirements, no partial ranking and multipart creative-name/type validation. Twenty creatives were contract-tested, not a full 20-video runtime benchmark.
- Frontend build and isolated dependency consistency check passed.

Evidence: workspace mirofish-review/ad-lab/ (real-result.json, video-result.json, report.json, screenshots). Existing cached experiment results were not presented as new engine outputs.
