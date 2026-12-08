# CPS6004 Forensic Portfolio — Full 20-Minute Presentation Speech

**Presentation:** St Mary’s Renewables digital forensic investigation  
**Slides:** 23  
**Target duration:** 20:00  
**Delivery:** Plain, spoken English  
**Suggested pace:** Around 110–115 words per minute overall, with short pauses on evidence slides. The slide timings below add up to exactly 20 minutes.

Use the slide titles and timings as your guide. Speak naturally, pause briefly when pointing to screenshots or diagrams, and keep observed facts separate from your interpretation. Do not claim that the remote party definitely retained the files.

---

## Slide 1 — Title and case identification
**Time: 0:20**

Good morning. My presentation examines the St Mary’s Renewables incident on 17 September 2026. I will explain how a supplier-themed email led to suspicious activity on one workstation, what the digital evidence shows, how the response worked, and where the evidence leaves questions unanswered.

## Slide 2 — Presentation structure
**Time: 0:35**

I have organised this talk into the six parts required by the assessment. I will introduce the case and investigation objectives, explain the forensic method and tools, then present findings from email, memory, network and disk evidence. I will evaluate the response, discuss ethical and legal duties, and finish with the conclusion and recommendations. Most of the time is given to the findings and their limits.

## Slide 3 — Incident summary and reconstructed attack path
**Time: 1:00**

The investigation focuses on workstation WS-LPATEL, used by project manager Leena Patel. The records indicate that a supplier-style email led to a review page and a ZIP download. After that, the workstation showed hidden PowerShell activity and a scheduled task that could run a script repeatedly. Five confidential North Sea tender files were accessed and placed into an archive. Network records then showed large encrypted uploads to an unauthorised file-sharing destination. The wired upload traffic totalled about 48.65 megabytes. This is strong evidence of likely transfer completion at the proxy. However, there is no remote receipt or matching hash, so I cannot say that the recipient definitely kept a complete copy.

## Slide 4 — Investigation objectives and evidence scope
**Time: 0:45**

I used four questions to guide the investigation. First, how did the activity begin? Second, what executed on the workstation and how did it persist? Third, which files were accessed, and what evidence shows that data left the device? Finally, did the response contain the incident while protecting the evidence? To answer these questions, I examined the supplied email, network capture and logs, memory triage notes, workstation disk image, and incident-response records. I also considered both network interfaces: wired address 10.24.16.57 and Wi-Fi address 10.24.17.57.

## Slide 5 — Forensic process
**Time: 1:00**

I followed a six-stage forensic process. I started by identifying the incident, the workstation and the evidence sources. I then preserved the supplied originals and recorded their condition. Next, I created working copies and checked their hashes before examination. I examined the email, network traffic, memory findings and disk image with tools suited to each source. I then compared timestamps, filenames, process information and network activity to build one timeline. Finally, I reported the observations, my interpretation and the limits separately. This approach follows the principles in NIST Special Publication 800-86. I also recorded actions and normalised event times to British Summer Time so that events from different systems could be compared fairly.

## Slide 6 — Tools and frameworks
**Time: 1:05**

Each tool had a specific role. GNU coreutils and HashMyFiles were used to calculate and compare MD5 and SHA-256 hashes. Thunderbird was used to inspect the supplied email offline, including its original headers. Wireshark and TShark were used to examine DNS lookups, encrypted sessions, packet timing and upload volumes. For memory, I reviewed the supplied Volatility 3 triage output and examiner notes. The raw memory image was not supplied, so I am reporting those provided findings rather than claiming that I independently reran Volatility on a memory dump. Autopsy was used to examine the workstation image, while Sleuth Kit provided an independent filesystem listing. NIST and ACPO guidance informed the process. The screenshots on this slide and the next slides show the actual application outputs retained in the project.

## Slide 7 — Evidence integrity and chain of custody
**Time: 0:55**

The original evidence archive was kept unchanged. I extracted it into a separate working area and examined verified copies. HashMyFiles and GNU coreutils returned matching MD5 and SHA-256 values for the source sample and its working copy. The SHA-256 match is particularly useful because it provides a stronger modern integrity check than MD5. The evidence register records fourteen items, their sizes, hashes and examination methods. I also retained a signed correction to a hostname entry instead of silently changing the original record. One important point is that a matching hash shows that two files are identical when checked. It does not, on its own, prove who created a file or where it originally came from.

## Slide 8 — Consolidated incident timeline
**Time: 0:48**

This timeline combines records from email, the endpoint, network monitoring, DLP and the response team. The email arrived at about 08:45 BST. The review page opened shortly before 08:48, and the viewer ZIP downloaded at 08:49. Hidden PowerShell started at about 08:50, followed by the TelemetrySync task. The archive process began around 09:09, and the first large upload started at 09:13. DLP raised an alert at 09:20. The wired port was quarantined at 09:31, but Wi-Fi remained active. A later Wi-Fi attempt was blocked, and full isolation of all adapters was applied at about 09:47.

## Slide 9 — Phishing email and initial access
**Time: 0:48**

The email appeared to come from GreenGrid Procurement and asked Leena to review a cable schedule. I checked the original headers, not just the displayed sender. The From domain differed from the Return-Path, Reply-To and Message-ID domains. SPF and DKIM passed for the other domain, but DMARC failed alignment with the visible sender. The HTML attachment linked to a review page. Records show it opened, Edge launched, and a viewer ZIP downloaded soon after. This supports phishing as the entry route, but does not prove that a password was entered.

## Slide 10 — Hidden PowerShell and persistence
**Time: 0:48**

Supplied memory findings show hidden PowerShell starting at about 08:50 with an encoded command. A recovered fragment refers to checking for the archive and sending it to the file-sharing site. The TelemetrySync scheduled task ran hidden PowerShell through sync.ps1 every fifteen minutes for up to four hours. This could restart the activity automatically. Process IDs and some timestamps differ between records, so I rely on the command, process name, archive and network evidence together.

## Slide 11 — Periodic encrypted network sessions
**Time: 0:48**

The network capture contains twelve TLS sessions to 203.0.113.44 on port 443. DNS records associate that address with telemetry-sync.example. The sessions occurred at an average interval of about 300 seconds, or five minutes, with only a small variation. The first nine used the wired interface and the final three used Wi-Fi. The supplied memory findings link the activity to PowerShell. This regular timing and cross-source link strongly support command-and-control-like activity. I use the phrase “C2-like” because the traffic is encrypted. The packet capture shows connections and timing, but it does not let us read the commands inside those TLS sessions.

## Slide 12 — First wired upload in Wireshark
**Time: 0:21**

This Wireshark view focuses on the first wired upload. It carried about 32.5 megabytes of TCP payload across 22,265 packets in roughly 225 seconds. We can see direction, timing and volume, but TLS encryption hides the file contents.

## Slide 13 — Comparison of upload conversations
**Time: 0:21**

Three upload conversations are shown here. The two wired sessions carried about 32.5 and 16.1 megabytes. The later Wi-Fi attempt carried about 2.1 megabytes before DLP reset it. The wired total matches the DLP alert, but encryption hides the files themselves.

## Slide 14 — Disk examination with Autopsy and Sleuth Kit
**Time: 0:48**

I examined the workstation image using Autopsy and cross-checked the filesystem with Sleuth Kit. Autopsy completed its data-source integrity check, and the SHA-256 value matched the supplied manifest. Sleuth Kit independently confirmed the partition and FAT16 filesystem. The file listing included the cached review page, the viewer ZIP, archive-related artefacts, and entries for the scheduled task and a deleted script marker. These findings connect the email and execution evidence to files stored on the workstation. They also show why it is useful to compare two tools rather than relying on one application's result alone.

## Slide 15 — Archive files in Autopsy
**Time: 0:21**

Autopsy lists two ZIP files: Tender_Clarification_Viewer.zip and SMR_Tender_2026-09-17.zip. I checked both names against the Sleuth Kit listing. They connect the download and staging stages, but a ZIP file is not automatically malicious.

## Slide 16 — Deleted filesystem entries
**Time: 0:21**

Autopsy lists YNC.PS1 and TelemetrySync as deleted entries. Recovered content identifies YNC.PS1 as an inert training marker, not the quarantined malicious script. The task entry supports persistence, although its timestamp differs from the memory notes.

## Slide 17 — Assessing the likely data transfer
**Time: 0:48**

The two wired upload sessions carried 48,649,688 TCP payload bytes in total. The first session reset, but the second included a resume indicator, ended normally, and received a proxy HTTP 200 response. Together, these details support probable completion at the network and proxy level. The archive recorded by EDR was slightly smaller than the observed network total, so I do not treat the byte counts as proof of an exact file-for-file match. The later Wi-Fi attempt transferred about two megabytes before DLP reset it. There is no remote receipt or matching hash, so remote possession remains unconfirmed.

## Slide 18 — Correlation and confidence
**Time: 0:48**

Several sources support the same sequence: email headers show sender mismatch, memory shows hidden PowerShell and a scheduled task, network records show regular encrypted sessions and large uploads, and disk records show the review page and archive artefacts. I also checked benign activity: OneDrive and Teams were normal, LAB-ENG07 was approved, and WmiPrvSE mapped to a signed EDR component. A network timestamp conflict remains unresolved, so I have not treated it as proof of pre-quarantine traffic.

## Slide 19 — Incident response evaluation
**Time: 1:30**

The response reduced the risk, but the sequence had weaknesses. DLP first raised a high-severity alert at about 09:20, while the first wired upload had already started. The alert was not an automatic block. At 09:31, the team quarantined the wired port. However, the workstation still had Wi-Fi, and a later connection used that interface. About two megabytes moved before DLP reset the attempt. This shows that isolating one network connection is not the same as isolating the whole device.

There was another evidence-preservation issue. PowerShell was terminated, the script was quarantined and the scheduled task was deleted before memory acquisition. Those actions may be reasonable for containment, but they changed or removed volatile evidence. The team later revoked sessions, reset the password and applied isolation to all adapters. Memory was then collected and hash-verified, followed by NVMe imaging through a hardware write blocker. The imaging verification passed. A hostname error was also corrected through a signed amendment, and an over-broad file-sharing block was narrowed when it affected a legitimate supplier portal. The key lesson is to balance fast containment with evidence preservation, and to document any action that must happen before collection.

## Slide 20 — Recommendations
**Time: 1:30**

I recommend eight improvements, grouped around prevention, containment and evidence handling.

First, strengthen email and web controls. Enforce DMARC alignment and quarantine lookalike review domains, suspicious HTML attachments and risky archive downloads. Second, restrict hidden or encoded PowerShell execution and enable Script Block Logging, Module Logging and AMSI so that future investigations have better records.

Third, configure DLP to block or hold confidential archive uploads to unapproved services, rather than only raising an alert. Keep proxy receipts and logs for later review. Fourth, make endpoint isolation cover every interface. Responders should check wired, Wi-Fi, VPN and any secondary connection before declaring a workstation contained.

Fifth, preserve memory, scripts and scheduled-task definitions before automated cleanup whenever it is safe. Sixth, revoke active sessions, reset affected credentials and use phishing-resistant multi-factor authentication. Seventh, synchronise system clocks, record time zones, hash evidence copies and document corrections with signed amendments. Finally, practise these steps in incident-response exercises. Emergency rules should also have clear approval, time limits and rollback steps, so that a temporary block does not unnecessarily disrupt legitimate services.

## Slide 21 — Ethical, legal and professional reflection
**Time: 2:30**

This case uses synthetic training data, but professional duties remain the same. Collection needs an approved purpose and legal basis. The analyst should collect only relevant material, limit access to authorised people, protect confidential information and follow retention rules. The report refers to UK GDPR Article 5 and the Data Protection Act 2018, including data minimisation, accuracy, storage limitation, integrity and confidentiality.

Evidence must also be protected. Preserve originals, check working copies and record each transfer and examination. Hashes and chain-of-custody records help another examiner understand what was handled and whether it changed. They do not guarantee court acceptance; the analyst must still explain the collection method and limits.

Technical judgement must be fair. An unusual process or connection is not automatically malicious. Here, OneDrive and Teams were normal work services. LAB-ENG07 was an approved engineering test service. The WmiPrvSE warning came from a signed EDR sensor component. Calling these items malicious would make the report inaccurate and could disrupt legitimate work.

The report also avoids overstating the result. TLS encryption prevents us from reading the payload. A proxy HTTP 200 supports likely completion at the proxy, but does not prove that a remote person kept an identical archive. Process IDs and timestamps differ in some records. I have reported those conflicts, and I have not described the deleted YNC.PS1 training marker as malware.

Finally, containment and preservation can conflict. Stopping suspicious activity matters, but terminating a process or deleting a task before memory capture can remove evidence. If immediate action is necessary, responders should record why, what they changed and what evidence may have been affected. A professional analyst should be proportionate, transparent and careful to state only what the evidence supports.

## Slide 22 — Conclusion and organisational lessons
**Time: 1:30**

To conclude, the evidence supports a phishing-led compromise of WS-LPATEL. A supplier-themed email led to a review page and viewer ZIP download. Hidden PowerShell ran, and the TelemetrySync task could repeat it. Five confidential tender files covering pricing, cable routes, risk, bid strategy and supplier discounts were accessed and staged in an archive. Two large wired uploads went to an unauthorised file-sharing destination.

The second wired session resumed and ended with a proxy HTTP 200 response, so completion at the network and proxy layer is probable. The later Wi-Fi attempt was reset. However, encrypted traffic and the absence of a remote receipt or matching hash mean that remote retention of a complete archive is unproven.

The organisation should strengthen email and script controls, block unapproved uploads, isolate every interface and preserve volatile evidence before remediation when safe. The conclusion must remain limited to what the records support.

## Slide 23 — References and questions
**Time: 0:20**

The references include NIST SP 800-86, NIST SP 800-61 Revision 3, the ACPO digital-evidence guide, UK data-protection law and tool documentation. The full report and evidence register are in the project folder. Thank you. I am happy to take questions.

---

## Timing check

| Section | Slides | Time |
|---|---:|---:|
| Case overview | 1–4 | 2:40 |
| Forensic process and methodology | 5–7 | 3:00 |
| Findings and evidence correlation | 8–18 | 7:00 |
| Incident response and recommendations | 19–20 | 3:00 |
| Ethical, legal and professional reflection | 21 | 2:30 |
| Conclusion | 22 | 1:30 |
| References and close | 23 | 0:20 |
| **Total** | **23 slides** | **20:00** |

**Delivery reminder:** The script is written for a steady presentation pace. Pause briefly on evidence screenshots and allow the audience time to read important figures. If you are running short, do not remove the limitations about encryption, remote possession, or the deleted training marker; those are important to an accurate forensic conclusion.
