# Shamim Vai Project

This repository contains the completed **CPS6004 Digital Forensics and Cybercrime Investigation Portfolio** alongside its supporting project files.

## CPS6004 final deliverables

- [20-minute Assessment 2 PowerPoint](CPS6004-Forensic-Portfolio/report/CPS6004_Forensic_Portfolio_Presentation.pptx)
- [Presentation timing and recording guide](CPS6004-Forensic-Portfolio/report/PRESENTATION_GUIDE.md)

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
- `report/` — final PDF, editable DOCX, Markdown report, 20-minute PowerPoint, presentation guide and source files.

## Workflow and verification

- [Forensic analysis workflow](.github/workflows/cps6004-forensics.yml)
- [Report builder workflow](.github/workflows/cps6004-report.yml)
- [Presentation build workflow](.github/workflows/cps6004-presentation.yml)
- [Latest successful presentation build](https://github.com/RlM100always/shamim-vai-project/actions/runs/47410516443)
- [Latest successful report build](https://github.com/RlM100always/shamim-vai-project/actions/runs/47406185603)

The current rebuild expands the report to fourteen in-context forensic screenshots and the presentation to twenty-three slides. Final build links will be updated after the refreshed screenshot capture and QA workflows finish.

**Evidence scope note:** memory findings use the supplied Volatility 3 triage export and examiner notes. The raw memory image was not included in the assessment archive.
