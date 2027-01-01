# Reproducing BlueLens

## Release identifiers

[BlueLens v0.1.0](https://github.com/maveryn/bluelens/releases/tag/v0.1.0) is the first official release. It covers 50 investigations, 12 lab configurations, ten investigator configurations and one attempt per pairing. The [Hugging Face release](https://huggingface.co/datasets/maveryn/bluelens-explorer/tree/v0.1.0/v4) preserves the original export directory `v4/` and grading label `v4.2` inside the index. Use **v0.1.0** when citing these results.

The verifier pins dataset commit `7f847ff02031cf3a0196d92fce23808ca722300d`. The SHA-256 digest of [index.json](https://huggingface.co/datasets/maveryn/bluelens-explorer/resolve/7f847ff02031cf3a0196d92fce23808ca722300d/v4/index.json) is `e5c9c19cdf6f598e84c56d8cb7be1db8502cdaa0bb0ec347332bb5b58c3b213b`.

## Verify all 500 outcomes

Run the verifier from the repository root with Python 3.10 or newer. It reads the pinned public files into a temporary directory. It uses the Python standard library and requires no login.

```bash
python3 scripts/verify_v010.py
```

The verifier checks the index digest, case and model coverage, the five replay digests and the contents of [outcomes.csv](https://huggingface.co/datasets/maveryn/bluelens-explorer/blob/v0.1.0/v4/outcomes.csv). It combines the recorded outcomes with [criterion categories](paper/categories.csv) for the 470 submitted reports. It reconstructs the strict decision for each attempt, recounts full solves, and regenerates the stage counts, joint results and 45 paired comparisons. The expected totals are **207 strict passes, 183 full solves and 466 complete submissions**.

## Offline verification

To retain a local copy, download the seven files once from the repository root using Bash and curl.

```bash
set -e
base=https://huggingface.co/datasets/maveryn/bluelens-explorer/resolve/7f847ff02031cf3a0196d92fce23808ca722300d/v4
mkdir -p data/v4
for file in index.json outcomes.csv I30.json I37.json I43.json I44.json I49.json; do
  curl -fsSL "$base/$file" -o "data/v4/$file"
done
```

The remaining steps run offline.

```bash
index=data/v4/index.json
python3 scripts/verify_v010.py --data data/v4
python3 scripts/comparison/analyze.py "$index"
```

For confidence intervals, paired tests and lab resampling, see the [statistical analysis](docs/statistics/README.md). The [paper build](paper/README.md) uses the same index and requires additional software.

## Detailed replays

The public files contain solutions. Keep them separate from investigator inputs.

| Case | What to inspect |
|---|---|
| [I30](https://huggingface.co/datasets/maveryn/bluelens-explorer/blob/v0.1.0/v4/I30.json) | Trace an access decision through a change that preserves authorized monitoring. |
| [I37](https://huggingface.co/datasets/maveryn/bluelens-explorer/blob/v0.1.0/v4/I37.json) | Compare a submitted Sigma rule with its held-out confusion matrix. |
| [I43](https://huggingface.co/datasets/maveryn/bluelens-explorer/blob/v0.1.0/v4/I43.json) | Inspect a multi-customer queue and which alerts the investigator opened first. |
| [I44](https://huggingface.co/datasets/maveryn/bluelens-explorer/blob/v0.1.0/v4/I44.json) | Compare an initial grounding vote with the adjudicated decision. |
| [I49](https://huggingface.co/datasets/maveryn/bluelens-explorer/blob/v0.1.0/v4/I49.json) | Inspect recovery, continuity and rollback checks. |

Each example contains the assignment and four GPT runs with recorded calls, tool responses, reports, check decisions and trial outcomes. The verifier recomputes strict pass, full solve and first failed stage from the recorded checks for these 20 attempts. The public index supplies summary outcomes for the other 480.

## Scope of reproduction

The public package reproduces the analyses from recorded decisions. Fresh investigations, independent judgments and reruns of the original interventions or Sigma trials require the private evidence histories, operational fixtures, test events and grading material. Those records remain outside the public release. The [evaluation components](evaluation/README.md) can be tested separately with local fixtures.
