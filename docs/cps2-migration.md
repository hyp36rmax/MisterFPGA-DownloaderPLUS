# CAPCOM CPS2 migration

## Verified source and scope

This inspection covers Coin-Op's December 4, 2026 Pacific CP System II release. PR #45 was merged before the feature branch was created. The baseline is `8cf2a21e7b4f74827be8cb31e997774f303dd907`.

- Official [database](https://raw.githubusercontent.com/Coin-OpCollection/Distribution-MiSTerFPGA/db/db.json.zip) revision: `9d342c88a867fe39d0c8a3984e97ca2292a9b3d0`.
- Original payload revision: [`bcfa1f50aaeb8daff64f94e572a1748bb285d795`](https://github.com/Coin-OpCollection/Distribution-MiSTerFPGA/tree/bcfa1f50aaeb8daff64f94e572a1748bb285d795).
- Previous JTCORES payload revision: `4ac3c7f8ada9ee447be4e356903e642a160332ac`.

All 834 Coin-Op source files and all 320 previous JTCORES CPS2 MRAs were downloaded transiently and checked against the original hashes and sizes. Original compressed MRA XML, verification metadata and exact coverage comparisons are retained in the [dated evidence fixture](../tests/fixtures/coinop-cps2-2026-12-04/). Executable cores, ROMs, BIOS and keys are not stored there.

The permanent `capcom-cps2` database ID, artifact URL and `_Arcade/_Arcade Systems/_CAPCOM CPS2/` destination are unchanged. It now uses the existing Coin-Op family selector. CPS1 and CPS1.5 remain on their approved December 2 snapshots; CPS3 remains with JTCORES. No builder, dependency or download mechanism was added.

## Dated inventory comparison

| Presentation | Before | After |
|---|---|---|
| CAPCOM CPS2 | 40 primaries, 280 alternatives, 1 core, 321 files | 40 primaries, 227 alternatives, 41 cores, 308 files |
| Dedicated Coin-Op | 114 primaries, 324 alternatives, 88 cores, 526 files | 154 primaries, 551 alternatives, 129 cores, 834 files |
| Arcade Systems Complete | 699 primaries, 1,371 alternatives, 145 cores, 2,270 expanded destinations | 699 primaries, 1,318 alternatives, 185 cores, 2,257 expanded destinations |

All 267 selected CPS2 MRAs identify `Capcom CP System II Hardware` in their original XML. Their 41 loader identities resolve to original December 4 RBFs at `_Arcade/cores/`. The extra core serves four CPS2 Mega Man / Rockman: The Power Battle alternatives, including sample versions; it does not create a 41st primary game. Original alternative folders and all filenames are retained.

The dedicated Coin-Op view adds exactly 308 paths and removes none. All 526 existing payload hashes and sizes remain unchanged. CPS2 retains its original Coin-Op hierarchy under `_Arcade/_Coin-Op Collection/`, without a `_CAPCOM CPS2` subfolder. All cores remain in the standard core directory.

## JTCORES coverage and exceptions

All 40 previous primary game selections have corresponding Coin-Op versions. Across all 320 JTCORES MRA records, 265 have a verified equivalent game version in Coin-Op. This classification uses XML set identities and referenced non-key ROM CRCs, not filenames or presumed gameplay compatibility. The referenced Coin-Op non-key CRCs are present in the matching JTCORES MRA. Loader layouts, core implementations and authorization differ and are preserved independently.

Progear needs an explicit alias: JTCORES `progear` identifies USA 010117, while Coin-Op `progear` identifies Europe 010117. Coin-Op's `progearu` is the USA counterpart; its original `pgau.03` / `pgau.04` CRCs (`343a783e` / `16208d79`) match JTCORES. The Europe program is different. Rental label wording also differs for `ssf2xjr1r` and `xmcotajr`, but their set identities and non-key CRCs match.

Coin-Op contributes two additional versions not represented in the compared JTCORES inventory: `dstlkb` (Brazil Darkstalkers) and the Europe `progear` program. Its USA Progear is a rename of an existing version, not an additional game.

The remaining 55 JTCORES variants are classified **JTCORES-only content in these compared inventories**: 45 decrypted/Phoenix modified editions, seven Tournament Battle variants, two publicity builds and one single-PCB variant. No unresolved XML/CRC mapping remains in the 265 equivalent records. None of the 55 absent variants is silently mapped to a different retail revision. They stay available through the original independent JTCORES subscription. This module is entirely Coin-Op and does not combine both authorities.

| JTCORES set | Original MRA title | Classification | Distinction |
|---|---|---|---|
| `1944d` | 1944: The Loop Master (USA 000620 Phoenix Edition) (bootleg) | JTCORES-only content | Decrypted/Phoenix modified edition |
| `19xxd` | 19XX: The War Against Destiny (USA 951207 Phoenix Edition) (bootleg) | JTCORES-only content | Decrypted/Phoenix modified edition |
| `avspd` | Alien vs. Predator (Europe 940520 Phoenix Edition) (bootleg) | JTCORES-only content | Decrypted/Phoenix modified edition |
| `armwar1d` | Armored Warriors (Europe 941011 Phoenix Edition) (bootleg) | JTCORES-only content | Decrypted/Phoenix modified edition |
| `batcird` | Battle Circuit (Europe 970319 Phoenix Edition) (bootleg) | JTCORES-only content | Decrypted/Phoenix modified edition |
| `csclub1d` | Capcom Sports Club (Europe 970722 Phoenix Edition) (bootleg) | JTCORES-only content | Decrypted/Phoenix modified edition |
| `cybotsjd` | Cyberbots: Fullmetal Madness (Japan 950424) (decrypted bootleg) | JTCORES-only content | Decrypted/Phoenix modified edition |
| `cybotsud` | Cyberbots: Fullmetal Madness (USA 950424 Phoenix Edition) (bootleg) | JTCORES-only content | Decrypted/Phoenix modified edition |
| `dstlku1d` | Darkstalkers: The Night Warriors (USA 940705 Phoenix Edition) (bootleg) | JTCORES-only content | Decrypted/Phoenix modified edition |
| `dimahoud` | Dimahoo (USA 000121 Phoenix Edition) (bootleg) | JTCORES-only content | Decrypted/Phoenix modified edition |
| `ddsomud` | Dungeons & Dragons: Shadow over Mystara (USA 960619 Phoenix Edition) (bootleg) | JTCORES-only content | Decrypted/Phoenix modified edition |
| `ddtodd` | Dungeons & Dragons: Tower of Doom (Europe 940412 Phoenix Edition) (bootleg) | JTCORES-only content | Decrypted/Phoenix modified edition |
| `ecofghtrd` | Eco Fighters (World 931203 Phoenix Edition) (bootleg) | JTCORES-only content | Decrypted/Phoenix modified edition |
| `gigawingjd` | Giga Wing (Japan 990223 Phoenix Edition) (bootleg) | JTCORES-only content | Decrypted/Phoenix modified edition |
| `gigawingd` | Giga Wing (USA 990222 Phoenix Edition) (bootleg) | JTCORES-only content | Decrypted/Phoenix modified edition |
| `hsf2d` | Hyper Street Fighter II: The Anniversary Edition (Asia 040202 Phoenix Edition) (bootleg) | JTCORES-only content | Decrypted/Phoenix modified edition |
| `chokop` | Janpai Puzzle Choukou (Japan 010820 Publicity) | JTCORES-only content | Publicity build |
| `mmatrixd` | Mars Matrix: Hyper Solid Shooting (USA 000412 Phoenix Edition) (bootleg) | JTCORES-only content | Decrypted/Phoenix modified edition |
| `mshvsfu1d` | Marvel Super Heroes Vs. Street Fighter (USA 970625 Phoenix Edition) (bootleg) | JTCORES-only content | Decrypted/Phoenix modified edition |
| `mshud` | Marvel Super Heroes (USA 951024 Phoenix Edition) (bootleg) | JTCORES-only content | Decrypted/Phoenix modified edition |
| `mvscjsing` | Marvel Vs. Capcom: Clash of Super Heroes (Japan 980123) (Single PCB) | JTCORES-only content | Single-PCB variant |
| `mvscud` | Marvel Vs. Capcom: Clash of Super Heroes (USA 980123 Phoenix Edition) (bootleg) | JTCORES-only content | Decrypted/Phoenix modified edition |
| `megamn2d` | Mega Man 2: The Power Fighters (USA 960708 Phoenix Edition) (bootleg) | JTCORES-only content | Decrypted/Phoenix modified edition |
| `nwarrud` | Night Warriors: Darkstalkers' Revenge (USA 950406 Phoenix Edition) (bootleg) | JTCORES-only content | Decrypted/Phoenix modified edition |
| `progearud` | Progear (USA 010117 Phoenix Edition) (bootleg) | JTCORES-only content | Decrypted/Phoenix modified edition |
| `progearjd` | Progear no Arashi (Japan 010117 Phoenix Edition) (bootleg) | JTCORES-only content | Decrypted/Phoenix modified edition |
| `progearjbl` | Progear no Arashi (Japan 010117) (decrypted bootleg) | JTCORES-only content | Decrypted/Phoenix modified edition |
| `pzloop2jp` | Puzz Loop 2 (Japan 010201 Publicity) | JTCORES-only content | Publicity build |
| `pzloop2jd` | Puzz Loop 2 (Japan 010226 Phoenix Edition) (bootleg) | JTCORES-only content | Decrypted/Phoenix modified edition |
| `ringdstd` | Ring of Destruction: Slammasters II (Europe 940902 Phoenix Edition) (bootleg) | JTCORES-only content | Decrypted/Phoenix modified edition |
| `sfz2ad` | Street Fighter Zero 2 (Asia 960227 Phoenix Edition) (bootleg) | JTCORES-only content | Decrypted/Phoenix modified edition |
| `sfz2jd` | Street Fighter Zero 2 (Japan 960227 Phoenix Edition) (bootleg) | JTCORES-only content | Decrypted/Phoenix modified edition |
| `sfa3ud` | Street Fighter Alpha 3 (USA 980904 Phoenix Edition) (bootleg) | JTCORES-only content | Decrypted/Phoenix modified edition |
| `sfz3jr2d` | Street Fighter Zero 3 (Japan 980629 Phoenix Edition) (bootleg) | JTCORES-only content | Decrypted/Phoenix modified edition |
| `sfad` | Street Fighter Alpha: Warriors' Dreams (Europe 950727 Phoenix Edition) (bootleg) | JTCORES-only content | Decrypted/Phoenix modified edition |
| `sfz2ald` | Street Fighter Zero 2 Alpha (Asia 960826 Phoenix Edition) (bootleg) | JTCORES-only content | Decrypted/Phoenix modified edition |
| `sgemfd` | Super Gem Fighter: Mini Mix (USA 970904 Phoenix Edition) (bootleg) | JTCORES-only content | Decrypted/Phoenix modified edition |
| `spf2td` | Super Puzzle Fighter II Turbo (USA 960620 Phoenix Edition) (bootleg) | JTCORES-only content | Decrypted/Phoenix modified edition |
| `spf2xjd` | Super Puzzle Fighter II X (Japan 960531 Phoenix Edition) (bootleg) | JTCORES-only content | Decrypted/Phoenix modified edition |
| `ssf2ud` | Super Street Fighter II: The New Challengers (USA 930911 Phoenix Edition) (bootleg) | JTCORES-only content | Decrypted/Phoenix modified edition |
| `ssf2tba` | Super Street Fighter II: The Tournament Battle (Asia 931005) | JTCORES-only content | Tournament Battle variant |
| `ssf2tbh` | Super Street Fighter II: The Tournament Battle (Hispanic 931005) | JTCORES-only content | Tournament Battle variant |
| `ssf2tbj1` | Super Street Fighter II: The Tournament Battle (Japan 930911) | JTCORES-only content | Tournament Battle variant |
| `ssf2tbj` | Super Street Fighter II: The Tournament Battle (Japan 931005) | JTCORES-only content | Tournament Battle variant |
| `ssf2tbu` | Super Street Fighter II: The Tournament Battle (USA 930911) | JTCORES-only content | Tournament Battle variant |
| `ssf2tbr1` | Super Street Fighter II: The Tournament Battle (World 930911) | JTCORES-only content | Tournament Battle variant |
| `ssf2tbd` | Super Street Fighter II: The Tournament Battle (World 931119 Phoenix Edition) (bootleg) | JTCORES-only content | Decrypted/Phoenix modified edition |
| `ssf2tb` | Super Street Fighter II: The Tournament Battle (World 931119) | JTCORES-only content | Tournament Battle variant |
| `ssf2tad` | Super Street Fighter II Turbo (Asia 940223 Phoenix Edition) (bootleg) | JTCORES-only content | Decrypted/Phoenix modified edition |
| `ssf2xjr1d` | Super Street Fighter II X: Grand Master Challenge (Japan 940223 Phoenix Edition) (bootleg) | JTCORES-only content | Decrypted/Phoenix modified edition |
| `vhunt2d` | Vampire Hunter 2: Darkstalkers Revenge (Japan 970913 Phoenix Edition) (bootleg) | JTCORES-only content | Decrypted/Phoenix modified edition |
| `vsav2d` | Vampire Savior 2: The Lord of Vampire (Japan 970913 Phoenix Edition) (bootleg) | JTCORES-only content | Decrypted/Phoenix modified edition |
| `vsavd` | Vampire Savior: The Lord of Vampire (Europe 970519 Phoenix Edition) (bootleg) | JTCORES-only content | Decrypted/Phoenix modified edition |
| `xmcotar1d` | X-Men: Children of the Atom (Europe 950105 Phoenix Edition) (bootleg) | JTCORES-only content | Decrypted/Phoenix modified edition |
| `xmvsfu1d` | X-Men Vs. Street Fighter (USA 961004 Phoenix Edition) (bootleg) | JTCORES-only content | Decrypted/Phoenix modified edition |

The [complete 320-row comparison](../tests/fixtures/coinop-cps2-2026-12-04/coverage-comparison.json) includes every primary and regional/revision alternative, its original path, any Coin-Op counterpart, classification and referenced CRC evidence. Different-version and unresolved-compatibility categories contain zero records requiring an automatic substitution. This is inventory correspondence, not hardware acceptance.

## Filters and authorization

The individual CPS2 database and dedicated Coin-Op database preserve the exact original default:

```ini
[MiSTer] !coinop-collection-beta !coinop-collection-alpha
```

All 40 CPS2 primaries, 227 alternatives and 41 cores are indexed but excluded by this default. The entire standalone index contains 154 primaries and 551 alternatives; with an empty global filter, 76 primaries and 188 alternatives are default-eligible. The refresh does not reclassify restricted records.

For users already authorized by Coin-Op, this supported section override permits the release classification while retaining the other upstream exclusion:

```ini
[hyp36rmax/MisterFPGA-DownloaderPLUS/capcom-cps2]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/capcom-cps2/capcom-cps2.json.zip
filter = !coinop-collection-alpha
```

The same filter may be set in the existing dedicated `coinop-collection` section. An explicit section filter replaces the database default. Omitting `[MiSTer]` avoids inheriting a global exclusion of this release; add any other restrictions you want to retain explicitly. This precedence is exercised using the original pinned Downloader implementation. See the [earlier filter verification](coinop-collection-december-refresh.md#filters-and-authorized-access).

Complete keeps its existing `[MiSTer]` default and user-controlled global filtering. With an empty global filter its CPS2 records are eligible; an explicit global exclusion still applies. Every original tag and MRA `coinopkey.zip` / `coinop.key` reference is preserved. DownloaderPLUS supplies no keys, authorization or protection bypass. A selected or downloaded record does not establish account/device authorization or successful gameplay.

## Ownership and upgrade

The three databases are generated through their existing builders and the existing Complete registry. All other Complete contributors retain their original inventories, payload metadata and effective URLs. Numeric tag IDs are reconciled by the existing merge; tag meanings remain equal.

The dedicated view now has newer immutable source URLs for 88 existing cores. Their hashes, sizes and independently verified SHA-256 payloads match the previous snapshot. CPS1, CPS1.5 and all 187 unrelated published files remain byte-identical. The existing narrowly scoped immutable Coin-Op core collision rule is unchanged. Different payloads, unrelated repositories, mutable references and mismatched source paths remain errors.

All 321 old DownloaderPLUS CPS2 file paths become obsolete under the same permanent database ID. Normal Downloader reconciliation removes obsolete tracked MRAs and `jtcps2.rbf` subject to deletion preferences and ownership protection. `allow_delete = 0` keeps obsolete files; the old-RBF-only preference retires the old core but can retain old MRAs. Files still tracked by an independent database remain protected. Independent JTCORES navigation, other Capcom modules and untracked user files are untouched. No recursive deletion, custom migration script, ROM/BIOS/key cleanup or save/configuration cleanup is added. Keep the independent JTCORES subscription enabled if you want its unique variants.

## STG review and source recommendations

| Game | Verified orientation | Existing master / collection state | Recommendation |
|---|---|---|---|
| 19XX: The War Against Destiny | TATE | Existing master and TATE/Complete match, JTCORES | Retain approved JTCORES source; Coin-Op is a licensed candidate |
| 1944: The Loop Master | YOKO | Absent from frozen master | Candidate for a separate approved master expansion |
| Giga Wing | YOKO | Absent from frozen master | Candidate for a separate approved master expansion |
| Mars Matrix | YOKO | Existing master and YOKO/Complete match, JTCORES | Retain approved JTCORES source; Coin-Op is a licensed candidate |
| Progear | YOKO | Existing master and YOKO/Complete match, JTCORES | Retain approved USA version and source; observe the set-name alias above |
| Dimahoo / Great Mahou Daisakusen | TATE | Existing master as Great Mahou Daisakusen, TATE/Complete match, JTCORES | Retain approved JTCORES source; Coin-Op is a licensed candidate |

Orientations come from original MRA XML and match the existing canonical classifications. No master rows, aliases, hardware mappings, orientations or collection payloads change. Default-excluded Coin-Op records do not qualify for automatic public/default-eligible source precedence. The retained JTCORES CPS2 adapter keeps collection approvals unchanged, following the existing CPS1.5 migration pattern.

TATE stays at 124 primaries / 391 alternatives; YOKO at 8 / 20; Complete at 132 / 411. Adding a hardware module does not expand collection authority or its frozen master.

## Validation and remaining gate

Focused tests verify all original MRA bytes, exact selection, XML hardware and loader identity, source defaults and authorization, every JTCORES comparison row, Progear CRC mapping, standard core paths, Complete contributor isolation, shared ownership, original Downloader retirement, fail-closed source checks and deterministic generation of all three outputs. The full regression suite and eleven repository audits are required before delivery. Current counts and source authority are also checked by the existing documentation validators.

NEEDS VALIDATION: physical MiSTer installation, account/device authorization, licensed core loading, all regional/sample alternatives, correct ROM-set selection after the Progear rename, coexistence with independent subscriptions and safe upgrade under the user's deletion settings. Software inventory tests do not claim gameplay compatibility, hardware acceptance or production approval.
