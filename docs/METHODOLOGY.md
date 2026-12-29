# Methodology and limitations

## Study design
The UCI Real Estate Valuation dataset contains 414 historical transaction observations from Sindian District, New Taipei City. The original target is price per ping in units of 10,000 TWD; the project does not estimate total home price because floor area is not provided. The workbook is unchanged. No missing cells or exact duplicate records after excluding the ID were found. All rows retained; outliers not removed based on outcomes. The record number is not a feature.

## Splits and leakage controls
The source workbook is not assumed to be ordered. Sort unique date values; keep months intact. First 8 distinct months: 257 rows; next 2 months: 87; last 2: 70. The split uses the original numeric transaction-date encoding; labels in metrics.json are source values, not a conversion to exact calendar dates. The transaction date is not used by the model; predictors are property age, distance from transit, local store count and latitude/longitude. Target and ID explicitly excluded. Fit pipelines only on the training partition during model selection. Ridge scaling is learned inside the pipeline. Fixed seeds and configurations were chosen before evaluating the holdout. Compare validation MAE for the nontrivial candidates, refit the chosen model and dummy median baseline on training plus validation, then evaluate the final block. No fitting on test records.

## Validation results
| Candidate | MAE |
|---|---:|
| Median baseline | 11.3621 |
| Ridge | 6.7166 |
| Random Forest | 5.6003 |
| Histogram gradient boosting | 5.8037 |

Random Forest selected using validation MAE. Final test MAE 5.8098, RMSE 8.3079, R² 0.6661, median absolute error 3.8936, average prediction minus actual -4.2611. Dummy baseline MAE 12.0857 and RMSE 14.3798. Relative MAE reduction 51.93%; absolute error in source target units. A single 70-row time block provides limited evidence. No uncertainty interval or external replication calculated.

## Location diagnostic
38/70 final observations share exact latitude/longitude pairs with development data. This may indicate repeated building/neighborhood locations; we cannot determine whether properties themselves repeat. Exact-coordinate overlap MAE 4.5298; unseen exact-coordinate MAE 7.3299 (32 cases). This diagnostic was calculated after freezing model selection, not used to tune the model. Coordinates may proxy neighborhood and socioeconomic characteristics. Exact-coordinate novelty does not imply geographic independence. A separate spatially blocked test and additional years would be required to assess geographic/temporal generalization. No private addresses, raw coordinates, row-level predictions or model binaries are packaged.

## Appropriate use and limitations
Educational demonstration only. Small, old, geographically limited sample, insufficient feature coverage, no floor area, no current market context, no fairness or property-level independence validation. No decisions concerning housing eligibility, financing, purchasing or professional valuation should be based on these results. Additional data, independent spatial/time testing, uncertainty estimation, error analysis and professional review would be required before any real use.
