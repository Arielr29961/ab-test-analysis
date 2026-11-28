# Did the ads work? An end-to-end A/B test analysis

**TL;DR.** The ad raised conversion from **1.79% to 2.55%**: +0.77 pp (95% CI +0.59 to +0.94), a **+43% relative lift** (95% CI +30% to +58%), p ≈ 2e-13. That is about **4,300 extra purchases** (3,300–5,300), roughly 30% of the ad group's purchases. The result survives a bootstrap, a permutation test and stratification by day and hour. **Recommendation: keep the ad running, provided the cost per exposed user is below 0.59% × margin per purchase** (the conservative break-even).

![Conversion by group](figures/conversion_by_group.png)

## The question
A marketing team showed an ad to most users (treatment, `ad`) and a public service announcement in the same slot to a small control group (`psa`). **Did the ad increase the purchase rate, how much of the purchases can be attributed to it, and should the campaign continue?**

I built this project to practise the full workflow of experiment analysis: validity checks *before* looking at the result, a pre-defined primary metric, honest uncertainty, robustness checks, careful segmentation, and a written recommendation with its limits.

## Data
[Marketing A/B Testing](https://www.kaggle.com/datasets/faviovaz/marketing-ab-testing) (Kaggle, CC0): 588,101 users. The columns are the group, conversion, the number of ads seen, and the day and hour of peak exposure. The raw CSV is not committed; see [data/README.md](data/README.md).

## Approach and findings
The full analysis is in [notebooks/ab_test_analysis.ipynb](notebooks/ab_test_analysis.ipynb).

### 1. Validity checks
- **Clean data:** no missing values, no duplicate users, no user in both groups.
- **Sample ratio:** exactly 96.00% / 4.00%. The planned split is not documented, so the SRM test is partly circular, and the fit is "too perfect" (~0.3% chance under per-user randomization). The groups were probably fixed at 96/4 when the data was prepared.
- **User IDs come in blocks per group** (PSA 900000–923523, ad from 1,000,000), so the IDs cannot be used to check assignment.
- **Exposure variables are post-treatment.** Total ads seen is almost identical between the groups. Peak-exposure day and hour differ slightly (Cramér's V ≈ 0.02), a small timing imbalance controlled for in step 4.
- With 588K users, tiny differences are "significant", so effect sizes are reported next to p-values.

![Balance checks](figures/balance_checks.png)

### 2. Primary metric
- Metric (conversion), hypotheses (two-sided) and α = 0.05 were fixed before looking at the result.
- Two-proportion z-test; Newcombe CI for the difference; log-ratio CI for the relative lift.
- **Design sensitivity (MDE at 80% power):** 0.26 pp (+14%) with the 96/4 split, versus 0.10 pp (+5.5%) if the same traffic had been split 50/50. The observed effect is about 3x the MDE. The 96/4 design protected revenue but cost a lot of precision.
- Post-hoc "observed power" is deliberately not reported. It only restates the p-value.

### 3. Robustness of the statistics
- **Bootstrap (10,000 resamples):** 95% CI +0.60 to +0.94 pp (formula: +0.59 to +0.94); lift +31% to +58% (formula: +30% to +58%).
- **Permutation test (10,000 label shuffles):** the largest shuffled difference was 0.39 pp versus the observed 0.77 pp, so p < 0.0001.
- **Implementation:** for a yes/no outcome, resampling users is equivalent to binomial draws (bootstrap) and hypergeometric draws (permutation). This gives exact simulations in milliseconds instead of billions of row draws.

![Bootstrap and permutation](figures/bootstrap_permutation.png)

### 4. Segments
- **Timing imbalance controlled.** A Mantel–Haenszel stratified difference gives +0.76 pp by day (95% CI 0.59–0.94) and +0.77 pp by hour, versus +0.77 pp unadjusted.
- **The effect is positive on every day but varies.** It ranges from +1.6 pp (Tuesday) to +0.14 pp (Thursday). Cochran's Q = 24.9, p < 0.001. "Day" is the day of peak exposure, so this is a hypothesis for scheduling, not a proven rule.
- **Exposure slices are descriptive only.** `total_ads` is post-treatment: conversion rises with impressions in both groups (engagement). The ad/PSA gap appears only at 31+ impressions. That suggests a frequency effect, but only a randomized frequency-cap test could confirm it.
- **Multiple comparisons.** 12 segment tests were corrected with Holm: 7 were significant before and after. Non-significant slices are not evidence of "no effect".

![Effect by day](figures/effect_by_day.png)
![Conversion by exposure](figures/conversion_by_ads_bucket.png)

## Decision memo
**Recommendation: ship, meaning keep the ad running, subject to a cost check.** The ad causes more purchases, and the effect is large, precise in absolute terms, and robust.

**Break-even.** The data has no cost or revenue. The campaign pays off when *cost per exposed user < incremental conversion × margin per purchase*. Using the conservative CI lower bound (0.59 pp): with a margin of 100 per purchase, the ad is worth up to about 0.59 per exposed user.

**Limitations**
1. Ad vs PSA, not ad vs nothing: the PSA control isolates the ad's *content*.
2. One metric only: no revenue, no guardrails (complaints, unsubscribes), and no time dimension (novelty effect).
3. Data provenance: the exact 96/4 split and block-wise IDs suggest a prepared dataset, so randomization could not be verified directly.
4. With 4% in control (420 purchases), the relative lift is only known to within ±14 points.
5. Segment patterns come from post-treatment exposure variables, so they are hypotheses.

**Next experiments**
1. **Frequency cap:** randomize the maximum impressions per user (e.g., 10 / 30 / unlimited) to test whether the ad needs repeated exposure, and find the cheapest effective frequency.
2. **Day-parting:** randomize the days the ad runs, to test the day-of-week differences.
3. **Permanent holdout:** keep a small always-on control group (5–10%) to keep measuring incremental value. Size it with the MDE trade-off above.
4. **Revenue and guardrail metrics** in the next test, so the decision is made on profit, not conversion alone.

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
