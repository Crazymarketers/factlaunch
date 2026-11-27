> Current integration status (27 November 2026): all four lab journeys now run their designated native engines. Historical installation-only statements below are superseded by [ALL-LABS.md](ALL-LABS.md). Production remains untouched.

# Simulation engine installation and lab specification

Installed sequentially in MiroFish-Design-Dev on 26 November 2026: TinyTroupe 0.8.1, Concordia (gdm-concordia) 2.4.0, AgentSociety 2.12.0. Each uses a dedicated Python 3.12.16 environment under engines/<engine>/.venv. Original MiroFish and MiroFish-Offline were not modified. No existing simulation path was replaced.

## Installation evidence

- engines/installed.json records package versions, exact upstream commits and interpreter paths.
- engines/<engine>/requirements.lock.txt records resolved dependencies.
- engines/verify.py imports core agents and runtime modules sequentially in isolated processes; engines/verification.json records successful results.
- All three environments passed `uv pip check` (254, 51 and 123 packages respectively).
- AgentSociety's upstream offline replay example passed a real storage write/read round trip.
- Sources: https://github.com/microsoft/TinyTroupe, https://github.com/google-deepmind/concordia, https://github.com/tsinghua-fib-lab/agentsociety.
- AgentSociety 2 was selected because the official project recommends it; v1 is labeled legacy. Do not mix v1 API examples with this installation.

Run installation verification from the development root:

```sh
python3 engines/verify.py
```

Downloaded upstream source is retained under engines/vendor, excluded from application version control. Preserve upstream licenses. Runtime environments are excluded by existing .venv rules. Installation does not start additional servers, download models, or send briefs or credentials to external model providers.

## Approved lab responsibilities

### TinyTroupe — Ad Lab

Question: Which advertisement should I spend money on?

Rank 1–20 image/video creative candidates, identify hooks, evaluate simulated emotional engagement and memorability, compare headlines/messaging/CTAs and audience responses, recommend improvements, and shortlist candidates for real-world campaign testing. Preserve candidate identifiers, filenames, media evidence, audience provenance and individual reasoning in all rankings. Do not treat a transcript alone as proof of visual ad understanding. Videos require temporal evidence such as sampled frames plus audio transcription; image/video interpretation requires a verified multimodal model. Simulated memorability is not measured human recall. Actual spend recommendations require real campaign validation.

### Concordia — Idea Lab

Question: Will people actually buy what I am building?

Validate business/product/service hypotheses through contextual purchasing choices. Include budgets, alternatives (including buying nothing), constraints, trade-offs, adoption barriers, pricing and business models. Report stated interest separately from simulated purchases. Willingness to pay must include currency, billing period, conditions and the tested range. Preserve baseline and follow-up scenario histories. Do not equate a simulated purchase with demonstrated market demand.

### MiroFish — Market Intelligence Lab

Question: How will the market react to something happening?

Retain original knowledge and social interaction capabilities: announcement reactions, reputation/sentiment, competitor responses, information diffusion, influential stakeholders, emerging trends, PR/crises and relationships. Preserve the existing original-engine routes and data. Existing lightweight validation scores are not automatically original-engine knowledge graph or social diffusion outputs.

### AgentSociety — Market Expansion Lab

Question: Where and under what conditions could my business grow?

Model geographic expansion, social/economic behavior, population adoption, cultural context, affordability by income group, economic shocks, penetration and strategy. Country differences must be evidence-based and individually variable. Use explicit population weights, income/currency assumptions, calibrated economic parameters and scenario provenance. Population adoption estimates require calibration and validation; a handful of synthetic profiles is not a population model.

## Shared integration requirements

Keep the existing frontend and approved visual language. Research and evidence verification precede participant generation. An orchestrator selects the appropriate lab; multi-engine jobs should preserve independent per-engine inputs, outputs and disagreements before synthesis. Evidence records need source links, retrieval time, market relevance, coverage and uncertainty. Metadata retrieval alone is not evidence verification or demographic calibration.

Use separate processes for dependency isolation. Each run needs a unique ID, clean agent state, explicit seed where supported, bounded resources, cancellation and resumable progress. Avoid cross-run result cache reuse; TinyTroupe's inspected default CACHE_API_CALLS is already False. Preserve deliberate within-run memory for interaction. Never use unique request IDs to imply factual novelty.

Cross-engine analysis compares findings, disagreement, evidence and limitations; it must not average incompatible scales into a false confidence percentage. Conclusions should support participant drill-down, questions and price/product scenarios without overwriting the baseline. Show installed, configured, running, failed and unavailable as distinct states. Missing engines or model capabilities must produce honest errors, not relabeled generic LLM responses.

## Current readiness and outstanding work

**Completed:** three official libraries installed sequentially, isolated dependencies, exact source revision records, package/import verification, dependency consistency checks and AgentSociety replay smoke test.

**Update (four-lab journeys):** frontend lab selection and four intelligent brief-preparation flows are now implemented; see LAB-JOURNEYS.md.

**Not yet implemented:** production-quality per-lab adapters; 20-creative ingestion/ranking; multimodal compatibility testing; real native model-backed simulations in the three new engines; dataset calibration; evidence verification; orchestrator routing; independent cross-engine synthesis; full lab acceptance tests. The existing application continues using its existing runtime. Import and storage tests do not establish end-to-end simulation correctness.

TinyTroupe defaults to a hosted OpenAI model and separate embeddings; no provider keys or model configuration were changed. Concordia includes Ollama and OpenAI adapters. AgentSociety includes its Ray-based runtime. Model-backed readiness must be tested before enabling each lab. Hosted provider configuration must not silently replace the existing local model setup.


## Ad Lab integration update — 27 November 2026

TinyTroupe is now connected to the Ad Lab, including actual media analysis, native participant execution, ranked results, individual opinions, cancellation and saved runs. See AD-LAB.md for tested behavior and limits. Earlier not-connected statements above are superseded for Ad Lab only; Concordia and AgentSociety remain installed but unconnected.
