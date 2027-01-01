# FiberLink v3

FiberLink helps researchers follow papyrus fibers across gaps when a straight projection misses a bend. It traces inward from both ends, proposes curved continuations and exports each candidate as a separate OBJ overlay. Reviewers can compare paths or reject every one. The original traces stay intact.

[Project page](https://inkdna-fiberlink-v3.maltedharp257.chatgpt.site/) · [Tool and examples](TOOL.md) · [Reproduce the study](STUDY.md) · [Scroll inventory](scrolls.csv) · [Band results](bands.csv)

[Download the original tool](InkDNA-FiberLink-v3.zip) · [Download the verification package](FiberLink-v3-evidence.zip)

## Try the offline example

Use Python 3.11 or later with NumPy. From the repository root, run the following in a fresh checkout.

```sh
python -m pip install numpy
python -B -m unittest discover -v
python -B strictview.py bend.json demo --center 128 128 --z 128
```

Open `demo/review.html` locally to inspect two virtual paths. The [walkthrough](TOOL.md) includes an example using real AFV v2 input.

## Original comparison

We masked gaps in 4,608 windows on six previously studied tiles from PHerc0332 and PHerc1667. A match required the same published trace ID and at most 12 native voxels of XY error at all 47 hidden planes and every interior vertex.

| Scroll | Eligible gaps | Combined baseline | Shortlist | Different-ID proposals, baseline to shortlist |
| --- | ---: | ---: | ---: | ---: |
| PHerc0332 | 1,030 | 915 | 940 | 5 to 5 |
| PHerc1667 | 345 | 237 | 258 | 5 to 7 |
| Total | 1,375 | 1,152 | 1,198 | 10 to 12 |

The shortlist retained all baseline matches by design and added 46. Two extra proposals linked different trace IDs. Such proposals can reflect a bad join or a split annotation and need review.

![Comparison of the baseline and two-sided tracing on PHerc0332 and PHerc1667](comparison.png)

## Supplemental study

We tested samples from **28 distinct scroll IDs**, including one listed volume for each of the [13 scrolls eligible for the 2027 Grand Prize](https://scrollprize.org/prizes). Seven IDs had complete regional files, 20 had partial data only and one had guided traces for a geometry check. No test covered an entire scroll. Missing competing fibers in excerpts can inflate match rates.

At the fixed midpoints of complete regional bands from PHerc0826 and PHerc1545, the shortlist matched 1,596 of 1,812 eligible gaps, compared with 1,580 for the baseline. Different-ID proposals rose from 17 to 18. These measurements use a common physical grid and remain separate from the original comparison.

To check the included records, file integrity, volume IDs and arithmetic offline, run from the repository root.

```sh
python -m zipfile -e FiberLink-v3-evidence.zip evidence
python -B evidence/verify.py
```

To recompute predictions from published inputs, open the extracted `evidence` directory and follow the [replay instructions](STUDY.md). The full replay downloads about 1.72 GB. The smaller two-band replay uses about 496 MB.

The results measure agreement with published model traces. Physical continuity across natural breaks and improvements in reading remain unverified.

## Provenance and terms

The two ZIPs match the published downloads byte for byte. The tool source is also available here for review. [SHA256SUMS](SHA256SUMS) covers the repository files, including both archives. Source scans, original traces and model weights are excluded. See the [tool credits](TOOL.md#provenance-and-use) and [study sources](STUDY.md#sources-and-terms) for upstream data terms. This public review copy grants no software license.
