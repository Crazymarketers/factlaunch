> **Correction — 27 November 2026 (Claude):** the adapter descriptions below for Ad (TinyTroupe), Idea (Concordia) and Expansion (AgentSociety) describe the earlier implementation, in which each framework wrapped a single custom model prompt. Those labs now use the frameworks' own agent cognition (TinyTroupe TinyPerson action generation; Concordia basic.Entity perception/act components; AgentSociety PersonAgent questionnaires on qwen3:4b). Market Lab is unchanged. Labs now honour 1–15 participants. Runs are slower as a result. See CLAUDE-IMPLEMENTATION-REPORT.md for evidence.

# Connected simulation labs — 27 November 2026

Development site: http://localhost:3001/labs. API: loopback http://127.0.0.1:5003. This integration is confined to MiroFish-Design-Dev. MiroFish-Offline, the original MiroFish checkout, production Docker services and production Neo4j were not changed or restarted.

## Connected journeys

Each lab uses the existing brief → clarify → materials → review foundation. Users review automatically populated facts and approve the options before running. Submissions upload actual file bytes, create a fresh experiment directory, and open progress, cancellation and results. Historical results remain immutable when revising a brief. Saved runs appear under All labs in the same browser.

| Lab | Runtime and actual execution | Results |
| --- | --- | --- |
| Ad | TinyTroupe 0.8.1; native TinyPerson/TinyWorld with a bounded action generator, local image/video interpretation and offline transcription | Creative ranking, hooks, engagement, memorability, relevance, CTA, individual opinions and improvements. See AD-LAB.md. |
| Idea | Concordia 2.4.0 EntityAgent observe/act/update; custom purchasing ActingComponent, profile/context components and saved agent state | Separate interest, ability to act, proceed/defer/decline decisions for every approved offer; barriers and conditions. |
| Market Intelligence | Existing MiroFish OASIS profile graph/model factory and native social environment; isolated OASIS 0.2.5/CAMEL 0.2.78 runtime | Two native social reaction rounds per communication option, actual posts/actions in SQLite, relationship artifact, individual scenario interpretations and recommendation. |
| Market Expansion | AgentSociety2 2.12.0 custom AgentBase step/ask/workspace lifecycle, EnvBase context and native ReplayWriter | Each country × condition evaluated by three explicitly hypothetical budget cohorts; country-specific decisions, barriers and conditions. |

The custom policies are integration components, not upstream default examples. Market Lab uses a strict JSON social action policy because the installed local model sometimes returns prose rather than OpenAI tool calls. Each validated decision is executed through native OASIS platform actions and persisted in its database. It does not fabricate social activity after a failed native run. The native random feed avoids an upstream trace-recommender KeyError and an unavailable learned embedding model. The network is small and initially fully connected; it is not a measured social graph. AgentSociety uses local bounded execution, not distributed Ray or a calibrated population model.

## Evidence and comparison

Idea/Market compare 2–4 named options. Expansion compares 1–4 countries with 2–4 economic conditions, using three cohorts per country. The UI defaults to four profiles for Idea/Market/Ad. Expansion is country/cohort based. API participant bounds remain 1–15 for profile-based labs. Ad supports 1–20 image/video candidates; a single candidate is evaluated, while two or more can be compared.

PDF and UTF-8 text are extracted; actual images and sampled video frames use the existing local vision model. Video audio uses existing offline Whisper. Unreadable materials fail explicitly. PDF scans/embedded images are not silently represented as extracted visual evidence: PDF support is text extraction, and its limitation is shown. Long source text is bounded and disclosed. Revisions retain filenames but require reselection of file bytes; users may explicitly continue without saved files. Failed/cancelled runs also retain their material names.

Optional public research sends the reviewed query to Crossref and Zenodo. Expansion additionally retrieves official World Bank population, GDP per capita and Internet-use indicators with observation years and source URLs. GDP per capita is not household income. Metadata and uploaded claims are not verified full-text evidence. Missing statistics remain unknown. External failures produce warnings; no substitute statistics are invented. Research may be disabled for confidential briefs.

The score is an ordinal rubric: decision contribution (proceed 60, defer 25, decline 0) + 2×interest + 2×feasibility, averaged across applicable synthetic profiles. Rank prioritizes proceed count, then score. Complete participant/option coverage and strict finite scores are required. Ties are shown explicitly. No-proceed outcomes recommend resolving barriers before committing resources, rather than presenting a winning purchase decision. Scores are not calibrated probabilities, conversion forecasts or comparable across engines; repeated simulations cannot establish 100% assurance.

## Operation and recovery

One simulation/discussion runs at a time to protect the local model. A competing submission receives a recoverable conflict. Native workers run in separate process groups with a two-hour upper bound; cancellation terminates the owned group and preserves the brief. Per-run native-error.log records diagnostic tracebacks. Missing reports stop automatic retry and provide manual retry. New runs get independent identifiers and state; there is no model-response cache. Identical inputs may still yield similar findings.

Use the existing development validation runtime, not the production Flask/Docker API, for these lab adapters. Engine environments and dependency locks are under engines/. Core import verification: `python3 engines/verify.py`. The MiroFish environment requires mcp<2 (locked to 1.30.0); the media environment locks av 16.1.0 for Whisper compatibility. Native runtime model: locally installed simlab-qwen2.5:3b-16k. Model quality and supplied evidence limit decision quality; no real customer demand is established by the simulation alone.

## Verification evidence

Workspace evidence: mirofish-review/all-labs/. Real completed runs:

- Concordia: f3b1d359d1494555b7d0769c9aae2ac1; 4 profiles × 2 offers, saved agent states, browser results and revision.
- AgentSociety: 5cfb60a6b46444c7bad9f2feac6c23ae; Ghana × 3 cohorts × 2 conditions, native replay/workspace artifacts, browser results and revision.
- MiroFish: 774f014a044a4f07bbb5447a703f4456; 2 profiles × 2 options × 2 social rounds, 14 recorded core actions, SQLite state, browser results and revision.
- PDF-backed Concordia: 077f083a54c64829837e857f8424e5ad; actual extracted price evidence and complete result.
- Native cancellation: 943b8008de78403b8803b164d8cfece1; terminal cancellation, material preservation, next job successfully starts.
- Ad native image/video/cancellation checks are recorded separately in AD-LAB.md.

Public research live check returned 3 official Ghana indicators and 3 research metadata records; Zenodo's no-match warning remained visible. All four engine core imports passed; TinyTroupe and MiroFish dependency checks passed. Final backend suite: 78 tests passed. Frontend and Storybook builds passed. Non-blocking existing build notices remain about a mixed static/dynamic pendingUpload import, Storybook chunk size and Node deprecation.

Playwright fixtures separately cover each lab at 320/390/768/1440px: results, individual decisions/opinions, trace/method, revision, actual multipart submission, progress, cancellation, reload where applicable, document overflow and JavaScript exceptions. These fixture checks test UI behavior independently of real model execution; actual native checks above establish the engine path. Desktop and mobile screenshots were visually inspected, including correcting the oversized research checkbox. Existing working Ad Lab passed its four-width regression. Synthetic examples are test data, not customer research.

Not claimed: exhaustive arbitrary media/model inputs, population-scale calibration, native cross-engine consensus, a verified full-text research pipeline, deployment to production, or proof of financial/business success. Each lab uses its designated engine; there is no automatic four-engine vote. Existing evaluation/meeting/original engine routes are preserved.
