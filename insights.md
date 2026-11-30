# Insights: HISAT2 linear vs graph index

Numbers are copied from `scores.txt`, `scores_t0.txt`, `scores_t100.txt`, the 16 files in `alignments/*.log`, `create_indexes.log`, and the files in `indexes/`. Anything marked **(computed)** was derived from those numbers. Explanations that were not tested are kept in the last section.

## 1. What was run

**Reference.** `hisat2/example/reference/22_20-21M.fa`: 1,000,000 bases of human chromosome 22. 100,000 of them are `N` (positions 20,509,432–20,609,431), so every index reports `len: 900000`.

**Variant file.** `22_20-21M.snp`: 3,502 variants (3,174 single-base, 187 deletions, 141 insertions).

**Indexes** (HISAT2 2.2.3, built from source):

| Index | Variants in index | Share of the 3,502 |
|---|---|---|
| linear | 0 | 0% |
| graph_half | 1,751 | 50.0% |
| graph_twothirds | 2,335 | 66.7% |
| graph_full | 3,502 | 100% |

The half set is contained in the two-thirds set (`NR % 6 < 3` and `NR % 6 < 4`).

**Read sets.** Each is 100,000 fragments (200,000 reads), paired-end, 0.2% sequencing error, simulator defaults otherwise. The simulator had one line changed (`chr_filter = None`).

| Read set | `--snp-prob` | Reads with no variant | Reads with SNP | Reads with indel | Share carrying a variant (computed) |
|---|---|---|---|---|---|
| var_0 | no SNP file | 200,000 | 0 | 0 | 0% |
| var_50 | 0.5 | 165,926 | 31,548 | 2,526 | 17.0% |
| var_80 | 0.8 | 148,537 | 47,521 | 3,942 | 25.7% |
| var_100 | 1.0 | 137,651 | 57,358 | 4,991 | 31.2% |

**Scoring (`score.py`).** Each read is classed from the truth file as `none`, `snp` or `indel`. For each class:
- `aligned%`: reads HISAT2 placed anywhere.
- `correct%`: primary alignment starts within the tolerance of the true start. Unaligned reads count as not correct.
- `clipped%`: reads with soft-clipping.

Tolerance is 10 unless stated.

## 2. Checks that passed

- `var_0` contains only the `none` class.
- `var_0` scores are close on all four indexes (correct 96.91–97.08%).
- The log's overall alignment rate matches `aligned%` (99.98% for linear, var_0).
- Tolerance 10 and 100 give the same results within 0.07 points in every row.
- Tolerance 0 and 10 give identical results for the `none` and `snp` classes.

## 3. Trend A: more variants known by the index

Read across each row: left is no variants known, right is all known.

**SNP reads, correct%**

| Read set | linear | half | two-thirds | full |
|---|---|---|---|---|
| var_50 | 97.92 | 98.93 | 99.17 | 99.71 |
| var_80 | 97.65 | 98.83 | 99.06 | 99.71 |
| var_100 | 97.40 | 98.76 | 99.03 | 99.71 |

**SNP reads, clipped%** (the `none` class is 0.57–0.59% in every run)

| Read set | linear | half | two-thirds | full |
|---|---|---|---|---|
| var_50 | 4.82 | 2.70 | 1.99 | 0.57 |
| var_80 | 5.01 | 2.77 | 2.07 | 0.60 |
| var_100 | 5.13 | 2.84 | 2.10 | 0.59 |

**SNP reads, aligned%**

| Read set | linear | half | two-thirds | full |
|---|---|---|---|---|
| var_50 | 99.64 | 99.81 | 99.86 | 99.98 |
| var_80 | 99.50 | 99.77 | 99.83 | 99.97 |
| var_100 | 99.34 | 99.69 | 99.79 | 99.96 |

**Pairs with no concordant alignment** (of 100,000, from the logs)

| Read set | linear | half | two-thirds | full |
|---|---|---|---|---|
| var_0 | 48 | 49 | 49 | 50 |
| var_50 | 286 | 187 | 163 | 98 |
| var_80 | 506 | 289 | 241 | 128 |
| var_100 | 727 | 402 | 308 | 155 |

What the tables show:
- Every measure improves at each step from linear to half to two-thirds to full, in all three variant read sets.
- SNP-read correct% gain over linear **(computed)**: half +1.01 to +1.36, two-thirds +1.25 to +1.63, full +1.79 to +2.31 points.
- Half the variants gives 56–59% of the full graph's gain; two-thirds gives 68–71% **(computed)**.
- Clipping above the 0.58% level: the half graph has 49–50% of the linear excess and the two-thirds graph 33–34% **(computed)**. The share of variants those indexes do not know is 50% and 33%.
- With the full graph, SNP reads are clipped as rarely as reads with no variant (0.57–0.60% vs 0.57–0.59%).

## 4. Trend B: more variants in the reads

Read down each column: top is no variants in the reads, bottom is the most.

- **Linear index gets worse as the load rises.** SNP-read correct% falls 97.92 → 97.65 → 97.40. Pairs with no concordant alignment rise 48 → 286 → 506 → 727.
- **Full graph stays flat.** SNP-read correct% is 99.71 in all three sets. Pairs with no concordant alignment rise only 50 → 98 → 128 → 155.
- **The gap between them widens.** Full minus linear, SNP-read correct%: +1.79, +2.06, +2.31 **(computed)**.

## 5. Both trends together: all reads

**Overall correct%, all reads (computed from the class rows; rounding ±0.01)**

| Read set | linear | half | two-thirds | full | full − linear |
|---|---|---|---|---|---|
| var_0 | 97.08 | 96.99 | 96.96 | 96.91 | −0.17 |
| var_50 | 96.62 | 96.82 | 96.87 | 96.98 | +0.36 |
| var_80 | 96.33 | 96.69 | 96.78 | 97.00 | +0.67 |
| var_100 | 96.16 | 96.60 | 96.74 | 97.01 | +0.85 |

**Overall alignment rate (from the logs)**

| Read set | linear | half | two-thirds | full |
|---|---|---|---|---|
| var_0 | 99.98 | 99.97 | 99.98 | 99.97 |
| var_50 | 99.89 | 99.92 | 99.93 | 99.95 |
| var_80 | 99.80 | 99.87 | 99.90 | 99.94 |
| var_100 | 99.70 | 99.81 | 99.86 | 99.92 |

What the tables show:
- With no variants in the reads, the graph is slightly worse than linear, and more so with more variants in the index (97.08, 96.99, 96.96, 96.91).
- With variants in the reads, the graph is better, and the advantage grows with the load (+0.36, +0.67, +0.85).
- Linear overall accuracy falls from 97.08 to 96.16 as the load rises. Full-graph overall accuracy stays between 96.91 and 97.01.
- The overall gain is under 1 point in every case.

## 6. Indel reads and tolerance

**Indel reads, correct% at tolerance 10**

| Read set | linear | half | two-thirds | full |
|---|---|---|---|---|
| var_50 | 96.40 | 96.44 | 97.03 | 97.66 |
| var_80 | 95.54 | 96.04 | 96.91 | 97.79 |
| var_100 | 95.13 | 95.81 | 97.15 | 97.94 |

**Indel reads, correct% at tolerance 0 (exact start)**

| Read set | linear | half | two-thirds | full |
|---|---|---|---|---|
| var_50 | 90.86 | 93.51 | 94.93 | 97.31 |
| var_80 | 89.73 | 92.85 | 94.65 | 97.49 |
| var_100 | 89.74 | 93.05 | 95.35 | 97.68 |

**Indel reads, clipped%**

| Read set | linear | half | two-thirds | full |
|---|---|---|---|---|
| var_50 | 9.98 | 5.30 | 4.12 | 0.95 |
| var_80 | 10.15 | 5.68 | 4.29 | 0.91 |
| var_100 | 10.26 | 5.61 | 3.87 | 0.62 |

What the tables show:
- The gap between tolerance 0 and 10 is 5.4–5.8 points on linear and 0.3 points on the full graph **(computed)**. These reads are within 10 bases of the true start but not exactly on it.
- At tolerance 0 the full graph is about 8 points above linear on indel reads (var_100: 89.74 vs 97.68).
- Even with the full graph, about 2% of indel reads are not aligned (aligned% 97.89–98.00).
- This class is small (2,526–4,991 reads).

## 7. Baseline error and read pairs with more than one placement

Reads with no variants are still scored wrong about 3% of the time on every index. Moving the tolerance from 10 to 100 does not change this.

**var_0: pairs "aligned concordantly >1 times" vs reads scored wrong**

| Index | Pairs with >1 placement | Half of that (computed) | Reads scored wrong (100 − correct%) |
|---|---|---|---|
| linear | 5,648 (5.65%) | 2.83% | 2.92% |
| half | 5,842 (5.84%) | 2.92% | 3.01% |
| two-thirds | 5,879 (5.88%) | 2.94% | 3.04% |
| full | 5,972 (5.97%) | 2.99% | 3.09% |

**Pairs with >1 placement, all runs**

| Read set | linear | half | two-thirds | full |
|---|---|---|---|---|
| var_0 | 5,648 | 5,842 | 5,879 | 5,972 |
| var_50 | 5,842 | 5,907 | 5,876 | 5,839 |
| var_80 | 5,907 | 5,900 | 5,857 | 5,757 |
| var_100 | 5,820 | 5,817 | 5,754 | 5,648 |

What the tables show:
- In var_0, the share of reads scored wrong is close to half the share of pairs with more than one placement, on all four indexes.
- In var_0, pairs with more than one placement increase as variants are added to the index (+324 from linear to full).
- In var_80 and var_100 the direction is reversed: the full graph has fewer such pairs than linear.

## 8. Index cost

From one run of each build (`hisat2-build -p 4`), as recorded in `create_indexes.log`. An earlier run gave 0.23, 1.78, 1.88, 1.86 s and 103, 232, 262, 250 MB for the same four indexes.

| Index | Build time (s) | Peak memory (MB) | Graph nodes | Total size, all 8 files (bytes) |
|---|---|---|---|---|
| linear | 0.23 | 103 | 900,001 | 5,585,431 |
| half | 1.81 | 232 | 927,811 | 6,208,940 |
| two-thirds | 1.87 | 259 | 936,430 | 6,250,188 |
| full | 1.87 | 244 | 954,773 | 6,333,867 |

- Any graph build took about 8 times longer and 2.3–2.5 times the memory of the linear build **(computed)**.
- The three graph builds are within 0.1 s of each other; memory is not in order of variant count.
- The graph indexes are 11.2%, 11.9% and 13.4% larger than linear in total **(computed)**. 4,194,308 bytes of each `.1` file is a lookup table (`ftabSz`) that is the same in all four.
- Extra nodes per variant over linear: 15.6–15.9 **(computed)**.
- `.8.ht2` file sizes: 4K, 20K, 28K, 40K (linear, half, two-thirds, full).

## 9. Not measured

- Alignment time and memory per index.
- Run-to-run variation: one simulation and one build per setting.
- Whether the individual reads scored wrong are the same reads that have more than one placement (section 7 compares totals only).
- Which genome build the example reference comes from.
- Reads carrying variants the index does not contain at all, other than through the half and two-thirds subsets of the same file.

## 10. Explanations not tested

These fit the numbers but were not checked directly.

- **Baseline error:** read pairs that fit two places get assigned to the wrong one about half the time (section 7).
- **Graph cost on variant-free reads:** variant paths let a few more reads fit a second place (section 7, var_0 row).
- **About 5% clipping of SNP reads on linear:** with HISAT2's default penalties (mismatch 6, soft-clip up to 2 per base), a variant within about two bases of a read end is cheaper to clip than to mismatch.
- **Tolerance-0 gap on indel reads:** an indel near the start of a read that the index does not know shifts the reported start by a few bases.
- **Variant load is higher than a real sample's:** 17–31% of reads carry a variant here.

## Chart candidates

- SNP-read correct% and clipped% against share of variants known by the index (0, 50, 66.7, 100%), one line per read set.
- Overall correct% against share of reads carrying a variant (0, 17.0, 25.7, 31.2%), one line per index.
- Pairs with no concordant alignment, as a grid of index by read set.
