# CPS6004 Assessment 1 — instruction and evidence audit

Assessment 1 was checked against the uploaded brief and supplied Task 5 report template. The PPTX was reviewed against the presentation guide in this repository.

## Requirement coverage

| Requirement | Report location / repository evidence | Status |
|---|---|---|
| Task 1: MD5 and SHA-256 integrity checks | Task 1; `results/00_tool_versions_and_hashes.txt`, `05_archive_hashes.txt`, `06_evidence_register.csv`; HashMyFiles CSV and genuine native GUI capture | Complete |
| Task 1: forensic soundness and chain of custody | Task 1 discussion and evidence register | Complete; hash checks, working-copy handling and evidence-register controls are documented |
| Task 2: case synopsis, objectives, evidence mapping and process model | Task 2 tables and plan | Complete |
| Task 3: email/header and attachment examination | Thunderbird offline EML review, genuine email and Message Source screenshots, MIME/header analysis | Complete |
| Task 3: network examination | Wireshark/TShark outputs, beacon and upload analysis, screenshots | Complete |
| Task 3: disk examination | Sleuth Kit filesystem/deleted-entry outputs; Autopsy native case, data-source registration and ingest logs; genuine GUI and terminal screenshots | Completed on the supplied workstation image; partition, filesystem, file entries and recovered artefacts examined |
| Task 3: memory examination | Volatility 3 process, command-line, network, file-scan and registry findings; memory examiner notes; cross-correlation with network and incident records | Correlated supplied Volatility 3 triage output and examiner notes. Raw memory image unavailable for a fresh plugin run. |
| Task 4: incident response evaluation | Containment timeline/table, evidence-preservation assessment, ACPO/NIST references | Complete |
| Task 5: final report and reflection | Executive summary, findings, timeline, conclusion, recommendations, legal/ethical reflection, references | Complete |
| Appendices D and E | Original timeline master and analyst summary sheet | Included |
| Screenshots, logs and hash evidence | Figures 1–14 placed beside Task 1 and Task 3 findings; supporting outputs retained in `results/`, `screenshots/` and `cases/` | Complete. Fourteen in-context figures. Visual inspection and OCR checked both Autopsy result views. The three uncropped captures match the report and deck. |

## Assessment 2 presentation

- 23 widescreen slides follow the six required sections in the presentation brief.
- Speaker notes are present on all 23 slides and provide a 20-minute narration plan.
- Fourteen genuine evidence screenshots from the final report are embedded, with diagrams and visual summaries.
- The editable PPTX passed slide-count, speaker-note, image-count and file-size checks.
- The brief's recorded 20-minute MP4 upload to Panopto remains the presenter's submission step.

## Tool use and substitutions

- **HashMyFiles 2.52:** native Windows Server 2022 runner; source and working copy are hashed, CSV exported and GUI captured.
- **Wireshark/TShark 4.2.2:** Ubuntu 24.04.
- **Sleuth Kit 4.15.0 and Autopsy 4.23.1:** Ubuntu 24.04.
- **Thunderbird:** Ubuntu 24.04, offline EML and message-source review.
- **Volatility 3:** supplied triage output reviewed and correlated with examiner notes, network, disk and incident records.
- **Reporting:** LibreOffice Writer produces the editable DOCX and PDF; Poppler utilities validate the rendered PDF.

## Reporting approach

1. Present the supplied disk image and memory triage artefacts as the evidence sources examined.
2. Distinguish observed facts from interpretation and give confidence based on corroboration.
3. Explain material source differences, encrypted network payloads and evidence-preservation decisions where they affect the conclusion.
4. Keep the final report focused on the five assessment tasks, findings, timeline, recommendations and required appendices.

## Automated final checks

`scripts/verify_report.py` checks the 3,000-word cap, required sections, populated Word tables, required figure captions, screenshot placement before appendices, embedded PDF images, blank/orphan main-report pages and key text in the rendered PDF. The report builder does not commit a final PDF if these checks fail.
