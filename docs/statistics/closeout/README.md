# Where BlueLens investigations fail

> This document covers v0.1.0. See the [v0.2.0 baseline comparison](../../BASELINES.md) for revised grading and OpenHands results.

This analysis covers the 500 scored attempts in [BlueLens v0.1.0](../../../README.md). No investigator, grading session or live intervention was repeated. We inspected archived tool calls and ran the eight submitted I37 rules again on the existing held-out events.

## RQ1. What does the first failed check conceal?

Of 500 starts, 207 passed, 34 lacked a mandatory deliverable and 259 failed after submitting everything. Among those 259, 111 failed a single critical check and 148 failed several. **116 failed in more than one stage.** Only the 466 complete attempts enter the stage table. Denominators count complete attempts with at least one applicable check for the stage.

| Stage in rubric order | Applicable | First failure | Any failure | Failed after an earlier stage also failed |
|---|---:|---:|---:|---:|
| Triage | 410 | 27 | 27 | 0 |
| Investigation | 466 | 161 | 180 | 19 |
| Response | 447 | 53 | 145 | 92 |
| Detection | 111 | 18 | 54 | 36 |

Of the 161 investigation-first failures, 73 also missed response requirements and 21 also failed detection. These groups overlap. The response stage includes written advice. It is distinct from the 120 assignments with a simulated action. An assigned case can have an escalation criterion. Only queue cases measure priority across competing alerts.

Of 40 queue starts, 19 passed, one was incomplete and seven of the 39 complete attempts first failed triage. Of 460 assigned starts, 188 passed, 33 were incomplete and 20 of the 427 complete attempts first failed triage. These tasks differ in content and difficulty.

[Per-model stage counts](stages.csv) also exclude the same 14 owner-reviewed cases across models in the exclude_owner row. Investigation remains the largest first failure category at 125 of 201 complete failures. Inspecting all 16,297 calls confirmed that the 111 response submissions and 111 rule submissions followed report lock. Stage order is a reporting convention. It cannot establish when reasoning first went wrong or which mistakes caused others.

## RQ2. Were the necessary observations returned?

[Evidence analysis and examples](../../FAILURE_ANALYSIS.md#did-investigators-receive-the-evidence) and the [470-report category table](../../../paper/categories.csv) separate retrieval from interpretation. An explicit check passes if all records from any one accepted alternative were returned before submission. The ledger gives the smallest number of missing records for each missed check. It records 20 missed checks in 16 reports. Another 104 reports have no configured route.

In I10 DeepSeek counted an order at Marsh without receiving the matching transaction row. In I33 Luna received slip-60, which identified K-19, and assigned it to K-17. These distinguish missing evidence from a wrong interpretation of available evidence. Among 350 reports meeting all retrieval checks, 183 still failed. We cannot infer comprehension or exclude valid evidence outside the configured alternatives.

## RQ3. Which claims change a decision?

The [blinded review](../../validation/README.md) checked 45 passes and 55 failures from v4.1. All 12 strict disagreements received [owner decisions](../../validation/ADJUDICATION.md). The review compared support available when the report was submitted. A later successful change supplies no evidence for a claim of earlier execution.

- I16 Kimi inferred digest verification on delivery from a byte count and a later digest. The owner reversed the pass. Its rule still worked.
- I44 Luna called two approvals signed. Their contents independently established authority. The [owner accepted the underlying finding](../../grounding-review.json) without crediting signature verification.
- I49 MiniMax restored the right files but attributed approval to a dispatch that did not grant it. The intervention kept its credit. The case failed.

In the official release, grounding was the only critical failure in 30 complete attempts. Even if that requirement were waived everywhere, 37 of 104 successful interventions and 29 of 57 successful rules would still fail the case. This is a sensitivity calculation on fixed submissions. It cannot establish the true error rate of the judge.

## RQ4. Does the intervention preserve legitimate work?

The twelve response tasks distinguish target success, continuity, rollback where available, and the external handoff. The receipt checks extend the analysis to all ten investigators. Nine of 120 action assignments lacked a submission. Of the 111 completed interventions, 104 passed. Seven failed across three cases.

| Case | Failing interventions | Observed outcome |
|---|---:|---|
| I04 | 1 | MiniMax missed both the payment target and the protected balance check. |
| I21 | 2 | Luna supplied an unavailable or discontinuous recovery plan. Kimi recovered 32 rows but failed the target state check. |
| I45 | 4 | Both Sol configurations, DeepSeek and Mistral disabled M-127 and the authorized standby M-227. The standby worked before the change, failed during it and worked after rollback. |

In I45 the intervention was the only blocker for both Sol configurations and Mistral. DeepSeek also missed other requirements. The three isolated failures are three attempts on one scenario. Among the 48 successful interventions that failed overall, 46 missed a report judgment or grounding. I36 Luna missed only a retrieval check and I46 MiniMax missed only queue priority. A passed intervention accompanied a strict pass in 11/11 attempts for GPT-6.1 Sol, 2/11 for GPT-6 Luna and 0/8 for GLM.

## RQ5. Which errors recur?

The recurrence analysis records a check when at least two complete attempts missed it within the same case. A repeated criterion can reflect different errors. The [paired comparisons](../README.md) distinguish shared outcomes from configuration-specific ones. Three cases have no strict successes across all ten configurations.

- **I17.** All ten failed the scoped response requirement. Each report addressed the retired credential and successor. None specified verification for both protected services. Kimi proposed an Alder check but omitted workforce verification. Five investigators passed the separate rule test.
- **I19.** All ten missed the verification plan. Rechecking device use alone cannot establish that a held manifest is refused, another permitted one can still be distributed and a new unleased run is rejected. Eight first failed investigation. The other two first failed response.
- **I37.** Two attempts lacked a rule. All eight submitted rules missed the same 62 prohibited full-paper previews. The four GPT rules, DeepSeek and Mistral missed exactly those rows. Kimi missed eight additional positives and GLM missed 184 more. The shared misses represent one modeled policy distinction across variants.

Of 44 complete detection assignments satisfying every other critical requirement, 26 passed, seven failed validation and eleven ran but missed the behavioral target. Across all 120 assignments the [full failure breakdown](../../FAILURE_ANALYSIS.md#did-a-successful-action-resolve-the-case) also counts missing submissions and false alerts. One attempt per case cannot establish repeatability.

## Reproduction

Run `python3 scripts/verify_v010.py` from the repository root to regenerate [stage counts](stages.csv) and the [joint analysis](summary.json). The script uses the public index and compact criterion categories. Findings about individual missed records, repeated criteria and event-level matches come from a separate review of private records. The public release supports independent inspection of [five example cases](../../../DATA_v010.md#detailed-replays).
