# Arcade STG refresh: CV1000, SKNS and ST-V

This update adds the approved shooters to the existing STG subscriptions. No Downloader configuration changes or new collection IDs are needed. Cores remain with the system modules and Arcade Systems Complete.

## Coverage

| Collection | Previous primaries | Current primaries | Previous alternatives | Current alternatives |
|---|---:|---:|---:|---:|
| TATE | 124 | 135 | 391 | 405 |
| YOKO | 9 | 17 | 21 | 21 |
| Complete | 133 | 152 | 412 | 426 |

Complete remains the exact union of TATE and YOKO. Its increase is 19 primaries and 14 alternatives. Soukyugurentai changes orientation and contributes no new game to Complete.

## Approved titles and sources

| Implementation | TATE | YOKO | STG alternatives |
|---|---|---|---:|
| CV1000, experimental Managed / Hybrid | Mushihimesama; Mushihimesama Futari; Ibara; Ibara Kuro Black Label; Espgaluda II; Pink Sweets; Muchi Muchi Pork!; DoDonPachi DaiFukkatsu; DoDonPachi DaiFukkatsu Black Label; DoDonPachi SaiDaiOuJou | Deathsmiles; Deathsmiles Mega Black Label; Akai Katana | 12 |
| SKNS, experimental Reserve / Assets | Cyvern: The Dragon Weapons; Sengeki Striker | — | 2 |
| ST-V, graduated Main | Shienryu, retained | Radiant Silvergun; Cotton 2; Cotton Boomerang; Guardian Force; Soukyugurentai / Terra Diver, corrected | 0 |

CV1000 reuses the [approved system manifest](../dist/cave-cv1000/manifest.json), the original ika-musume core dependency and the already-published supplemental MRA URLs. Its exact set-name mappings identify the existing Futari 1.5 and Dai-Fukkatsu 1.5 primaries without changing filenames or creating new aliases in the master. All twelve alternatives belonging to the approved primary families retain their existing hierarchy. Futari Black Label is a separate primary in the system inventory and is not silently reparented or added to this approved title list. Puzzle! Mushihime-Tama and Medal Mahjong are also excluded from STG.

SKNS reuses the [approved system manifest](../dist/kaneko-super-nova-system/manifest.json) and its original srg320 implementation. Cyvern and Sengeki Striker each retain one Japanese alternative. SKNS remains Reserve / Assets.

ST-V uses the [existing official MiSTer inventory](../dist/sega-stv/manifest.json). The six selected shooters reference the original `ST-V` core. Its eight available regional alternatives belong to non-selected games and are not copied into STG.

## Master history and orientation

The [versioned expansion](../data/stg-master-expansions/cv1000-skns-stv.json) records the prior 226-row master, nine appended rows and the exact Soukyugurentai correction. The current master has 235 rows: 208 TATE and 27 YOKO, representing 234 distinct designs and 207 distinct TATE designs. Existing rows retain their order and values apart from that approved orientation/type correction.

Orientation and identity evidence uses the [MAME CV1000 driver](https://github.com/mamedev/mame/blob/master/src/mame/cave/cv1k.cpp), [SKNS driver](https://github.com/mamedev/mame/blob/master/src/mame/kaneko/suprnova.cpp), [ST-V driver](https://github.com/mamedev/mame/blob/master/src/mame/sega/stv.cpp) and the original MRA set names. Akai Katana and SaiDaiOuJou orientation evidence is retained in commented historical MAME definitions; this is not a claim that those games are currently enabled in MAME. The evidence snapshot records source hashes.

## Ownership and updates

STG databases own MRAs only. Enable the corresponding CV1000 and SKNS system subscriptions, or Arcade Systems Complete, for their approved core dependencies under `_Arcade/cores/`. No STG RBF records are added. Coin-Op source authority, including the CAVE 68000 reservation, remains unchanged. All other new core candidates remain deferred.

Soukyugurentai's old tracked TATE destination becomes obsolete. Normal Downloader reconciliation follows deletion preferences and other-database ownership protection. If deletion is disabled, a stale TATE copy may remain until the user chooses to remove it. No cleanup script, directory deletion or change to user files is introduced.

## Verification and hardware acceptance

Automated checks cover identity, orientation, source bytes and URLs, alternatives, core dependencies, exact union, unrelated inventory preservation, deterministic builds and publication integrity. Test and publication results are recorded in the change review.

Physical MiSTer Update All, launch, display, controls, performance and save behavior still need acceptance testing. CV1000 stays experimental. The system-wide Medal Mahjong touchscreen, hopper and service/coin control limitation remains documented; that game is not selected here. No hardware acceptance is claimed from database validation.
