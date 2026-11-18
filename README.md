# Reproducing data in "Fire Control System Operation Status Assessment Based on Information Fusion: Case Study" with a random number generator

**Summary**

- 127 cells of Table 7 ("Raw voltages measured in various states of the fire control system") equal the output of MATLAB's default random-number stream (Mersenne Twister, seed 5489), in nine of its thirteen voltage columns (c2, c3, c4, c6, c7, c10, c11, c12, c13), rows x4 to x20.
- Each column is a uniform draw between two fixed limits, cut off (not rounded) at two decimals. Within a column the cells follow consecutive draws, some columns in ascending and some in descending order. The draws come from positions 1,200 to 1,459 of the stream.
- The paper says the values are "measured by connecting the upper computer with the power module through the test cable". It does not say that any values were simulated.
- For c4 and c10 to c13 the limits of the draws are the limits of the middle band in the paper's discretisation table (Table 8), for example 23.4 to 28.6 V for c10 to c13.
- Two cells inside the reproduced runs differ from their draw (x19 in c11, x12 in c12), and 28 of the 260 cells of Table 9 cannot be recomputed from Tables 7 and 8.

## Paper

Li Y., Wang A., Yi X. "Fire Control System Operation Status Assessment Based on Information Fusion: Case Study." *Sensors* 2019, 19(10), 2222.
[doi:10.3390/s19102222](https://doi.org/10.3390/s19102222) · [Europe PMC](https://europepmc.org/article/PMC/PMC6567326).
A footnote says the article extends a conference paper by Li and Wang (PHM 2018, Chongqing, 26-28 October 2018).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Table

Table 7 has 20 samples (x1 to x20), 13 voltage columns (c1 to c13) and a state code D from 1 to 5. Its caption reads "Raw voltages measured in various states of the fire control system." In Section 5.2.1 (Modeling) the paper says: "The original data is shown in Table 7. The raw voltages data is measured by connecting the upper computer with the power module through the test cable." The article has no data availability statement.

## Finding

The following lines, run in a fresh MATLAB session, give the printed value of every claimed cell (`replay.m` has the full list of columns):

```matlab
rng('default')                          % Mersenne Twister, seed 5489
u = rand(1500,1);
c11 = fix(100*(23.4 + 5.2*u(1321:1337)))/100;   % x4..x20 of column c11
c10 = fix(100*(23.4 + 5.2*u(1358:-1:1346)))/100; % x6..x18 of c10, draws taken backwards
c2  = fix(100*(-17.5 + 4.0*u(1201:1208)))/100;   % x4..x11 of c2 (negative values: cut toward zero)
```

- **Ranges.** c2 and c4 are drawn between −17.5 and −13.5; c3 between −7.8 and −7.5; c6 and c7 between 20.4 and 23.6; c10, c11, c12 and c13 between 23.4 and 28.6. The printed value is the draw cut off at the second decimal, toward zero. That rule matches all 127 cells; rounding would match 64 and flooring 87 (`checks.py`, item 1).
- **Segments.** A segment is a run of consecutive rows reading consecutive draws; the 17 segments are listed below. Some columns read the stream backwards (c4, c7, c10). In c2, c6 and c12 a few rows replay the draws of rows two or three above them (item 3 below).
- **Order.** The columns follow each other in stream order (c2, c3, c4, c13, c12, c11, c10, c6, c7), with no derived columns. The program that produced them is unknown. Rows x1 to x3 are not reproduced.

| column | limits | segments (rows : first draw, step) | cells |
|---|---|---|---|
| c2 | −17.5, −13.5 | x4-x11 : 1200 (+1); x12-x20 : 1206 (+1) | 17 |
| c3 | −7.8, −7.5 | x4-x9 : 1226 (+1); x10-x14 : 1225 (−1) | 11 |
| c4 | −17.5, −13.5 | x4-x9 : 1247 (−1); x11-x13 : 1238 (−1); x15-x17 : 1234 (−1) | 12 |
| c6 | 20.4, 23.6 | x7-x10 : 1423 (+1); x11-x20 : 1425 (+1) | 14 |
| c7 | 20.4, 23.6 | x4-x12 : 1459 (−1); x14-x17 : 1449 (−1) | 13 |
| c10 | 23.4, 28.6 | x6-x18 : 1357 (−1) | 13 |
| c11 | 23.4, 28.6 | x4-x20 : 1320 (+1), except x19 | 16 |
| c12 | 23.4, 28.6 | x4-x10 : 1300 (+1); x11-x19 : 1304 (+1), except x12 | 15 |
| c13 | 23.4, 28.6 | x4-x12 : 1280 (+1); x13-x19 : 1293 (+1) | 16 |

Stream positions are counted from 0 (the first draw is position 0). The screen's own finding was c11 x4-x18 (positions 1,320-1,334); everything else comes from our extension.

```
python replay.py
127 of 127 claimed cells reproduced (2 cells inside the segments listed above do not match).
```

### Published vs generated values

Table 7 rows x1, x4, x5, x11-x13, x19 and x20 with the paper's column names; `compare.csv` has all 20 rows, the exact draws and the stream positions. "pub." is the printed value, "gen." is the draw cut off at two decimals; A dash means the cell is not claimed. Italics mark the two cells inside a segment that differ from their draw (c11 x19: draw 25.4281; c12 x12: draw 27.3351). Columns c1, c5, c8, c9 and D are left out.

<table>
  <thead>
    <tr><th rowspan="2">U</th><th colspan="2">c2</th><th colspan="2">c3</th><th colspan="2">c4</th><th colspan="2">c6</th><th colspan="2">c7</th><th colspan="2">c10</th><th colspan="2">c11</th><th colspan="2">c12</th><th colspan="2">c13</th></tr>
    <tr><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th></tr>
  </thead>
  <tbody>
    <tr><td>x1</td><td align="right">−16.95</td><td align="right">–</td><td align="right">−7.8</td><td align="right">–</td><td align="right">−14.92</td><td align="right">–</td><td align="right">21.43</td><td align="right">–</td><td align="right">21.53</td><td align="right">–</td><td align="right">24.32</td><td align="right">–</td><td align="right">24.32</td><td align="right">–</td><td align="right">24.32</td><td align="right">–</td><td align="right">24.28</td><td align="right">–</td></tr>
    <tr><td>x4</td><td align="right">−15.48</td><td align="right">−15.48</td><td align="right">−7.69</td><td align="right">−7.69</td><td align="right">−17.21</td><td align="right">−17.21</td><td align="right">21.55</td><td align="right">–</td><td align="right">22.05</td><td align="right">22.05</td><td align="right">25.47</td><td align="right">–</td><td align="right">25.74</td><td align="right">25.74</td><td align="right">25.51</td><td align="right">25.51</td><td align="right">28.30</td><td align="right">28.30</td></tr>
    <tr><td>x5</td><td align="right">−15.54</td><td align="right">−15.54</td><td align="right">−7.76</td><td align="right">−7.76</td><td align="right">−15.17</td><td align="right">−15.17</td><td align="right">21.85</td><td align="right">–</td><td align="right">20.74</td><td align="right">20.74</td><td align="right">25.46</td><td align="right">–</td><td align="right">24.46</td><td align="right">24.46</td><td align="right">26.86</td><td align="right">26.86</td><td align="right">26.25</td><td align="right">26.25</td></tr>
    <tr><td>x11</td><td align="right">−13.60</td><td align="right">−13.60</td><td align="right">−7.70</td><td align="right">−7.70</td><td align="right">−13.92</td><td align="right">−13.92</td><td align="right">21.77</td><td align="right">21.77</td><td align="right">23.06</td><td align="right">23.06</td><td align="right">25.08</td><td align="right">25.08</td><td align="right">26.85</td><td align="right">26.85</td><td align="right">25.91</td><td align="right">25.91</td><td align="right">26.11</td><td align="right">26.11</td></tr>
    <tr><td>x12</td><td align="right">−17.33</td><td align="right">−17.33</td><td align="right">−7.72</td><td align="right">−7.72</td><td align="right">−14.75</td><td align="right">−14.75</td><td align="right">22.62</td><td align="right">22.62</td><td align="right">21.79</td><td align="right">21.79</td><td align="right">27.63</td><td align="right">27.63</td><td align="right">24.03</td><td align="right">24.03</td><td align="right">27.35</td><td align="right"><i>27.33</i></td><td align="right">25.33</td><td align="right">25.33</td></tr>
    <tr><td>x13</td><td align="right">−13.60</td><td align="right">−13.60</td><td align="right">−7.71</td><td align="right">−7.71</td><td align="right">−15.32</td><td align="right">−15.32</td><td align="right">23.42</td><td align="right">23.42</td><td align="right">23.46</td><td align="right">–</td><td align="right">24.00</td><td align="right">24.00</td><td align="right">25.51</td><td align="right">25.51</td><td align="right">25.56</td><td align="right">25.56</td><td align="right">26.48</td><td align="right">26.48</td></tr>
    <tr><td>x19</td><td align="right">−15.01</td><td align="right">−15.01</td><td align="right">−73.7</td><td align="right">–</td><td align="right">−14.33</td><td align="right">–</td><td align="right">21.87</td><td align="right">21.87</td><td align="right">22.54</td><td align="right">–</td><td align="right">27.11</td><td align="right">–</td><td align="right">25.52</td><td align="right"><i>25.42</i></td><td align="right">24.68</td><td align="right">24.68</td><td align="right">23.77</td><td align="right">23.77</td></tr>
    <tr><td>x20</td><td align="right">−14.25</td><td align="right">−14.25</td><td align="right">−7.67</td><td align="right">–</td><td align="right">−13.90</td><td align="right">–</td><td align="right">20.56</td><td align="right">20.56</td><td align="right">21.09</td><td align="right">–</td><td align="right">25.77</td><td align="right">–</td><td align="right">25.98</td><td align="right">25.98</td><td align="right">24.47</td><td align="right">–</td><td align="right">27.71</td><td align="right">–</td></tr>
  </tbody>
</table>
## Supporting observations (`python checks.py`)

1. **Printing rule.** All 127 cells equal the draw cut toward zero; 64 equal the rounded draw, 87 the floored draw. All 40 negative cells equal the cut-off draw and none the floored one.
2. **The limits are the Table 8 limits.** Table 8 gives the middle band as "23.4 to 28.6" for c5 to c13 and "−17.5 to −13.5" for c3 and c4. The draws of c10 to c13 span exactly 23.4 to 28.6, and those of c4 and c2 span −17.5 to −13.5. Those of c6 and c7 (20.4 to 23.6) and c3 (−7.8 to −7.5) do not use the Table 8 band.
3. **Repeated draws.** Rows x10-x11 and x12-x13 of c2 print the same two values, as do rows x9-x10 and x11-x12 of c6, and rows x8/x10 and x11/x13 of c12.
4. **Cells near a segment.** 14 of the 26 unclaimed cells in x4-x20 equal some draw within three positions of their column's segments; about 4.4 would be expected by chance. They are not claimed.
5. **Chance of the segments.** A segment of n cells has probability about (100 × range)^−n for a fixed start: 10^−43.5 for c11, 10^−35.3 for c10, 10^−7.8 for each 3-cell segment of c4. Searching 1,500 start positions costs about 3.2 orders of magnitude.
6. **Table 9 cannot be recomputed from Tables 7 and 8.** Applying the Table 8 limits to Table 7 gives 28 of 260 cells that differ from Table 9: all of c3 except x19 (Table 9 prints 0, Table 8 codes −7.7 V as 2), and nine cells of c5, c6, c7 and c8.
7. **Quoted approximation qualities.** From Table 9, γ(c5) = 0 and γ(c8) = 1/20, against 1/10 and 3/20 in Section 5.2.2; γ(c1), γ(c4) and γ(c6) agree. The equivalence classes h1, h2 and h4 do match Table 9.
8. **Other irregular cells.** x19 in c3 prints −73.7; every other c3 value lies between −7.8 and −7.5.

## Not explained

- **Rows x1-x3** of every column, and **columns c1, c5, c8, c9**: no generator in the screen's index reproduces them; a 7-row correlation scan over 20,000 draws of the same stream finds nothing for c1, c8, c9 and one chance-level window for c5 (item 9 of `checks.py`, and `screen/`).
- **c11 x19** (25.52, draw 25.4281) and **c12 x12** (27.35, draw 27.3351) sit inside runs but differ from the draw by 0.09 and 0.015.
- **Cells outside any run** in x4-x20 of the nine columns (26 cells; item 4 of the checks lists the 14 that equal a nearby draw).
- **Stream gaps.** Within 1,200-1,459, draws 1,215-1,220, 1,248-1,279, 1,289-1,292, 1,313-1,319, 1,337-1,344, 1,358-1,422 and 1,435-1,445 belong to no claimed cell.
- **The generating program.** Which procedure drew the columns in this interleaved, partly backwards, partly repeated order is unknown. Possible explanations include a script that filled several arrays and later hand edits of the table; this repository cannot tell.

## Open checks

- The earlier conference paper (PHM 2018, Li and Wang) was not available as open access; its Table 7 equivalent has not been compared.
- Tables 11 to 13 (basic probability allocation and Dempster-Shafer fusion) were not recomputed.

## Technical notes

- `np.random.RandomState(5489).random_sample()` and MATLAB's `rand` after `rng('default')` return the same doubles, so `replay.py` and `replay.m` use the same positions (0-based in `replay.py`, `u(p+1)` in MATLAB).

## Status

- Found with `rngdetect` version 0.1.0 (Europe PMC table screen, 2026-11-08).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- The repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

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
| F1B1 | Table 7, column 'c11' | `np.random.seed(5489)`, then `23.4 + 5.2 * np.random.random_sample(1335)` | `rng('default')`, then `23.4 + 5.2 * rand(1335, 1)` | 1320–1334 | 15 of 15 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **MATLAB.** `rng(seed); rand` gives the same stream as NumPy's `RandomState(seed).random_sample`;
  `rng('default')` is seed 5489. `replay.m` runs in MATLAB and in GNU Octave (Octave loads the
  MT19937 state file).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `table7_raw_voltages.csv` | Table 7 as published (transcribed from the article XML) |
| `table9_discretized.csv` | Table 9 as published, for `checks.py` |
| `replay.py` | regenerates the claimed cells with NumPy, writes `compare.csv` |
| `replay.m`, `mt19937_seed5489_state.txt` | the same in MATLAB or GNU Octave |
| `checks.py` | the supporting observations |
| `compare.csv` | published, exact generated value, difference and stream position per cell |
| `screen/` | Table 7 as a screening input and the `rngdetect screen` output for it (all 20 rows) |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.m` (MATLAB/Octave), and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
octave --no-gui --quiet replay.m
cd rngdetect_replay_kit && python replay.py && octave --no-gui --quiet replay.m
```

**Funding stated** (Funding). "This paper is supported by National Natural Science Foundation (71801196); China Postdoctoral Science Foundation (2018M631606)."
