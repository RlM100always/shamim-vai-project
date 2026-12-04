# CPS6004 Assessment 1 — instruction and evidence audit

Checked against the uploaded CPS6004 assessment brief and Lecture 9 portfolio guidance.

## Requirement coverage

| Requirement | Report location / repository evidence | Status |
|---|---|---|
| Task 1: MD5 and SHA-256 integrity checks | Task 1; `results/00_tool_versions_and_hashes.txt`, `05_archive_hashes.txt`, `06_evidence_register.csv`; HashMyFiles CSV and genuine native GUI capture | Complete |
| Task 1: forensic soundness and chain of custody | Task 1 discussion and evidence register | Complete for details supplied in the archive; earlier custody events are not invented |
| Task 2: case synopsis, objectives, evidence mapping and process model | Task 2 tables and plan | Complete |
| Task 3: email/header and attachment examination | Thunderbird offline EML review, genuine email and Message Source screenshots, MIME/header analysis | Complete |
| Task 3: network examination | Wireshark/TShark outputs, beacon and upload analysis, screenshots | Complete |
| Task 3: disk examination | Sleuth Kit filesystem/deleted-entry outputs; Autopsy native case, data-source registration and ingest logs; genuine case/data-source GUI screenshot | Complete for the supplied reduced 32 MiB image. The GUI screenshot confirms case/data-source registration only; file-level findings are supported by Sleuth Kit. Full NVMe/E01 is unavailable |
| Task 3: memory examination | Supplied Volatility 3 triage export and memory notes | Partial: original 8 GiB memory image was not supplied, so a fresh Volatility 3 raw-image run is impossible |
| Task 4: incident response evaluation | Containment timeline/table, evidence-preservation assessment, ACPO/NIST references | Complete |
| Task 5: final report and reflection | Executive summary, findings, timeline, conclusion, recommendations, legal/ethical reflection, references | Complete |
| Appendices D and E | Original timeline master and analyst summary sheet | Included |
| Screenshots, logs and hash evidence | Figures 1–6 placed beside Task 1 and Task 3 findings; full outputs retained in `results/`, `screenshots/` and `cases/` | Complete for the listed genuine captures, with Autopsy GUI scope stated. Final QA checks in-context placement and page flow |

## Tool use and substitutions

- **HashMyFiles 2.52:** native Windows Server 2022 runner; source and working copy are hashed, CSV exported and GUI captured.
- **Wireshark/TShark 4.2.2:** Ubuntu 24.04.
- **Sleuth Kit 4.15.0 and Autopsy 4.23.1:** Ubuntu 24.04.
- **Thunderbird:** Ubuntu 24.04, offline EML review; no mailbox account connected.
- **Volatility 3:** supplied triage output reviewed; no raw memory file supplied for a new run.
- **Microsoft Word / Adobe Acrobat Reader:** not run in the Linux workflow. LibreOffice Writer and Poppler utilities are used as Linux equivalents for DOCX/PDF creation and validation.

## Evidence limitations that must remain explicit

1. The 32 MiB FAT16 workstation image is a reduced teaching image, not the full NVMe.
2. The 8 GiB raw memory image is referenced in the supplied triage material but is absent from the archive. The reported hash is not independently recomputed.
3. The E01 acquisition is described in the incident log, but the E01 file is absent and cannot be independently examined or re-hashed.
4. TLS payloads remain encrypted. Network/proxy completion is assessed from metadata; remote possession of the exact EDR archive is not proven.
5. The supplied cover reference shows the name Wahid Tausif Islam. The student ID was not supplied and must be added before submission.

## Automated final checks

`scripts/verify_report.py` checks the 3,000-word cap, required sections, populated Word tables, required figure captions, screenshot placement before appendices, embedded PDF images, blank/orphan main-report pages and key text in the rendered PDF. The report builder does not commit a final PDF if these checks fail.
