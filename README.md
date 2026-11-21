# Reproducing data in "Development and Preliminary Validation of a Recombinant DP238L-Based Indirect ELISA for the Serological Detection of African Swine Fever Virus Antibodies" with a random number generator

**Summary**

- The heights of 507 of the 518 dots of Figure 4A (individual S/P values of 376 INgezim-negative and 142 INgezim-positive sera, page 12 of the article PDF) equal, to within 1e-5 S/P, the output of NumPy `np.random.seed(123); np.random.randn()`: negatives `0.11 + 0.05 z` (draws 0-375), positives `1.25 + 0.45 z` (draws 584-725), each held at a lower bound (0.01 and 0.35) when a draw falls below it. 496 dots equal the draw, 11 sit at the bound.
- The paper presents the dots as "individual S/P values" of "518 archived clinical swine serum samples". It does not say the values were simulated.
- The other 11 dots are not the recipe's value. Nine of them are exactly the five negative dots above the 0.30 cutoff and the four positive dots below it, i.e. the "nine discordant samples" of Table 3; the recipe alone gives none.
- Every statistic the paper prints for these sera (median, IQR, percentiles, skewness, kurtosis, AUC, Youden threshold, PPA/NPA, kappa) is recomputed from these dots (`checks.py`), so the dots are the data the paper analysed.

## Paper

Zhang Y, Xiao Y, Jiang Y, Wang Y, Chen J, Xiang Z, Kang C, Jin M. "Development and Preliminary Validation of a Recombinant DP238L-Based Indirect ELISA for the Serological Detection of African Swine Fever Virus Antibodies". *Veterinary Sciences* 2026; 13(10): 1095.
DOI: [10.3390/vetsci13101095](https://doi.org/10.3390/vetsci13101095) · Europe PMC: [PMC13709942](https://europepmc.org/article/PMC/PMC13709942)

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Dataset

Figure 4A is a violin/box plot with one semi-transparent dot per serum, S/P value on the y axis, grouped by "INgezim comparator status" (Negative, Positive). The dots are vector shapes in the article PDF; `extract_figure_points.py` reads them and converts their heights to S/P with the axis tick marks (the dashed cutoff line then reads 0.3000).

- Caption, Figure 4: "(A) Distribution of individual S/P values according to the INgezim-defined comparator status; the dashed horizontal line indicates the selected S/P cutoff of 0.30."
- Methods, 2.2: "A total of 518 archived clinical swine serum samples were collected for assay evaluation." and "yielding 376 comparator-negative and 142 comparator-positive samples." "These 518 sera were subsequently used to characterize the S/P distribution, generate the ROC curve, establish the operational cutoff, and evaluate method agreement."
- Results, 3.7: "The nine discordant samples comprised five DP238L-iELISA-positive/INgezim-negative and four DP238L-iELISA-negative/INgezim-positive sera; their individual S/P values and INgezim blocking percentages are provided in Table S2."
- Data availability: "The anonymized sample-level data supporting the clinical-panel analyses are provided as Supplementary Data S1." Supplementary Data S1 and Table S2 were not available in the PMC Open Access files (the bucket holds only the PDF, XML, text and figure images), so the dots could not be compared with them.
- The only randomness the paper mentions is "nonparametric bootstrap resampling (4000 iterations; random seed = 42)" for the AUC interval (Methods, 2.11), which does not concern the plotted values.

## Finding

```python
import numpy as np

np.random.seed(123)
z = np.random.randn(726)                                   # standard normals, in stream order
negative = np.maximum(0.11 + 0.05 * z[0:376], 0.01)        # 376 dots, one per draw, in drawing order
positive = np.maximum(1.25 + 0.45 * z[584:726], 0.35)      # 142 dots; draws 376-583 are not used
print(len(negative), len(positive))
```

- Dot *i* of a group, in the order the PDF draws the dots (the row order of the plotted data), is draw *i* of its block. Negative group: draws 0-375. Positive group: draws 584-725. Draws 376-583 do not correspond to any dot.
- The means and SDs were not tuned: a free fit of the 361 negative and 135 positive dots drawn above their bounds gives 0.11000 + 0.05000 z and 1.25000 + 0.45000 z (`checks.py`, item 6). The values are unrounded: rounding the draws to 4 decimals leaves 109 of 518 dots within tolerance.
- Lower bounds: 8 negative dots (draws below 0.01, from -0.0516 to 0.0087) are plotted at 0.01; 3 positive dots (draws 0.266 to 0.326) are plotted at 0.35.
- Not claimed (11 dots, `not_reproduced.csv`): see "Not explained".
- The paper does not state that the values were simulated.


`python replay.py` ends with:

```
507 of 507 plotted S/P values within 1e-05 of np.random.seed(123); randn() (496 as drawn, 11 at the bound); 11 dots not claimed
```

## Published vs generated values

`published` is read off the y axis of Figure 4A; `generated` is the recipe value (held at the bound where marked). First, second, third and last dot of each group, plus the first dot held at a bound (`compare.csv` has all 507).

<table>
<tr><th rowspan="2">group</th><th rowspan="2">dot</th><th rowspan="2">stream position</th><th colspan="3">S/P value</th></tr>
<tr><th>published</th><th>generated</th><th>diff</th></tr>
<tr><td>Negative</td><td>1</td><td>0</td><td>0.05572</td><td>0.05572</td><td>-3.70e-07</td></tr>
<tr><td>Negative</td><td>2</td><td>1</td><td>0.15987</td><td>0.15987</td><td>-2.72e-07</td></tr>
<tr><td>Negative</td><td>3</td><td>2</td><td>0.12415</td><td>0.12415</td><td>-2.49e-08</td></tr>
<tr><td>Negative</td><td>7 (held at bound)</td><td>6</td><td>0.01000</td><td>0.01000</td><td>-1.00e-07</td></tr>
<tr><td>Negative</td><td>376</td><td>375</td><td>0.14455</td><td>0.14454</td><td>6.24e-06</td></tr>
<tr><td>Positive</td><td>1</td><td>584</td><td>0.89356</td><td>0.89356</td><td>-1.22e-07</td></tr>
<tr><td>Positive</td><td>2</td><td>585</td><td>1.55356</td><td>1.55356</td><td>-7.41e-08</td></tr>
<tr><td>Positive</td><td>3</td><td>586</td><td>1.32189</td><td>1.32189</td><td>-4.13e-07</td></tr>
<tr><td>Positive</td><td>49 (held at bound)</td><td>632</td><td>0.35000</td><td>0.35000</td><td>-1.30e-06</td></tr>
<tr><td>Positive</td><td>142</td><td>725</td><td>2.08177</td><td>2.08177</td><td>1.42e-06</td></tr>
</table>

## Figure overlays

Red ring: a published dot the generator reproduces. Black `+`: the generated value, at the dot's own x position. Grey ring: a dot that is not reproduced (`python make_overlays.py`).

![Figure 4: 507 of 518 dots reproduced](overlays/figure_4_overlay.png)
Figure 4 of Zhang et al. 2026 (CC BY 4.0), with markers added.

![Figure 4A, Negative group: 369 of 376 dots reproduced](overlays/figure_4_zoom_negative.png)
Close-up of Figure 4A of Zhang et al. 2026 (CC BY 4.0), with markers added.

## Supporting observations (`python checks.py`)

1. **Reading the PDF.** 376 Negative and 142 Positive dots, matching the 376 and 142 sera of Methods 2.2. Largest tick residual of the axis calibration: 8e-06 S/P.
2. **The paper's statistics come from these dots.** For the 376 negatives: median 0.108, IQR 0.069, 95th/97.5th/99th percentiles 0.198/0.220/0.337, skewness 1.51, excess kurtosis 6.04, mean + 3 SD 0.290, all as printed in Results 3.4.
3. **ROC.** AUC 0.9989; maximum-Youden threshold 0.225 with sensitivity 99.3% and specificity 97.9%, as printed.
4. **Agreement at 0.30.** PPA 138/142, NPA 371/376, overall 509/518, kappa 0.956, as printed (Table 3, Results 3.7): 5 negative dots at or above 0.30 and 4 positive dots below it.
5. **What the recipe alone gives.** 0 of 376 negative values at or above 0.30 and 0 of 142 positive values below it. The 9 discordant dots are 9 of the 11 off-recipe dots; the other two are negative dots 146 and 197 at 0.1200 and 0.1500.
6. **Controls.** 369 of 376 negative dots (and 138 of 142 positive) are within tolerance at the recipe's start positions; the most at any of the other 5,623 (negative) or 5,857 (positive) start positions of the stream is 3 (2). Rounding the draws to 5, 4, 3, 2 decimals leaves 507, 109, 29, 13 of 518 dots within tolerance.
7. **Horizontal positions.** The x offsets within each strip are spread evenly over a width of 28.6 pt and do not correlate with 376 (142) consecutive draws of this stream at any start position (best |r| 0.19-0.35, about chance).

## Not explained

- **11 dots (7 negative, 4 positive).** Negative dots 97, 105, 225, 308, 349 (S/P 0.327-0.445) and positive dots 9, 16, 19, 132 (0.186-0.266) are the nine discordant sera; their recipe values would be 0.056-0.158 and 0.677-1.385. Negative dots 146 and 197 are at 0.1200 and 0.1500 where the recipe gives 0.0994 and 0.0965. No generator was found for these 11 values; with 7 and 4 values they are fewer than the 8 values `rngdetect` needs to screen a sequence, so no search was possible.
- **Draws 376-583.** 208 draws between the two blocks are not visible in the figure.
- **Horizontal jitter** of the dots (observation 7).
- **The other panels of Figure 4 and the other figures** were not matched by the screen (only this finding was reported) and were not examined further.
- **Why the dots are on a seeded stream.** A match does not say.

## Technical notes

- `np.random.randn` is the legacy NumPy generator (`RandomState`); the detector labels the stream `numpy_legacy:normal:even`, seed 123, and listed 17 blocks of consecutive dots, some overlapping (stream positions 308-347 occur inside 308-369). Each kit block lies within one of the two blocks above.
- Draw numbers are 0-based. Dot order is the PDF's drawing order within each fill colour.

## Open checks

- Supplementary Data S1 and Table S2 (individual S/P values of the nine discordant sera) would show whether those values and the other 507 appear in the authors' data.
- The authors' plotting script or figure source file would show how the dots were generated.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access PDF figure screen, 2026-11-21).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.

This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | https://pmc-oa-opendata.s3.amazonaws.com/PMC13709942.1/PMC13709942.1.pdf [page 12], y 'p12-fam0' | `np.random.seed(123)`, then `356.9943044101022 + -1.9221513179586787 * np.random.standard_normal(370)` | — | 308–369 | 0 of 60 |
| F1B2 | https://pmc-oa-opendata.s3.amazonaws.com/PMC13709942.1/PMC13709942.1.pdf [page 12], y 'p12-fam0' | `np.random.seed(123)`, then `356.99432299566564 + -1.9221444524134768 * np.random.standard_normal(307)` | — | 248–306 | 0 of 58 |
| F1B3 | https://pmc-oa-opendata.s3.amazonaws.com/PMC13709942.1/PMC13709942.1.pdf [page 12], y 'p12-fam0' | `np.random.seed(123)`, then `313.1696173481926 + -17.299289943353514 * np.random.standard_normal(715)` | — | 659–714 | 0 of 56 |
| F1B4 | https://pmc-oa-opendata.s3.amazonaws.com/PMC13709942.1/PMC13709942.1.pdf [page 12], y 'p12-fam0' | `np.random.seed(123)`, then `356.9943978831063 + -1.9221495712353431 * np.random.standard_normal(74)` | — | 32–73 | 0 of 41 |
| F1B5 | https://pmc-oa-opendata.s3.amazonaws.com/PMC13709942.1/PMC13709942.1.pdf [page 12], y 'p12-fam0' | `np.random.seed(123)`, then `356.99433386885505 + -1.92215147657214 * np.random.standard_normal(348)` | — | 308–347 | 0 of 39 |
| F1B6 | https://pmc-oa-opendata.s3.amazonaws.com/PMC13709942.1/PMC13709942.1.pdf [page 12], y 'p12-fam0' | `np.random.seed(123)`, then `356.9942937703824 + -1.9221474693208935 * np.random.standard_normal(185)` | — | 146–184 | 0 of 38 |
| F1B7 | https://pmc-oa-opendata.s3.amazonaws.com/PMC13709942.1/PMC13709942.1.pdf [page 12], y 'p12-fam0' | `np.random.seed(123)`, then `356.99446999918547 + -1.922145900148336 * np.random.standard_normal(31)` | — | 0–30 | 0 of 30 |
| F1B8 | https://pmc-oa-opendata.s3.amazonaws.com/PMC13709942.1/PMC13709942.1.pdf [page 12], y 'p12-fam0' | `np.random.seed(123)`, then `313.16962930722497 + -17.299294850737347 * np.random.standard_normal(632)` | — | 603–631 | 0 of 27 |
| F1B9 | https://pmc-oa-opendata.s3.amazonaws.com/PMC13709942.1/PMC13709942.1.pdf [page 12], y 'p12-fam0' | `np.random.seed(123)`, then `356.9943686536261 + -1.9221403172235458 * np.random.standard_normal(224)` | — | 197–223 | 0 of 27 |
| F1B10 | https://pmc-oa-opendata.s3.amazonaws.com/PMC13709942.1/PMC13709942.1.pdf [page 12], y 'p12-fam0' | `np.random.seed(123)`, then `356.9943503256762 + -1.9221397223948884 * np.random.standard_normal(145)` | — | 120–144 | 0 of 24 |
| F1B11 | https://pmc-oa-opendata.s3.amazonaws.com/PMC13709942.1/PMC13709942.1.pdf [page 12], y 'p12-fam0' | `np.random.seed(123)`, then `356.9943853750905 + -1.9221484800042217 * np.random.standard_normal(247)` | — | 225–246 | 0 of 21 |
| F1B12 | https://pmc-oa-opendata.s3.amazonaws.com/PMC13709942.1/PMC13709942.1.pdf [page 12], y 'p12-fam0' | `np.random.seed(123)`, then `356.9943267636411 + -1.9221426050392536 * np.random.standard_normal(96)` | — | 75–95 | 0 of 19 |
| F1B13 | https://pmc-oa-opendata.s3.amazonaws.com/PMC13709942.1/PMC13709942.1.pdf [page 12], y 'p12-fam0' | `np.random.seed(123)`, then `356.99428786930446 + -1.9221482059224524 * np.random.standard_normal(370)` | — | 349–369 | 0 of 20 |
| F1B14 | https://pmc-oa-opendata.s3.amazonaws.com/PMC13709942.1/PMC13709942.1.pdf [page 12], y 'p12-fam0' | `np.random.seed(123)`, then `313.16965025605333 + -17.299285044210105 * np.random.standard_normal(658)` | — | 638–657 | 0 of 19 |
| F1B15 | https://pmc-oa-opendata.s3.amazonaws.com/PMC13709942.1/PMC13709942.1.pdf [page 12], y 'p12-fam0' | `np.random.seed(123)`, then `356.9943687816282 + -1.9221434402930864 * np.random.standard_normal(119)` | — | 105–118 | 0 of 14 |
| F1B16 | https://pmc-oa-opendata.s3.amazonaws.com/PMC13709942.1/PMC13709942.1.pdf [page 12], y 'p12-fam0' | `np.random.seed(123)`, then `313.16963630459634 + -17.29928925833197 * np.random.standard_normal(599)` | — | 584–598 | 1 of 13 |
| F1B17 | https://pmc-oa-opendata.s3.amazonaws.com/PMC13709942.1/PMC13709942.1.pdf [page 12], y 'p12-fam0' | `np.random.seed(123)`, then `313.1695698915965 + -17.299285250505978 * np.random.standard_normal(726)` | — | 716–725 | 0 of 10 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this file |
| `Veterinary-Sciences-2026-PMC13709942-10.3390--vetsci13101095-dp238l-elisa-sp-dots.csv` | the 518 dots of Figure 4A: group, dot number, PDF x and y (pt), S/P value |
| `axes.csv` | y-axis tick marks used to convert points to S/P |
| `extract_figure_points.py` | reads the dots and ticks from `sources/10.3390--vetsci13101095.pdf` |
| `replay.py` | NumPy recipe; compares every claimed dot; writes `compare.csv` and `not_reproduced.csv` |
| `compare.csv` | published, generated (exact), diff for the 507 claimed dots |
| `not_reproduced.csv` | the 11 dots that are not the recipe's value |
| `checks.py` | recomputed statistics, controls, jitter check |
| `make_overlays.py`, `overlays/` | the figure overlays shown above |
| `requirements.txt` | `numpy`, `scipy`, `pymupdf`, `matplotlib` |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
# save the open-access article PDF as sources/10.3390--vetsci13101095.pdf (not redistributed here)
python extract_figure_points.py
python replay.py
python checks.py
python make_overlays.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding). "This research was supported by the National Key Research and Development Program of China (Grant No. 2025YFD1800700)."
