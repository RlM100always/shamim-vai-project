# CPS6004 source cross-check and confidence assessment

Updated from the supplied dataset and the Linux forensic workflow on 4 December 2026. This file records source facts and limits; the final report is the authoritative narrative.

## Archive and Task 1 integrity

- Dataset archive: 438,732 bytes; MD5 `68107101bb02ff23fc0cc8dd0adeef92`; SHA-256 `341f3a1029f166313f4a61efafc3be8ca46e37916df9d405164b9a319616c15f`.
- Support-pack archive: 328,550 bytes; MD5 `b993209cda346a5bd1fc44b3444f8c5f`; SHA-256 `b833d8567343776675a5bea5a8e298d06d6ca4d94c2d23a0edf8ada5469b8f9e`.
- Task 1 sample: 3,328 bytes; MD5 `1a7782c4976c7eb47509d26ad332cf06`; SHA-256 `32fa2d8537d2a1479fc0d25c5a9d4bd2601d961a1750e76144e0296efab293d5`.
- The working copy produced the same MD5 and SHA-256. GNU coreutils output is in `00_tool_versions_and_hashes.txt`; the HashMyFiles CSV and GUI screenshot are produced by the dependent native Windows job.

## Network and incident-log correlation

- The PCAPNG was analysed with Wireshark/TShark 4.2.2. Twelve near-five-minute TLS sessions to `203.0.113.44` are consistent with periodic C2-like traffic; encrypted payload content is not claimed as decoded.
- Two wired upload sessions to `192.0.2.145` total 48,649,688 TCP payload bytes, matching the DLP alert. The resumed flow ends with proxy HTTP 200. This supports probable network/proxy completion, not proof that a remote party retained a file matching the EDR archive hash.
- The network log annotates a connection at 08:31:09 UTC as established before port quarantine, but the incident log records wired quarantine at 08:31:02 UTC. The packet/log timestamp is seven seconds later; this conflict remains explicit.
- A later Wi-Fi attempt transferred 2,097,152 bytes before DLP reset it. Wired-only isolation was therefore insufficient.

## Disk, memory and acquisition records

- The supplied workstation image is 33,554,432 bytes (32 MiB), FAT16, and not the full NVMe. Its SHA-256 is `86642653e7260df019e0f137d665398f888e597a23ce8e54a2a3bd18918a9ed3`.
- Autopsy 4.23.1 imports the reduced image into a native case and completes ingest. Sleuth Kit 4.15.0 independently examines the partition and filesystem entries.
- The incident log records the full E01 SHA-256 as `3fd1dd018c62c57a13861bf9463f401e6e6ae9b58fdb682c78ff498d23d66a31` and records a verification pass. The E01 bytes are not supplied, so this value is transcribed from the log, not independently re-hashed.
- The incident log records an 8 GiB memory acquisition and SHA-256 `4ebc7bf2cdf2cb5ba194a9f79bbd7f5486d5018c701497189c28eef69408baf3`, with a post-copy match. The raw memory image is not supplied; the report uses the supplied Volatility 3 triage export and notes, not a fresh raw-image Volatility run.

## Confidence and limits

High confidence: the phishing email was opened; hidden PowerShell and the scheduled task are recorded; the periodic TLS pattern and upload traffic are supported by multiple sources; five confidential files are listed in the EDR evidence.

Qualified confidence: upload completion is probable at network/proxy level, but remote possession of the exact archive is not proven. The reduced disk image cannot establish what was or was not present on the full NVMe. Tool parser limitations and timestamp/PID conflicts are retained.

The full incident log is preserved as `43_incident_log_source.txt`. See `06_evidence_register.csv` for item-by-item availability, hashes and provenance.
