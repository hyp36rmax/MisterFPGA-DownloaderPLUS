# Namco System 23 family integration

Source authority: XelaNotPu's original public Downloader database. This adds two Managed modules using the existing database selector and Complete merger. Original MRAs, core binaries, source URLs, hashes, tags, video alternatives and filenames are unchanged. No new source builder, runtime or STG/FGC source authority is introduced.

| Module | Primary MRAs | Alternatives | Cores |
|---|---:|---:|---:|
| `namco-system23` | 4 | 32 | 1 |
| `namco-super-system23` | 3 | 24 | 2 |

System 23 includes Time Crisis II, Panic Park, Downhill Bikers and Motocross Go!. Super System 23 includes 500 GP, Angler King and Crisis Zone, retaining both XNSUPER23S and XNSUPER23 implementations in one requested system folder. Alternative hierarchy includes original regional and 240p/480i entries.

Database ZIP SHA-256: `e1cc6aa1774d2a1d1896c2b507375cad61ee6d7dd0b9d0e6d9a28f7d78aa7bf4`. The pinned upstream base URL is `https://raw.githubusercontent.com/XelaNotPu/XelaNotPu_MiSTer_DB/37c0b0582fd92127fd08e20cd6e7d6c14450d822/`.

## NAMCO SYSTEM 23

Destination: `_Arcade/_Arcade Systems/_NAMCO SYSTEM 23/`. Selection terms: `arcadearcadexnsystem23`, `arcadearcadexnsystem2320261107`.

- `_Arcade/cores/Arcade-XNSYSTEM23_20261107.rbf`: 4605388 bytes; SHA-256 `128c9a1d87b5833247f7ee1ca6f1ea85e7a4f118767faf23f987cf878b6a5db2`.

## NAMCO SUPER SYSTEM 23

Destination: `_Arcade/_Arcade Systems/_NAMCO SUPER SYSTEM 23/`. Selection terms: `arcadearcadexnsuper23`, `arcadearcadexnsuper2320261107`, `arcadearcadexnsuper23s`, `arcadearcadexnsuper23s20261107`.

- `_Arcade/cores/Arcade-XNSUPER23_20261107.rbf`: 4674996 bytes; SHA-256 `9665b9adcfc26960ebfe7a8b733c03e8a84ac64c2e94c0aa4ec34e39869863b0`.
- `_Arcade/cores/Arcade-XNSUPER23S_20261107.rbf`: 4594572 bytes; SHA-256 `89b213639288e2bd3a76b0f9df7421ad8dc0cd1bb361e102eae32d4372bb1055`.

All 63 MRA payloads and three RBF payloads matched upstream MD5 and size. MRA platform, game/set identity and exact dated core association were inspected; no selected MRA contained a large inline literal block. The original database MIT notice is retained with each module. Game ROMs, BIOS, keys and media remain user-supplied.

Complete receives exactly 63 MRA destinations and three core destinations. All prior file records remain unchanged. CV1000 consolidation changes only private storage/provenance metadata; its 16 primary MRAs, 14 alternatives and public database are unchanged, as is the SKNS public database.

Physical MiSTer UAT remains outstanding: game launching, matching user media, light guns/pedals, handlebars/lean/fishing controls, video alternatives, audio, saves and Update All upgrades. These are experimental upstream releases; static source verification is not gameplay acceptance.
