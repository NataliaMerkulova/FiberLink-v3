# InkDNA FiberLink 3 · Exterior-only fiber tracing

Create reversible overlays for a gap between two visible sections of a papyrus fiber. FiberLink reads a local AFV v2 tile or anonymous XYZ polylines. It predicts curves through 47 hidden Z planes and returns each path as a separate Wavefront OBJ. A local HTML view compares the curved path and a straight chord in XZ and YZ. No source is modified and no match is accepted automatically.

![Comparison of full matches, conflicts and shape errors in two scans](comparison.png)

## Try it offline

Use Python 3.11+ and NumPy. Install NumPy in a local environment if necessary.

```sh
python -m pip install numpy
python -B -m unittest discover -v
python -B strictview.py bend.json demo --center 128 128 --z 128
```

Open **demo/review.html**. The synthetic scene contains a bend, a straight continuation and an unused end. Open either OBJ in a viewer that supports polyline objects. The JSON contains every option and a no-match flag. The native XYZ coordinates span Z 104 through 152 including both estimated boundaries. Use a fresh output folder each time.

## Try a real tile

Download [the first PHerc0332 tile](https://huggingface.co/datasets/SharpMeow/pherc0332-afv-fibers/resolve/cf3280f2e79acc2ccfe31796f9d335d0c6ba4a99/tiles/z01024_y01024_x00000.afv) to the same folder as the code. Pass the published file hash. The command reads the tile as immutable SQLite.

```sh
python -B strictview.py z01024_y01024_x00000.afv walk --z 6144 --center 3200 7808 --sha256 f59db2d02fb574caf93eb97c66c7624e5ce06c1f4c9c77fc1456fa9283cd86b7
```

At this mask the combined baseline returns no pair. Two-way tracing proposes lower arm 0 and upper arm 1. All three tangent spans support that pairing. The largest deviation from the masked model trace was 1.88 native voxels or less. This is the first additional matched interval by grid order on tile 1. The aggregate counts cover all windows.

1. Open **walk/review.html**. Read the axis scales on each projection. Green marks estimates from exterior samples, orange shows the proposed curve and dashed gray is the chord. The entire opening is hypothetical.
2. Overlay **walk/preview_0000.obj** separately in the same native XYZ frame. Inspect the underlying CT, adjacent sheets and neighboring tiles. A missing record at a tile boundary can resemble an ending. Existing curves can already occupy the gap.
3. Use **walk/options.json** for integration. Each pair indexes geometrically sorted lower and upper arrays. The fields also_combined and shortlist indicate method agreement. They do not estimate probability. Every path stays reversible. If continuity is unclear, keep the source and abstain.

To use another tool's output, pass a JSON object with a single curves field as in bend.json. Use aligned polylines with X, Y, Z in that order. The radius is 64 native voxels with nominal or +1.5 XY indexing. Use integer Z. Examine complete tile coverage before interpreting which arms are available. Generated overlays and local cards contain derived measurements. They stay on your machine.

## Matching rules

First remove all vertices inside the opening. Build each visible arm from an ordered exterior run starting at most eight Z steps outside an edge. Require at least eight further levels of monotone support. Estimate the edge with a secant from visible measurements only. The predictor receives nine XY positions on each side in near-to-far order. Assign search windows only after building those arms.

- **Combined baseline** keeps unique reciprocal straight matches. Unused ends can be paired when the midpoint rule and a bending-energy rule agree. The energy is the square root of squared midpoint mismatch plus one twelfth of squared tangent difference, with slopes scaled to the full opening. Matching tolerance is 12 native voxels.
- **Full list** also offers reciprocal midpoint matches between unused ends. The virtual path is a cubic Hermite curve from the estimated boundaries and exterior tangents.
- **Shortlist** keeps every combined offer and gives priority to additional bends only when midpoint forecasts are reciprocal and differ by at most six voxels at spans of eight, six and four planes. Ties are held. This is an experimental review order. The full list remains in the JSON and OBJs.

## Results and limitations

These are comparisons with our own baselines on publicly released, model-generated AFV guides. They measure neither physical identity nor end-to-end gains over a community tracing system. The first six tiles had been studied previously. Repeated depths can contain the same fiber. A different ID can mean a wrong proposal or a split annotation.

| Scan | Eligible | Combined | Shortlist | Full list |
|---|---:|---:|---:|---:|
| PHerc0332 | 1,030 | 915 / 5 | 940 / 5 | 976 / 6 |
| PHerc1667 | 345 | 237 / 5 | 258 / 7 | 288 / 17 |

Each cell shows full matches / different-ID offers. In 4,608 apertures, 3,410 lacked one or both sides. Multiple traces can cross one window. Source identity enters grading after the geometry choices are fixed. A full match requires a unique ordered reference at the same source ID and at most 12 native XY voxels of error at each of the 47 hidden integer planes and every original interior vertex. All baseline matches were retained. The shortlist adds 46 matches with two additional disagreements. The full list adds 112 matches with 13 additional disagreements. The 66 matches omitted by the shortlist remain available.

For a separate shape comparison, supply both curves with the same correctly paired estimated endpoints on every eligible interval. The median maximum XY error across the 47 hidden planes fell from 1.60 to 0.70 voxels on PHerc0332 and 2.26 to 1.08 on PHerc1667. The chord still had a lower maximum error in 180 and 70 cases respectively. This comparison cannot tell us which ends belong together.

**Correction to the earlier evaluation.** Interpolation across the edge in version 2 allowed hidden coordinates to affect visible samples. Version 3 removes those vertices before interpolation and grid assignment. Eligibility changed, so older scores should not be compared as if the test set were identical. Tests perturb hidden XY values, check between-plane spikes and preserve no-match. The visible input already consists of model traces. This is a masked geometry experiment, not a blinded re-extraction from raw CT.

## Reproduce the comparisons

The JSON manifests list exact source URLs, sizes and SHA-256 values. Download the six files in pins.json to a folder named assets. The scripts verify checksums before opening tiles. Use a separate folder for new output. The optional plot script requires Matplotlib.

```sh
python -B benchmark.py assets
python -B shapes.py assets
python -B plot.py
```

Compare the first two outputs with results.json and shapes.json. The plot reads those packaged aggregate files. The primary grid uses 16 × 16 apertures at 256 spacing and native depth offsets 1024, 2048 and 3072 from each tile origin.

Two further PHerc1667 checks use separate three-tile groups. In the pinned index, filter to at most 55,000,000 bytes per tile, sort by descending fiber count and break ties by tile name. Download the files in extra-pins.json and transfer-pins.json to assets for the following commands.

```sh
python -B extra.py assets
python -B benchmark.py assets --pins transfer-pins.json
```

| Group | Depth offsets | Eligible | Combined | Shortlist | Full list |
|---|---|---:|---:|---:|---:|
| Ranks 16–18 | 768, 1792, 2816 | 249 | 215 / 0 | 222 / 0 | 236 / 2 |
| Ranks 19–21 | 1024, 2048, 3072 | 152 | 117 / 1 | 121 / 2 | 130 / 2 |

Compare with extra-results.json and transfer-results.json. The latter group was selected by rank after fixing the shortlist. Neither check uses an independent source of labels. Keep them separate from the primary results. Attempting to reduce conflicts cannot guarantee their elimination. Do not merge automatically.

## Provenance and use

Vesuvius Challenge and EduceLab scan data, PHerc0332 volume 20251211183505 and PHerc1667 volume 20251217075048, native XYZ spacing 2.399 µm. Chase Hendrick / SharpMeow published the [PHerc0332](https://huggingface.co/datasets/SharpMeow/pherc0332-afv-fibers) and [PHerc1667](https://huggingface.co/datasets/SharpMeow/pherc1667-afv-fibers) tiles using [Qualzz20's AFV v2 model](https://huggingface.co/Qualzz20/afv_fiber_9um_v2) and [spline generator](https://github.com/Qualzz/AVF_SPLINE_GENERATOR). FiberLink samples these traces, simulates gaps and reports aggregate comparisons. See [Vesuvius data documentation](https://scrollprize.org/data) and [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). Respect each upstream asset's terms. No scans, source geometry, private labels, weights or third-party software are redistributed here. Examples are synthetic. NumPy and optional Matplotlib are installed separately.

This review copy grants no software license.
