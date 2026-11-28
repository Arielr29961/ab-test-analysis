# Did the ads work? An end-to-end A/B test analysis

> **Status: work in progress.** Steps 1–4 (validity checks, main test, robustness, segments) are done. The decision memo comes next.

## Result so far
**The ad increased conversion from 1.79% to 2.55%: +0.77 pp (95% CI +0.59 to +0.94), a +43% relative lift (95% CI +30% to +58%), p ≈ 2e-13.** About 4,300 purchases (95% CI 3,300–5,300), roughly 30% of the ad group's purchases, are attributable to the ad. A bootstrap and a permutation test confirm the intervals and the p-value. Stratifying by day or hour, which controls a small timing imbalance, leaves the effect unchanged (+0.76 to +0.77 pp).

![Conversion by group](figures/conversion_by_group.png)

## The question
A marketing team showed an ad to most users (treatment, `ad`) and a public service announcement in the same slot to a small control group (`psa`). **Did the ad increase the purchase rate, and by how much?**

I built this project to practise the full workflow of experiment analysis: validity checks before looking at the result, a clear primary metric, uncertainty, and a written recommendation with its limits.

## Data
[Marketing A/B Testing](https://www.kaggle.com/datasets/faviovaz/marketing-ab-testing) (Kaggle, CC0): 588,101 users. The columns are the group, conversion, the number of ads seen, and the day and hour of peak exposure. The raw CSV is not committed; see [data/README.md](data/README.md).

## Findings so far (step 1: validity checks)
- **Clean data:** no missing values, no duplicate users, no user in both groups.
- **Sample ratio:** exactly 96.00% / 4.00%. The planned split is not documented, so the SRM test is partly circular, and the fit is "too perfect" (~0.3% chance under per-user randomization). The groups were probably fixed at 96/4 when the data was prepared.
- **User IDs come in blocks per group** (PSA 900000–923523, ad from 1,000,000), so the IDs cannot be used to check assignment.
- **Exposure variables are post-treatment.** Total ads seen is almost identical between the groups. Peak-exposure day and hour differ slightly (Cramér's V ≈ 0.02). That is a small timing imbalance to control for later.
- With 588K users, tiny differences are "significant", so effect sizes are reported next to p-values.

![Balance checks](figures/balance_checks.png)

## Step 2: primary metric
- Metric, hypotheses (two-sided) and α = 0.05 were fixed before looking at the result.
- Two-proportion z-test; Newcombe CI for the difference; log-ratio CI for the relative lift.
- **Design sensitivity (MDE at 80% power):** 0.26 pp (+14%) with the 96/4 split, versus 0.10 pp (+5.5%) if the same traffic had been split 50/50. The observed effect is about 3x the MDE. The 96/4 design protected revenue but cost a lot of precision.
- Post-hoc "observed power" is deliberately not reported. It only restates the p-value.

## Step 3: robustness of the statistics
- **Bootstrap (10,000 resamples):** 95% CI +0.60 to +0.94 pp (formula: +0.59 to +0.94); lift +31% to +58% (formula: +30% to +58%).
- **Permutation test (10,000 label shuffles):** the largest shuffled difference was 0.39 pp versus the observed 0.77 pp, so p < 0.0001.
- **Implementation:** for a yes/no outcome, resampling users is equivalent to binomial draws (bootstrap) and hypergeometric draws (permutation). This gives exact simulations in milliseconds instead of billions of row draws.

![Bootstrap and permutation](figures/bootstrap_permutation.png)

## Step 4: segments
- **Timing imbalance controlled.** A Mantel–Haenszel stratified difference gives +0.76 pp by day (95% CI 0.59–0.94) and +0.77 pp by hour, versus +0.77 pp unadjusted.
- **The effect is positive on every day but varies.** It ranges from +1.6 pp (Tuesday) to +0.14 pp (Thursday). Cochran's Q = 24.9, p < 0.001. "Day" is the day of peak exposure, so this is a hypothesis for scheduling, not a proven rule.
- **Exposure slices are descriptive only.** `total_ads` is post-treatment: conversion rises with impressions in both groups (engagement). The ad/PSA gap appears only at 31+ impressions. That suggests a frequency effect, but only a randomized frequency-cap test could confirm it.
- **Multiple comparisons.** 12 segment tests were corrected with Holm: 7 were significant before and after. Non-significant slices are not evidence of "no effect".

![Effect by day](figures/effect_by_day.png)
![Conversion by exposure](figures/conversion_by_ads_bucket.png)

## Plan
1. Data quality and validity checks ✅
2. Primary metric (conversion): hypothesis test, confidence interval, power / MDE ✅
3. Robustness: bootstrap and permutation test ✅
4. Segments: day/hour stratification, heterogeneity, descriptive exposure cuts, multiple comparisons ✅
5. Decision memo: ship / no-ship, expected impact, limitations

## How to run
```bash
pip install -r requirements.txt
jupyter notebook notebooks/ab_test_analysis.ipynb
```
The loader (`src/load_data.py`) uses `data/marketing_AB.csv` if it is present. Otherwise it downloads the file with `kagglehub`.

## Repository layout
```
data/        data source notes (CSV is git-ignored)
figures/     charts used in this README
notebooks/   the analysis notebook
src/         data loading
```
