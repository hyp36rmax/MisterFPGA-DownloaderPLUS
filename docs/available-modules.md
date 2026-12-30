# Available Modules

CV1000 is Managed / Hybrid and SKNS is Reserve / Assets. Both experimental subscriptions are included in Complete. See [sources, licenses and limitations](cv1000-skns-assets.md).

Managed arcade MRA modules include their declared required original RBF records at `_Arcade/cores/`; Complete aggregates those same records. Native NAOMI games use the official Pinedra installation and STG collections own no cores. STG collections keep their existing core policy. See the [dependency audit](managed-core-dependencies.md). SEGA NAOMI has a unified `sega-naomi` subscription. Its components are also included in Complete with the same managed files as their individual subscriptions. Pinedra stays on its official subscription; initial setup remains manual. See the [NAOMI installation guide](naomi-pinedra.md).

Complete and `pinedra-gpu` deliver the official subscription drop-in at the FAT root. Pinedra installation files arrive from its own database on the next Update All.

Every available DownloaderPLUS module, including its source, destination, and database artifact. See the [README installation commands](../README.md#installation-commands) to configure a subscription.

| Module | Source mode | Navigation destination | Artifact |
|---|---|---|---|
| Coin-Op Collection | Authoritative database transformation | `_Arcade/_Coin-Op Collection/` | `coinop-collection.json.zip` |
| PGM (Ezio) | Repository distribution | `_Arcade/_PGM (EZIO)/` | `pgm-ezio.json.zip` |
| Arcade Systems Complete | Approved Arcade Systems aggregate | `_Arcade/_Arcade Systems/` | `arcade-systems-complete.json.zip` |
| Arcade Systems Reserve | Navigation guidance | `_Arcade/_Arcade Systems/` | `arcade-systems-reserve.json.zip` |
| PGM (Ezio) — Arcade Systems | Shared PGM presentation | `_Arcade/_Arcade Systems/_PGM (EZIO)/` | `pgm-ezio-arcade-systems.json.zip` |
| ACCLAIM ZN | XelaNotPu database selection | `_Arcade/_Arcade Systems/_ACCLAIM ZN/` | `acclaim-zn.json.zip` |
| Arcade FGC | Approved multi-source collection | `_@rcade FGC/` | `arcade-fgc.json.zip` |
| Arcade STG (Complete) | Approved multi-source collection | `_Arcade/_Arcade STG (Complete)/` | `arcade-stg-complete.json.zip` |
| Arcade STG (TATE) | Approved multi-source collection | `_Arcade/_Arcade STG (TATE)/` | `arcade-stg-tate.json.zip` |
| Arcade STG (YOKO) | Approved multi-source collection | `_Arcade/_Arcade STG (YOKO)/` | `arcade-stg-yoko.json.zip` |
| ATARI SYSTEM 1 | Official MiSTer database selection | `_Arcade/_Arcade Systems/_ATARI SYSTEM 1/` | `atari-system1.json.zip` |
| ATARI SYSTEM 2 | Official MiSTer database selection | `_Arcade/_Arcade Systems/_ATARI SYSTEM 2/` | `atari-system2.json.zip` |
| ATLUS ZN | XelaNotPu database selection | `_Arcade/_Arcade Systems/_ATLUS ZN/` | `atlus-zn.json.zip` |
| BANPRESTO BP964-BP965 | kuzearcade/kuzecores database selection | `_Arcade/_Arcade Systems/_BANPRESTO BP964-BP965/` | `banpresto-bp964-bp965.json.zip` |
| CAPCOM CPS1 | Coin-Op database selection | `_Arcade/_Arcade Systems/_CAPCOM CPS1/` | `capcom-cps1.json.zip` |
| CAPCOM CPS1.5 | Coin-Op database selection | `_Arcade/_Arcade Systems/_CAPCOM CPS1.5/` | `capcom-cps15.json.zip` |
| CAPCOM CPS2 | Coin-Op database selection | `_Arcade/_Arcade Systems/_CAPCOM CPS2/` | `capcom-cps2.json.zip` |
| CAPCOM CPS3 | Coin-Op database selection | `_Arcade/_Arcade Systems/_CAPCOM CPS3/` | `capcom-cps3.json.zip` |
| CAPCOM ZN-1 | XelaNotPu database selection | `_Arcade/_Arcade Systems/_CAPCOM ZN-1/` | `capcom-zn1.json.zip` |
| CAPCOM ZN-2 | XelaNotPu database selection | `_Arcade/_Arcade Systems/_CAPCOM ZN-2/` | `capcom-zn2.json.zip` |
| CAVE CV1000 | Hybrid supplemental assets | `_Arcade/_Arcade Systems/_CAVE CV1000/` | `cave-cv1000.json.zip` |
| DATA EAST DECO-16 | Coin-Op database selection | `_Arcade/_Arcade Systems/_DATA EAST DECO-16/` | `coinop-data-east-deco-16.json.zip` |
| DATA EAST DECO-32 | Coin-Op database selection | `_Arcade/_Arcade Systems/_DATA EAST DECO-32/` | `coinop-data-east-deco-32.json.zip` |
| DATA EAST DECO-8 | Coin-Op database selection | `_Arcade/_Arcade Systems/_DATA EAST DECO-8/` | `coinop-data-east-deco-8.json.zip` |
| EIGHTING RAIZING | Coin-Op database selection | `_Arcade/_Arcade Systems/_EIGHTING RAIZING/` | `coinop-eighting-raizing.json.zip` |
| IREM M107 | Official MiSTer database selection | `_Arcade/_Arcade Systems/_IREM M107/` | `irem-m107.json.zip` |
| IREM M62 | Official MiSTer database selection | `_Arcade/_Arcade Systems/_IREM M62/` | `irem-m62.json.zip` |
| IREM M72 | Official MiSTer database selection | `_Arcade/_Arcade Systems/_IREM M72/` | `irem-m72.json.zip` |
| IREM M90 | Official MiSTer database selection | `_Arcade/_Arcade Systems/_IREM M90/` | `irem-m90.json.zip` |
| IREM M92 | Official MiSTer database selection | `_Arcade/_Arcade Systems/_IREM M92/` | `irem-m92.json.zip` |
| JALECO MEGA SYSTEM 1 | Coin-Op database selection | `_Arcade/_Arcade Systems/_JALECO MEGA SYSTEM 1/` | `coinop-jaleco-mega-system-1.json.zip` |
| KANEKO SUPER NOVA SYSTEM | Reserve / Assets | `_Arcade/_Arcade Systems/_KANEKO SUPER NOVA SYSTEM/` | `kaneko-super-nova-system.json.zip` |
| KONAMI GQ | XelaNotPu database selection | `_Arcade/_Arcade Systems/_KONAMI GQ/` | `konami-gq.json.zip` |
| KONAMI GV | XelaNotPu database selection | `_Arcade/_Arcade Systems/_KONAMI GV/` | `konami-gv.json.zip` |
| KONAMI PRE-GX | Coin-Op database selection | `_Arcade/_Arcade Systems/_KONAMI PRE-GX/` | `coinop-konami-pre-gx.json.zip` |
| KONAMI TMNT2 BASED | Coin-Op database selection | `_Arcade/_Arcade Systems/_KONAMI TMNT2 BASED/` | `coinop-konami-tmnt2-based.json.zip` |
| KONAMI XEXEX BASED | Coin-Op database selection | `_Arcade/_Arcade Systems/_KONAMI XEXEX BASED/` | `coinop-konami-xexex-based.json.zip` |
| METRO ZN | XelaNotPu database selection | `_Arcade/_Arcade Systems/_METRO ZN/` | `metro-zn.json.zip` |
| MIDWAY T-UNIT | Coin-Op Reserve guidance | `_Arcade/_Arcade Systems/_MIDWAY T-UNIT/` | `coinop-midway-t-unit.json.zip` |
| MIDWAY Y-UNIT | Coin-Op Reserve guidance | `_Arcade/_Arcade Systems/_MIDWAY Y-UNIT/` | `coinop-midway-y-unit.json.zip` |
| MIDWAY Z-UNIT | Coin-Op Reserve guidance | `_Arcade/_Arcade Systems/_MIDWAY Z-UNIT/` | `coinop-midway-z-unit.json.zip` |
| NAMCO SUPER SYSTEM 22 | XelaNotPu database selection | `_Arcade/_Arcade Systems/_NAMCO SUPER SYSTEM 22/` | `namco-super-system22.json.zip` |
| NAMCO SUPER SYSTEM 23 | XelaNotPu database selection | `_Arcade/_Arcade Systems/_NAMCO SUPER SYSTEM 23/` | `namco-super-system23.json.zip` |
| NAMCO SYSTEM 11 | Repository distribution | `_Arcade/_Arcade Systems/_NAMCO SYSTEM 11/` | `namco-system11.json.zip` |
| NAMCO SYSTEM 12 | XelaNotPu database selection | `_Arcade/_Arcade Systems/_NAMCO SYSTEM 12/` | `namco-system12.json.zip` |
| NAMCO SYSTEM 21 | XelaNotPu database selection | `_Arcade/_Arcade Systems/_NAMCO SYSTEM 21/` | `namco-system21.json.zip` |
| NAMCO SYSTEM 22 | XelaNotPu database selection | `_Arcade/_Arcade Systems/_NAMCO SYSTEM 22/` | `namco-system22.json.zip` |
| NAMCO SYSTEM 23 | XelaNotPu database selection | `_Arcade/_Arcade Systems/_NAMCO SYSTEM 23/` | `namco-system23.json.zip` |
| NAMCO SYSTEM 246 | Native ARM/Pinedra release | `_Arcade/_Arcade Systems/_NAMCO SYSTEM 246/` | `namco-system246.json.zip` |
| NICHIBUTSU TERRA CRESTA | Coin-Op database selection | `_Arcade/_Arcade Systems/_NICHIBUTSU TERRA CRESTA/` | `coinop-nichibutsu-terra-cresta.json.zip` |
| NICHIBUTSU TERRA FORCE | Coin-Op database selection | `_Arcade/_Arcade Systems/_NICHIBUTSU TERRA FORCE/` | `coinop-nichibutsu-terra-force.json.zip` |
| NMK16 | Coin-Op database selection | `_Arcade/_Arcade Systems/_NMK16/` | `coinop-nmk16.json.zip` |
| PGM2 (Ezio) | Repository distribution | `_Arcade/_Arcade Systems/_PGM2 (EZIO)/` | `pgm2-ezio-arcade-systems.json.zip` |
| Pinedra GPU subscription | Official Pinedra subscription drop-in | `_Arcade/_Arcade Systems/_SEGA NAOMI/` | `pinedra-gpu.json.zip` |
| PSIKYO | Official MiSTer database selection | `_Arcade/_Arcade Systems/_PSIKYO/` | `psikyo.json.zip` |
| PSIKYO SH2 | Official MiSTer database selection | `_Arcade/_Arcade Systems/_PSIKYO SH2/` | `psikyo-sh2.json.zip` |
| RAIZING ZN | XelaNotPu database selection | `_Arcade/_Arcade Systems/_RAIZING ZN/` | `raizing-zn.json.zip` |
| SEGA MODEL 1 | alphanu1 release distribution | `_Arcade/_Arcade Systems/_SEGA MODEL 1/` | `sega-model1.json.zip` |
| SEGA MODEL 2 | alphanu1 release distribution | `_Arcade/_Arcade Systems/_SEGA MODEL 2/` | `sega-model2.json.zip` |
| SEGA MODEL 2A | alphanu1 release distribution | `_Arcade/_Arcade Systems/_SEGA MODEL 2A/` | `sega-model2a.json.zip` |
| SEGA MODEL 2B | alphanu1 release distribution | `_Arcade/_Arcade Systems/_SEGA MODEL 2B/` | `sega-model2b.json.zip` |
| SEGA MODEL 2C | alphanu1 release distribution | `_Arcade/_Arcade Systems/_SEGA MODEL 2C/` | `sega-model2c.json.zip` |
| SEGA NAOMI | Native ARM/Pinedra aggregate | `_Arcade/_Arcade Systems/_SEGA NAOMI/` | `sega-naomi.json.zip` |
| SEGA NAOMI — Capcom vs. SNK / Pro | Native ARM/Pinedra release | `_Arcade/_Arcade Systems/_SEGA NAOMI/` | `naomi-cvspro.json.zip` |
| SEGA NAOMI — Capcom vs. SNK 2 | Native ARM/Pinedra release | `_Arcade/_Arcade Systems/_SEGA NAOMI/` | `naomi-cvs2.json.zip` |
| SEGA NAOMI — Dead or Alive 2 Millennium | Native ARM/Pinedra release | `_Arcade/_Arcade Systems/_SEGA NAOMI/` | `naomi-doa2.json.zip` |
| SEGA NAOMI — Marvel vs. Capcom 2 | Native ARM/Pinedra release | `_Arcade/_Arcade Systems/_SEGA NAOMI/` | `naomi-mvc2.json.zip` |
| SEGA ST-V | Official MiSTer database selection | `_Arcade/_Arcade Systems/_SEGA ST-V/` | `sega-stv.json.zip` |
| SEGA SYSTEM 1 | Official MiSTer database selection | `_Arcade/_Arcade Systems/_SEGA SYSTEM 1/` | `sega-system1.json.zip` |
| SEGA SYSTEM 16 | JTCORES database selection | `_Arcade/_Arcade Systems/_SEGA SYSTEM 16/` | `sega-system16.json.zip` |
| SEGA SYSTEM 18 | JTCORES database selection | `_Arcade/_Arcade Systems/_SEGA SYSTEM 18/` | `sega-system18.json.zip` |
| SEGA SYSTEM 32 | MeatCores database selection | `_Arcade/_Arcade Systems/_SEGA SYSTEM 32/` | `sega-system32.json.zip` |
| SEGA SYSTEM 32 MULTI | MeatCores database selection | `_Arcade/_Arcade Systems/_SEGA SYSTEM 32 MULTI/` | `sega-system32-multi.json.zip` |
| SEGA X-BOARD | Official MiSTer database selection | `_Arcade/_Arcade Systems/_SEGA X-BOARD/` | `sega-xboard.json.zip` |
| SEIBU SEI-8608 | Coin-Op database selection | `_Arcade/_Arcade Systems/_SEIBU SEI-8608/` | `coinop-seibu-sei-8608.json.zip` |
| SEIBU SPI | Repository distribution | `_Arcade/_Arcade Systems/_SEIBU SPI/` | `seibu-spi.json.zip` |
| SNK 68000 | Coin-Op database selection | `_Arcade/_Arcade Systems/_SNK 68000/` | `coinop-snk-68000.json.zip` |
| SNK ALPHA-68K | Coin-Op database selection | `_Arcade/_Arcade Systems/_SNK ALPHA-68K/` | `coinop-snk-alpha-68k.json.zip` |
| SSV | MeatCores database selection | `_Arcade/_Arcade Systems/_SSV/` | `ssv.json.zip` |
| TAITO A54 | Coin-Op database selection | `_Arcade/_Arcade Systems/_TAITO A54/` | `coinop-taito-a54.json.zip` |
| TAITO A78 | Coin-Op database selection | `_Arcade/_Arcade Systems/_TAITO A78/` | `coinop-taito-a78.json.zip` |
| TAITO A85 | Coin-Op database selection | `_Arcade/_Arcade Systems/_TAITO A85/` | `coinop-taito-a85.json.zip` |
| TAITO ASUKA | Official MiSTer database selection | `_Arcade/_Arcade Systems/_TAITO ASUKA/` | `taito-asuka.json.zip` |
| TAITO F2 | Official MiSTer database selection | `_Arcade/_Arcade Systems/_TAITO F2/` | `taito-f2.json.zip` |
| TAITO F3 | MeatCores database selection | `_Arcade/_Arcade Systems/_TAITO F3/` | `taito-f3.json.zip` |
| TAITO FX1A | XelaNotPu database selection | `_Arcade/_Arcade Systems/_TAITO FX1A/` | `taito-fx1a.json.zip` |
| TAITO FX1B | XelaNotPu database selection | `_Arcade/_Arcade Systems/_TAITO FX1B/` | `taito-fx1b.json.zip` |
| TAITO G-NET | shmupfan database selection | `_Arcade/_Arcade Systems/_TAITO G-NET/` | `taito-gnet.json.zip` |
| TAITO SYSTEM SJ | Official MiSTer database selection | `_Arcade/_Arcade Systems/_TAITO SYSTEM SJ/` | `taito-system-sj.json.zip` |
| TECHNOS TA-0015 & TA-0017 | Coin-Op database selection | `_Arcade/_Arcade Systems/_TECHNOS TA-0015 & TA-0017/` | `coinop-technos-ta-0015.json.zip` |
| TECHNOSOFT | Official MiSTer database selection | `_Arcade/_Arcade Systems/_TECHNOSOFT/` | `technosoft.json.zip` |
| TECMO VIDEO SYSTEM ZN | XelaNotPu database selection | `_Arcade/_Arcade Systems/_TECMO VIDEO SYSTEM ZN/` | `tecmo-video-system-zn.json.zip` |
| TIME WARNER ZN | XelaNotPu database selection | `_Arcade/_Arcade Systems/_TIME WARNER ZN/` | `time-warner-zn.json.zip` |
| TOAPLAN 1 | Coin-Op database selection | `_Arcade/_Arcade Systems/_TOAPLAN 1/` | `coinop-toaplan-1.json.zip` |
| TOAPLAN 2 | Coin-Op database selection | `_Arcade/_Arcade Systems/_TOAPLAN 2/` | `coinop-toaplan-2.json.zip` |
| TOAPLAN MIN16-02 | Coin-Op database selection | `_Arcade/_Arcade Systems/_TOAPLAN MIN16-02/` | `coinop-toaplan-min16-02.json.zip` |


Arcade FGC is independent of Complete. It installs original Coin-Op cores in `_@rcade FGC/cores/` for root-level launching and reuses existing native NAOMI destinations. See [FGC installation](arcade-fgc.md) and [generated inventory](../dist/arcade-fgc/coverage.md).

## Complete inventory

Current published records, including selective archive members. These are file inventories, not gameplay or authorization guarantees. The [Complete manifest](../dist/arcade-systems-complete/manifest.json) records the verified contributors and source snapshots.

| Complete record | Count |
|---|---:|
| Primary MRAs | 742 |
| Alternative MRAs | 1487 |
| RBF records | 196 |
| Unique file destinations | [Complete manifest](../dist/arcade-systems-complete/manifest.json) |

## Source and core records

These current facts are checked against configurations, registry status and expanded published databases. The validator reports mismatches; it does not rewrite documentation. An RBF count describes included file records, not universal hardware compatibility. Configured filters can exclude indexed records. Source authority identifies the distribution; original developers retain their credit and licenses.

STG collections require separate core installations. Native NAOMI and System 246 modules own game runtimes; only the official Pinedra database owns Pinedra binaries and setup scripts. The enrollment module supplies its root drop-in only. Guidance-only Reserve entries contain no games or cores. SKNS retains Reserve / Assets classification and includes its approved experimental payloads.

| Module | Authority | Status | RBF records |
|---|---|---|---:|
| `acclaim-zn` | `XelaNotPu/XelaNotPu_MiSTer_DB` | Managed | 2 |
| `arcade-fgc` | `Multiple approved sources` | Collection | 31 |
| `arcade-stg-complete` | `Multiple approved sources` | Collection | 0 |
| `arcade-stg-tate` | `Multiple approved sources` | Collection | 0 |
| `arcade-stg-yoko` | `Multiple approved sources` | Collection | 0 |
| `arcade-systems-complete` | `DownloaderPLUS` | Aggregate | 196 |
| `arcade-systems-reserve` | `DownloaderPLUS` | Reserve | 0 |
| `atari-system1` | `distribution_mister` | Managed | 1 |
| `atari-system2` | `distribution_mister` | Managed | 1 |
| `atlus-zn` | `XelaNotPu/XelaNotPu_MiSTer_DB` | Managed | 1 |
| `banpresto-bp964-bp965` | `kuzearcade/kuzecores` | Managed | 1 |
| `capcom-cps1` | `Coin-OpCollection/Distribution-MiSTerFPGA` | Managed | 27 |
| `capcom-cps15` | `Coin-OpCollection/Distribution-MiSTerFPGA` | Managed | 5 |
| `capcom-cps2` | `Coin-OpCollection/Distribution-MiSTerFPGA` | Managed | 41 |
| `capcom-cps3` | `Coin-OpCollection/Distribution-MiSTerFPGA` | Managed | 6 |
| `capcom-zn1` | `XelaNotPu/XelaNotPu_MiSTer_DB` | Managed | 1 |
| `capcom-zn2` | `XelaNotPu/XelaNotPu_MiSTer_DB` | Managed | 1 |
| `cave-cv1000` | `ika-musume/ikacore_CV1k` | Managed | 1 |
| `coinop-collection` | `Coin-OpCollection/Distribution-MiSTerFPGA` | Managed | 135 |
| `coinop-data-east-deco-16` | `Coin-OpCollection/Distribution-MiSTerFPGA` | Managed | 16 |
| `coinop-data-east-deco-32` | `Coin-OpCollection/Distribution-MiSTerFPGA` | Managed | 1 |
| `coinop-data-east-deco-8` | `Coin-OpCollection/Distribution-MiSTerFPGA` | Managed | 2 |
| `coinop-eighting-raizing` | `Coin-OpCollection/Distribution-MiSTerFPGA` | Managed | 5 |
| `coinop-jaleco-mega-system-1` | `Coin-OpCollection/Distribution-MiSTerFPGA` | Managed | 1 |
| `coinop-konami-pre-gx` | `Coin-OpCollection/Distribution-MiSTerFPGA` | Managed | 2 |
| `coinop-konami-tmnt2-based` | `Coin-OpCollection/Distribution-MiSTerFPGA` | Managed | 1 |
| `coinop-konami-xexex-based` | `Coin-OpCollection/Distribution-MiSTerFPGA` | Managed | 1 |
| `coinop-midway-t-unit` | `Coin-OpCollection/Distribution-MiSTerFPGA` | Reserve | 0 |
| `coinop-midway-y-unit` | `Coin-OpCollection/Distribution-MiSTerFPGA` | Reserve | 0 |
| `coinop-midway-z-unit` | `Coin-OpCollection/Distribution-MiSTerFPGA` | Reserve | 0 |
| `coinop-nichibutsu-terra-cresta` | `Coin-OpCollection/Distribution-MiSTerFPGA` | Managed | 1 |
| `coinop-nichibutsu-terra-force` | `Coin-OpCollection/Distribution-MiSTerFPGA` | Managed | 1 |
| `coinop-nmk16` | `Coin-OpCollection/Distribution-MiSTerFPGA` | Managed | 2 |
| `coinop-seibu-sei-8608` | `Coin-OpCollection/Distribution-MiSTerFPGA` | Managed | 1 |
| `coinop-snk-68000` | `Coin-OpCollection/Distribution-MiSTerFPGA` | Managed | 3 |
| `coinop-snk-alpha-68k` | `Coin-OpCollection/Distribution-MiSTerFPGA` | Managed | 1 |
| `coinop-taito-a54` | `Coin-OpCollection/Distribution-MiSTerFPGA` | Managed | 1 |
| `coinop-taito-a78` | `Coin-OpCollection/Distribution-MiSTerFPGA` | Managed | 1 |
| `coinop-taito-a85` | `Coin-OpCollection/Distribution-MiSTerFPGA` | Managed | 1 |
| `coinop-technos-ta-0015` | `Coin-OpCollection/Distribution-MiSTerFPGA` | Managed | 2 |
| `coinop-toaplan-1` | `Coin-OpCollection/Distribution-MiSTerFPGA` | Managed | 8 |
| `coinop-toaplan-2` | `Coin-OpCollection/Distribution-MiSTerFPGA` | Managed | 4 |
| `coinop-toaplan-min16-02` | `Coin-OpCollection/Distribution-MiSTerFPGA` | Managed | 1 |
| `irem-m107` | `distribution_mister` | Managed | 1 |
| `irem-m62` | `distribution_mister` | Managed | 1 |
| `irem-m72` | `distribution_mister` | Managed | 1 |
| `irem-m90` | `distribution_mister` | Managed | 1 |
| `irem-m92` | `distribution_mister` | Managed | 1 |
| `kaneko-super-nova-system` | `srg320/Arcade-SKNS_MiSTer` | Reserve | 1 |
| `konami-gq` | `XelaNotPu/XelaNotPu_MiSTer_DB` | Managed | 1 |
| `konami-gv` | `XelaNotPu/XelaNotPu_MiSTer_DB` | Managed | 3 |
| `metro-zn` | `XelaNotPu/XelaNotPu_MiSTer_DB` | Managed | 1 |
| `namco-super-system22` | `XelaNotPu/XelaNotPu_MiSTer_DB` | Managed | 1 |
| `namco-super-system23` | `XelaNotPu/XelaNotPu_MiSTer_DB` | Managed | 2 |
| `namco-system11` | `XelaNotPu/SYSTEM11_MiSTer` | Managed | 1 |
| `namco-system12` | `XelaNotPu/XelaNotPu_MiSTer_DB` | Managed | 1 |
| `namco-system21` | `XelaNotPu/XelaNotPu_MiSTer_DB` | Managed | 2 |
| `namco-system22` | `XelaNotPu/XelaNotPu_MiSTer_DB` | Managed | 1 |
| `namco-system23` | `XelaNotPu/XelaNotPu_MiSTer_DB` | Managed | 1 |
| `namco-system246` | `gibletto/capcom-fighting-jam-decomp` | Managed | 0 |
| `naomi-cvs2` | `gibletto/cvs2-naomi-dc` | Managed | 0 |
| `naomi-cvspro` | `gibletto/cvs-naomi-dc` | Managed | 0 |
| `naomi-doa2` | `gibletto/doa2-naomi` | Managed | 0 |
| `naomi-mvc2` | `gibletto/mvc2-naomi-dc` | Managed | 0 |
| `pgm-ezio` | `hyp36rmax/PGM-Mister-EZIOCHIU` | Managed | 3 |
| `pgm-ezio-arcade-systems` | `hyp36rmax/PGM-Mister-EZIOCHIU` | Managed | 3 |
| `pgm2-ezio-arcade-systems` | `hyp36rmax/PGM-Mister-EZIOCHIU` | Managed | 1 |
| `pinedra-gpu` | `https://pinedra.ai/install/pinedra_gpu.json.zip` | Managed | 0 |
| `psikyo` | `distribution_mister` | Managed | 1 |
| `psikyo-sh2` | `distribution_mister` | Managed | 1 |
| `raizing-zn` | `XelaNotPu/XelaNotPu_MiSTer_DB` | Managed | 1 |
| `sega-model1` | `alphanu1` | Managed | 1 |
| `sega-model2` | `alphanu1` | Managed | 1 |
| `sega-model2a` | `alphanu1` | Managed | 1 |
| `sega-model2b` | `alphanu1` | Managed | 1 |
| `sega-model2c` | `alphanu1` | Managed | 1 |
| `sega-naomi` | `DownloaderPLUS` | Managed | 0 |
| `sega-stv` | `distribution_mister` | Managed | 1 |
| `sega-system1` | `distribution_mister` | Managed | 1 |
| `sega-system16` | `jtcores` | Managed | 2 |
| `sega-system18` | `jtcores` | Managed | 1 |
| `sega-system32` | `meathax/meatcores` | Managed | 1 |
| `sega-system32-multi` | `meathax/meatcores` | Managed | 1 |
| `sega-xboard` | `distribution_mister` | Managed | 1 |
| `seibu-spi` | `zakk4223/Arcade-SeibuSPI_MiSTer` | Managed | 1 |
| `ssv` | `meathax/meatcores` | Managed | 1 |
| `taito-asuka` | `distribution_mister` | Managed | 1 |
| `taito-f2` | `distribution_mister` | Managed | 1 |
| `taito-f3` | `meathax/meatcores` | Managed | 1 |
| `taito-fx1a` | `XelaNotPu/XelaNotPu_MiSTer_DB` | Managed | 1 |
| `taito-fx1b` | `XelaNotPu/XelaNotPu_MiSTer_DB` | Managed | 1 |
| `taito-gnet` | `shmupfan` | Managed | 1 |
| `taito-system-sj` | `distribution_mister` | Managed | 1 |
| `technosoft` | `distribution_mister` | Managed | 1 |
| `tecmo-video-system-zn` | `XelaNotPu/XelaNotPu_MiSTer_DB` | Managed | 1 |
| `time-warner-zn` | `XelaNotPu/XelaNotPu_MiSTer_DB` | Managed | 1 |

The native expansion adds CVS / Pro and DOA2 to unified NAOMI, plus Capcom Fighting Jam through `namco-system246` and Complete. System 246 is a native game port, not a general-purpose FPGA core. See the [native release report](native-runtime-expansion.md).
