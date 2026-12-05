# CPS6004 forensic portfolio — final deliverables

**Status: report and editable presentation completed, committed and passed automated QA.**

## Final deliverables

- [Final PDF portfolio](CPS6004_Forensic_Portfolio_Final.pdf)
- [Editable Word portfolio](CPS6004_Forensic_Portfolio_Final.docx)
- [Markdown report](CPS6004_Forensic_Portfolio_Final.md)
- [Assessment 2 PowerPoint](CPS6004_Forensic_Portfolio_Presentation.pptx) — 23 slides, 14 genuine evidence screenshots, diagrams and speaker notes on every slide
- [Presentation timing and recording guide](PRESENTATION_GUIDE.md)

## Final report checks

- Main report: **2,966 / 3,000 words**, excluding references and appendices
- PDF: **22 A4 pages**
- Fourteen evidence screenshots placed beside the relevant findings
- Autopsy File Types > By Extension screenshot shows the populated seven-category results table
- Autopsy Deleted Files > File System (2) screenshot shows the two deleted records, `_YNC.PS1` and `TelemetrySync`
- Both Autopsy screenshots are 1600 × 981 pixels and passed OCR checks
- Seven populated Word tables
- Required sections, figure captions, screenshot placement, PDF text and page flow passed final validation
- Appendices D and E are included

## Assessment coverage

- **Task 1 — Evidence Handling and Integrity:** MD5 and SHA-256 checks, independent command-line hashing, native HashMyFiles v2.52 source/working-copy comparison, evidence register and chain-of-custody discussion.
- **Task 2 — Case Review and Planning:** case synopsis, objectives, evidence mapping and forensic process-model table.
- **Task 3 — Forensic Analysis and Correlation:** email, network, disk and memory-triage findings, with a cross-source timeline. Wireshark/TShark, Sleuth Kit, Autopsy and Thunderbird outputs are retained.
- **Task 4 — Incident Response Evaluation:** containment actions, evidence-preservation assessment and recommendations.
- **Task 5 — Reporting and Reflection:** executive summary, findings, timeline, conclusion, recommendations, legal/ethical reflection and references.
- **Appendices D and E:** included in the final report.

## Tools and evidence examined

- Wireshark/TShark 4.2.2, Sleuth Kit 4.15.0 and Autopsy 4.23.1 on Ubuntu 24.04.
- Thunderbird for offline EML and message-source review.
- HashMyFiles v2.52 on a native Windows Server 2022 runner.
- Volatility 3 findings from the supplied triage export and examiner notes, correlated with network, disk and incident records.
- LibreOffice Writer for DOCX/PDF production and Poppler for PDF validation.

## Final workflow verification

- [Forensic evidence refresh — successful](https://github.com/RlM100always/shamim-vai-project/actions/runs/47501693347)
- [Final Word/PDF report build — successful](https://github.com/RlM100always/shamim-vai-project/actions/runs/47502951108)
- [Final PowerPoint build — successful](https://github.com/RlM100always/shamim-vai-project/actions/runs/47503082701)

## Cover page and final submission step

The cover retains the student name shown in the supplied reference, **Wahid Tausif Islam**. Add or verify the student ID on the cover page before submitting if required by the assessment.

The editable PPTX and 20-minute narration notes are ready. The assessment's recorded 20-minute MP4 must still be narrated, uploaded to Panopto and submitted through the Moodle link by the presenter.
