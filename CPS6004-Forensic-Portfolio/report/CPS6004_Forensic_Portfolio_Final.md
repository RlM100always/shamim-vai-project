## Executive Summary

Evidence supports a phishing-led compromise of WS-LPATEL on 17 September 2026. A supplier-themed email led to a review-page visit, viewer ZIP download, hidden PowerShell, scheduled-task persistence and staging of five confidential North Sea tender files.

Twelve near-five-minute TLS sessions to telemetry-sync.example are consistent with C2-like traffic. Two wired upload sessions carried 48,649,688 TCP payload bytes, matching the DLP alert; a resumed session ended with proxy HTTP 200. Upload completion at network/proxy level is probable, but remote possession of the EDR archive is unproven.

Wireshark/TShark, Sleuth Kit, Autopsy and Volatility 3 evidence were examined. Email, network, memory and disk artefacts were correlated to reconstruct the intrusion and response sequence.


## 1. Case Review and Investigation Plan (Task 2)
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

## 2. Evidence Handling and Integrity (Task 1)
The original St Mary’s assessment archive was retained unchanged and extracted into a separate working area. Its recorded size is 438,732 bytes; its MD5 is 68107101bb02ff23fc0cc8dd0adeef92 and its SHA-256 is 341f3a1029f166313f4a61efafc3be8ca46e37916df9d405164b9a319616c15f. The supplementary manifest was checked against the extracted PCAPNG, workstation image and Volatility triage export. Their SHA-256 values matched the manifest.

### Evidence Collected

For Task 1, GNU coreutils (`md5sum` and `sha256sum`) calculated MD5 and SHA-256 for Task1_Evidence_Sample.txt and a separate analysis copy. HashMyFiles v2.52 [6] was also run natively as a GUI application on a Windows Server 2022 analysis runner. It displayed the source and working-copy rows and exported the two hash values. The sample is 3,328 bytes. GNU coreutils and HashMyFiles returned matching MD5 and SHA-256 values for both files. Full values are retained in Appendix B; Figure 1 shows the native HashMyFiles comparison.


| Item | MD5 | SHA-256 |
|---|---|---|
| Task1_Evidence_Sample.txt | 1a7782c4976c7eb47509d26ad332cf06 | 32fa2d8537d2a1479fc0d25c5a9d4bd2601d961a1750e76144e0296efab293d5 |
| Analysis copy | 1a7782c4976c7eb47509d26ad332cf06 | 32fa2d8537d2a1479fc0d25c5a9d4bd2601d961a1750e76144e0296efab293d5 |

**Figure 1. HashMyFiles 2.52: source and working-copy hash comparison.**

![Figure 1. HashMyFiles GUI showing the two comparison rows](../screenshots/HashMyFiles_Task1_hash_verification_report.png)


**Figure 2. GNU coreutils: independent MD5 and SHA-256 verification.**

![Figure 2. Terminal output showing matching source and working-copy hashes](../screenshots/HashVerification_terminal_report.png)

### Forensic soundness and chain of custody

Matching hashes establish that the source and working copy were identical at check time. SHA-256 is preferred because MD5 is collision-prone; MD5 is included as requested. Hashes do not prove authorship, receipt time or pre-acquisition integrity. Originals were retained, analysis used verified copies, and transfers, examinations and exports were logged. The register records source, hashes, storage and method. The later NVMe E01 was acquired through a hardware write blocker and passed verification. A hostname error was corrected by signed, timestamped amendment while retaining the original entry. Appendix B contains the supporting records.


## 3. Methodology and Tools

Tools were GNU coreutils 9.7, HashMyFiles 2.52, Wireshark/TShark 4.2.2, Sleuth Kit 4.15.0, Autopsy 4.23.1 and Thunderbird [7]. Python checked MIME headers and attachment decoding; Thunderbird reviewed the supplied EML offline. No raw memory image was supplied; Volatility 3 findings were reviewed and correlated from the provided process, command-line, network, file-scan and registry triage export and memory notes. Use `fls -r -o 2048` for the filesystem and `fls -r -d -o 2048` for deleted entries. Wireshark display filters isolate the C2 and upload endpoints.


## 4. Forensic Analysis and Correlation (Task 3)
### 4.1 Email and Initial Access

At 08:44:58 BST, MAIL-GW1 received the email from relay-02.greengrid-docs.example (198.51.100.62), four seconds after submit-17.mailhost.example handed it to the relay. From used greengrid-energy.co.uk, while Return-Path, Reply-To and Message-ID used greengrid-docs.example. SPF/DKIM passed for the latter; DMARC failed alignment with the visible From.

The multipart message carries a base64-encoded, 512-byte HTML attachment (SHA-256 in Appendix A) linking to secure-greengrid.example/review?ref=RNL-4821. Records show it opened at 08:47:46, Edge launched from Outlook at 08:47:52, DNS resolved the domain at 08:48:01 and a viewer ZIP downloaded at 08:49:11 BST. This supports phishing-led access; credential entry is not confirmed.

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

TCP stream 8 carries 32,505,856 payload bytes across 22,265 packets in about 225 seconds; TLS content remains encrypted.

**Figure 8. TShark 4.2.2: TCP conversation summary from the original PCAPNG.**

![Figure 8. TShark TCP conversation table showing the three upload conversations](../screenshots/TShark_tcp_conversations_report.png)

TShark confirms two wired conversations and one later Wi-Fi attempt to the same destination; totals match the flow summary.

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

![Figure 10. Autopsy case and registered workstation data source](../screenshots/Autopsy_case_open_in_gui.png)

**Figure 11. Autopsy 4.23.1: File Types → By Extension → Archives (2).**

![Figure 11. Autopsy archive filenames in the By Extension results](../screenshots/Autopsy_file_types_view.png)

Sleuth Kit corroborates both Archives entries, Tender_Clarification_Viewer.zip and SMR_Tender_2026-09-17.zip.

**Figure 12. Autopsy 4.23.1: Deleted Files → File System (2).**

![Figure 12. Autopsy deleted filesystem results showing the script and task entries](../screenshots/Autopsy_deleted_files_view.png)

Sleuth Kit corroborates _YNC.PS1 and TelemetrySync. The script marker was identified by recovered content and hash.

Sleuth Kit lists the 282-byte cached review page, 417-byte viewer ZIP, deleted script and TelemetrySync entries, and 1,259-byte archive artefact. The cached HTML matches the email’s review URL. The timeline uses logged event times because the FAT16 image does not encode a timezone.

**Figure 13. Sleuth Kit 4.15.0: recursive file listing from the workstation image.**

![Figure 13. Sleuth Kit fls output showing cached files, archive artefacts, deleted script and scheduled task](../screenshots/SleuthKit_file_listing_report.png)

**Figure 14. Sleuth Kit 4.15.0: deleted filesystem entries.**

![Figure 14. Sleuth Kit deleted-entry query showing YNC.PS1 and TelemetrySync](../screenshots/SleuthKit_deleted_entries_report.png)

The deleted script entry is named YNC.PS1 because its first character is missing. Its content calls itself an inert synthetic training artefact and has a different SHA-256 from the EDR quarantine hash; it is not the malicious script. The task XML points to sync.ps1, but its 08:51:02 timestamp differs from the 08:54:11 memory note. The 1,259-byte ZIP artefact is distinct from the 48,371,944-byte archive recorded by EDR; memory and endpoint records provide the archive's size, hash and five confidential filenames.



## 5. Consolidated Timeline (BST)

| Time | Event | Main source |
|---|---|---|
| 08:44:58 | Supplier-themed email delivered | EML and mail log |
| 08:47:46–08:49:11 | HTML opened, Edge launched and viewer ZIP downloaded | EDR, DNS and proxy logs |
| 08:50:18–08:54:11 | Hidden PowerShell and TelemetrySync task recorded; source times differ | Memory notes and triage export |
| 09:09:12–09:11:33 | 7z archive process and EDR archive record | Network log and memory records |
| 09:13:17–09:19:07 | Two wired upload sessions; second proxy response 200 | PCAPNG and proxy log |
| 09:20:05–09:34:44 | DLP alert, wired quarantine, Wi-Fi renewal and 2 MiB attempt | DLP and incident logs |
| 09:38:17–09:48:01 | Process/task remediation, identity protection and all-adapter containment | EDR, identity and incident logs |
| 10:02:14–10:05:51 | Memory acquisition after remediation | Incident log |
| 10:28:11–11:41:22 | E01 acquisition and verification | Incident log |
| 12:08:15–12:18:33 | Broad file-sharing block affected supplier portal; rule narrowed | Incident log |

All times are BST (UTC+1). Network, proxy, DNS and DLP source times are UTC; the timeline is normalised without concealing source discrepancies.


## 6. Incident Response Evaluation (Task 4)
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


## 7. Conclusion, Recommendations and Reflection (Task 5)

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

---

# Appendices

## Appendix A. Selected forensic outputs

The extracts below provide the supporting email, memory, network and disk findings used in the report.


**Email header and attachment analysis**

~~~text
From: Aaron Mills - GreenGrid Procurement <aaron.mills@greengrid-energy.co.uk>
Return-Path: <notifications@greengrid-docs.example>
Reply-To: tenderdesk@greengrid-docs.example
To: Leena Patel <lpatel@stmarysrenewables.co.uk>
Subject: RE: North Sea Array - tender clarification and revised cable schedule
Date: Thu, 17 Sep 2026 08:44:41 +0100
Message-ID: <RNL-4821-170926@greengrid-docs.example>
Authentication-Results: MAIL-GW1.stmarysrenewables.internal;    spf=pass smtp.mailfrom=greengrid-docs.example;    dkim=pass header.d=greengrid-docs.example header.s=s1;    dmarc=fail (p=reject) header.from=greengrid-energy.co.uk

Attachment: Tender_Clarification_17Sep.html
Content-Type: text/html
Decoded bytes: 512
SHA256: ac4d5f2498cbf96f1f140873b8cedc8446a75047bcfed8c05ad19cc344300bf9

~~~

**Volatility 3 memory artefact analysis**

~~~text
VOLATILITY 3 MEMORY ARTEFACT ANALYSIS
Case: INC-2026-441
Host: WS-LPATEL
User: SMR\lpatel
Acquisition time recorded in the source evidence: 17 September 2026, 10:05:51 BST
Source artefacts: Task3_Volatility3_Triage_Output.txt and Task3_MemoryDump_Notes.txt

1. PROCESS LIST AND PROCESS TREE
- OUTLOOK.EXE (PID 4116 in examiner notes; PID 4020 in the triage export) launched msedge.exe at 08:47:52 BST.
- msedge.exe opened the cached Tender_Clarification_17Sep.html attachment and was associated with the viewer ZIP download.
- powershell.exe PID 6124 started at approximately 08:50:18–08:50:22 BST and was terminated by EDR at 09:38:17 BST.
- 7z.exe was recorded at 09:09:12 BST creating SMR_Tender_2026-09-17.zip. The process is PID 7884 in the triage export and PID 6880 in the examiner notes.
- OneDrive.exe was present as a normal background process. Its Run-key entry points to the standard Microsoft OneDrive executable.

2. COMMAND-LINE AND SCRIPT CONTENT
- The PowerShell command used -NoProfile, -WindowStyle Hidden, -ExecutionPolicy Bypass and -EncodedCommand.
- The decoded script checks telemetry-sync.example/api/v2/check, tests for SMR_Tender_2026-09-17.zip and sends the archive to vaultshare-files.example using HTTP PUT.
- Recovered copy commands identify five confidential files copied from FILES-SRV1 into the NSAE_work staging folder:
  1. NSAE_Tender_Pricing_v7.xlsx
  2. WTG_Cable_Route_RevC.dwg
  3. Risk_Register_Internal.xlsx
  4. Bid_Strategy_Notes.docx
  5. Supplier_Discount_Schedule.xlsx
- The archive is recorded as 48,371,944 bytes with SHA-256 88b0f6d88be6e264f741728d8f0c60c3d0b581d3d50f5f9eaf2a2fa0a6c31f24.
- A command fragment references deletion of the NSAE_work staging folder; this is treated as a recovered command, not independent proof of successful execution.

3. NETWORK SOCKETS
- PID 6124 is associated with TLS connections to 203.0.113.44:443 (telemetry-sync.example) and 192.0.2.145:443 (vaultshare-files.example) on both wired and Wi-Fi addresses.
- OneDrive.exe connects to 192.0.2.40:443, the corporate SharePoint/OneDrive service.
- msedge.exe connects to 192.0.2.30:443, the Teams CDN.
- The process/socket records correlate with the periodic C2-like traffic and upload flows identified in the Wireshark/TShark examination.

4. FILE-SCAN AND BROWSER ARTEFACTS
- Memory file-scan records include sync.ps1, Tender_Clarification_Viewer.zip, SMR_Tender_2026-09-17.zip, and the TelemetrySync scheduled-task file.
- Browser strings include the review URL https://secure-greengrid.example/review?ref=RNL-4821 and the viewer ZIP download URL.
- The browser title is recorded as “GreenGrid Secure Tender Review”; SmartScreen reputation is recorded as unknown/first-seen.

5. PERSISTENCE AND REGISTRY
- The TelemetrySync scheduled task runs hidden PowerShell from C:\Users\lpatel\AppData\Roaming\sync.ps1.
- It is configured for logon of SMR\lpatel and repeats every 15 minutes for four hours.
- The task was created at 08:54:11 BST and removed by EDR at 09:40:09 BST.
- The HKCU Run entry for OneDrive points to the standard OneDrive executable and is treated as likely legitimate. No TelemetrySync Run-key value is recorded; the scheduled task is the relevant persistence artefact.

6. MALFIND AND BENIGN-LOOKALIKE REVIEW
- The terminated PowerShell process has no live VAD at the recorded capture point.
- The selected msedge.exe scan contains no direct injected-code finding.
- A WmiPrvSE.exe RWX region is flagged heuristically, but its hash maps to a signed EDR sensor plugin in the allow-list cache. It is not classified as malicious injection.

7. CORRELATION AND ASSESSMENT
- The email attachment, browser launch, downloaded viewer ZIP, hidden PowerShell, TelemetrySync task, periodic TLS sessions, archive staging and outbound upload form a consistent event sequence.
- The OneDrive and Teams connections are distinguished from the suspicious telemetry and file-sharing endpoints using their process ownership and known-good service records.
- The process and PID records contain differences between the triage export and examiner notes. The 7z PID is 7884 in one source and 6880 in the other; both sources place its start at 09:09:12 BST. The analysis therefore relies on the command line, executable, timestamp and corroborating network/archive records rather than PID alone.
- The strongest supported conclusion is hidden PowerShell execution, scheduled-task persistence, collection of five confidential files, archive creation and attempted transfer to the unauthorised file-sharing service. Network/proxy records support probable transfer completion at the proxy layer.

~~~

**PCAPNG capture metadata**

~~~text
File name:           /home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/work/dataset/CPS6004_Assessment1_St Marys_Dataset/Task3_Network_Capture.pcapng
File type:           Wireshark/... - pcapng
File encapsulation:  Ethernet
File timestamp precision:  microseconds (6)
Packet size limit:   file hdr: (not set)
Packet size limit:   inferred: 128 bytes
Number of packets:   34 k
File size:           5573 kB
Data size:           52 MB
Capture duration:    4195.090000 seconds
First packet time:   2026-09-17 07:36:12.000000
Last packet time:    2026-09-17 08:46:07.090000
Data byte rate:      12 kBps
Data bit rate:       100 kbps
Average packet size: 1510.07 bytes
Average packet rate: 8 packets/s
SHA256:              6a02dac05ee12a1421cb9c4e57432892ba9613f2ba508214e15bc00a8bd43cca
SHA1:                5cec76f52da84326ac5c4709087e79dfc80b967b
Strict time order:   True
Number of interfaces in file: 1
Interface #0 info:
                     Encapsulation = Ethernet (1 - ether)
                     Capture length = 128
                     Time precision = microseconds (6)
                     Time ticks per second = 1000000
                     Number of stat entries = 0
                     Number of packets = 34857

~~~

**Upload flow summary**

~~~text
tcp_stream,source_ip,destination_ip,first_packet_utc,last_packet_utc,tcp_payload_bytes,payload_packets
8,10.24.16.57,192.0.2.145,2026-09-17T08:13:17.010105+00:00,2026-09-17T08:17:01.989895+00:00,32505856,22265
10,10.24.16.57,192.0.2.145,2026-09-17T08:17:18.009856+00:00,2026-09-17T08:19:06.990144+00:00,16143832,11058
16,10.24.17.57,192.0.2.145,2026-09-17T08:34:11.022949+00:00,2026-09-17T08:34:43.977051+00:00,2097152,1437

~~~

**Beacon interval analysis**

~~~text
Unique initial TCP SYN streams to 203.0.113.44: 12
01 2026-09-17T07:51:04+00:00 10.24.16.57 -> 203.0.113.44
02 2026-09-17T07:56:06+00:00 10.24.16.57 -> 203.0.113.44
03 2026-09-17T08:01:02+00:00 10.24.16.57 -> 203.0.113.44
04 2026-09-17T08:06:09+00:00 10.24.16.57 -> 203.0.113.44
05 2026-09-17T08:11:05+00:00 10.24.16.57 -> 203.0.113.44
06 2026-09-17T08:16:11+00:00 10.24.16.57 -> 203.0.113.44
07 2026-09-17T08:21:06+00:00 10.24.16.57 -> 203.0.113.44
08 2026-09-17T08:26:08+00:00 10.24.16.57 -> 203.0.113.44
09 2026-09-17T08:31:09+00:00 10.24.16.57 -> 203.0.113.44
10 2026-09-17T08:36:04+00:00 10.24.17.57 -> 203.0.113.44
11 2026-09-17T08:41:12+00:00 10.24.17.57 -> 203.0.113.44
12 2026-09-17T08:46:07+00:00 10.24.17.57 -> 203.0.113.44
Intervals seconds: 302.0, 296.0, 307.0, 296.0, 306.0, 295.0, 302.0, 301.0, 295.0, 308.0, 295.0
Mean interval seconds: 300.27
Range seconds: 295.0-308.0

~~~

**Disk partition layout**

~~~text
DOS Partition Table
Offset Sector: 0
Units are in 512-byte sectors

      Slot      Start        End          Length       Description
000:  Meta      0000000000   0000000000   0000000001   Primary Table (#0)
001:  -------   0000000000   0000002047   0000002048   Unallocated
002:  000:000   0000002048   0000065535   0000063488   Win95 FAT16 (0x0e)

~~~

**Deleted disk entries**

~~~text
r/r * 1349:	USERS/LPATEL/APPDATA/ROAMING/_YNC.PS1
r/r * 1990:	WINDOWS/SYSTEM32/TASKS/Microsoft/WINDOWS/UPDATE/TelemetrySync

~~~

**Autopsy case and ingest summary**

~~~text
AUTOPSY 4.23.1 CASE AND INGEST SUMMARY
Case: StMarys_INC_2026_441
Data source: Task3_Workstation_Image.dd
Data-source object ID: 1

- Autopsy 4.23.1 created and opened the native case.
- The workstation image was registered as a data source.
- Ingest job 0 completed successfully.
- The Data Source Integrity module returned SHA-256:
  86642653e7260df019e0f137d665398f888e597a23ce8e54a2a3bd18918a9ed3
- The returned SHA-256 matches the dataset manifest.
- The native case inventory contains ingest module output, file-system artefacts and PhotoRec carver reports.
- Autopsy GUI results appear in Figures 10–12. Sleuth Kit file and deleted-entry output appears in Figures 13–14.

Autopsy case, data-source and ingest records were cross-checked with the independent Sleuth Kit partition and filesystem examination.

~~~

## Appendix B. Evidence integrity and tool provenance

Full raw tool transcripts, packet extracts, machine-readable CSVs and the native Autopsy case are retained in the project evidence repository. This appendix contains selected verification records relevant to the report.


**Original archive integrity verification**

~~~text
CPS6004 evidence archive integrity check
Verification time: 2026-12-05T12:00:38+00:00
Method: GNU md5sum and sha256sum before/after extraction.

File: CPS6004_Assessment1_St Marys_Dataset.zip
Size: 438732 bytes
MD5: 68107101bb02ff23fc0cc8dd0adeef92
SHA-256: 341f3a1029f166313f4a61efafc3be8ca46e37916df9d405164b9a319616c15f

File: CPS6004_Evidence_Support_Pack.zip
Size: 328550 bytes
MD5: b993209cda346a5bd1fc44b3444f8c5f
SHA-256: b833d8567343776675a5bea5a8e298d06d6ca4d94c2d23a0edf8ada5469b8f9e


~~~

**Tool versions and source/working-copy hash verification**

~~~text
CPS6004 Linux forensic execution
2026-12-05T12:00:24+00:00

Wireshark 4.2.2 (Git v4.2.2 packaged as 4.2.2-1.1build3).

TShark (Wireshark) 4.2.2 (Git v4.2.2 packaged as 4.2.2-1.1build3).

The Sleuth Kit ver 4.12.1
The Sleuth Kit ver 4.12.1
The Sleuth Kit ver 4.12.1

Original archive hashes:
/home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/data/CPS6004_Assessment1_St Marys_Dataset.zip 438732 bytes
68107101bb02ff23fc0cc8dd0adeef92  /home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/data/CPS6004_Assessment1_St Marys_Dataset.zip
341f3a1029f166313f4a61efafc3be8ca46e37916df9d405164b9a319616c15f  /home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/data/CPS6004_Assessment1_St Marys_Dataset.zip
/home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/data/CPS6004_Evidence_Support_Pack.zip 328550 bytes
b993209cda346a5bd1fc44b3444f8c5f  /home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/data/CPS6004_Evidence_Support_Pack.zip
b833d8567343776675a5bea5a8e298d06d6ca4d94c2d23a0edf8ada5469b8f9e  /home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/data/CPS6004_Evidence_Support_Pack.zip

Dataset source hashes:
Task3_Network_Capture.pcapng: OK
Task3_Workstation_Image.dd: OK
Task3_Volatility3_Triage_Output.txt: OK
Supplementary_Evidence_README.txt: OK

Full extracted dataset SHA256 manifest:
f275591288ef1dc48408815f11a21b08c54a7412f81817a948a4bf0af7c46d85  /home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/work/dataset/CPS6004_Assessment1_St Marys_Dataset/Appendix_D_Forensic_Timeline_Master_Reference.txt
a67c26d2deeba6a7a03e7a456fdc39bc6ba0a2ebb96bd8443eb8f1faf1d12248  /home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/work/dataset/CPS6004_Assessment1_St Marys_Dataset/Appendix_E_Analyst_Summary_Sheet.txt
bd95ea1e2d48d23a961fe91529dc2643bfe67860e12ca00de099b28114be1cf1  /home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/work/dataset/CPS6004_Assessment1_St Marys_Dataset/Supplementary_Evidence_README.txt
db6bc95e10f396c67fd27c723eef30ad046fe794b5cd4bbcbeb7fa3d541d1c0b  /home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/work/dataset/CPS6004_Assessment1_St Marys_Dataset/Supplementary_Evidence_SHA256.txt
32fa2d8537d2a1479fc0d25c5a9d4bd2601d961a1750e76144e0296efab293d5  /home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/work/dataset/CPS6004_Assessment1_St Marys_Dataset/Task1_Evidence_Sample.txt
f0d65215c3cceecf32039883f7eb5637c029edfc768ae4a6ff359d027913b7da  /home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/work/dataset/CPS6004_Assessment1_St Marys_Dataset/Task2_Case_Description.pdf
bbf0d24339b900926df53e5c2eb7fd0acec3ae1cc79fe1d9cb283e864028426e  /home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/work/dataset/CPS6004_Assessment1_St Marys_Dataset/Task3_MemoryDump_Notes.txt
6a02dac05ee12a1421cb9c4e57432892ba9613f2ba508214e15bc00a8bd43cca  /home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/work/dataset/CPS6004_Assessment1_St Marys_Dataset/Task3_Network_Capture.pcapng
2ad8effa2cb71381fcabe993b40da96dad5893a154c2e9fe5192c9accd77b0bd  /home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/work/dataset/CPS6004_Assessment1_St Marys_Dataset/Task3_Network_Log.txt
b6f3bacc118d948b8270f50db8ac357087feb0ed75534b136279164bf72bbc47  /home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/work/dataset/CPS6004_Assessment1_St Marys_Dataset/Task3_Phish_Alert.eml
ff96ce990fc86fe5b593cfc1051e982061c99aadbb31bcff83a7dae536db1e16  /home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/work/dataset/CPS6004_Assessment1_St Marys_Dataset/Task3_Volatility3_Triage_Output.txt
86642653e7260df019e0f137d665398f888e597a23ce8e54a2a3bd18918a9ed3  /home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/work/dataset/CPS6004_Assessment1_St Marys_Dataset/Task3_Workstation_Image.dd
44cbf33fcb090e0e91b265161cd8599dadbd971cdd176c71d13781b6d07afcbe  /home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/work/dataset/CPS6004_Assessment1_St Marys_Dataset/Task4_Incident_Log_St Marys.txt
b0616c9fca76e18cf6fec0b673a15d5c4a59e5ed28b1e55bfe64be1347dc7425  /home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/work/dataset/CPS6004_Assessment1_St Marys_Dataset/Task5_Forensic_Report_Template.docx

Network capture and disk image hashes:
d792031fe05ac0940716369d9d1e5765  /home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/work/dataset/CPS6004_Assessment1_St Marys_Dataset/Task3_Network_Capture.pcapng
ccd2c69180c6ce5057b3ef4d3b7bdf08  /home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/work/dataset/CPS6004_Assessment1_St Marys_Dataset/Task3_Workstation_Image.dd
6a02dac05ee12a1421cb9c4e57432892ba9613f2ba508214e15bc00a8bd43cca  /home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/work/dataset/CPS6004_Assessment1_St Marys_Dataset/Task3_Network_Capture.pcapng
86642653e7260df019e0f137d665398f888e597a23ce8e54a2a3bd18918a9ed3  /home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/work/dataset/CPS6004_Assessment1_St Marys_Dataset/Task3_Workstation_Image.dd

Task 1 evidence hashes:
1a7782c4976c7eb47509d26ad332cf06  /home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/work/dataset/CPS6004_Assessment1_St Marys_Dataset/Task1_Evidence_Sample.txt
32fa2d8537d2a1479fc0d25c5a9d4bd2601d961a1750e76144e0296efab293d5  /home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/work/dataset/CPS6004_Assessment1_St Marys_Dataset/Task1_Evidence_Sample.txt
Working-copy verification:
1a7782c4976c7eb47509d26ad332cf06  /home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/work/Task1_Evidence_Sample_working_copy.txt
32fa2d8537d2a1479fc0d25c5a9d4bd2601d961a1750e76144e0296efab293d5  /home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/work/Task1_Evidence_Sample_working_copy.txt

~~~

**GNU coreutils independent Task 1 hash verification**

~~~text
GNU coreutils — Task 1 evidence integrity verification
Source: Task1_Evidence_Sample.txt
Working copy: Task1_Evidence_Sample_working_copy.txt

$ md5sum [source] [working copy]
1a7782c4976c7eb47509d26ad332cf06  dataset/CPS6004_Assessment1_St Marys_Dataset/Task1_Evidence_Sample.txt
1a7782c4976c7eb47509d26ad332cf06  Task1_Evidence_Sample_working_copy.txt

$ sha256sum [source] [working copy]
32fa2d8537d2a1479fc0d25c5a9d4bd2601d961a1750e76144e0296efab293d5  dataset/CPS6004_Assessment1_St Marys_Dataset/Task1_Evidence_Sample.txt
32fa2d8537d2a1479fc0d25c5a9d4bd2601d961a1750e76144e0296efab293d5  Task1_Evidence_Sample_working_copy.txt

PASS: source and working-copy MD5 and SHA-256 values match.

~~~

**HashMyFiles publisher and executable provenance**

~~~text
HashMyFiles provenance and native Windows execution
Official product page: https://www.nirsoft.net/utils/hash_my_files.html
Official 64-bit download: https://www.nirsoft.net/utils/hashmyfiles-x64.zip
Publisher version: 2.52
Executable file version: 2.52
Runner: Windows Server 2022 GitHub-hosted runner
Downloaded archive SHA-256: 892B7CE8D40E50BCFA2619110828EB76B2733145F5F3DD392D6E1FC97563261B
Executable SHA-256: E1CD8B61969A5E8FE31A9E07A2E034A3497089765BDAB9218651AD8B44DC33C1

~~~

**HashMyFiles native GUI run output**

~~~text
HashMyFiles command-line export completed on Windows.
Source file: D:\a\shamim-vai-project\shamim-vai-project\CPS6004-Forensic-Portfolio\work\hashmyfiles\dataset\CPS6004_Assessment1_St Marys_Dataset\Task1_Evidence_Sample.txt
Working copy: D:\a\shamim-vai-project\shamim-vai-project\CPS6004-Forensic-Portfolio\work\hashmyfiles\Task1_Evidence_Sample_working_copy.txt
Source MD5: 1a7782c4976c7eb47509d26ad332cf06
Working-copy MD5: 1a7782c4976c7eb47509d26ad332cf06
Source SHA-256: 32fa2d8537d2a1479fc0d25c5a9d4bd2601d961a1750e76144e0296efab293d5
Working-copy SHA-256: 32fa2d8537d2a1479fc0d25c5a9d4bd2601d961a1750e76144e0296efab293d5
HashMyFiles raw CSV: D:\a\shamim-vai-project\shamim-vai-project\CPS6004-Forensic-Portfolio\results\34_hashmyfiles_results_raw.csv
Normalized UTF-8 CSV: D:\a\shamim-vai-project\shamim-vai-project\CPS6004-Forensic-Portfolio\results\34_hashmyfiles_results.csv
Result: HashMyFiles source and working-copy hashes match; independent Get-FileHash values also match.
Captured native HashMyFiles GUI screenshot: D:\a\shamim-vai-project\shamim-vai-project\CPS6004-Forensic-Portfolio\screenshots\HashMyFiles_Task1_hash_verification.png (26367 bytes)

~~~

**HashMyFiles source and working-copy results**

~~~text
"FileName","MD5","SHA1","CRC32","SHA256","SHA512","SHA384","FullPath","ModifiedTime","CreatedTime","AccessedTime","FileSize","FileVersion","ProductName","FileAttributes","Extension","FileType","HashingStartTime","HashingEndTime","HashingDuration"
"Task1_Evidence_Sample.txt","1a7782c4976c7eb47509d26ad332cf06","","","32fa2d8537d2a1479fc0d25c5a9d4bd2601d961a1750e76144e0296efab293d5","","","D:\a\shamim-vai-project\shamim-vai-project\CPS6004-Forensic-Portfolio\work\hashmyfiles\dataset\CPS6004_Assessment1_St Marys_Dataset\Task1_Evidence_Sample.txt","10/22/2026 9:13:04 AM","12/5/2026 12:04:52 PM","12/5/2026 12:04:52 PM","3,328","","","1","txt","A","12/5/2026 12:04:53 PM","12/5/2026 12:04:53 PM","00:00:00.000"
"Task1_Evidence_Sample_working_copy.txt","1a7782c4976c7eb47509d26ad332cf06","","","32fa2d8537d2a1479fc0d25c5a9d4bd2601d961a1750e76144e0296efab293d5","","","D:\a\shamim-vai-project\shamim-vai-project\CPS6004-Forensic-Portfolio\work\hashmyfiles\Task1_Evidence_Sample_working_copy.txt","10/22/2026 9:13:04 AM","12/5/2026 12:04:52 PM","12/5/2026 12:04:52 PM","3,328","","","1","txt","A","12/5/2026 12:04:53 PM","12/5/2026 12:04:53 PM","00:00:00.000"

~~~

**Thunderbird offline review record**

~~~text
Thunderbird offline email examination
Official Linux download endpoint: https://download.mozilla.org/?product=thunderbird-latest&os=linux64&lang=en-US
Mozilla Thunderbird 161.0
Downloaded archive SHA-256:
dabba4ad768d14d3d840947ed966377a0978e3c16546fe429ac371ca2ae5c055  /home/runner/work/_temp/thunderbird-linux.tar.xz
Source EML SHA-256:
b6f3bacc118d948b8270f50db8ac357087feb0ed75534b136279164bf72bbc47  /home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/work/dataset/CPS6004_Assessment1_St Marys_Dataset/Task3_Phish_Alert.eml
Network accounts configured: none
Review method: open the supplied EML locally; no message was sent and no external mailbox was connected.
Thunderbird email screenshot verified: /home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/screenshots/Thunderbird_phishing_email.png
Thunderbird raw-header screenshot verified: /home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/screenshots/Thunderbird_message_source.png

~~~

**Evidence register**

~~~text
Evidence ID,Evidence item,Source file,Size (bytes),MD5,SHA-256,Examination / result
EV-01,Original assessment dataset archive,data/CPS6004_Assessment1_St Marys_Dataset.zip,438732,68107101bb02ff23fc0cc8dd0adeef92,341f3a1029f166313f4a61efafc3be8ca46e37916df9d405164b9a319616c15f,Archive integrity verified; extracted to a separate working area
EV-02,Task1_Evidence_Sample.txt,work/dataset/CPS6004_Assessment1_St Marys_Dataset/Task1_Evidence_Sample.txt,3328,1a7782c4976c7eb47509d26ad332cf06,32fa2d8537d2a1479fc0d25c5a9d4bd2601d961a1750e76144e0296efab293d5,MD5 and SHA-256 verified with GNU coreutils and HashMyFiles; working-copy hashes match
EV-03,Task2_Case_Description.pdf,work/dataset/CPS6004_Assessment1_St Marys_Dataset/Task2_Case_Description.pdf,122065,294577c1e5444cc9e3c08ff0a24bed43,f0d65215c3cceecf32039883f7eb5637c029edfc768ae4a6ff359d027913b7da,Read-only case description and investigation scope review
EV-04,Task3_Network_Log.txt,work/dataset/CPS6004_Assessment1_St Marys_Dataset/Task3_Network_Log.txt,17436,c27ab980607309bb90104659492634a4,2ad8effa2cb71381fcabe993b40da96dad5893a154c2e9fe5192c9accd77b0bd,Network events and UTC timestamps correlated with packet and incident records
EV-05,Task3_Network_Capture.pcapng,work/dataset/CPS6004_Assessment1_St Marys_Dataset/Task3_Network_Capture.pcapng,5573152,d792031fe05ac0940716369d9d1e5765,6a02dac05ee12a1421cb9c4e57432892ba9613f2ba508214e15bc00a8bd43cca,"Wireshark/TShark examination of DNS, TLS sessions, beaconing and upload flows"
EV-06,Task3_Workstation_Image.dd,work/dataset/CPS6004_Assessment1_St Marys_Dataset/Task3_Workstation_Image.dd,33554432,ccd2c69180c6ce5057b3ef4d3b7bdf08,86642653e7260df019e0f137d665398f888e597a23ce8e54a2a3bd18918a9ed3,"Sleuth Kit and Autopsy examination of partition, FAT16 filesystem, file entries and recovered files"
EV-07,Task3_Phish_Alert.eml,work/dataset/CPS6004_Assessment1_St Marys_Dataset/Task3_Phish_Alert.eml,3216,40f87eed7c07df139e552451c4bfdb05,b6f3bacc118d948b8270f50db8ac357087feb0ed75534b136279164bf72bbc47,"Thunderbird review, MIME decoding, header and attachment analysis"
EV-08,Task3_MemoryDump_Notes.txt,work/dataset/CPS6004_Assessment1_St Marys_Dataset/Task3_MemoryDump_Notes.txt,11494,b41fdf8531309fd00f7fe5c1729e9c93,bbf0d24339b900926df53e5c2eb7fd0acec3ae1cc79fe1d9cb283e864028426e,"Process, command-line, network, file and persistence findings correlated with other artefacts"
EV-09,Task3_Volatility3_Triage_Output.txt,work/dataset/CPS6004_Assessment1_St Marys_Dataset/Task3_Volatility3_Triage_Output.txt,3489,4ac6e5b5e416bb42d7a48f370dbdd259,ff96ce990fc86fe5b593cfc1051e982061c99aadbb31bcff83a7dae536db1e16,"Volatility 3 process, command-line, network, file-scan and registry findings analysed"
EV-10,Task4_Incident_Log_St Marys.txt,work/dataset/CPS6004_Assessment1_St Marys_Dataset/Task4_Incident_Log_St Marys.txt,10195,d8cc89465600fee0c69d02e28a4bfece,44cbf33fcb090e0e91b265161cd8599dadbd971cdd176c71d13781b6d07afcbe,"Containment, identity protection and acquisition sequence correlated with the timeline"
EV-11,Appendix_D_Forensic_Timeline_Master_Reference.txt,work/dataset/CPS6004_Assessment1_St Marys_Dataset/Appendix_D_Forensic_Timeline_Master_Reference.txt,4071,dd604cd321eff703bea11f550706c4b9,f275591288ef1dc48408815f11a21b08c54a7412f81817a948a4bf0af7c46d85,Chronology cross-check for the consolidated timeline
EV-12,Appendix_E_Analyst_Summary_Sheet.txt,work/dataset/CPS6004_Assessment1_St Marys_Dataset/Appendix_E_Analyst_Summary_Sheet.txt,5000,3cd7e3fb8cffa51196062292557a06c8,a67c26d2deeba6a7a03e7a456fdc39bc6ba0a2ebb96bd8443eb8f1faf1d12248,IOC and known-good service candidates checked against the evidence
EV-13,Task5_Forensic_Report_Template.docx,work/dataset/CPS6004_Assessment1_St Marys_Dataset/Task5_Forensic_Report_Template.docx,41255,a16d87cf8f12d97b14031c4206abcb5a,b0616c9fca76e18cf6fec0b673a15d5c4a59e5ed28b1e55bfe64be1347dc7425,Used as the report style and template source
EV-14,Supplementary evidence support pack archive,data/CPS6004_Evidence_Support_Pack.zip,328550,b993209cda346a5bd1fc44b3444f8c5f,b833d8567343776675a5bea5a8e298d06d6ca4d94c2d23a0edf8ada5469b8f9e,Reference material reviewed; parser illustrations were not used as application screenshots

~~~

## Appendix C. Screenshot register

The original application and terminal captures are placed beside the findings they support:

- Figure 1 — HashMyFiles source and working-copy comparison (Task 1)
- Figure 2 — GNU coreutils MD5 and SHA-256 verification (Task 1)
- Figures 3–4 — Thunderbird phishing email and original message source (Task 3: email)
- Figures 5–8 — Wireshark C2 beaconing, upload endpoint, focused TCP stream and TShark conversation table (Task 3: network)
- Figure 9 — Supplied Volatility 3 process, command-line, network, file-scan and registry triage output (Task 3: memory)
- Figures 10–12 — Autopsy native case, archive filenames and deleted filesystem entries (Task 3: disk)
- Figures 13–14 — Sleuth Kit recursive file listing and deleted-entry query (Task 3: disk)

The Volatility 3 figure presents the supplied examiner triage output, correlated with the memory notes and the independent network, disk and incident records.

## Appendix D. Forensic Timeline Master Reference

~~~text
Appendix D - Forensic Timeline Master Reference
Case ID: SMR-FOR26-0917 | Incident date: 17 Sep 2026
Purpose: Provide high-confidence anchor points for chronology. This is NOT a complete incident timeline and should not replace student correlation.

TIME NORMALISATION
- Network/Proxy/DNS/DLP log: UTC (Z)
- Memory/EDR endpoint times: BST (UTC+1)
- Incident-response log: BST (UTC+1)
- Email Date header: BST (+0100); mail-gateway Received stamps: UTC (+0000)
- When building a master timeline, normalise all entries to one timezone and retain the original source time where useful.

Normalised UTC | Source | High-confidence anchor | Evidence reference
07:44:58 | MAIL-GW1 | Supplier-themed message delivered to L. Patel | Task3_Phish_Alert.eml / Task3_Network_Log.txt
07:47:52 | Endpoint/EDR | HTML attachment opened; Edge launched from Outlook context | Task3_Network_Log.txt / Task3_MemoryDump_Notes.txt
07:48:03 | Proxy | First TLS connection to secure-greengrid.example | Task3_Network_Log.txt
07:49:11 | Proxy | Tender_Clarification_Viewer.zip downloaded | Task3_Network_Log.txt
07:50:22 | Endpoint/EDR | Hidden encoded PowerShell process started | Task3_MemoryDump_Notes.txt
07:50:39 | DNS | telemetry-sync.example resolved to 203.0.113.44 | Task3_Network_Log.txt
07:51:04 | Firewall | First selected short TLS flow to 203.0.113.44 | Task3_Network_Log.txt
07:54:11 | Endpoint/EDR | TelemetrySync scheduled task created (08:54:11 BST source time) | Task3_MemoryDump_Notes.txt
07:55:18 | File audit | First selected confidential project file read | Task3_Network_Log.txt
08:09:12 | Endpoint/EDR | 7z.exe started archive creation | Task3_Network_Log.txt / Task3_MemoryDump_Notes.txt
08:11:33 | Endpoint/EDR | SMR_Tender_2026-09-17.zip created (48,371,944 bytes) | Task3_Network_Log.txt / Task3_MemoryDump_Notes.txt
08:13:17 | Firewall | First large TLS upload segment to 192.0.2.145 | Task3_Network_Log.txt
08:17:02 | Proxy | First upload session reset after ~32.5 MB observed | Task3_Network_Log.txt
08:17:18 | Proxy | Second TLS session shows resume indicator | Task3_Network_Log.txt
08:19:09 | Proxy | Second session returns HTTP status 200; TLS content itself not inspected | Task3_Network_Log.txt
08:20:05 | DLP | High-severity alert with 48,649,688 observed outbound bytes | Task3_Network_Log.txt
08:31:02 | Network response | Wired switch port moved to quarantine VLAN (09:31:02 BST incident time) | Task4_Incident_Log_St Marys.txt
08:32:25 | Wi-Fi | WS-LPATEL renews corporate Wi-Fi lease despite wired quarantine | Task3_Network_Log.txt / Task4_Incident_Log_St Marys.txt
08:34:44 | DLP | Emergency rule blocks a further 2,097,152-byte cloud attempt | Task3_Network_Log.txt
08:38:17 | EDR response | Suspicious PowerShell process terminated before memory acquisition | Task4_Incident_Log_St Marys.txt
08:39:02 | EDR response | sync.ps1 quarantined before disk acquisition | Task4_Incident_Log_St Marys.txt
08:40:09 | EDR response | TelemetrySync scheduled task deleted by automated remediation | Task4_Incident_Log_St Marys.txt
08:47:30 | EDR response | Full network containment applied to all adapters | Task4_Incident_Log_St Marys.txt
09:02:14 | IR collection | Memory acquisition started | Task4_Incident_Log_St Marys.txt
09:05:51 | IR collection | Memory acquisition completed and later hash-verified | Task4_Incident_Log_St Marys.txt
09:28:11 | IR collection | Offline E01 imaging started through hardware write blocker | Task4_Incident_Log_St Marys.txt
10:41:22 | IR collection | E01 imaging completed; verification passed | Task4_Incident_Log_St Marys.txt

Correlation prompts
- Which events indicate initial access, execution, persistence, discovery/collection, staging, exfiltration and containment?
- Which anchor events support a conclusion directly, and which require interpretation of ambiguous telemetry?
- How does the wired/Wi-Fi distinction affect the assessment of containment effectiveness?
- Do not treat total network bytes as a guaranteed exact copy of the staged archive; explain protocol overhead, retries and visibility limitations.
~~~

## Appendix E. Analyst Summary Sheet

~~~text
APPENDIX E - ANALYST SUMMARY SHEET
Case: St Mary’s Renewables Ltd. (SMR-FOR26-0917)
Incident date: 17 Sep 2026
Focus host: WS-LPATEL
Primary user: L. Patel (lpatel@stmarysrenewables.co.uk)
Host interfaces observed: wired 10.24.16.57; Wi-Fi 10.24.17.57

PURPOSE
This sheet provides triage starting points and initial SOC-labelled indicators. It is not an answer key. Students must validate indicators against the supplied artefacts and distinguish malicious, benign and uncertain activity.

TIMEZONE QUICK REFERENCE
- Task3_Network_Log.txt = UTC (Z)
- Task3_MemoryDump_Notes.txt = BST (UTC+1)
- Task4_Incident_Log_St Marys.txt = BST (UTC+1)
- Task3_Phish_Alert.eml = mixed standard email headers; Date is +0100 and Received headers are +0000

INITIAL IOC / TRIAGE CANDIDATES
High-confidence starting points:
- secure-greengrid.example -> 198.51.100.77 (phishing/landing infrastructure)
- telemetry-sync.example -> 203.0.113.44 (repeated low-volume TLS sessions; investigate as possible C2)
- vaultshare-files.example -> 192.0.2.145 (unauthorised file-sharing/upload destination)
- 198.51.100.62 / 203.0.113.62 (mail relay/origin infrastructure associated with the delivered message)
- Tender_Clarification_17Sep.html (email attachment)
- Tender_Clarification_Viewer.zip / Tender_Clarification_Viewer.lnk (download/launch artefacts)
- C:\Users\lpatel\AppData\Roaming\sync.ps1
- \Microsoft\Windows\Update\TelemetrySync (scheduled task)
- C:\Users\lpatel\AppData\Local\Temp\SMR_Tender_2026-09-17.zip

Known-good / likely background candidates (validate rather than blindly exclude):
- sharepoint.corp.example -> 192.0.2.40
- teams-cdn.corp.example -> 192.0.2.30
- ocsp.vendor.example / updates.vendor.example -> 198.51.100.30-32
- portal.greengrid-energy.example -> 198.51.100.201 (established supplier portal; distinct from the suspicious lookalike infrastructure)
- OneDrive.exe startup entry under HKCU Run

Potential false-positive / unrelated item:
- LAB-ENG07 -> 198.51.100.199 rare-destination alert. Incident log records later validation against an approved engineering test service.

EMAIL TRIAGE
Check:
- From vs Return-Path alignment
- Received chain and originating IPs
- SPF/DKIM results versus DMARC outcome
- Reply-To domain
- Message-ID domain
- attachment name/hash and MIME encoding
- URL/domain embedded in the decoded HTML attachment
Do not assume SPF/DKIM pass means the displayed sender identity is trustworthy.

NETWORK TRIAGE / WIRESHARK-STYLE FILTER IDEAS
- ip.addr == 203.0.113.44
- ip.addr == 192.0.2.145
- tls.handshake.extensions_server_name contains "telemetry-sync.example"
- tls.handshake.extensions_server_name contains "vaultshare-files.example"
- dns.qry.name contains "greengrid"
- dns.qry.name == "telemetry-sync.example"
- ip.addr == 10.24.16.57 || ip.addr == 10.24.17.57
Questions to answer:
- Does the repeated traffic pattern support C2 beaconing?
- What changed when the wired interface was quarantined?
- What evidence supports or limits a claim of successful exfiltration?
- Which alerts/flows are unrelated or routine?

MEMORY / VOLATILITY3 STARTING POINTS
- windows.pslist / windows.pstree
- windows.cmdline
- windows.netscan
- windows.filescan
- windows.registry.hivelist / windows.registry.printkey
- windows.malfind (interpret heuristics cautiously)
Look for:
- terminated PowerShell evidence retained in EDR/cache strings
- encoded-command content and decoded script fragments
- archive staging path and file size/hash
- persistence artefacts and legitimate lookalikes
- browser/download evidence
- endpoints on both wired and Wi-Fi interfaces

AUTOPSY / SLEUTH KIT STARTING POINTS
Search or timeline around:
- 08:45-10:15 BST on 17 Sep 2026
- Tender_Clarification_Viewer
- sync.ps1
- TelemetrySync
- SMR_Tender_2026-09-17.zip
- NSAE_Tender_Pricing_v7.xlsx
- WTG_Cable_Route_RevC.dwg
- Risk_Register_Internal.xlsx
- Bid_Strategy_Notes.docx
- Supplier_Discount_Schedule.xlsx
Consider browser download history, RecentDocs, scheduled-task artefacts, temporary directories and file-system timestamps.

INCIDENT-RESPONSE EVALUATION PROMPTS
Assess not only whether an action was reasonable, but also its timing and evidential consequence:
- wired-only quarantine versus complete endpoint containment
- process termination before memory capture
- automated quarantine/deletion of suspected persistence before forensic acquisition
- session revocation and password reset
- emergency destination blocking and later narrowing of an over-broad rule
- acquisition sequencing: live volatile capture followed by offline imaging
- evidence register amendment rather than silent correction

CONFIDENCE / REPORTING NOTE
A strong answer should separate:
1. observed fact (e.g., byte counts, file size, process record),
2. interpretation (e.g., likely C2 or likely completed upload), and
3. limitation (e.g., encrypted payload, retries, protocol overhead, pre-capture remediation).

Training notice: All indicators are synthetic and reserved for this assessment dataset.
~~~
