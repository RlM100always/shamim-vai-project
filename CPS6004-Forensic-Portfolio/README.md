# CPS6004 Digital Forensics Portfolio

This folder contains the St Mary's Renewables Ltd. assessment evidence, repeatable forensic scripts, tool outputs, application screenshots and the final portfolio source.

## Assessment scope

The portfolio follows Tasks 1–5 in the CPS6004 assessment brief and the Lecture 9 portfolio guidance. Assessment 1 is an individual PDF portfolio with a 3,000-word main-report limit; references and appendices are excluded. Appendix D and Appendix E are included in the final report.

## Automated workflow

The workflow is `.github/workflows/cps6004-forensics.yml`.

**Ubuntu 24.04 job**
- Wireshark/TShark for PCAPNG examination and genuine GUI captures
- Sleuth Kit 4.15.0 and Autopsy 4.23.1 for the supplied workstation image
- Thunderbird for offline EML and message-source review
- Xvfb, Openbox and D-Bus for GUI application capture
- GNU coreutils and Python for independent hashes, parsing and timeline work

**Windows Server 2022 job**
- HashMyFiles v2.52 runs natively, not as a mock-up or terminal substitute
- It hashes the source evidence sample and a working copy, exports a CSV and captures the visible application window

The report builder uses the supplied Task 5 template as its style reference, LibreOffice Writer for DOCX/PDF production, and Poppler utilities for PDF validation. These are Linux equivalents; Microsoft Word and Adobe Acrobat Reader are not claimed as used.

## Project layout

| Path | Contents |
|---|---|
| `data/` | Original assessment dataset and supplementary evidence support pack |
| `scripts/restore_dataset.sh` | Extracts evidence archives into an isolated working directory |
| `scripts/run_forensics.sh` | Archive/evidence hashes, email, network, disk and timeline analysis |
| `scripts/capture_wireshark.sh` | Genuine Wireshark GUI views |
| `scripts/capture_thunderbird.sh` | Offline Thunderbird EML and message-source screenshots |
| `scripts/capture_hashmyfiles.ps1` | Native Windows HashMyFiles GUI, CSV and screenshot |
| `scripts/run_autopsy.sh` | Native Autopsy case, image import, ingest and GUI screenshots |
| `scripts/build_report.sh` | Builds the final Markdown, Word and PDF portfolio |
| `scripts/verify_report.py` | Checks word count, sections, tables, screenshots and PDF text |
| `results/` | Tool versions, hashes, evidence register, transcripts and derived tables |
| `screenshots/` | Genuine application screenshots |
| `report/draft_report.md` | Evidence-led main report source |
| `report/` | Final report outputs |
| `cases/` | Native Autopsy case data |

## Evidence and reporting limits

- The supplied workstation image is a reduced 32 MiB teaching image, not the full NVMe acquisition.
- The original 8 GiB memory image is not in the supplied archive. The report uses the supplied Volatility 3 triage export and examiner notes; it does not claim a fresh Volatility 3 run against raw memory.
- The full E01 image is also not supplied for independent re-hashing; the incident log's acquisition record is distinguished from files actually examined.
- Encrypted TLS payloads are not described as decrypted. Upload completion is assessed from packet, proxy and DLP metadata and is qualified accordingly.
- The support-pack illustrations are not presented as software screenshots. Only captures from the actual application windows are labelled as GUI evidence.
- The report cover uses the University of Hull logo/layout and the student name shown in the supplied reference. Confirm that the displayed student name is correct before submission; no student ID was present in the supplied guidance. Genuine screenshots are placed beside the relevant Task 1 and Task 3 findings. The Autopsy GUI screenshot proves case/data-source registration only; Sleuth Kit outputs support file-level findings.

## Reproducibility

The workflows retain source archives, working copies, hashes, tool versions, raw command outputs, derived tables, screenshots and the native Autopsy case. Check the latest GitHub Actions run and `results/` before relying on any finding.
