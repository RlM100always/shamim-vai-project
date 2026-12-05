# CPS6004 Assessment 2 — presentation guide

**PowerPoint:** [CPS6004_Forensic_Portfolio_Presentation.pptx](CPS6004_Forensic_Portfolio_Presentation.pptx)

The deck contains 23 widescreen slides, with large headings, concise on-slide text, fourteen embedded genuine application screenshots, native diagrams and a timed narration script in each slide's speaker notes.

## 20-minute timing plan

| Section | Slides | Target time |
|---|---:|---:|
| 1. Case overview | 1–4 | 2:40 |
| 2. Forensic process and methodology | 5–7 | 3:00 |
| 3. Key findings and evidence correlation | 8–18 | 7:00 |
| 4. Incident response and recommendations | 19–20 | 3:00 |
| 5. Ethical, legal and professional reflection | 21 | 2:30 |
| 6. Conclusion | 22 | 1:30 |
| References / close | 23 | 0:20 |
| **Total** | **23 slides** | **20:00** |

The six required sections and their order follow the CPS6004 Assessment 2 brief, pages 5–6. The opening and roadmap are included in the case-overview allocation.

## Recording notes

- Use PowerPoint Presenter View to read the speaker notes and timing prompts.
- Narrate the evidence in your own words; do not read the slide text verbatim.
- Keep the distinction between observed fact and analyst interpretation.
- The strongest supported conclusion is probable upload completion at the network/proxy layer. Remote possession of an identical archive is not established.
- The memory findings are based on the supplied Volatility 3 triage export and examiner notes. The slides do not claim a fresh analysis of a raw memory image.
- Confirm the student details on the cover before recording.

## Slide map

1. Title and case identification
2. Six-section route and timing
3. Incident summary and reconstructed attack path
4. Investigation objectives and evidence scope
5. Six-stage forensic workflow
6. Tools and frameworks
7. Hash verification and chain of custody
8. Cross-source incident timeline
9. Phishing email and initial access
10. Hidden PowerShell and scheduled-task persistence
11. Periodic encrypted C2-like sessions
12. Focused Wireshark view of the first wired upload
13. TShark TCP conversation comparison
14. Disk overview: Sleuth Kit and Autopsy
15. Autopsy File Types results by extension
16. Autopsy Deleted Files results
17. Wired and Wi-Fi upload flows; confidence of exfiltration
18. Evidence correlation and fact-versus-inference distinction
19. Containment sequence and evidential trade-offs
20. Prioritised technical and response recommendations
21. Ethical, legal and professional reflection
22. Defensible reconstruction and organisational lessons
23. References and close

## Build

The presentation is generated from `scripts/build_presentation.py` by `.github/workflows/cps6004-presentation.yml`. The workflow validates 23 slides, speaker notes on every slide, fourteen embedded screenshots and the generated file before committing the PPTX to this folder.
