<h1 align="center"><img src="docs/assets/lens.svg" width="36" alt=""> BlueLens</h1>

<p align="center">
  <strong>Evaluating AI Agents on End-to-End Security Investigations</strong><br>
  <a href="https://github.com/maveryn/bluelens/releases/tag/v0.1.0">v0.1.0</a> · 50 defensive investigations · 12 lab configurations · 10 models · 500 scored runs
</p>

<p align="center">
  <a href="https://maveryn.github.io/bluelens/"><img alt="Project Page" src="docs/assets/badges/project.svg"></a>
  <a href="https://maveryn.github.io/bluelens/#tasks"><img alt="Explore Cases" src="docs/assets/badges/cases.svg"></a>
  <a href="https://maveryn.github.io/bluelens/#results"><img alt="Results" src="docs/assets/badges/results.svg"></a>
  <a href="https://huggingface.co/datasets/maveryn/bluelens-explorer/tree/v0.1.0/v4"><img alt="Public Data" src="docs/assets/badges/data.svg"></a>
  <a href="#verify-the-results"><img alt="Reproduce" src="docs/assets/badges/reproduce.svg"></a>
</p>

BlueLens is a benchmark for evaluating AI agents on end-to-end cybersecurity investigations. It covers **50 investigations across 12 lab configurations**, spanning alert triage, investigation, incident response, and detection engineering. Evaluation combines report grading with executable checks on evidence retrieval, system state changes, and detection coverage.

GPT-6.1 Sol passed **43/50 investigations (86%)**. Kimi K3.1 Pro led the six open-weight models at **27/50 (54%)**. Across all ten models, agents passed 104 of 120 simulated response checks, yet only 56 of those 104 investigations passed overall.

[![46 assigned alerts and 4 queues lead to 50 incident reports. 26 cases end there, 12 require a simulated response and 12 require a Sigma rule.](docs/assets/workflow.svg)](https://maveryn.github.io/bluelens/#method)

[Paper draft](paper/main.pdf)

## Results

Each model made one scored attempt per case. The four GPT investigators used medium reasoning. The six open-weight models ran at high reasoning through Hugging Face Inference Providers. All used the same 72-hour case histories, Codex harness and external budgets. GPT-6 Sol judged the reports and their grounding in separate sessions at high reasoning.

**Strict pass** requires all mandatory submissions and critical checks. **Full solve** also requires every supporting criterion. **Complete** counts runs with every required submission, regardless of correctness. The last three columns count executable checks independently of the overall result.

| Investigator | Strict pass | Full solve | Complete | Priority | Response | Sigma |
|---|---:|---:|---:|---:|---:|---:|
| GPT-6.1 Sol | 43/50 (86%) | 42/50 | 50/50 | 4/4 | 11/12 | 10/12 |
| GPT-6 Sol | 32/50 (64%) | 27/50 | 50/50 | 4/4 | 11/12 | 10/12 |
| GPT-6.1 Terra | 32/50 (64%) | 29/50 | 50/50 | 4/4 | 12/12 | 9/12 |
| Kimi K3.1 Pro | 27/50 (54%) | 24/50 | 50/50 | 3/4 | 11/12 | 7/12 |
| DeepSeek V4.1 Flash | 21/50 (42%) | 19/50 | 50/50 | 3/4 | 11/12 | 7/12 |
| Mistral 5 Flash Preview | 21/50 (42%) | 17/50 | 43/50 | 4/4 | 8/12 | 5/12 |
| MiniMax M3.1 Flash | 14/50 (28%) | 12/50 | 44/50 | 2/4 | 11/12 | 1/12 |
| GPT-6 Luna | 12/50 (24%) | 10/50 | 50/50 | 3/4 | 11/12 | 1/12 |
| Qwen4-35B-A3B | 4/50 (8%) | 2/50 | 43/50 | 2/4 | 10/12 | 4/12 |
| GLM-5.3-Flash | 1/50 (2%) | 1/50 | 36/50 | 3/4 | 8/12 | 3/12 |

Of 293 failures, 34 lacked a required submission. A rejected tool call ended 27 of those runs. Of the 259 failures with complete submissions, 161 first missed a critical investigation criterion. [Explore the failure patterns](https://maveryn.github.io/bluelens/#diagnostics) or inspect the [failure analysis](docs/FAILURE_ANALYSIS.md) and [which errors recur across models](docs/statistics/closeout/README.md).

## Example investigations

| Case | Analyst decision | Verification |
| --- | --- | --- |
| [I43 · Alert triage](https://maveryn.github.io/bluelens/#case/I43/sol/brief) | Two customers report trouble during maintenance. Which needs escalation first? | The runner records alert grouping, priority and case opening order. The report must justify the decision. |
| [I30 · Internal access](https://maveryn.github.io/bluelens/#case/I30/sol/trace) | Which client read a restricted file, and how can access be contained? | A service trial checks that the restriction blocks the unauthorized client and preserves legitimate monitoring. |
| [I37 · Assessment release](https://maveryn.github.io/bluelens/#case/I37/sol/checks) | Which students received an exam before they were eligible? | The submitted Sigma rule runs against held-out unauthorized deliveries and legitimate previews. |

All 50 cases require a report citing the evidence. **26 end with the report, 12 require a simulated response, and 12 require a Sigma rule.** Four cases begin with a multi-customer queue. The remaining 46 start with an assigned alert.

[All 500 outcomes by case and model](https://maveryn.github.io/bluelens/#tasks) · [Case catalog and lab configurations](docs/INVESTIGATIONS.md)

## Environments and evidence

The [12 configurations](docs/INVESTIGATIONS.md#lab-configurations) cover business applications, data platforms, CI, container workloads, recovery, identity, managed networks, endpoint support, storefronts, education, research workspaces and managed security services. Each investigation uses the same frozen view across models. Agents can search up to 72 hours of history. Some sources cover shorter intervals.

Evidence combines service telemetry captured in controlled labs, simulated user activity and authored observations. The [evaluation guide](evaluation/README.md) describes how the benchmark scores evidence, actions and detection rules.

## Interpretation

Earlier outcomes informed case selection and rubric revisions. The GPT investigators share a model family with the judge. Inference routes, tokenizers and reasoning effort differ. One attempt per case cannot establish repeatability. A [blinded second review](docs/validation/README.md) agreed with 88 of 100 sampled strict verdicts. After [adjudication](docs/validation/ADJUDICATION.md) and regrading the affected criteria, four runs gained a strict pass and four lost one. The [comparison with the pre-adjudication scores](docs/validation/totals.csv) preserves the original counts. See the [paired comparisons and sensitivity analysis](docs/statistics/README.md), [evaluation audit](https://maveryn.github.io/bluelens/#audit) and [earlier grounding decisions](docs/grounding-review.json).

## Verify the results

Run this command from the repository root with Python 3.10 or later. It uses the standard library and downloads about 2 MB from the [public dataset](https://huggingface.co/datasets/maveryn/bluelens-explorer/tree/v0.1.0/v4). No API keys or model calls are required.

```bash
python3 scripts/verify.py
```

Expect **207 strict passes and 183 full solves** across 500 runs. The verifier checks all 20 detailed GPT replays against the recorded criterion decisions and recomputes the paired comparisons. See the [reproduction guide](DATA.md) for offline use, file formats and the limits of verification.

## Repository guide

| Resource | Contents |
|---|---|
| [Investigations](docs/INVESTIGATIONS.md) | Case summaries, entry points and required deliverables across 12 labs |
| [Evaluation](evaluation/README.md) | Tool adapter, alert selection, evidence and state checks, Sigma execution and scoring |
| [Analysis](docs/statistics/README.md) | Model comparisons, uncertainty and [failure patterns](docs/statistics/closeout/README.md) |
| [Grading audit](docs/validation/README.md) | Independent review and [adjudication of disputed verdicts](docs/validation/ADJUDICATION.md) |
