# CPS6004 – Cybercrime and Digital Forensics

This folder contains the St Mary's Renewables incident investigation for CPS6004.

## Evidence and scope

The supplied teaching dataset is synthetic. The archive includes a PCAPNG network capture, a reduced 32 MiB raw workstation image, email evidence, incident logs, a Volatility 3 examiner triage export, the report template, and Appendices D and E.

Important scope limits:
- The workstation image is a reduced teaching image, not the full NVMe acquisition.
- The original 8 GB memory image is not included. Memory findings must be attributed to the supplied Volatility 3 triage export and memory notes; do not claim to have rerun Volatility 3 on a raw dump.
- The PCAPNG snap length is 128 bytes. TLS payloads are encrypted and larger frames are truncated.
- Packet timestamps are UTC; FAT timestamps in the reduced image are BST on the incident date.

## Linux forensic workflow

The GitHub Actions workflow provisions Ubuntu with Wireshark/TShark, The Sleuth Kit, Java 17 and Autopsy 4.23.1. It restores and verifies the dataset, calculates hashes, analyses the PCAPNG, examines the raw disk image, runs Autopsy ingest, and captures screenshots from the actual Wireshark and Autopsy application windows.

The screenshots are retained only when captured from the actual application windows. A command-line summary or custom parser image is never labelled as a Wireshark/Autopsy screenshot.

## Run

Open **Actions → CPS6004 Linux forensic analysis → Run workflow**. A push affecting this folder also triggers the workflow.

## Output locations

- `results/`: tool transcripts, hashes, CSV extracts and Autopsy report exports.
- `screenshots/`: genuine Wireshark and Autopsy application screenshots.
- `report/`: completed report and appendices.
- `cases/`: temporary Autopsy case data (not committed because it contains bulky working databases).

## Academic integrity

The portfolio must distinguish observed artefacts, interpretations and limitations. Check all generated results against the source files and personalise the final cover page with the correct student ID before submission.
