# Forensic Investigation Report

**Case ID:** SMR-FOR26-0917  
**Organisation:** St Mary's Renewables Ltd.  
**Incident date:** 17 September 2026  
**Prepared by:** [Student name / ID]  
**Submission date:** [Date]  
**Status:** Evidence-led report draft — Wireshark/TShark, Sleuth Kit and Autopsy command-line case creation, image import and ingest have completed. The Autopsy desktop screenshot remains unverified and is not represented as available.

> **Scope note:** The original assessment dataset and support pack are retained in the repository. Wireshark/TShark 4.2.2, Sleuth Kit CLI 4.12.1 and Autopsy 4.23.1 ran against verified working copies on Ubuntu 24.04. Autopsy created the native case, imported the 32 MiB workstation image and completed ingest job 0 (data-source object ID 1). Its case database and logs are retained in `cases/`. A desktop GUI screenshot has not yet been verified, so none is claimed. The supplied raw 8 GB memory image was not included; memory findings use the provided Volatility 3 triage export and examiner notes.

## Executive Summary

On 17 September 2026, St Mary's Renewables Ltd. investigated suspected compromise of project manager L. Patel's workstation, WS-LPATEL. The supplied evidence supports a phishing-led intrusion: a supplier-themed email led to a review page and viewer ZIP, followed by hidden PowerShell execution, scheduled-task persistence, access to confidential North Sea Array Expansion files and outbound traffic to an unapproved file-sharing service.

The visible sender domain, greengrid-energy.co.uk, did not align with the Return-Path, Reply-To or DKIM domain, greengrid-docs.example. SPF and DKIM passed for the latter, but DMARC failed for the visible From domain. Endpoint and proxy records link the HTML attachment to Edge activity and a viewer ZIP download.

The supplied memory triage records hidden encoded PowerShell. Its recovered command fragment checks telemetry-sync.example and sends a staged ZIP by HTTP PUT to vaultshare-files.example. Five confidential project files were accessed. EDR records a 48,371,944-byte archive and a TelemetrySync scheduled task configured to run PowerShell at logon and every 15 minutes for four hours.

The capture contains 12 short TLS sessions to 203.0.113.44:443 at a mean interval of about 300 seconds. Two wired sessions to 192.0.2.145:443 carried 48,649,688 bytes of TCP payload. The first was reset; the second had a resume indicator, FIN and proxy HTTP 200. DLP recorded the same outbound byte total. This supports a **high-confidence conclusion that the upload probably completed at the network/proxy level**. Encrypted TLS and the absence of remote server evidence prevent confirmation that a complete archive matching the EDR hash was retained remotely.

The first containment action quarantined only the wired port. Wi-Fi remained active and a later 2 MiB upload attempt was reset by DLP. PowerShell termination, script quarantine and task deletion preceded memory acquisition, reducing volatile evidence. Full EDR isolation across adapters followed. The later NVMe acquisition used a hardware write blocker and passed verification.

## 1. Case Review and Investigation Plan

The investigation concerns WS-LPATEL, used by L. Patel on the North Sea Array Expansion tender. The objectives are to identify initial access, reconstruct execution and persistence, determine which information was accessed and staged, assess the outbound transfer, and evaluate the response.

Sources include MAIL-GW1, DNS-SRV1, PROXY-SVR1, FILES-SRV1, DLP01, EDR-SRV1, IDP01 and FIREWALL-EDGE1. The workstation used wired address 10.24.16.57 and Wi-Fi address 10.24.17.57; both interfaces matter to containment.

The method preserves originals, records hashes and custody, analyses verified working copies, correlates independent sources and states limitations and confidence. This follows the multi-source approach in NIST SP 800-86 [1].

| Evidence source | Question and method | Limitation |
|---|---|---|
| Phishing EML | Sender alignment, headers, attachment and URL; MIME/header review | Does not prove user intent |
| PCAPNG and network log | DNS, beaconing, upload and interface changes; Wireshark/TShark | TLS is encrypted; 128-byte snap length |
| Memory notes and triage export | Processes, commands, sockets and persistence; supplied Volatility 3 output | Raw 8 GB image not supplied |
| Workstation image | Filesystem and deleted entries; Autopsy and Sleuth Kit | Reduced 32 MiB teaching image |
| Incident log | Containment, identity and acquisition sequence; timeline correlation | Some response actions altered evidence |
| Appendices D and E | Chronology anchors and IOC cross-check | Contextual aids, not independent proof |

### Figure 1. Evidence-led investigation process

~~~mermaid
flowchart TD
 A[Identify case scope and evidence] --> B[Preserve originals and record custody]
 B --> C[Calculate MD5 and SHA-256]
 C --> D[Create verified working copies]
 D --> E[Examine email, network, memory and disk artefacts]
 E --> F[Normalise timestamps and correlate sources]
 F --> G[Separate observations from interpretation]
 G --> H[Assess confidence, limitations and impact]
 H --> I[Report findings and recommendations]
~~~

The network, proxy, DNS and DLP log uses UTC. The memory notes and incident-response log use British Summer Time (BST), which is UTC+1. The email Date header is also BST, while Received headers are UTC. This report presents the consolidated chronology in BST and retains UTC where needed to avoid ambiguity. A source timestamp or description that conflicts with another source is reported as a discrepancy rather than silently corrected.

## 2. Evidence Handling and Integrity

The supplied archive was checked read-only. Its SHA-256 is 341f3a1029f166313f4a61efafc3be8ca46e37916df9d405164b9a319616c15f. The supplementary manifest records the same 438,732-byte archive, MD5 68107101bb02ff23fc0cc8dd0adeef92 and SHA-256. Manifest hashes for the PCAPNG, reduced disk image and Volatility triage export match the extracted files.

The Task 1 sample, Task1_Evidence_Sample.txt, has these values:

| Hash | Value |
|---|---|
| MD5 | 1a7782c4976c7eb47509d26ad332cf06 |
| SHA-256 | 32fa2d8537d2a1479fc0d25c5a9d4bd2601d961a1750e76144e0296efab293d5 |

The working-copy hashes match their sources. This supports integrity between the compared copies, but does not prove the source's origin, completeness or earlier custody. The evidence is a synthetic assessment dataset; no independent real-world acquisition record was supplied. The originals were retained unchanged in the repository; analysis was performed on extracted working copies. Each hash comparison is recorded in the evidence register. A full physical chain-of-custody history was not supplied, so this report does not invent collector identities or transfer times.

## 3. Methodology and Tools

Analysis ran on an Ubuntu 24.04 GitHub Actions runner. Wireshark/TShark 4.2.2 examined the PCAPNG and generated protocol, conversation, DNS, endpoint and flow outputs; two genuine GUI screenshots use filters for 203.0.113.44 and 192.0.2.145. Sleuth Kit CLI 4.12.1 ran `mmls`, `fsstat`, `fls` and `tsk_recover` on the 32 MiB image. Autopsy 4.23.1 created native case `StMarys_INC_2026_441`, registered `Task3_Workstation_Image.dd` as data source object ID 1 and completed ingest job 0. The case database, command outputs and application logs are retained in `cases/`. The Data Source Integrity module calculated MD5 `ccd2c69180c6ce5057b3ef4d3b7bdf08`, SHA-1 `299613ab8b69294ae03e438ed086f7bc02fc15d1` and SHA-256 `86642653e7260df019e0f137d665398f888e597a23ce8e54a2a3bd18918a9ed3`; the SHA-256 matches the supplied manifest. Autopsy logged a Windows-platform limitation for Edge parsing and a permission error in its Prefetch parser, so those module outputs are not treated as complete. The desktop GUI screenshot has not yet been verified. Coreutils 9.7 calculated hashes; Python parsed the EML and attachment. Memory review used the supplied Volatility 3 triage export and notes because the raw 8 GB dump was not supplied. Sleuth Kit findings are labelled separately from Autopsy results.

| Domain | Tool / version | Procedure | Limitation |
|---|---|---|---|
| Integrity | GNU coreutils 9.7 | `md5sum`; `sha256sum` | Hashes do not prove provenance |
| Email | Python email / hashlib | MIME decode, header and attachment checks | No proof of user credential entry |
| Network | Wireshark/TShark 4.2.2 | Display filters, conversations, DNS and TCP flow totals | TLS payload encrypted; snaplen truncation |
| Memory | Supplied Volatility 3 triage export | Process, command-line, socket and file artefacts | No raw memory image to re-run |
| Disk | Autopsy 4.23.1; Sleuth Kit 4.15.0 | Native case, ingest, `mmls`, `fsstat`, `fls`, `tsk_recover` | Linux-specific parser limitations |

## 4. Forensic Analysis and Correlation

### 4.1 Email and Initial Access

The email arrived at 08:44:58 BST. The visible From was aaron.mills@greengrid-energy.co.uk, while Return-Path, Reply-To and Message-ID used greengrid-docs.example. SPF and DKIM passed for greengrid-docs.example, but DMARC failed for the visible From domain. These results do not authenticate the displayed sender.

The 512-byte HTML attachment links to secure-greengrid.example/review?ref=RNL-4821. Endpoint and network records show it opened at 08:47:46, Edge launched from Outlook at 08:47:52, DNS resolved the review domain at 08:48:01, the proxy connected at 08:48:03 and a viewer ZIP downloaded at 08:49:11 BST. This supports phishing-led initial access. No supplied evidence confirms whether the user entered credentials.

### 4.2 Network and C2 / Exfiltration Analysis

The PCAPNG contains 34,857 packets and uses a 128-byte snap length; 34,794 packets are truncated. This limits payload inspection. TLS application data remains encrypted, so the capture cannot reveal the full application content.

Twelve short TLS sessions to 203.0.113.44:443 occur between 08:51:04 and 09:46:07 BST. Their mean interval is 300.27 seconds (range 295–308). The first nine use wired IP 10.24.16.57 and the last three use Wi-Fi IP 10.24.17.57. DNS maps the endpoint to telemetry-sync.example; supplied memory triage links it to powershell.exe PID 6124 and the recovered script fragment. The timing and cross-source correlation support a high-confidence C2-like interpretation, although the encrypted commands cannot be read from the PCAP.

The file-sharing destination vaultshare-files.example resolves to 192.0.2.145. Three upload conversations are relevant:

| Session | BST interval | TCP payload bytes | Evidence |
|---|---|---:|---|
| VS-7781, wired | 09:13:17–09:17:02 | 32,505,856 | Upstream reset |
| VS-7782, wired | 09:17:18–09:19:07 | 16,143,832 | Resume header, FIN and proxy HTTP 200 |
| VS-7790, Wi-Fi | 09:34:11–09:34:44 | 2,097,152 | DLP reset/block |

The two wired sessions total 48,649,688 bytes, matching the 09:20:05 BST DLP alert. EDR records a 48,371,944-byte archive; the 277,744-byte difference may reflect transport overhead or retransmissions and does not identify the remote file's contents.

The first session ended with an upstream reset. The second had a resume indicator, FIN and proxy HTTP 200. This supports probable completion at the network/proxy level, but not confirmed remote possession of an archive matching the EDR hash: TLS is encrypted and no remote receipt or hash is supplied. The first DLP alert was alert-only.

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

The supplied image is a reduced 32 MiB FAT16 teaching image, not the full NVMe acquisition. It has MBR signature 55 AA, a type 0x0E FAT16 LBA partition starting at sector 2048, 512-byte sectors and label SMR_EVID26. Autopsy independently imported this image into the native case and completed ingest job 0. Its Data Source Integrity module returned SHA-256 `86642653e7260df019e0f137d665398f888e597a23ce8e54a2a3bd18918a9ed3`, matching the manifest and the earlier working-copy verification. Autopsy logs also record that Edge artefacts could not be parsed on the non-Windows runner and that the Prefetch parser executable returned permission denied; these are tool limitations, not proof that the source image lacks those artefacts.

Sleuth Kit lists a 282-byte cached Tender_Clarification_17Sep.html page (08:47:52 BST), a 417-byte viewer ZIP (08:49:10), deleted script and TelemetrySync task entries, and a 1,259-byte reduced ZIP (09:11:32). The cached HTML contains the suspicious review URL but differs from the 512-byte email attachment.

The deleted script entry is named YNC.PS1 because its first character is missing. Its content calls itself an inert synthetic training artefact and has a different SHA-256 from the EDR quarantine hash; it is not the malicious script. The task XML points to sync.ps1, but its 08:51:02 timestamp differs from the 08:54:11 memory note. The 1,259-byte ZIP is a placeholder, not the 48,371,944-byte EDR archive. Absence from this reduced image does not prove absence from the original workstation.

## 5. Consolidated Timeline (BST)

| BST | Event | Main source |
|---|---|---|
| 08:44:58 | Supplier-themed email delivered | EML / network log |
| 08:47:46 | HTML attachment opened | EDR/network log |
| 08:47:52 | Edge launched from Outlook context | EDR/network log |
| 08:48:01–08:48:07 | Review domain resolved and page accessed | DNS/proxy log |
| 08:49:11 | Viewer ZIP downloaded | Proxy log |
| 08:50:18–08:50:22 | Hidden PowerShell started (source discrepancy) | Memory triage / notes |
| 08:50:39 | telemetry-sync.example resolved | DNS log |
| 08:51:04 | First short TLS session to C2-like endpoint | PCAPNG / firewall log |
| 08:54:11 | TelemetrySync task creation recorded | Memory notes |
| 08:55:18–09:03:57 | Five confidential project files accessed | File-audit log |
| 09:09:12 | 7z archive creation process started | Network log / memory triage |
| 09:11:33 | EDR records 48,371,944-byte archive | EDR/network log |
| 09:13:17–09:19:09 | Two wired upload sessions; second proxy status 200 | PCAPNG / proxy log |
| 09:20:05 | DLP high-severity alert, alert-only | DLP log |
| 09:31:02 | Wired port quarantined | Incident log |
| 09:32:25 | Wi-Fi lease renewed | DHCP/WLC log |
| 09:34:44 | 2 MiB Wi-Fi upload attempt reset | DLP log |
| 09:38:17 | PowerShell terminated | Incident log |
| 09:39:02 | sync.ps1 quarantined | EDR/incident log |
| 09:40:09 | TelemetrySync task deleted | EDR/incident log |
| 09:43:21 / 09:44:06 | Sessions revoked; password reset | Identity log |
| 09:47:30 / 09:48:01 | All-adapter containment; Wi-Fi deauthenticated | EDR/WLC log |
| 10:02:14–10:05:51 | Memory acquired and hash verified | Incident log |
| 10:28:11–11:41:22 | NVMe E01 acquisition completed; verification passed | Incident log |

Network-log times are UTC and are shown here as BST (UTC+1). The 09:31:09 BST connection record conflicts with a note saying it preceded the 09:31:02 quarantine; retain this discrepancy in the evidence schedule.

## 6. Incident Response Evaluation

The DLP policy detected encrypted archive uploads but initially ran in alert-only mode. The first wired transfer had started before the 09:20:05 BST alert, so detection did not prevent it. Confidential archive uploads to unapproved services should be blocked or held for approval, with controlled exceptions.

The first containment action quarantined only the wired port. Wi-Fi renewed its lease and later transferred 2 MiB before DLP reset it. A host should not be called isolated until wired, Wi-Fi, VPN and other active interfaces are checked and EDR isolation is verified.

PowerShell termination, script quarantine and task deletion preceded memory acquisition. These actions may have stopped activity, but reduced volatile evidence and changed the host. Where safe, responders should first preserve the script and task, record hashes and metadata, and capture volatile evidence, then remediate.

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

## 7. Conclusion, Recommendations and Reflection

### 7.1 Conclusion and Impact

The evidence supports a phishing-led compromise of WS-LPATEL, hidden PowerShell execution, periodic C2-like traffic, access to five confidential files, archive creation and an upload attempt. The two wired sessions and proxy HTTP 200 support probable upload completion, but not confirmed remote possession of a file matching the EDR hash. The later Wi-Fi attempt was reset. Exposed material could affect tender pricing, engineering, risk, bid strategy and supplier negotiations; downstream use is not established.

### 7.2 Recommendations

1. **Email/web:** enforce DMARC alignment, quarantine visible-From/authenticated-domain mismatches and validate lookalike review domains.
2. **PowerShell:** enable Script Block Logging, Module Logging and AMSI; restrict hidden/encoded execution; apply application control and least privilege.
3. **DLP:** block or hold confidential archive uploads to unapproved services; retain proxy IDs and server-side receipts.
4. **Isolation:** verify wired, Wi-Fi, VPN and secondary interfaces before declaring a host isolated.
5. **Preservation:** capture volatile data where safe; preserve scripts and tasks with hashes and metadata before remediation.
6. **Identity:** revoke sessions, reset credentials when indicated, enforce phishing-resistant MFA and review sign-ins.
7. **Evidence:** synchronise clocks, record timezones, hash copies and retain signed register amendments.
8. **Training:** rehearse multi-interface isolation, preservation decisions and confidence-based reporting.

### 7.3 Ethical and Legal Reflection

The case contains employee activity and confidential business records. Collection should be limited to relevant material, access restricted and retention defined. UK GDPR Article 5 requires data minimisation, integrity and confidentiality [3]; the Data Protection Act 2018 supplements the UK framework [4]. Unrelated personal data and bearer tokens are excluded.

Facts must remain separate from interpretation. The deleted disk-image script is an inert marker, not the EDR-quarantined script. Memory records disagree on process IDs and start times, and the task timestamps differ. Retaining these discrepancies lets another analyst assess the same evidence.

## References

[1] Kent, K., Chevalier, S., Grance, T. and Dang, H. (2006). *Guide to Integrating Forensic Techniques into Incident Response*. NIST Special Publication 800-86. https://doi.org/10.6028/NIST.SP.800-86

[2] Nelson, A., Rekhi, S., Souppaya, M. and Scarfone, K. (2025). *Incident Response Recommendations and Considerations for Cybersecurity Risk Management: A CSF 2.0 Community Profile*. NIST Special Publication 800-61 Revision 3. https://doi.org/10.6028/NIST.SP.800-61r3

[3] UK General Data Protection Regulation, Article 5, Principles relating to processing of personal data. https://www.legislation.gov.uk/eur/2016/679/article/5

[4] Data Protection Act 2018. https://www.legislation.gov.uk/ukpga/2018/12/contents

## Evidence Appendices

**Supplementary item hashes**

| Item | Size | MD5 | SHA-256 |
|---|---:|---|---|
| Task1_Evidence_Sample.txt | 3,328 B | `1a7782c4976c7eb47509d26ad332cf06` | `32fa2d8537d2a1479fc0d25c5a9d4bd2601d961a1750e76144e0296efab293d5` |
| Network capture | 5,573,152 B | `d792031fe05ac0940716369d9d1e5765` | `6a02dac05ee12a1421cb9c4e57432892ba9613f2ba508214e15bc00a8bd43cca` |
| Workstation image | 33,554,432 B | `ccd2c69180c6ce5057b3ef4d3b7bdf08` | `86642653e7260df019e0f137d665398f888e597a23ce8e54a2a3bd18918a9ed3` |
| Volatility triage export | 3,489 B | `4ac6e5b5e416bb42d7a48f370dbdd259` | `ff96ce990fc86fe5b593cfc1051e982061c99aadbb31bcff83a7dae536db1e16` |

- **Appendix A:** Selected tool versions, original archive and item hashes, Task 1 hash verification and evidence register.
- **Appendix B:** TShark capture metadata, protocol hierarchy, TCP conversations, DNS queries, beacon intervals and upload-flow byte totals.
- **Appendix C:** Sleuth Kit partition, filesystem, allocated/deleted entry and recovery outputs, alongside the native Autopsy case inventory, data-source list, ingest console output and Autopsy application logs. These are clearly labelled by the tool that generated them.
- **Appendix D:** Supplied forensic timeline master reference and the consolidated timeline. Source timezones and timestamp conflicts are retained.
- **Appendix E:** Supplied analyst summary sheet, including the distinction between observed facts, interpretation and limitations.
- **Screenshots:** Two genuine Wireshark GUI captures are included. No Autopsy GUI screenshot is claimed unless the desktop window is detected and captured in a later verified run. The supplied support-pack PNGs are parser illustrations, not application screenshots.

**Before submission:** enter the student's own name/ID and submission date, review the report against the original assessment brief, and inspect the generated PDF. The report records the current limits of the supplied teaching image and memory artefacts.
