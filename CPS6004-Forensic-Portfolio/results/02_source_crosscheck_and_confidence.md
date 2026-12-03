# CPS6004 source cross-check and confidence assessment

Case: SMR-FOR26-0917 — St Mary's Renewables Ltd.  
Review date: 3 December 2026  
Status: evidence cross-check completed from the original student ZIP and the supplementary Evidence Support Pack. This is still a preliminary portfolio: Wireshark and Autopsy application ingest/screenshots have not yet been run against a repository copy of the evidence.

## 1. Source and handling checks

The original student archive is available in the conversation upload and was opened read-only for this review. The archive's SHA-256 is:

`341f3a1029f166313f4a61efafc3be8ca46e37916df9d405164b9a319616c15f`

The supplementary Evidence Support Pack records the same original archive size (438,732 bytes), MD5 (`68107101bb02ff23fc0cc8dd0adeef92`) and SHA-256 as the original upload. It also provides SHA-256 values for the PCAPNG, reduced disk image and Volatility triage export. These values match the evidence files extracted from the original archive.

The Task 1 sample has:
- MD5: `1a7782c4976c7eb47509d26ad332cf06`
- SHA-256: `32fa2d8537d2a1479fc0d25c5a9d4bd2601d961a1750e76144e0296efab293d5`

The working copy's MD5 and SHA-256 match the source. This supports that the copy remained unchanged during this handling step. A matching hash does not prove the source's original author, creation time or acquisition circumstances.

## 2. PCAPNG independent cross-check

The original capture was independently parsed as PCAPNG/Ethernet/IPv4/TCP in a read-only Python analysis. This is an independent parser check, not a TShark or Wireshark application result.

- File size: 5,573,152 bytes
- Interface link type: Ethernet (1)
- Snap length: 128 bytes
- Packets parsed: 34,857
- Packets with original length greater than captured length: 34,794
- TCP packets: 34,843
- UDP packets: 14
- Distinct TCP four-tuple conversations: 20

The short TLS sessions to `203.0.113.44:443` start at:
`07:51:04, 07:56:06, 08:01:02, 08:06:09, 08:11:05, 08:16:11, 08:21:06, 08:26:08, 08:31:09, 08:36:04, 08:41:12, 08:46:07 UTC`.

The mean interval is 300.27 seconds; the observed range is 295–308 seconds. The first nine connections use wired address `10.24.16.57`; the final three use Wi-Fi address `10.24.17.57`. The timing pattern and endpoint/process/DNS/proxy correlation support a high-confidence C2-like interpretation. Because the traffic is encrypted and most packets are truncated at 128 bytes, the capture does not reveal the encrypted request/response content.

### Upload to `192.0.2.145:443`

The independent parser counted TCP payload bytes using the IP total length and TCP header length:

| Session | UTC interval | TCP payload bytes | TCP close/reset observation |
|---|---|---:|---|
| VS-7781 / `10.24.16.57:53701` | 08:13:17–08:17:02 | 32,505,856 | RST; proxy log says upstream reset |
| VS-7782 / `10.24.16.57:53722` | 08:17:18–08:19:07 | 16,143,832 | FIN; proxy log says resume header and HTTP 200 |
| VS-7790 / `10.24.17.57:54111` | 08:34:11–08:34:44 | 2,097,152 | RST; DLP emergency block |

The first two sessions total 48,649,688 bytes, exactly matching the DLP alert's `observed_upload_bytes`. The second session is explicitly marked as a resume candidate; its FIN and the proxy's HTTP 200 provide evidence of a successful network/proxy transaction. The first session was reset, and the second session's application payload remains encrypted. The EDR archive size is 48,371,944 bytes, 277,744 bytes (about 0.57%) below the observed TCP payload total.

**Defensible conclusion:** high confidence that a large upload of the staged archive was attempted and probably completed at the proxy/network transaction level across the two sessions. The records do not prove that the remote service retained a complete file with the EDR-recorded SHA-256. Do not write “confirmed remote possession” or claim that the capture verifies the remote archive hash.

The later Wi-Fi attempt transferred 2,097,152 TCP payload bytes before DLP reset it. The wired port quarantine did not isolate the workstation's Wi-Fi interface.

### PCAP/log timestamp discrepancy

The network log records a connection at 08:31:09 UTC and includes the note `connection-established-before-port-quarantine`, but the same log records wired quarantine at 08:31:02 UTC. The PCAPNG also contains the 08:31:09 flow start. Preserve this as a source-internal timing/description inconsistency; do not silently change the time or assume the connection began before quarantine.

## 3. Email and initial access

The email was delivered at 07:44:58 UTC (08:44:58 BST). The visible From address is `aaron.mills@greengrid-energy.co.uk`, while Return-Path, Reply-To and Message-ID use `greengrid-docs.example`. SPF and DKIM pass for `greengrid-docs.example`, but DMARC fails for the visible `greengrid-energy.co.uk` From domain. A pass for the envelope/signing domain does not authenticate the displayed sender domain.

The message asks the recipient to open an attached secure-review file. The decoded HTML attachment links to `https://secure-greengrid.example/review?ref=RNL-4821`. The mail/network logs record attachment open at 07:47:46 UTC, Edge launched from Outlook context at 07:47:52 UTC, DNS resolution at 07:48:01 UTC, a TLS connection at 07:48:03 UTC, and a viewer ZIP download at 07:49:11 UTC. This supports a phishing-led initial-access path. The evidence does not show the contents of any credentials submitted to the page; credential theft should not be stated as proven.

The 282-byte HTML file found in the reduced disk image is a cached page stub containing the same review URL. It is not the same byte-for-byte object as the 512-byte email attachment. Keep the two artefacts distinct.

## 4. Memory and persistence cross-check

The supplied Volatility 3 triage export and memory notes are examiner-provided outputs. The raw 8 GB memory image is not included in the student archive, so a new Volatility 3 run against the original memory image cannot be claimed.

Both examiner records support:
- hidden PowerShell execution under PID 6124, with encoded-command and bypass/hidden-window indicators;
- a decoded script fragment that contacts `telemetry-sync.example`, checks for a staged archive and uses HTTP PUT to `vaultshare-files.example`;
- access to five confidential North Sea tender/engineering/commercial files;
- creation of `SMR_Tender_2026-09-17.zip`, recorded by EDR as 48,371,944 bytes with SHA-256 `88b0f6d88be6e264f741728d8f0c60c3d0b581d3d50f5f9eaf2a2fa0a6c31f24`;
- a `TelemetrySync` scheduled task configured to launch hidden PowerShell at user logon and repeat every 15 minutes for four hours;
- EDR termination of PowerShell at 09:38:17 BST, quarantine of `sync.ps1` at 09:39:02 BST and task deletion at 09:40:09 BST, all before memory acquisition.

There are discrepancies between the two supplied examiner records: the memory notes list the PowerShell start at 08:50:22 BST and 7z PID 6880; the Volatility triage export lists PowerShell start at 08:50:18 BST and 7z PID 7884. The network log records 7z PID 7884 at 08:09:12 UTC (09:09:12 BST). Use the correlated process names, command lines, file artefacts and timing, and flag the PID/start-time disagreement rather than silently reconciling it.

The OneDrive Run key and OneDrive process are likely legitimate. A WmiPrvSE RWX heuristic hit is mapped to a signed EDR sensor plugin in the supplied notes and is not proof of injection.

## 5. Reduced disk image cross-check

A read-only Python FAT16 parser independently confirmed:
- raw image size 33,554,432 bytes (32 MiB);
- MBR signature `55 AA`;
- partition type `0x0E`, start LBA 2048, length 63,488 sectors;
- 512-byte sectors, 4 sectors per cluster, 1 reserved sector, 2 FATs, 62 sectors per FAT, 512 root entries;
- filesystem label `SMR_EVID26`.

Selected entries include:
- cached `Tender_Clarification_17Sep.html`, 282 bytes, 08:47:52 BST;
- `Tender_Clarification_Viewer.zip`, 417 bytes, 08:49:10 BST;
- deleted entry whose first filename character is lost and remaining name is `YNC.PS1`, 352 bytes, 08:50:18 BST;
- deleted `TelemetrySync` task XML, 427 bytes, 08:51:02 BST;
- reduced synthetic `SMR_Tender_2026-09-17.zip`, 1,259 bytes, 09:11:32 BST.

The deleted script content explicitly labels itself as a deliberately inert synthetic training artefact and says it contains no functional network or persistence code. Its SHA-256 is `f17618f352aea9d7c255f3198b50ba102559fd882a1abf320a499a66dd1e60c7`, which differs from the EDR quarantine SHA-256 `5d4f6e48a2db35321b3c20e89f50e2070f8036237cf8c0be2de14d784d7ff27a`. The correct interpretation is a reduced synthetic placeholder plus a separate EDR record, not a recovered copy of the EDR-quarantined script.

The deleted task XML points to `sync.ps1`, but its FAT modification time is 08:51:02 BST; the memory notes record task creation at 08:54:11 BST. This is another source discrepancy. The 1,259-byte archive is a reduced teaching artefact with placeholder entries, not the full 48,371,944-byte EDR archive.

## 6. Response and acquisition assessment

The first network isolation action moved only the wired switch port to a quarantine VLAN at 09:31:02 BST. The Wi-Fi lease renewed at 09:32:25 BST, and the host made a further 2 MiB upload attempt at 09:34:44 BST. The incident team had assumed isolation before confirming the wireless interface. Full EDR network containment across all adapters was not applied until 09:47:30 BST; Wi-Fi deauthentication followed at 09:48:01 BST.

PowerShell was terminated, the script quarantined and the scheduled task deleted before memory acquisition. These actions were understandable containment steps but reduced volatile and on-disk evidence. Memory acquisition began at 10:02:14 BST and completed at 10:05:51 BST, after the process and persistence remediation. The host remained powered on and was not rebooted; the later NVMe E01 acquisition used a hardware write blocker and passed verification. The evidence-register hostname typo was corrected by a signed, timestamped amendment while preserving the original entry.

A broad newly registered file-sharing category block later affected an established supplier portal; the rule was narrowed to validated indicators and DLP enforcement. This shows why emergency controls need scope review and impact monitoring.

## 7. Application-tool status

The GitHub Actions Ubuntu runner successfully installed and validated Wireshark/TShark 4.2.2, The Sleuth Kit 4.15.0 and Autopsy 4.23.1. The latest successful run skipped evidence analysis, Wireshark GUI capture and Autopsy ingest because the original ZIP was not in the repository's data folder. The supplied support-pack PNGs are not application screenshots. No report should claim a genuine Wireshark or Autopsy GUI examination until those steps have actually run and screenshots are captured.

## 8. Required final checks

1. Add the original ZIP as a repository binary file under `CPS6004-Forensic-Portfolio/data/`.
2. Run TShark and actual Wireshark GUI review on the original PCAPNG; save genuine screenshots.
3. Run Autopsy ingest on the original reduced raw image; save genuine screenshots and export the file listing/report.
4. Confirm the findings and timestamp/PID discrepancies against the application outputs.
5. Complete the report and appendices, with student name/ID and date, without claiming access to the absent raw 8 GB memory image.
