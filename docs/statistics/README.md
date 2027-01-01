# How sensitive are the model comparisons?

> This document covers v0.1.0. See the [v0.2.0 baseline comparison](../BASELINES.md) for revised grading and OpenHands results.

The [published comparison](../../README.md#results) fixes 50 cases, 12 labs and one scored attempt per configuration and case. These counts are exact for that panel. The intervals below describe variation under different assumptions about case selection. They cannot measure how often a model would reproduce an answer on a second attempt.

## Strict passes

| Investigator | Passed | Rate | Wilson 95% | Resampling labs, central 95% | Original 30 | Additional 20 |
|---|---:|---:|---:|---:|---:|---:|
| GPT-6.1 Sol | 43 | 86% | 73.81–93.05% | 77.08–94.23% | 25 | 18 |
| GPT-6 Sol | 32 | 64% | 50.14–75.86% | 50.0–75.93% | 22 | 10 |
| GPT-6.1 Terra | 32 | 64% | 50.14–75.86% | 52.08–75.93% | 18 | 14 |
| Kimi K3.1 Pro | 27 | 54% | 40.4–67.03% | 39.62–68.63% | 16 | 11 |
| DeepSeek V4.1 Flash | 21 | 42% | 29.38–55.77% | 30.0–53.57% | 11 | 10 |
| Mistral 5 Flash Preview | 21 | 42% | 29.38–55.77% | 26.79–55.77% | 14 | 7 |
| MiniMax M3.1 Flash | 14 | 28% | 17.47–41.67% | 17.31–39.62% | 12 | 2 |
| GPT-6 Luna | 12 | 24% | 14.3–37.41% | 14.0–35.29% | 9 | 3 |
| Qwen4-35B-A3B | 4 | 8% | 3.15–18.84% | 1.96–14.81% | 3 | 1 |
| GLM-5.3-Flash | 1 | 2% | 0.35–10.5% | 0.0–6.38% | 1 | 0 |

The Wilson calculation treats cases as independent Bernoulli trials. Cases from the same lab may be correlated. As a sensitivity check, each of 20,000 bootstrap draws samples 12 labs with replacement, taking all cases from each selected lab together. All models use the same draws. We divide by the number of cases in that draw, retaining the original case weighting. The percentile range is exploratory with only 12 labs. Neither method accounts for deliberate case selection, earlier difficulty calibration or variation in grading.

The original and additional cohorts differ in objectives, calibration history and available actions. For example, GPT-6 Sol passed four more original cases than GPT-6.1 Terra, then four fewer of the additional cases. These are descriptive splits.

## Which cases distinguish models?

| Pair | Both pass | Left only | Right only | Both fail | Gap in points | Exact p | Holm p |
|---|---:|---:|---:|---:|---:|---:|---:|
| GPT-6.1 Sol vs GPT-6 Sol | 29 | 14 | 3 | 4 | +22 | .0127 | .229 |
| GPT-6.1 Sol vs GPT-6.1 Terra | 29 | 14 | 3 | 4 | +22 | .0127 | .229 |
| GPT-6.1 Sol vs Kimi | 25 | 18 | 2 | 5 | +32 | .00040 | .0105 |
| GPT-6 Sol vs GPT-6.1 Terra | 24 | 8 | 8 | 10 | 0 | 1 | 1 |
| DeepSeek vs Mistral | 11 | 10 | 10 | 19 | 0 | 1 | 1 |

GPT-6 Sol and GPT-6.1 Terra each passed 64% of cases but disagreed on 16 of 50. DeepSeek and Mistral each passed 42% and disagreed on 20. GPT-6.1 Sol led the next two models by 22 percentage points. Neither comparison met the .05 threshold after adjustment across all 45 pairs. Failure to reject equal marginal pass rates does not establish equivalence.

[All paired counts](pairs.csv) include two-sided exact McNemar tests conditional on the number of discordant cases and Holm adjustments across all pairs. These tests assume independent pairs across cases. The paired lab ranges in the CSV preserve lab clusters and are unadjusted. The two summaries answer different questions. This is an exploratory analysis of a curated benchmark.

## Sensitivity to review and exposure

[All subsets](rates.csv) remove the same cases for every model. Excluding the 14 investigations subject to owner review across both rounds of review leaves 36 cases. GPT-6.1 Sol passed 29, GPT-6 Sol 23, GPT-6.1 Terra 21 and Kimi 17. Excluding the five public examples gives 39/45, 28/45, 28/45 and 24/45 respectively. Omitting public examples cannot rule out prior exposure.

GPT-6.1 Sol also leads after removing the seven cases with revised judge ballots (I01, I14, I22, I44, I45, I46 and I48), or I33 alone for delayed token reporting. The CSV retains the earlier three-case exclusion as `exclude_owner_v41`. All subsets use [adjudicated v0.1.0 outcomes](../validation/ADJUDICATION.md).

## Reproduce

Set `index` to the path of the [downloaded index](../../DATA_v010.md#offline-verification). Python's standard library is sufficient. The pinned script uses seed 237 and nearest-rank percentiles.

```bash
out=$(mktemp -d)
python3 scripts/comparison/uncertainty.py "$index" "$out"
diff -u docs/statistics/rates.csv "$out/rates.csv"
diff -u docs/statistics/pairs.csv "$out/pairs.csv"
```
