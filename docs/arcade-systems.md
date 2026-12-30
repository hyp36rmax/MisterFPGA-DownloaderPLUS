# Arcade Systems

Every immediate system folder beneath `_Arcade/_Arcade Systems/` begins with `_`. Nested authoritative folders, including `_alternatives`, retain their original names and hierarchy.

VERIFIED refers to software inventory and source-integrity checks. Physical MiSTer installation and gameplay remain NEEDS VALIDATION unless separately documented; no new hardware acceptance is claimed here.

## Coin-Op Collection and hardware views

The standalone `coinop-collection` subscription installs its published Coin-Op presentation at `_Arcade/_Coin-Op Collection/`, with original cores at `_Arcade/cores/`. It is separate from Complete and the individual hardware folders below. The normal Coin-Op subscription may remain enabled for its original navigation; it is not required to supply these included core records.

Individual Coin-Op hardware-family modules install to their own `_Arcade/_Arcade Systems/_<SYSTEM>/` folders and are included in Complete. They preserve the source authority, metadata and original download URLs. Each manifest records its approved source snapshot; the standalone view and hardware modules need not be pinned to the same revision.

### CAPCOM CPS1, CPS1.5 / CPS Dash, CPS2 and CPS3

| Module | Authority | Primaries | Alternatives | Cores |
|---|---|---:|---:|---:|
| `capcom-cps1` | Coin-Op Collection | 27 | 111 | 27 |
| `capcom-cps15` | Coin-Op Collection | 5 | 13 | 5 |
| `capcom-cps2` | Coin-Op Collection | 40 | 227 | 41 |
| `capcom-cps3` | Coin-Op Collection | 6 | 78 | 6 |

These are separate hardware folders and subscriptions. All four preserve Coin-Op's beta-classified records, original source filters and `coinopkey.zip` / `coinop.key` dependencies. Their individual defaults exclude the selected inventory. Complete retains its existing user-controlled `[MiSTer]` default; downloading records does not grant account/device authorization or establish playable compatibility. DownloaderPLUS supplies no keys or access bypass. The distinct CPS Changer variant remains available through normal JTCORES and is excluded from the Coin-Op CPS1.5 view. CPS3 now uses Coin-Op Collection; see the [CPS3 integration report](cps3-integration.md). CPS2's unique JTCORES variants remain available through the independent JTCORES subscription. See the [CPS2 migration report](cps2-migration.md) and [earlier CPS Dash report](cps-dash-migration.md).

### Other Coin-Op family views

These Managed views include their declared required core records at `_Arcade/cores/`; a separate Coin-Op subscription is optional for those dependencies.

| Hardware family | Subscription | Content |
|---|---|---|
| DATA EAST DECO-8 | [`coinop-data-east-deco-8`](https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/coinop-data-east-deco-8/coinop-data-east-deco-8.json.zip) | Public MRAs and recursive alternatives |
| DATA EAST DECO-16 | [`coinop-data-east-deco-16`](https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/coinop-data-east-deco-16/coinop-data-east-deco-16.json.zip) | Public MRAs and recursive alternatives |
| DATA EAST DECO-32 | [`coinop-data-east-deco-32`](https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/coinop-data-east-deco-32/coinop-data-east-deco-32.json.zip) | Public MRAs and recursive alternatives |
| EIGHTING RAIZING | [`coinop-eighting-raizing`](https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/coinop-eighting-raizing/coinop-eighting-raizing.json.zip) | Public MRAs and recursive alternatives |
| JALECO MEGA SYSTEM 1 | [`coinop-jaleco-mega-system-1`](https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/coinop-jaleco-mega-system-1/coinop-jaleco-mega-system-1.json.zip) | Public MRAs and recursive alternatives |
| KONAMI PRE-GX | [`coinop-konami-pre-gx`](https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/coinop-konami-pre-gx/coinop-konami-pre-gx.json.zip) | Authoritative public Coin-Op inventory |
| KONAMI TMNT2 BASED | [`coinop-konami-tmnt2-based`](https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/coinop-konami-tmnt2-based/coinop-konami-tmnt2-based.json.zip) | Public MRAs and recursive alternatives |
| KONAMI XEXEX BASED | [`coinop-konami-xexex-based`](https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/coinop-konami-xexex-based/coinop-konami-xexex-based.json.zip) | Public MRAs and recursive alternatives |
| NICHIBUTSU TERRA CRESTA | [`coinop-nichibutsu-terra-cresta`](https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/coinop-nichibutsu-terra-cresta/coinop-nichibutsu-terra-cresta.json.zip) | Public MRAs and recursive alternatives |
| NICHIBUTSU TERRA FORCE | [`coinop-nichibutsu-terra-force`](https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/coinop-nichibutsu-terra-force/coinop-nichibutsu-terra-force.json.zip) | Public MRAs and recursive alternatives |
| NMK16 | [`coinop-nmk16`](https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/coinop-nmk16/coinop-nmk16.json.zip) | Authoritative public Coin-Op inventory |
| SNK ALPHA-68K | [`coinop-snk-alpha-68k`](https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/coinop-snk-alpha-68k/coinop-snk-alpha-68k.json.zip) | Public MRAs and recursive alternatives |
| SNK 68000 | [`coinop-snk-68000`](https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/coinop-snk-68000/coinop-snk-68000.json.zip) | Public MRAs and recursive alternatives |
| TOAPLAN 1 | [`coinop-toaplan-1`](https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/coinop-toaplan-1/coinop-toaplan-1.json.zip) | Public MRAs and recursive alternatives |
| TOAPLAN 2 | [`coinop-toaplan-2`](https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/coinop-toaplan-2/coinop-toaplan-2.json.zip) | Public MRAs and recursive alternatives |
| SEIBU SEI-8608 | [`coinop-seibu-sei-8608`](https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/coinop-seibu-sei-8608/coinop-seibu-sei-8608.json.zip) | Public MRAs and recursive alternatives |
| TAITO A54 | [`coinop-taito-a54`](https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/coinop-taito-a54/coinop-taito-a54.json.zip) | Public MRAs and recursive alternatives |
| TAITO A78 | [`coinop-taito-a78`](https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/coinop-taito-a78/coinop-taito-a78.json.zip) | Authoritative public Coin-Op inventory |
| TAITO A85 | [`coinop-taito-a85`](https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/coinop-taito-a85/coinop-taito-a85.json.zip) | Authoritative public Coin-Op inventory |
| TECHNOS TA-0015 & TA-0017 | [`coinop-technos-ta-0015`](https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/coinop-technos-ta-0015/coinop-technos-ta-0015.json.zip) | Authoritative public Coin-Op inventory |
| TOAPLAN MIN16-02 | [`coinop-toaplan-min16-02`](https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/coinop-toaplan-min16-02/coinop-toaplan-min16-02.json.zip) | Authoritative public Coin-Op inventory |

Configure an individual subscription using its linked database URL and section `hyp36rmax/MisterFPGA-DownloaderPLUS/<module>`. These family views are included in Complete. Choose Complete or the overlapping individual views.

## Reserve

The guidance-only Reserve subscription installs `_READ ME.txt` in `_CAVE 68000` and `_TECHNOS16`. SKNS remains Reserve / Assets through its individual subscription and Complete; CV1000 is Managed / Hybrid. These folders are peers of managed systems; no extra navigation category is created. User files remain user-owned. Midway T/Y/Z-Unit Reserve guidance remains under its existing individual subscriptions and Complete, with unchanged database ownership.

## PGM (Ezio)

Both optional views use `hyp36rmax/PGM-Mister-EZIOCHIU`: standalone `_Arcade/_PGM (EZIO)/` and Arcade Systems `_Arcade/_Arcade Systems/_PGM (EZIO)/`. Their primary and alternative inventories are equivalent.

## PGM2 (Ezio)

The preserved PGM2 release by Eizo Chiu is Managed in `_Arcade/_Arcade Systems/_PGM2 (EZIO)/` and included in Complete. Its five games and seven alternatives use the original `PGM2.rbf` at `_Arcade/cores/`. Original MRA controls, DIP switches, NVRAM, video settings and ROM references are preserved. Both existing PGM1 views stay unchanged. See the [PGM2 module](../modules/pgm2-ezio-arcade-systems/README.md) for game names and requirements.

```ini
[hyp36rmax/MisterFPGA-DownloaderPLUS/pgm2-ezio-arcade-systems]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/pgm2-ezio-arcade-systems/pgm2-ezio-arcade-systems.json.zip
```

The old Reserve guidance follows normal tracked-file cleanup and deletion preferences. STG collections and their master are unchanged.

## Filters

Authoritative tags and compatible defaults are preserved. Complete includes the validated selected records of its approved contributors, retaining source classifications and authorization requirements. Normal user-selected MiSTer Downloader filters remain under the user’s control. CPS3 retains its corrected `[MiSTer]` default.

Arcade cores remain under `_Arcade/cores/`. Managed arcade MRA modules include their declared required original core records. Native NAOMI games use the official Pinedra installation; STG collections own no cores. See the [current source and core records](available-modules.md#source-and-core-records) for each published module. DownloaderPLUS supplies no ROMs.

## Source authorities and individual subscriptions

Authoritative distributions:

- [NAMCO SYSTEM 11](https://github.com/XelaNotPu/SYSTEM11_MiSTer): `releases/_Arcade/`.
- [TAITO FX1B](https://github.com/XelaNotPu/XelaNotPu_MiSTer_DB): official database selection; required original core records are included.
- [CAPCOM ZN-1](https://github.com/XelaNotPu/XelaNotPu_MiSTer_DB): official database selection; required original core records are included.
- [CAPCOM ZN-2](https://github.com/XelaNotPu/XelaNotPu_MiSTer_DB): official database selection; required original core records are included.
- [SEIBU SPI](https://github.com/zakk4223/Arcade-SeibuSPI_MiSTer): `releases/`.
- [Official MiSTer Distribution](https://github.com/MiSTer-devel/Distribution_MiSTer): its hardware classifications supply Atari System 1/2, Sega X-Board/System 1/ST-V, IREM M62/M72/M90/M92/M107, TECHNOSOFT, Taito Asuka/F2/System SJ and PSIKYO/PSIKYO SH2, including only their classified archive alternatives.
- [Jotego JTCORES](https://github.com/jotego/jtcores_mister): its authoritative Downloader database supplies SEGA SYSTEM 16/18 navigation modules. CPS1, CPS1.5, CPS2 and CPS3 use Coin-Op Collection.
- [Meathax MeatCores](https://github.com/meathax/meatcores): its authoritative [Downloader database](https://raw.githubusercontent.com/meathax/meatcores/db/db.json.zip) feeds SEGA SYSTEM 32, SEGA SYSTEM 32 MULTI, SSV and TAITO F3.

For these modules, MRAs retain their filenames and complete relative structure beneath `_Arcade/_Arcade Systems/_<SYSTEM>/`. Upstream `_alternatives` directories are preserved recursively wherever they appear inside the distribution, including all game/region/revision subfolders. Projects without alternatives receive no artificial alternatives folder. File and folder inventories must match exactly after removing the navigation prefix. RBFs stay in `_Arcade/cores/`; no nested core directory is generated. Each MRA's core reference is checked against its authoritative core family, and MRA contents are never rewritten.

The repository adapter includes only MRAs and RBFs from the declared distribution root. It selects the newest `Arcade-<family>_<YYYYMMDD>.rbf` in each core family, retaining distinct families when present. Git history and older dated versions are not treated as additional current releases. Stable per-family `tangle` identities allow Downloader to retain an older managed core when a replacement download fails. Documentation, artwork, development sources, licenses, and utilities are excluded. New database/updater metadata, GitHub Release assets without an explicit tree-only source policy, unresolved MRA references, unknown runtime files, invalid version conventions, and ambiguous layouts require review rather than publication.

Seibu SPI publishes `SeibuSPI.rbf` directly under `releases/`; its declared core policy supports stable filenames and dated replacements, and maps the unchanged filename to `_Arcade/cores/`. MiSTer's loader supports that name. Credit belongs to zakk4223 and the contributors credited upstream, including nand2mario. XelaNotPu's repository and database distributions retain their upstream attribution.

Repository payloads are downloaded transiently to verify their Git blob identity, size, and MD5. Their URLs are pinned to an upstream commit; the payloads remain hosted solely by upstream. Manifests contain source inventory metadata and verification digests, never payload bytes. Unrelated repository commits reuse the previous verified payload revision when the selected inventory and policy are unchanged, preventing unnecessary commits. Normal additions, removals, content updates, and dated core replacements are discovered automatically without changing end-user configuration.

The two Sega modules resolve the authoritative `arcadearcadesegasystem32` and `arcadearcadesegasystem32multi` classification tags through the current MeatCores tag dictionary. Each selects only its classified MRAs and core records, plus their authoritative parent folders. MeatCores decides current cores, fixed MRAs, alternatives, and payload sources; DownloaderPLUS does not reconstruct releases from separate Sega repositories. Tags, tangles, folder metadata, filters when present, and the complete tag dictionary are preserved. Original implicit URLs are materialized before destinations move. Selected payload hashes, sizes, reachability, and MRA core references are verified before publication.

ROMs and required BIOS/audio firmware are supplied separately by the user; follow each upstream project's requirements. DownloaderPLUS does not provide those files. These cores derive from work credited upstream, including Robert Peip's PSX_MiSTer and the MiSTer framework; consult the upstream READMEs for full attribution.

Add only the independent modules you want to your normal Downloader configuration:

```ini
[hyp36rmax/MisterFPGA-DownloaderPLUS/sega-system16]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/sega-system16/sega-system16.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/sega-system18]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/sega-system18/sega-system18.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/irem-m62]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/irem-m62/irem-m62.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/irem-m72]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/irem-m72/irem-m72.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/irem-m90]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/irem-m90/irem-m90.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/irem-m92]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/irem-m92/irem-m92.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/technosoft]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/technosoft/technosoft.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/taito-f2]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/taito-f2/taito-f2.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/pgm-ezio-arcade-systems]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/pgm-ezio-arcade-systems/pgm-ezio-arcade-systems.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/namco-system11]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/namco-system11/namco-system11.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/taito-fx1b]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/taito-fx1b/taito-fx1b.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/capcom-cps1]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/capcom-cps1/capcom-cps1.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/capcom-cps15]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/capcom-cps15/capcom-cps15.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/capcom-cps2]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/capcom-cps2/capcom-cps2.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/capcom-cps3]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/capcom-cps3/capcom-cps3.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/capcom-zn1]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/capcom-zn1/capcom-zn1.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/capcom-zn2]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/capcom-zn2/capcom-zn2.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/seibu-spi]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/seibu-spi/seibu-spi.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/sega-stv]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/sega-stv/sega-stv.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/sega-system32]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/sega-system32/sega-system32.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/sega-system32-multi]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/sega-system32-multi/sega-system32-multi.json.zip
```

DownloaderPLUS does not rewrite existing main Downloader configuration. Pinedra enrollment adds its documented non-overwriting root drop-in. Normal file reconciliation respects other databases’ ownership. Shared destination checks reject differing payloads at the same path; identical hashes and sizes are compatible for future validated deduplication. Arcade Systems Complete combines the approved system presentations.

Existing modules keep their permanent database IDs and artifact URLs during approved navigation migrations. Downloader installs navigation at the new destination under the same database IDs. Its normal deletion policy removes obsolete tracked MRAs and empty folders when `allow_delete` permits all deletions (the inspected Downloader default). A policy restricted to old cores or no deletions can leave old navigation copies; DownloaderPLUS does not override that preference. Corrected Capcom display folders also retain the same subscriptions. Core destinations and upstream payload URLs stay unchanged; DownloaderPLUS performs no manual cleanup of other installations.

See [alternatives audit](alternatives-audit.md) for current counts, hierarchy verification, and authoritative MeatCores selection. The earlier [repository inspection](repository-modules.md) records the initial three-module snapshots.

CPS1, CPS1.5 and CPS2 use Coin-Op Collection and preserve its authorization requirements, filter configuration and tags. They include their required game-specific RBFs under `_Arcade/cores/` and remain in separate hardware folders. Their current individual defaults exclude the selected inventory. Complete retains its existing user-controlled filter; record downloads do not imply playable or authorized games. The CPS Changer variant remains available through normal JTCORES rather than the Coin-Op CPS1.5 view. See the [current CPS migration report](cps-dash-migration.md). CPS2 retains its original Coin-Op cores and access rules; see the [CPS2 migration report](cps2-migration.md). CPS3 includes its six original Coin-Op cores and preserves upstream filters and authorization. See the [CPS3 integration report](cps3-integration.md). See the [historical CPS inspection](cps-inspection.md). ST-V includes its required original official MiSTer core record. Its alternatives use selective extraction from the unchanged official archive, installing only ST-V members. See [ST-V inspection](stv-inspection.md).

System 16 combines the authoritative 16 and 16B classifications in one navigation folder. System 18 stays independent. TECHNOSOFT follows the `hyprduel` hardware family, including Magical Error through its classification. These modules include their declared required original RBFs at `_Arcade/cores/`; the corresponding upstream subscription is optional for core installation. System C-2 is not enabled because the current official database has no confirmed authoritative selector. See [batch inspection](next-batch-inspection.md).

TAITO F2 follows the official `arcadetaitof2` classification, preserving complete alternatives and upstream payload sources. The required original core record is included at `_Arcade/cores/`. Credit belongs to the [Taito F2 MiSTer project](https://github.com/MiSTer-devel/Arcade-TaitoF2_MiSTer) and its contributors. See [TAITO F2 inspection](taito-f2-inspection.md).

### Optional PGM presentation

PGM (Ezio) offers two navigation choices: the existing standalone `_Arcade/_PGM (EZIO)/` and the optional Arcade Systems `_Arcade/_Arcade Systems/_PGM (EZIO)/`. Both follow the same authoritative distribution and install the same required cores in `_Arcade/cores/`, so either subscription works alone. Most users need one presentation; both can coexist if you want both locations. Neither removes the other view. Existing PGM configuration and installation instructions remain unchanged. See [optional PGM module](../modules/pgm-ezio-arcade-systems/README.md).

Arcade Systems folders now require a leading underscore. Existing database IDs and URLs stay unchanged. Run Update_All normally to install the corrected paths; old tracked copies are removed only when your Downloader deletion policy permits it. See [navigation migration](navigation-migration.md).


## G-NET and Model 2 public releases

TAITO G-NET uses [shmupfan's public database](https://raw.githubusercontent.com/shmupfan/Distribution/main/db.json), scoped to the released G-NET repository URLs. Its plain-JSON adapter validates the original records and preserves the effective core filename `TaitoGNET_20261022.rbf`. The adapter adds only the empty tag/folder structure required by the generated database; the original source snapshot remains in the manifest. Other shmupfan systems are not approved by this module.

SEGA MODEL 2 and SEGA MODEL 2A use [alphanu1's `model2a` release directory](https://github.com/alphanu1/sega-model2-mister/tree/model2a/releases). Released MRA core references select the hardware view. Standard MRAs remain in each system root; original 15 kHz CRT variants install under `_alternatives/`. Only their destination paths change; filenames, upstream URLs, hashes and payloads remain intact. Development MRAs and release helpers are excluded. Each core identity selects its latest dated release independently under `_Arcade/cores/`.

All three modules verify public payload hashes and sizes before publication. Repository releases also verify Git blob identities. Manifests retain pinned source inventories and verified MRA evidence for offline replay. Invalid source records, unresolved dependencies, ambiguous alternatives and large source losses preserve the last known-good artifacts. A conflicting authority reservation requires review. The existing Coin-Op source decisions remain unchanged.

These are public beta releases. For G-NET, follow the [installation guide](https://github.com/shmupfan/Arcade-TaitoGNET_MiSTer/blob/main/docs/INSTALL.md) to prepare your own BIOS and game-card data with the [converter](https://gnet-converter.pages.dev). The documented boot/display checks do not mean every game received gameplay testing. For Model 2/2A, consult the release notes for SDRAM requirements, untested CRT/peripheral combinations, missing link play and other game-specific limitations. DownloaderPLUS supplies database metadata for cores and MRAs, never game data.

### Namco Managed systems

| Hardware | Developer reference | Verified core identities |
|---|---|---|
| NAMCO SYSTEM 12 | [XelaNotPu](https://www.patreon.com/XelaNotPu/posts/namco-system-12-172302772) | XNSYSTEM12 |
| NAMCO SYSTEM 21 | [XelaNotPu](https://www.patreon.com/XelaNotPu/posts/namco-system-21-172718008) | XNSYSTEM21, XNWINRUN |
| NAMCO SYSTEM 22 | [XelaNotPu](https://www.patreon.com/XelaNotPu/posts/namco-system-22-172947974) | XNSYSTEM22 |
| NAMCO SUPER SYSTEM 22 | [XelaNotPu](https://www.patreon.com/XelaNotPu/posts/namco-system-22-172947974) | XNSUPER22 |
| NAMCO SYSTEM 23 | [XelaNotPu](https://www.patreon.com/XelaNotPu/posts/namco-system-23-174674424) | XNSYSTEM23 |
| NAMCO SUPER SYSTEM 23 | [XelaNotPu](https://www.patreon.com/XelaNotPu/posts/namco-system-23-174674424) | XNSUPER23S, XNSUPER23 |

NAMCO SYSTEM 12, SYSTEM 21, SYSTEM 22 and SUPER SYSTEM 22 now use their individual Managed modules or Complete. Their former guidance records retire through the normal Reserve/Complete ownership stores. See the [Namco source and licensing review](xelanotpu-namco-inspection.md).

Ray Crisis and Space Invaders Anniversary remain separate historical-master review candidates. Neither is added to the frozen master by this release. Orientation alone does not establish STG eligibility.


## Atari System 1/2 and Sega X-Board

These optional views select the [official MiSTer main distribution](https://raw.githubusercontent.com/MiSTer-devel/Distribution_MiSTer/main/db.json.zip). Their required original core records are included at `_Arcade/cores/`; the normal official subscription is optional for these dependencies. DownloaderPLUS adds MRAs and the official recursive alternatives without changing filenames, payloads, tags, source URLs or archive member paths.

| Module | Internal selection tag | Navigation destination | Artifact |
|---|---|---|---|
| ATARI SYSTEM 1 | `arcadeatarisys1` | `_Arcade/_Arcade Systems/_ATARI SYSTEM 1/` | `atari-system1.json.zip` |
| ATARI SYSTEM 2 | `arcadeatarisys2` | `_Arcade/_Arcade Systems/_ATARI SYSTEM 2/` | `atari-system2.json.zip` |
| SEGA X-BOARD | `arcadesegaxboard` | `_Arcade/_Arcade Systems/_SEGA X-BOARD/` | `sega-xboard.json.zip` |

Use Complete or choose the individual subscriptions:

```ini
[hyp36rmax/MisterFPGA-DownloaderPLUS/atari-system1]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/atari-system1/atari-system1.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/atari-system2]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/atari-system2/atari-system2.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/sega-naomi]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/sega-naomi/sega-naomi.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/sega-xboard]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/sega-xboard/sega-xboard.json.zip
```

The internal database classification is distinct from the public filter name and dated RBF filename. These views use the existing complete-inventory filter policy and selective official alternatives archive. They include their required original RBF records, but no ROMs or BIOS files. Existing unrelated ownership and Reserve entries remain unchanged.

## TAITO F3

[Meathax / MeatCores](https://github.com/meathax/meatcores) supplies TAITO F3 MRAs and regional alternatives. The individual module installs to `_Arcade/_Arcade Systems/_TAITO F3/` and is included in Complete. The required original MeatCores RBF record is included in the hardware module and Complete at `_Arcade/cores/`. STG views still rely on their separate upstream core installation.

```ini
[hyp36rmax/MisterFPGA-DownloaderPLUS/taito-f3]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/taito-f3/taito-f3.json.zip
```

See [F3 inventory and verification](taito-f3-inspection.md).

## NAMCO SYSTEM 12

Uses [XelaNotPu’s database](https://github.com/XelaNotPu/XelaNotPu_MiSTer_DB): 28 primary MRAs and 26 alternatives at `_Arcade/_Arcade Systems/_NAMCO SYSTEM 12/`. The original `_alternatives/` game-family hierarchy and download URLs are preserved. The required original System 12 RBF is included at `_Arcade/cores/`; a separate XelaNotPu subscription is optional for that core.

```ini
[hyp36rmax/MisterFPGA-DownloaderPLUS/namco-system12]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/namco-system12/namco-system12.json.zip
```

Complete includes this module. Reserve no longer owns the System 12 guidance file. The other three promoted Namco systems have independent Managed modules at their existing destinations. System 11 retains its repository source. Capcom ZN-1/ZN-2 and Taito FX1B use the official database with their original required core records included, as described in the ZN-family section below.

## NAMCO SYSTEM 21, SYSTEM 22 and SUPER SYSTEM 22

These use the same approved XelaNotPu database and normal Complete integration. System 21 contains both its C67 and Winning Run implementations. Their required original cores are included at `_Arcade/cores/`; developer source authority remains XelaNotPu. Original pause-credit image data stays inside the unmodified source MRAs.

```ini
[hyp36rmax/MisterFPGA-DownloaderPLUS/namco-system21]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/namco-system21/namco-system21.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/namco-system22]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/namco-system22/namco-system22.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/namco-super-system22]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/namco-super-system22/namco-super-system22.json.zip
```

The [source review](xelanotpu-namco-inspection.md) records exact counts, classifiers, core references and licensing evidence. System 11 keeps its original source and core ownership. The three ZN-family migrations are described below.

## NAMCO SYSTEM 23 and SUPER SYSTEM 23

Both are experimental XelaNotPu database selections, included in Complete. System 23 has 4 primary MRAs and 32 alternatives; Super System 23 has 3 primaries and 24 alternatives across its original Super/Evolution 2 implementations. The three required cores stay under `_Arcade/cores/`. Original regional and video-mode alternatives, source URLs and filenames are retained.

```ini
[hyp36rmax/MisterFPGA-DownloaderPLUS/namco-system23]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/namco-system23/namco-system23.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/namco-super-system23]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/namco-super-system23/namco-super-system23.json.zip
```

See the [source and inventory review](namco-system23-integration.md). Game data remains user-supplied. Light-gun, pedal, analog-control and display testing remain outstanding. Existing Namco, G-NET, STG, FGC and native System 246 presentations are unchanged.

## Sega Model 1

[alphanu1’s Model 1 release](https://github.com/alphanu1/sega-model1-mister/tree/main/releases) supplies six standard and six CRT MRAs at `_Arcade/_Arcade Systems/_SEGA MODEL 1/`. The original core installs as `_Arcade/cores/Model1.rbf`. Requires 64 MB or larger SDRAM and external game ROMs and I/O firmware. See the [module guide](../modules/sega-model1/README.md) and [source/CRT migration review](sega-model1-inspection.md).

```ini
[hyp36rmax/MisterFPGA-DownloaderPLUS/sega-model1]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/sega-model1/sega-model1.json.zip
```

## Sony ZN-family systems

These modules include the required original executable core records as well as MRAs. The official XelaNotPu subscription is optional for its native view. G-NET remains under its existing shmupfan authority. Review the [source, hardware and migration notes](sony-zn-unified-integration.md), including the FX1B cutover warning and outstanding hardware UAT.

| System | Module | Primary MRAs | Alternatives |
|---|---|---:|---:|
| CAPCOM ZN-1 | [capcom-zn1](../modules/capcom-zn1/README.md) | 5 | 12 |
| CAPCOM ZN-2 | [capcom-zn2](../modules/capcom-zn2/README.md) | 11 | 17 |
| TAITO FX1B | [taito-fx1b](../modules/taito-fx1b/README.md) | 5 | 7 |
| TAITO FX1A | [taito-fx1a](../modules/taito-fx1a/README.md) | 5 | 4 |
| ACCLAIM ZN | [acclaim-zn](../modules/acclaim-zn/README.md) | 2 | 2 |
| ATLUS ZN | [atlus-zn](../modules/atlus-zn/README.md) | 1 | 0 |
| RAIZING ZN | [raizing-zn](../modules/raizing-zn/README.md) | 4 | 7 |
| METRO ZN | [metro-zn](../modules/metro-zn/README.md) | 1 | 1 |
| TECMO VIDEO SYSTEM ZN | [tecmo-video-system-zn](../modules/tecmo-video-system-zn/README.md) | 14 | 5 |
| TIME WARNER ZN | [time-warner-zn](../modules/time-warner-zn/README.md) | 1 | 0 |
| KONAMI GV | [konami-gv](../modules/konami-gv/README.md) | 14 | 0 |
| KONAMI GQ | [konami-gq](../modules/konami-gq/README.md) | 1 | 0 |

Individual subscription commands are in the [README](../README.md#individual-arcade-systems) and each module guide.

## Required core installation

Complete and individual Managed subscriptions declare the original downloadable cores their MRAs need. Files stay under `_Arcade/cores/` and download directly from the source authority. Identical hash/size/URL records can be shared across subscriptions; conflicting records stop validation. Core bytes are neither mirrored nor rebuilt. Approved Model 1/2B/2C destination filenames follow their documented upstream installation rules. STG and G-NET policies remain unchanged. See the [current source and core records](available-modules.md#source-and-core-records).

## Sega Model 2B and Model 2C

The Managed `sega-model2b` and `sega-model2c` modules use alphanu1’s approved `model2a` release directory through the existing public-distribution selector. Original MRA references isolate each hardware family; CRT pairs install under `_alternatives/`. Their original dated core URLs install as `_Arcade/cores/Model2B.rbf` and `_Arcade/cores/Model2C.rbf`. Complete includes the same required executable records through the registry. Existing Model 1/2/2A artifacts and STG inputs remain unchanged. These hardware approvals do not expand STG collection authority.

See the [source inspection, inventories and requirements](sega-model2bc-inspection.md) and the individual [Model 2B](../modules/sega-model2b/README.md) and [Model 2C](../modules/sega-model2c/README.md) subscription instructions. Fresh installation, game launching, controls and CRT configurations still require physical MiSTer UAT.

## SEGA NAOMI native experiences in Complete

Complete includes `pinedra-gpu`, `naomi-mvc2` and `naomi-cvs2` through the same registry and aggregation path as individual systems. Native executables, original `_Other` launchers, setup scripts, verified runtime archives and individual Arcade MGL shortcuts keep their standalone destinations and source identities. `_SEGA NAOMI` contains only the MVC2/CVS2 direct launchers, not a Pinedra Collection menu entry. A narrow native-path exception preserves the boundaries for conventional contributors.

Pinedra binaries remain owned by the official `pinedra_gpu` subscription. Complete installs no Pinedra registration helper or GPU binaries. Complete and `pinedra-gpu` carry only the root `downloader_pinedra_gpu.ini` enrollment record with `overwrite: false`. The next Downloader run discovers the official subscription. Users run the original setup processes explicitly. MVC2 configuration remains user-owned; the optional `downloaderplus_mvc2_setup_unlock_all` adds `unlock = all` only when absent. No installation scripts run automatically. STG and G-NET are unchanged. See the [NAOMI installation guide](naomi-pinedra.md) for setup and outstanding hardware validation.

## CV1000 and SKNS experimental distributions

CV1000 is Managed / Hybrid with 16 primary MRAs, 14 alternatives and the original ika-musume core. SKNS stays Reserve / Assets with 15 primary MRAs, 25 alternatives and its original core. Both are included in Complete and available individually. Required cores stay under `_Arcade/cores/`; licenses and source references install as `_LICENSE.txt` inside each system folder. See [sources, approval, installation and limitations](cv1000-skns-assets.md).

Native expansion: unified NAOMI includes CVS / Pro and DOA2 alongside MVC2/CVS2. `namco-system246` adds the original CFJ Arcade launcher and native ARM runtime to Complete. This is a game port, not a general-purpose System 246 FPGA core. All GPU payloads remain owned by the official Pinedra database. See the [native release report](native-runtime-expansion.md).
