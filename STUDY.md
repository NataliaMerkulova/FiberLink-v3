# FiberLink v3 · Evidence from 28 scroll IDs

This supplement tests the same matcher as the two-scroll release. Its seven Python modules have the same SHA-256 values as the originals. The supplemental adapters handle volume coordinates, file excerpts and aperture grids. The original comparison remains separate. No trace is changed or accepted automatically.

## Check the numbers offline

Unzip into an empty folder. With Python 3.11 or later, run this from the extracted folder.

```sh
python -B verify.py
```

This uses the standard library. It verifies recorded checksums, the 28 catalog IDs and their source volumes, the 13 listed prize IDs, all six band rows and the midpoint arithmetic. It checks the included records. Recomputing the original predictions requires public source data.

- **scrolls.csv** shows one row per scroll ID. Each row uses the most complete test run on that ID and links its source. For tiled inputs the results file gives the sum of three depths on three tiles. For bands it gives one midpoint. Partial rows use three selected depths. Guided counts come from masked intervals in the selected traces. The totals are not comparable across these groups.
- **bands.csv** gives all six measurements in native Z. Primary band tests used fixed midpoints. Follow-ups at one quarter and three quarters reuse each band. At the two midpoints, the baseline matched 1,580 and the shortlist matched 1,596 of 1,812 eligible gaps. Different-ID proposals rose from 17 to 18. PHerc0826 accounts for 1,705 eligible gaps. The upper and lower checks are reported separately.
- **sources/grand-prize.json** records the listed volumes on the [2027 Grand Prize page](https://scrollprize.org/prizes) on December 31, 2026. Each of the 13 IDs has excerpt measurements for one listed volume. Two also have complete comparison bands. **sources/band-index.json** contains the two relevant entries from the publisher’s index. It links the bands to their volumes by file path and hash, since the band headers omit the volume ID.
- **qualwork/scroll_inventory.json** is a derived inventory from the [Vesuvius catalog](https://vesuvius-challenge-open-data.s3.amazonaws.com/metadata.min.json). It includes 43 scroll IDs, 35 with reconstructed volumes, and the separately tested fragment PHerc0009B. The fragment is excluded from 28. Catalog IDs with A and B suffixes count separately. This is sample coverage and no complete scroll was evaluated.

## Reproduce the two complete band comparisons

Use Python 3.11+ with NumPy installed in your environment. Keep assertions enabled. Tested on Linux with Python 3.12.16 and NumPy 2.3.5. These commands download approximately 496 MB of public files, check publisher hashes, score both midpoint planes, check the grid against disjoint 16 × 16 panels, and run the four follow-up depths. Use a fresh extraction for each replay.

```sh
cd bands
python -B fetch.py
python -B score_bands.py
python -B check_grid.py
cd ..
python -B code/banddepths.py
python -B verify.py
```

## Reproduce all supplemental tests

From the extracted folder, run the following with Bash, Python 3.11+ and NumPy. This downloads about 1.72 GB in total and verifies inputs before scoring. It reuses matching files. Allow a few GB of free space and use a separate working directory. Output files are regenerated in place. The last step compares the results with the supplied checksums. Replay depends on the source URLs remaining available and supporting range requests.

```sh
bash replay.sh
```

## How to interpret the tests

A full match requires the source trace ID and an XY error of at most 12 grid units at every one of 47 hidden planes and all interior vertices. Arms come only from exterior points. The shortlist retains baseline matches by construction. A different-ID proposal may be a mistaken join or an annotation split. The tests measure agreement with published traces. Physical continuity and improved reading remain unverified.

For cross-resolution tests, coordinates are converted to a 2.399 µm grid. A 48-unit gap spans about 115 µm and 12 units of XY error correspond to 28.8 µm. This adds no observations. The supplied native-grid comparison changes aperture placement, eligible gaps and physical extent. See code/protocol.md, bands/protocol.md and human/human-protocol.md.

- Five scroll IDs used complete tiles and two used complete regional bands. The PHerc1667 tile set repeats the original control. PHerc0332 uses different edge tiles. Never pool these with the original benchmark.
- Twenty IDs have only excerpts. All 22 excerpt runs, including two overlapping with complete bands, contain V-family traces only. Selection favors long vertical spans and may omit neighboring candidates. Use excerpt scores only to establish compatibility. The first PHerc1447 excerpt contained metadata only. The follow-up read supplies point records. Paris4 uses the metadata ranges in the catalog. Range hashes verify only the retrieved bytes. The excerpt decoder matched SQLite exactly on 161,511 control records.
- PHerc1451 used guided VC3D lines only. Single-partner windows test geometry and abstention. Additional guided tests on PHerc0139 and PHerc0332 add no IDs. The eligibility checks and perturbation test are in human/human-protocol.md.

## Sources and terms

Credit the [Vesuvius Challenge and EduceLab](https://scrollprize.org/data), [Qualzz20](https://huggingface.co/Qualzz20/afv_fiber_9um_v2), [Chase Hendrick / SharpMeow](https://huggingface.co/spaces/SharpMeow/afv-fibers), [Praveen Perera](https://huggingface.co/datasets/praveenperera/afv-v2-fibers), [Qual’s AFV exports](https://dl.ash2txt.org/community-uploads/qual/AutomatedFiberVolumes/) and the [VC3D annotation contributors](https://dl.ash2txt.org/other/annotators/). Respect all source terms, including [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) for the AFV datasets. No source scans, trace coordinates, annotations or weights are bundled. This review copy grants no software license.
