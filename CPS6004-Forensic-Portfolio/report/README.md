# CPS6004 forensic portfolio — report status

The report is being checked against both the 12-page CPS6004 assessment brief and the uploaded Lecture 9 portfolio guidance. It covers all five tasks and keeps the main text within the 3,000-word limit. The current report source is 2,914 words before references and appendices. Genuine application screenshots are embedded beside the relevant Task 1 and Task 3 findings rather than grouped only at the end.

## Task coverage

- **Task 1 — Evidence Handling and Integrity:** MD5 and SHA-256 for the supplied evidence sample; independent command-line hashing; HashMyFiles v2.52 source/working-copy comparison; evidence register and chain-of-custody discussion.
- **Task 2 — Case Review and Planning:** case synopsis, objectives, evidence mapping and forensic process-model table, using the case description and Appendix D chronology.
- **Task 3 — Forensic Analysis and Correlation:** email, network, disk, memory triage and cross-source timeline. Wireshark/TShark, Sleuth Kit, Autopsy and Thunderbird are used for the supplied artefacts.
- **Task 4 — Incident Response Evaluation:** containment-action table, evidence-preservation assessment and ACPO/NIST-aligned recommendations.
- **Task 5 — Reporting and Reflection:** executive summary, detailed findings, timeline, conclusion, recommendations, privacy/proportionality/evidential-integrity reflection, and Appendices D and E.

## Tool and evidence qualifications

- Wireshark/TShark 4.2.2, Sleuth Kit 4.15.0 and Autopsy 4.23.1 run on Ubuntu 24.04.
- Thunderbird is used for offline EML and message-source review.
- HashMyFiles v2.52 runs natively on a Windows Server 2022 runner; its GUI screenshot and CSV are retained.
- The original 8 GiB memory image is absent. The supplied Volatility 3 triage export and examiner notes are analysed, but no fresh raw-image Volatility run or screenshot is claimed.
- The supplied 32 MiB FAT16 image is a reduced teaching image, not the full NVMe. The incident log refers to an E01 acquisition, but the E01 file is not supplied for independent examination.
- LibreOffice Writer and Poppler are used as Linux equivalents for the reporting workflow; Microsoft Word and Adobe Acrobat Reader are not claimed as used.

## Cover page

The cover uses the University of Hull logo/layout from the supplied reference image. The name shown there, **Wahid Tausif Islam**, has been retained. The student ID was not present in the supplied material and must be added before submission.

## Build and validation

`scripts/build_report.sh` creates the final Markdown, editable DOCX and PDF using the supplied Task 5 template as its style reference. `scripts/verify_report.py` checks the word limit, required sections, populated tables, each in-context screenshot caption, embedded images before the appendices, blank/orphan main-report pages and expected PDF text.
