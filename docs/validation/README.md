# Do the published judgments reproduce under a second review?

> This document covers v0.1.0. See the [v0.2.0 baseline comparison](../BASELINES.md) for revised grading and OpenHands results.

A blinded GPT-6.1 Sol review agreed with **88 of 100 published strict verdicts** (Cohen’s κ = 0.755). Agreement was lower on grounding than on other critical report criteria. All nine published passes challenged by the second reviewer involved grounding. The three proposed reversals in the other direction involved the scope or specificity of the requested handoff and findings.

[Completed adjudication](ADJUDICATION.md) · [Agreement counts](agreement.json) · [Reviewed scores](totals.csv)

| Published strict verdict | Second pass | Second fail | Total |
|---|---:|---:|---:|
| Pass | 36 | 9 | 45 |
| Fail | 3 | 52 | 55 |
| Total | 39 | 61 | 100 |

The second reviewer would grant six fewer passes on this deliberately balanced sample. We preserved the original votes for this comparison. A disagreement identifies a question for adjudication. It cannot establish which reviewer is right or how many errors the benchmark contains.

## What changed after owner review?

The owner resolved all [twelve disputed strict verdicts](ADJUDICATION.md). Seven changed. Applying the I22 amendment to every investigator changed one additional strict verdict. Across all 500 runs, four strict passes were gained and four lost, leaving 207 (41.4%). Full solves fell from 190 to 183 (36.6%). The [reviewed model totals](totals.csv) are separate from the pre-adjudication scores. All agreement statistics here compare the two original sets of votes before adjudication.

## Where did the judgments differ?

| Comparison | Agreements | Agreement | Cohen’s κ |
|---|---:|---:|---:|
| Strict pass, all sampled reports | 88/100 | 88.0% | 0.755 |
| Strict pass, all fixed requirements met | 73/85 | 85.9% | 0.719 |
| Evidence grounding | 80/100 | 80.0% | 0.567 |
| Other critical report judgments | 552/569 | 97.0% | 0.847 |
| All comparable report judgments | 632/669 | 94.5% | 0.776 |

- **Grounding was the main point of disagreement.** The reviewer rejected 18 grounding passes and accepted two grounding failures. In seven investigations grounding alone explains the different strict verdict. In two more, I16 and I33, the reviewer disputed another critical finding as well.
- **The strict outcome hides some differences.** At least one comparable judgment differed in 28 reports. Sixteen still had the same strict result. Fifteen of the 100 sampled reports failed a fixed prerequisite, so a second opinion could never make those 15 pass.
- **The earlier owner decisions were stable in this review.** The reviewer agreed on both grounding and the strict result in I20/GPT-6 Sol, I36/GPT-6 Sol and I44/GPT-6 Luna. Excluding those three leaves 85/97 matching strict decisions. Comparing against the original votes before owner review gives 86/100.
- **The sample differs from the population.** Weighting by the sampling design gives an estimated 90.2% strict agreement among the 470 submitted reports (κ = 0.800). The observed count remains 88/100. No extrapolated verdict replaces a model result.

The 100 successful supplemental sessions reported 7,009,504 observed tokens and a hypothetical API equivalent of $7.24 on the archived price card. We used the subscription runner. Three earlier connections ended before any tool call, ballot or token receipt. Their cost is unknown. Each affected packet received one retry. We verified exactly one successful ballot per packet, 100 distinct threads and 100 distinct containers.

## What was reviewed?

We fixed the published investigator results and the review protocol before collecting any second opinions. The sampling unit was a **report**, with ten selected per investigator configuration across 41 distinct cases. The sampling procedure ranks eligible case IDs by a fixed salted SHA-256 within each model and published outcome. It takes five passes and five failures where possible. Qwen contributed four passes and GLM one. The three [owner decisions](../grounding-review.json) entered with certainty and count toward their group quotas. The final sample contains 45 published passes and 55 published failures.

For the other 30 attempts without an accepted report, we checked the submission record, absence of a judge receipt, recorded termination reason and prior failure against the original archives. They contribute to the 500-run results and are outside the agreement denominator. Four reports elsewhere in the 470 lacked a required rule and remained eligible for sampling.

**Blinding.** A fresh GPT-6.1 Sol session at high reasoning received the assignment, pre-lock queries and delivered observations, locked report and critical semantic criteria. We withheld the investigator ID, previous votes and explanations, outcome, owner rulings, later execution results and task answer key. The model could submit a ballot. It had no desk access. Each verified receipt binds the exact message, requested effort, resolved model, worker image, tool definition and returned votes. The provider did not independently confirm effort. Style and case content may still provide clues to identity.

**What varied.** The published procedure used GPT-6 Sol at high reasoning and a separate grounding review. The supplemental review combined material grounding and the remaining critical report criteria in one ballot. It omitted supporting criteria. Thus the comparison varies model and review procedure together. Both reviewers belong to the same model family and some investigators do too. Agreement can reflect shared mistakes. The blinded comparison used no human labels.

**What stayed fixed.** We held mandatory outputs and executable results fixed, including evidence delivery, triage, response and Sigma tests. For a report finding with its own retrieval requirement, an absent route forces failure regardless of opinion. One such finding in I50/GLM is excluded from the semantic agreement denominator because its original effective outcome cannot isolate the opinion. Its missing route still blocks a strict pass. The archived labels retain the second vote and mark this criterion as masked. This leaves 669 comparable judgments from 670 requested. Criteria on a report are correlated.

**Weighting.** The raw sample overrepresents rare outcomes. Within each model and published outcome, each randomly ranked report represents the remaining population of that stratum divided by the draw after certainty cases have been removed. Owner cases each receive weight one. Weights sum to 470. Weighted agreement estimates the fraction of submitted reports with matching strict outcomes under this design. Cohen’s κ uses the corresponding two verdict marginals. The estimate is sensitive to small draws and does not measure accuracy. The 100 sampled reports do not constitute a new leaderboard.
