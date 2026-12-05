# Genuine application screenshots

These are original captures from the actual applications or terminals used in the examination. The report and presentation use the same verified image assets. The Volatility 3 image is explicitly labelled as a review of supplied plugin output because the dataset contains no raw memory image.

- `HashMyFiles_Task1_hash_verification.png` — native HashMyFiles 2.52 source/working-copy comparison on Windows Server 2022
- `HashVerification_terminal.png` — GNU coreutils md5sum and sha256sum verification in a real terminal
- `Thunderbird_phishing_email.png` — supplied EML opened offline in Thunderbird
- `Thunderbird_message_source.png` — original message headers and authentication results in Thunderbird
- `Wireshark_C2_beacon_filter.png` — focused Wireshark view of the 12 initial SYNs to 203.0.113.44
- `Wireshark_upload_endpoint_filter.png` — focused Wireshark view of upload TCP connection setup/teardown packets to 192.0.2.145
- `Volatility3_memory_analysis.png` — supplied Volatility 3 triage output reviewed in a terminal; no new plugin run against a raw dump is claimed
- `Autopsy_case_open_in_gui.png` — native Autopsy case with the workstation data source registered
- `Autopsy_file_types_view.png` — Autopsy File Types → By Extension → Archives (2), showing both ZIP filenames
- `Autopsy_deleted_files_view.png` — Autopsy Deleted Files → File System (2), showing _YNC.PS1 and TelemetrySync
- `SleuthKit_file_listing.png` — actual Sleuth Kit 4.15.0 fls recursive file listing
- `SleuthKit_deleted_entries.png` — actual Sleuth Kit fls deleted-entry listing

The screenshot pixels are not recreated, composited or substituted with mock application windows. The original captures and supporting text outputs are retained in this folder and `results/`.


The report and PowerPoint embed the same three full-window Autopsy PNGs. Other evidence figures use their existing display copies. See [capture verification](../results/82_autopsy_gui_capture_verification.txt) for dimensions, hashes and OCR.
