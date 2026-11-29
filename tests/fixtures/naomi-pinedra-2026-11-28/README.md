# Native integration evidence

The retained `db_entity.py.source` and `jobs__process_zip_index_worker.py.source` excerpts are exercised by current compatibility tests and verified against `downloader.json` fingerprints. The other four original source copies were unused and removed in PND-R02; their upstream revision remains pinned in the source/lifecycle report.

`registry-before.json` is an active scoped-registry regression baseline. `protected-files.json` is historical provenance from the initial PR #35 inspection, not a current fixed-inventory assertion. Live isolation tests compare protected files around builds so unrelated approved upstream updates remain possible.
