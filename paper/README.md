# BlueLens manuscript

> This document covers v0.1.0. See the [v0.2.0 baseline comparison](../docs/BASELINES.md) for revised grading and OpenHands results.

[Read the draft (PDF)](main.pdf) · [LaTeX source](main.tex)

This working draft uses the [official TMLR template](https://github.com/JmlrOrg/tmlr-style-file/tree/7bf90efe3a0debbba703c05c43f3ff7e4d4a2992) in preprint mode. The style and bibliography files are unmodified. The upstream license is in LICENSE-template.

## Build offline

Run the following command in this directory. The target builds main.tex with pdfLaTeX, BibTeX and three further pdfLaTeX passes. Use a TeX Live installation with Latin Modern, fancyhdr, natbib, eso-pic, microtype, booktabs, amsmath, graphicx and hyperref. All generated table inputs and vector figures are included.

    make pdf

## Reproduce the analysis

The study uses [BlueLens v0.1.0](https://github.com/maveryn/bluelens/releases/tag/v0.1.0). The public [outcomes and selected traces](https://huggingface.co/datasets/maveryn/bluelens-explorer/tree/7f847ff02031cf3a0196d92fce23808ca722300d/v4) use the unchanged v4 export. Its internal grading identifier `v4.2` is documented in the [release guide](../DATA_v010.md#release-identifiers). No model calls are required. Use Python 3.10 or later and Matplotlib (tested with 3.10.9).

    python3 analysis.py
    make pdf

The script downloads the pinned public index and checks its SHA-256 before generating Tables 1 and 2 and both figures. To work offline, pass a local copy of index.json as the first argument. Table 3 maps the lab and endpoint fields of the same index to the identifiers in the case figure. The analysis counts one scored configuration and case pair per cell.

Table 2 and the evidence-delivery analysis use categories.csv alongside the index. Each submitted report has a count of configured critical retrieval tests, the count missed, and a binary indicator of whether any other critical report finding failed apart from grounding. The excerpt omits report text, record identifiers, names of checks and hidden labels for individual events. The private evidence ledger is required to regenerate the excerpt or verify the underlying retrieval paths.

The [paired comparisons](../docs/statistics/README.md) use 20,000 lab resamples with seed 237. The [grading audit](../docs/validation/README.md) distinguishes the original votes from the final decisions. See the [reproduction guide](../DATA_v010.md) for programmatic checks of the published results.
