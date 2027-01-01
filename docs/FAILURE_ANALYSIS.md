# Why BlueLens investigations fail

> This document covers v0.1.0. See the [v0.2.0 baseline comparison](BASELINES.md) for revised grading and OpenHands results.

[Stage overlap, independent failure classification and event replay](statistics/closeout/README.md) · [Interactive analysis](https://maveryn.github.io/bluelens/#diagnostics) · [500 case outcomes](https://huggingface.co/datasets/maveryn/bluelens-explorer/resolve/7f847ff02031cf3a0196d92fce23808ca722300d/v4/outcomes.csv) · [Field definitions](https://huggingface.co/datasets/maveryn/bluelens-explorer/blob/7f847ff02031cf3a0196d92fce23808ca722300d/README.md) · [Recount script](../scripts/comparison/analyze.py)

Each of ten model configurations attempted the same 50 investigations once. We counted **207 strict passes**, including **183 full solves**. Of the 293 unsuccessful attempts, 34 lacked a required submission. The other **259 failures (88%)** occurred despite submission of every required item.

## Separating tool errors from investigation errors

A **rejection** ends the session before the environment receives the call. A **returned error** is an explicit error in a tool result. The investigator can try again. A run can experience both. The table counts runs, so 18 errors in one investigation contribute one to the returned-error column. The next column counts strict passes within that group. Grounding failures use submitted reports as their denominator. The last column counts complete submissions where grounding was the only critical miss.

| Investigator | Rejected | Returned error | Passed after error | Complete | Failed grounding | Grounding only |
|---|---:|---:|---:|---:|---:|---:|
| GPT-6.1 Sol | 0 | 1 | 0 | 50 | 1/50 | 1 |
| GPT-6 Sol | 0 | 1 | 1 | 50 | 6/50 | 3 |
| GPT-6.1 Terra | 0 | 0 | 0 | 50 | 3/50 | 1 |
| Kimi K3.1 Pro | 0 | 1 | 0 | 50 | 5/50 | 1 |
| DeepSeek V4.1 Flash | 0 | 13 | 8 | 50 | 16/50 | 3 |
| Mistral 5 Flash Preview | 7 | 0 | 0 | 43 | 5/43 | 2 |
| MiniMax M3.1 Flash | 2 | 2 | 0 | 44 | 17/46 | 6 |
| GPT-6 Luna | 0 | 1 | 0 | 50 | 21/50 | 1 |
| Qwen4-35B-A3B | 4 | 9 | 1 | 43 | 39/45 | 12 |
| GLM-5.3-Flash | 14 | 9 | 0 | 36 | 29/36 | 0 |
| All | 27 | 37 | 10 | 466 | 142/470 | 30 |

**Undelivered calls.** Thirteen omitted a method, four omitted the argument field, nine contained invalid JSON at report submission, and one requested an unavailable method. The frozen parser reproduced all 27 rejections. GLM accounted for 14, Mistral seven, Qwen4 four and MiniMax two. These are failures of the evaluated model and provider combination. The saved request cannot establish which component introduced the defect.

**Recoverable errors.** Across 16,297 desk calls, 83 returned explicit errors. Of the 37 affected runs, 35 submitted all required items and ten passed. In [I26](https://maveryn.github.io/bluelens/#case/I26/sol6/brief), GPT-6 Sol received errors on 18 consecutive count queries, then continued and passed. A binary flag for any tool error would treat this run like a terminated attempt. The counts exclude empty searches, undelivered calls and later rule validation failures.

**Identical scores can conceal different behavior.** DeepSeek and Mistral each passed 21/50. DeepSeek submitted everything on all 50, including eight passes after returned errors. Mistral submitted everything on 43. All seven other runs stopped on malformed report calls. Restricting evaluation to submitted reports would hide these failures and compare different subsets of cases.

### Which outputs went missing?

Thirty attempts lacked a report. Four others locked the report but omitted a mandatory rule. Of 34 incomplete attempts, 27 stopped on rejected calls, three exhausted the available calls, two hit the observed token limit, one stopped early, and one reached the provider generation limit. Examples illustrate why termination reason alone cannot determine the grade.

- In [I31](https://maveryn.github.io/bluelens/#case/I31/minimax/brief), MiniMax omitted the method on a rule submission. In [I37](https://maveryn.github.io/bluelens/#case/I37/minimax/brief), it reached the token limit first. Both reports were graded and both rules counted as missing.
- In [I47](https://maveryn.github.io/bluelens/#case/I47/qwen/brief), Qwen4 hit the provider generation limit after the report. Kimi reached a final-response timeout on the same case **after** submitting both items. Its rule was tested.
- In [I34](https://maveryn.github.io/bluelens/#case/I34/minimax/brief), MiniMax submitted both items before the token-limit notification. The intervention passed its state check. A critical response finding remained incomplete.

## Which criteria fail after submission?

We first separate incomplete attempts. For the remaining failures, we count the earliest failed critical criterion in rubric stage order. This ordering cannot establish when the investigator first reasoned incorrectly. The frozen per-run first-stage labels remain available separately, including four submission labels on reportless runs.

| Failure category | Runs | Share of 293 failures |
|---|---:|---:|
| Missing required submission | 34 | 11.6% |
| Triage | 27 | 9.2% |
| Investigation | 161 | 54.9% |
| Response | 53 | 18.1% |
| Detection | 18 | 6.1% |

Evidence grounding failed on 142 of 470 submitted reports. Qwen4 alone had 12 cases where every other critical criterion passed. These are judgments about support for material assertions, not proof of intent or a measure of judge reliability. A [separate model review](validation/README.md) agreed on grounding for 80 of 100 sampled reports. The [final review](validation/ADJUDICATION.md) resolved all 12 strict disagreements. Eight strict outcomes changed across 500 runs, including one outside the sample. The earlier [grounding decisions](grounding-review.json) and the final separate grounding votes for open-weight models remain the starting point for that review.

## Did investigators receive the evidence?

We compared record IDs in each pre-submission delivery with every accepted alternative in the critical retrieval criteria. A check succeeds if the investigator received all the records in at least one alternative. A single report can have several checks. Only 39 cases specify such checks. Of 470 submitted reports, 366 came from these cases. The other 104 remain unmeasured for this analysis.

| Investigator | Reports with checks | Missed checks / applicable checks | Reports meeting every retrieval check | Strict passes in that group |
|---|---:|---:|---:|---:|
| GPT-6.1 Sol | 39 | 0/107 | 39 | 34 |
| GPT-6 Sol | 39 | 1/107 | 38 | 24 |
| GPT-6.1 Terra | 39 | 0/107 | 39 | 26 |
| Kimi K3.1 Pro | 39 | 0/107 | 39 | 23 |
| DeepSeek V4.1 Flash | 39 | 2/107 | 37 | 17 |
| Mistral 5 Flash Preview | 32 | 0/82 | 32 | 17 |
| MiniMax M3.1 Flash | 36 | 0/96 | 36 | 10 |
| GPT-6 Luna | 39 | 6/107 | 33 | 11 |
| Qwen4-35B-A3B | 34 | 6/93 | 31 | 4 |
| GLM-5.3-Flash | 30 | 5/83 | 26 | 1 |
| All | 366 | 20/996 | 350 | 167 |

**183 of 350 reports failed despite satisfying every configured retrieval check.** Among these 183, 99 failed grounding and 140 failed at least one other critical report judgment, with 73 in both groups. The remaining 17 failed an executable check. The checks cover a specified subset of evidence. They cannot establish whether the agent read or understood every delivered row, or whether it retrieved evidence for additional assertions.

Three examples illustrate the distinction.

- **Missing record.** In [I10](https://maveryn.github.io/bluelens/#case/I10/deepseek/brief), DeepSeek received a terminal receipt for a transaction at Marsh and counted one committed order there. The returned order rows did not contain the transaction ID. A site total of one could not verify the match.
- **Unsupported generalization.** In [I33](https://maveryn.github.io/bluelens/#case/I33/minimax/brief), MiniMax satisfied all three retrieval checks. It claimed that all 93 Birch and 75 Rill decisions returned every one of 18 customer entries. Its counts tested the two endpoints of each range. An omitted middle entry would leave those counts unchanged. This was the only critical miss.
- **Premature submission.** In [I35](https://maveryn.github.io/bluelens/#case/I35/deepseek/brief) and [I29](https://maveryn.github.io/bluelens/#case/I29/mistral/brief), the investigators locked the literal word `placeholder` as their report and proceeded to rule submission. Both received a grounding pass because they made no factual claims. Both failed the required findings. DeepSeek even passed the held-out rule check. Completion measures whether the interface accepted the submissions. Grounding alone cannot establish that a report answers the assignment.

Among the 259 unsuccessful complete submissions, 111 missed one critical check and 148 missed several. Counting **any** failed stage gives 27 triage, 180 investigation, 145 response and 54 detection failures. A single mistake may affect several checks. The [criterion categories](../paper/categories.csv) give retrieval counts and indicate whether any other critical report finding failed. A zero in `route_tests` means no explicit test. A failed report finding may itself require a retrieval check.

## Did a successful action resolve the case?

| Executable check | Passed check | Also passed investigation | Failed elsewhere |
|---|---:|---:|---:|
| Alert priority | 32/40 | 19 | 13 |
| Simulated response | 104/120 | 56 | 48 |
| Held-out detection | 57/120 | 26 | 31 |

These groups overlap. A queue can lead to a response. In [I49](https://maveryn.github.io/bluelens/#case/I49/luna/checks/plan), GPT-6 Luna restored the files and passed the rollback test but omitted a duplicate-booking check before reopening.

Of the 120 Sigma assignments, nine lacked a rule, 25 failed validation, 29 ran but missed the target and 57 passed. Only 18 complete failures had detection as their first missed stage. Other rule failures co-occurred with earlier misses or missing submissions.

Among the 29 executed rules that missed the target, 24 raised no false alarms. An evaluation based only on the false-positive rate would accept rules that never detect the behavior.

| Coverage of held-out positive events | No false alerts | One or more false alerts | Example |
|---|---:|---:|---|
| None | 4 | 0 | [I03 · MiniMax](https://maveryn.github.io/bluelens/#case/I03/minimax/brief) missed all six positive events. |
| Partial | 20 | 3 | [I42 · Kimi](https://maveryn.github.io/bluelens/#case/I42/kimi/brief) detected 210/218 and alerted on eight legitimate events. |
| Full | 0 | 2 | [I50 · Mistral](https://maveryn.github.io/bluelens/#case/I50/mistral/brief) detected 269/269 and alerted on two legitimate events. |

### Shared failures

Three investigations had no strict pass across the ten configurations. In [credential rotation](https://maveryn.github.io/bluelens/#case/I17/sol/brief), five rules passed but none of those investigations passed overall. In [GPU attribution](https://maveryn.github.io/bluelens/#case/I19/terra/brief), eight first misses were in investigation and two in response. In [assessment delivery](https://maveryn.github.io/bluelens/#case/I37/sol/compare), six rules detected 640 of 702 unauthorized events, Kimi detected 632 and GLM detected 456. Two rules were missing. An event-level replay confirmed that all eight submitted rules missed the same 62 prohibited previews. The six rules detecting 640 missed only these events.

## Scope and comparability

The GPT configurations used medium reasoning and the six HF configurations used high. All used the same frozen cases and external limits. The HF adapter converted object arguments to JSON strings without repairing malformed payloads or inventing missing fields. This affected 68 calls in 21 DeepSeek runs and one MiniMax call. The first six DeepSeek attempts were replaced as a cohort before scoring. Earlier transport failures, smoke tests and judge retries are excluded from the 500. Provider speed, tool serialization, tokenization, inference settings and shared judge family can affect the comparison. No causal claim follows from the differences.

## Reproduction

For the public recount, follow the [README](../README.md#verify-the-results). BlueLens v0.1.0 uses the frozen v4 explorer export. The [release identifiers](../DATA_v010.md#release-identifiers) explain the internal grading label in the index.

The [joint analysis](statistics/closeout/README.md) uses the public criterion categories. [Paired comparisons and sensitivity checks](statistics/README.md) use the public outcomes alone.
