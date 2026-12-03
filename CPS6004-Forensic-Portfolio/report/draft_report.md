# Forensic Investigation Report

**Case ID:** SMR-FOR26-0917  
**Organisation:** St Mary's Renewables Ltd.  
**Incident date:** 17 September 2026  
**Prepared by:** [Student name / ID]  
**Submission date:** [Date]  
**Status:** Working draft — Wireshark/TShark and Sleuth Kit examination completed; Autopsy case creation and ingest verification remain incomplete.

> **Scope note:** The original synthetic student dataset and supplementary Evidence Support Pack are now stored in the GitHub repository. The Ubuntu runner completed TShark analysis and captured two screenshots from the actual Wireshark GUI. Sleuth Kit examined the reduced disk image and recovered the listed file entries. The first Autopsy command-line ingest attempt exceeded its 35-minute timeout (exit code 124), so no successful Autopsy ingest or Autopsy GUI screenshot is claimed. A revised run is separating case creation/data-source addition from full ingest. The raw 8 GB memory image is not included in the student archive; memory findings are based on the supplied Volatility 3 triage export and notes. The supplied support-pack PNGs are not Wireshark or Autopsy application screenshots. This remains a working draft and must not be submitted as final until Autopsy checks, genuine screenshots, template formatting and word-count review are complete.

## Executive Summary

On 17 September 2026, St Mary's Renewables Ltd. investigated suspected compromise of project manager L. Patel's workstation, WS-LPATEL. The supplied records support a phishing-led intrusion involving a supplier-themed email, a malicious review link, a downloaded viewer archive, hidden PowerShell execution, scheduled-task persistence, access to confidential North Sea Array Expansion files, archive creation and outbound TLS traffic to an unauthorised file-sharing service.

The email's visible sender domain did not align with the domains used for its Return-Path, Reply-To and DKIM signature. SPF and DKIM passed for greengrid-docs.example, while DMARC failed for the visible greengrid-energy.co.uk From domain. Endpoint and proxy records then show the HTML attachment being opened, Edge starting from Outlook context, a connection to secure-greengrid.example and a viewer ZIP download.

Memory triage records a hidden encoded PowerShell process. The recovered command fragment checks telemetry-sync.example, tests for a staged ZIP and sends it by HTTP PUT to vaultshare-files.example. Five confidential tender, engineering, risk and commercial files were accessed. EDR recorded creation of a 48,371,944-byte archive. A scheduled task named TelemetrySync was configured to run PowerShell at logon and repeat every 15 minutes for four hours.

The network capture contains 12 short TLS sessions to 203.0.113.44:443, with a mean interval of about 300 seconds. It also contains two wired upload sessions to 192.0.2.145:443, carrying a combined 48,649,688 bytes of TCP payload. The first session was reset; the second carried a resume indicator, ended with FIN and received HTTP status 200 in the proxy log. The DLP alert records the same total outbound byte count. This supports a **high-confidence conclusion that the archive upload probably completed at the network/proxy level**. It does not prove that the remote service retained a complete file matching the EDR archive hash because the TLS application content is encrypted and no remote hash or server-side evidence is supplied.

The initial containment action quarantined only the wired port. The workstation renewed its corporate Wi-Fi lease and made a further 2 MiB upload attempt before DLP reset it. PowerShell was terminated, the script quarantined and the scheduled task deleted before memory acquisition, reducing forensic completeness. Full EDR network containment was applied later across all adapters. The later NVMe acquisition used a hardware write blocker and passed verification.

## 1. Case Review and Investigation Plan

The investigation concerns suspected compromise of WS-LPATEL, used by L. Patel to work on the North Sea Array Expansion tender. The user had authorised access to project pricing, engineering, risk and bid-strategy information. The case scope is to identify the initial access route, reconstruct execution and persistence, determine what information was accessed and staged, assess the outbound transfer, and evaluate the incident response.

The primary systems and sources are MAIL-GW1, DNS-SRV1, PROXY-SVR1, FILES-SRV1, DLP01, EDR-SRV1, IDP01 and FIREWALL-EDGE1. The workstation used wired address 10.24.16.57 and Wi-Fi address 10.24.17.57. Both interfaces must be considered when assessing containment.

The investigation follows a preservation-first process: identify and record each source, preserve the supplied original, calculate hashes, create verified working copies, examine the copies, correlate independent sources, record limitations and report conclusions with confidence levels. This is consistent with the forensic approach described in NIST SP 800-86, which covers files, operating systems, network traffic and applications as evidence sources [1].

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

The supplied archive was opened read-only and its contents were checked. Its SHA-256 is 341f3a1029f166313f4a61efafc3be8ca46e37916df9d405164b9a319616c15f. The supplementary manifest records the same original archive size (438,732 bytes), MD5 (68107101bb02ff23fc0cc8dd0adeef92) and SHA-256. The manifest's SHA-256 values for the PCAPNG, reduced disk image and Volatility triage export match the corresponding extracted items.

The Task 1 evidence sample, Task1_Evidence_Sample.txt, has the following values:

| Hash | Value |
|---|---|
| MD5 | 1a7782c4976c7eb47509d26ad332cf06 |
| SHA-256 | 32fa2d8537d2a1479fc0d25c5a9d4bd2601d961a1750e76144e0296efab293d5 |

The support pack's recorded working-copy values match the source values. An independent Python hash check of the original archive and its extracted evidence was also completed during this review. A matching hash supports that the compared copies have not changed between the two hash operations. It does not prove who created the source, when it was created, whether the original acquisition was complete, or whether the chain of custody before receipt was sound.

The evidence is synthetic and was supplied as an assessment dataset. No real-world acquisition log or independent custody record for the initial student upload is provided. The report therefore treats the supplied artefacts as assessment evidence and does not claim to independently authenticate their real-world origin.

## 3. Methodology and Tools

The original ZIP was inspected with Python's read-only ZIP handling and SHA-256/MD5 calculations. A custom read-only PCAPNG parser independently counted packet records, captured/original lengths, TCP/UDP packets, TCP conversations and TCP payload bytes using the IP total length and protocol header lengths. A separate read-only FAT16 parser checked the MBR, partition entry, BPB and directory entries in the 32 MiB raw disk image. These checks are independent parser results; they are not substitutes for the requested Wireshark and Autopsy application examination.

The GitHub Actions Ubuntu 24.04 runner successfully installed and validated Wireshark/TShark 4.2.2, The Sleuth Kit 4.15.0 and Autopsy 4.23.1, including the matching Sleuth Kit Java/JNI library. However, the workflow skipped the dataset-analysis, Wireshark GUI screenshot and Autopsy ingest steps because the original ZIP was not present in the repository's data folder. No TShark or Autopsy findings are claimed in this draft.

The full 8 GB memory image is not included in the student archive. The supplied Task3_Volatility3_Triage_Output.txt and Task3_MemoryDump_Notes.txt are treated as examiner-provided outputs. Volatility 3 was not rerun against a raw memory image.

**Required before final submission:** open the original PCAPNG in Wireshark, capture genuine application screenshots of the C2-like and upload conversations, add the raw disk image to an Autopsy case, run ingest and capture genuine screenshots of the relevant file listings and deleted artefacts. Record the exact commands, filters, versions and output paths actually used.

## 4. Forensic Analysis and Correlation

### 4.1 Email and Initial Access

The email was delivered to L. Patel at 08:44:58 BST. Its visible From field names “Aaron Mills - GreenGrid Procurement” and uses aaron.mills@greengrid-energy.co.uk. The Return-Path is notifications@greengrid-docs.example; the Reply-To is tenderdesk@greengrid-docs.example; and the Message-ID also uses greengrid-docs.example.

The authentication results show SPF and DKIM passing for greengrid-docs.example, but DMARC failing for the visible greengrid-energy.co.uk From domain. SPF and DKIM passing for the sending domain does not establish that the displayed sender identity is genuine. The domain mismatch, Reply-To address and newly observed review domain are suspicious.

The message asks the recipient to open an attached secure-review file before a tender clarification call. The decoded 512-byte HTML attachment contains a link to https://secure-greengrid.example/review?ref=RNL-4821. The network and endpoint records show the attachment being opened at 08:47:46 BST, Edge launching from Outlook context at 08:47:52 BST, DNS resolution of the review domain at 08:48:01 BST and a proxy connection at 08:48:03 BST. The viewer ZIP was downloaded at 08:49:11 BST.

This sequence provides strong support for a phishing-led initial-access route. The supplied records do not show what data, if any, the user entered into the review page. Credential disclosure or credential theft should therefore not be described as confirmed.

### 4.2 Network and C2 / Exfiltration Analysis

The PCAPNG contains 34,857 packets. The interface uses Ethernet and a 128-byte snap length; 34,794 packets have an original frame length greater than the captured length. This limits payload inspection. TLS application data is encrypted, and the truncated packets do not provide a reliable basis for reconstructing the complete TLS handshake or application content.

Twelve short TLS sessions to 203.0.113.44:443 occur at roughly five-minute intervals between 08:51:04 and 09:46:07 BST. The mean interval is 300.27 seconds, with a range of 295–308 seconds. The first nine sessions use the wired IP and the final three use the Wi-Fi IP. The network log maps the endpoint to telemetry-sync.example; the supplied memory triage associates the endpoint with PID 6124, powershell.exe, and the recovered script fragment. The repeated timing, DNS resolution, PowerShell command and network correlation support a high-confidence C2-like interpretation. The encrypted content itself is not visible, so the report does not claim that the PCAP decrypts or proves the commands exchanged.

The file-sharing destination vaultshare-files.example resolves to 192.0.2.145. The capture contains three relevant upload conversations:

| Session | BST interval | TCP payload bytes | Evidence |
|---|---|---:|---|
| VS-7781, wired | 09:13:17–09:17:02 | 32,505,856 | Upstream reset |
| VS-7782, wired | 09:17:18–09:19:07 | 16,143,832 | Resume header, FIN and proxy HTTP 200 |
| VS-7790, Wi-Fi | 09:34:11–09:34:44 | 2,097,152 | DLP reset/block |

The two wired sessions total 48,649,688 bytes, matching the DLP alert at 09:20:05 BST. The EDR archive size is 48,371,944 bytes. The difference is 277,744 bytes, approximately 0.57%, which is consistent with transport overhead or retransmission effects but does not identify the exact remote file content.

The first wired session ended with an upstream reset. The second proxy connection contains a resume indicator, a FIN in the packet capture and HTTP status 200 in the proxy log. These records support a high-confidence conclusion that the transfer probably completed at the network/proxy level. The DLP alert was alert-only and did not block the first transfer. However, TLS content is opaque and there is no remote server log, remote file hash or receipt record. The strongest defensible conclusion is **probable completion of the upload transaction**, not confirmed remote possession of a complete archive matching the EDR hash.

The later Wi-Fi attempt transferred 2,097,152 bytes before the emergency DLP rule reset it. This confirms that the initial wired-only quarantine did not isolate the whole workstation. The unrelated rare-destination alert for LAB-ENG07 and 198.51.100.199 was later linked to an approved engineering test service. The established supplier portal portal.greengrid-energy.example at 198.51.100.201 must be kept separate from the phishing lookalike infrastructure.

### 4.3 Memory, Execution and Persistence

The supplied triage records show powershell.exe PID 6124 starting at approximately 08:50 BST with hidden-window and encoded-command indicators. The decoded PowerShell fragment contacts telemetry-sync.example, waits, checks whether SMR_Tender_2026-09-17.zip exists and sends the archive using HTTP PUT to vaultshare-files.example. This is consistent with the repeated TLS sessions and upload evidence.

The records show access to five confidential files: NSAE_Tender_Pricing_v7.xlsx, WTG_Cable_Route_RevC.dwg, Risk_Register_Internal.xlsx, Bid_Strategy_Notes.docx and Supplier_Discount_Schedule.xlsx. A public client-questions PDF was also accessed, but it is marked PUBLIC and should not be described as confidential. EDR recorded the staged ZIP at 48,371,944 bytes with SHA-256 88b0f6d88be6e264f741728d8f0c60c3d0b581d3d50f5f9eaf2a2fa0a6c31f24.

The TelemetrySync scheduled task is recorded with a logon trigger and a hidden PowerShell action pointing to C:\\Users\\lpatel\\AppData\\Roaming\\sync.ps1. The supplied notes state that it repeated every 15 minutes for four hours. The OneDrive Run entry is likely legitimate and should not be confused with the suspicious scheduled task. The WmiPrvSE RWX heuristic maps to a signed EDR sensor plugin in the supplied notes; a heuristic hit alone is not proof of malicious injection.

The two examiner records contain differences in the PowerShell start time and the 7z PID. The memory notes list PowerShell at 08:50:22 BST and 7z PID 6880; the Volatility triage export lists PowerShell at 08:50:18 BST and 7z PID 7884. The network log records 7z PID 7884 at 09:09:12 BST. These disagreements are retained as source discrepancies. The process name, command line, archive artefact and surrounding timeline provide stronger correlation than an isolated PID value.

### 4.4 File and Disk Artefacts

The supplied raw disk image is a reduced 32 MiB FAT16 teaching image, not the full NVMe acquisition. Independent parsing confirmed an MBR signature of 55 AA, a FAT16 LBA partition of type 0x0E beginning at sector 2048, 512-byte sectors and a filesystem label of SMR_EVID26.

The image contains the cached 282-byte Tender_Clarification_17Sep.html page at 08:47:52 BST, the 417-byte Tender_Clarification_Viewer.zip at 08:49:10 BST, a deleted script entry at 08:50:18 BST, a deleted TelemetrySync task XML at 08:51:02 BST, and a 1,259-byte reduced archive at 09:11:32 BST. The cached HTML contains the suspicious review URL, but it is not byte-for-byte identical to the 512-byte email attachment.

The deleted script entry has lost its first filename character; the remaining name is YNC.PS1. Its contents explicitly describe it as a deliberately inert synthetic training artefact with no functional network or persistence code. Its SHA-256 differs from the EDR quarantine hash. It should not be presented as the recovered malicious script. The task XML points to sync.ps1, but the filesystem timestamp (08:51:02 BST) differs from the memory-note task creation time (08:54:11 BST).

The 1,259-byte ZIP in the reduced image is a synthetic placeholder containing abbreviated entries. It is not the full 48,371,944-byte archive recorded by EDR. Absence of files from this reduced image cannot be treated as proof that they were absent from the original workstation.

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

The network log uses UTC, so one hour was added to its timestamps in this table. The 08:31:09 UTC connection record (09:31:09 BST) conflicts with its own note saying the connection was established before the 09:31:02 BST wired quarantine. This discrepancy requires retention in the final evidence schedule.

## 6. Incident Response Evaluation

The DLP policy initially monitored encrypted archive uploads but did not block them. The first wired upload had already started before the DLP alert at 09:20:05 BST. The alert therefore provided detection but did not prevent the transfer. A high-risk confidential-archive rule should be capable of blocking or requiring approval for uploads to unapproved file-sharing services, with an exception process for legitimate business transfers.

The first containment action quarantined the wired switch port only. The team then described the host as network isolated without checking the Wi-Fi interface. The Wi-Fi lease renewal and later 2 MiB upload attempt show that the assumption was wrong. A workstation containment checklist should identify all active interfaces, VPN tunnels, mobile hotspots and wireless associations. EDR isolation across all adapters should be verified before the incident channel reports the host as isolated.

Terminating PowerShell before memory acquisition reduced the chance of observing its live memory state. EDR cache and the supplied triage export preserve useful process and command-line details, but they are not equivalent to a pre-termination memory capture. Quarantining the script and deleting the scheduled task before acquisition also altered the host. These actions may have been operationally reasonable to stop further activity, but the preservation request should have triggered a controlled forensic mode: export or snapshot the suspicious script and task, preserve hashes and metadata, capture volatile evidence where safe, then remediate.

The later response steps were stronger. The team revoked active sessions, reset the password and applied full EDR network containment. The memory image was acquired before shutdown. The NVMe was then removed and imaged through a hardware write blocker; verification passed. The evidence-register hostname typo was corrected by a signed, timestamped amendment while retaining the original entry. This is preferable to silently overwriting the initial record.

The broad file-sharing category block caused a supplier-portal impact. The rule was narrowed to validated indicators and DLP enforcement. Emergency controls should be time-limited, reviewed for business impact and documented with an approval and rollback plan. These recommendations align with current NIST incident-response guidance, which places response within wider cybersecurity risk management rather than treating containment as an isolated technical step [2].

## 7. Conclusion, Recommendations and Reflection

### 7.1 Conclusion and Impact

The strongest reconstruction is a phishing-led compromise of WS-LPATEL. The email and browser records support the initial-access path. The memory triage supports hidden PowerShell execution, a periodic check-in to telemetry-sync.example, collection of five confidential project files, creation of a staged archive and an upload attempt to vaultshare-files.example. The repeated TLS pattern is strongly consistent with C2-like communications.

The first two wired upload sessions carried 48,649,688 bytes of TCP payload, matching the DLP observed-byte total. The second session was marked as a resume and returned HTTP 200 at the proxy. The best-supported conclusion is that the upload probably completed at the network/proxy level. Remote possession of a complete archive with the EDR SHA-256 is not proven. The later Wi-Fi attempt was reset by DLP.

The potential business impact includes exposure of tender pricing, engineering route design, internal risk information, bid strategy and supplier discount information. These items could affect commercial negotiations and project confidentiality. The evidence does not quantify any actual downstream use or publication of the material.

### 7.2 Recommendations

1. **Email and web controls:** enforce DMARC alignment checks, quarantine messages with visible-From and authenticated-domain mismatches, and block newly registered lookalike review domains pending validation.
2. **PowerShell controls:** enable Script Block Logging, Module Logging and AMSI; restrict encoded/hidden PowerShell use; apply application control and least privilege; alert on suspicious parent-child process and network combinations.
3. **DLP and cloud services:** block confidential archive uploads to unapproved file-sharing destinations by default; allow approved services through a controlled exception process; retain proxy transaction identifiers and server-side upload receipts where available.
4. **Endpoint isolation:** use an all-adapter isolation procedure covering wired, Wi-Fi, VPN and secondary interfaces. Verify the result with network telemetry before declaring a host isolated.
5. **Forensic preservation:** configure an incident mode that suspends automatic quarantine/deletion where safe, preserves the original script and scheduled-task artefacts, captures volatile data before termination where feasible, and records every action that changes evidence.
6. **Identity protection:** revoke sessions promptly, reset credentials where indicated, enforce phishing-resistant MFA and review sign-in/session logs. Do not assume credential theft without supporting evidence.
7. **Evidence management:** synchronise clocks, record timezone and offset, hash originals and working copies, maintain an evidence register, and retain signed amendments rather than silently changing records.
8. **Responder training:** rehearse multi-interface isolation, evidence-preservation decisions, supplier-portal impact review and communication of confidence levels.

### 7.3 Ethical and Legal Reflection

The case includes employee activity and confidential business documents. An investigation should collect only material relevant to the incident, restrict access to authorised personnel and set a retention period. UK GDPR Article 5 requires personal data to be adequate, relevant and limited to what is necessary, and processed with appropriate integrity and confidentiality safeguards [3]. The Data Protection Act 2018 is the UK statutory framework that supplements the data-protection regime [4]. The report should avoid reproducing unrelated personal material, session tokens or bearer credentials. The synthetic training tokens in the memory notes are therefore not repeated.

The investigator should distinguish facts from interpretations and avoid overstating the exfiltration conclusion. The deleted disk-image script is an inert synthetic marker; it is not the EDR-quarantined script. The two memory examiner records disagree on process IDs and start times. The task timestamp differs between the disk image and memory notes. These discrepancies should remain visible so another analyst can review the same evidence and reach an informed conclusion.

## References

[1] Kent, K., Chevalier, S., Grance, T. and Dang, H. (2006). *Guide to Integrating Forensic Techniques into Incident Response*. NIST Special Publication 800-86. https://doi.org/10.6028/NIST.SP.800-86

[2] Nelson, A., Rekhi, S., Souppaya, M. and Scarfone, K. (2025). *Incident Response Recommendations and Considerations for Cybersecurity Risk Management: A CSF 2.0 Community Profile*. NIST Special Publication 800-61 Revision 3. https://doi.org/10.6028/NIST.SP.800-61r3

[3] UK General Data Protection Regulation, Article 5, Principles relating to processing of personal data. https://www.legislation.gov.uk/eur/2016/679/article/5

[4] Data Protection Act 2018. https://www.legislation.gov.uk/ukpga/2018/12/contents

## Appendices to complete

- **Appendix A:** Selected extracts from the email, network/proxy/DLP log, memory triage export and incident log.
- **Appendix B:** Original archive hash, Task 1 MD5/SHA-256, supplementary SHA-256 manifest and evidence register.
- **Appendix C:** Genuine Wireshark screenshots, TShark output, Autopsy screenshots, Autopsy report/export and relevant file metadata. The supplied support-pack PNGs must be labelled as supplementary parser/console images, not application screenshots.
- **Appendix D:** Completed consolidated timeline, retaining source timezone and any conflicting timestamps.
- **Appendix E:** Analyst summary sheet with confidence ratings and limitations.

**Finalisation checklist:** replace the student name/ID and date; run Wireshark and Autopsy against the original evidence; insert genuine screenshots; verify every figure and command against the actual tool output; update the methodology and word count; then export the final report using the supplied DOCX template.
