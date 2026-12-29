# Dataset provenance — no raw files tracked

- Dataset: Real Estate Valuation, I-Cheng Yeh (2018), UCI Machine Learning Repository.
- DOI: https://doi.org/10.24432/C5J30W
- Source: https://archive.ics.uci.edu/dataset/477/real+estate+valuation+data+set
- License: https://creativecommons.org/licenses/by/4.0/
- Direct archive: https://archive.ics.uci.edu/static/public/477/real+estate+valuation+data+set.zip
- Retrieved from UCI on 29 December 2026.
- Archive SHA-256: aa437bdac3ca23200258a0a58d251c0af90651aeaf7c7a07aaa714f0f9f25e2c
- Workbook member: Real estate valuation data set.xlsx
- Workbook SHA-256: 597d72fcc6c0539e6035a033ddb387db48fff3fb1f3c98fee31fe081c64a9059
- 414 rows, 8 columns (record ID, 6 upstream predictors, one target).

The downloader writes a local, ignored workbook after hash verification. It rejects altered archives or conflicting existing workbook files. The analysis uses five features, treats transaction date solely as the split key, discards the ID and computes aggregate evaluation output. Do not commit raw records or row-level location/prediction exports. Attribution is retained; the code license is separate.
