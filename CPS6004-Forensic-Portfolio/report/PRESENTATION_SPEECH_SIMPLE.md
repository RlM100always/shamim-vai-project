# Simple presentation speech

**Language:** Plain spoken English
**Total target time:** 20 minutes

Use this as a speaking guide. Pause briefly between slides and keep the distinction between evidence and interpretation clear.

## Slide 1 — 0:20

Hello. This presentation explains the St Mary’s Renewables incident on 17 September 2026. I will follow the evidence from the first email to a likely data transfer. I will also explain what the evidence cannot prove.

## Slide 2 — 0:35

The assessment asks for six parts in a 20-minute presentation. I will cover the case, the method, the main findings, the response, professional reflection, and the conclusion. Most of the time goes to the findings because that is where we compare the evidence. The timings are shown here. I will use the slides as a guide, not read every word on screen.

## Slide 3 — 1:00

This case concerns workstation WS-LPATEL, used by project manager Leena Patel. A supplier-style email led to a review page and a ZIP download. The records then show hidden PowerShell, a scheduled task, five tender files, an archive, and upload traffic. The evidence suggests that the upload reached the proxy. But we cannot prove that anyone kept an identical archive at the other end. This limit is important throughout the presentation.

## Slide 4 — 0:45

I had four main questions. Where did the attack begin? What ran on the workstation, and how did it stay active? What files were collected, and what data left the computer? Finally, did the response stop the activity and protect the evidence? I checked email, network and proxy records, memory notes, the disk image, and incident logs. Both the wired and Wi-Fi connections mattered.

## Slide 5 — 1:00

I followed six stages. First, I identified the incident and the sources. Then I protected the original files. I made working copies and checked their hashes. Next, I examined email, network traffic, memory records, and disk files with suitable tools. I compared the times and results from each source. At the end, I reported what I saw separately from what I think it means. I followed recognised guidance, including NIST SP 800-86. I recorded actions throughout the process.

## Slide 6 — 1:05

I chose tools to match each type of evidence. GNU tools and HashMyFiles checked file hashes. Thunderbird let me read the supplied email without opening a mailbox. Wireshark and TShark showed network timing and data volumes. I reviewed the supplied Volatility memory results and examiner notes. Autopsy examined the disk image, and Sleuth Kit gave an independent file listing. NIST and ACPO guidance helped shape the method. The screenshot shows the real HashMyFiles results.

## Slide 7 — 0:55

I kept the supplied archive unchanged and worked from a separate copy. HashMyFiles and GNU tools checked both copies. Their MD5 and SHA-256 values matched. The terminal capture shows the GNU check. The evidence list records fourteen items, their sizes, and their hashes. I also kept a signed correction to a hostname entry, rather than hiding the original mistake. I changed all event times to BST for comparison. A matching hash shows that two files are the same at the time of checking. By itself, it does not prove where a file came from.

## Slide 8 — 0:48

This timeline joins email, computer, network, DLP, and response records. The email arrived at 08:44. Edge opened at 08:47, followed by hidden PowerShell at about 08:50. A scheduled task appeared at 08:54. The archive process started at 09:09, and the first large upload began at 09:13. DLP raised an alert at 09:20. The wired port was isolated at 09:31, but Wi-Fi stayed active. A further attempt was blocked at 09:34. All network adapters were isolated at 09:47.

## Slide 9 — 0:48

The email looked like it came from GreenGrid Procurement and asked Leena to review a cable schedule. The screenshot shows the supplied email and its original headers. The visible sender address did not match the reply address and other header fields. SPF and DKIM passed for a different domain, while DMARC failed for the visible sender. In simple terms, those checks did not confirm the name shown to the user. Records show the email page opened, Edge started, and a ZIP was downloaded soon after. This supports phishing as the first step, but does not prove that a password was entered.

## Slide 10 — 0:48

The supplied memory results show PowerShell starting at about 08:50. It ran hidden and used an encoded command. A script fragment checked for the archive and sent it to a file-sharing site. A scheduled task called TelemetrySync started a hidden script every fifteen minutes. The archive program started at 09:09. The records disagree about that program’s process number. So I rely on the time, command, archive, and network records together, rather than that number alone.

## Slide 11 — 0:48

The network records show twelve encrypted sessions to a server linked by DNS to telemetry-sync.example. They came about every five minutes: the average gap was 300 seconds. The first nine used the wired connection. The last three used Wi-Fi. Memory records link the activity to PowerShell. This pattern strongly supports automated command traffic. The connection was encrypted, so we cannot read its commands from these packet captures.

## Slide 12 — 0:21

This slide zooms in on the first large wired upload. It carried about 32.5 megabytes of network data in just over three minutes. We can see packet direction and timing. The TLS encryption means we cannot see the file contents in the capture.

## Slide 13 — 0:21

This table compares three large network conversations. The first two used the wired connection and carried about 32.5 and 16.1 megabytes. A later Wi-Fi connection carried about 2.1 megabytes. These records confirm the sizes and timing of the traffic. They do not show the contents because the traffic was encrypted.

## Slide 14 — 0:48

I opened the workstation image in Autopsy and checked it with Sleuth Kit. Autopsy reported that the image check completed and its SHA-256 matched the supplied record. Sleuth Kit confirmed the file system and listed the files independently. These results include the downloaded page, the viewer ZIP, an archive, a deleted script entry, and the scheduled task. The deleted script entry is a harmless training marker. It is not the malicious script.

## Slide 15 — 0:21

When I opened the Archives results in Autopsy, two ZIP files appeared. One was the downloaded viewer file. The other was a small tender archive. I checked their names and paths against the separate Sleuth Kit listing. A ZIP label tells us the file type. It does not, by itself, show that a file is harmful.

## Slide 16 — 0:21

Here I opened the actual Deleted Files results in Autopsy. The view shows two entries. One is a small training marker, and its recovered content does not match the malicious script. The other is a scheduled-task entry. Sleuth Kit also lists the deleted entries. A deleted label alone is not proof that a file was malicious.

## Slide 17 — 0:48

The network evidence shows two large wired uploads and a smaller Wi-Fi attempt. The first two were about 32.5 and 16.1 megabytes. A resume marker, a normal end to the connection, and a proxy success response support the view that the transfer probably completed at the proxy. The Wi-Fi attempt was stopped after the DLP system reset it. We have no receipt or matching hash from the remote server. So we cannot prove that a complete copy stayed there.

## Slide 18 — 0:48

Several independent sources tell a similar story. The email headers show a sender mismatch. Memory shows hidden PowerShell. Network records show regular encrypted sessions and large uploads. Disk records show the email page, archive, and scheduled task. Response logs show the delay before full isolation. These are direct observations. I then infer a phishing-led attack and likely upload. The sources support that view, but encryption and missing remote confirmation leave some uncertainty.

## Slide 19 — 1:30

The response helped, but it happened in stages. DLP first raised an alert. At 09:31, responders isolated the wired port, but they did not isolate Wi-Fi. A later Wi-Fi attempt was blocked. Full isolation came at 09:47. The team also stopped PowerShell and removed the task before taking memory evidence. That reduced the evidence still available in memory. Later, the team reset access, isolated all adapters, collected memory, and made a verified disk image using a write blocker. The lesson is to check every connection and save volatile evidence when it is safe to do so.

## Slide 20 — 1:30

I recommend three priorities. First, block or hold unapproved uploads and keep the proxy records. Second, check wired, Wi-Fi, VPN, and other connections before calling a computer isolated. Third, collect memory and response logs before automatic cleanup removes evidence, when it is safe. The organisation should also improve email checks, block risky scripts, use phishing-resistant sign-in, and rehearse its response. Emergency rules should have clear approval and rollback steps. These actions address the gaps seen in this case.

## Slide 21 — 2:30

Even though this is a training dataset, the investigation still needs care. Collect only information that is approved for the case. Limit access, protect confidential material, and remove it when the retention period ends. Privacy law also requires us to collect only what is needed and to keep accurate records. Hashes, custody records, and signed corrections help others review the evidence. They do not guarantee that evidence will be accepted in court. A professional analyst must report the facts fairly and explain limits. For example, OneDrive and Teams were normal work services, and LAB-ENG07 was an approved test service. A memory warning about WmiPrvSE came from a signed security tool. These are not proof of an attack. We also need to be open about uncertainty: the network content is encrypted, and a proxy success response does not prove that a remote user kept the file. The process IDs and times do not match perfectly either. Looking back, stopping the attack was necessary, but deleting the task before memory capture reduced useful evidence. Another analyst could fairly say that the upload probably finished at the proxy, while remote possession remains unproven.

## Slide 22 — 1:30

The evidence supports this sequence: a supplier-themed email, a visit to a review page, a ZIP download, hidden PowerShell, and a scheduled task. Five files were collected and placed in an archive. Encrypted network sessions and upload records support likely transfer completion at the proxy. The later Wi-Fi attempt was stopped. We cannot prove that the remote party kept an identical archive. The main lessons are simple: block unapproved uploads, isolate every connection, and preserve evidence before cleanup when it is safe.

## Slide 23 — 0:20

To finish, these are the main guidance documents and sources used in the investigation. The full report and evidence list are in the project folder. Thank you for listening. I am happy to take questions.
