# Generated results

The forensic workflow populates this folder with direct tool transcripts, source and archive hashes, the evidence register, parsed tables, timeline outputs and application logs.

Important files include:

- `00_tool_versions_and_hashes.txt` — tool versions and Task 1 source/working-copy hashes
- `05_archive_hashes.txt` — MD5/SHA-256 of the original dataset and support-pack archives
- `06_evidence_register.csv` — available evidence, hashes, provenance and referenced-only acquisitions
- `30_email_header_and_attachment_analysis.txt` — EML header/MIME and attachment findings
- `31_thunderbird_execution.txt` — Thunderbird version and offline GUI review record
- `32_hashmyfiles_tool_integrity.txt`–`34_hashmyfiles_results.csv` — native HashMyFiles provenance, verification, raw CSV and UTF-8-normalized CSV
- `40_supplied_volatility3_triage_export.txt` and `41_memory_dump_notes.txt` — supplied memory triage sources
- `42_network_log_source.txt` and `43_incident_log_source.txt` — source logs retained for cross-checking

Do not edit direct tool output in place. Any interpretation in the report is separate from the raw result.
