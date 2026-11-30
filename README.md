# An end-to-end marketing A/B test analysis

A personal learning project. I wanted to practise analysing an A/B test from start to finish on a public dataset: checking the data, testing the difference, double-checking the result, looking at segments carefully, and writing a short recommendation.

## Summary
Users who saw the ad bought more often than users who saw a public service announcement (PSA) in the same slot: **2.55% vs 1.79%**. That is a difference of about **0.77 percentage points**, roughly **+43% in relative terms**. The difference is very unlikely to be due to chance. It also held up when I re-checked it with simulation and within each day of the week.

**Recommendation:** keep the ad running, as long as showing it costs less than the extra purchases it brings in. The dataset has no cost or revenue data, so this last check has to be done with real business numbers.

![Conversion by group](figures/conversion_by_group.png)

## Data
[Marketing A/B Testing](https://www.kaggle.com/datasets/faviovaz/marketing-ab-testing) on Kaggle (CC0): 588,101 users. About 96% saw the ad and 4% saw the PSA. The columns are the group, whether the user converted, the number of ads seen, and the day and hour when the user saw the most ads. The CSV is not committed; see [data/README.md](data/README.md).

## What I did
The full analysis, with explanations, is in [notebooks/ab_test_analysis.ipynb](notebooks/ab_test_analysis.ipynb).

1. **Checked the data first:** missing values, duplicate users, users in both groups, the group sizes, and whether the groups look similar.
2. **Tested the main question:** compared conversion between the groups with a two-proportion z-test, and reported confidence intervals, not only a p-value.
3. **Checked how sensitive the test was:** estimated the smallest effect this design could reliably detect.
4. **Double-checked with simulation:** a bootstrap and a permutation test gave the same answer as the formulas.
5. **Looked at segments, carefully:** by day of week and by number of ads seen.
6. **Wrote a short recommendation**, with its limitations.

## Results
| | PSA (control) | Ad |
|---|---|---|
| Users | 23,524 | 564,577 |
| Conversion | 1.79% | 2.55% |

- Difference: +0.77 pp (95% CI +0.59 to +0.94).
- Relative lift: +43% (95% CI +30% to +58%). The range is wide because the control group is small.
- About 4,300 purchases in the ad group would probably not have happened without the ad.

![Effect by day](figures/effect_by_day.png)

## Things I learned along the way
- **Check the data before the result.** The split is *exactly* 96.00% / 4.00%, which is unusual for random assignment. This looks like a prepared teaching dataset rather than a raw log, so I treat the results with some caution.
- **A big sample makes everything "significant".** With 588K users, even tiny differences get small p-values, so I also looked at how big each difference is.
- **Be careful with variables measured during the test.** "Number of ads seen" depends on how active a user is, so buyers naturally see more ads. Splitting results by it is interesting to look at, but it does not show cause and effect.
- **Many slices mean more false alarms.** When comparing many segments, some look significant by chance, so I adjusted for that.

## Limitations and next steps
- The control saw a PSA, not "nothing", so this measures the ad's content against a neutral message.
- Only conversion is available: no revenue, costs or long-term effects.
- The day-of-week differences are hypotheses, not conclusions.
- Natural next experiments: limit how many times each user sees the ad (a frequency cap), test which days to run it, and keep a small permanent control group to keep measuring the ad's value.

## How to run
```bash
pip install -r requirements.txt
jupyter notebook notebooks/ab_test_analysis.ipynb
```
The loader (`src/load_data.py`) uses `data/marketing_AB.csv` if it is present. Otherwise it downloads the file with `kagglehub`.

**Stack:** Python, pandas, NumPy, SciPy, statsmodels, matplotlib, seaborn.

## Repository layout
```
data/        data source notes (CSV is git-ignored)
figures/     charts used in this README
notebooks/   the analysis notebook
src/         data loading
```
