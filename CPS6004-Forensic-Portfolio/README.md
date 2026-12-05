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

The report builder uses the supplied Task 5 template as its style reference, LibreOffice Writer for DOCX/PDF production, and Poppler utilities for PDF validation.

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

## Evidence and reporting

- The supplied workstation image was examined with Sleuth Kit and Autopsy; partition, filesystem, file-entry and recovery findings are included in the report.
- Memory findings were analysed from the supplied Volatility 3 triage records and examiner notes, then correlated with the email, network, disk and incident timeline.
- Network findings use packet, proxy and DLP metadata to assess C2-like activity, upload flows and containment.
- The support-pack illustrations are not presented as software screenshots. Only captures from the actual application windows are labelled as GUI evidence.
- The report cover uses the University of Hull logo/layout and the student name shown in the supplied reference. Confirm the submission details before upload. Genuine application and terminal screenshots are placed beside the relevant Task 1 and Task 3 findings.

## Reproducibility

The workflows retain source archives, working copies, hashes, tool versions, raw command outputs, derived tables, screenshots and the native Autopsy case. Check the latest GitHub Actions run and `results/` before relying on any finding.

## Final deliverables

- [Final portfolio PDF](report/CPS6004_Forensic_Portfolio_Final.pdf)
- [Editable Word portfolio](report/CPS6004_Forensic_Portfolio_Final.docx)
- [Assessment 2 presentation](report/CPS6004_Forensic_Portfolio_Presentation.pptx)
- [Simple spoken-English presentation script](report/PRESENTATION_SPEECH_SIMPLE.md)
- [Presentation guide and 20-minute timing plan](report/PRESENTATION_GUIDE.md)

The current report source is 2,990 words before the references and appendices are added. The final build checks the 3,000-word limit, required sections, fourteen in-context screenshots, populated tables, PDF text, image placement and page flow. Appendix D and Appendix E are included.

The 23-slide presentation has speaker notes on every slide and a 20-minute narration plan. It embeds thirteen genuine evidence screenshots; selected details use fixed, lossless crops from the unchanged originals in `screenshots/` so that result rows and forensic output are easier to read. The report includes fourteen in-context figures.

The report workflow starts after the forensic evidence workflow succeeds. The presentation workflow starts after the report build succeeds, so both deliverables use the latest committed screenshot set. The PPTX is the editable recording deck; Lecture 9 requires the Assessment 2 presentation to be recorded as a 20-minute MP4, uploaded to Panopto, and submitted through its Moodle link.
