# MiSTer FPGA DownloaderPLUS

A cleaner way to organize arcade games on MiSTer FPGA.

DownloaderPLUS brings supported arcade hardware systems and collections into dedicated folders using existing community releases and maintained download sources. Works with MiSTer Downloader and Update All.

Browse games by original arcade hardware, choose individual systems, or install Arcade Systems Complete for the full organized collection.

Original developers maintain their FPGA cores and game support. DownloaderPLUS focuses on collection organization while preserving upstream files, metadata, and download sources.

DownloaderPLUS does not develop FPGA cores or distribute game ROMs, BIOS files, or authorization keys.

## Contents

- [Overview](#overview)
- [Getting Started](#getting-started)
- [Collection Options](#collection-options)
- [Available modules](docs/available-modules.md)
- [Managed Systems](#managed-systems) and [Reserve Folders](#reserve-folders)
- [Folder Structure](#folder-structure)
- [Available Arcade Systems](#available-arcade-systems)
- [Reserve Systems](#reserve-systems)
- [Installation Commands](#installation-commands)
- [Individual Arcade Systems](#individual-arcade-systems)
- [Questions & Answers](#questions--answers)
- [How Updates Work](#how-updates-work)
- [Credits](#credits)
- [Project Documentation](#project-documentation)

## Overview

DownloaderPLUS started with a simple goal: organize the MiSTer Arcade folder around original arcade hardware.

Supported games appear in dedicated folders for Capcom, Sega, Namco, Taito, Irem, Atari, Data East, and other hardware families. Game alternatives retain their original folder structure, making different releases and regional versions easier to find.

### Features

- Dedicated folders organized by arcade hardware.
- Individual subscriptions for specific systems.
- Arcade Systems Complete for the full approved hardware collection.
- Separate Coin-Op Collection, PGM, and Arcade STG presentations.
- Original MRA filenames, metadata, and alternatives preserved.
- Automatic updates through maintained upstream distributions.
- Existing MiSTer core locations and ownership preserved.
- Reserve folders for systems awaiting approved automatic distribution.

DownloaderPLUS does not replace MiSTer Downloader, Update All, or original developer releases.

## Getting Started

### Arcade Systems

For the full organized Arcade Systems collection, add Arcade Systems Complete to your existing MiSTer Downloader configuration.

```ini
[hyp36rmax/MisterFPGA-DownloaderPLUS/arcade-systems-complete]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/arcade-systems-complete/arcade-systems-complete.json.zip
```

Run Update All normally.

Arcade Systems Complete includes approved Managed systems and Reserve folders. Its arcade MRA contributors include their declared core records. NAOMI still needs the official Pinedra database and one-time setup; see [NAOMI installation](#sega-naomi-on-arm-and-pinedra).

Prefer individual systems? See [Installation Commands](#installation-commands).

Avoid subscribing to Arcade Systems Complete and individual modules covering the same destinations.

## Collection Options

| Collection | Description | Included in Complete |
|---|---|---|
| Arcade Systems Complete | All approved hardware folders and Reserve navigation | Main subscription |
| Individual Arcade Systems | Selected hardware collections | Yes |
| Arcade Systems Reserve | Guidance folders awaiting approved download sources | Yes |
| Coin-Op Collection | Dedicated Coin-Op collection | No |
| PGM (Ezio) | Standalone PGM collection | No |
| PGM (Ezio) Arcade Systems | PGM inside Arcade Systems | Yes |
| PGM2 (Ezio) | Preserved PGM2 collection | Yes |
| Arcade STG (TATE) | Curated vertical arcade shoot 'em ups | No |
| Arcade STG (YOKO) | Curated horizontal arcade shoot 'em ups | No |
| Arcade STG (Complete) | Verified TATE and YOKO titles together | No |
| Arcade FGC | Curated fighting games with original upstream implementations | No |

## Available modules

Browse the complete [Available Modules](docs/available-modules.md) table for supported collections and arcade systems, source authorities, destination folders, and database artifacts. Choose Arcade Systems Complete for the full collection or individual modules for selected systems. Installation commands remain below.

### Managed Systems

Managed systems use approved upstream sources to download and organize supported files automatically.

Managed arcade MRA modules include their declared required RBF records at `_Arcade/cores/`. Downloads come from the original developers. Native NAOMI games use the official Pinedra installation instead; STG collections own no cores. See [current source and core records](docs/available-modules.md#source-and-core-records).

CPS1, CPS1.5 / CPS Dash and CPS2 use Coin-Op Collection; CPS3 now also uses Coin-Op Collection. Coin-Op filters and account/device authorization remain in effect. The individual defaults exclude their selected inventory; Complete retains its existing user-controlled filter. See the [CPS2 migration report](docs/cps2-migration.md).

### Reserve Folders

Most Reserve entries provide navigation and placement guidance. SKNS remains Reserve / Assets and supplies its approved experimental core and MRAs through its individual subscription or Complete.

Reserve status does not imply that a playable FPGA core or compatible MRA collection is available through DownloaderPLUS.

Promotion to Managed requires verified upstream files and compatible distribution support.

## Folder Structure

Example MiSTer Arcade layout:

```text
_Arcade/
├── cores/
├── _Arcade Systems/
│   ├── _ATARI SYSTEM 1/
│   ├── _ATARI SYSTEM 2/
│   ├── _BANPRESTO BP964-BP965/
│   ├── _CAPCOM CPS1/
│   ├── _CAPCOM CPS2/
│   ├── _CAVE CV1000/
│   ├── _DATA EAST DECO-16/
│   ├── _IREM M92/
│   ├── _KANEKO SUPER NOVA SYSTEM/
│   ├── _MIDWAY T-UNIT/
│   ├── _NAMCO SYSTEM 11/
│   ├── _NAMCO SYSTEM 21/
│   ├── _NAMCO SYSTEM 22/
│   ├── _NAMCO SYSTEM 23/
│   ├── _NAMCO SUPER SYSTEM 22/
│   ├── _NAMCO SUPER SYSTEM 23/
│   ├── _PGM (EZIO)/
│   ├── _PGM2 (EZIO)/
│   ├── _SEGA MODEL 1/
│   ├── _SEGA MODEL 2/
│   ├── _SEGA MODEL 2A/
│   ├── _SEGA MODEL 2B/
│   ├── _SEGA MODEL 2C/
│   ├── _SEGA NAOMI/
│   ├── _SEGA SYSTEM 32/
│   ├── _SEGA X-BOARD/
│   ├── _SSV/
│   ├── _TAITO G-NET/
│   ├── _TOAPLAN 1/
│   └── ...
├── _Arcade STG (TATE)/
├── _Arcade STG (YOKO)/
├── _Arcade STG (Complete)/
├── _Coin-Op Collection/
└── _PGM (EZIO)/
```

Executable arcade cores remain in `_Arcade/cores/`.

Game ROMs and required firmware remain separate from DownloaderPLUS.

## Available Arcade Systems

The systems below download from their maintained sources. Reserve includes guidance folders and the experimental SKNS Assets distribution; see the [module catalog](docs/arcade-systems.md) for details.

| Manufacturer or family | Systems |
|---|---|
| ACCLAIM | ZN |
| ATLUS | ZN |
| ATARI | SYSTEM 1, SYSTEM 2 |
| BANPRESTO | BP964-BP965 |
| CAPCOM | CPS1, CPS1.5, CPS2, CPS3, ZN-1, ZN-2 |
| CAVE | CV1000 |
| DATA EAST | DECO-8, DECO-16, DECO-32 |
| EIGHTING / RAIZING | EIGHTING RAIZING, ZN |
| IREM | M107, M62, M72, M90, M92 |
| JALECO | MEGA SYSTEM 1 |
| KONAMI | GQ, GV, PRE-GX, TMNT2 BASED, XEXEX BASED |
| METRO | ZN |
| NAMCO | SYSTEM 11, SYSTEM 12, SYSTEM 21, SYSTEM 22, SYSTEM 23, SYSTEM 246, SUPER SYSTEM 22, SUPER SYSTEM 23 |
| NICHIBUTSU | TERRA CRESTA, TERRA FORCE |
| NMK | NMK16 |
| PGM | PGM (EZIO), PGM2 (EZIO) |
| PSIKYO | PSIKYO, SH2 |
| SEGA | MODEL 1, MODEL 2, MODEL 2A, MODEL 2B, MODEL 2C, NAOMI, ST-V, SYSTEM 1, SYSTEM 16, SYSTEM 18, SYSTEM 32, SYSTEM 32 MULTI, X-BOARD |
| SEIBU | SEI-8608, SPI |
| SNK | 68000, ALPHA-68K |
| SSV | SSV |
| TAITO | A54, A78, A85, ASUKA, F2, F3, FX1A, FX1B, G-NET, SYSTEM SJ |
| TECHNOS | TA-0015 & TA-0017 |
| TECHNOSOFT | TECHNOSOFT |
| TECMO / VIDEO SYSTEM | ZN |
| TIME WARNER | ZN |
| TOAPLAN | TOAPLAN 1, TOAPLAN 2, TOAPLAN MIN16-02 |

G-NET and Model 2/2A are public beta releases; compatibility varies by game and peripheral. G-NET installs the core and MRAs, but needs your own BIOS and converted game-card data. Follow the [G-NET installation guide](https://github.com/shmupfan/Arcade-TaitoGNET_MiSTer/blob/main/docs/INSTALL.md) and [game-card converter](https://gnet-converter.pages.dev). See the [Model 2 release notes](https://github.com/alphanu1/sega-model2-mister/tree/model2a/releases) for SDRAM requirements, game status and peripheral limitations.

Model 1 installs six games and needs 64 MB or larger SDRAM, your own ROMs and I/O firmware. Its core installs as `Model1.rbf`; review older manually installed copies to avoid loading the wrong version. Model 1/2/2A CRT MRAs are under `_alternatives/`. See the [Model 1 release instructions](https://github.com/alphanu1/sega-model1-mister/tree/main/releases) and [migration notes](docs/sega-model1-inspection.md).

Arcade Systems Complete and individual Managed modules include their required downloadable cores in `_Arcade/cores/`, directly from the original developers. The normal XelaNotPu subscription is optional for its native view. See the [ZN deployment notes](docs/sony-zn-unified-integration.md) before updating. Hardware validation is still outstanding. G-NET keeps its existing source and setup.

Model 2B and Model 2C include their required cores automatically. Model 2B has 23 standard MRAs and 23 CRT alternatives; Model 2C has 7 and 7. Several games need 128 MB SDRAM. Use your own ROM sets and required firmware. These early-beta/beta releases still need controller, light-gun and CRT testing. See the [Model 2B/2C requirements and source review](docs/sega-model2bc-inspection.md).

### Reserve Systems

CV1000 is experimental. SKNS remains Reserve / Assets with an experimental core and MRA distribution; other Reserve entries retain their guidance-only behavior. Formal hardware acceptance remains outstanding.

- CAVE 68000
- KANEKO SUPER NOVA SYSTEM
- MIDWAY T-UNIT
- MIDWAY Y-UNIT
- MIDWAY Z-UNIT
- TECHNOS16

NAMCO SYSTEM 12, SYSTEM 21, SYSTEM 22 and SUPER SYSTEM 22 are Managed through XelaNotPu’s database. Their required core records are included; the normal XelaNotPu installation is optional for its native view. See the [Namco source audit](docs/xelanotpu-namco-inspection.md).

Midway Reserve folders use their individual subscriptions below or Arcade Systems Complete. The other Reserve folders use Arcade Systems Reserve.

## Installation Commands

Add the desired sections to your existing MiSTer Downloader configuration. Run Update All normally.

Add each section once. The Complete subscription below is the same one shown in Getting Started.

### Main Collections

#### Arcade Systems Complete

Recommended for the full organized hardware collection.

```ini
[hyp36rmax/MisterFPGA-DownloaderPLUS/arcade-systems-complete]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/arcade-systems-complete/arcade-systems-complete.json.zip
```

#### Coin-Op Collection

Creates a dedicated `_Arcade/_Coin-Op Collection/` folder alongside the original Coin-Op installation.

Required cores are included. Follow Coin-Op’s account and device authorization requirements; they are unchanged.

```ini
[hyp36rmax/MisterFPGA-DownloaderPLUS/coinop-collection]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/coinop-collection/coinop-collection.json.zip
```

#### PGM (Ezio)

Standalone PGM collection based on the maintained public distribution of Ezio Chiu's work.

```ini
[hyp36rmax/MisterFPGA-DownloaderPLUS/pgm-ezio]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/pgm-ezio/pgm-ezio.json.zip
```

#### Arcade Systems Reserve

Creates guidance folders for supported Reserve classifications.

Already included in Arcade Systems Complete.

```ini
[hyp36rmax/MisterFPGA-DownloaderPLUS/arcade-systems-reserve]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/arcade-systems-reserve/arcade-systems-reserve.json.zip
```

#### Arcade STG (TATE)

Curated arcade shoot 'em ups organized for vertical displays.

Destination: `_Arcade/_Arcade STG (TATE)/`

Collection coverage follows the maintained [Japanese Arcade STG Master](docs/arcade-stg-master.md), including original hardware, developer, publisher, and display orientation.

```ini
[hyp36rmax/MisterFPGA-DownloaderPLUS/arcade-stg-tate]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/arcade-stg-tate/arcade-stg-tate.json.zip
```

Keep normal upstream core installations enabled. Arcade STG (TATE) remains separate from Arcade Systems Complete.

#### Arcade STG (YOKO)

Horizontal arcade STGs from the same maintained master and approved sources.

Destination: `_Arcade/_Arcade STG (YOKO)/`

```ini
[hyp36rmax/MisterFPGA-DownloaderPLUS/arcade-stg-yoko]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/arcade-stg-yoko/arcade-stg-yoko.json.zip
```

#### Arcade STG (Complete)

All verified TATE and YOKO titles in one flat collection, with recursive alternatives.

Destination: `_Arcade/_Arcade STG (Complete)/`

```ini
[hyp36rmax/MisterFPGA-DownloaderPLUS/arcade-stg-complete]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/arcade-stg-complete/arcade-stg-complete.json.zip
```

Choose Arcade STG Complete or the individual orientations you want to avoid duplicate installations. Each uses its own folder and database identity. All three remain separate from Arcade Systems Complete and rely on normal upstream core installations. See [STG coverage and source rules](docs/arcade-stg-collections.md).

#### Arcade FGC

Built for the FGC. Focused on arcade accuracy.

An independent 33-game fighting collection at `_@rcade FGC/`, alongside `_Arcade/`. It keeps original game filenames, regional alternatives and source requirements. Required Coin-Op cores are also installed in `_@rcade FGC/cores/`; existing Arcade cores remain untouched. NAOMI reuses its existing installation.

```ini
[hyp36rmax/MisterFPGA-DownloaderPLUS/arcade-fgc]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/arcade-fgc/arcade-fgc.json.zip
```

See the [FGC master](docs/arcade-fgc-master.md), [installation and source rules](docs/arcade-fgc.md), and [current inventory](dist/arcade-fgc/coverage.md). Physical MiSTer and competitive-use validation remain pending.

## Individual Arcade Systems

See the [module sources and individual subscriptions](docs/arcade-systems.md#source-authorities-and-individual-subscriptions) for source details.

If you only want specific Arcade Systems, add the sections you want to your Downloader configuration and run Update_All normally. Use individual modules instead of Arcade Systems Complete for the same systems.

### ATARI

```ini
[hyp36rmax/MisterFPGA-DownloaderPLUS/atari-system1]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/atari-system1/atari-system1.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/atari-system2]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/atari-system2/atari-system2.json.zip
```

### BANPRESTO

```ini
[hyp36rmax/MisterFPGA-DownloaderPLUS/banpresto-bp964-bp965]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/banpresto-bp964-bp965/banpresto-bp964-bp965.json.zip
```

### CAPCOM

CPS1, CPS1.5 and CPS2 use Coin-Op’s licensed implementations and include their original core records. Follow Coin-Op’s account/device authorization requirements. CPS3 now also uses Coin-Op Collection. See the [CPS2 migration and retained JTCORES variants](docs/cps2-migration.md). CPS3 includes six games, 78 regional/revision alternatives and six original cores. This is an upstream beta release using the existing Coin-Op registration and key requirements. See the [CPS3 integration report](docs/cps3-integration.md).

```ini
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
```

### CAVE

```ini
[hyp36rmax/MisterFPGA-DownloaderPLUS/cave-cv1000]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/cave-cv1000/cave-cv1000.json.zip
```

### DATA EAST

```ini
[hyp36rmax/MisterFPGA-DownloaderPLUS/coinop-data-east-deco-16]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/coinop-data-east-deco-16/coinop-data-east-deco-16.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/coinop-data-east-deco-32]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/coinop-data-east-deco-32/coinop-data-east-deco-32.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/coinop-data-east-deco-8]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/coinop-data-east-deco-8/coinop-data-east-deco-8.json.zip
```

### EIGHTING / RAIZING

```ini
[hyp36rmax/MisterFPGA-DownloaderPLUS/coinop-eighting-raizing]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/coinop-eighting-raizing/coinop-eighting-raizing.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/raizing-zn]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/raizing-zn/raizing-zn.json.zip
```

### IREM

```ini
[hyp36rmax/MisterFPGA-DownloaderPLUS/irem-m107]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/irem-m107/irem-m107.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/irem-m62]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/irem-m62/irem-m62.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/irem-m72]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/irem-m72/irem-m72.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/irem-m90]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/irem-m90/irem-m90.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/irem-m92]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/irem-m92/irem-m92.json.zip
```

### JALECO

```ini
[hyp36rmax/MisterFPGA-DownloaderPLUS/coinop-jaleco-mega-system-1]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/coinop-jaleco-mega-system-1/coinop-jaleco-mega-system-1.json.zip
```

### KANEKO

```ini
[hyp36rmax/MisterFPGA-DownloaderPLUS/kaneko-super-nova-system]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/kaneko-super-nova-system/kaneko-super-nova-system.json.zip
```

### KONAMI

```ini
[hyp36rmax/MisterFPGA-DownloaderPLUS/coinop-konami-pre-gx]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/coinop-konami-pre-gx/coinop-konami-pre-gx.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/coinop-konami-tmnt2-based]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/coinop-konami-tmnt2-based/coinop-konami-tmnt2-based.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/coinop-konami-xexex-based]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/coinop-konami-xexex-based/coinop-konami-xexex-based.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/konami-gq]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/konami-gq/konami-gq.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/konami-gv]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/konami-gv/konami-gv.json.zip
```

### MIDWAY

```ini
[hyp36rmax/MisterFPGA-DownloaderPLUS/coinop-midway-t-unit]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/coinop-midway-t-unit/coinop-midway-t-unit.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/coinop-midway-y-unit]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/coinop-midway-y-unit/coinop-midway-y-unit.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/coinop-midway-z-unit]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/coinop-midway-z-unit/coinop-midway-z-unit.json.zip
```

### NAMCO

```ini
[hyp36rmax/MisterFPGA-DownloaderPLUS/namco-system11]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/namco-system11/namco-system11.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/namco-system12]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/namco-system12/namco-system12.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/namco-system21]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/namco-system21/namco-system21.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/namco-system22]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/namco-system22/namco-system22.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/namco-system23]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/namco-system23/namco-system23.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/namco-system246]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/namco-system246/namco-system246.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/namco-super-system22]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/namco-super-system22/namco-super-system22.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/namco-super-system23]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/namco-super-system23/namco-super-system23.json.zip
```

### NICHIBUTSU

```ini
[hyp36rmax/MisterFPGA-DownloaderPLUS/coinop-nichibutsu-terra-cresta]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/coinop-nichibutsu-terra-cresta/coinop-nichibutsu-terra-cresta.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/coinop-nichibutsu-terra-force]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/coinop-nichibutsu-terra-force/coinop-nichibutsu-terra-force.json.zip
```

### NMK

```ini
[hyp36rmax/MisterFPGA-DownloaderPLUS/coinop-nmk16]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/coinop-nmk16/coinop-nmk16.json.zip
```

### PGM

```ini
[hyp36rmax/MisterFPGA-DownloaderPLUS/pgm-ezio-arcade-systems]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/pgm-ezio-arcade-systems/pgm-ezio-arcade-systems.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/pgm2-ezio-arcade-systems]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/pgm2-ezio-arcade-systems/pgm2-ezio-arcade-systems.json.zip
```

### PSIKYO

```ini
[hyp36rmax/MisterFPGA-DownloaderPLUS/psikyo]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/psikyo/psikyo.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/psikyo-sh2]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/psikyo-sh2/psikyo-sh2.json.zip
```

### SEGA

```ini
[hyp36rmax/MisterFPGA-DownloaderPLUS/sega-naomi]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/sega-naomi/sega-naomi.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/sega-xboard]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/sega-xboard/sega-xboard.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/sega-model1]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/sega-model1/sega-model1.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/sega-model2]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/sega-model2/sega-model2.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/sega-model2a]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/sega-model2a/sega-model2a.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/sega-model2b]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/sega-model2b/sega-model2b.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/sega-model2c]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/sega-model2c/sega-model2c.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/sega-system1]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/sega-system1/sega-system1.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/sega-stv]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/sega-stv/sega-stv.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/sega-system16]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/sega-system16/sega-system16.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/sega-system18]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/sega-system18/sega-system18.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/sega-system32]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/sega-system32/sega-system32.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/sega-system32-multi]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/sega-system32-multi/sega-system32-multi.json.zip
```

### SEIBU

```ini
[hyp36rmax/MisterFPGA-DownloaderPLUS/coinop-seibu-sei-8608]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/coinop-seibu-sei-8608/coinop-seibu-sei-8608.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/seibu-spi]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/seibu-spi/seibu-spi.json.zip
```

### SNK

```ini
[hyp36rmax/MisterFPGA-DownloaderPLUS/coinop-snk-68000]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/coinop-snk-68000/coinop-snk-68000.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/coinop-snk-alpha-68k]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/coinop-snk-alpha-68k/coinop-snk-alpha-68k.json.zip
```

### SSV

```ini
[hyp36rmax/MisterFPGA-DownloaderPLUS/ssv]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/ssv/ssv.json.zip
```

### TAITO

```ini
[hyp36rmax/MisterFPGA-DownloaderPLUS/taito-gnet]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/taito-gnet/taito-gnet.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/coinop-taito-a54]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/coinop-taito-a54/coinop-taito-a54.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/taito-asuka]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/taito-asuka/taito-asuka.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/taito-system-sj]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/taito-system-sj/taito-system-sj.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/coinop-taito-a78]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/coinop-taito-a78/coinop-taito-a78.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/coinop-taito-a85]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/coinop-taito-a85/coinop-taito-a85.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/taito-f2]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/taito-f2/taito-f2.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/taito-f3]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/taito-f3/taito-f3.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/taito-fx1b]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/taito-fx1b/taito-fx1b.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/taito-fx1a]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/taito-fx1a/taito-fx1a.json.zip
```

### TECHNOS

```ini
[hyp36rmax/MisterFPGA-DownloaderPLUS/coinop-technos-ta-0015]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/coinop-technos-ta-0015/coinop-technos-ta-0015.json.zip
```

### TECHNOSOFT

```ini
[hyp36rmax/MisterFPGA-DownloaderPLUS/technosoft]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/technosoft/technosoft.json.zip
```

### TOAPLAN

```ini
[hyp36rmax/MisterFPGA-DownloaderPLUS/coinop-toaplan-min16-02]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/coinop-toaplan-min16-02/coinop-toaplan-min16-02.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/coinop-toaplan-1]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/coinop-toaplan-1/coinop-toaplan-1.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/coinop-toaplan-2]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/coinop-toaplan-2/coinop-toaplan-2.json.zip
```

### ACCLAIM

```ini
[hyp36rmax/MisterFPGA-DownloaderPLUS/acclaim-zn]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/acclaim-zn/acclaim-zn.json.zip
```

### ATLUS

```ini
[hyp36rmax/MisterFPGA-DownloaderPLUS/atlus-zn]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/atlus-zn/atlus-zn.json.zip
```

### METRO

```ini
[hyp36rmax/MisterFPGA-DownloaderPLUS/metro-zn]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/metro-zn/metro-zn.json.zip
```

### TECMO / VIDEO SYSTEM

```ini
[hyp36rmax/MisterFPGA-DownloaderPLUS/tecmo-video-system-zn]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/tecmo-video-system-zn/tecmo-video-system-zn.json.zip
```

### TIME WARNER

```ini
[hyp36rmax/MisterFPGA-DownloaderPLUS/time-warner-zn]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/time-warner-zn/time-warner-zn.json.zip
```

## Questions & Answers

### What is DownloaderPLUS?

A MiSTer FPGA arcade collection organizer. Supported arcade systems are grouped by original hardware using maintained community download sources.

### Does DownloaderPLUS replace MiSTer Downloader or Update All?

No. DownloaderPLUS adds optional database subscriptions. Keep using Update All normally.

### Should Arcade Systems Complete and individual modules both be installed?

No. Choose Arcade Systems Complete for the full hardware collection or individual modules for selected systems.

Overlapping subscriptions can manage the same destinations.

### Are Coin-Op Collection, PGM, and Arcade STG included in Arcade Systems Complete?

Coin-Op Collection, standalone PGM (Ezio), and all three Arcade STG collections remain separate subscriptions.

PGM (Ezio) Arcade Systems and PGM2 (Ezio) are included in Complete.

### Where are FPGA cores installed?

Arcade cores use `_Arcade/cores/`.

Arcade FGC also needs its own original core copies in `_@rcade FGC/cores/` because its MRAs live at the MiSTer root.

Original upstream subscriptions continue managing required cores where applicable.

### What happens to alternative game versions?

Eligible alternatives retain their original filenames, metadata, and folder hierarchy.

### What is the difference between Managed and Reserve?

Managed systems use approved upstream downloads.

Reserve systems provide guidance folders for platforms awaiting approved automatic distribution.

### Does DownloaderPLUS include game ROMs?

No. Game ROMs, BIOS files, and authorization keys are not distributed.

### Does DownloaderPLUS develop FPGA cores?

No. Core development, game support, and compatibility remain with the original developers.

### Can existing arcade installations remain enabled?

Yes. Keep original upstream subscriptions enabled where required.

Avoid overlapping DownloaderPLUS subscriptions managing the same folders.

### How are new games and core updates handled?

Approved upstream changes flow through the existing database-update process.

New hardware classifications and distribution sources require verification before inclusion.

### Does Coin-Op CPS1 require authorization?

Yes. Coin-Op CPS1 uses the original account and device authorization requirements.

DownloaderPLUS preserves those requirements and does not provide keys or bypass licensing.

### What happens when a module changes sources?

MiSTer Downloader handles tracked file reconciliation through existing ownership and deletion settings.

Previously tracked files may remain when deletion is disabled. Untracked personal files are not automatically targeted by DownloaderPLUS.

### Does DownloaderPLUS guarantee every game will work?

No. Game compatibility depends on the original FPGA implementation, required hardware, ROM data, firmware, and release maturity.

Refer to the original developer for compatibility notes and known issues.

## SEGA NAOMI on ARM and Pinedra

Marvel vs. Capcom 2, Capcom vs. SNK 2, Capcom vs. SNK / Pro and Dead or Alive 2 Millennium run on the ARM processor with the official Pinedra GPU. Complete and `sega-naomi` include their approved runtime files and the existing Pinedra subscription drop-in. Existing NAOMI subscribers receive the additions without changing configuration. You supply the game data.

Complete installs `downloader_pinedra_gpu.ini` in the FAT root. Run Update All again to discover the official Pinedra subscription and download its installation files. Existing drop-ins are preserved during normal updates. Downloader handles duplicate subscriptions using its normal precedence rules. For individual game subscriptions, add the DownloaderPLUS `pinedra-gpu` module or enable the official database yourself:

```ini
[pinedra_gpu]
db_url = https://pinedra.ai/install/pinedra_gpu.json.zip
filter = pinedra vr2core
```

DOA2 requires SPEC VR2. New enrollment includes `vr2core`; existing Pinedra subscriptions need that term added to their active filter once. Keep other filter choices, run Update All, then retry `doa2_setup`. The Complete subscription stays unchanged.

After the official Pinedra database has downloaded its files, run the original `pinedra_setup` from Scripts. Run the original setup for the games you want: `mvc2_setup`, `cvs2_setup`, `cvspro_setup` or `doa2_setup`. Each finds its release archive directly in Scripts. DownloaderPLUS distributes and updates files. Users run the official installers.

Optionally run `downloaderplus_mvc2_setup_unlock_all` for **MVC2 Setup + Unlock All — DownloaderPLUS**. It runs the original MVC2 installer and adds `unlock = all` only when no active unlock preference exists. Existing settings and explicit choices remain intact. CVS2 needs no DownloaderPLUS setup script. The optional MVC2 helper has a reported filesystem-check rejection; see the [known limitation](docs/naomi-pinedra.md#mvc2-unlock-default).

`_Arcade/_Arcade Systems/_SEGA NAOMI/` contains arcade shortcuts for Marvel vs. Capcom 2, Capcom vs. SNK 2, Capcom vs. SNK, Capcom vs. SNK Pro and Dead or Alive 2 Millennium. All organized game shortcuts use full names, including Capcom Fighting Jam under System 246 and FGC’s shared NAOMI references; original upstream filenames stay unchanged. CVS and CVS Pro share one runtime. Dreamcast variants stay at their upstream locations. The original `_Other` entries remain available. Pinedra keeps ownership of its GPU, driver, libraries and updates. No setup script runs automatically.

The unified `sega-naomi` subscription is the single entry for current and future approved NAOMI games; the individual game subscriptions remain available. The `pinedra-gpu` module supplies only the subscription drop-in and retains its existing ID and URL. It installs no Pinedra scripts or binaries. See the [final ownership and cleanup audit](docs/pinedra-final-cleanup.md), [installation, updates and cleanup](docs/naomi-pinedra.md), [official Pinedra configuration](docs/pinedra-subscription-registration.md) and the [source audit](docs/naomi-pinedra-audit.md). Physical MiSTer UAT remains outstanding.

### Individual native game subscriptions

Use these instead of the unified NAOMI subscription if you only want either addition. Both include the same non-overwriting Pinedra enrollment record.

```ini
[hyp36rmax/MisterFPGA-DownloaderPLUS/naomi-cvspro]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/naomi-cvspro/naomi-cvspro.json.zip

[hyp36rmax/MisterFPGA-DownloaderPLUS/naomi-doa2]
db_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/naomi-doa2/naomi-doa2.json.zip
```

DOA2 uses the official Pinedra SPEC VR2 core. Its launch and performance still need physical MiSTer validation.

### NAMCO SYSTEM 246 native game port

`namco-system246` supplies Capcom Fighting Jam's native ARM port, not a general-purpose System 246 FPGA core. Its original CFJ Arcade launcher is placed in `_Arcade/_Arcade Systems/_NAMCO SYSTEM 246/`; the original PS2 regional launchers stay under `_Other/`. Complete includes the same files and Pinedra enrollment. Run the original `cfj_setup` once from Scripts after official Pinedra setup. Its individual subscription is listed under NAMCO above.

See the [native release verification report](docs/native-runtime-expansion.md). Physical launch, performance and Update All testing remain separate from automated validation.

## How Updates Work

DownloaderPLUS uses maintained upstream distributions to organize arcade navigation.

Original developers maintain their FPGA cores, MRAs, and releases. DownloaderPLUS follows approved source changes and generates corresponding database subscriptions.

MiSTer Downloader handles installation, updates, and normal file reconciliation.

STG collections require their relevant upstream cores. Arcade Systems MRA modules include their declared RBFs; native NAOMI and System 246 game ports use the official Pinedra subscription.

Some systems need additional ROMs, BIOS files, firmware, or account authorization. Follow the original project's installation requirements.

## Credits

DownloaderPLUS organizes work maintained by the MiSTer FPGA community. Core development and game support belong to the original projects and contributors.

Thanks to [Coin-Op Collection](https://github.com/Coin-OpCollection/Distribution-MiSTerFPGA), [Ezio Chiu's PGM work](https://github.com/hyp36rmax/PGM-Mister-EZIOCHIU), [Jotego](https://github.com/jotego/jtcores_mister), [MiSTer-devel](https://github.com/MiSTer-devel), [Meathax](https://github.com/meathax/meatcores), [XelaNotPu](https://github.com/XelaNotPu), [zakk4223](https://github.com/zakk4223/Arcade-SeibuSPI_MiSTer), and contributors credited by each upstream project.

Additional core credits: [Martin Donlon](https://github.com/wickerwaka), [Paul Priest](https://github.com/ppriest), [MiSTer-X](https://github.com/MrX-8B), [rmonic79](https://github.com/rmonic79), and [Anton Gale](https://github.com/antongale). These modules use the official MiSTer Distribution as their download source.

BANPRESTO BP964-BP965: core development by [kuzearcade](https://github.com/kuzearcade/Arcade-NMKBP964_MiSTer), distributed through [kuzecores](https://github.com/kuzearcade/kuzecores).

SSV (Sammy / Seta / Visco): MiSTer implementation and distribution by [Meathax](https://github.com/meathax/meatcores).

TAITO F3: [Meathax / MeatCores](https://github.com/meathax/meatcores).

TAITO G-NET: [shmupfan](https://github.com/shmupfan/Arcade-TaitoGNET_MiSTer).

Sega Model 1: [alphanu1](https://github.com/alphanu1/sega-model1-mister). Sega Model 2 and Model 2A: [alphanu1](https://github.com/alphanu1/sega-model2-mister).

Sega Model 2B and Model 2C: [alphanu1](https://github.com/alphanu1/sega-model2-mister).

CV1000: [ika-musume / Raki](https://github.com/ika-musume/ikacore_CV1k). SKNS: [srg320](https://github.com/srg320/Arcade-SKNS_MiSTer). Original implementation and component notices are included with these experimental distributions.

Native game ports: [gibletto](https://github.com/gibletto), including [CVS / Pro](https://github.com/gibletto/cvs-naomi-dc), [DOA2](https://github.com/gibletto/doa2-naomi) and [Capcom Fighting Jam](https://github.com/gibletto/capcom-fighting-jam-decomp). Original licenses and notices are retained.

Original licenses and distribution conditions remain in effect. DownloaderPLUS is independent and does not claim affiliation or ownership of upstream projects.

## Project Documentation

- [CV1000 and SKNS experimental asset review](docs/cv1000-skns-assets.md)

- [Arcade FGC installation and validation](docs/arcade-fgc.md)
- [Arcade FGC master](docs/arcade-fgc-master.md)

- [Arcade STG collections and coverage](docs/arcade-stg-collections.md)

- [Module catalog, source authorities, and individual subscriptions](docs/arcade-systems.md)
- [Arcade Systems architecture](docs/arcade-systems-architecture.md)
- [Coin-Op family mapping](modules/coinop-families.json)
- [Coin-Op inspection](docs/phase-1.md)
- [Sega Model 2B/2C source inspection and requirements](docs/sega-model2bc-inspection.md)
- [Coin-Op module details](modules/coinop-collection/README.md)
- [PGM inspection and source policy](docs/pgm-inspection.md)
- [Filter policy](docs/derived-filter-policy.md)
- [Alternatives audit (historical evidence)](docs/alternatives-audit.md)
- [Documentation review and remaining issues](docs/documentation-consistency.md)
- [Build and verification](docs/software-verification.md#build-and-verify)
- [Synchronization and safeguards](docs/arcade-systems-architecture.md#synchronization-and-safeguards)
- [Module development](docs/arcade-systems-architecture.md#framework-layout-and-future-modules)
