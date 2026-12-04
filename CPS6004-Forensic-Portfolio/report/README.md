# CPS6004 forensic portfolio — report status

The original St Mary's assessment archive and the supplementary Evidence Support Pack are retained in the repository. The current report is written against the CPS6004 assessment brief and uses the supplied St Mary's report template as its reference document.

## Verified forensic work

- Ubuntu 24.04 runner installed Wireshark/TShark 4.2.2, Sleuth Kit 4.15.0 CLI and Autopsy 4.23.1.
- TShark analysed the supplied PCAPNG and generated capture metadata, protocol hierarchy, TCP conversations, DNS, endpoint and upload-flow outputs.
- Two genuine screenshots were captured from the Wireshark 4.2.2 application.
- Sleuth Kit examined the reduced 32 MiB FAT16 workstation image using mmls, fsstat, fls and tsk_recover.
- Autopsy created the native case StMarys_INC_2026_441, imported Task3_Workstation_Image.dd as data-source object ID 1 and completed ingest job 0.
- The Autopsy Data Source Integrity module returned SHA-256 86642653e7260df019e0f137d665398f888e597a23ce8e54a2a3bd18918a9ed3, matching the supplied manifest.
- A genuine Autopsy GUI capture shows the open case and the imported workstation data source.
- Memory findings are based on the supplied Volatility 3 triage export and examiner notes. The raw 8 GB memory image is not included.

Autopsy's logs record platform limitations: Edge artefacts could not be parsed on the non-Windows runner and its Prefetch parser returned a permission error. These limitations are stated in the report and are not treated as proof that the image contains no relevant artefacts.

## Report contents

The main report follows the five assessment tasks and is kept within the 3,000-word limit, excluding references and appendices. It includes evidence handling and hash verification, case review and planning, forensic analysis and correlation, incident-response evaluation, a consolidated timeline, conclusions, recommendations and ethical/legal reflection.

The cover page follows the layout reference supplied in the conversation, using a St Mary's University wordmark and the submission-details layout. The student name and ID remain editable fields because they were not provided.

Appendices contain the evidence register, hash/tool output, selected TShark and Sleuth Kit results, Autopsy case/ingest records, genuine application screenshots, the supplied timeline master reference and analyst summary sheet. The supplied support-pack illustrations are not labelled as software screenshots.

## Key evidence outputs

- [Task 2 case description text extraction](../results/02_case_description_extracted.txt)
- [Tool versions and evidence hashes](../results/00_tool_versions_and_hashes.txt)
- [PCAP capture metadata](../results/10_pcap_capinfos.txt)
- [TCP conversations](../results/12_pcap_tcp_conversations.txt)
- [Upload flow summary](../results/17_upload_flow_summary.csv)
- [Disk partition layout](../results/20_disk_partition_layout.txt)
- [Disk file entries](../results/23_disk_all_file_entries.txt)
- [Deleted disk entries](../results/24_disk_deleted_file_entries.txt)
- [Email header and attachment analysis](../results/30_email_header_and_attachment_analysis.txt)
- [Supplied Volatility 3 triage export](../results/40_supplied_volatility3_triage_export.txt)
- [Consolidated timeline](../results/52_consolidated_timeline.csv)
- [Wireshark C2 screenshot](../screenshots/Wireshark_C2_beacon_filter.png)
- [Wireshark upload-endpoint screenshot](../screenshots/Wireshark_upload_endpoint_filter.png)
- [Autopsy case screenshot](../screenshots/Autopsy_case_open_in_gui.png)

The report builder creates the final Markdown, editable Word document and PDF from the supplied Task 5 template. The final PDF is intended for Moodle submission.
