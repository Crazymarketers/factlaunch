# Interactive focus-group workflow

The existing development app now supports a saved, model-generated meeting and follow-up discussion. Production was not modified or restarted.

1. Start a new experiment as usual. The selected profiles first produce independent evaluations, then answer one another’s specific recorded comments. Actual contributions appear as they are generated; the interface does not invent animated dialogue.
2. On the meeting or results page, choose a stakeholder-role tab to see each participant's latest opinion, support score and remaining concern. Filter by topic or recorded round. The transcript includes moderator questions and directed participant replies.
3. The report leads with a one-sentence conclusion. Ask the whole group, a role or one participant to explain or challenge it. Under **Test a price or product change**, enter an explicit proposal such as a different price with its currency and billing period. Each completed round is saved.
4. Compare discussion rounds against the same responding participants' original scores. Original creative rankings, evaluations and product brief remain unchanged. Subsequent questions retain the active scenario until another change is proposed; **Return to original offer** prepares a reset scenario for the next question.
5. Explore the graph: select a role, person or topic to read their recorded contributions. Lines show recorded membership/topic connections and directed replies. Zoom and an accessible dropdown support desktop/mobile navigation.

**What the bar means:** task progress shows work completed. The separate 0–100 support meter is an ordinal score for the responding fictional panel. It is not a confidence interval, assurance percentage, measured willingness to pay or evidence of real customer demand. Suggested prices remain hypotheses for a real pilot.

Existing development reports with saved individual profile records can start their first discussion from the results page. Historical reports served from the other runtime remain read-only; original interfaces and reports remain available. Model/network failures and cancellation preserve the last committed result and conclusion. One model job runs at a time; rounds are bounded to 30.

## Implementation and verification

- `backend/app/validation/meeting.py`: directed turns, validated replies/scores, scoped questions, scenario and round history, one-sentence synthesis.
- `backend/run_validation.py`: loopback development API, persisted actual turns, asynchronous follow-up jobs and cancellation. Same endpoint is supplied in the normal Flask source without deploying it.
- `POST /api/validation/experiments/<id>/discussion`: `{question, role, scenario}`; role is empty, an existing role label or an individual profile ID. Returns 202/job ID; existing status polling streams saved replies and completion.
- `MeetingRoom.vue`, `DecisionWorkbench.vue`, `InsightExplorer.vue`: role tabs, per-person views, round review, follow-up form, comparison and graph exploration. Existing application typography, photography and palette are retained.

Verification evidence is saved in the workspace `mirofish-review/interactive/`: backend tests, responsive Playwright screenshots, Storybook states and a real local-model meeting/scenario test. See `PROJECT-AUDIT.md` section 15 for results and limitations. This is a guided synthetic focus group, not the original OASIS social-network simulation engine, which remains accessible separately.

Recognizable single-price scenarios receive an additional consistency check against superseded amounts and billing periods. A conflicting reply gets one bounded correction; persistent conflicts leave the previous conclusion intact. Multiple-fee proposals keep their full terms and still require review. These checks do not establish a correct market price.
