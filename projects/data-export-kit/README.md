# data-export-kit

Local-first handling of platform data-export archives (ChatGPT, Reddit,
Google Takeout, Twitch, ...). Nothing is uploaded; originals are never
modified.

## Steps

1. Inspect: `export-peek` in
   [nightly-tool-forge](https://github.com/VyrixLin/nightly-tool-forge/tree/main/tools/export-peek)
   lists an export ZIP's central directory and classifies sensitive-looking
   file names without reading contents. (Done 2026-12-30.)
2. **Repack without sensitive files** (`repack.py`, done 2026-12-31):
   writes a new ZIP excluding chosen sensitive categories, always skips
   unsafe entries (path traversal, absolute paths, symlinks, encrypted),
   verifies the output entry set and sizes, and writes a JSON manifest of
   kept / removed / skipped files.

   ```bash
   python3 repack.py export.zip -o clean.zip
   python3 repack.py export.zip --dry-run
   python3 repack.py export.zip -o clean.zip --exclude "private messages,location"
   ```

   Default excludes every category except `photos / media`. Classification
   is by file name only; contents are streamed, never inspected.
3. Chat exports (`conversations.json`, incl. split volumes) to Markdown.
4. Totals-only yearly stats (counts by month/role, no titles or names).
5. Single-file web preview of the archive listing.

## Known limits

- Name-based classification misses sensitive files with innocuous names and
  can flag harmless ones; review the manifest / `--dry-run` plan first.
- Duplicate entry names in the source collapse in verification; such
  archives should be inspected with export-peek first.
- Encrypted entries are skipped, not decrypted.
