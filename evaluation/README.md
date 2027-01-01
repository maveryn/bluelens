# Evaluation and grading

BlueLens evaluates the whole investigation. Four cases start with a customer queue and 46 start with an assigned alert. All 50 require a report. Once the report is locked, 12 cases require a response on an isolated copy and another 12 require a Sigma rule. The remaining 26 end at the report. See the [case catalog](../docs/INVESTIGATIONS.md).

## What changed in v0.2.0?

The revised rubric separates omissions that would change an incident lead's decision from useful supporting detail. For example, an analyst must distinguish an unobservable delivery from a confirmed absence of delivery. Naming a plausible explanation for a missing log entry can be supporting detail. Equivalent evidence paths can satisfy the same finding.

The updated policy contains **592 binary checks** across the 50 cases. Of these, 466 are critical and 126 are supporting. The judge changed from GPT-6 Sol to GPT-6.2 Sol at high reasoning. The original Codex reports and evidence remain fixed. Separate sessions assess report requirements and grounding against the evidence delivered before submission.

| Check | Count | Decision procedure |
|---|---:|---|
| Evidence | 102 | Verify receipt of every record on at least one accepted path. A count or a record omitted by pagination does not establish receipt. |
| Triage | 16 | Check which incidents were opened, the escalation order, grouping and deadline. |
| Response | 20 | Check the measured outcome and applicable safeguards, such as keeping authorized monitoring operational. |
| Detection | 12 | Compare the submitted rule's measured recall and false positives with the thresholds for that case. |
| Report | 392 | Assess the requested conclusions, scope, uncertainty and handoff against the case rubric and observed evidence. |
| Grounding | 50 | Independently check for unsupported material claims, including assertions of actions or outcomes the evidence cannot establish. |

## Scoring a run

1. Count every start. An attempt without a report fails both scores and has no votes. Grade an available report even if the agent omitted a mandatory follow-up.
2. Require exactly one binary decision per applicable check. Programmatic checks use the returned records and execution results. A report cannot substitute for a required intervention or a tested detector.
3. Award **strict pass** when the agent submitted every required item and passed every critical check. Award **full solve** when every supporting check passed as well.
4. Record incomplete submissions separately. Otherwise, take the first failed critical stage in the order triage, investigation, response, detection. A case may fail more than one stage.

[Review aggregation](review.py) accepts the catalog criteria and recorded votes for all 750 attempts. [Individual checks](grading.py) evaluate evidence routes, state flags and detection results. The [public verifier](../scripts/verify.py) validates the 20 detailed replays against these checks. See the [data guide](../DATA.md) for the distinction between replaying measured outcomes and running a practice scenario.

## Investigator interface

The baseline budget was 60 native operations, 20 minutes and one million observed tokens per attempt. A final inference can cross an observed token ceiling. The model receives a case assignment and one benchmark tool. The harness controls tool access, and the host keeps the grader separate.

- [Codex adapter](bluelens_eval/adapter.py) and [wire format](wire.py) validate the session and method. The compatibility layer serializes object-valued JSON arguments without filling in missing fields. The generic adapter's defaults are independent of the study budgets.
- [OpenHands practice adapter](openhands_adapter.py) exposes the benchmark tool through OpenHands SDK 1.73.1 with default tools disabled. It takes an operator-supplied LLM, practice desk and tool description. Use one fresh process per case. The adapter does not configure credentials, start inference or reproduce the study's provider service.
- [Desk](example_desk.py), [queue](inbox.py) and [Sigma execution](sigma_engine.py) support the five public practice examples. Their data contains solutions. Give the investigator only the assignment and tool responses.

## Running the checks

Use Python 3.10 or later from the repository root.

```bash
python3 -m unittest discover -s evaluation
python3 -m unittest discover -s scripts/comparison
python3 scripts/verify.py
```

For fresh Sigma execution, install the pinned dependencies in a virtual environment.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r evaluation/requirements-sigma.txt
.venv/bin/python -m unittest discover -s evaluation
```

Replaying recorded detection counts needs only the standard library. [Practice instructions](../DATA.md#try-a-practice-investigation) describe new submissions.
