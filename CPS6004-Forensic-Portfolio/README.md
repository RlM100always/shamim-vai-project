# CPS6004 Digital Forensics Portfolio

This folder contains the St Mary's Renewables Ltd. assessment evidence, repeatable forensic scripts, analysis outputs, screenshots and report draft.

## Run the analysis on GitHub

The workflow is `.github/workflows/cps6004-forensics.yml`. It runs on relevant pushes and can also be started manually from **GitHub → Actions → CPS6004 Linux forensic analysis → Run workflow**.

The Ubuntu 24.04 runner installs:

- Wireshark and TShark
- The Sleuth Kit command-line tools
- Autopsy 4.23.1
- Sleuth Kit 4.15.0 Java/JNI bindings required by Autopsy
- OpenJDK 17
- Xvfb, Openbox and D-Bus for genuine GUI sessions and screenshots
- Python and supporting utilities for hashing, email parsing and timeline generation

The workflow restores both evidence archives, validates hashes, analyses the network capture, examines the reduced disk image with Sleuth Kit, captures two Wireshark GUI screenshots, and runs the Autopsy case/import/ingest/GUI workflow. The Autopsy command-line profile explicitly disables the Windows-only aLEAPP, iLEAPP and YARA modules on the Linux runner; other supported modules remain enabled. An Autopsy screenshot is created only when a visible application window is detected. Generated outputs are committed under `results/`, `screenshots/` and `cases/`; a run artifact is also uploaded even if one tool step fails.

## Project layout

| Path | Contents |
|---|---|
| `data/` | Original assessment dataset and supplementary evidence support pack |
| `scripts/restore_dataset.sh` | Extracts evidence archives into an isolated working directory |
| `scripts/run_forensics.sh` | Hash, email, network, disk and timeline analysis |
| `scripts/capture_wireshark.sh` | Captures genuine Wireshark GUI views using display filters |
| `scripts/run_autopsy.sh` | Tests Autopsy CLI, creates a case, adds the disk image, runs ingest and captures the GUI |
| `results/` | Tool versions, raw command outputs, hash records, parsed tables, timeline and recovered files |
| `screenshots/` | Genuine application screenshots |
| `report/draft_report.md` | Evidence-led report draft |
| `cases/` | Native Autopsy case data, when case creation succeeds |

## Evidence and reporting limits

- The original assessment dataset and supplementary support pack are retained unchanged in `data/`.
- The supplied workstation image is a reduced 32 MiB teaching image, not a full forensic acquisition.
- The raw 8 GB memory image is not present in the supplied archives. Memory discussion is based on the supplied Volatility 3 triage export and examiner notes; the workflow does not claim a fresh Volatility run against a raw dump.
- Encrypted TLS payloads are not described as decrypted. Upload completion is assessed from packet, proxy and DLP metadata and is qualified accordingly.
- Sleuth Kit findings are labelled as Sleuth Kit findings. They are not presented as Autopsy results unless Autopsy itself creates and records the corresponding artefacts.
- Only genuine application captures are labelled as application screenshots. Parser summaries and console outputs remain separately identified.

## Reproducibility

The workflow records tool versions, command output, source hashes, analysis outputs and screenshots. The original evidence is not modified; scripts operate on extracted working copies. Check the latest Actions run and the files in `results/` before using any finding in the final report.
