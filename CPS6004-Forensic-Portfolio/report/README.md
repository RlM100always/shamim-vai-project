# CPS6004 forensic portfolio — report status

The source evidence archive and support pack are stored under `data/`. The analysis outputs and screenshots are committed under `results/` and `screenshots/`.

## Verified work

- Ubuntu 24.04 forensic runner installed Wireshark/TShark 4.2.2, Sleuth Kit 4.12.1 CLI, Autopsy 4.23.1 and matching Sleuth Kit 4.15.0 Java/JNI bindings.
- TShark analysed the original PCAPNG and generated capture metadata, protocol hierarchy, TCP conversations, DNS queries, endpoint packet lists, upload-flow summaries and a consolidated timeline.
- Two genuine screenshots were captured from the Wireshark 4.2.2 GUI.
- Sleuth Kit examined the reduced 32 MiB FAT16 disk image using `mmls`, `fsstat`, `fls` and `tsk_recover`; selected files were recovered into `results/recovered_files/`.
- Email headers and attachment were parsed and hashes were checked against the supplied manifest.
- Memory findings are based on the supplied Volatility 3 triage export and notes. The raw 8 GB memory image is not included in the assessment archive.

## Autopsy results

Autopsy 4.23.1 was installed with matching Sleuth Kit 4.15.0 JNI libraries. The latest verified case run created the native case `StMarys_INC_2026_441`, imported `Task3_Workstation_Image.dd` as data-source object ID 1 and completed ingest job 0. The Autopsy case database, `.aut` file, command outputs and logs are committed under `cases/`.

Autopsy's Data Source Integrity module calculated MD5 `ccd2c69180c6ce5057b3ef4d3b7bdf08`, SHA-1 `299613ab8b69294ae03e438ed086f7bc02fc15d1` and SHA-256 `86642653e7260df019e0f137d665398f888e597a23ce8e54a2a3bd18918a9ed3`. The SHA-256 matches the supplied evidence manifest. The ingest log records completion of both ingest tiers. It also records Linux limitations: Edge parsing is unavailable on the non-Windows runner and the Prefetch parser executable returned permission denied. These module limitations are stated in the report.

The desktop GUI capture remains a separate check. No Autopsy GUI screenshot is claimed unless the actual visible application window is detected and captured. The two Wireshark screenshots are genuine application captures; support-pack parser images are not used as software screenshots.

## Key evidence outputs

- [Tool versions and evidence hashes](../results/00_tool_versions_and_hashes.txt)
- [PCAP capture metadata](../results/10_pcap_capinfos.txt)
- [TCP conversations](../results/12_pcap_tcp_conversations.txt)
- [C2 endpoint packets](../results/13_c2_endpoint_packets.tsv)
- [Upload flow summary](../results/17_upload_flow_summary.csv)
- [Disk partition layout](../results/20_disk_partition_layout.txt)
- [Disk file entries](../results/23_disk_all_file_entries.txt)
- [Deleted disk entries](../results/24_disk_deleted_file_entries.txt)
- [Email header and attachment analysis](../results/30_email_header_and_attachment_analysis.txt)
- [Supplied Volatility 3 triage export](../results/40_supplied_volatility3_triage_export.txt)
- [Consolidated UTC/BST timeline](../results/52_consolidated_timeline.csv)
- [Wireshark C2 screenshot](../screenshots/Wireshark_C2_beacon_filter.png)
- [Wireshark upload-endpoint screenshot](../screenshots/Wireshark_upload_endpoint_filter.png)

## Latest verified work

The latest forensic run completed Wireshark/TShark analysis, Sleuth Kit examination, email/hash checks and Autopsy command-line ingest. The job's remaining failure was the desktop GUI screenshot step; it did not invalidate the completed native case or ingest. The current workflow retries the GUI launch with AWT explicitly set to non-headless mode, while preserving the completed ingest if GUI capture remains unavailable.

The report draft is in [draft_report.md](draft_report.md). The final Word/PDF build runs from the supplied DOCX template and includes the source appendices, tool outputs, case inventory and genuine screenshots only.
