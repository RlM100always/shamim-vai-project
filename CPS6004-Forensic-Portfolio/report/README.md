# CPS6004 forensic portfolio — final report

**Status: completed and committed to the repository.**

The final main report contains **2,902 words**, within the 3,000-word limit. The report builder completed successfully and its automated QA passed. The final Word and PDF files, Markdown source, PowerPoint presentation, speaker notes, figures, appendices and supporting evidence are committed in this folder and the wider portfolio directory.

## Final deliverables

- [20-minute Assessment 2 PowerPoint](CPS6004_Forensic_Portfolio_Presentation.pptx) — 19 slides with speaker notes, six genuine screenshots and diagrams.
- [Presentation timing and recording guide](PRESENTATION_GUIDE.md)

- [Final PDF portfolio](CPS6004_Forensic_Portfolio_Final.pdf)
- [Editable Word portfolio](CPS6004_Forensic_Portfolio_Final.docx)
- [Markdown report](CPS6004_Forensic_Portfolio_Final.md)
- [Report source draft](draft_report.md)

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
- Volatility 3 findings from the supplied triage export and examiner notes, correlated with network, disk and incident records. The raw memory image was not included in the supplied student archive, so the report does not claim a fresh raw-memory analysis.
- LibreOffice Writer for DOCX/PDF production and Poppler for PDF validation.

## Cover-page check before submission

The cover retains the student name shown in the supplied reference, **Wahid Tausif Islam**. Add or verify the student ID on the cover page before submitting if required by the assessment.

## Build and validation

- `scripts/build_report.sh` builds the final Markdown, editable DOCX and PDF using the supplied Task 5 template as its style reference.
- `scripts/verify_report.py` checks the word limit, required sections, populated tables, screenshot captions and placement, PDF images, page flow and expected PDF text.
- Latest report build: [GitHub Actions run 76](https://github.com/RlM100always/shamim-vai-project/actions/runs/47406185603) — successful.

## Presentation build

The 20-minute Assessment 2 presentation was built and committed by [the successful presentation workflow](https://github.com/RlM100always/shamim-vai-project/actions/runs/47410516443). The deck contains 19 slides, 19 timed speaker-note sections and six embedded screenshots. See [PRESENTATION_GUIDE.md](PRESENTATION_GUIDE.md) for the section timing plan.
