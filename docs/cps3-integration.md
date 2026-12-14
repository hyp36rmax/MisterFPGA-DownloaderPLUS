# Coin-Op CPS3 integration

Coin-Op Collection is the source authority for the existing `capcom-cps3` module. Its ID, `capcom-cps3.json.zip` artifact and `_Arcade/_Arcade Systems/_CAPCOM CPS3/` folder stay the same. There is no second CPS3 module or folder.

## Verified upstream release

- Database revision: `951f27a2e5dc1970cdd9a81261727dcebbd60f2c`.
- Release tree: `ad50bd3122cab711df13e7adab7c923e71cd18c8`.
- Database ZIP SHA-256: `e2808ce5689e4be4e0a42127807bf35163b047eb89778350f5abeacddfd97e26`.
- Source: [official database](https://raw.githubusercontent.com/Coin-OpCollection/Distribution-MiSTerFPGA/951f27a2e5dc1970cdd9a81261727dcebbd60f2c/db.json.zip).
- Release announcement: [Coin-Op CPS3](https://www.patreon.com/atrac17/posts/coin-op-present-178070412).

The actual database contains 6 primary MRAs and 78 alternatives, 84 total. All MRA payloads were fetched from the pinned upstream paths and verified against their original MD5 hashes and sizes. The six required core payloads were also verified; SHA-256 proofs are recorded in `tests/fixtures/coinop-cps3-2026-12-13/provenance.json`. No core binaries or private keys are stored in the repository.

The games are Red Earth / Warzard, Street Fighter III: New Generation, Street Fighter III 2nd Impact: Giant Attack, Street Fighter III 3rd Strike: Fight for the Future, JoJo's Venture and JoJo's Bizarre Adventure. Regional and revision alternatives retain their original names and recursive paths beneath six game folders in `_alternatives/`.

## Three navigation views

| View | Destination | Owner |
|---|---|---|
| Individual CPS3 and Complete | `_Arcade/_Arcade Systems/_CAPCOM CPS3/` | DownloaderPLUS |
| Dedicated Coin-Op Collection | `_Arcade/_Coin-Op Collection/` | DownloaderPLUS |
| Regular Arcade | `_Arcade/` | Official Coin-Op subscription in Update All |

Keep the official Coin-Op subscription enabled for the regular Arcade copy. DownloaderPLUS does not replace or disable it. Both derived views preserve the same original MRA bytes and effective download URLs. Every subscription uses the original core destinations under `_Arcade/cores/`; none installs a navigation-folder core copy. Shared core records retain identical hashes, sizes and source identities and use normal Downloader ownership protection.

## Filters and entitlement

This is an upstream beta release. The individual CPS3 database and dedicated Coin-Op database preserve the original filter configuration and tags exactly. Their original default excludes this release; use the normal supported upstream configuration and your existing registration and account/device key. Complete retains its existing user-controlled `[MiSTer]` default. A downloaded record does not grant authorization. No keys, license bypasses or modified cores are provided.

The upstream optional `games/mame/sfiii3_hc.zip` extension record remains at its unchanged external-storage path in the full Coin-Op view, with its original `path = pext` metadata, URL, hash and size. It is not copied into the Arcade Systems selector or Complete. The policy recognizes that exact upstream storage record and rejects other new file storage flags. DownloaderPLUS preserves this original upstream metadata and does not bundle the extension payload.

## Original required cores

| Filename under `_Arcade/cores/` | Bytes | Upstream MD5 |
|---|---:|---|
| `jojo_mister_20261213.rbf` | 4443700 | `927b16445365cab846d9cc274c6dc866` |
| `jojoba_mister_20261213.rbf` | 4431120 | `cdcd6f4768f84f7bbf91de704f889883` |
| `redearth_mister_20261213.rbf` | 4438336 | `bbb61f9e7a9a69af28db4112e0c6c032` |
| `sfiii2_mister_20261213.rbf` | 4409972 | `99b4d738d087680450a334bb40e4fef8` |
| `sfiii3_mister_20261213.rbf` | 4502568 | `f032182b9ee922c1fbb618663db3ceff` |
| `sfiii_mister_20261213.rbf` | 4437224 | `14f031e81f44e2f840dcc32abeb8aa16` |

All core and MRA URLs point to the authoritative release tree. `arcadejojobamister`, `arcadejojomister`, `arcaderedearthmister`, `arcadesfiiimister`, `arcadesfiii2mister` and `arcadesfiii3mister` are the verified selection classifications. The loader references are the matching `*_mister` identities, not the previous `jtcps3` implementation.

## Inventory change

| Collection | Before | After |
|---|---|---|
| Coin-Op primary MRAs | 154 | 160 |
| Coin-Op alternative MRAs | 551 | 629 |
| Coin-Op core records | 129 | 135 |
| Coin-Op total files | 834 | 925 |
| CPS3 primary MRAs | 6 | 6 |
| CPS3 alternative MRAs | 11 | 78 |
| CPS3 core records | 1 | 6 |
| Complete primary MRAs | 704 | 704 |
| Complete alternative MRAs | 1325 | 1392 |
| Complete core records | 186 | 191 |
| Complete total files | 2277 | 2349 |

The CPS3-only comparison preserves every other Complete contributor. This implementation batch also adds the requested unified SEGA NAOMI subscription and refreshes its two official native game releases. That separate change adds two approved runtime files, making the combined Complete total 2351. STG, G-NET, CPS1, CPS1.5 and CPS2 artifacts remain unchanged.

## Existing installations

The stable database ID lets normal Downloader reconciliation retire the 17 obsolete DownloaderPLUS-owned JTCORES MRAs and its obsolete `jtcps3.rbf` claim. DownloaderPLUS adds no deletion script, recursive cleanup or folder migration. Deletion follows the user's existing preferences and cross-database ownership; a file still owned by an independent JTCORES subscription remains protected. Untracked files, ROMs, BIOS, keys, saves and configurations are preserved. Nonempty folders are not removed.

When deletion is disabled, obsolete tracked files can remain alongside the current records. Inspect their ownership and contents before any manual cleanup. Do not delete the whole CPS3 folder. Independent JTCORES subscriptions remain user-controlled.

## Verification and hardware UAT

Regression checks cover exact inventory and hardware/core associations, the three view destinations, source payload and metadata parity, unchanged filters, standard core paths, cross-subscription compatibility, safe obsolete-record retirement, complete aggregation, source-schema rejection and deterministic repeat builds. Existing historical JTCORES and migration tests replay their saved original policies; current Coin-Op behavior has separate coverage.

MiSTer hardware UAT remains outstanding: enable the proper upstream access configuration, run Update All, verify the three navigation views and six current core associations, launch all six games, check regional alternatives and persistent settings, and confirm valid registration/key activation. Gameplay compatibility and hardware acceptance are not claimed. This change is prepared as a draft PR and is not approved for production publication.
