# Preliminary evidence analysis — CPS6004 / SMR-FOR26-0917

**Status:** preliminary raw-evidence review. This is not the final submission report. The raw ZIP was extracted and checked in the ChatGPT Linux analysis workspace. The repository's Ubuntu workflow has already passed toolchain validation (Wireshark/TShark 4.2.2, Sleuth Kit 4.15.0, Autopsy 4.23.1), but the ZIP is not yet present in this repository, so the actual Wireshark and Autopsy GUI workflow has not yet run. All results below are labelled by the method actually used.

## 1. Evidence integrity

The supplementary SHA-256 manifest passed for all four listed items:
- `Task3_Network_Capture.pcapng`: `6a02dac05ee12a1421cb9c4e57432892ba9613f2ba508214e15bc00a8bd43cca`
- `Task3_Workstation_Image.dd`: `86642653e7260df019e0f137d665398f888e597a23ce8e54a2a3bd18918a9ed3`
- `Task3_Volatility3_Triage_Output.txt`: `ff96ce990fc86fe5b593cfc1051e982061c99aadbb31bcff83a7dae536db1e16`
- `Supplementary_Evidence_README.txt`: `bd95ea1e2d48d23a961fe91529dc2643bfe67860e12ca00de099b28114be1cf1`

For `Task1_Evidence_Sample.txt`:
- MD5: `1a7782c4976c7eb47509d26ad332cf06`
- SHA-256: `32fa2d8537d2a1479fc0d25c5a9d4bd2601d961a1750e76144e0296efab293d5`

A separate working copy was created. Its MD5 and SHA-256 values matched the source exactly. This supports that the copy remained unchanged during this check; hashes alone do not prove original authorship or acquisition time.

The uploaded ZIP itself:
- MD5: `68107101bb02ff23fc0cc8dd0adeef92`
- SHA-256: `341f3a1029f166313f4a61efafc3be8ca46e37916df9d405164b9a319616c15f`

## 2. Preliminary PCAPNG findings

Method: independent read-only PCAPNG/Ethernet/IPv4/TCP/DNS parser against the original capture. These are not yet TShark-generated results; the Ubuntu workflow is configured to verify them with TShark and capture actual Wireshark GUI screenshots.

Capture metadata:
- File size: 5,573,152 bytes
- Interface link type: Ethernet
- Snap length: 128 bytes
- Packets parsed: 34,857
- Packets with original length greater than captured length: 34,794 (128-byte snap length)
- TCP packets: 34,843
- UDP packets: 14
- Distinct TCP conversations: 20

### C2-like traffic

Twelve short TCP/TLS conversations to `203.0.113.44:443` were observed between 07:51:04 and 08:46:07 UTC. The starts are approximately five minutes apart: mean interval 300.27 seconds, range 295–308 seconds. The first nine use wired source `10.24.16.57`; the final three use Wi-Fi source `10.24.17.57`.

The network log maps `203.0.113.44` to `telemetry-sync.example` and records the SNI. The packet capture's 128-byte snap length prevents reliable reconstruction of the full TLS ClientHello/SNI from the truncated packet bytes. The C2 interpretation is supported by the regular cadence, the endpoint/process evidence in the supplied triage notes, the decoded PowerShell URL and the DNS/network log correlation. It should still be described as a high-confidence interpretation rather than decrypted proof of the encrypted content.

### Upload to the unauthorised file-sharing endpoint

The capture contains these three large TCP conversations to `192.0.2.145:443`:

| Source | UTC interval | TCP payload bytes (sequence-space total) |
|---|---|---:|
| `10.24.16.57:53701` | 08:13:17–08:17:02 | 32,505,856 |
| `10.24.16.57:53722` | 08:17:18–08:19:07 | 16,143,832 |
| `10.24.17.57:54111` | 08:34:11–08:34:44 | 2,097,152 |

The first two sessions total **48,649,688 bytes**, exactly matching the network/DLP log's `observed_upload_bytes=48649688`. The first session (VS-7781) ended with an upstream reset. The second (VS-7782) is marked with a resume header, ends with FIN, and the proxy log records HTTP status 200 at 08:19:09 UTC. This supports probable completion at the network/proxy level, but does not prove remote retention of a complete file or verify its hash.

The memory triage export records a staged archive size of 48,371,944 bytes. The observed upload total is 277,744 bytes larger, which is plausible for protocol/TLS overhead. The capture does not decrypt TLS, so it cannot independently prove the exact content accepted or retained by the remote service. The defensible conclusion is **high confidence that the archive was probably uploaded successfully; remote possession of a verified complete file is not directly proven**.

A further 2,097,152-byte upload attempt is visible from Wi-Fi at 08:34:11–08:34:44 UTC. The DLP log records the 2 MiB attempt being reset/blocked at 08:34:44 UTC (09:34:44 BST).

### Network evidence caveats and unrelated activity

- The log includes duplicated telemetry records; duplicates must not be counted as separate sessions.
- The rare-destination alert for `LAB-ENG07` / `198.51.100.199` is unrelated and was later validated as an approved engineering test service.
- `portal.greengrid-energy.example` / `198.51.100.201` is identified as an established supplier portal and must not be conflated with the lookalike phishing domain.
- A timestamp inconsistency requires explicit discussion: the network log says the 08:31:09 UTC C2 connection was established before the wired quarantine at 08:31:02 UTC, but the PCAPNG parser sees a SYN for that flow at 08:31:09 UTC. Retain both source observations and flag the discrepancy for TShark/telemetry validation.

## 3. Preliminary disk-image findings

Method: read-only inspection of the raw image's MBR and FAT16 structures with an independent parser. This is not an Autopsy result; Autopsy/Sleuth Kit verification and GUI screenshots remain pending.

- Image size: 33,554,432 bytes (32 MiB)
- MBR partition 1: type 0x0E (FAT16 LBA), start sector 2048, length 63,488 sectors
- FAT16: 512-byte sectors, 4 sectors/cluster, 2 FATs, 62 sectors/FAT, 512 root-directory entries
- Inventory: 27 directory entries, including 18 directories and 9 file entries; 2 file entries are marked deleted

Relevant entries:
- `USERS/LPATEL/APPDATA/LOCAL/Microsoft/WINDOWS/INetCache/Content.Outlook/Tender_Clarification_17Sep.html` — 282 bytes, 08:47:52 BST
- `USERS/LPATEL/Downloads/Tender_Clarification_Viewer.zip` — 417 bytes, 08:49:10 BST
- Deleted `USERS/LPATEL/APPDATA/ROAMING/sync.ps1` — 352 bytes, 08:50:18 BST
- Deleted `WINDOWS/SYSTEM32/TASKS/Microsoft/WINDOWS/UPDATE/TelemetrySync` — 427 bytes, 08:51:02 BST
- `USERS/LPATEL/APPDATA/LOCAL/TEMP/SMR_Tender_2026-09-17.zip` — 1,259 bytes, 09:11:32 BST
- Benign comparison artefacts include `OneDriveStartup.lnk`, `EdgeUpdate` and `ProjectNotes.txt`

The reduced disk image's 1,259-byte archive entry is not the same size as the 48,371,944-byte archive reported in memory triage. The supplied README expressly describes the disk image as a reduced teaching image. Do not claim that this small image file is a complete copy of the staged archive or infer that files absent from the image were absent from the original workstation.

The deleted FAT directory entry has lost its first filename character; the remaining name is `YNC.PS1`, consistent with (but not by itself proving) the path `sync.ps1` in the EDR records. Its recovered contents identify it as an inert synthetic training marker with no functional network or persistence code. Its SHA-256 is `f17618f352aea9d7c255f3198b50ba102559fd882a1abf320a499a66dd1e60c7`; the EDR quarantine record gives a different hash (`5d4f6e48a2db35321b3c20e89f50e2070f8036237cf8c0be2de14d784d7ff27a`). These are different artefacts; do not describe the disk marker as the EDR-quarantined script.

The disk task file's FAT timestamp is 08:51:02 BST, while the memory triage notes say the scheduled task was created at 08:54:11 BST. Report both values and explain the source/timestamp distinction rather than silently selecting one.

## 4. Email and memory triage

Email:
- Displayed From: Aaron Mills, `aaron.mills@greengrid-energy.co.uk`
- Return-Path: `notifications@greengrid-docs.example`
- Reply-To: `tenderdesk@greengrid-docs.example`
- Message-ID domain: `greengrid-docs.example`
- SPF and DKIM pass for `greengrid-docs.example`; DMARC fails against the visible `greengrid-energy.co.uk` From domain.
- The attached `Tender_Clarification_17Sep.html` is 512 decoded bytes; SHA-256 `ac4d5f2498cbf96f1f140873b8cedc8446a75047bcfed8c05ad19cc344300bf9`.
- The attachment links to `https://secure-greengrid.example/review?ref=RNL-4821`.

The network log records delivery at 07:44:58 UTC, attachment open at 07:47:46 UTC, Edge launched from Outlook context at 07:47:52 UTC, the suspicious domain resolved at 07:48:01 UTC, and the viewer ZIP downloaded at 07:49:11 UTC.

Supplied Volatility 3 / EDR triage notes (not a raw memory image):
- PowerShell PID 6124 started at 08:50:22 BST with hidden-window, execution-policy-bypass and encoded-command options.
- The recovered command fragment contacts `telemetry-sync.example`, checks for the staged ZIP, and sends it by HTTP PUT to `vaultshare-files.example`.
- File-copy fragments name five confidential tender/engineering/commercial files.
- 7z.exe PID 6880 is recorded at 09:09:12 BST; the archive is recorded at 48,371,944 bytes.
- The `TelemetrySync` task launches hidden PowerShell at logon and repeats every 15 minutes for four hours.
- The suspicious PowerShell process was terminated before memory acquisition; the script was quarantined and scheduled task deleted before capture.
- The full 8 GB memory image is not included in the student archive. The report must describe this as analysis of the supplied Volatility 3 triage export and notes, not a new Volatility run against the raw memory image.
- The OneDrive Run entry is identified as likely legitimate. A WmiPrvSE RWX heuristic hit maps to a signed EDR sensor plugin and is not proof of injection.

## 5. Response chronology (BST)

- 09:20:05 — DLP high-severity alert; alert-only policy did not block the initial transfer.
- 09:31:02 — wired switch port quarantined; Wi-Fi path not checked.
- 09:32:25 — Wi-Fi lease renewed for the same workstation.
- 09:34:44 — DLP blocks a further 2 MiB upload attempt over Wi-Fi.
- 09:38:17 — PowerShell terminated before memory acquisition.
- 09:39:02 — `sync.ps1` quarantined.
- 09:40:09 — `TelemetrySync` task deleted.
- 09:43:21 / 09:44:06 — active sessions revoked, then password reset and temporary sign-in block.
- 09:47:30 — full EDR network containment applied to all adapters.
- 09:48:01 — Wi-Fi client deauthenticated; no further business egress verified after 09:48:34.
- 10:02:14–10:05:51 — memory acquisition; capture occurred after process termination and remediation.
- 10:28:11–11:41:22 — E01 acquisition using a hardware write blocker; verification passed.
- 11:47:50 — evidence-register hostname typo corrected by signed/timestamped amendment, retaining the original entry.
- 12:08:15 — broad newly-registered file-sharing category block caused a supplier-portal impact; rule narrowed at 12:18:33.

## 6. Source cross-check update

The supplementary Evidence Support Pack was received and its text records were imported into `CPS6004-Forensic-Portfolio/support-pack/`. A fuller cross-check, including the PID/start-time discrepancies, the inert deleted-script marker, the exact upload-session interpretation and the 34,794 truncated packets, is recorded in `results/02_source_crosscheck_and_confidence.md`. This file supersedes any broader preliminary wording above.

## 7. Work still required before the final portfolio

1. Put the original ZIP in this repository's `CPS6004-Forensic-Portfolio/data/` folder so the isolated GitHub Actions runner can access it.
2. Run the configured TShark/Wireshark and Autopsy/Sleuth Kit workflow on that repository copy.
3. Verify the preliminary PCAPNG and FAT16 results against actual TShark, Sleuth Kit and Autopsy output.
4. Retain genuine screenshots from the actual Wireshark and Autopsy application windows.
5. Complete the report in the supplied DOCX template and export the final PDF, with all source limitations and discrepancies stated.

**No synthetic screenshot has been substituted for an application screenshot.**
