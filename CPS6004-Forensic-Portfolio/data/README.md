# St Mary's assessment evidence archives

The two source archives used by the CPS6004 portfolio are already committed in this folder:

- `CPS6004_Assessment1_St Marys_Dataset.zip` — original assessment dataset.
- `CPS6004_Evidence_Support_Pack.zip` — supplementary evidence support pack.

The forensic workflow preserves the archives, extracts the assessment dataset into a temporary analysis directory, verifies the supplied SHA-256 manifest, and runs the relevant examination and reporting steps. Outputs, hashes, tool versions, transcripts, derived tables and genuine application screenshots are retained in the portfolio's `results/`, `screenshots/` and `cases/` folders.

The assessment archive includes the Volatility 3 triage export and memory examiner notes. The raw memory image itself was not supplied; memory findings are therefore based on the provided triage records and correlated evidence, rather than a fresh analysis of the raw memory image.

See the [portfolio README](../README.md) and [instruction audit](../INSTRUCTIONS_AUDIT.md) for scope and requirement coverage.
