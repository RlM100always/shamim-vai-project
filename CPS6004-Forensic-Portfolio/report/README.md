# CPS6004 forensic portfolio — report status

The source evidence archive and support pack are stored under `data/`. The analysis outputs and screenshots are committed under `results/` and `screenshots/`.

## Verified work

- Ubuntu 24.04 forensic runner installed Wireshark/TShark 4.2.2, Sleuth Kit 4.12.1 CLI, Autopsy 4.23.1 and matching Sleuth Kit 4.15.0 Java/JNI bindings.
- TShark analysed the original PCAPNG and generated capture metadata, protocol hierarchy, TCP conversations, DNS queries, endpoint packet lists, upload-flow summaries and a consolidated timeline.
- Two genuine screenshots were captured from the Wireshark 4.2.2 GUI.
- Sleuth Kit examined the reduced 32 MiB FAT16 disk image using `mmls`, `fsstat`, `fls` and `tsk_recover`; selected files were recovered into `results/recovered_files/`.
- Email headers and attachment were parsed and hashes were checked against the supplied manifest.
- Memory findings are based on the supplied Volatility 3 triage export and notes. The raw 8 GB memory image is not included in the assessment archive.

## Autopsy limitation

Autopsy 4.23.1 installation succeeded, but the command-line case/ingest attempt timed out with exit code 124 before a native `.aut` case was created. Therefore **no Autopsy ingest result or Autopsy GUI screenshot is claimed**. The disk findings in this portfolio are from Sleuth Kit CLI, not Autopsy. The limitation is recorded in:

- `results/60_autopsy_execution.txt`
- `results/61_autopsy_add_datasource_console.txt`
- `results/63_autopsy_platform_logs.txt`
- `results/64_autopsy_case_inventory.txt`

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

## Latest Linux run

[GitHub Actions run 47167330704](https://github.com/RlM100always/shamim-vai-project/actions/runs/47167330704) completed the Wireshark, TShark, Sleuth Kit, email and hash steps successfully. The job is marked failed only because the Autopsy case/ingest step did not complete.

The report draft is in [draft_report.md](draft_report.md). Do not describe this submission as having a successful Autopsy examination unless a later verified run creates a native case and application evidence.
