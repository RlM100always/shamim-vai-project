# CPS6004 Forensic Portfolio — Full 20-Minute Presentation Speech

**Presentation:** St Mary’s Renewables digital forensic investigation  
**Slides:** 23  
**Target duration:** 20:00  
**Delivery:** Plain, spoken English  
**Suggested pace:** Around 130–135 words per minute, with short pauses. The slide timings below add up to exactly 20 minutes.

Use the slide titles and timings as your guide. Speak naturally, pause briefly when pointing to screenshots or diagrams, and keep observed facts separate from your interpretation. Do not claim that the remote party definitely retained the files.

---

## Slide 1 — Title and case identification
**Time: 0:20**

Good morning. My presentation examines the St Mary’s Renewables incident on 17 September 2026. I will explain how a supplier-themed email led to suspicious activity on one workstation, what the digital evidence shows, how the response worked, and where the evidence leaves questions unanswered.

## Slide 2 — Presentation structure
**Time: 0:35**

I have organised the presentation into the six parts required by the assessment. I will begin with the case and investigation objectives, then explain the forensic method and tools. The main section presents the findings from email, memory, network and disk evidence. After that, I will evaluate the incident response, discuss ethical and legal duties, and finish with the conclusion and recommendations. I will spend most of the time on the evidence and how the different sources support one another.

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

The email appeared to come from GreenGrid Procurement and asked Leena to review a cable schedule. I checked the original message headers rather than relying only on the sender name displayed on screen. The visible From domain was different from the Return-Path, Reply-To and Message-ID domains. SPF and DKIM passed for the other domain, but DMARC failed to align it with the visible sender. In plain terms, the technical checks did not confirm the identity shown to the user. The HTML attachment contained a review-page link. The page opened, Edge launched, and the viewer ZIP downloaded soon afterwards. This supports phishing as the initial access route, but there is no evidence proving that Leena entered a password.

## Slide 10 — Hidden PowerShell and persistence
**Time: 0:48**

The supplied memory findings show hidden PowerShell starting at about 08:50 with an encoded command. A recovered command fragment refers to the archive and to sending it to the file-sharing destination. The workstation also had a scheduled task named TelemetrySync. It used a hidden PowerShell action to run a script called sync.ps1 every fifteen minutes for up to four hours. This is evidence of persistence because the task could restart the activity without the user manually launching it each time. Some records disagree about the exact process ID and a few timestamps. I therefore rely on the command, process name, archive and network evidence together, rather than treating one disputed number as conclusive.

## Slide 11 — Periodic encrypted network sessions
**Time: 0:48**

The network capture contains twelve TLS sessions to 203.0.113.44 on port 443. DNS records associate that address with telemetry-sync.example. The sessions occurred at an average interval of about 300 seconds, or five minutes, with only a small variation. The first nine used the wired interface and the final three used Wi-Fi. The supplied memory findings link the activity to PowerShell. This regular timing and cross-source link strongly support command-and-control-like activity. I use the phrase “C2-like” because the traffic is encrypted. The packet capture shows connections and timing, but it does not let us read the commands inside those TLS sessions.

## Slide 12 — First wired upload in Wireshark
**Time: 0:21**

This view focuses on the first large wired upload. Wireshark records about 32.5 megabytes of TCP payload across the connection, which lasted just over three minutes and included more than twenty-two thousand packets. We can inspect packet direction, timing and volume. Because the session used TLS, the capture does not reveal the actual file contents.

## Slide 13 — Comparison of upload conversations
**Time: 0:21**

This table compares the three relevant upload conversations. The two wired sessions carried about 32.5 and 16.1 megabytes. The later Wi-Fi attempt carried about 2.1 megabytes before it was reset by DLP. The two wired sessions total about 48.65 megabytes, matching the DLP alert. These figures support the transfer analysis, but encrypted traffic does not show the exact files received at the remote end.

## Slide 14 — Disk examination with Autopsy and Sleuth Kit
**Time: 0:48**

I examined the workstation image using Autopsy and cross-checked the filesystem with Sleuth Kit. Autopsy completed its data-source integrity check, and the SHA-256 value matched the supplied manifest. Sleuth Kit independently confirmed the partition and FAT16 filesystem. The file listing included the cached review page, the viewer ZIP, archive-related artefacts, and entries for the scheduled task and a deleted script marker. These findings connect the email and execution evidence to files stored on the workstation. They also show why it is useful to compare two tools rather than relying on one application's result alone.

## Slide 15 — Archive files in Autopsy
**Time: 0:21**

The Autopsy Archives view shows two ZIP filenames: the downloaded Tender Clarification Viewer and the later tender archive. I checked these entries against the Sleuth Kit listing. The filenames help connect the download and staging stages. A ZIP file is only a file type, though; its presence alone does not prove that it is malicious.

## Slide 16 — Deleted filesystem entries
**Time: 0:21**

The Deleted Files view contains two entries: the script marker named YNC.PS1 and the TelemetrySync task entry. The recovered YNC.PS1 content identifies itself as an inert training artefact, and its hash differs from the quarantined malicious script. So I do not describe it as the malware. The task entry is relevant to persistence, but its timestamp does not perfectly match the memory notes.

## Slide 17 — Assessing the likely data transfer
**Time: 0:48**

The two wired upload sessions carried 48,649,688 TCP payload bytes in total. The first session reset, but the second included a resume indicator, ended normally, and received a proxy HTTP 200 response. Together, these details support probable completion at the network and proxy level. The archive recorded by EDR was slightly smaller than the observed network total, so I do not treat the byte counts as proof of an exact file-for-file match. The later Wi-Fi attempt transferred about two megabytes before DLP reset it. There is no remote receipt or matching hash, so remote possession remains unconfirmed.

## Slide 18 — Correlation and confidence
**Time: 0:48**

The main conclusion does not depend on one screenshot or one log. Email headers show a sender mismatch. Memory records show hidden PowerShell and the scheduled task. Network evidence shows repeated encrypted sessions and large uploads. Disk evidence shows the review page, viewer ZIP and task-related entries. Incident logs explain the containment gap. I also checked alternative explanations. OneDrive and Teams were normal work services, LAB-ENG07 was an approved engineering test service, and the WmiPrvSE memory warning came from a signed EDR component. These should not be labelled as attacks. I kept timestamp and process-ID differences visible. One network annotation says a connection preceded quarantine, but its timestamp is seven seconds after the wired port was quarantined, so that conflict remains unresolved.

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

This case uses a synthetic training dataset, but the professional duties are the same ones that apply in a real investigation. An analyst must have an approved purpose and legal basis for collecting information. The investigation should collect only what is relevant, limit access to authorised people, protect confidential material and keep it only for the required retention period. The report refers to the UK GDPR, especially Article 5, and the Data Protection Act 2018. These frameworks include principles such as data minimisation, accuracy, storage limitation, integrity and confidentiality.

There is also a duty to protect the evidence itself. Original files should be preserved, working copies should be checked, and every transfer or examination should be recorded. Hashes and chain-of-custody records help another examiner understand what was handled and whether it changed during the process. They do not automatically guarantee that evidence will be accepted by a court. The analyst must still explain how it was collected and what the results can support.

Professional judgement matters just as much as technical skill. A forensic analyst should not label every unusual process or network connection as malicious. In this case, OneDrive and Teams were normal work services. LAB-ENG07 was later confirmed as an approved engineering test service. The WmiPrvSE warning was associated with a signed EDR sensor component. Treating those items as attacks would create a misleading report and could harm innocent users or disrupt normal work.

The report also avoids claiming more than the evidence proves. The TLS payloads are encrypted, so I cannot identify every transferred byte from the packet capture. A proxy HTTP 200 response supports likely completion at the proxy, but it does not prove that a remote person retained an identical archive. Some process IDs and timestamps also differ between records. I have reported those conflicts instead of choosing whichever value best fits the theory. The deleted YNC.PS1 entry is an inert training marker, not the malicious script.

Finally, there is a difficult balance between containment and preservation. Stopping suspicious activity is important, but terminating a process or deleting a scheduled task before collecting memory can remove useful evidence. If immediate containment is necessary, the responder should record why it could not wait, what was changed, and what evidence may have been affected. In my view, this is the main professional lesson: be careful, proportionate and transparent, and make conclusions that another examiner can independently review.

## Slide 22 — Conclusion and organisational lessons
**Time: 1:30**

To conclude, the evidence supports a phishing-led compromise of workstation WS-LPATEL. A supplier-themed email led to a review-page visit and a viewer ZIP download. Hidden PowerShell then ran, and the TelemetrySync scheduled task provided a way for the activity to repeat. Five confidential tender files were accessed: pricing, cable-route engineering, risk-register, bid-strategy and supplier-discount material. The files were staged in an archive, and the network records show two large wired uploads to an unauthorised file-sharing destination.

The second wired session resumed and ended with a proxy HTTP 200 response. That makes completion at the network and proxy layer probable. The later Wi-Fi attempt was reset by DLP. However, because the traffic was encrypted and there is no remote receipt or matching hash, the investigation cannot prove that the remote party kept a complete copy of the archive.

The incident could expose sensitive tender pricing, engineering plans and negotiation information. The organisation should therefore improve email controls, restrict risky scripts, block unapproved archive uploads, isolate every network interface and preserve volatile evidence before remediation whenever it is safe. The strongest conclusion is the one the evidence supports, with uncertainty stated clearly.

## Slide 23 — References and questions
**Time: 0:20**

The final slide lists the guidance and sources used, including NIST SP 800-86, NIST SP 800-61 Revision 3, the ACPO digital-evidence guide, UK data-protection law, and the tool documentation. The full evidence register and report are in the project folder. Thank you for listening. I am happy to answer your questions.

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
