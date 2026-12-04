## Executive Summary

Evidence supports a phishing-led compromise of WS-LPATEL on 17 September 2026. A supplier-themed email led to a review-page visit, viewer ZIP download, hidden PowerShell, scheduled-task persistence and staging of five confidential North Sea tender files.

Twelve near-five-minute TLS sessions to telemetry-sync.example are consistent with C2-like traffic. Two wired upload sessions carried 48,649,688 TCP payload bytes, matching the DLP alert; a resumed session ended with proxy HTTP 200. Upload completion at network/proxy level is probable, but remote possession of the EDR archive is unproven.

Wireshark/TShark, Sleuth Kit and Autopsy were run. Memory findings use the supplied Volatility 3 export because the raw 8 GiB image is absent. The disk image is a reduced 32 MiB teaching image.


## Task 1 – Evidence Handling and Integrity

The original St Mary’s assessment archive was retained unchanged and extracted into a separate working area. Its recorded size is 438,732 bytes; its MD5 is 68107101bb02ff23fc0cc8dd0adeef92 and its SHA-256 is 341f3a1029f166313f4a61efafc3be8ca46e37916df9d405164b9a319616c15f. The supplementary manifest was checked against the extracted PCAPNG, workstation image and Volatility triage export. Their SHA-256 values matched the manifest.

### Evidence Collected

For Task 1, GNU coreutils (`md5sum` and `sha256sum`) calculated MD5 and SHA-256 for Task1_Evidence_Sample.txt and a separate analysis copy. HashMyFiles v2.52 [6] was also run natively as a GUI application on a Windows Server 2022 analysis runner. It displayed the source and working-copy rows and exported the two hash values. The sample is 3,328 bytes. GNU coreutils and HashMyFiles returned matching MD5 and SHA-256 values for both files. Full values are retained in Appendix A; Figure 1 shows the native HashMyFiles comparison.

| Item | MD5 | SHA-256 |
|---|---|---|
| Task1_Evidence_Sample.txt | 1a7782c4976c7eb47509d26ad332cf06 | 32fa2d8537d2a1479fc0d25c5a9d4bd2601d961a1750e76144e0296efab293d5 |
| Analysis copy | 1a7782c4976c7eb47509d26ad332cf06 | 32fa2d8537d2a1479fc0d25c5a9d4bd2601d961a1750e76144e0296efab293d5 |

**Figure 1. HashMyFiles 2.52: source and working-copy hash comparison.**

![Figure 1. HashMyFiles GUI showing the two comparison rows](../screenshots/HashMyFiles_Task1_hash_verification.png)

The GUI shows both rows and matching MD5 values; the full SHA-256 values are preserved in the table and CSV.

### Forensic soundness and chain of custody

Matching hashes show that the source and working copy were identical when checked. SHA-256 is the stronger integrity control because MD5 is vulnerable to deliberate collision attacks; MD5 is retained because the assessment requests it. A hash does not prove who created a file, when it was created, or whether it was already altered before receipt.

Forensic soundness also depends on handling. Originals should be preserved read-only; transfers, examinations and exports should be logged; and analysis should use verified copies. The register records each item's source, collection details where supplied, hashes, storage path and limitations. Clock offsets and timezone should be recorded before building a timeline. The incident log says the later NVMe E01 image was acquired through a hardware write blocker and passed verification.

A hostname error in the evidence register was corrected by a signed, timestamped amendment while retaining the original entry. The assessment archive is synthetic and provides no independent real-world custody history. This report records only verifiable handling checks and does not invent earlier signatures or transfers. Appendix A contains the hash transcript and evidence register.


## Task 2 – Case Review and Investigation Plan

The case concerns WS-LPATEL and the North Sea Array Expansion tender. Supplied records describe a supplier-themed email, HTML review page, hidden PowerShell, scheduled-task persistence, repeated encrypted connections, access to tender files, archive creation and outbound transfer. The investigation tests initial access, execution and persistence, staged data, transfer completion and evidence preservation. Known-good services and unrelated alerts are checked rather than presumed malicious.

Sources include MAIL-GW1, DNS-SRV1, PROXY-SVR1, FILES-SRV1, DLP01, EDR-SRV1, IDP01 and FIREWALL-EDGE1. The workstation used wired address 10.24.16.57 and Wi-Fi address 10.24.17.57; both interfaces matter to containment.

The plan preserves originals, hashes verified copies, correlates sources and tests alternative explanations, following NIST SP 800-86 [1].

| Evidence source | Question and method | Limitation |
|---|---|---|
| Phishing EML | Sender alignment, headers, attachment and URL; MIME/header review | Does not prove user intent |
| PCAPNG and network log | DNS, beaconing, upload and interface changes; Wireshark/TShark | TLS is encrypted; 128-byte snap length |
| Memory notes and triage export | Processes, commands, sockets and persistence; supplied Volatility 3 output | Raw 8 GB image not supplied |
| Workstation image | Filesystem and deleted entries; Autopsy and Sleuth Kit | Reduced 32 MiB teaching image |
| Incident log | Containment, identity and acquisition sequence; timeline correlation | Some response actions altered evidence |
| Appendices D and E | Chronology anchors and IOC cross-check | Contextual aids, not independent proof |

### Forensic process model

| Stage | Action and output |
|---|---|
| Identification | Define the incident, scope, relevant devices and evidence sources |
| Preservation | Secure originals, record custody and prevent avoidable changes |
| Acquisition | Create forensic copies and record MD5/SHA-256 values |
| Examination | Review email, network, memory/EDR and disk artefacts with suitable tools |
| Analysis | Normalise timestamps, correlate independent records and test alternative explanations |
| Reporting | Separate facts from interpretation, grade confidence and state limitations |

Network, proxy, DNS and DLP logs use UTC; memory notes and incident-response logs use BST (UTC+1). The email Date header is BST and Received headers are UTC. The chronology is shown in BST, with source conflicts retained.

Tools were GNU coreutils 9.7, HashMyFiles 2.52, Wireshark/TShark 4.2.2, Sleuth Kit 4.15.0, Autopsy 4.23.1 and Thunderbird [7]. Python cross-checked MIME headers and attachment decoding. Thunderbird was offline; no mailbox was connected. The supplied Volatility 3 triage export and memory notes were reviewed; the raw 8 GiB image was unavailable for a new run. The method follows NIST SP 800-86 [1].


## Task 3 – Forensic Analysis and Correlation

### 4.1 Email and Initial Access

The email arrived at 08:44:58 BST. The visible From was `aaron.mills@greengrid-energy.co.uk`, while Return-Path, Reply-To and Message-ID used `greengrid-docs.example`. SPF and DKIM passed for greengrid-docs.example, but DMARC failed for the visible From domain. These results do not authenticate the displayed sender. Thunderbird was used to open the original EML offline and inspect its message source; the header and MIME findings were cross-checked against the parsed analysis output.

The 512-byte HTML attachment links to secure-greengrid.example/review?ref=RNL-4821. Records show it opened at 08:47:46, Edge launched from Outlook at 08:47:52, DNS resolved the domain at 08:48:01 and a viewer ZIP downloaded at 08:49:11 BST. This supports phishing-led access; credential entry is not confirmed.

**Figure 2. Thunderbird: supplied phishing email opened offline.**

![Figure 2. Original phishing email displayed in Thunderbird](../screenshots/Thunderbird_phishing_email.png)

**Figure 3. Thunderbird: original message source and authentication headers.**

![Figure 3. Thunderbird message source showing Return-Path, From and authentication results](../screenshots/Thunderbird_message_source.png)

### 4.2 Network and C2 / Exfiltration Analysis

The PCAPNG contains 34,857 packets; 34,794 are truncated by its 128-byte snap length. TLS application data remains encrypted, limiting payload inspection.

Twelve TLS sessions to 203.0.113.44:443 ran from 08:51:04 to 09:46:07 BST at a mean interval of 300.27 seconds (range 295–308). The first nine used wired IP 10.24.16.57; the last three used Wi-Fi IP 10.24.17.57. DNS maps the endpoint to telemetry-sync.example, and supplied triage links it to powershell.exe PID 6124 and the recovered script fragment. This timing and correlation support high-confidence C2-like activity; TLS commands remain unreadable. One network-log annotation says the connection preceded quarantine, but its timestamp is 08:31:09 UTC (09:31:09 BST), seven seconds after the 09:31:02 BST wired-port quarantine. The PCAP shows the same flow start. This conflict remains unresolved and does not prove pre-quarantine traffic.

**Figure 4. Wireshark 4.2.2: display filter for the C2 endpoint 203.0.113.44.**

![Figure 4. Wireshark C2 endpoint filter and matching packets](../screenshots/Wireshark_C2_beacon_filter.png)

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
| Repeated TLS sessions | 12 sessions; mean 300.27-second interval; memory/DNS correlation | C2-like beaconing; high, encrypted content unavailable |
| Wired upload | 48,649,688 TCP payload bytes; resume marker, FIN and proxy HTTP 200 | Probable upload completion; remote file/hash not confirmed |
| Wi-Fi attempt | 2 MiB flow reset after wired quarantine | Initial isolation incomplete; high |
| PowerShell and task | Encoded command, process records and TelemetrySync task | Suspicious execution/persistence; high with timestamp/PID conflicts |
| Disk artefacts | Cached HTML, viewer ZIP, deleted entries and reduced ZIP | Corroborating traces; image is reduced |

**Figure 5. Wireshark 4.2.2: display filter for the upload destination 192.0.2.145.**

![Figure 5. Wireshark upload destination filter and matching TLS packets](../screenshots/Wireshark_upload_endpoint_filter.png)

### 4.3 Memory, Execution and Persistence

Supplied triage records show hidden, encoded powershell.exe PID 6124 starting at about 08:50 BST. The recovered command fragment contacts telemetry-sync.example, checks for SMR_Tender_2026-09-17.zip and sends it by HTTP PUT to vaultshare-files.example. This aligns with the repeated TLS sessions.

Five confidential files were accessed: NSAE_Tender_Pricing_v7.xlsx, WTG_Cable_Route_RevC.dwg, Risk_Register_Internal.xlsx, Bid_Strategy_Notes.docx and Supplier_Discount_Schedule.xlsx. A separate client-questions PDF is marked PUBLIC. EDR records a 48,371,944-byte ZIP (SHA-256 88b0f6d88be6e264f741728d8f0c60c3d0b581d3d50f5f9eaf2a2fa0a6c31f24).

TelemetrySync has a logon trigger and hidden PowerShell action for C:\\Users\\lpatel\\AppData\\Roaming\\sync.ps1, repeating every 15 minutes for four hours. The OneDrive Run entry is likely legitimate. The WmiPrvSE RWX heuristic maps to a signed EDR sensor plugin and is not proof of injection.

Examiner records differ on PowerShell start time (08:50:18/08:50:22 BST) and 7z PID (7884/6880). The network log supports PID 7884 at 09:09:12. These conflicts remain explicit; command line, process name and archive artefact provide stronger correlation than PID alone.

### 4.4 File and Disk Artefacts

The supplied image is a reduced 32 MiB FAT16 teaching image, not the full NVMe. It has MBR signature 55 AA and a type 0x0E FAT16 LBA partition from sector 2048, with 512-byte sectors and label SMR_EVID26. The incident log records full E01 SHA-256 `3fd1dd018c62c57a13861bf9463f401e6e6ae9b58fdb682c78ff498d23d66a31`; the E01 file is absent for independent re-hashing. Autopsy imported the reduced image into a native case and completed ingest job 0. Its Data Source Integrity module returned SHA-256 `86642653e7260df019e0f137d665398f888e597a23ce8e54a2a3bd18918a9ed3`, matching the manifest. Autopsy could not parse some Edge artefacts on Linux, and the Prefetch parser returned permission denied; these are tool limits, not proof the artefacts are absent.

**Figure 6. Autopsy 4.23.1: native case open with the workstation data source registered.**

![Figure 6. Autopsy case and registered workstation data source](../screenshots/Autopsy_case_open_in_gui.png)

This GUI view confirms the case and data-source registration. The specific file and deleted-entry findings below are supported by Sleuth Kit output; the screenshot is not presented as a file-level result.

Sleuth Kit lists a 282-byte cached Tender_Clarification_17Sep.html page (08:47:52 BST), a 417-byte viewer ZIP (08:49:10), deleted script and TelemetrySync task entries, and a 1,259-byte reduced ZIP (09:11:32). The cached HTML contains the suspicious review URL but differs from the 512-byte email attachment.

The deleted script entry is named YNC.PS1 because its first character is missing. Its content calls itself an inert synthetic training artefact and has a different SHA-256 from the EDR quarantine hash; it is not the malicious script. The task XML points to sync.ps1, but its 08:51:02 timestamp differs from the 08:54:11 memory note. The 1,259-byte ZIP is a placeholder, not the 48,371,944-byte EDR archive. Absence from this reduced image does not prove absence from the original workstation.



## Task 4 – Incident Response Evaluation

DLP detected encrypted archive uploads but was initially alert-only. The first wired transfer had begun before the 09:20:05 BST alert, so it was not prevented. Unapproved confidential archive uploads should be blocked or held for approval.

Only the wired port was quarantined. Wi-Fi renewed its lease and transferred 2 MiB before DLP reset it. Containment must cover wired, Wi-Fi, VPN and other interfaces.

PowerShell termination, script quarantine and task deletion preceded memory acquisition, reducing volatile evidence. Where safe, preserve memory, scripts and hashes first, consistent with ACPO principles [3].

Later, sessions were revoked, the password reset and all-adapter EDR containment applied. Memory was acquired before shutdown; NVMe imaging used a hardware write blocker and passed verification. A hostname error in the evidence register was corrected by signed amendment, retaining the original. A broad file-sharing block affected a supplier portal but was narrowed after review. Emergency rules need approval, time limits and rollback. This follows NIST SP 800-61 Rev. 3 [2].

| Time (BST) | Action | Outcome and forensic impact | Evaluation |
|---|---|---|---|
| 09:20 | DLP high-severity alert | Alert-only; wired upload had already started | Block or hold unapproved archive uploads |
| 09:31 | Wired port quarantine | Wi-Fi remained active | Check every adapter before declaring isolation |
| 09:32–09:34 | Wi-Fi lease; 2 MiB attempt reset | Egress persisted until DLP reset | Verify containment using network telemetry |
| 09:38–09:40 | PowerShell terminated; script quarantined; task deleted | Volatile and persistence evidence altered before memory capture | Preserve artefacts first where safe |
| 09:43–09:48 | Sessions revoked, password reset, all-adapter EDR isolation | Full containment applied | Record identity and egress audit logs |
| 10:02–10:06 | Memory acquisition | Acquired after remediation; hash verified | State post-remediation limits |
| 10:28–11:41 | NVMe E01 imaging | Hardware write blocker; verification passed | Retain image and verification records |


The response follows NIST SP 800-61 Rev. 3 [2], but alert-only DLP and wired-only isolation were inadequate. The key improvement is a preservation checklist: export volatile EDR data, acquire memory, preserve scripts and task definitions, and hash copies before remediation where safe. If immediate containment cannot wait, record the reason, changes made and evidence potentially lost.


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

The evidence supports a phishing-led compromise of WS-LPATEL, hidden PowerShell execution, periodic C2-like traffic, access to five confidential files, archive creation and an upload attempt. The two wired sessions and proxy HTTP 200 support probable upload completion, but not confirmed remote possession of a file matching the EDR hash. The later Wi-Fi attempt was reset. Exposed material could affect tender pricing, engineering, risk, bid strategy and supplier negotiations; downstream use is not established.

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

The report separates facts from interpretation and does not attribute intent. YNC.PS1 is an inert marker, not the EDR-quarantined script. Timestamp/PID conflicts remain. The 32 MiB image is not the full NVMe; raw memory and remote receipt were unavailable. The conclusion is probable network/proxy completion, not proven remote possession. These limits must remain visible in later review.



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

## Appendix A. Evidence integrity and tool provenance

Full raw tool transcripts, packet extracts, machine-readable CSVs and the native Autopsy case are retained in the project evidence repository. This appendix contains selected verification records relevant to the report.


**Original archive integrity verification**

~~~text
CPS6004 evidence archive integrity check
Verification time: 2026-12-04T16:27:46+00:00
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
2026-12-04T16:27:31+00:00

Wireshark 4.2.2 (Git v4.2.2 packaged as 4.2.2-1.1build3).

TShark (Wireshark) 4.2.2 (Git v4.2.2 packaged as 4.2.2-1.1build3).

The Sleuth Kit ver 4.15.0
The Sleuth Kit ver 4.15.0
The Sleuth Kit ver 4.15.0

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
Captured native HashMyFiles GUI screenshot: D:\a\shamim-vai-project\shamim-vai-project\CPS6004-Forensic-Portfolio\screenshots\HashMyFiles_Task1_hash_verification.png (19389 bytes)

~~~

**HashMyFiles source and working-copy results**

~~~text
"FileName","MD5","SHA1","CRC32","SHA256","SHA512","SHA384","FullPath","ModifiedTime","CreatedTime","AccessedTime","FileSize","FileVersion","ProductName","FileAttributes","Extension","FileType","HashingStartTime","HashingEndTime","HashingDuration"
"Task1_Evidence_Sample.txt","1a7782c4976c7eb47509d26ad332cf06","","","32fa2d8537d2a1479fc0d25c5a9d4bd2601d961a1750e76144e0296efab293d5","","","D:\a\shamim-vai-project\shamim-vai-project\CPS6004-Forensic-Portfolio\work\hashmyfiles\dataset\CPS6004_Assessment1_St Marys_Dataset\Task1_Evidence_Sample.txt","10/22/2026 9:13:04 AM","12/4/2026 4:30:31 PM","12/4/2026 4:30:31 PM","3,328","","","1","txt","A","12/4/2026 4:30:32 PM","12/4/2026 4:30:32 PM","00:00:00.000"
"Task1_Evidence_Sample_working_copy.txt","1a7782c4976c7eb47509d26ad332cf06","","","32fa2d8537d2a1479fc0d25c5a9d4bd2601d961a1750e76144e0296efab293d5","","","D:\a\shamim-vai-project\shamim-vai-project\CPS6004-Forensic-Portfolio\work\hashmyfiles\Task1_Evidence_Sample_working_copy.txt","10/22/2026 9:13:04 AM","12/4/2026 4:30:31 PM","12/4/2026 4:30:31 PM","3,328","","","1","txt","A","12/4/2026 4:30:32 PM","12/4/2026 4:30:32 PM","00:00:00.000"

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
Evidence ID,Item,Availability,Size bytes,MD5,SHA-256,Source/Origin,Collection/receipt record,Collector/handler,Examination method,Working/storage path,Notes
EV-01,Original assessment dataset archive,Available in supplied archive/repository,438732,68107101bb02ff23fc0cc8dd0adeef92,341f3a1029f166313f4a61efafc3be8ca46e37916df9d405164b9a319616c15f,data/CPS6004_Assessment1_St Marys_Dataset.zip,Student-supplied archive; receipt time not stated,Not stated in archive,Archive retained unchanged; extracted to isolated working copy,data/CPS6004_Assessment1_St Marys_Dataset.zip,Original assessment ZIP; hash independently recomputed by this workflow
EV-02,Task1_Evidence_Sample.txt,Available in supplied archive/repository,3328,1a7782c4976c7eb47509d26ad332cf06,32fa2d8537d2a1479fc0d25c5a9d4bd2601d961a1750e76144e0296efab293d5,work/dataset/CPS6004_Assessment1_St Marys_Dataset/Task1_Evidence_Sample.txt,Contained in supplied assessment archive,Not stated in archive,"md5sum, sha256sum; HashMyFiles v2.52 GUI/CSV export on Windows runner",work/dataset/CPS6004_Assessment1_St Marys_Dataset/Task1_Evidence_Sample.txt,Working-copy hashes compared with source
EV-03,Task2_Case_Description.pdf,Available in supplied archive/repository,122065,294577c1e5444cc9e3c08ff0a24bed43,f0d65215c3cceecf32039883f7eb5637c029edfc768ae4a6ff359d027913b7da,work/dataset/CPS6004_Assessment1_St Marys_Dataset/Task2_Case_Description.pdf,Contained in supplied assessment archive,Not stated in archive,Read-only PDF text extraction for scope review,work/dataset/CPS6004_Assessment1_St Marys_Dataset/Task2_Case_Description.pdf,Source case description
EV-04,Task3_Network_Capture.pcapng,Available in supplied archive/repository,5573152,d792031fe05ac0940716369d9d1e5765,6a02dac05ee12a1421cb9c4e57432892ba9613f2ba508214e15bc00a8bd43cca,work/dataset/CPS6004_Assessment1_St Marys_Dataset/Task3_Network_Capture.pcapng,Contained in supplied assessment archive,Not stated in archive,Wireshark/TShark read-only examination,work/dataset/CPS6004_Assessment1_St Marys_Dataset/Task3_Network_Capture.pcapng,128-byte snap length; TLS payload remains encrypted
EV-05,Task3_Workstation_Image.dd,Available in supplied archive/repository,33554432,ccd2c69180c6ce5057b3ef4d3b7bdf08,86642653e7260df019e0f137d665398f888e597a23ce8e54a2a3bd18918a9ed3,work/dataset/CPS6004_Assessment1_St Marys_Dataset/Task3_Workstation_Image.dd,Contained in supplied assessment archive,Not stated in archive,Sleuth Kit and Autopsy 4.23.1,work/dataset/CPS6004_Assessment1_St Marys_Dataset/Task3_Workstation_Image.dd,Reduced 32 MiB teaching image; not the full NVMe
EV-06,Task3_Phish_Alert.eml,Available in supplied archive/repository,3216,40f87eed7c07df139e552451c4bfdb05,b6f3bacc118d948b8270f50db8ac357087feb0ed75534b136279164bf72bbc47,work/dataset/CPS6004_Assessment1_St Marys_Dataset/Task3_Phish_Alert.eml,Contained in supplied assessment archive,Not stated in archive,Thunderbird offline review and MIME/header parsing,work/dataset/CPS6004_Assessment1_St Marys_Dataset/Task3_Phish_Alert.eml,Decoded HTML attachment separately SHA-256 hashed
EV-07,Task3_MemoryDump_Notes.txt,Available in supplied archive/repository,11494,b41fdf8531309fd00f7fe5c1729e9c93,bbf0d24339b900926df53e5c2eb7fd0acec3ae1cc79fe1d9cb283e864028426e,work/dataset/CPS6004_Assessment1_St Marys_Dataset/Task3_MemoryDump_Notes.txt,Contained in supplied assessment archive,Not stated in archive,Read-only review and cross-correlation,work/dataset/CPS6004_Assessment1_St Marys_Dataset/Task3_MemoryDump_Notes.txt,Examiner notes; not a raw memory image
EV-08,Task3_Volatility3_Triage_Output.txt,Available in supplied archive/repository,3489,4ac6e5b5e416bb42d7a48f370dbdd259,ff96ce990fc86fe5b593cfc1051e982061c99aadbb31bcff83a7dae536db1e16,work/dataset/CPS6004_Assessment1_St Marys_Dataset/Task3_Volatility3_Triage_Output.txt,Contained in supplied assessment archive,Not stated in archive,Review of supplied Volatility 3 examiner export,work/dataset/CPS6004_Assessment1_St Marys_Dataset/Task3_Volatility3_Triage_Output.txt,Raw 8 GiB memory image is not supplied; no fresh raw-image Volatility run claimed
EV-09,Task4_Incident_Log_St Marys.txt,Available in supplied archive/repository,10195,d8cc89465600fee0c69d02e28a4bfece,44cbf33fcb090e0e91b265161cd8599dadbd971cdd176c71d13781b6d07afcbe,work/dataset/CPS6004_Assessment1_St Marys_Dataset/Task4_Incident_Log_St Marys.txt,Contained in supplied assessment archive,Not stated in archive,Read-only review and timeline correlation,work/dataset/CPS6004_Assessment1_St Marys_Dataset/Task4_Incident_Log_St Marys.txt,Source timestamps retained and normalised to BST in report
EV-10,Appendix_D_Forensic_Timeline_Master_Reference.txt,Available in supplied archive/repository,4071,dd604cd321eff703bea11f550706c4b9,f275591288ef1dc48408815f11a21b08c54a7412f81817a948a4bf0af7c46d85,work/dataset/CPS6004_Assessment1_St Marys_Dataset/Appendix_D_Forensic_Timeline_Master_Reference.txt,Contained in supplied assessment archive,Not stated in archive,Chronology cross-check,work/dataset/CPS6004_Assessment1_St Marys_Dataset/Appendix_D_Forensic_Timeline_Master_Reference.txt,"Contextual anchor source, not a complete timeline"
EV-11,Appendix_E_Analyst_Summary_Sheet.txt,Available in supplied archive/repository,5000,3cd7e3fb8cffa51196062292557a06c8,a67c26d2deeba6a7a03e7a456fdc39bc6ba0a2ebb96bd8443eb8f1faf1d12248,work/dataset/CPS6004_Assessment1_St Marys_Dataset/Appendix_E_Analyst_Summary_Sheet.txt,Contained in supplied assessment archive,Not stated in archive,IOC and known-good/uncertain candidate cross-check,work/dataset/CPS6004_Assessment1_St Marys_Dataset/Appendix_E_Analyst_Summary_Sheet.txt,Triage support; indicators independently validated
EV-12,Task5_Forensic_Report_Template.docx,Available in supplied archive/repository,41255,a16d87cf8f12d97b14031c4206abcb5a,b0616c9fca76e18cf6fec0b673a15d5c4a59e5ed28b1e55bfe64be1347dc7425,work/dataset/CPS6004_Assessment1_St Marys_Dataset/Task5_Forensic_Report_Template.docx,Contained in supplied assessment archive,Not stated in archive,Used as report style/template source,work/dataset/CPS6004_Assessment1_St Marys_Dataset/Task5_Forensic_Report_Template.docx,Template body cleaned before report generation; styles retained
EV-13,Supplementary evidence support pack archive,Available in supplied archive/repository,328550,b993209cda346a5bd1fc44b3444f8c5f,b833d8567343776675a5bea5a8e298d06d6ca4d94c2d23a0edf8ada5469b8f9e,data/CPS6004_Evidence_Support_Pack.zip,Student-supplied reference archive,Not stated in archive,Archive hash only; reference material cross-checked,data/CPS6004_Evidence_Support_Pack.zip,Parser illustrations are not labelled as application screenshots
EV-14,WS-LPATEL_20260917.mem (original memory image),Referenced only — raw image not supplied,8589934592,Not available,4ebc7bf2cdf2cb5ba194a9f79bbd7f5486d5018c701497189c28eef69408baf3,SHA-256 and size reported in supplied Volatility 3 triage export,Reported acquisition completion: 17 Sep 2026 10:05:51 BST,IR-COLLECT; post-copy verification recorded by IR-ANALYST,Supplied examiner triage export and memory notes only,Not supplied,"Incident log records a post-copy SHA-256 match; raw memory bytes are not supplied here for independent re-hashing, and no fresh Volatility 3 run is claimed"
EV-15,WS-LPATEL_NVMe.E01 (full workstation image),Referenced only — E01 image not supplied,Not available,Not available,3fd1dd018c62c57a13861bf9463f401e6e6ae9b58fdb682c78ff498d23d66a31,SHA-256 reported in supplied incident log,17 Sep 2026 10:28:11–11:41:22 BST; hardware write blocker Tableau-T356789,IR-COLLECT; verification recorded by IR-ANALYST,Not examined as a file; only the separate reduced teaching image was examined,Not supplied,SHA-256 is transcribed from the incident log; E01 bytes are not supplied here for independent re-hashing

~~~

## Appendix B. Selected forensic outputs

The extracts below support the principal findings. Full packet-level output, detailed memory notes, Autopsy logs and recovered-file inventories remain unchanged in the repository; they are not reproduced here in full because they are machine-generated working records.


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

**Supplied Volatility 3 triage export**

~~~text
CPS6004 - Volatility 3 Triage Export (Synthetic)
Case: INC-2026-441 | Host: WS-LPATEL
Source memory acquisition: WS-LPATEL_20260917.mem (8,589,934,592 bytes)
Acquisition completed: 17 Sep 2026 10:05:51 BST
SHA256: 4ebc7bf2cdf2cb5ba194a9f79bbd7f5486d5018c701497189c28eef69408baf3

IMPORTANT: This is a supplied examiner triage export generated from the original memory acquisition.
The full 8 GB memory image is not included in the student archive. Treat this output as one evidence source and correlate it with Task3_MemoryDump_Notes.txt and other artefacts.

[windows.pslist.PsList]
PID    PPID   ImageFileName       Threads  Handles  Session  CreateTime (BST)        ExitTime
884    760    explorer.exe        62       2140     1        2026-09-17 08:11:42     -
4020   884    OUTLOOK.EXE         48       1611     1        2026-09-17 08:12:09     -
5208   4020   msedge.exe          37       1012     1        2026-09-17 08:47:52     -
6124   884    powershell.exe      0        -        1        2026-09-17 08:50:18     2026-09-17 09:38:17
7884   6124   7z.exe              0        -        1        2026-09-17 09:09:12     2026-09-17 09:11:34
6760   884    OneDrive.exe        31       902      1        2026-09-17 08:11:51     -

[windows.cmdline.CmdLine]
PID  Process          Args
5208 msedge.exe       "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe" --single-argument file:///C:/Users/lpatel/AppData/Local/Microsoft/Windows/INetCache/Content.Outlook/.../Tender_Clarification_17Sep.html
6124 powershell.exe   powershell.exe -NoProfile -WindowStyle Hidden -EncodedCommand <redacted-for-training>
7884 7z.exe           7z.exe a -tzip C:\Users\lpatel\AppData\Local\Temp\SMR_Tender_2026-09-17.zip C:\Users\lpatel\AppData\Local\Temp\NSAE_work\*
6760 OneDrive.exe     "C:\Program Files\Microsoft OneDrive\OneDrive.exe" /background

[windows.netscan.NetScan]
Offset             Proto  LocalAddr      LocalPort ForeignAddr      ForeignPort State        PID   Owner
0x9f010010         TCPv4  10.24.17.57    53409     203.0.113.44     443         CLOSED       6124  powershell.exe
0x9f010190         TCPv4  10.24.17.57    54111     192.0.2.145      443         CLOSED       6124  powershell.exe
0x9f011200         TCPv4  10.24.17.57    51122     192.0.2.40       443         ESTABLISHED  6760  OneDrive.exe
0x9f011a90         TCPv4  10.24.17.57    49721     192.0.2.30       443         CLOSED       5208  msedge.exe

[windows.filescan.FileScan - selected]
0x7e1101a0  \Users\lpatel\AppData\Local\Temp\SMR_Tender_2026-09-17.zip
0x7e114bc0  \Users\lpatel\AppData\Roaming\sync.ps1
0x7e118800  \Users\lpatel\Downloads\Tender_Clarification_Viewer.zip
0x7e11c2a0  \Windows\System32\Tasks\Microsoft\Windows\Update\TelemetrySync
0x7e11d840  \Users\lpatel\AppData\Roaming\Microsoft\Windows\Start Menu\Programs\Startup\OneDrive.lnk

[windows.registry.printkey.PrintKey - selected]
Hive Offset  Key                                                      Last Write (BST)
0xb9012000   HKCU\Software\Microsoft\Windows\CurrentVersion\Run    2026-09-01 11:04:33
Values:
  OneDrive = "C:\Program Files\Microsoft OneDrive\OneDrive.exe" /background
Note: no TelemetrySync value observed in Run key. Scheduled-task persistence should be assessed separately.

[Analyst caveat]
Memory capture occurred after PID 6124 was terminated and after EDR quarantined sync.ps1 and deleted the TelemetrySync scheduled task. Absence from a live list is therefore not evidence that the artefact never existed.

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

**Autopsy execution and case status**

~~~text
Autopsy executable: /opt/autopsy/autopsy-4.23.1/bin/autopsy
Autopsy package version: 4.23.1 (release archive SHA-256 verified during installation)
Disk image: /home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/work/dataset/CPS6004_Assessment1_St Marys_Dataset/Task3_Workstation_Image.dd
Disk image size: 33554432 bytes
openjdk version "17.0.21.1" 2026-11-17
OpenJDK Runtime Environment (build 17.0.21.1+2-1-24.04.1-Ubuntu)
OpenJDK 64-Bit Server VM (build 17.0.21.1+2-1-24.04.1-Ubuntu, mixed mode, sharing)
LD_LIBRARY_PATH=/usr/lib:/usr/lib/x86_64-linux-gnu:/usr/local/lib:/usr/local/lib/x86_64-linux-gnu:/usr/lib/jni:/usr/lib/x86_64-linux-gnu/jni:
	libvmdk.so.1 (libc6,x86-64) => /lib/x86_64-linux-gnu/libvmdk.so.1
	libvmdk.so (libc6,x86-64) => /lib/x86_64-linux-gnu/libvmdk.so
	libvhdi.so.1 (libc6,x86-64) => /lib/x86_64-linux-gnu/libvhdi.so.1
	libvhdi.so (libc6,x86-64) => /lib/x86_64-linux-gnu/libvhdi.so
	libtsk_jni.so.0 (libc6,x86-64) => /lib/libtsk_jni.so.0
	libtsk_jni.so (libc6,x86-64) => /lib/libtsk_jni.so
	libtsk.so.23 (libc6,x86-64) => /lib/libtsk.so.23
	libtsk.so.19 (libc6,x86-64) => /lib/x86_64-linux-gnu/libtsk.so.19
	libtsk.so (libc6,x86-64) => /lib/libtsk.so
	libewf.so.2 (libc6,x86-64) => /lib/x86_64-linux-gnu/libewf.so.2
	libewf.so (libc6,x86-64) => /lib/x86_64-linux-gnu/libewf.so
	libafflib.so.0 (libc6,x86-64) => /lib/x86_64-linux-gnu/libafflib.so.0
	libafflib.so (libc6,x86-64) => /lib/x86_64-linux-gnu/libafflib.so
Autopsy command-line profile probe exit code: 1
Autopsy command-line startup did not complete the profile-list test; see results/61-67 and diagnostic screenshot.
Continuing to native case validation; the actual case and ingest commands determine success.
Autopsy native case: /home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/cases/StMarys_INC_2026_441_2026_12_04_04_36_53/StMarys_INC_2026_441.aut
Autopsy initial list-data-sources exit code: 0
Autopsy data-source object ID: 1
Existing completed Autopsy ingest found for data source object 1; reusing verified case.
Autopsy GUI capture exit code: 0
Autopsy GUI case screenshot verified: /home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/screenshots/Autopsy_case_open_in_gui.png

~~~

**Autopsy registered data source**

~~~text
WARNING: Unknown module: javafx.base specified to --add-exports
WARNING: Unknown module: javafx.controls specified to --add-exports
WARNING: Unknown module: javafx.controls specified to --add-opens
2026-12-04T16:28:45.990111379Z main ERROR Log4j API could not find a logging provider.

(java:23646): dbind-WARNING **: 16:28:48.078: AT-SPI: Error retrieving accessibility bus address: org.freedesktop.DBus.Error.ServiceUnknown: The name org.a11y.Bus was not provided by any .service files
Processing Autopsy command line options
Completed processing Autopsy command line options
WARNING: A terminally deprecated method in java.lang.System has been called
WARNING: System::setSecurityManager has been called by org.netbeans.TopSecurityManager (file:/opt/autopsy/autopsy-4.23.1/platform/lib/boot.jar)
WARNING: Please consider reporting this to the maintainers of org.netbeans.TopSecurityManager
WARNING: System::setSecurityManager will be removed in a future release
Dismissed Autopsy first-run Information dialog.
Processing 'List All Data Sources' command
Job processing task finished

~~~

**Autopsy ingest console result**

~~~text
WARNING: Unknown module: javafx.base specified to --add-exports
WARNING: Unknown module: javafx.controls specified to --add-exports
WARNING: Unknown module: javafx.controls specified to --add-opens
2026-12-04T14:56:56.142121628Z main ERROR Log4j API could not find a logging provider.

(java:24310): dbind-WARNING **: 14:56:56.655: AT-SPI: Error retrieving accessibility bus address: org.freedesktop.DBus.Error.ServiceUnknown: The name org.a11y.Bus was not provided by any .service files
Processing Autopsy command line options
Completed processing Autopsy command line options
WARNING: A terminally deprecated method in java.lang.System has been called
WARNING: System::setSecurityManager has been called by org.netbeans.TopSecurityManager (file:/opt/autopsy/autopsy-4.23.1/platform/lib/boot.jar)
WARNING: Please consider reporting this to the maintainers of org.netbeans.TopSecurityManager
WARNING: System::setSecurityManager will be removed in a future release
Processing 'Run Ingest' command
Job processing task finished
Existing completed Autopsy ingest found for data source object 1; reusing verified case.

~~~

## Appendix C. Screenshot register

The genuine application screenshots are placed beside the findings they support in the main report:

- Figure 1 — HashMyFiles source and working-copy comparison (Task 1)
- Figures 2–3 — Thunderbird phishing email and original message source (Task 3: email)
- Figures 4–5 — Wireshark C2 endpoint and upload destination filters (Task 3: network)
- Figure 6 — Autopsy native case and registered workstation data source (Task 3: disk)

The Autopsy case screenshot demonstrates case/data-source registration only. Sleuth Kit output supports the listed file-system findings. No GUI screenshot is claimed for a fresh Volatility run because the original raw memory image was not supplied.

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
