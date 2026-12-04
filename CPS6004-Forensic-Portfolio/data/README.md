# Original St Mary's evidence archive

The original archive used for this assessment is named:

`CPS6004_Assessment1_St Marys_Dataset.zip`

Upload that exact archive into this folder. The workflow expects this exact path and will:
1. preserve the uploaded ZIP unchanged;
2. extract it into a temporary analysis directory;
3. verify the supplementary SHA-256 manifest;
4. run TShark, Sleuth Kit and Autopsy against the supplied PCAPNG and reduced raw disk image;
5. retain logs, generated reports and actual GUI screenshots.

The archive contains the Volatility 3 triage export and memory examiner notes. Analyse the process, command-line, network, file-scan, registry and persistence artefacts in those records, then correlate them with the network capture, disk findings and incident timeline.

The repository workflow runs automatically when this archive is committed to this folder, or can be started manually from GitHub Actions.
