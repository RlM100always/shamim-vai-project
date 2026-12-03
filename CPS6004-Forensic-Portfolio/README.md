# CPS6004 – Cybercrime and Digital Forensics

This folder contains the St Mary's Renewables incident investigation for CPS6004.

## Current status

- The original St Mary's ZIP has been located and inspected in the ChatGPT conversation workspace.
- Preliminary independent analysis of the original PCAPNG and reduced FAT16 disk image has been recorded in `results/01_preliminary_evidence_analysis.md`.
- The Ubuntu GitHub Actions runner has passed toolchain validation with Wireshark/TShark 4.2.2, The Sleuth Kit 4.15.0, and Autopsy 4.23.1.
- The original ZIP is now committed at `data/CPS6004_Assessment1_St Marys_Dataset.zip`.
- The supplementary `CPS6004_Evidence_Support_Pack.zip` is committed in the same folder. It contains analyst-generated summaries, console captures and a local validation guide; these are not substitutes for Wireshark/Autopsy application screenshots.
- GitHub Actions run 47142116276 was triggered by the dataset commit and is processing the evidence.

## Linux forensic workflow

The workflow installs Wireshark/TShark, The Sleuth Kit, Java 17 and Autopsy 4.23.1. Once the original ZIP is present, it will:
1. restore and verify the supplied dataset;
2. calculate evidence hashes;
3. analyse the PCAPNG with TShark and capture screenshots from the actual Wireshark GUI;
4. examine the raw disk image with Sleuth Kit and Autopsy;
5. run Autopsy ingest and capture a screenshot from the actual Autopsy GUI;
6. retain logs, reports and screenshots as workflow artifacts and commit generated outputs under this folder.

The full 8 GB memory image is not included in the compact student archive. Memory analysis must be attributed to the supplied Volatility 3 triage export and memory notes; do not claim that Volatility 3 was rerun against a raw memory dump.

## Run

Open **Actions → CPS6004 Linux forensic analysis → Run workflow**. The workflow also starts automatically when the original ZIP is committed to the data folder.

## Output locations

- `results/`: hashes, tool transcripts, CSV extracts, Autopsy report exports and preliminary findings.
- `screenshots/`: genuine Wireshark and Autopsy application screenshots.
- `report/`: final report and appendices.
- `cases/`: temporary Autopsy case data (not committed because it contains bulky working databases).

## Evidence integrity

Keep the supplied original archive unchanged. All analysis should use extracted working copies. Clearly separate observed facts, interpretations and limitations in the final report.
