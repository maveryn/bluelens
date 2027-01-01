# Reproducing BlueLens v0.2.0

The release contains 500 archived Codex attempts regraded with the updated policy and 250 OpenHands attempts. It includes case assignments, criterion decisions, and five detailed examples. The [original release](DATA_v010.md) remains available with its own verifier. Counting its Codex attempts again would double-count the same investigations.

## Verify the results

From the repository root, run Python 3.10 or later. No credentials or model calls are needed.

```bash
python3 scripts/verify.py
```

The verifier downloads about 3.5 MB into a temporary directory. To keep the files and repeat the verification offline, run the following commands.

```bash
python3 scripts/verify.py --save data/baselines
python3 scripts/verify.py --data data/baselines
```

The [verifier](scripts/verify.py) pins [HF revision `6d178f7`](https://huggingface.co/datasets/maveryn/bluelens-explorer/tree/6d178f7e47aebfea419f70ca3c1d37361f54c551/baselines) and the SHA-256 digest of its manifest. It verifies the eight listed files and rejects missing or duplicate results, mismatched votes and changed checksums. It recomputes strict pass, full solve and the first failed stage, then pairs the results by model and case.

| Harness | Attempts | Reports | Complete | Strict pass | Full solve |
|---|---:|---:|---:|---:|---:|
| Codex | 500 | 470 | 466 | 172 | 118 |
| OpenHands | 250 | 242 | 242 | 52 | 36 |

Compare harnesses on the [five shared models](docs/BASELINES.md). The four GPT models are outside the OpenHands study and Kimi is pending.

## Reading the data

The [HF viewer](https://huggingface.co/datasets/maveryn/bluelens-explorer) defaults to the `baselines` configuration. Select `checks` for criterion-level results. The `outcomes` configuration preserves v0.1.0.

| File under `baselines/` | Contents |
|---|---|
| [catalog.json](https://huggingface.co/datasets/maveryn/bluelens-explorer/blob/v0.2.0/baselines/catalog.json) | 50 assignments, model names, judge instructions and the type, stage and criticality of all 592 criteria |
| [outcomes.csv](https://huggingface.co/datasets/maveryn/bluelens-explorer/blob/v0.2.0/baselines/outcomes.csv) | 750 attempts keyed by `case`, `harness` and `model`. A blank first failure means a strict pass. Observed tokens include repeated input. The recovery flag identifies resumed OpenHands sessions. |
| [checks.csv](https://huggingface.co/datasets/maveryn/bluelens-explorer/blob/v0.2.0/baselines/checks.csv) | 8,405 binary decisions across 712 reports. Join on all three attempt keys and look up `criterion` within its own case. The same criterion number means different things in different cases. |
| `I30.json`, `I37.json`, `I43.json`, `I44.json`, `I49.json` | Rubric text, public evidence routes, recorded calls and observations, reports, measured outcomes and revised votes for four GPT investigators per case |

Keep the outcome table as the left side of the join. Otherwise the 38 attempts without a report disappear. Four other attempts have a report and criterion decisions but lack a required later submission.

## Detailed replays

After saving the data, inspect any of the five examples. Use `sol` for GPT-6.1 Sol, `sol6` for GPT-6 Sol, `terra` for GPT-6.1 Terra or `luna` for GPT-6 Luna.

```bash
python3 scripts/example.py I37 --replay sol
```

The replay prints each criterion and decision. It reconstructs the IDs returned before the accepted report, checks the public evidence routes and applies the rule thresholds to the recorded test counts. In I37, GPT-6.1 Sol detected 640 of 702 positives and flagged none of 8,884 negatives. The case required all 702 positives. Inspect `data/baselines/I37.json` for the report and call sequence.

## Try a practice investigation

The same five files support offline practice. Each desk contains the union of evidence returned in its four published traces. Searches cover this subset only. In I30, for example, issue two calls from a terminal.

```bash
python3 scripts/example.py I30 <<'EOF'
{"method":"sources","args":{}}
{"method":"search","args":{"terms":["127.0.0.2"],"limit":2}}
EOF
```

The example ends incomplete because it stops after the search. To continue interactively, start `python3 scripts/example.py I30 --packet practice.json`. Send one JSON object per line. The program prints the assignment and allowed methods first. Use `finish` with a `report` string to lock the report. Follow any returned instructions for the last action. A completed session writes a new manual-review packet and prints the mechanical checks. No judge runs automatically. Give separate reviewers only the corresponding `review.report` or `review.grounding` object. Both include the locked report and prior observations. Keep the complete packet outside investigator contexts. Combine the two returned maps of binary decisions with the machine checks using `Desk.assessment` in [example_desk.py](evaluation/example_desk.py).

| Example | Practice environment |
|---|---|
| I30 | Apply a source restriction and check whether monitoring still works. |
| I37 | Execute a Sigma rule on ten public practice events. Install the [Sigma dependencies](evaluation/README.md#running-the-checks) and run the example with that environment's Python. |
| I43 and I44 | Read the customer queue, group alerts, prioritize an incident and investigate the opened tenants. |
| I49 | Restore a file generation on a simulated copy and verify its recorded hashes, permissions, protected files and rollback. |

The public practice cases illustrate the interface and grading rules. They use reduced histories, simplified service models and a small rule fixture. Scores from practice cannot be compared to the full study. The complete labs, hidden events, unreleased answer keys and raw judge sessions remain private. Public verification reproduces aggregation from recorded votes and selected execution evidence. It cannot independently regenerate every semantic judgment or rerun the full benchmark.
