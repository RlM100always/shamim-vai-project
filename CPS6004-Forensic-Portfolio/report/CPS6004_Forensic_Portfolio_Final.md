## Executive Summary

Evidence supports a phishing-led compromise of project manager L. Patel’s workstation, WS-LPATEL, on 17 September 2026. A supplier-themed email led to a review page and viewer ZIP download, followed by hidden PowerShell, scheduled-task persistence, access to five confidential North Sea Array Expansion files and outbound traffic to an unapproved file-sharing service.

Twelve short TLS sessions to telemetry-sync.example followed a near five-minute pattern. Two wired upload sessions to vaultshare-files.example carried an estimated 48,649,688 TCP payload bytes, matching the DLP alert. The resumed session ended with a proxy HTTP 200 response, so upload completion at network/proxy level is probable. Remote retention of a file matching the EDR archive hash is not proven because TLS content is encrypted and no remote receipt is available.

Wireshark/TShark, Sleuth Kit and Autopsy were run on the supplied evidence. Memory conclusions rely on the supplied Volatility 3 triage export because the raw 8 GB memory image was not included. The reduced 32 MiB disk image and source discrepancies limit the conclusions.


## Task 1 – Evidence Handling and Integrity

The original St Mary’s assessment archive was retained unchanged and extracted into a separate working area. Its recorded size is 438,732 bytes; its MD5 is 68107101bb02ff23fc0cc8dd0adeef92 and its SHA-256 is 341f3a1029f166313f4a61efafc3be8ca46e37916df9d405164b9a319616c15f. The supplementary manifest was checked against the extracted PCAPNG, workstation image and Volatility triage export. Their SHA-256 values matched the manifest.

For Task 1, GNU coreutils 9.7 calculated MD5 and SHA-256 for Task1_Evidence_Sample.txt and a separate analysis copy. The sample is 3,328 bytes. The commands used were md5sum and sha256sum on the source, followed by the same commands on the working copy.

| Item | MD5 | SHA-256 |
|---|---|---|
| Task1_Evidence_Sample.txt | 1a7782c4976c7eb47509d26ad332cf06 | 32fa2d8537d2a1479fc0d25c5a9d4bd2601d961a1750e76144e0296efab293d5 |
| Analysis copy | 1a7782c4976c7eb47509d26ad332cf06 | 32fa2d8537d2a1479fc0d25c5a9d4bd2601d961a1750e76144e0296efab293d5 |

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

---

# Appendices

## Appendix A. Evidence integrity and toolchain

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

## Appendix B. Selected network, disk and Autopsy outputs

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

**Disk partition and filesystem**

~~~text
DOS Partition Table
Offset Sector: 0
Units are in 512-byte sectors

      Slot      Start        End          Length       Description
000:  Meta      0000000000   0000000000   0000000001   Primary Table (#0)
001:  -------   0000000000   0000002047   0000002048   Unallocated
002:  000:000   0000002048   0000065535   0000063488   Win95 FAT16 (0x0e)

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

**File entries**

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

r/r * 1349:	USERS/LPATEL/APPDATA/ROAMING/_YNC.PS1
r/r * 1990:	WINDOWS/SYSTEM32/TASKS/Microsoft/WINDOWS/UPDATE/TelemetrySync

~~~

**Autopsy JNI and execution record**

~~~text
	linux-vdso.so.1 (0x00007f33dbaa8000)
	libtsk.so.23 => /usr/lib/libtsk.so.23 (0x00007f33db984000)
	libstdc++.so.6 => /usr/lib/x86_64-linux-gnu/libstdc++.so.6 (0x00007f33db600000)
	libc.so.6 => /usr/lib/x86_64-linux-gnu/libc.so.6 (0x00007f33db200000)
	libgcc_s.so.1 => /usr/lib/x86_64-linux-gnu/libgcc_s.so.1 (0x00007f33db956000)
	libvmdk.so.1 => /usr/lib/x86_64-linux-gnu/libvmdk.so.1 (0x00007f33db4e6000)
	libvhdi.so.1 => /usr/lib/x86_64-linux-gnu/libvhdi.so.1 (0x00007f33db0fa000)
	libewf.so.2 => /usr/lib/x86_64-linux-gnu/libewf.so.2 (0x00007f33daf79000)
	libz.so.1 => /usr/lib/x86_64-linux-gnu/libz.so.1 (0x00007f33db938000)
	libafflib.so.0 => /usr/lib/x86_64-linux-gnu/libafflib.so.0 (0x00007f33db8cf000)
	libsqlite3.so.0 => /usr/lib/x86_64-linux-gnu/libsqlite3.so.0 (0x00007f33dae11000)
	libm.so.6 => /usr/lib/x86_64-linux-gnu/libm.so.6 (0x00007f33dad28000)
	/lib64/ld-linux-x86-64.so.2 (0x00007f33dbaaa000)
	libbfio.so.1 => /usr/lib/x86_64-linux-gnu/libbfio.so.1 (0x00007f33db41f000)
	libcrypto.so.3 => /usr/lib/x86_64-linux-gnu/libcrypto.so.3 (0x00007f33da800000)
	libcurl.so.4 => /usr/lib/x86_64-linux-gnu/libcurl.so.4 (0x00007f33da73f000)
	libexpat.so.1 => /usr/lib/x86_64-linux-gnu/libexpat.so.1 (0x00007f33db89e000)
	libpthread.so.0 => /usr/lib/x86_64-linux-gnu/libpthread.so.0 (0x00007f33db897000)
	libnghttp2.so.14 => /usr/lib/x86_64-linux-gnu/libnghttp2.so.14 (0x00007f33da714000)
	libidn2.so.0 => /usr/lib/x86_64-linux-gnu/libidn2.so.0 (0x00007f33da6f2000)
	librtmp.so.1 => /usr/lib/x86_64-linux-gnu/librtmp.so.1 (0x00007f33da6d4000)
	libssh.so.4 => /usr/lib/x86_64-linux-gnu/libssh.so.4 (0x00007f33da662000)
	libpsl.so.5 => /usr/lib/x86_64-linux-gnu/libpsl.so.5 (0x00007f33db881000)
	libssl.so.3 => /usr/lib/x86_64-linux-gnu/libssl.so.3 (0x00007f33da5b8000)
	libgssapi_krb5.so.2 => /usr/lib/x86_64-linux-gnu/libgssapi_krb5.so.2 (0x00007f33da564000)
	libldap.so.2 => /usr/lib/x86_64-linux-gnu/libldap.so.2 (0x00007f33da506000)
	liblber.so.2 => /usr/lib/x86_64-linux-gnu/liblber.so.2 (0x00007f33dad18000)
	libzstd.so.1 => /usr/lib/x86_64-linux-gnu/libzstd.so.1 (0x00007f33da44c000)
	libbrotlidec.so.1 => /usr/lib/x86_64-linux-gnu/libbrotlidec.so.1 (0x00007f33da43e000)
	libunistring.so.5 => /usr/lib/x86_64-linux-gnu/libunistring.so.5 (0x00007f33da291000)
	libgnutls.so.30 => /usr/lib/x86_64-linux-gnu/libgnutls.so.30 (0x00007f33da096000)
	libhogweed.so.6 => /usr/lib/x86_64-linux-gnu/libhogweed.so.6 (0x00007f33da04e000)
	libnettle.so.8 => /usr/lib/x86_64-linux-gnu/libnettle.so.8 (0x00007f33d9ff9000)
	libgmp.so.10 => /usr/lib/x86_64-linux-gnu/libgmp.so.10 (0x00007f33d9f75000)
	libkrb5.so.3 => /usr/lib/x86_64-linux-gnu/libkrb5.so.3 (0x00007f33d9eac000)
	libk5crypto.so.3 => /usr/lib/x86_64-linux-gnu/libk5crypto.so.3 (0x00007f33d9e80000)
	libcom_err.so.2 => /usr/lib/x86_64-linux-gnu/libcom_err.so.2 (0x00007f33db417000)
	libkrb5support.so.0 => /usr/lib/x86_64-linux-gnu/libkrb5support.so.0 (0x00007f33d9e73000)
	libsasl2.so.2 => /usr/lib/x86_64-linux-gnu/libsasl2.so.2 (0x00007f33d9e59000)
	libbrotlicommon.so.1 => /usr/lib/x86_64-linux-gnu/libbrotlicommon.so.1 (0x00007f33d9e36000)
	libp11-kit.so.0 => /usr/lib/x86_64-linux-gnu/libp11-kit.so.0 (0x00007f33d9c92000)
	libtasn1.so.6 => /usr/lib/x86_64-linux-gnu/libtasn1.so.6 (0x00007f33d9c7c000)
	libkeyutils.so.1 => /usr/lib/x86_64-linux-gnu/libkeyutils.so.1 (0x00007f33d9c75000)
	libresolv.so.2 => /usr/lib/x86_64-linux-gnu/libresolv.so.2 (0x00007f33d9c63000)
	libffi.so.8 => /usr/lib/x86_64-linux-gnu/libffi.so.8 (0x00007f33d9c57000)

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

Disabled_Ingest_Modules=Android Analyzer (aLEAPP), Cyber Triage Malware Scanner, Keyword Search, Plaso, YARA Analyzer, iOS Analyzer (iLEAPP)
Enabled_Ingest_Modules=Android Analyzer, Central Repository, DJI Drone Analyzer, Data Source Integrity, Email Parser, Embedded File Extractor, Encryption Detection, Extension Mismatch Detector, File Type Identification, GPX Parser, Hash Lookup, Interesting Files Identifier, PhotoRec Carver, Picture Analyzer, Recent Activity, Virtual Machine Extractor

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

===== Autopsy/Solr process state =====
runner     23044   23043  0 12:00 ?        00:00:00 bash CPS6004-Forensic-Portfolio/scripts/run_autopsy.sh

===== Solr HTTP status =====
curl: (7) Failed to connect to 127.0.0.1 port 23232 after 0 ms: Couldn't connect to server

===== Solr log inventory =====
/opt/autopsy/autopsy-4.23.1/autopsy/solr/server/logs/solr-23232-console.log
/opt/autopsy/autopsy-4.23.1/autopsy/solr/server/logs/solr_gc.log
/opt/autopsy/autopsy-4.23.1/autopsy/solr/server/logs/solr.log
/opt/autopsy/autopsy-4.23.1/autopsy/solr/server/logs/solr_slow_requests.log
===== /opt/autopsy/autopsy-4.23.1/autopsy/solr/server/logs/solr-23232-console.log =====
[0.011s][warning][pagesize] UseLargePages disabled, no large pages configured and available on the system.
2026-12-04 12:00:45.594 INFO  (main) [   ] o.e.j.u.log Logging initialized @1331ms to org.eclipse.jetty.util.log.Slf4jLog
2026-12-04 12:00:45.796 INFO  (main) [   ] o.e.j.s.Server jetty-9.4.44.v20210927; built: 2021-09-27T23:02:44.612Z; git: 8da83308eeca865e495e53ef315a249d63ba9332; jvm 17.0.21.1+2-1-24.04.1-Ubuntu
2026-12-04 12:00:45.827 INFO  (main) [   ] o.e.j.d.p.ScanningAppProvider Deployment monitor [file:///opt/autopsy/autopsy-4.23.1/autopsy/solr/server/contexts/] at interval 0
2026-12-04 12:00:46.089 INFO  (main) [   ] o.e.j.w.StandardDescriptorProcessor NO JSP Support for /solr, did not find org.apache.jasper.servlet.JspServlet
2026-12-04 12:00:46.098 INFO  (main) [   ] o.e.j.s.session DefaultSessionIdManager workerName=node0
2026-12-04 12:00:46.098 INFO  (main) [   ] o.e.j.s.session No SessionScavenger set, using defaults
2026-12-04 12:00:46.100 INFO  (main) [   ] o.e.j.s.session node0 Scavenging every 600000ms
2026-12-04 12:00:46.163 INFO  (main) [   ] o.a.s.s.SolrDispatchFilter Using logger factory org.apache.logging.slf4j.Log4jLoggerFactory
2026-12-04 12:00:46.167 INFO  (main) [   ] o.a.s.s.SolrDispatchFilter  ___      _       Welcome to Apache Solr™ version 8.11.1
2026-12-04 12:00:46.167 INFO  (main) [   ] o.a.s.s.SolrDispatchFilter / __| ___| |_ _   Starting in standalone mode on port 23232
2026-12-04 12:00:46.167 INFO  (main) [   ] o.a.s.s.SolrDispatchFilter \__ \/ _ \ | '_|  Install dir: /opt/autopsy/autopsy-4.23.1/autopsy/solr
2026-12-04 12:00:46.167 INFO  (main) [   ] o.a.s.s.SolrDispatchFilter |___/\___/_|_|    Start time: 2026-12-04T12:00:46.167885441Z
===== /opt/autopsy/autopsy-4.23.1/autopsy/solr/server/logs/solr_gc.log =====
[2026-12-04T12:00:44.282+0000][0.021s] Using G1
[2026-12-04T12:00:44.351+0000][0.090s] Version: 17.0.21.1+2-1-24.04.1-Ubuntu (release)
[2026-12-04T12:00:44.351+0000][0.090s] CPUs: 4 total, 4 available
[2026-12-04T12:00:44.351+0000][0.091s] Memory: 15701M
[2026-12-04T12:00:44.351+0000][0.091s] Large Page Support: Disabled
[2026-12-04T12:00:44.351+0000][0.091s] NUMA Support: Disabled
[2026-12-04T12:00:44.351+0000][0.091s] Compressed Oops: Enabled (32-bit)
[2026-12-04T12:00:44.351+0000][0.091s] Heap Region Size: 1M
[2026-12-04T12:00:44.351+0000][0.091s] Heap Min Capacity: 8M
[2026-12-04T12:00:44.351+0000][0.091s] Heap Initial Capacity: 246M
[2026-12-04T12:00:44.351+0000][0.091s] Heap Max Capacity: 2G
[2026-12-04T12:00:44.351+0000][0.091s] Pre-touch: Enabled
[2026-12-04T12:00:44.351+0000][0.091s] Parallel Workers: 4
[2026-12-04T12:00:44.351+0000][0.091s] Concurrent Workers: 1
[2026-12-04T12:00:44.351+0000][0.091s] Concurrent Refinement Workers: 4
[2026-12-04T12:00:44.351+0000][0.091s] Periodic GC: Disabled
[2026-12-04T12:00:44.357+0000][0.097s] CDS archive(s) mapped at: [0x00007fdff3000000-0x00007fdff3bcb000-0x00007fdff3bcb000), size 12365824, SharedBaseAddress: 0x00007fdff3000000, ArchiveRelocationMode: 1.
[2026-12-04T12:00:44.357+0000][0.097s] Compressed class space mapped at: 0x00007fdff4000000-0x00007fe034000000, reserved size: 1073741824
[2026-12-04T12:00:44.357+0000][0.097s] Narrow klass base: 0x00007fdff3000000, Narrow klass shift: 0, Narrow klass range: 0x100000000
[2026-12-04T12:00:45.037+0000][0.777s] GC(0) Pause Young (Normal) (G1 Evacuation Pause)
[2026-12-04T12:00:45.037+0000][0.777s] GC(0) Using 4 workers of 4 for evacuation
[2026-12-04T12:00:45.046+0000][0.785s] GC(0)   Pre Evacuate Collection Set: 0.07ms
[2026-12-04T12:00:45.046+0000][0.785s] GC(0)   Merge Heap Roots: 0.07ms
[2026-12-04T12:00:45.046+0000][0.785s] GC(0)   Evacuate Collection Set: 7.62ms
[2026-12-04T12:00:45.046+0000][0.785s] GC(0)   Post Evacuate Collection Set: 0.32ms
[2026-12-04T12:00:45.046+0000][0.785s] GC(0)   Other: 0.09ms
[2026-12-04T12:00:45.046+0000][0.785s] GC(0) Eden regions: 17->0(31)
[2026-12-04T12:00:45.046+0000][0.785s] GC(0) Survivor regions: 0->3(3)
[2026-12-04T12:00:45.046+0000][0.785s] GC(0) Old regions: 0->0
[2026-12-04T12:00:45.046+0000][0.785s] GC(0) Archive regions: 2->2
[2026-12-04T12:00:45.046+0000][0.785s] GC(0) Humongous regions: 0->0
[2026-12-04T12:00:45.046+0000][0.785s] GC(0) Metaspace: 6266K(6464K)->6266K(6464K) NonClass: 5519K(5632K)->5519K(5632K) Class: 746K(832K)->746K(832K)
[2026-12-04T12:00:45.046+0000][0.785s] GC(0) Pause Young (Normal) (G1 Evacuation Pause) 17M->3M(248M) 8.237ms
[2026-12-04T12:00:45.046+0000][0.785s] GC(0) User=0.01s Sys=0.00s Real=0.01s
[2026-12-04T12:00:45.855+0000][1.594s] GC(1) Pause Young (Normal) (G1 Evacuation Pause)
[2026-12-04T12:00:45.855+0000][1.594s] GC(1) Using 4 workers of 4 for evacuation
[2026-12-04T12:00:45.881+0000][1.620s] GC(1)   Pre Evacuate Collection Set: 0.09ms
[2026-12-04T12:00:45.881+0000][1.620s] GC(1)   Merge Heap Roots: 0.06ms
[2026-12-04T12:00:45.881+0000][1.620s] GC(1)   Evacuate Collection Set: 24.22ms
[2026-12-04T12:00:45.881+0000][1.620s] GC(1)   Post Evacuate Collection Set: 0.95ms
[2026-12-04T12:00:45.881+0000][1.620s] GC(1)   Other: 0.09ms
[2026-12-04T12:00:45.881+0000][1.620s] GC(1) Eden regions: 29->0(33)
[2026-12-04T12:00:45.881+0000][1.620s] GC(1) Survivor regions: 3->4(4)
[2026-12-04T12:00:45.881+0000][1.620s] GC(1) Old regions: 0->8
[2026-12-04T12:00:45.881+0000][1.620s] GC(1) Archive regions: 2->2
[2026-12-04T12:00:45.881+0000][1.620s] GC(1) Humongous regions: 4->4
[2026-12-04T12:00:45.881+0000][1.620s] GC(1) Metaspace: 14775K(14976K)->14775K(14976K) NonClass: 13014K(13120K)->13014K(13120K) Class: 1760K(1856K)->1760K(1856K)
[2026-12-04T12:00:45.881+0000][1.620s] GC(1) Pause Young (Normal) (G1 Evacuation Pause) 36M->16M(248M) 25.465ms
[2026-12-04T12:00:45.881+0000][1.620s] GC(1) User=0.03s Sys=0.00s Real=0.03s
[2026-12-04T12:00:46.183+0000][1.922s] GC(2) Pause Young (Normal) (G1 Evacuation Pause)
[2026-12-04T12:00:46.183+0000][1.922s] GC(2) Using 4 workers of 4 for evacuation
[2026-12-04T12:00:46.196+0000][1.935s] GC(2)   Pre Evacuate Collection Set: 0.07ms
[2026-12-04T12:00:46.196+0000][1.935s] GC(2)   Merge Heap Roots: 0.06ms
[2026-12-04T12:00:46.196+0000][1.935s] GC(2)   Evacuate Collection Set: 9.68ms
[2026-12-04T12:00:46.196+0000][1.935s] GC(2)   Post Evacuate Collection Set: 2.40ms
[2026-12-04T12:00:46.196+0000][1.935s] GC(2)   Other: 0.12ms
[2026-12-04T12:00:46.196+0000][1.935s] GC(2) Eden regions: 33->0(70)
[2026-12-04T12:00:46.196+0000][1.935s] GC(2) Survivor regions: 4->5(5)
[2026-12-04T12:00:46.196+0000][1.935s] GC(2) Old regions: 8->15
[2026-12-04T12:00:46.196+0000][1.935s] GC(2) Archive regions: 2->2
[2026-12-04T12:00:46.196+0000][1.935s] GC(2) Humongous regions: 4->4
[2026-12-04T12:00:46.196+0000][1.935s] GC(2) Metaspace: 17144K(17408K)->17144K(17408K) NonClass: 15124K(15232K)->15124K(15232K) Class: 2020K(2176K)->2020K(2176K)
[2026-12-04T12:00:46.196+0000][1.935s] GC(2) Pause Young (Normal) (G1 Evacuation Pause) 49M->24M(248M) 12.394ms
[2026-12-04T12:00:46.196+0000][1.935s] GC(2) User=0.03s Sys=0.00s Real=0.01s
[2026-12-04T12:00:46.413+0000][2.152s] GC(3) Pause Young (Concurrent Start) (Metadata GC Threshold)
[2026-12-04T12:00:46.413+0000][2.152s] GC(3) Using 4 workers of 4 for evacuation
[2026-12-04T12:00:46.417+0000][2.156s] GC(3)   Pre Evacuate Collection Set: 0.09ms
[2026-12-04T12:00:46.417+0000][2.156s] GC(3)   Merge Heap Roots: 0.05ms
[2026-12-04T12:00:46.417+0000][2.156s] GC(3)   Evacuate Collection Set: 3.31ms
[2026-12-04T12:00:46.417+0000][2.156s] GC(3)   Post Evacuate Collection Set: 0.29ms
[2026-12-04T12:00:46.417+0000][2.156s] GC(3)   Other: 0.12ms
[2026-12-04T12:00:46.417+0000][2.156s] GC(3) Eden regions: 22->0(134)
[2026-12-04T12:00:46.417+0000][2.156s] GC(3) Survivor regions: 5->6(10)
[2026-12-04T12:00:46.417+0000][2.156s] GC(3) Old regions: 15->15
[2026-12-04T12:00:46.417+0000][2.156s] GC(3) Archive regions: 2->2
[2026-12-04T12:00:46.417+0000][2.156s] GC(3) Humongous regions: 4->4
[2026-12-04T12:00:46.417+0000][2.156s] GC(3) Metaspace: 21298K(21504K)->21298K(21504K) NonClass: 18849K(18944K)->18849K(18944K) Class: 2449K(2560K)->2449K(2560K)
[2026-12-04T12:00:46.417+0000][2.156s] GC(3) Pause Young (Concurrent Start) (Metadata GC Threshold) 45M->24M(248M) 3.910ms
[2026-12-04T12:00:46.417+0000][2.156s] GC(3) User=0.00s Sys=0.00s Real=0.00s
[2026-12-04T12:00:46.417+0000][2.156s] GC(4) Concurrent Mark Cycle
[2026-12-04T12:00:46.417+0000][2.156s] GC(4) Concurrent Clear Claimed Marks
[2026-12-04T12:00:46.417+0000][2.156s] GC(4) Concurrent Clear Claimed Marks 0.016ms
[2026-12-04T12:00:46.417+0000][2.156s] GC(4) Concurrent Scan Root Regions
[2026-12-04T12:00:46.418+0000][2.158s] GC(4) Concurrent Scan Root Regions 1.183ms
[2026-12-04T12:00:46.418+0000][2.158s] GC(4) Concurrent Mark
[2026-12-04T12:00:46.418+0000][2.158s] GC(4) Concurrent Mark From Roots
[2026-12-04T12:00:46.418+0000][2.158s] GC(4) Using 1 workers of 1 for marking
[2026-12-04T12:00:46.437+0000][2.176s] GC(4) Concurrent Mark From Roots 18.215ms
[2026-12-04T12:00:46.437+0000][2.176s] GC(4) Concurrent Preclean
[2026-12-04T12:00:46.437+0000][2.176s] GC(4) Concurrent Preclean 0.082ms
[2026-12-04T12:00:46.437+0000][2.176s] GC(4) Pause Remark
[2026-12-04T12:00:46.440+0000][2.179s] GC(4) Pause Remark 28M->28M(104M) 2.745ms
[2026-12-04T12:00:46.440+0000][2.179s] GC(4) User=0.00s Sys=0.00s Real=0.01s
[2026-12-04T12:00:46.440+0000][2.179s] GC(4) Concurrent Mark 21.217ms
[2026-12-04T12:00:46.440+0000][2.179s] GC(4) Concurrent Rebuild Remembered Sets
[2026-12-04T12:00:46.450+0000][2.190s] GC(4) Concurrent Rebuild Remembered Sets 10.777ms
[2026-12-04T12:00:46.451+0000][2.190s] GC(4) Pause Cleanup
[2026-12-04T12:00:46.451+0000][2.190s] GC(4) Pause Cleanup 29M->29M(104M) 0.058ms
[2026-12-04T12:00:46.451+0000][2.190s] GC(4) User=0.00s Sys=0.00s Real=0.00s
[2026-12-04T12:00:46.451+0000][2.190s] GC(4) Concurrent Cleanup for Next Mark
[2026-12-04T12:00:46.451+0000][2.190s] GC(4) Concurrent Cleanup for Next Mark 0.186ms
[2026-12-04T12:00:46.451+0000][2.190s] GC(4) Concurrent Mark Cycle 33.626ms
[2026-12-04T12:00:47.426+0000][3.165s] GC(5) Pause Young (Concurrent Start) (G1 Evacuation Pause)
[2026-12-04T12:00:47.426+0000][3.165s] GC(5) Using 4 workers of 4 for evacuation
[2026-12-04T12:00:47.435+0000][3.174s] GC(5)   Pre Evacuate Collection Set: 0.10ms
[2026-12-04T12:00:47.435+0000][3.174s] GC(5)   Merge Heap Roots: 0.07ms
[2026-12-04T12:00:47.435+0000][3.174s] GC(5)   Evacuate Collection Set: 7.64ms
[2026-12-04T12:00:47.435+0000][3.174s] GC(5)   Post Evacuate Collection Set: 0.96ms
[2026-12-04T12:00:47.435+0000][3.174s] GC(5)   Other: 0.14ms
[2026-12-04T12:00:47.435+0000][3.174s] GC(5) Eden regions: 56->0(45)
[2026-12-04T12:00:47.435+0000][3.174s] GC(5) Survivor regions: 6->5(8)
[2026-12-04T12:00:47.435+0000][3.174s] GC(5) Old regions: 15->20
[2026-12-04T12:00:47.435+0000][3.174s] GC(5) Archive regions: 2->2
[2026-12-04T12:00:47.435+0000][3.174s] GC(5) Humongous regions: 4->4
[2026-12-04T12:00:47.435+0000][3.174s] GC(5) Metaspace: 31120K(31424K)->31120K(31424K) NonClass: 27514K(27648K)->27514K(27648K) Class: 3606K(3776K)->3606K(3776K)
[2026-12-04T12:00:47.435+0000][3.174s] GC(5) Pause Young (Concurrent Start) (G1 Evacuation Pause) 80M->28M(104M) 8.929ms
[2026-12-04T12:00:47.435+0000][3.174s] GC(5) User=0.02s Sys=0.00s Real=0.01s
[2026-12-04T12:00:47.435+0000][3.174s] GC(6) Concurrent Mark Cycle
[2026-12-04T12:00:47.435+0000][3.174s] GC(6) Concurrent Clear Claimed Marks
[2026-12-04T12:00:47.435+0000][3.174s] GC(6) Concurrent Clear Claimed Marks 0.016ms
[2026-12-04T12:00:47.435+0000][3.174s] GC(6) Concurrent Scan Root Regions
[2026-12-04T12:00:47.437+0000][3.176s] GC(6) Concurrent Scan Root Regions 2.701ms
[2026-12-04T12:00:47.437+0000][3.176s] GC(6) Concurrent Mark
[2026-12-04T12:00:47.437+0000][3.176s] GC(6) Concurrent Mark From Roots
[2026-12-04T12:00:47.437+0000][3.176s] GC(6) Using 1 workers of 1 for marking
[2026-12-04T12:00:47.465+0000][3.204s] GC(6) Concurrent Mark From Roots 27.801ms
[2026-12-04T12:00:47.465+0000][3.204s] GC(6) Concurrent Preclean
[2026-12-04T12:00:47.465+0000][3.204s] GC(6) Concurrent Preclean 0.069ms
[2026-12-04T12:00:47.465+0000][3.205s] GC(6) Pause Remark
[2026-12-04T12:00:47.468+0000][3.207s] GC(6) Pause Remark 30M->30M(104M) 2.523ms
[2026-12-04T12:00:47.468+0000][3.207s] GC(6) User=0.01s Sys=0.00s Real=0.00s
[2026-12-04T12:00:47.469+0000][3.208s] GC(6) Concurrent Mark 31.953ms
[2026-12-04T12:00:47.469+0000][3.208s] GC(6) Concurrent Rebuild Remembered Sets
[2026-12-04T12:00:47.478+0000][3.217s] GC(6) Concurrent Rebuild Remembered Sets 8.964ms
[2026-12-04T12:00:47.479+0000][3.218s] GC(6) Pause Cleanup
[2026-12-04T12:00:47.479+0000][3.218s] GC(6) Pause Cleanup 30M->30M(104M) 0.057ms
[2026-12-04T12:00:47.479+0000][3.218s] GC(6) User=0.00s Sys=0.00s Real=0.00s
[2026-12-04T12:00:47.479+0000][3.218s] GC(6) Concurrent Cleanup for Next Mark
[2026-12-04T12:00:47.479+0000][3.218s] GC(6) Concurrent Cleanup for Next Mark 0.174ms
[2026-12-04T12:00:47.479+0000][3.218s] GC(6) Concurrent Mark Cycle 44.208ms
[2026-12-04T12:00:49.916+0000][5.655s] GC(7) Pause Young (Normal) (G1 Evacuation Pause)
[2026-12-04T12:00:49.916+0000][5.655s] GC(7) Using 4 workers of 4 for evacuation
[2026-12-04T12:00:49.921+0000][5.660s] GC(7)   Pre Evacuate Collection Set: 0.06ms
[2026-12-04T12:00:49.921+0000][5.660s] GC(7)   Merge Heap Roots: 0.05ms
[2026-12-04T12:00:49.921+0000][5.660s] GC(7)   Evacuate Collection Set: 4.28ms
[2026-12-04T12:00:49.921+0000][5.660s] GC(7)   Post Evacuate Collection Set: 0.33ms
[2026-12-04T12:00:49.921+0000][5.660s] GC(7)   Other: 0.09ms
[2026-12-04T12:00:49.921+0000][5.660s] GC(7) Eden regions: 45->0(43)
[2026-12-04T12:00:49.921+0000][5.660s] GC(7) Survivor regions: 5->4(7)
[2026-12-04T12:00:49.921+0000][5.660s] GC(7) Old regions: 20->25
[2026-12-04T12:00:49.921+0000][5.660s] GC(7) Archive regions: 2->2
[2026-12-04T12:00:49.921+0000][5.660s] GC(7) Humongous regions: 4->4
[2026-12-04T12:00:49.921+0000][5.660s] GC(7) Metaspace: 40603K(40896K)->40603K(40896K) NonClass: 35673K(35840K)->35673K(35840K) Class: 4929K(5056K)->4929K(5056K)
[2026-12-04T12:00:49.921+0000][5.660s] GC(7) Pause Young (Normal) (G1 Evacuation Pause) 73M->31M(104M) 4.846ms
[2026-12-04T12:00:49.921+0000][5.660s] GC(7) User=0.02s Sys=0.00s Real=0.01s
[2026-12-04T12:00:55.782+0000][11.521s] Heap
[2026-12-04T12:00:55.782+0000][11.521s]  garbage-first heap   total 106496K, used 77635K [0x0000000080000000, 0x0000000100000000)
[2026-12-04T12:00:55.782+0000][11.521s]   region size 1024K, 46 young (47104K), 4 survivors (4096K)
[2026-12-04T12:00:55.782+0000][11.521s]  Metaspace       used 45925K, committed 46208K, reserved 1114112K
[2026-12-04T12:00:55.782+0000][11.521s]   class space    used 5597K, committed 5760K, reserved 1048576K
===== /opt/autopsy/autopsy-4.23.1/autopsy/solr/server/logs/solr.log =====
2026-12-04 12:00:45.594 INFO  (main) [   ] o.e.j.u.log Logging initialized @1331ms to org.eclipse.jetty.util.log.Slf4jLog
2026-12-04 12:00:45.796 INFO  (main) [   ] o.e.j.s.Server jetty-9.4.44.v20210927; built: 2021-09-27T23:02:44.612Z; git: 8da83308eeca865e495e53ef315a249d63ba9332; jvm 17.0.21.1+2-1-24.04.1-Ubuntu
2026-12-04 12:00:45.827 INFO  (main) [   ] o.e.j.d.p.ScanningAppProvider Deployment monitor [file:///opt/autopsy/autopsy-4.23.1/autopsy/solr/server/contexts/] at interval 0
2026-12-04 12:00:46.089 INFO  (main) [   ] o.e.j.w.StandardDescriptorProcessor NO JSP Support for /solr, did not find org.apache.jasper.servlet.JspServlet
2026-12-04 12:00:46.098 INFO  (main) [   ] o.e.j.s.session DefaultSessionIdManager workerName=node0
2026-12-04 12:00:46.098 INFO  (main) [   ] o.e.j.s.session No SessionScavenger set, using defaults
2026-12-04 12:00:46.100 INFO  (main) [   ] o.e.j.s.session node0 Scavenging every 600000ms
2026-12-04 12:00:46.163 INFO  (main) [   ] o.a.s.s.SolrDispatchFilter Using logger factory org.apache.logging.slf4j.Log4jLoggerFactory
2026-12-04 12:00:46.167 INFO  (main) [   ] o.a.s.s.SolrDispatchFilter  ___      _       Welcome to Apache Solr™ version 8.11.1
2026-12-04 12:00:46.167 INFO  (main) [   ] o.a.s.s.SolrDispatchFilter / __| ___| |_ _   Starting in standalone mode on port 23232
2026-12-04 12:00:46.167 INFO  (main) [   ] o.a.s.s.SolrDispatchFilter \__ \/ _ \ | '_|  Install dir: /opt/autopsy/autopsy-4.23.1/autopsy/solr
2026-12-04 12:00:46.167 INFO  (main) [   ] o.a.s.s.SolrDispatchFilter |___/\___/_|_|    Start time: 2026-12-04T12:00:46.167885441Z
2026-12-04 12:00:46.179 INFO  (main) [   ] o.a.s.c.SolrPaths Using system property solr.solr.home: /home/runner/.autopsy/cps6004/solr
2026-12-04 12:00:46.179 INFO  (main) [   ] o.a.s.c.SolrXmlConfig Loading container configuration from /home/runner/.autopsy/cps6004/solr/solr.xml
2026-12-04 12:00:46.283 INFO  (main) [   ] o.a.s.c.SolrXmlConfig MBean server found: com.sun.jmx.mbeanserver.JmxMBeanServer@2e8c1c9b, but no JMX reporters were configured - adding default JMX reporter.
2026-12-04 12:00:46.800 INFO  (main) [   ] o.a.s.c.CoreContainer Allowing use of paths: [_ALL_]
2026-12-04 12:00:46.833 INFO  (main) [   ] o.a.s.h.c.HttpShardHandlerFactory Host whitelist initialized: WhitelistHostChecker [whitelistHosts=null, whitelistHostCheckingEnabled=true]
2026-12-04 12:00:46.967 WARN  (main) [   ] o.e.j.u.s.S.config Trusting all certificates configured for Client@5833f5cd[provider=null,keyStore=null,trustStore=null]
2026-12-04 12:00:46.967 WARN  (main) [   ] o.e.j.u.s.S.config No Client EndPointIdentificationAlgorithm configured for Client@5833f5cd[provider=null,keyStore=null,trustStore=null]
2026-12-04 12:00:47.101 WARN  (main) [   ] o.e.j.u.s.S.config Trusting all certificates configured for Client@17690e14[provider=null,keyStore=null,trustStore=null]
2026-12-04 12:00:47.101 WARN  (main) [   ] o.e.j.u.s.S.config No Client EndPointIdentificationAlgorithm configured for Client@17690e14[provider=null,keyStore=null,trustStore=null]
2026-12-04 12:00:47.167 WARN  (main) [   ] o.a.s.c.CoreContainer Not all security plugins configured!  authentication=disabled authorization=disabled.  Solr is only as secure as you make it. Consider configuring authentication/authorization before exposing Solr to users internal or external.  See https://s.apache.org/solrsecurity for more info
2026-12-04 12:00:47.338 INFO  (main) [   ] o.a.s.c.TransientSolrCoreCacheDefault Allocating transient core cache for max 2147483647 cores with initial capacity of 1024
2026-12-04 12:00:47.354 INFO  (main) [   ] o.a.s.h.a.MetricsHistoryHandler No .system collection, keeping metrics history in memory.
2026-12-04 12:00:47.443 INFO  (main) [   ] o.a.s.m.r.SolrJmxReporter JMX monitoring for 'solr.node' (registry 'solr.node') enabled at server: com.sun.jmx.mbeanserver.JmxMBeanServer@2e8c1c9b
2026-12-04 12:00:47.444 INFO  (main) [   ] o.a.s.m.r.SolrJmxReporter JMX monitoring for 'solr.jvm' (registry 'solr.jvm') enabled at server: com.sun.jmx.mbeanserver.JmxMBeanServer@2e8c1c9b
2026-12-04 12:00:47.451 INFO  (main) [   ] o.a.s.m.r.SolrJmxReporter JMX monitoring for 'solr.jetty' (registry 'solr.jetty') enabled at server: com.sun.jmx.mbeanserver.JmxMBeanServer@2e8c1c9b
2026-12-04 12:00:47.482 INFO  (main) [   ] o.a.s.c.CorePropertiesLocator Found 0 core definitions underneath /home/runner/.autopsy/cps6004/solr
2026-12-04 12:00:47.537 INFO  (main) [   ] o.e.j.s.h.ContextHandler Started o.e.j.w.WebAppContext@1eb6749b{/solr,file:///opt/autopsy/autopsy-4.23.1/autopsy/solr/server/solr-webapp/webapp/,AVAILABLE}{/opt/autopsy/autopsy-4.23.1/autopsy/solr/server/solr-webapp/webapp}
2026-12-04 12:00:47.541 INFO  (main) [   ] o.e.j.s.AbstractConnector Started ServerConnector@906d29b{HTTP/1.1, (http/1.1, h2c)}{0.0.0.0:23232}
2026-12-04 12:00:47.541 INFO  (main) [   ] o.e.j.s.Server Started @3279ms
2026-12-04 12:00:49.178 INFO  (qtp1482246673-22) [   ] o.a.s.s.HttpSolrCall [admin] webapp=null path=/admin/cores params={action=STATUS&indexInfo=true&wt=javabin&version=2} status=0 QTime=19
2026-12-04 12:00:49.255 INFO  (qtp1482246673-18) [   ] o.a.s.s.HttpSolrCall [admin] webapp=null path=/admin/cores params={action=STATUS&indexInfo=true&wt=javabin&version=2} status=0 QTime=0
2026-12-04 12:00:49.260 INFO  (qtp1482246673-18) [   ] o.a.s.s.HttpSolrCall [admin] webapp=null path=/admin/cores params={action=STATUS&indexInfo=true&wt=javabin&version=2} status=0 QTime=0
2026-12-04 12:00:49.264 INFO  (qtp1482246673-21) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.s.HttpSolrCall [admin] webapp=null path=/admin/cores params={core=stmarys_inc_2026_441_20261204_043653_20261204_043654&action=STATUS&indexInfo=true&wt=javabin&version=2} status=0 QTime=0
2026-12-04 12:00:49.269 INFO  (qtp1482246673-21) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.h.a.CoreAdminOperation core create command loadOnStartup=false&transient=true&dataDir=/home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/cases/StMarys_INC_2026_441_2026_12_04_04_36_53/ModuleOutput/keywordsearch/data/solr8_schema2.3&name=stmarys_inc_2026_441_20261204_043653_20261204_043654&action=CREATE&configSet=AutopsyConfig&wt=javabin&version=2
2026-12-04 12:00:49.319 WARN  (qtp1482246673-21) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.c.SolrConfig Couldn't add files from /home/runner/.autopsy/cps6004/solr/configsets/AutopsyConfig/../../../contrib/extraction/lib filtered by .*\.jar to classpath: java.nio.file.NoSuchFileException: /home/runner/.autopsy/cps6004/solr/configsets/AutopsyConfig/../../../contrib/extraction/lib
2026-12-04 12:00:49.319 WARN  (qtp1482246673-21) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.c.SolrConfig Couldn't add files from /home/runner/.autopsy/cps6004/solr/configsets/AutopsyConfig/../../../dist filtered by apache-solr-cell-\d.*\.jar to classpath: java.nio.file.NoSuchFileException: /home/runner/.autopsy/cps6004/solr/configsets/AutopsyConfig/../../../dist
2026-12-04 12:00:49.319 WARN  (qtp1482246673-21) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.c.SolrConfig Couldn't add files from /home/runner/.autopsy/cps6004/solr/configsets/AutopsyConfig/../../../contrib/clustering/lib filtered by .*\.jar to classpath: java.nio.file.NoSuchFileException: /home/runner/.autopsy/cps6004/solr/configsets/AutopsyConfig/../../../contrib/clustering/lib
2026-12-04 12:00:49.319 WARN  (qtp1482246673-21) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.c.SolrConfig Couldn't add files from /home/runner/.autopsy/cps6004/solr/configsets/AutopsyConfig/../../../dist filtered by apache-solr-clustering-\d.*\.jar to classpath: java.nio.file.NoSuchFileException: /home/runner/.autopsy/cps6004/solr/configsets/AutopsyConfig/../../../dist
2026-12-04 12:00:49.319 WARN  (qtp1482246673-21) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.c.SolrConfig Couldn't add files from /home/runner/.autopsy/cps6004/solr/configsets/AutopsyConfig/../../../contrib/langid/lib filtered by .*\.jar to classpath: java.nio.file.NoSuchFileException: /home/runner/.autopsy/cps6004/solr/configsets/AutopsyConfig/../../../contrib/langid/lib
2026-12-04 12:00:49.319 WARN  (qtp1482246673-21) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.c.SolrConfig Couldn't add files from /home/runner/.autopsy/cps6004/solr/configsets/AutopsyConfig/../../../dist filtered by apache-solr-langid-\d.*\.jar to classpath: java.nio.file.NoSuchFileException: /home/runner/.autopsy/cps6004/solr/configsets/AutopsyConfig/../../../dist
2026-12-04 12:00:49.319 WARN  (qtp1482246673-21) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.c.SolrConfig Couldn't add files from /home/runner/.autopsy/cps6004/solr/configsets/AutopsyConfig/../../../contrib/velocity/lib filtered by .*\.jar to classpath: java.nio.file.NoSuchFileException: /home/runner/.autopsy/cps6004/solr/configsets/AutopsyConfig/../../../contrib/velocity/lib
2026-12-04 12:00:49.319 WARN  (qtp1482246673-21) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.c.SolrConfig Couldn't add files from /home/runner/.autopsy/cps6004/solr/configsets/AutopsyConfig/../../../dist filtered by apache-solr-velocity-\d.*\.jar to classpath: java.nio.file.NoSuchFileException: /home/runner/.autopsy/cps6004/solr/configsets/AutopsyConfig/../../../dist
2026-12-04 12:00:49.320 WARN  (qtp1482246673-21) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.c.SolrConfig Couldn't add files from /total/crap/dir/ignored filtered by null to classpath: java.nio.file.NoSuchFileException: /total/crap/dir/ignored
2026-12-04 12:00:49.322 INFO  (qtp1482246673-21) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.c.SolrConfig Using Lucene MatchVersion: 8.6.3
2026-12-04 12:00:49.363 WARN  (qtp1482246673-21) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.c.SolrConfig solrconfig.xml: <jmx> is no longer supported, use solr.xml:/metrics/reporter section instead
2026-12-04 12:00:49.384 INFO  (qtp1482246673-21) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.s.ManagedIndexSchemaFactory The schema is configured as managed, but managed schema resource managed-schema  not found - loading non-managed schema schema.xml instead
2026-12-04 12:00:49.405 INFO  (qtp1482246673-21) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.s.IndexSchema Schema name=Autopsy Keyword Search
2026-12-04 12:00:49.713 INFO  (qtp1482246673-21) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.s.IndexSchema Loaded schema Autopsy Keyword Search/2.3 with uniqueid field id
2026-12-04 12:00:49.752 INFO  (qtp1482246673-21) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.s.ManagedIndexSchema Upgraded to managed schema at /home/runner/.autopsy/cps6004/solr/configsets/AutopsyConfig/conf/managed-schema
2026-12-04 12:00:49.755 INFO  (qtp1482246673-21) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.s.ManagedIndexSchemaFactory After upgrading to managed schema, renamed the non-managed schema /home/runner/.autopsy/cps6004/solr/configsets/AutopsyConfig/conf/schema.xml to /home/runner/.autopsy/cps6004/solr/configsets/AutopsyConfig/conf/schema.xml.bak
2026-12-04 12:00:49.755 INFO  (qtp1482246673-21) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.c.CoreContainer Creating SolrCore 'stmarys_inc_2026_441_20261204_043653_20261204_043654' using configuration from configset /home/runner/.autopsy/cps6004/solr/configsets/AutopsyConfig, trusted=true
2026-12-04 12:00:49.762 INFO  (qtp1482246673-21) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.m.r.SolrJmxReporter JMX monitoring for 'solr.core.stmarys_inc_2026_441_20261204_043653_20261204_043654' (registry 'solr.core.stmarys_inc_2026_441_20261204_043653_20261204_043654') enabled at server: com.sun.jmx.mbeanserver.JmxMBeanServer@2e8c1c9b
2026-12-04 12:00:49.773 INFO  (qtp1482246673-21) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.c.SolrCore [[stmarys_inc_2026_441_20261204_043653_20261204_043654] ] Opening new SolrCore at [/home/runner/.autopsy/cps6004/solr/stmarys_inc_2026_441_20261204_043653_20261204_043654], dataDir=[/home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/cases/StMarys_INC_2026_441_2026_12_04_04_36_53/ModuleOutput/keywordsearch/data/solr8_schema2.3/]
2026-12-04 12:00:49.867 INFO  (qtp1482246673-21) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.r.XSLTResponseWriter xsltCacheLifetimeSeconds=5
2026-12-04 12:00:50.024 INFO  (qtp1482246673-21) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.u.UpdateHandler Using UpdateLog implementation: org.apache.solr.update.UpdateLog
2026-12-04 12:00:50.024 INFO  (qtp1482246673-21) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.u.UpdateLog Initializing UpdateLog: dataDir= defaultSyncLevel=FLUSH numRecordsToKeep=100 maxNumLogsToKeep=10 numVersionBuckets=65536
2026-12-04 12:00:50.028 INFO  (qtp1482246673-21) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.u.CommitTracker Hard AutoCommit: if uncommitted for 300000ms; 
2026-12-04 12:00:50.028 INFO  (qtp1482246673-21) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.u.CommitTracker Soft AutoCommit: disabled
2026-12-04 12:00:50.064 INFO  (qtp1482246673-21) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.r.ManagedResourceStorage File-based storage initialized to use dir: /home/runner/.autopsy/cps6004/solr/configsets/AutopsyConfig/conf
2026-12-04 12:00:50.069 INFO  (qtp1482246673-21) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.h.c.SpellCheckComponent Initializing spell checkers
2026-12-04 12:00:50.072 INFO  (qtp1482246673-21) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.s.DirectSolrSpellChecker init: {name=default,field=name,classname=solr.DirectSolrSpellChecker,distanceMeasure=internal,accuracy=0.5,maxQueryFrequency=0.01,maxEdits=2,minPrefix=1,maxInspections=5,minQueryLength=4}
2026-12-04 12:00:50.076 INFO  (qtp1482246673-21) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.h.c.QueryElevationComponent Loading QueryElevation from: /home/runner/.autopsy/cps6004/solr/configsets/AutopsyConfig/conf/elevate.xml
2026-12-04 12:00:50.083 INFO  (qtp1482246673-21) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.h.ReplicationHandler Commits will be reserved for 10000 ms
2026-12-04 12:00:50.085 INFO  (qtp1482246673-21) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.u.UpdateLog Could not find max version in index or recent updates, using new clock 1883646879423528960
2026-12-04 12:00:50.088 INFO  (qtp1482246673-21) [   ] o.a.s.s.HttpSolrCall [admin] webapp=null path=/admin/cores params={loadOnStartup=false&transient=true&dataDir=/home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/cases/StMarys_INC_2026_441_2026_12_04_04_36_53/ModuleOutput/keywordsearch/data/solr8_schema2.3&name=stmarys_inc_2026_441_20261204_043653_20261204_043654&action=CREATE&configSet=AutopsyConfig&wt=javabin&version=2} status=0 QTime=818
2026-12-04 12:00:50.110 INFO  (searcherExecutor-15-thread-1-processing-x:stmarys_inc_2026_441_20261204_043653_20261204_043654) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.c.S.Request [stmarys_inc_2026_441_20261204_043653_20261204_043654]  webapp=null path=null params={q=static+firstSearcher+warming+in+solrconfig.xml&distrib=false&event=firstSearcher} hits=0 status=0 QTime=22
2026-12-04 12:00:50.110 INFO  (searcherExecutor-15-thread-1-processing-x:stmarys_inc_2026_441_20261204_043653_20261204_043654) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.c.QuerySenderListener QuerySenderListener done.
2026-12-04 12:00:50.111 INFO  (searcherExecutor-15-thread-1-processing-x:stmarys_inc_2026_441_20261204_043653_20261204_043654) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.h.c.SpellCheckComponent Loading spell index for spellchecker: default
2026-12-04 12:00:50.111 INFO  (searcherExecutor-15-thread-1-processing-x:stmarys_inc_2026_441_20261204_043653_20261204_043654) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.h.c.SpellCheckComponent Loading spell index for spellchecker: wordbreak
2026-12-04 12:00:50.114 INFO  (searcherExecutor-15-thread-1-processing-x:stmarys_inc_2026_441_20261204_043653_20261204_043654) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.c.SolrCore [stmarys_inc_2026_441_20261204_043653_20261204_043654]  Registered new searcher autowarm time: 0 ms
2026-12-04 12:00:50.116 INFO  (qtp1482246673-23) [   ] o.a.s.s.HttpSolrCall [admin] webapp=null path=/admin/cores params={core=stmarys_inc_2026_441_20261204_043653_20261204_043654&action=STATUS&indexInfo=true&wt=javabin&version=2} status=0 QTime=25
2026-12-04 12:00:50.129 INFO  (qtp1482246673-17) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.c.S.Request [stmarys_inc_2026_441_20261204_043653_20261204_043654]  webapp=/solr path=/select params={q=*:*&rows=0&wt=javabin&version=2} hits=0 status=0 QTime=1
2026-12-04 12:00:50.147 INFO  (qtp1482246673-23) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.c.S.Request [stmarys_inc_2026_441_20261204_043653_20261204_043654]  webapp=/solr path=/select params={q=id:*_*&rows=0&wt=javabin&version=2} hits=0 status=0 QTime=13
2026-12-04 12:00:55.604 INFO  (qtp1482246673-21) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.m.SolrMetricManager Closing metric reporters for registry=solr.core.stmarys_inc_2026_441_20261204_043653_20261204_043654 tag=null
2026-12-04 12:00:55.604 INFO  (qtp1482246673-21) [   x:stmarys_inc_2026_441_20261204_043653_20261204_043654] o.a.s.m.r.SolrJmxReporter Closing reporter [org.apache.solr.metrics.reporters.SolrJmxReporter@aecda37: rootName = null, domain = solr.core.stmarys_inc_2026_441_20261204_043653_20261204_043654, service url = null, agent id = null] for registry solr.core.stmarys_inc_2026_441_20261204_043653_20261204_043654/com.codahale.metrics.MetricRegistry@75720e4b
2026-12-04 12:00:55.612 INFO  (qtp1482246673-21) [   ] o.a.s.c.SolrCore [stmarys_inc_2026_441_20261204_043653_20261204_043654]  CLOSING SolrCore org.apache.solr.core.SolrCore@3ec4f9f0
2026-12-04 12:00:55.613 INFO  (qtp1482246673-21) [   ] o.a.s.m.SolrMetricManager Closing metric reporters for registry=solr.core.stmarys_inc_2026_441_20261204_043653_20261204_043654 tag=SolrCore@3ec4f9f0
2026-12-04 12:00:55.614 INFO  (qtp1482246673-21) [   ] o.a.s.u.DirectUpdateHandler2 Committing on IndexWriter.close()  ... SKIPPED (unnecessary).
2026-12-04 12:00:55.618 INFO  (qtp1482246673-21) [   ] o.a.s.s.HttpSolrCall [admin] webapp=null path=/admin/cores params={deleteInstanceDir=false&core=stmarys_inc_2026_441_20261204_043653_20261204_043654&deleteDataDir=false&action=UNLOAD&indexInfo=true&wt=javabin&version=2&deleteIndex=false} status=0 QTime=15
2026-12-04 12:00:55.761 INFO  (ShutdownMonitor) [   ] o.e.j.s.AbstractConnector Stopped ServerConnector@906d29b{HTTP/1.1, (http/1.1, h2c)}{0.0.0.0:23232}
2026-12-04 12:00:55.761 INFO  (ShutdownMonitor) [   ] o.e.j.s.session node0 Stopped scavenging
2026-12-04 12:00:55.762 INFO  (ShutdownMonitor) [   ] o.a.s.c.CoreContainer Shutting down CoreContainer instance=1414924274
2026-12-04 12:00:55.765 INFO  (ShutdownMonitor) [   ] o.a.s.m.SolrMetricManager Closing metric reporters for registry=solr.node tag=null
2026-12-04 12:00:55.765 INFO  (ShutdownMonitor) [   ] o.a.s.m.r.SolrJmxReporter Closing reporter [org.apache.solr.metrics.reporters.SolrJmxReporter@404db674: rootName = null, domain = solr.node, service url = null, agent id = null] for registry solr.node/com.codahale.metrics.MetricRegistry@5479587f
2026-12-04 12:00:55.767 INFO  (ShutdownMonitor) [   ] o.a.s.m.SolrMetricManager Closing metric reporters for registry=solr.jvm tag=null
2026-12-04 12:00:55.767 INFO  (ShutdownMonitor) [   ] o.a.s.m.r.SolrJmxReporter Closing reporter [org.apache.solr.metrics.reporters.SolrJmxReporter@d5556bf: rootName = null, domain = solr.jvm, service url = null, agent id = null] for registry solr.jvm/com.codahale.metrics.MetricRegistry@320b8c50
2026-12-04 12:00:55.768 INFO  (ShutdownMonitor) [   ] o.a.s.m.SolrMetricManager Closing metric reporters for registry=solr.jetty tag=null
2026-12-04 12:00:55.768 INFO  (ShutdownMonitor) [   ] o.a.s.m.r.SolrJmxReporter Closing reporter [org.apache.solr.metrics.reporters.SolrJmxReporter@791c12e3: rootName = null, domain = solr.jetty, service url = null, agent id = null] for registry solr.jetty/com.codahale.metrics.MetricRegistry@2703d172
2026-12-04 12:00:55.780 INFO  (ShutdownMonitor) [   ] o.e.j.s.h.ContextHandler Stopped o.e.j.w.WebAppContext@1eb6749b{/solr,null,STOPPED}{/opt/autopsy/autopsy-4.23.1/autopsy/solr/server/solr-webapp/webapp}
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
WARNING: Microsoft Edge files found, unable to parse on Non-Windows system
SEVERE: Error parsing prefetch files
WARNING: Thumbcache only Supported on Windows Platform.
INFO: Finished all ingest tasks for tier 0 of ingest job (data source = Task3_Workstation_Image.dd, data source object ID = 1, job ID = 0)
INFO: Finished all ingest tasks for tier 1 of ingest job (data source = Task3_Workstation_Image.dd, data source object ID = 1, job ID = 0)
INFO: Finished all ingest tasks for ingest job (data source = Task3_Workstation_Image.dd, data source object ID = 1, job ID = 0)
INFO: Ingest job 0 completed at 1796385653593
===== /home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/cases/StMarys_INC_2026_441_2026_12_04_04_36_53/Log/autopsy.log.1 =====
===== /home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/cases/StMarys_INC_2026_441_2026_12_04_04_36_53/Log/autopsy.log.2 =====
WARNING: Microsoft Edge files found, unable to parse on Non-Windows system
SEVERE: Error parsing prefetch files
WARNING: Thumbcache only Supported on Windows Platform.
INFO: Finished all ingest tasks for tier 0 of ingest job (data source = Task3_Workstation_Image.dd, data source object ID = 1, job ID = 0)
INFO: Finished all ingest tasks for tier 1 of ingest job (data source = Task3_Workstation_Image.dd, data source object ID = 1, job ID = 0)
INFO: Finished all ingest tasks for ingest job (data source = Task3_Workstation_Image.dd, data source object ID = 1, job ID = 0)
INFO: Ingest job 0 completed at 1796381801767
===== /home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/cases/StMarys_INC_2026_441_2026_12_04_04_36_53/Log/autopsy.log.3 =====
===== /home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/cases/StMarys_INC_2026_441_2026_12_04_04_36_53/Log/autopsy.log.4 =====
WARNING: Microsoft Edge files found, unable to parse on Non-Windows system
SEVERE: Error parsing prefetch files
WARNING: Thumbcache only Supported on Windows Platform.
INFO: Finished all ingest tasks for tier 0 of ingest job (data source = Task3_Workstation_Image.dd, data source object ID = 1, job ID = 0)
INFO: Finished all ingest tasks for tier 1 of ingest job (data source = Task3_Workstation_Image.dd, data source object ID = 1, job ID = 0)
INFO: Finished all ingest tasks for ingest job (data source = Task3_Workstation_Image.dd, data source object ID = 1, job ID = 0)
INFO: Ingest job 0 completed at 1796374981067
===== /home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/cases/StMarys_INC_2026_441_2026_12_04_04_36_53/Log/autopsy.log.5 =====
===== /home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/cases/StMarys_INC_2026_441_2026_12_04_04_36_53/Log/autopsy.log.6 =====
WARNING: Microsoft Edge files found, unable to parse on Non-Windows system
SEVERE: Error parsing prefetch files
WARNING: Thumbcache only Supported on Windows Platform.
INFO: Finished all ingest tasks for tier 0 of ingest job (data source = Task3_Workstation_Image.dd, data source object ID = 1, job ID = 0)
INFO: Finished all ingest tasks for tier 1 of ingest job (data source = Task3_Workstation_Image.dd, data source object ID = 1, job ID = 0)
INFO: Finished all ingest tasks for ingest job (data source = Task3_Workstation_Image.dd, data source object ID = 1, job ID = 0)
INFO: Ingest job 0 completed at 1796374452331
===== /home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/cases/StMarys_INC_2026_441_2026_12_04_04_36_53/Log/autopsy.log.7 =====
===== /home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/cases/StMarys_INC_2026_441_2026_12_04_04_36_53/Log/autopsy.log.8 =====
SEVERE: Error starting Android Analyzer (aLEAPP) ingest module for job 0
INFO: Finished all ingest tasks for tier 0 of ingest job (data source = Task3_Workstation_Image.dd, data source object ID = 1, job ID = 0)
SEVERE: Error starting iOS Analyzer (iLEAPP) ingest module for job 0
SEVERE: Error starting YARA Analyzer ingest module for job 0
SEVERE: Ingest job 0 could not be started
SEVERE: Android Analyzer (aLEAPP) ingest module startup error for Task3_Workstation_Image.dd
SEVERE: iOS Analyzer (iLEAPP) ingest module startup error for Task3_Workstation_Image.dd
SEVERE: YARA Analyzer ingest module startup error for Task3_Workstation_Image.dd
SEVERE: Failed to analyze data source due to ingest job startup error
SEVERE: Error running ingest on data source 
INFO: Finished all ingest tasks for tier 1 of ingest job (data source = Task3_Workstation_Image.dd, data source object ID = 1, job ID = 0)
INFO: Finished all ingest tasks for ingest job (data source = Task3_Workstation_Image.dd, data source object ID = 1, job ID = 0)
INFO: Ingest job 0 cancelled at 1796374009522
===== /home/runner/work/shamim-vai-project/shamim-vai-project/CPS6004-Forensic-Portfolio/cases/StMarys_INC_2026_441_2026_12_04_04_36_53/Log/autopsy.log.9 =====

~~~

## Appendix C. Genuine application screenshots

**Wireshark — C2 endpoint filter**

![Wireshark C2 endpoint filter](../screenshots/Wireshark_C2_beacon_filter.png)

**Wireshark — upload endpoint filter**

![Wireshark upload endpoint filter](../screenshots/Wireshark_upload_endpoint_filter.png)

**Autopsy — native case open in application**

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
