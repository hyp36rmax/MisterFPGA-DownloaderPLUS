# Arcade Systems architecture

The module registry in `modules/arcade-systems.json` approves each contributor, its destinations, authority, state and existing core ownership. Complete discovers eligible entries; it has no second system inventory. Conventional arcade MRAs stay within their approved navigation roots. Native NAOMI contributions have the existing explicit runtime-path exceptions. Standalone Coin-Op and PGM are excluded. The registry enables standard-location core records for Managed modules so each can install its required downloadable dependencies. Developer source authority remains unchanged; file claims may be shared safely across subscriptions.

Coin-Op family mapping resides in `modules/coinop-families.json`. Selection uses reviewed implementation classifications, never filenames or publisher guesses. Core/MRA tag aliases are explicit. MRA hashes, sizes and loader references are verified against authoritative metadata. Every public Coin-Op Arcade MRA with a reviewed hardware-family classification enters its managed view. Ordinary family defaults expose the selected inventory while retaining upstream tags. CPS1 and CPS1.5 explicitly preserve the original source filter, including excluded records and authorization requirements; Complete keeps its separate established filter. A confirmed released MiSTer core/MRA pair outside the public database qualifies for Reserve guidance only. Reviewed outside-database release inventories may also establish a confirmed compatible MiSTer core/MRA pair; only guidance is distributed in that state. Release announcements without a verified compatible MRA inventory, roadmap entries and Pocket-only releases do not qualify. Without a confirmed pair, nothing is installed. Unknown public classifications stop family publication until mapped or explicitly recorded in `modules/coinop-unresolved.json`; they remain available under the standalone Coin-Op contract. A classification disappearing or becoming ambiguous fails closed.

Ordinary authoritative content changes flow automatically through known classifications. Coin-Op source groups share one fetched database and one verified reference inventory. PGM shares its existing source normalization. A guidance-only Coin-Op module promotes in place when upstream public eligibility changes; a state transition is reported without changing the destination. General Reserve promotion requires an explicitly approved source in the registry. PGM/PGM2 retain Ezio authority, and reserved Coin-Op families never fall back to another implementation.

Complete reconciles source-local tag IDs while preserving alias groups. Incompatible alias groups fail. Payload collisions compare hashes, sizes, effective URLs and all applicable record metadata. Identical compatible records deduplicate; conflicting records fail with source/module details. Shared structural folder records retain the union of their contributed tag associations, while other folder metadata must agree. Selective archive descriptors preserve archive URLs, hashes, sizes, member paths and extraction policy; their IDs are namespaced and tag IDs reconciled.

Every intended contributor is independently verified before merging. Missing or invalid contributors cannot be skipped. Complete publication follows source-group success in the hosted workflow. An unsuccessful group blocks Complete while unrelated valid groups may publish. Complete retains its own verified contributor snapshot, allowing last-good aggregate verification even after individual modules update. An explicit registry exclusion is applied during the next successful aggregate build.

Reserve owns only `_READ ME.txt`. Guidance is constructed from declarative system metadata. Generation never enumerates MiSTer directories or acquires ownership of arbitrary user files. Promotion uses the same canonical destination and normal Downloader ownership semantics; there is no custom file migration or cleanup.

Run `python tools/audit_coinop_coverage.py`, `python tools/audit_arcade_systems.py`, `python tools/audit_filters.py`, `python tools/audit_alternatives.py`, `python tools/verify_dist.py` and the full test suite before publication. Identical inputs must produce an identical packaged database and a no-change repeat build.

## Synchronization and safeguards

GitHub Actions checks upstream every six hours and supports **Actions → Update databases → Run workflow**. Scheduled runs happen on the default branch; manual publishing runs also require that branch. Actions must be enabled. GitHub scheduling may be delayed. Forks may need to enable scheduled workflows explicitly.

The current workflow runs one validated publication cycle through `tools/scheduled_update.py`. Source groups build against their approved inputs; failures retain last-good artifacts and prevent an invalid Complete build. A protected publication branch and PR carry the validated `dist/` changes. The workflow waits for hosted validation and enables normal protected auto-merge only for its scheduled publication PR. It does not push generated updates directly to `main`. See the [workflow](../.github/workflows/update-databases.yml). Database and pinned source timestamps are preserved; fetch time is not written into manifests.

Unknown fields or versions, duplicate JSON keys, unexpected archive members, malformed hashes/tags, unsafe paths, double prefixes, destination collisions, changed effective sources, or unexplained metadata differences stop the run. Explicit upstream file URLs are a supported schema variation. Counts and tag IDs are inspected dynamically, not fixed in the builder. New schema features require review before support is added; unknown fields are never silently discarded.

All build validation completes before local output replacement. A failed validation leaves that module's previous files intact. Publication requires build, distribution and ownership checks to pass. Conflicting destinations block the batch. The existing publication workflow checks branch state and uses the protected PR path; it does not bypass branch protection.

`verify_dist.py` checks artifact/manifest integrity and cross-module destinations without networking. For repository modules it also reconstructs the normalized source database from the verified inventory and compares every field. Live payload reachability and bytes are verified by the builder. Selected database manifests retain the authoritative metadata snapshot so offline verification can repeat tag selection and compare every selected field. For database-source modules the full upstream-versus-generated proof is performed by the builder and `validate.py`.

## Framework layout and future modules

```text
modules/<module>/module.json       upstream URL, IDs, policy version
modules/<module>/transforms.py     supported schema and destination policy
modules/<module>/README.md         module behavior and exceptions
tools/common/database.py           strict IO, fetch, packaging, atomic writes
tools/common/engine.py             discovery, transform, structural comparison
tools/common/repository.py         shared repository adapter and navigation policy
tools/common/selection.py          declarative tagged database selection
tools/common/archives.py           verified indexes and selective archive projection
tools/build.py                     build entry point
tools/validate.py                  independent upstream/output comparison
tools/verify_dist.py               distribution integrity check
tools/audit_alternatives.py        recursive navigation parity audit (offline/live)
tests/                            offline acceptance and safety tests
dist/<module>/                    independently consumable artifacts
.github/workflows/                validation and synchronization
```

Database modules use `module.json`, `validate_schema(database, config)`, and `destination(path, category)`. Repository modules use declarative `source_mode: repository` configuration and the shared adapter, without per-module scripts. Each derived ID must be unique and permanent. Add module tests and documentation. `--all` builds all modules locally; `--list-modules` supplies the independent automation matrix. Policies requiring changes beyond the engine's explicit allowlist need a separately reviewed extension rather than broadening Coin-Op's rules. Repository discovery is bounded to complete trees and payloads up to 16 MiB each; larger files or Git LFS require a reviewed policy extension.

See [Phase 1 evidence](phase-1.md) and [software acceptance](software-verification.md).

Database transformation remains the default. Direct repository generation is permitted for repositories owned by this project's maintainer, or when explicitly requested for another repository. Current repository-backed modules declare their source policy explicitly. External repositories require `allow_external_repository` authorization; current configurations, not historical module counts, determine the approved set.

## Independent STG collections

TATE, YOKO and STG Complete share the existing collection matcher, approved sources and deterministic packaging. Each owns a separate navigation root and database ID, outside the Arcade Systems registry and Complete aggregation. No hardware module or Reserve ownership changes. See [STG collection rules](arcade-stg-collections.md).

## TAITO F3

F3 uses the existing MeatCores tagged database selector with required original core records included at `_Arcade/cores/`. The source parsers accept `_alternative` and `_alternatives`. F3 alone maps its destination alternative root to `_alternatives`; upstream source paths and URLs retain their original spelling. The F3 integration uses scoped source-snapshot inputs to retain all non-F3 records. No source authority, subscription identity or downloader mechanism changes. See [F3 verification](taito-f3-inspection.md).

## XelaNotPu Namco database

NAMCO SYSTEM 12/21/22 and SUPER SYSTEM 22 use the existing tagged database selector with required original core records included at `_Arcade/cores/` and normal Complete aggregation. `collection_scope: excluded` marks this hardware-only approval; the existing closed STG authority set and all collection snapshots stay unchanged. Unknown collection scope values still fail validation, and a new unreviewed authority without explicit exclusion still fails STG approval checks. The inline payloads are upstream-declared pause-credit images with verified dimensions, byte counts and load addresses. They remain untouched inside original MRAs. See [source review](xelanotpu-namco-inspection.md).

## Sega Model CRT destinations

The public release selector retains original source snapshots. Only Model 1 core installation naming and Model 1/2/2A CRT destination paths differ from upstream paths. CRT alternatives must have a standard partner with the same core and set identity; destination collisions fail closed. Model 2/2A cores and STG source views remain unchanged. See the [migration review](sega-model1-inspection.md).

## Unified ZN database selection

The twelve reviewed ZN-family groups use XelaNotPu database selection with original required core records. Required core fingerprints and reviewed MRA counts fail closed on source changes. STG approvals retain their historical repository scopes; the shared database gains no collection authority. See [source verification and deployment limits](sony-zn-unified-integration.md).

## Required core installation

Complete and individual Managed subscriptions declare the original downloadable cores their MRAs need. Files stay under `_Arcade/cores/` and download directly from the source authority. Identical hash/size/URL records can be shared across subscriptions; conflicting records stop validation. Core bytes are neither mirrored nor rebuilt. Approved Model 1/2B/2C installation filenames follow their documented upstream naming rules. STG and G-NET policies remain unchanged. See the [current source and core records](available-modules.md#source-and-core-records).

## Model 2B/2C release selection

The Managed `sega-model2b` and `sega-model2c` modules use alphanu1’s approved `model2a` release directory through the existing public-distribution selector. Original MRA references isolate each hardware family; CRT pairs install under `_alternatives/`. Their original dated core URLs install as `_Arcade/cores/Model2B.rbf` and `_Arcade/cores/Model2C.rbf`. Complete includes the same required executable records through the registry. Existing Model 1/2/2A artifacts and STG inputs remain unchanged. These hardware approvals do not expand STG collection authority.

See the [source inspection, inventories and requirements](sega-model2bc-inspection.md) and the individual [Model 2B](../modules/sega-model2b/README.md) and [Model 2C](../modules/sega-model2c/README.md) subscription instructions. Fresh installation, game launching, controls and CRT configurations still require physical MiSTer UAT.

## SEGA NAOMI native experiences in Complete

Complete includes `pinedra-gpu`, `naomi-mvc2` and `naomi-cvs2` through the same registry and aggregation path as individual systems. Native executables, original `_Other` launchers, setup scripts, verified runtime archives and individual Arcade MGL shortcuts keep their standalone destinations and source identities. `_SEGA NAOMI` contains only the MVC2/CVS2 direct launchers, not a Pinedra Collection menu entry. A narrow native-path exception preserves the boundaries for conventional contributors.

Pinedra binaries remain owned by the official `pinedra_gpu` subscription. Complete installs no Pinedra registration helper or GPU binaries. Complete and `pinedra-gpu` carry only the root `downloader_pinedra_gpu.ini` enrollment record with `overwrite: false`. The next Downloader run discovers the official subscription. Users run the original setup processes explicitly. MVC2 configuration remains user-owned; the optional `downloaderplus_mvc2_setup_unlock_all` adds `unlock = all` only when absent. No installation scripts run automatically. STG and G-NET are unchanged. See the [NAOMI installation guide](naomi-pinedra.md) for setup and outstanding hardware validation.

## Approved supplemental assets

CV1000 is Managed / Hybrid, with the explicit direct ika-musume core exception. SKNS remains Reserve / Assets. Both use the existing builder, registry and Complete merger. Approved public payloads are checksum-verified before generation; private staging is not a runtime dependency. Main coverage changes trigger review of selection, full equivalence and independent graduation. License notices and SKNS corresponding source accompany the public release and install through ordinary managed records. See [the source and delivery report](cv1000-skns-assets.md).

Native expansion: unified NAOMI includes CVS / Pro and DOA2 alongside MVC2/CVS2. `namco-system246` adds the original CFJ Arcade launcher and native ARM runtime to Complete. This is a game port, not a general-purpose System 246 FPGA core. All GPU payloads remain owned by the official Pinedra database. See the [native release report](native-runtime-expansion.md).
