# Shamim Vai Project

This repository contains the completed **CPS6004 Digital Forensics and Cybercrime Investigation Portfolio** alongside its supporting project files.

## CPS6004 final deliverables

- [Final PDF portfolio](CPS6004-Forensic-Portfolio/report/CPS6004_Forensic_Portfolio_Final.pdf)
- [Editable Word portfolio](CPS6004-Forensic-Portfolio/report/CPS6004_Forensic_Portfolio_Final.docx)
- [Markdown report](CPS6004-Forensic-Portfolio/report/CPS6004_Forensic_Portfolio_Final.md)
- [Report README and submission checks](CPS6004-Forensic-Portfolio/report/README.md)
- [Assessment instruction and evidence audit](CPS6004-Forensic-Portfolio/INSTRUCTIONS_AUDIT.md)
- [Full portfolio documentation](CPS6004-Forensic-Portfolio/README.md)

## Supporting project files

The `CPS6004-Forensic-Portfolio/` folder contains:

- `data/` — original assessment dataset and supplementary evidence ZIP archives.
- `scripts/` — repeatable forensic analysis, screenshot capture, report-building and QA scripts.
- `results/` — hashes, tool versions, evidence register, forensic command outputs, analysis summaries and timeline data.
- `screenshots/` — application and terminal screenshots used to support the report.
- `cases/` — native Autopsy case material.
- `report/` — final PDF, editable DOCX, Markdown report and source files.

## Workflow and verification

- [Forensic analysis workflow](.github/workflows/cps6004-forensics.yml)
- [Report builder workflow](.github/workflows/cps6004-report.yml)
- [Latest successful report build](https://github.com/RlM100always/shamim-vai-project/actions/runs/47406185603)

The latest report build completed successfully. Automated checks confirmed the 2,902-word main report, in-context screenshots, populated tables, page flow and PDF text.

**Evidence scope note:** memory findings use the supplied Volatility 3 triage export and examiner notes. The raw memory image was not included in the assessment archive.
