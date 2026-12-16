# Hyper Duel STG curation correction

Hyper Duel joins Arcade STG YOKO and STG Complete through the existing official MiSTer Distribution source. TECHNOSOFT already installs this hardware; no module, core ownership or subscription identity changes.

| Collection | Primary MRAs before | After | Alternatives before | After |
|---|---:|---:|---:|---:|
| STG YOKO | 8 | 9 | 20 | 21 |
| STG Complete | 132 | 133 | 411 | 412 |
| STG TATE | 124 | 124 | 391 | 391 |

The primary remains `Hyper Duel.mra`. Its verified alternative remains `_alternatives/_Hyper Duel/Hyper Duel (Set 2).mra`. Original hashes, sizes, tags, URLs, archive member paths and hierarchy are preserved. No Magical Error wo Sagase record enters STG, even though it uses the same FPGA core.

## Master and historical preservation

The approved [expansion receipt](../data/stg-master-expansions/hyper-duel-yoko.json) appends one YOKO row to the unchanged 225-row canonical prefix. The current master has 226 rows: 205 TATE and 21 YOKO, representing 225 canonical designs.

Developer: Technosoft. Year: 1993. Original board: TEC442-A. Publisher: Taito. [MAME's driver](https://github.com/mamedev/mame/blob/master/src/mame/metro/hyprduel.cpp) documents the Technosoft board and registers both Hyper Duel sets with ROT0. The [Museum of the Game](https://www.arcade-museum.com/Videogame/hyper-duel) identifies a horizontal shooter. [Release history](https://en.wikipedia.org/wiki/Hyper_Duel) identifies Taito as the original arcade publisher.

TATE retains its exact previous database, manifest, matches and coverage bytes. Its existing master fingerprint is retained through an orientation-scoped view of the approved historical prefix. The guard verifies that prefix and the appended YOKO row before preserving the TATE snapshot. It does not accept unrelated historical row edits.

## Upstream verification

The live official database was inspected at payload revision `b83cdd81be15117fb6d9be0f4f3e0db9fd47b83f`, ZIP SHA-256 `c583861f12f7ced45cd4f3e34fed3375ada68a7f6a4f4fbf6f0f303a319ba278`.

| Original MRA | Set name | Core reference | MD5 | Size |
|---|---|---|---|---:|
| Hyper Duel.mra | hyprduel | hyprduel | 4126e85fd8546d465ccef53530f5b66a | 3905 |
| Hyper Duel (Set 2).mra | hyprduel2 | hyprduel | a8aaa9d349aee5f8d3206bd3d3d8cdf7 | 3986 |

The original `_Arcade/cores/Hyprduel_20261004.rbf` is 4,335,316 bytes, MD5 `69b75bf9feadc529cd886ee28bf67935`, SHA-256 `e9c954b0d39ed5dbc40aeebc698e2a5b349ac5761511840c3c463c3229f77fc0`. Both MRA payloads and the RBF were downloaded and verified.

These payloads match the existing pinned authoritative STG inventory. The collection reuses that snapshot and its original URLs; only the two newly selected MRA byte proofs are hydrated. No other source database is refreshed.

STG remains navigation-only and installs no RBF. Keep the existing official/TECHNOSOFT core installation. User ROMs, saves, settings and untracked files remain untouched. CAVE 68000 and Ikaruga remain deferred.

## Validation

Focused tests check the exact two-record addition in each collection, unchanged original row values, metadata and source parity, exclusion of Magical Error, unchanged TATE/TECHNOSOFT/FGC and other published artifacts, and deterministic offline repeats. The normal repository regression suite and audits cover the existing distribution behavior.

Physical MiSTer launching and gameplay remain separate from automated source and database verification. No hardware compatibility claim is made by this curation correction.
