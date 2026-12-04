# Documentation consistency review

Review date: December 3, 2026. Baseline: `8fce53d`, including merged PR 43. This is a documentation and documentation-validation change only.

## What changed

- Current Arcade Systems guidance distinguishes standalone Coin-Op, individual hardware families, CPS1/CPS Dash and JTCORES CPS2/CPS3. It explains included RBFs, preserved release filtering and original account/device authorization.
- Module guides no longer claim that included cores need another subscription. KONAMI PRE-GX is described as Managed, and Reserve documentation no longer lists the promoted Namco systems. Missing SEIBU SEI-8608 and TAITO A54 READMEs were added.
- Complete and Pinedra enrollment instructions describe the delivered root drop-in and next-run discovery. Official Pinedra still owns every Pinedra installation file; users execute setup themselves.
- The architecture guide describes the existing protected scheduled-publication PR workflow, native path exceptions and documented Model-family core destination names. The build guide distinguishes direct upstream arcade payloads from the approved native runtime containers/helpers.
- Current source authority, status and RBF counts live in the [catalog facts](available-modules.md#source-and-core-records). Complete totals live in [one checked table](available-modules.md#complete-inventory), rather than being copied into unrelated operating guides.
- Historical inspections have a dated status note and current-reference link. Original bodies, tables, revisions, test evidence and compatibility/rollback conclusions were retained. Their words “current” and “live” describe the original inspection, not today's installation.

## Validation protection

The existing documentation checker now compares stable data tables with module configurations, registry classifications and expanded published records. It reports incorrect authorities, status, RBF counts, Complete counts, missing/renamed/duplicate module facts, current subscription URLs and installer ownership/activation. Module README headings and presence are checked. Existing catalog, system grouping and internal-link checks remain in place. These checks do not rewrite documents or infer gameplay support from an inventory.

Arbitrary prose still requires human review. Historical inventories are not rewritten or compared against today's inventory. Current installation examples are checked separately from explicitly marked historical reports.

## Separate development and hardware work

- The optional MVC2 Unlock All helper has a reported MiSTer filesystem-check rejection. Its cause still needs device diagnostics. No helper, runtime or filesystem behavior is changed here.
- Physical game loading, account/device authorization, FX1B settings and rollback, native setup/startup, peripherals, audio/video and all-fighters availability remain hardware acceptance work. Metadata and regression tests do not establish those results.
- The original navigation-migration report does not record an inspection date; its status note says so rather than inventing one.

## Reviewed documentation

All tracked main documentation and module READMEs were read or checked against their structured source records. Generated STG matrix tables were checked through their existing canonical-parity audits. The unrelated untracked `docs/sony-zn-hardware-uat.md` was preserved and is not part of this change.

| Document | Review result |
|---|---|
| [README.md](../README.md) | Current guidance corrected |
| [docs/alternatives-audit.md](alternatives-audit.md) | Historical status note; original evidence retained |
| [docs/arcade-stg-collections.md](arcade-stg-collections.md) | Reviewed against current records; retained |
| [docs/arcade-stg-master.md](arcade-stg-master.md) | Reviewed against current records; retained |
| [docs/arcade-stg-matrix.md](arcade-stg-matrix.md) | Reviewed against current records; retained |
| [docs/arcade-systems-architecture.md](arcade-systems-architecture.md) | Current guidance corrected |
| [docs/arcade-systems.md](arcade-systems.md) | Current guidance corrected |
| [docs/available-modules.md](available-modules.md) | Current guidance corrected |
| [docs/cps-dash-migration.md](cps-dash-migration.md) | Reviewed against current records; retained |
| [docs/cps-inspection.md](cps-inspection.md) | Historical status note; original evidence retained |
| [docs/cps1-migration.md](cps1-migration.md) | Historical status note; original evidence retained |
| [docs/derived-filter-policy.md](derived-filter-policy.md) | Current guidance corrected |
| [docs/managed-core-dependencies.md](managed-core-dependencies.md) | Historical status note; original evidence retained |
| [docs/meatcores-inspection.md](meatcores-inspection.md) | Historical status note; original evidence retained |
| [docs/midway-release-audit.md](midway-release-audit.md) | Reviewed against current records; retained |
| [docs/naomi-pinedra-audit.md](naomi-pinedra-audit.md) | Historical status note; original evidence retained |
| [docs/naomi-pinedra.md](naomi-pinedra.md) | Current guidance corrected |
| [docs/navigation-migration.md](navigation-migration.md) | Historical status note; original evidence retained |
| [docs/next-batch-inspection.md](next-batch-inspection.md) | Historical status note; original evidence retained |
| [docs/pgm-inspection.md](pgm-inspection.md) | Reviewed against current records; retained |
| [docs/pgm-presentation.md](pgm-presentation.md) | Reviewed against current records; retained |
| [docs/phase-1.md](phase-1.md) | Historical status note; original evidence retained |
| [docs/pinedra-final-cleanup.md](pinedra-final-cleanup.md) | Historical status note; original evidence retained |
| [docs/pinedra-subscription-registration.md](pinedra-subscription-registration.md) | Reviewed against current records; retained |
| [docs/repository-modules.md](repository-modules.md) | Historical status note; original evidence retained |
| [docs/sega-model1-inspection.md](sega-model1-inspection.md) | Reviewed against current records; retained |
| [docs/sega-model2bc-inspection.md](sega-model2bc-inspection.md) | Historical status note; original evidence retained |
| [docs/software-verification.md](software-verification.md) | Current guidance corrected |
| [docs/sony-zn-complete-inspection.md](sony-zn-complete-inspection.md) | Historical status note; original evidence retained |
| [docs/sony-zn-fx1b-compatibility.md](sony-zn-fx1b-compatibility.md) | Historical status note; original evidence retained |
| [docs/sony-zn-unified-integration.md](sony-zn-unified-integration.md) | Historical status note; original evidence retained |
| [docs/stv-inspection.md](stv-inspection.md) | Historical status note; original evidence retained |
| [docs/stv-retired-updater-inspection.md](stv-retired-updater-inspection.md) | Reviewed against current records; retained |
| [docs/taito-f2-inspection.md](taito-f2-inspection.md) | Historical status note; original evidence retained |
| [docs/taito-f3-alternatives.md](taito-f3-alternatives.md) | Reviewed against current records; retained |
| [docs/taito-f3-inspection.md](taito-f3-inspection.md) | Historical status note; original evidence retained |
| [docs/xelanotpu-namco-inspection.md](xelanotpu-namco-inspection.md) | Historical status note; original evidence retained |
| [modules/acclaim-zn/README.md](../modules/acclaim-zn/README.md) | Reviewed against current records; retained |
| [modules/arcade-stg-complete/README.md](../modules/arcade-stg-complete/README.md) | Reviewed against current records; retained |
| [modules/arcade-stg-tate/README.md](../modules/arcade-stg-tate/README.md) | Reviewed against current records; retained |
| [modules/arcade-stg-yoko/README.md](../modules/arcade-stg-yoko/README.md) | Reviewed against current records; retained |
| [modules/arcade-systems-complete/README.md](../modules/arcade-systems-complete/README.md) | Current guidance corrected |
| [modules/arcade-systems-reserve/README.md](../modules/arcade-systems-reserve/README.md) | Current guidance corrected |
| [modules/atari-system1/README.md](../modules/atari-system1/README.md) | Reviewed against current records; retained |
| [modules/atari-system2/README.md](../modules/atari-system2/README.md) | Reviewed against current records; retained |
| [modules/atlus-zn/README.md](../modules/atlus-zn/README.md) | Reviewed against current records; retained |
| [modules/banpresto-bp964-bp965/README.md](../modules/banpresto-bp964-bp965/README.md) | Reviewed against current records; retained |
| [modules/capcom-cps1/README.md](../modules/capcom-cps1/README.md) | Reviewed against current records; retained |
| [modules/capcom-cps15/README.md](../modules/capcom-cps15/README.md) | Reviewed against current records; retained |
| [modules/capcom-cps2/README.md](../modules/capcom-cps2/README.md) | Current guidance corrected |
| [modules/capcom-cps3/README.md](../modules/capcom-cps3/README.md) | Current guidance corrected |
| [modules/capcom-zn1/README.md](../modules/capcom-zn1/README.md) | Reviewed against current records; retained |
| [modules/capcom-zn2/README.md](../modules/capcom-zn2/README.md) | Reviewed against current records; retained |
| [modules/coinop-collection/README.md](../modules/coinop-collection/README.md) | Current guidance corrected |
| [modules/coinop-data-east-deco-16/README.md](../modules/coinop-data-east-deco-16/README.md) | Reviewed against current records; retained |
| [modules/coinop-data-east-deco-32/README.md](../modules/coinop-data-east-deco-32/README.md) | Reviewed against current records; retained |
| [modules/coinop-data-east-deco-8/README.md](../modules/coinop-data-east-deco-8/README.md) | Reviewed against current records; retained |
| [modules/coinop-eighting-raizing/README.md](../modules/coinop-eighting-raizing/README.md) | Reviewed against current records; retained |
| [modules/coinop-jaleco-mega-system-1/README.md](../modules/coinop-jaleco-mega-system-1/README.md) | Reviewed against current records; retained |
| [modules/coinop-konami-pre-gx/README.md](../modules/coinop-konami-pre-gx/README.md) | Current guidance corrected |
| [modules/coinop-konami-tmnt2-based/README.md](../modules/coinop-konami-tmnt2-based/README.md) | Current guidance corrected |
| [modules/coinop-konami-xexex-based/README.md](../modules/coinop-konami-xexex-based/README.md) | Current guidance corrected |
| [modules/coinop-midway-t-unit/README.md](../modules/coinop-midway-t-unit/README.md) | Reviewed against current records; retained |
| [modules/coinop-midway-y-unit/README.md](../modules/coinop-midway-y-unit/README.md) | Reviewed against current records; retained |
| [modules/coinop-midway-z-unit/README.md](../modules/coinop-midway-z-unit/README.md) | Reviewed against current records; retained |
| [modules/coinop-nichibutsu-terra-cresta/README.md](../modules/coinop-nichibutsu-terra-cresta/README.md) | Reviewed against current records; retained |
| [modules/coinop-nichibutsu-terra-force/README.md](../modules/coinop-nichibutsu-terra-force/README.md) | Reviewed against current records; retained |
| [modules/coinop-nmk16/README.md](../modules/coinop-nmk16/README.md) | Reviewed against current records; retained |
| [modules/coinop-seibu-sei-8608/README.md](../modules/coinop-seibu-sei-8608/README.md) | Added missing published-module guide |
| [modules/coinop-snk-68000/README.md](../modules/coinop-snk-68000/README.md) | Reviewed against current records; retained |
| [modules/coinop-snk-alpha-68k/README.md](../modules/coinop-snk-alpha-68k/README.md) | Reviewed against current records; retained |
| [modules/coinop-taito-a54/README.md](../modules/coinop-taito-a54/README.md) | Added missing published-module guide |
| [modules/coinop-taito-a78/README.md](../modules/coinop-taito-a78/README.md) | Reviewed against current records; retained |
| [modules/coinop-taito-a85/README.md](../modules/coinop-taito-a85/README.md) | Reviewed against current records; retained |
| [modules/coinop-technos-ta-0015/README.md](../modules/coinop-technos-ta-0015/README.md) | Reviewed against current records; retained |
| [modules/coinop-toaplan-1/README.md](../modules/coinop-toaplan-1/README.md) | Reviewed against current records; retained |
| [modules/coinop-toaplan-2/README.md](../modules/coinop-toaplan-2/README.md) | Reviewed against current records; retained |
| [modules/coinop-toaplan-min16-02/README.md](../modules/coinop-toaplan-min16-02/README.md) | Reviewed against current records; retained |
| [modules/irem-m107/README.md](../modules/irem-m107/README.md) | Current guidance corrected |
| [modules/irem-m62/README.md](../modules/irem-m62/README.md) | Reviewed against current records; retained |
| [modules/irem-m72/README.md](../modules/irem-m72/README.md) | Reviewed against current records; retained |
| [modules/irem-m90/README.md](../modules/irem-m90/README.md) | Reviewed against current records; retained |
| [modules/irem-m92/README.md](../modules/irem-m92/README.md) | Reviewed against current records; retained |
| [modules/konami-gq/README.md](../modules/konami-gq/README.md) | Reviewed against current records; retained |
| [modules/konami-gv/README.md](../modules/konami-gv/README.md) | Reviewed against current records; retained |
| [modules/metro-zn/README.md](../modules/metro-zn/README.md) | Reviewed against current records; retained |
| [modules/namco-super-system22/README.md](../modules/namco-super-system22/README.md) | Current guidance corrected |
| [modules/namco-system11/README.md](../modules/namco-system11/README.md) | Reviewed against current records; retained |
| [modules/namco-system12/README.md](../modules/namco-system12/README.md) | Current guidance corrected |
| [modules/namco-system21/README.md](../modules/namco-system21/README.md) | Current guidance corrected |
| [modules/namco-system22/README.md](../modules/namco-system22/README.md) | Current guidance corrected |
| [modules/naomi-cvs2/README.md](../modules/naomi-cvs2/README.md) | Reviewed against current records; retained |
| [modules/naomi-mvc2/README.md](../modules/naomi-mvc2/README.md) | Current guidance corrected |
| [modules/pgm-ezio-arcade-systems/README.md](../modules/pgm-ezio-arcade-systems/README.md) | Reviewed against current records; retained |
| [modules/pgm-ezio/README.md](../modules/pgm-ezio/README.md) | Reviewed against current records; retained |
| [modules/pinedra-gpu/README.md](../modules/pinedra-gpu/README.md) | Current guidance corrected |
| [modules/psikyo-sh2/README.md](../modules/psikyo-sh2/README.md) | Current guidance corrected |
| [modules/psikyo/README.md](../modules/psikyo/README.md) | Current guidance corrected |
| [modules/raizing-zn/README.md](../modules/raizing-zn/README.md) | Reviewed against current records; retained |
| [modules/sega-model1/README.md](../modules/sega-model1/README.md) | Reviewed against current records; retained |
| [modules/sega-model2/README.md](../modules/sega-model2/README.md) | Reviewed against current records; retained |
| [modules/sega-model2a/README.md](../modules/sega-model2a/README.md) | Reviewed against current records; retained |
| [modules/sega-model2b/README.md](../modules/sega-model2b/README.md) | Reviewed against current records; retained |
| [modules/sega-model2c/README.md](../modules/sega-model2c/README.md) | Reviewed against current records; retained |
| [modules/sega-stv/README.md](../modules/sega-stv/README.md) | Current guidance corrected |
| [modules/sega-system1/README.md](../modules/sega-system1/README.md) | Current guidance corrected |
| [modules/sega-system16/README.md](../modules/sega-system16/README.md) | Reviewed against current records; retained |
| [modules/sega-system18/README.md](../modules/sega-system18/README.md) | Reviewed against current records; retained |
| [modules/sega-system32-multi/README.md](../modules/sega-system32-multi/README.md) | Reviewed against current records; retained |
| [modules/sega-system32/README.md](../modules/sega-system32/README.md) | Reviewed against current records; retained |
| [modules/sega-xboard/README.md](../modules/sega-xboard/README.md) | Reviewed against current records; retained |
| [modules/seibu-spi/README.md](../modules/seibu-spi/README.md) | Reviewed against current records; retained |
| [modules/ssv/README.md](../modules/ssv/README.md) | Reviewed against current records; retained |
| [modules/taito-asuka/README.md](../modules/taito-asuka/README.md) | Current guidance corrected |
| [modules/taito-f2/README.md](../modules/taito-f2/README.md) | Current guidance corrected |
| [modules/taito-f3/README.md](../modules/taito-f3/README.md) | Reviewed against current records; retained |
| [modules/taito-fx1a/README.md](../modules/taito-fx1a/README.md) | Reviewed against current records; retained |
| [modules/taito-fx1b/README.md](../modules/taito-fx1b/README.md) | Reviewed against current records; retained |
| [modules/taito-gnet/README.md](../modules/taito-gnet/README.md) | Reviewed against current records; retained |
| [modules/taito-system-sj/README.md](../modules/taito-system-sj/README.md) | Current guidance corrected |
| [modules/technosoft/README.md](../modules/technosoft/README.md) | Reviewed against current records; retained |
| [modules/tecmo-video-system-zn/README.md](../modules/tecmo-video-system-zn/README.md) | Reviewed against current records; retained |
| [modules/time-warner-zn/README.md](../modules/time-warner-zn/README.md) | Reviewed against current records; retained |

## Verification record

Full regression, all eleven repository audits, documentation/encoding checks and byte-for-byte distribution protection are required for delivery. Final counts and hosted results are recorded in the PR. The baseline digest inventory is kept outside the repository during the review so this documentation task does not alter canonical data or create a frozen runtime fixture.
