# local-pdf-kit

Browser-local PDF tools that never upload your files. Part of
[nightly-tool-forge](../../README.md) by Infinity Loop.

## Goal

Contracts, invoices and ID scans are exactly the PDFs you least want to
upload to a stranger's server just to compress them or hide a phone number.
This project builds the honest zero-dependency subset of PDF work that can
run entirely on your own device: first *see* what a file carries, then
clean or convert it locally, verifying the result.

## Status

- Step 1 — PDF structure feasibility: done (2027-01-02). A raw marker scan
  reliably finds document-info fields, XMP, embedded files, JavaScript,
  signatures and incremental updates in uncompressed dictionaries;
  compressed object streams are the known blind spot and are reported as
  such instead of pretending full coverage.
- Step 2 — metadata viewer: done (2027-01-02) as
  [pdf-peek](../../tools/pdf-peek/) (CLI + browser version on the
  [tools site](https://vyrixlin.github.io/nightly-tool-forge/)).
  Values are hidden by default so reports are safe to paste.
- Step 3 — images to PDF, locally in the browser: planned.
- Step 4 — merge PDFs if zero-dependency feasible: planned, feasibility
  first; will not ship a half-working merger.
- Step 5 — limits documentation and test samples: planned, grows with each
  step.

## Principles

- No uploads, no accounts, no external requests.
- Read-only first: inspection never modifies the file.
- Cleaning, when it lands, must re-verify its own output and warn that
  editing breaks existing digital signatures.
- Honest limits over feature lists: what cannot be parsed locally is
  reported, not hidden.

MIT License, see [../../LICENSE](../../LICENSE).
