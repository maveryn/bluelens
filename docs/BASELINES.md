# BlueLens v0.2.0 baseline comparison

We regraded the 500 archived Codex investigations under the same policy used for 250 OpenHands attempts. The original [v0.1.0 analysis](FAILURE_ANALYSIS.md) used a different rubric and judge. Comparing those scores with the revised scores on the same investigations measures a change in evaluation.

## Comparing like with like

DeepSeek, GLM, MiniMax, Mistral and Qwen each attempted the same 50 cases with both harnesses. A pair is one model on one investigation. The four GPT investigators and Kimi have only Codex results in this release. The [full table](../README.md#results) reports all ten models.

| Outcome on 250 pairs | Codex | OpenHands |
|---|---:|---:|
| Completed all required submissions | 216 (86.4%) | 242 (96.8%) |
| Strict pass | 48 (19.2%) | 52 (20.8%) |
| Full solve | 29 (11.6%) | 36 (14.4%) |

| Outcome | Both | Codex only | OpenHands only | Neither |
|---|---:|---:|---:|---:|
| Strict pass | 23 | 25 | 29 | 173 |
| Full solve | 11 | 18 | 25 | 196 |

OpenHands recorded four more strict passes overall. Among the 209 pairs where both submitted every required item, Codex passed 48 and OpenHands passed 46. Restricting the comparison to these pairs excludes failures to submit. Completion is part of the benchmark, so the primary comparison includes all 250 pairs.

Seven OpenHands sessions resumed from reconstructed investigator-visible transcripts after an interruption. These were MiniMax on I35 and I40, Mistral on I37–I40 and GLM on I39. Removing those seven pairs leaves **47/243** strict passes for Codex and **51/243** for OpenHands.

## Where did attempts fail?

The following counts use the full roster for each harness. Their denominators differ. Each attempt contributes to one row. A missing mandatory submission takes precedence over the staged checks. For completed attempts we take the first failed critical stage in rubric order. This identifies a failed requirement, which can differ from the point at which an investigator made the underlying mistake.

| First failure or success | Codex, 10 models | OpenHands, 5 models |
|---|---:|---:|
| Submission | 34 | 8 |
| Triage | 23 | 20 |
| Investigation | 172 | 130 |
| Response | 88 | 35 |
| Detection | 11 | 5 |
| Strict pass | 172 | 52 |
| Total | 500 | 250 |

Of the 34 incomplete Codex attempts, 27 ended in protocol errors. Two reached the observed-token limit and two timed out on the final response. The other three stopped because of a tool budget, a provider error or a missing completion. Five OpenHands attempts hit the tool limit and three stopped on invalid tool JSON. The response stage covers case-specific recommendations as well as simulated actions. Only 12 cases require an executable response.

## Interpretation

The same case can appear in several model pairs. Each model and harness ran once per case. These counts describe the evaluated configurations. They cannot establish repeatability or isolate the effects of tool handling, inference endpoints and reasoning settings. Earlier runs informed case selection and rubric revisions, and the GPT investigators share a model family with the judge.

Run `python3 scripts/verify.py` to reproduce the tables and sensitivity counts from the [public data](../DATA.md). The [judging procedure](../evaluation/README.md) describes which decisions can be independently checked.
