# December Coin-Op CPS release evidence

The ZIP contains the original authoritative database metadata, pinned in `provenance.json`. The reference map reuses previously verified byte-identical MRA hashes and verifies all new paths. All 156 selected CPS1/CPS Dash MRAs were fetched and checked; their original compressed XML is in `mra-evidence.json.zip`. No ROMs, keys or RBF payloads are stored here.

`provenance.json` records live/pinned database and release revisions plus original core records and independently checked SHA-256 values for all 32 downloaded cores. The previous derived CPS1/CPS1.5 database indexes and original JTCORES CPS Changer MRA document retirement and the excluded variant. They contain metadata only.

The single-authority Coin-Op mapping intentionally does not redirect the distinct JTCORES CPS Changer variant to a Coin-Op core. See the [migration report](../../../docs/cps-dash-migration.md).
