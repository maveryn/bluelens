<h1 align="center"><img src="docs/assets/lens.svg" width="36" alt=""> BlueLens</h1>

<p align="center">
  <strong>Evaluating AI Agents on End-to-End Security Investigations</strong><br>
  <a href="https://github.com/maveryn/bluelens/releases/tag/v0.2.0">v0.2.0</a> · 50 defensive investigations · 12 lab configurations · 10 models · 750 baseline attempts
</p>

<p align="center">
  <a href="https://maveryn.github.io/bluelens/"><img alt="Project Page" src="docs/assets/badges/project.svg"></a>
  <a href="https://maveryn.github.io/bluelens/#tasks"><img alt="Explore Cases" src="docs/assets/badges/cases.svg"></a>
  <a href="#results"><img alt="Results" src="docs/assets/badges/results.svg"></a>
  <a href="https://huggingface.co/datasets/maveryn/bluelens-explorer/tree/v0.2.0/baselines"><img alt="Public Data" src="docs/assets/badges/data.svg"></a>
  <a href="#verify-the-results"><img alt="Reproduce" src="docs/assets/badges/reproduce.svg"></a>
</p>

BlueLens is a benchmark for evaluating AI agents on end-to-end cybersecurity investigations. Each case starts with an alert or a queue. Agents search up to 72 hours of evidence, establish what happened and submit an incident report. Twelve cases also require a simulated response and twelve require a Sigma rule tested on held-out events.

GPT-6.1 Sol passed **38 of 50 investigations (76%)** with Codex. Among open-weight models, Kimi K3.1 Pro led on Codex with **21/50 (42%)** and Mistral 5 Flash Preview led on OpenHands with **23/50 (46%)**. Kimi has only been evaluated on Codex in this release.

[![46 assigned alerts and 4 queues lead to 50 incident reports. 26 cases end there, 12 require a simulated response and 12 require a Sigma rule.](docs/assets/workflow.svg)](evaluation/README.md)

The [project page](https://maveryn.github.io/bluelens/#results) presents the v0.2.0 results below. The [paper draft](paper/main.pdf) describes the original [v0.1.0 study](DATA_v010.md).

## Results

Each model and harness attempted each investigation once. **Strict pass** requires every mandatory submission and every critical criterion. **Full solve** also requires every supporting criterion. **Complete** counts attempts that submitted every required item, regardless of correctness. All counts are out of 50.

| Investigator | Codex strict | Full | Complete | OpenHands strict | Full | Complete |
|---|---:|---:|---:|---:|---:|---:|
| GPT-6.1 Sol | **38** | 33 | 50 | — | — | — |
| GPT-6 Sol | 27 | 19 | 50 | — | — | — |
| GPT-6.1 Terra | 27 | 18 | 50 | — | — | — |
| GPT-6 Luna | 11 | 5 | 50 | — | — | — |
| Kimi K3.1 Pro | 21 | 14 | 50 | Pending | Pending | Pending |
| Mistral 5 Flash Preview | 20 | 12 | 43 | **23** | 17 | 50 |
| DeepSeek V4.1 Flash | 13 | 8 | 50 | 13 | 9 | 50 |
| MiniMax M3.1 Flash | 8 | 6 | 44 | 12 | 7 | 45 |
| Qwen4-35B-A3B | 6 | 3 | 43 | 2 | 1 | 50 |
| GLM-5.3-Flash | 1 | 0 | 36 | 2 | 2 | 47 |

OpenHands covers five open-weight models. GPT models are outside its evaluation scope. On the **250 matched attempts** per harness, Codex passed 48 (19.2%) and OpenHands passed 52 (20.8%). OpenHands completed 26 more attempts. The [paired analysis](docs/BASELINES.md) examines completion, first failed stages and seven recovered sessions.

The four GPT investigators used medium reasoning. The open-weight routes requested high reasoning. Separate GPT-6.2 Sol sessions at high reasoning assessed report quality and evidence grounding. Code checked retrieved evidence, alert selections, response outcomes and detection behavior. [Grading procedure](evaluation/README.md)

## Example investigations

| Case | Analyst decision | Verification |
|---|---|---|
| [I43 · Triage](https://huggingface.co/datasets/maveryn/bluelens-explorer/blob/v0.2.0/baselines/I43.json) | Which customer needs escalation first during maintenance? | The runner records alert grouping, priority and case opening order. |
| [I30 · Internal access](https://huggingface.co/datasets/maveryn/bluelens-explorer/blob/v0.2.0/baselines/I30.json) | Which client read a restricted file? | A service trial checks whether containment blocks that client and preserves monitoring. |
| [I37 · Assessment release](https://huggingface.co/datasets/maveryn/bluelens-explorer/blob/v0.2.0/baselines/I37.json) | Which students received an exam prematurely? | The submitted Sigma rule must distinguish unauthorized deliveries from legitimate access. |

The [50 investigations](docs/INVESTIGATIONS.md) combine captured service telemetry, simulated user activity and authored records. All investigators receive the same frozen history for a given case. Four investigations begin with a multi-customer alert queue.

## Verify the results

Run the following command with Python 3.10 or later. It downloads about 3.5 MB from [Hugging Face](https://huggingface.co/datasets/maveryn/bluelens-explorer/tree/v0.2.0/baselines) and needs no credentials, third-party packages or model calls.

```bash
python3 scripts/verify.py
```

The verifier recomputes 750 outcomes from 8,405 recorded decisions and checks 20 detailed replays. The [reproduction guide](DATA.md) covers offline use, five local practice cases and the limits of public verification. Complete lab histories and hidden evaluation fixtures remain private.
