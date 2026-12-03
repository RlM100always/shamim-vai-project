# Dataset storage

The original uploaded archive is compressed with xz and Base64-split into numbered text parts so it can be stored through the GitHub Contents API without changing the original archive bytes.

The workflow concatenates `CPS6004_dataset.zip.xz.b64.part*`, Base64-decodes the stream, decompresses the xz layer, then extracts the original ZIP. After extraction it verifies the supplied supplementary SHA-256 manifest.

Do not edit the part files. If any part is missing or changed, restoration will fail before analysis begins.
