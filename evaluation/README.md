# Evaluation components

Each case begins with an assigned alert or a queue. The investigator queries a frozen 72-hour history and submits an evidence-backed report. Twelve cases then require a simulated intervention and twelve require a Sigma rule. The [case catalog](../docs/INVESTIGATIONS.md) lists the applicable steps.

## What counts as a pass?

A strict pass requires every mandatory submission and every critical check. A full solve also requires all supporting checks. For a complete submission, the first failed stage follows the rubric order of triage, investigation, response and detection. More than one stage can fail. The [failure analysis](../docs/FAILURE_ANALYSIS.md) counts incomplete attempts separately.

| Component | Responsibility |
|---|---|
| [Tool adapter](bluelens_eval/adapter.py) and [wire format](wire.py) | Validate the tool name, thread, turn, method and arguments. The compatibility layer serializes object-valued JSON arguments without filling in missing fields. |
| [Queue](inbox.py) | Check priority, grouping and the deadline against a supplied alert key. |
| [Criterion scoring](grading.py) | Combine delivered evidence, recorded judge votes, measured state flags and detection counts. A required evidence route passes only if all records on at least one accepted path were delivered. |
| [Sigma execution](sigma_engine.py) and [literal selectors](string_rule.py) | Compile single-event rules with the pinned pySigma SQLite backend and measure matches against supplied events. The literal selector checks apply to profiles requiring exact strings. |
| [Diagnostics](../scripts/comparison/export.py) | Distinguish rejected calls, errors returned to the investigator, missing submissions and unsuccessful detections. |

For example, a response check can require both a denied unauthorized read and a successful monitoring request. The text of the recommendation cannot satisfy either state check. For detection, a measured confusion matrix must meet the case’s minimum recall and false-positive limit. [I37](https://maveryn.github.io/bluelens/#case/I37/sol/checks) shows how a rule can cover 640 of 702 positives without triggering a false alert and still fail.

## Running the checks

From the repository root, run the standard-library checks with Python 3.10 or later.

```bash
python3 -m unittest discover -s evaluation
python3 -m unittest discover -s scripts/comparison
python3 scripts/verify.py
```

For the optional Sigma execution test, install the pinned dependencies in a virtual environment.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r evaluation/requirements-sigma.txt
.venv/bin/python -m unittest discover -s evaluation
```

The local tests use small fixtures. The public verifier reads archived votes and outcomes. The original operator service supplied the case histories, holdouts, isolated response services, runtime configuration and separate judge sessions. These components alone cannot launch a new scored benchmark run. See the [data guide](../DATA.md) for what can be reproduced independently.
