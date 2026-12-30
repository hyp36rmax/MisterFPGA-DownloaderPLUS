# CV1000 and SKNS experimental distributions

Both experimental subscriptions are enabled individually and in Arcade Systems Complete. The maintainer approved distribution subject to preserving upstream licenses, notices and corresponding-source obligations. Required assets and compliance material are publicly available without credentials at the [experimental asset release](https://github.com/hyp36rmax/MisterFPGA-DownloaderPLUS/releases/tag/arcade-assets-20261222-cv1000-skns).

| Module | Classification | Core source | MRA inventory | Destination |
|---|---|---|---|---|
| `cave-cv1000` | Managed / Hybrid, experimental | ika-musume directly, approved exception to Main-only core sourcing | 16 primary, 14 alternative | `_Arcade/_Arcade Systems/_CAVE CV1000/` |
| `kaneko-super-nova-system` | Reserve / Assets | Reviewed Assets delivery | 15 primary, 25 alternative | `_Arcade/_Arcade Systems/_KANEKO SUPER NOVA SYSTEM/` |

Both subscription identities are `hyp36rmax/MisterFPGA-DownloaderPLUS/<module>`. They use the normal `dist/<module>/<module>.json.zip` convention and the existing Complete registry/merger. No new installer is involved. STG, FGC, G-NET and other systems stay unchanged.

## CV1000

Approved CV1000 files are consolidated in the private Assets repository at `arcade-systems/cave-cv1000/mra/`, with 14 alternatives under `mra/_alternatives/` and the unchanged review manifest at `mra/source.json`. All 30 MRA payloads are byte-identical to the approved staging files. The original staging branch and approval history are retained. Private storage layout and the immutable review pin changed; public asset URLs, installed destinations and both generated asset databases did not.

Core development is by [ika-musume / Raki](https://github.com/ika-musume/ikacore_CV1k). The reviewed revision is `7f80d03bfa9cb34461570962ce787d377a6ac5d3`. The original `ikacore_CV1k_20261024.rbf` is 4,064,604 bytes, SHA-256 `0347445111b6dead3b70b4ca52f07fc8df7eaea7fdbc6b41ad933576ec2ee48e`. Its download stays on the pinned upstream URL and its destination is `_Arcade/cores/ikacore_CV1k_20261024.rbf`. No CV1000 RBF is staged or mirrored in Assets.

The supplied `CAVE_CV1000 HYP36R BUILD MRA 20260924.zip` contains 30 MRAs and no other payloads. Archive SHA-256: `74f796829c0ae9b6cb32c8d128e5ad4e799859d3998eed3052a3ddcc4557dde3`. All XML/core references, ROM CRC definitions, program mirroring, padding and loading layouts passed static inspection. Four files exactly match upstream MRA bytes despite different filenames. The other 26 are supplemental configurations. Main has no CV1000 inventory at the inspected database SHA-256 `4346286d885e19ad7b9fd00cacc4e5c54d7397ce5f423e64c551dd4a3c84e0b9`; current Main suppression count is zero.

The maintainer reports testing the supplied MRAs with the core and approved all 30 as experimental. That approval does not claim completed formal MiSTer or Update All acceptance. Upstream currently lists Ibara, Mushihimesama, DoDonPachi Dai-Fukkatsu Black Label and Pink Sweets as released; other games remain WIP. SDRAM is required. Upstream documents HDMI-only screen rotation and timing work still in progress.

**Medal Mahjong Moukari Bancho:** the supplied MRA has a standard button layout. The original hardware uses a touchscreen, hopper and different service/coin wiring. Those controls remain unverified. Do not describe this entry as fully playable or control-complete.

Only the alternative container changes from `_alternative/` to `_alternatives/`. Every MRA filename, byte, ROM reference and game subdirectory is preserved. The private manifest records both original and destination paths. No ROMs, BIOS or keys are included.

Static references: [MAME CV1000 definitions](https://github.com/mamedev/mame/blob/e26608f19f9c8bf268453f40ec58982c82cb5cdc/src/mame/cave/cv1k.cpp), [MiSTer MRA loading](https://github.com/MiSTer-devel/Main_MiSTer/blob/9c74457a8073e1d975ae9eb933386759288e49b3/support/arcade/mra_loader.cpp), [CRC-first ZIP lookup](https://github.com/MiSTer-devel/Main_MiSTer/blob/9c74457a8073e1d975ae9eb933386759288e49b3/file_io.cpp). ROM definitions were inspected; game data was not downloaded. The older Ibara MRA's `u4` filename differs from MAME's `ibarao_u4`, but the CRC matches and MiSTer searches by CRC first. No source edit is needed.

## SKNS

Original implementation: [srg320/Arcade-SKNS_MiSTer](https://github.com/srg320/Arcade-SKNS_MiSTer), revision `001965f12893b564b7ee073e2bfc4306603c15c4`. The private staging branch preserves all 41 payloads from `392e7d10949c749cdf403c406f0412af6f73c113`, verified against the same current upstream tree. Only the redundant `mra/` directory is removed. MRA and RBF files are marked binary for Git storage so checkout line-ending settings cannot alter their bytes.

`Arcade-SKNS_20260918.rbf` is 3,980,196 bytes, SHA-256 `6cf3f54684177ba04ea8ccfb4aaf0287645fdc3d5d66b9cbe1916cb8677fd4dd`. Upstream requires installation as `_Arcade/cores/Arcade-SKNS.rbf`; its bytes stay unchanged. SKNS stays Reserve / Assets and is not promoted to Managed.

Requires a single SDRAM module of at least 64 MB. Gals Panic 4 has inaccurate sprites and its demo can freeze. Saru-Kani-Hamu-Zou and VS Block Breaker have inaccurate sprites. These upstream limitations remain in effect. Formal hardware acceptance is outstanding.

## Review and delivery gates

`data/asset-module-review.json` records the proposed configurations and per-file provenance, not raw MRA or RBF payloads. The original files remain in the private Assets repository. Source SHA-256, MD5, Git blob identity, upstream revision, original path, compatibility and classification are recorded. Maintainer approvals are recorded at CV1000 commit `853279f0c828da776f4a7958fae1bd42becdd292` and SKNS commit `dcfd99418dc599ed131ffde594041c30a6f4f471`. They authorize experimental distribution while preserving third-party obligations.

`tools/common/asset_sources.py` extends the existing build and assembly path. Pending review blocks generation before a database or payload is written, including custom-output and offline builds. There is no override for unreviewed publication. After recorded authorization, every public asset URL must use a reviewed DownloaderPLUS release endpoint and its actual downloaded bytes must match the manifest. SKNS RBF delivery also requires recorded component notices and corresponding-source review. CV1000's GPL-2.0 and SH3 BSD-2-Clause notices remain applicable; SKNS top-level RTL grants GPL-2.0-or-later. Preserve component and MRA notices.

Main-first resolution compares destination, full-file SHA-256 and a complete runtime XML signature. It retains setname, core, ROM definitions/order, patches, controls, switches and unknown configuration elements. Different regions, revisions and configurations remain separate; ambiguous supplemental duplicates or invalid identities stop generation. Every suppressed supplement gets a reason. Display names or ZIP names alone never establish equivalence.

Current approved Main inventory for these systems is empty. If matching Main paths/tags appear, production generation holds for an authoritative selection/tag audit instead of ignoring them. The shared duplicate resolver is tested independently; accepting a new Main view and graduating either system require a reviewed selection mapping and full functional equivalence. Counts alone cannot graduate a system or delete Assets files.

Private staging remains private. Production builds replay the approved public manifests and verify public bytes directly; neither scheduled builds nor MiSTer users need private repository access. Optional private review uses a separately scoped read-only connection. No private credentials or private download URLs enter user databases. Missing authorization, inaccessible downloads or changed bytes stop publication.

## Installation and publication

Use the individual configuration sections in the main README or Arcade Systems Complete. No additional user credentials or source configuration are needed. All 71 original payloads were anonymously size/SHA-256 verified before activation. The release also supplies compliance documents, a source archive and checksums. GitHub normalizes special characters in upload names, so release download identifiers are collision-safe; installed MRA filenames and original bytes are unchanged.

Each system installs `_LICENSE.txt` with its notices and source links. SKNS corresponding source is supplied at the same release alongside the original binary, with original source/build files, component headers, GNU GPL license texts and BSD attribution. Vendor IP retains its original device-use terms. Compiled release binaries and the unused EEPROM initializer are excluded from the source-only archive. No game ROM archives, BIOS or authorization keys are redistributed.

The existing protected updater supports an asset-only manual verification/publication cycle to avoid refreshing unrelated systems during this activation. Its default scheduled behavior is unchanged. Standard publication still requires the full regression suite, all 11 audits and normal PR validation/protected merge handling.

The two obsolete `_READ ME.txt` records retire through normal Downloader tracked-file reconciliation and existing deletion/ownership preferences. No cleanup script, wildcard deletion or recursive removal is introduced. User-created files remain untracked and untouched. If deletion is disabled, an obsolete guidance file may remain and can be removed manually after checking its contents. Independent subscriptions retain their normal ownership protection.

CAVE 68000, MIDWAY T/Y/Z-UNIT and TECHNOS16 retain their existing authority, Reserve guidance and files. No alternative implementations are staged for those systems.

## Local review

```powershell
python tools/audit_assets.py --assets-directory ../MisterFPGA-DownloaderPLUS-Assets --report ../cv1000-skns-verification/asset-staging-review.json
python -m unittest discover -s tests -p test_asset_sources.py -v
```

The audit can verify the private pinned staging checkout or use `--public` to verify production downloads without credentials. It checks all 71 original payloads, source/notices, individual databases and Complete ownership without changing production state. Repeat generation remains deterministic.

Hardware UAT still needs a clean installation and an upgrade, primary and alternative launch coverage, video/audio/controls and save checks, Medal Mahjong control testing, tracked-guidance retirement with deletion enabled/disabled, and Update All ownership behavior. Maintainer-reported testing is retained as evidence; it is not substituted for these recorded acceptance results.
