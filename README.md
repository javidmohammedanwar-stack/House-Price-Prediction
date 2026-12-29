# House Price Prediction — historical unit-price regression

An original AI-assisted educational Python benchmark for Mohammed Anwar Javid Kaleemi's portfolio, independently implemented using the UCI Real Estate Valuation dataset, not the DataMites Ames coursework.

## Problem and scope

Estimate historical residential price **per unit area** from property age, transit proximity, local convenience-store count and geographic coordinates. The target is in **10,000 New Taiwan dollars per ping** (approximately 3.3 square metres), not total house price. The dataset covers Sindian District, New Taipei City, Taiwan, during 2012–2013. It is not a current pricing system or professional valuation. 

## Dataset and license

Yeh, I. (2018). *Real Estate Valuation* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5J30W. [Official dataset](https://archive.ics.uci.edu/dataset/477/real+estate+valuation+data+set) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

The exact original workbook contains 414 observations, six upstream input attributes, a record ID and a target. No raw records, precise coordinates, original training materials or trained model files are distributed in this repository. The local downloader verifies archive and workbook SHA-256.

## Architecture and toolkit

Python, pandas, NumPy and scikit-learn.

```text
Official workbook → checksum + schema checks → chronological splits
   → median / Ridge / forest / boosting → validation selection
   → final temporal holdout → aggregate errors
```

## Run locally

Tested in the existing Python 3.12.16 environment with pinned scientific dependencies. The historical real-data run passed all eight local tests. The public [GitHub Actions run](https://github.com/javidmohammedanwar-stack/House-Price-Prediction/actions/runs/52454233657/job/162267437042) passed seven tests and skipped the real-data integrity test; it does not independently reproduce the data-dependent results.

```bash
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m src.fetch_data
python -m unittest discover -s tests -v
python -m src.regression
```

If network fetching fails, download the official ZIP from UCI and run `python -m src.fetch_data --archive /path/to/real-estate.zip`. See [data provenance](data/README.md). No external data required for general unit tests.

## Evaluation protocol

Split by transaction month, keeping every month in one partition. Use the earliest 8 of 12 months (257 rows) for training, next 2 (87 rows) for validation, final 2 (70 rows) for testing. Compare the median baseline, Ridge, Random Forest and histogram gradient boosting. Select the nontrivial model with lowest validation MAE, refit on the first ten months, then evaluate the final two. No random split or test-driven hyperparameter search. The ID, transaction date and target are not input features; date is used only for temporal partitioning.

## Verified results

Random Forest achieved validation MAE 5.6003 and was selected. Values below are in target units except R².

| Final chronological holdout | Random Forest | Median baseline |
|---|---:|---:|
| MAE (lower is better) | 5.8098 | 12.0857 |
| RMSE (lower is better) | 8.3079 | 14.3798 |
| R² | 0.6661 | -0.0003 |
| Mean signed error | -4.2611 | 0.2429 |

MAE reduction versus baseline: **51.93%**. R² is not classification accuracy. The negative mean signed error indicates the model tends to underpredict on this holdout.

38/70 test records share exact coordinates with development records. MAE was 4.5298 for these records versus 7.3299 for the 32 records without exact repetitions. This post-hoc diagnostic was not used for model selection. The test is temporal, not a geographically independent validation. Do not extrapolate to other cities, time periods, or real property purchase decisions.

![MAE comparison: median baseline 12.0857; Random Forest 5.8098. Lower is better.](benchmark.png)

## Business and learning insights

A baseline comparison makes error reduction interpretable. The underprediction and coordinate overlap show why chronological testing alone is insufficient to establish generalization to new locations. This is a historical learning exercise, not a valuation service.

Next steps: spatially separated validation, more recent appropriately licensed data, uncertainty reporting and segment-level error analysis.

See [methodology](docs/METHODOLOGY.md), [aggregate results](results/metrics.json) and [test evidence](docs/TEST_EVIDENCE.md).

**Code license:** MIT (see [LICENSE](LICENSE)). The original dataset remains CC BY 4.0.
