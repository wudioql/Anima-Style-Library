# Raw archive

This directory contains upstream snapshots and historical captures kept for
provenance and reproducible diagnostics. It is **not** the current library
authority: use `artists.json` for the current core and deferred data.

- `data/`: ThetaCursed, Mooshie, Animadex, Joedeng, and diagnostic snapshots.
- `history/`: historical raw captures/backups retained for traceability.
- `MANIFEST.json`: byte counts and SHA-256 hashes. Every `path` is relative to
  this directory; the manifest itself and this README are not listed.

Do not silently merge counts from different sources or treat an index
`post_count`/`postCount` as a verified actual training-sample count. Rights and
removal requests remain governed by `DATA-NOTICE.md`.
