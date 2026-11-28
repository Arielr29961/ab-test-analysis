# Did the ads work? An end-to-end A/B test analysis

> **Status: work in progress.** Step 1 (data quality and validity checks) is done. The main test, robustness checks, segments and the decision memo come next.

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

## Plan
1. Data quality and validity checks ✅
2. Primary metric (conversion): hypothesis test, confidence interval, power / MDE
3. Robustness: bootstrap
4. Segments (incl. a day-stratified estimate) and why some cuts are only descriptive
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
