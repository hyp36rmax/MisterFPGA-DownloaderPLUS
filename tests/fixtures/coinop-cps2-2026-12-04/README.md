# December 4 CPS2 migration evidence

The authoritative Coin-Op database, original compressed XML for all 705 MRAs, exact old JTCORES CPS2 XML and three prior published database indexes are pinned here. They contain metadata and MRA descriptions only, with no RBF, ROM, BIOS or key payloads.

`provenance.json` pins the database/release revisions and source-index hashes. `verified-payloads.json` records transient hash/size/SHA-256 verification for all 834 Coin-Op source files and 320 previous JTCORES MRAs. `coverage-comparison.json` accounts for every previous MRA using original XML identities and referenced non-key CRCs, including the explicit Progear USA alias. XML remains original compressed byte evidence rather than a rewritten description.

`protected-files.json` records baseline SHA-256 fingerprints of the 187 unrelated distribution files. They are review evidence; repeat-build tests snapshot current unrelated outputs so legitimate later independent updates are not frozen by this report. Required classification names and authorization references remain intact as functional upstream metadata.

See the [migration report](../../../docs/cps2-migration.md). Physical MiSTer UAT remains outstanding.
