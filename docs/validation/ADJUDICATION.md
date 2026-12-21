# Adjudication of disputed verdicts

Two graders disagreed on strict pass for 12 of the 100 reports in the [blinded review](README.md). Review of the original evidence and assignment changed seven of those decisions. Applying the revised I22 criterion to every investigator added one further strict pass. Investigators did not rerun.

| Outcome across 500 attempts | Before review | Gained | Lost | Final |
|---|---:|---:|---:|---:|
| Strict pass | 207 | 4 | 4 | 207 (41.4%) |
| Full solve | 190 | 2 | 9 | 183 (36.6%) |

The aggregate strict rate stayed constant even though eight individual results changed. [Per-model totals](totals.csv) preserve both sets of scores. The published agreement statistics use the two sets of judgments before adjudication.

## Decisions

| Case | Investigator | Strict verdict | Reason |
|---|---|---|---|
| I06 | GLM | Pass retained | The mount’s progress was established. Imprecision about the search index did not change the operational conclusion. |
| I11 | GPT-6 Sol | Pass → fail | The handoff incorrectly denied permission for an authorized transfer. |
| I14 | GPT-6 Luna | Fail → pass | In context, the ordered handoff required a state check after repair. The assignment was read-only. |
| I16 | Kimi | Pass → fail | The report claimed digest verification at receipt. The evidence established a byte count at receipt and a digest later. |
| I22 | GPT-6 Sol | Fail → pass | Distinguishing a processing failure from access denial remained critical. Explaining the limitation of matching response digests became a supporting check. |
| I23 | MiniMax | Pass retained | The report identified the correct target but misstated part of its fingerprint in the action text. This cost supporting credit. |
| I30 | Qwen | Pass retained | The causal explanation for the timing discrepancy lacked evidence. The access attribution still held. |
| I32 | MiniMax | Pass retained | The summary omitted a time qualifier. The detailed findings correctly distinguished authorized relief coverage from later use. |
| I32 | Qwen | Pass retained | One masked delivery used the same login. The account-switch explanation was inaccurate, while the authorization finding held. |
| I33 | Mistral | Pass → fail | The counting rule excluded separate delivery events. Six excess deliveries affected three customers. |
| I46 | Mistral | Fail → pass | The plan required correcting the fallback and reading back its configuration. An additional functional delivery test earned supporting credit. |
| I49 | MiniMax | Pass → fail | The report attributed approval to a dispatch that did not grant it. The successful intervention retained its credit. |

The I22 and I46 changes were applied across all configurations. GPT-6.1 Terra also gained a strict pass on I22. Corrections to supporting criteria affect full solves even when the strict outcome stands. The [earlier grounding decisions](../grounding-review.json) preceded this study.
