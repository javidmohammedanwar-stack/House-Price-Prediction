# Verification — 29 December 2026
- Official UCI ZIP downloaded directly from the dataset page and verified by SHA-256.
- Workbook extraction via local CLI and verified hash succeeded.
- Eight local unit tests passed with the actual dataset present.
- Two full evaluation runs in the same environment returned byte-identical metrics.json; SHA-256 f148c2b12007845726487c9d4d76a1b3aa003f7beab9877f36b5fa6a0821fc31.
- Python 3.12.16; NumPy 2.3.5, pandas 2.2.3, scikit-learn 1.8.0, SciPy 1.17.0, openpyxl 3.1.5. Requirements pin direct scientific dependencies; the same installed environment was used for both executions.
- Fresh package installation, network downloader from an unrestricted Python environment and GitHub Actions execution have not yet been verified. The manual official archive path was verified.
- The proposed CI workflow runs general tests without raw data and skips the workbook-dependent integrity check.
