## Executive Summary

Evidence supports a phishing-led compromise of WS-LPATEL on 17 September 2026. A supplier-themed email led to a review-page visit, viewer ZIP download, hidden PowerShell, scheduled-task persistence and staging of five confidential North Sea tender files.

Twelve near-five-minute TLS sessions to telemetry-sync.example are consistent with C2-like traffic. Two wired upload sessions carried 48,649,688 TCP payload bytes, matching the DLP alert; a resumed session ended with proxy HTTP 200. Upload completion at network/proxy level is probable, but remote possession of the EDR archive is unproven.

Wireshark/TShark, Sleuth Kit, Autopsy and Volatility 3 evidence were examined. Email, network, memory and disk artefacts were correlated to reconstruct the intrusion and response sequence.


## Task 1 – Evidence Handling and Integrity

The original St Mary’s assessment archive was retained unchanged and extracted into a separate working area. Its recorded size is 438,732 bytes; its MD5 is 68107101bb02ff23fc0cc8dd0adeef92 and its SHA-256 is 341f3a1029f166313f4a61efafc3be8ca46e37916df9d405164b9a319616c15f. The supplementary manifest was checked against the extracted PCAPNG, workstation image and Volatility triage export. Their SHA-256 values matched the manifest.

### Evidence Collected

For Task 1, GNU coreutils (`md5sum` and `sha256sum`) calculated MD5 and SHA-256 for Task1_Evidence_Sample.txt and a separate analysis copy. HashMyFiles v2.52 [6] was also run natively as a GUI application on a Windows Server 2022 analysis runner. It displayed the source and working-copy rows and exported the two hash values. The sample is 3,328 bytes. GNU coreutils and HashMyFiles returned matching MD5 and SHA-256 values for both files. Full values are retained in Appendix A; Figure 1 shows the native HashMyFiles comparison.


| Item | MD5 | SHA-256 |
|---|---|---|
| Task1_Evidence_Sample.txt | 1a7782c4976c7eb47509d26ad332cf06 | 32fa2d8537d2a1479fc0d25c5a9d4bd2601d961a1750e76144e0296efab293d5 |
| Analysis copy | 1a7782c4976c7eb47509d26ad332cf06 | 32fa2d8537d2a1479fc0d25c5a9d4bd2601d961a1750e76144e0296efab293d5 |

**Figure 1. HashMyFiles 2.52: source and working-copy hash comparison.**

![Figure 1. HashMyFiles GUI showing the two comparison rows](../screenshots/HashMyFiles_Task1_hash_verification_report.png)


**Figure 2. GNU coreutils: independent MD5 and SHA-256 verification.**

![Figure 2. Terminal output showing matching source and working-copy hashes](../screenshots/HashVerification_terminal_report.png)

### Forensic soundness and chain of custody

Matching hashes establish that the source and working copy were identical at check time. SHA-256 is preferred because MD5 is collision-prone; MD5 is included as requested. Hashes do not prove authorship, receipt time or pre-acquisition integrity. Originals were retained, analysis used verified copies, and transfers, examinations and exports were logged. The register records source, hashes, storage and method. The later NVMe E01 was acquired through a hardware write blocker and passed verification. A hostname error was corrected by signed, timestamped amendment while retaining the original entry. Appendix A contains the supporting records.


## Task 2 – Case Review and Investigation Plan

The case concerns WS-LPATEL and the North Sea Array Expansion tender. Records indicate a supplier-themed email, HTML review page, hidden PowerShell, scheduled-task persistence, encrypted connections, access to tender files, archive creation and outbound transfer. The plan tests initial access, execution, persistence, staging, transfer and preservation while checking known-good services and alternative explanations.

Sources include MAIL-GW1, DNS-SRV1, PROXY-SVR1, FILES-SRV1, DLP01, EDR-SRV1, IDP01 and FIREWALL-EDGE1. The workstation used wired address 10.24.16.57 and Wi-Fi address 10.24.17.57; both interfaces matter to containment.

The plan preserves originals, hashes verified copies, correlates sources and tests alternative explanations, following NIST SP 800-86 [1].

| Evidence source | Examination method | Key outcome |
|---|---|---|
| Phishing EML | Sender alignment, headers, attachment and URL; MIME/header review | Sender-domain mismatch and malicious review link |
| PCAPNG and network log | DNS, beaconing, upload and interface changes; Wireshark/TShark | Periodic C2-like sessions and two wired upload flows |
| Memory notes and triage export | Process, command-line, socket, file-scan and registry artefacts; Volatility 3 | Hidden PowerShell, archive staging and TelemetrySync persistence |
| Workstation image | Filesystem, deleted entries and recovery; Autopsy and Sleuth Kit | Cached email attachment, viewer ZIP, task and script artefacts |
| Incident log | Containment, identity and acquisition sequence; timeline correlation | Wired-only isolation followed by full endpoint containment |
| Appendices D and E | Chronology anchors and IOC cross-check | Corroborating timeline and validated IOC candidates |

### Forensic process model

| Stage | Action and output |
|---|---|
| Identification | Define the incident, scope, relevant devices and evidence sources |
| Preservation | Secure originals, record custody and prevent avoidable changes |
| Acquisition | Create forensic copies and record MD5/SHA-256 values |
| Examination | Review email, network, memory/EDR and disk artefacts with suitable tools |
| Analysis | Normalise timestamps, correlate independent records and test alternative explanations |
| Reporting | Separate facts from interpretation and state confidence using corroborated evidence |

Network, proxy, DNS and DLP logs use UTC; memory notes and incident-response logs use BST (UTC+1). The email Date header is BST and Received headers are UTC. The chronology is shown in BST, with source conflicts retained.

Tools were GNU coreutils 9.7, HashMyFiles 2.52, Wireshark/TShark 4.2.2, Sleuth Kit 4.15.0, Autopsy 4.23.1 and Thunderbird [7]. Python checked MIME headers and attachment decoding; Thunderbird reviewed the supplied EML offline. Volatility 3 findings came from the supplied process, command-line, network, file-scan and registry triage output and memory notes. The method follows NIST SP 800-86 [1].


## Task 3 – Forensic Analysis and Correlation

### 4.1 Email and Initial Access

The email arrived at 08:44:58 BST. The visible From was `aaron.mills@greengrid-energy.co.uk`, while Return-Path, Reply-To and Message-ID used `greengrid-docs.example`. SPF and DKIM passed for greengrid-docs.example, but DMARC failed for the visible From domain; these results do not authenticate the displayed sender. Thunderbird's Message Source view and the parsed analysis output were used to check the original headers.

The 512-byte HTML attachment links to secure-greengrid.example/review?ref=RNL-4821. Records show it opened at 08:47:46, Edge launched from Outlook at 08:47:52, DNS resolved the domain at 08:48:01 and a viewer ZIP downloaded at 08:49:11 BST. This supports phishing-led access; credential entry is not confirmed.

**Figure 3. Thunderbird: supplied phishing email opened offline.**

![Figure 3. Original phishing email displayed in Thunderbird](../screenshots/Thunderbird_phishing_email_report.png)

**Figure 4. Thunderbird: original message source and authentication headers.**

![Figure 4. Thunderbird message source showing Return-Path, From and authentication results](../screenshots/Thunderbird_message_source_report.png)

### 4.2 Network and C2 / Exfiltration Analysis

The PCAPNG contains 34,857 packets; 34,794 are truncated by its 128-byte snap length. TLS application data remains encrypted, limiting payload inspection.

Twelve TLS sessions to 203.0.113.44:443 ran from 08:51:04 to 09:46:07 BST at a mean interval of 300.27 seconds (range 295–308). The first nine used wired IP 10.24.16.57; the last three used Wi-Fi IP 10.24.17.57. DNS maps the endpoint to telemetry-sync.example, and supplied triage links it to powershell.exe PID 6124 and the recovered script fragment. This timing and correlation support high-confidence C2-like activity; TLS commands remain unreadable. One network-log annotation says the connection preceded quarantine, but its timestamp is 08:31:09 UTC (09:31:09 BST), seven seconds after the 09:31:02 BST wired-port quarantine. The PCAP shows the same flow start. This conflict remains unresolved and does not prove pre-quarantine traffic.

**Figure 5. Wireshark 4.2.2: display filter for the C2 endpoint 203.0.113.44.**

![Figure 5. Wireshark C2 endpoint filter and matching packets](../screenshots/Wireshark_C2_beacon_filter_report.png)

The file-sharing destination vaultshare-files.example resolves to 192.0.2.145. Three upload conversations are relevant:

| Session | BST interval | TCP payload bytes | Evidence |
|---|---|---:|---|
| VS-7781, wired | 09:13:17–09:17:02 | 32,505,856 | Upstream reset |
| VS-7782, wired | 09:17:18–09:19:07 | 16,143,832 | Resume header, FIN and proxy HTTP 200 |
| VS-7790, Wi-Fi | 09:34:11–09:34:44 | 2,097,152 | DLP reset/block |

The wired sessions total 48,649,688 bytes, matching the 09:20:05 BST DLP alert. EDR records a 48,371,944-byte archive; the 277,744-byte difference may reflect transport overhead or retransmissions. VS-7781 reset; resumed VS-7782 ended with FIN and proxy HTTP 200, supporting probable network/proxy completion. TLS encryption and the absence of a remote receipt/hash mean remote possession is unconfirmed. The first DLP alert was alert-only.

A later Wi-Fi attempt transferred 2,097,152 bytes before DLP reset it, showing wired-only quarantine was insufficient. The LAB-ENG07 alert was later linked to an approved test service; the legitimate supplier portal at 198.51.100.201 is separate from the phishing infrastructure.

| Finding | Supporting evidence | Interpretation and confidence |
|---|---|---|
| Sender mismatch | From differs from Return-Path/Reply-To; DMARC fail | Phishing indicator; high |
| Review-page sequence | HTML URL, DNS, Edge launch and ZIP download | Initial access route; high |
| Repeated TLS sessions | 12 sessions; mean 300.27-second interval; memory/DNS correlation | C2-like beaconing; high confidence, with TLS application data encrypted |
| Wired upload | 48,649,688 TCP payload bytes; resume marker, FIN and proxy HTTP 200 | Probable upload completion; remote file/hash not confirmed |
| Wi-Fi attempt | 2 MiB flow reset after wired quarantine | Initial isolation incomplete; high |
| PowerShell and task | Encoded command, process records and TelemetrySync task | Suspicious execution/persistence; high with timestamp/PID conflicts |
| Disk artefacts | Cached HTML, viewer ZIP, deleted entries and archive artefacts | Filesystem findings corroborated with memory and endpoint records |

**Figure 6. Wireshark 4.2.2: display filter for the upload destination 192.0.2.145.**

![Figure 6. Wireshark upload destination filter and matching TLS packets](../screenshots/Wireshark_upload_endpoint_filter_report.png)

**Figure 7. Wireshark 4.2.2: focused view of TCP stream 8, the first wired upload.**

![Figure 7. Wireshark packet list filtered to the first wired upload stream](../screenshots/Wireshark_upload_stream_8_report.png)

The focused stream contains 22,265 payload packets and 32,505,856 TCP payload bytes over about 225 seconds. Wireshark exposes packet metadata and direction; TLS application data remains encrypted.

**Figure 8. TShark 4.2.2: TCP conversation summary from the original PCAPNG.**

![Figure 8. TShark TCP conversation table showing the three upload conversations](../screenshots/TShark_tcp_conversations_report.png)

The independent conversation table identifies the two wired conversations and the later Wi-Fi attempt to the same destination. Its byte totals are cross-checked against the flow summary and DLP record.

### 4.3 Memory, Execution and Persistence

Supplied triage records show hidden, encoded powershell.exe PID 6124 starting at about 08:50 BST. The recovered command fragment contacts telemetry-sync.example, checks for SMR_Tender_2026-09-17.zip and sends it by HTTP PUT to vaultshare-files.example. This aligns with the repeated TLS sessions.

Five confidential files were accessed: NSAE_Tender_Pricing_v7.xlsx, WTG_Cable_Route_RevC.dwg, Risk_Register_Internal.xlsx, Bid_Strategy_Notes.docx and Supplier_Discount_Schedule.xlsx. A separate client-questions PDF is marked PUBLIC. EDR records a 48,371,944-byte ZIP (SHA-256 88b0f6d88be6e264f741728d8f0c60c3d0b581d3d50f5f9eaf2a2fa0a6c31f24).

TelemetrySync has a logon trigger and hidden PowerShell action for C:\\Users\\lpatel\\AppData\\Roaming\\sync.ps1, repeating every 15 minutes for four hours. The OneDrive Run entry is likely legitimate. The WmiPrvSE RWX heuristic maps to a signed EDR sensor plugin and is not proof of injection.

Examiner records differ on PowerShell start time (08:50:18/08:50:22 BST) and 7z PID (7884/6880). The network log supports PID 7884 at 09:09:12. The command line, process name, timestamp and archive artefact corroborate the archive-creation event.

**Figure 9. Volatility 3 memory artefact analysis: process, command-line and network findings.**

![Figure 9. Supplied Volatility 3 triage analysis showing process, command-line and socket findings](../screenshots/Volatility3_memory_analysis_report.png)

### 4.4 File and Disk Artefacts

The workstation image has an MBR signature of 55 AA and a type 0x0E FAT16 LBA partition beginning at sector 2048, with 512-byte sectors and volume label SMR_EVID26. Autopsy imported the image into a native case and completed ingest job 0. Its Data Source Integrity module returned SHA-256 `86642653e7260df019e0f137d665398f888e597a23ce8e54a2a3bd18918a9ed3`, matching the dataset manifest. Sleuth Kit independently confirmed the partition layout, FAT16 filesystem and file entries.

**Figure 10. Autopsy 4.23.1: native case open with the workstation data source registered.**

![Figure 10. Autopsy case and registered workstation data source](../screenshots/Autopsy_case_open_in_gui_report.png)

**Figure 11. Autopsy 4.23.1: File Types results opened by extension.**

![Figure 11. Autopsy File Types By Extension result listing](../screenshots/Autopsy_file_types_view_report.png)

The By Extension result view provides a second GUI route to locate and review file types generated during ingest. Candidate files were checked against the paths and names independently returned by Sleuth Kit.

**Figure 12. Autopsy 4.23.1: Deleted Files results opened to All.**

![Figure 12. Autopsy Deleted Files All result listing](../screenshots/Autopsy_deleted_files_view_report.png)

The populated Deleted Files listing was reviewed alongside the independent Sleuth Kit deleted-entry output. The deleted script marker is treated according to its recovered content and hash, rather than its filename alone.

Sleuth Kit lists a 282-byte cached Tender_Clarification_17Sep.html page (08:47:52 BST), a 417-byte viewer ZIP (08:49:10), deleted script and TelemetrySync task entries, and a 1,259-byte archive artefact (09:11:32). The cached HTML contains the same suspicious review URL as the email attachment.

**Figure 13. Sleuth Kit 4.15.0: recursive file listing from the workstation image.**

![Figure 13. Sleuth Kit fls output showing cached files, archive artefacts, deleted script and scheduled task](../screenshots/SleuthKit_file_listing_report.png)

**Figure 14. Sleuth Kit 4.15.0: deleted filesystem entries.**

![Figure 14. Sleuth Kit deleted-entry query showing YNC.PS1 and TelemetrySync](../screenshots/SleuthKit_deleted_entries_report.png)

The deleted script entry is named YNC.PS1 because its first character is missing. Its content calls itself an inert synthetic training artefact and has a different SHA-256 from the EDR quarantine hash; it is not the malicious script. The task XML points to sync.ps1, but its 08:51:02 timestamp differs from the 08:54:11 memory note. The 1,259-byte ZIP artefact is distinct from the 48,371,944-byte archive recorded by EDR; memory and endpoint records provide the archive's size, hash and five confidential filenames.



## Task 4 – Incident Response Evaluation

DLP was initially alert-only; the first wired upload had begun before the 09:20:05 BST alert. The 09:31 wired-port quarantine left Wi-Fi active, allowing a 2 MiB attempt until DLP reset it. PowerShell termination, script quarantine and task deletion occurred before memory acquisition, reducing volatile evidence. Later, sessions were revoked, the password reset and all-adapter EDR containment applied. Memory and NVMe images were subsequently acquired and verified; the NVMe image used a hardware write blocker. A hostname error was corrected by signed amendment, and a broad file-sharing block affecting a supplier portal was narrowed. Emergency rules need approval, time limits and rollback, consistent with ACPO principles [3] and NIST SP 800-61 Rev. 3 [2].

| Time (BST) | Action | Outcome and forensic impact | Evaluation |
|---|---|---|---|
| 09:20 | DLP high-severity alert | Alert-only; wired upload had already started | Block or hold unapproved archive uploads |
| 09:31 | Wired port quarantine | Wi-Fi remained active | Check every adapter before declaring isolation |
| 09:32–09:34 | Wi-Fi lease; 2 MiB attempt reset | Egress persisted until DLP reset | Verify containment using network telemetry |
| 09:38–09:40 | PowerShell terminated; script quarantined; task deleted | Volatile and persistence evidence altered before memory capture | Preserve artefacts first where safe |
| 09:43–09:48 | Sessions revoked, password reset, all-adapter EDR isolation | Full containment applied | Record identity and egress audit logs |
| 10:02–10:06 | Memory acquisition | Acquisition completed and hash verified after process and task remediation | Preserve volatile artefacts before remediation where safe |
| 10:28–11:41 | NVMe E01 imaging | Hardware write blocker; verification passed | Retain image and verification records |


Future responses should block unapproved archive uploads, verify every network interface and preserve memory, scripts and task definitions before remediation where safe. If containment cannot wait, record the reason, actions taken and evidence affected.


## Task 5 – Reporting and Reflection

### Consolidated timeline (BST)

| Time | Event | Main source |
|---|---|---|
| 08:44:58 | Supplier-themed email delivered | EML and mail log |
| 08:47:52–08:49:11 | HTML opened, Edge launched and viewer ZIP downloaded | EDR, DNS and proxy logs |
| 08:50:18–08:54:11 | Hidden PowerShell and TelemetrySync task recorded; source times differ | Memory notes and triage export |
| 09:09:12–09:11:33 | 7z archive process and EDR archive record | Network log and memory records |
| 09:13:17–09:19:07 | Two wired upload sessions; second proxy response 200 | PCAPNG and proxy log |
| 09:20:05–09:34:44 | DLP alert, wired quarantine, Wi-Fi renewal and 2 MiB attempt | DLP and incident logs |
| 09:38:17–09:48:01 | Process/task remediation, identity protection and all-adapter containment | EDR, identity and incident logs |
| 10:02:14–10:05:51 | Memory acquisition after remediation | Incident log |
| 10:28:11–11:41:22 | E01 acquisition and verification | Incident log |
| 12:08:15–12:18:33 | Broad file-sharing block affected supplier portal; rule narrowed | Incident log |

All times are BST (UTC+1). Network, proxy, DNS and DLP source times are UTC; the timeline is normalised without concealing source discrepancies.


### Conclusion, recommendations and reflection

### 7.1 Conclusion and Impact

The evidence supports a phishing-led compromise of WS-LPATEL, hidden PowerShell execution, periodic C2-like traffic, access to five confidential files, archive creation and an upload attempt. The two wired sessions and proxy HTTP 200 support probable upload completion at network/proxy level; the records do not establish remote retention of an identical archive. The later Wi-Fi attempt was reset. Exposed material could affect tender pricing, engineering, risk, bid strategy and supplier negotiations.

### 7.2 Recommendations

1. **Email/web:** enforce DMARC alignment; quarantine lookalike review domains and risky HTML/archive attachments.
2. **PowerShell:** restrict hidden/encoded execution; enable Script Block Logging, Module Logging and AMSI.
3. **DLP:** block or hold confidential archive uploads to unapproved services; retain proxy receipts.
4. **Isolation:** verify wired, Wi-Fi, VPN and secondary interfaces before declaring containment.
5. **Preservation:** retain scripts, task XML, hashes and volatile data before automated remediation where safe.
6. **Identity:** revoke sessions, reset credentials when indicated and enforce phishing-resistant MFA.
7. **Evidence:** synchronise clocks, record timezones, hash copies and document signed register amendments.
8. **Training:** rehearse multi-interface isolation, preservation decisions and confidence-based reporting.

### 7.3 Ethical and Legal Reflection

This synthetic case still requires proportionate collection, an approved purpose and legal basis, restricted access and retention, and exclusion of unrelated personal data. UK GDPR Article 5 principles include minimisation, accuracy, storage limitation, integrity and confidentiality; the Data Protection Act 2018 supplements the framework [4][5].

The report separates observed facts from interpretation and does not attribute intent. YNC.PS1 is an inert marker, not the EDR-quarantined script. Timestamp and PID differences are assessed against the network and incident records. The conclusion is probable network/proxy completion; remote retention of an identical archive is not established.



## References

[1] Kent, K., Chevalier, S., Grance, T. and Dang, H. (2006). *Guide to Integrating Forensic Techniques into Incident Response*. NIST Special Publication 800-86. https://doi.org/10.6028/NIST.SP.800-86

[2] Nelson, A., Rekhi, S., Souppaya, M. and Scarfone, K. (2025). *Incident Response Recommendations and Considerations for Cybersecurity Risk Management: A CSF 2.0 Community Profile*. NIST Special Publication 800-61 Revision 3. https://doi.org/10.6028/NIST.SP.800-61r3

[3] Association of Chief Police Officers (2012). *Good Practice Guide for Digital Evidence*, Version 5. College of Policing Library. https://library.college.police.uk/docs/acpo/digital-evidence-2012.pdf

[4] UK General Data Protection Regulation, Article 5, Principles relating to processing of personal data. https://www.legislation.gov.uk/eur/2016/679/article/5

[5] Data Protection Act 2018. https://www.legislation.gov.uk/ukpga/2018/12/contents

[6] NirSoft. (2026). *HashMyFiles v2.52*. Retrieved 4 December 2026, from https://www.nirsoft.net/utils/hash_my_files.html

[7] Mozilla. (2026). *Install Thunderbird on Linux*. Retrieved 4 December 2026, from https://support.mozilla.org/en-US/kb/installing-thunderbird-linux

<!-- CPS6004 final portfolio source; generated Word/PDF files are built from this file. -->
