# Participant and research fixes

The existing application at localhost:3001 remains the foundation. The People page now represents individual synthetic participants; group size is no longer confused with the number of role categories.

**Add role:** enter the person's relationship to the product and, optionally, their responsibilities or concerns. Each new role adds one participant (maximum 15). Existing selections remain intact. Review the profile before approving it.

**How responses are generated:** the selected profile's role, market, stated budget/access, decision criteria and supplied role context are included with the actual product brief and available research metadata. The local model generates hypothetical reasons and objections. Portraits are never model inputs. Profiles and reactions are assumptions to validate with real people.

**Nigerian panels:** 16 fictional AI-generated portraits live in `frontend/src/assets/journey/nigeria/`. Profiles include varied illustrative contexts across Nigerian cities. They are not demographic estimates or actual research participants.

**Research:** all 23 sources are catalogued, with implemented metadata/search adapters and clear configuration limits. See `RESEARCH-SOURCES.md`. Seven public metadata adapters need no key; other connectors require keys or SearXNG. Direct statistical dataset/indicator extraction is not implemented by this keyword workflow.

## Local development runtime

Vite proxies validation requests to port 5003. Start:

```sh
'/Users/BlessedOne/Documents/New project/mirofish-review/personas/venv/bin/python' /Users/BlessedOne/MiroFish-Design-Dev/backend/run_validation.py
```

This process uses only development model settings and `backend/uploads/validation-dev` storage. Install its parser dependencies in an isolated environment with `pip install PyMuPDF faster-whisper charset-normalizer` if recreating it. Existing image/video models and DEV Whisper cache are reused. Export `SEARXNG_URL`, `CORE_API_KEY`, `FRED_API_KEY` or optional provider keys in the runtime environment to enable additional sources; keys are not sent to the frontend.

Normal Flask source includes endpoint parity, but the production Docker process was deliberately not restarted or modified. Historical statuses are read-only through the isolated runtime. Use the legacy interface for historical lifecycle operations.

See `PROJECT-AUDIT.md` section 14 and the workspace `mirofish-review/personas/` evidence for verification and limits.
