# Coin-Op CPS1 and CPS Dash migration

> Current status: CPS2 now uses Coin-Op Collection; CPS3 remains with JTCORES. See the [CPS2 migration report](cps2-migration.md). The original findings below are retained as historical evidence.

## Verified source

Inspected December 3, 2026. Official database branch revision: `c6f7befde98ef18ce3b6a465b42c793260830964`. The database points to release revision `e10bc9a87b818bcc36424287827dd79f3c008808`. The branch-pinned and live database ZIPs were byte-identical during inspection.

Source: [Coin-Op Collection](https://github.com/Coin-OpCollection/Distribution-MiSTerFPGA/tree/e10bc9a87b818bcc36424287827dd79f3c008808). Database ZIP SHA-256: `c86bcde51007e060fa75845870ff5843b9a9c4db759b148fd8c0f2d62b45c49f`.

All 156 selected MRA payloads and 32 core payloads were fetched from their original URLs and checked against upstream hashes and sizes. MRAs retain `Capcom CP System Hardware` metadata. Explicit reviewed identities keep CPS Dash separate from CPS1 despite the common platform label. No MRA bytes, ROM definitions, source tags or core binaries are rewritten.

| Module | Before: primary / alternatives / cores | After | Destination |
|---|---:|---:|---|
| capcom-cps1 | 27 / 111 / 27 | 27 / 111 / 27 | `_Arcade/_Arcade Systems/_CAPCOM CPS1/` |
| capcom-cps15 | 6 / 13 / 1 | 5 / 13 / 5 | `_Arcade/_Arcade Systems/_CAPCOM CPS1.5/` |

Both permanent database IDs and URLs remain unchanged. CPS1.5 now uses the existing Coin-Op family selector and Complete aggregation, with original core records under `_Arcade/cores/`. No new builder or downloader mechanism is added.

## CPS Dash selection

| Identity | Classification | Primary game |
|---|---|---|
| dino_mister | arcadedinomister | Cadillacs and Dinosaurs |
| mbombrd_mister | arcadembombrdmister | Muscle Bomber Duo |
| slammast_mister | arcadeslammastmister | Saturday Night Slam Masters |
| punisher_mister | arcadepunishermister | The Punisher |
| wof_mister | arcadewofmister | Warriors of Fate |

All 13 original alternatives and their five game subfolders are retained. CPS1 keeps its separate 27-identity mapping. Every selected MRA has exactly its matching current game-specific December 2 core.

## Filters and authorization

Both individual modules preserve the source default filter and full tag dictionary exactly. At this snapshot that default excludes all 27 CPS1 primaries and 111 alternatives, plus all 5 CPS Dash primaries and 13 alternatives and their required cores. The functional upstream release tags remain intact; they are not relabeled as unrestricted public content.

Complete retains its established `[MiSTer]` default and original tag meanings under reconciled numeric IDs. Users' Update_All/Downloader filters still determine record eligibility. With the existing Complete default these records are selected, but playable games still require Coin-Op's original account/device authorization and user-supplied game files. No key is created, redistributed or bypassed.

All 156 MRAs retain the original `rom index="37"`, `coinopkey.zip` and `coinop.key` dependency. Upstream default exclusion and access authorization are separate checks; changing a supported filter does not grant authorization. No automatic gameplay acceptance is claimed.

## CPS Changer disposition

The previous JTCORES artifact includes `Tenchi wo Kurau II Sekiheki no Tatakai (CPS Changer, Japan 921031).mra`, set `wofch`, requiring `jtcps15`. Its filename, payload and core reference were inspected and are retained as test evidence. It is a distinct CPS Changer release, not the Coin-Op arcade Japan alternative.

There is no matching Coin-Op CPS Changer MRA in the current database. Keeping it in this pure Coin-Op family would require a separate JTCORES source and core, contrary to the existing single-authority family contract. It is therefore explicitly excluded. The normal approved JTCORES subscription remains the distribution for this variant at its original `_Arcade/` location. Its files are not mapped onto Coin-Op cores. No unrelated JTCORES or user installation is removed.

## Tracked-file retirement

The existing derived database IDs retain their Downloader ownership stores. Old JTCORES MRAs and `jtcps15.rbf` absent from the new index become normal retirement candidates. CPS1 similarly retires superseded dated cores. Complete reconciles through its own unchanged ID.

The existing pinned Downloader retirement tests execute original candidate and removal logic. Other active, skipped or dormant database claims protect shared paths. Untracked user files, ROMs, BIOS, saves, NVRAM, DIP settings and nonempty directories are protected. Deletion-disabled installations retain old files; review those obsolete files manually. Normal retirement is not a local hash-based promise to retain edited tracked files. No recursive deletion or custom cleanup is added.

## Complete and scope

Complete changes from 700 to 699 primary MRAs, retains 1,371 alternatives, changes from 141 to 145 RBFs and from 2,267 to 2,270 file destinations. The one-primary reduction is the explicitly excluded CPS Changer variant. The two CPS contributors are the only changed module artifacts. Other source records retain their metadata, effective URLs and semantic tag meanings after standard dictionary reconciliation.

STG source eligibility and all three collection artifacts remain unchanged. The five CPS Dash families introduce no verified STG master match. Hardware migration does not grant new STG source authority: the prior JTCORES collection scope is retained declaratively in `data/stg-legacy-cps-sources.json`, using the existing source adapter. Independently verified existing CPS1 MRA bytes remain unchanged. G-NET, Pinedra, SEGA NAOMI and other Managed distributions are unchanged.

Offline Coin-Op coverage now verifies every published module against its own authoritative snapshot cohort. This allows this scoped update without rewriting unrelated modules' source pins or dictionaries. All previous exact dictionary, file metadata, effective URL and unknown-classification checks still run for each cohort. Explicit live/input-database audits retain their full single-snapshot comparison.

## Core source records

All filenames below are under `_Arcade/cores/`; every payload is downloaded directly from Coin-Op's release revision above. MD5 and size are original Downloader fields. Additional SHA-256 verification is recorded in the test provenance. Ownership is shared normally with independent databases advertising the same source identity.

| Core filename | MD5 | Bytes |
|---|---|---:|
| `1941_mister_20261202.rbf` | `63d392c7ca20d869c0ceb120c023bd3f` | 4011732 |
| `3wonders_mister_20261202.rbf` | `5e4c65252d6bce301d55caef902828fa` | 4034632 |
| `captcomm_mister_20261202.rbf` | `1364b9252088433df49a5b2589054c49` | 4024084 |
| `cawing_mister_20261202.rbf` | `5cf8c2c9aa841e14ff371cbb35d6ecae` | 4025752 |
| `cworld2j_mister_20261202.rbf` | `6621c4dfd3e41aaefa1d3f25157319fe` | 4014360 |
| `dino_mister_20261202.rbf` | `9000190780bb7d67813e780238fc0122` | 4046464 |
| `dynwar_mister_20261202.rbf` | `fc5b54d45807e621d161a12a968d46e1` | 4016836 |
| `ffight_mister_20261202.rbf` | `f7d75c2c00e59434e798c0ef0b4f71d3` | 3983760 |
| `forgottn_mister_20261202.rbf` | `040aa17d0b62cfa0189e23c2c09c9072` | 3978616 |
| `ghouls_mister_20261202.rbf` | `df30e43a59761aecf6281668248fbb5e` | 4021260 |
| `knights_mister_20261202.rbf` | `03276971187d5cbb1e51df4dd915cd3e` | 4012208 |
| `kod_mister_20261202.rbf` | `9a2cfe106d2048c17d4579f70ab695c1` | 4011068 |
| `mbombrd_mister_20261202.rbf` | `fb6b5d2f4cecb811b118c31c86c6efe7` | 4073712 |
| `megaman_mister_20261202.rbf` | `10974f9535d08cf48d24cf08122a8bdb` | 4003592 |
| `mercs_mister_20261202.rbf` | `c299bd6e3162a48eebe3a3072fa54c75` | 3997560 |
| `msword_mister_20261202.rbf` | `6ce568f7312fc39c6afe4e4f36e90215` | 4021400 |
| `mtwins_mister_20261202.rbf` | `7afdeabf425f6acba556407fc8f53e15` | 3998316 |
| `nemo_mister_20261202.rbf` | `bbce914ab0185bf6a9c5e3b083c28104` | 4014920 |
| `pang3_mister_20261202.rbf` | `49d7cde6b0d0ea1863816c9fcd45c4dc` | 4015056 |
| `pnickj_mister_20261202.rbf` | `3758fadfaa6d058c8610cf974d943317` | 4022532 |
| `punisher_mister_20261202.rbf` | `cad79cb2ba844eee57a8e41974448e09` | 4055996 |
| `qad_mister_20261202.rbf` | `b8e00044e48d950f0b9a380b23aec24c` | 4002956 |
| `qtono2j_mister_20261202.rbf` | `496a74f7621861ffbd07a8f34f62276c` | 4017884 |
| `sf2_mister_20261202.rbf` | `f13c39aee99a681a9a81ba3b627d5d9d` | 4029548 |
| `sf2ce_mister_20261202.rbf` | `b4f1463d77c9581b5b735c9fe35d1dae` | 4015508 |
| `sf2hf_mister_20261202.rbf` | `d8d42f4e11f39b20b648a04d529dc8cf` | 4043084 |
| `slammast_mister_20261202.rbf` | `4d751d62906a23233ee2cb8546aa920c` | 4045852 |
| `strider_mister_20261202.rbf` | `d74f360220d9dceb4e4965705078b0ee` | 4012360 |
| `unsquad_mister_20261202.rbf` | `1077e426ce904d09a36806d024e59319` | 3992544 |
| `varth_mister_20261202.rbf` | `7793ed426706a3a706825de4f142d56c` | 3990148 |
| `willow_mister_20261202.rbf` | `7fbf44fafce9aa3491ed3297fcdc881b` | 3989816 |
| `wof_mister_20261202.rbf` | `3cddc7168280b37ac7c7797f174a2cc7` | 4049048 |

## Validation and remaining hardware work

The focused tests cover source identity, exact inventories, hierarchy and payload metadata, authorization references, filters, current core pairing, Complete integration, historical retirement and user/other-owner protection, deterministic rebuilds and unrelated-file isolation. Full regression and all eleven audits are required before delivery.

Physical MiSTer Update_All installation/upgrade, authorized game loading, controls, audio/video, saves and account/device authorization remain NEEDS VALIDATION. Software verification does not establish gameplay compatibility or production acceptance.
