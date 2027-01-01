# Arcade STG collections

Three independent subscriptions use the maintained master and approved source authorities. The current 235-row master includes the approved F3, Hyper Duel and CV1000 / SKNS / ST-V updates. All three views use the same maintained master. TATE selects vertical titles, YOKO selects horizontal titles, and Complete selects the verified union. The master is a historical reference, not a claim that every title has a compatible MiSTer implementation.

| Collection | Destination | Coverage |
|---|---|---|
| TATE | `_Arcade/_Arcade STG (TATE)/` | [TATE report](../dist/arcade-stg-tate/coverage.md) |
| YOKO | `_Arcade/_Arcade STG (YOKO)/` | [YOKO report](../dist/arcade-stg-yoko/coverage.md) |
| Complete | `_Arcade/_Arcade STG (Complete)/` | [Complete report](../dist/arcade-stg-complete/coverage.md) |

Each report and adjacent `matches.json` lists every master row for that view, including unavailable and held titles. YOKO availability uses VERIFIED, NEEDS VALIDATION and BLOCKED. A possible subtitle match is a review diagnostic only; it never creates an alias or selects a title. Possible subtitle mappings remain excluded pending explicit review. Versioned expansions preserve the historical master. The latest update adds nine rows and corrects only Soukyugurentai from TATE to YOKO.

## Source and ownership rules

The F3 integration refreshes only F3 records in the existing pinned inventories. Selected public MRA bytes are fetched from their unchanged authoritative URLs or archives and verified against source hashes and sizes. Manifests retain source revisions, original defaults, tag dictionaries and core inventories. Restricted or unrelated payload evidence is omitted.

Existing authority reservations still apply, including Black Heart and Coin-Op CAVE 68000. CV1000 Hybrid and SKNS Reserve / Assets are explicit maintainer-approved STG exceptions, limited to the listed shooters. Other new cores and replacement implementations require approval. No fallback implementation is substituted to increase counts. A primary is eligible only when its source default and required implementation permit it; restricted alternatives hold the family. Source tag terms, alias relationships, licensing references and archive member identities remain unchanged.

Primaries appear directly in each collection folder. Recursive alternatives retain their source hierarchy. Identical records may deduplicate; conflicting case-insensitive destinations fail. Each database has a separate ID and ownership store. No STG view enters Arcade Systems Complete or owns executable cores. Keep the relevant upstream subscriptions enabled; cores remain at `_Arcade/cores/`.

Choose STG Complete or the individual orientations to avoid unnecessary duplicates. All three work independently and use the existing scheduled updater. Existing installation commands are in the [README](../README.md#installation-commands).

## Verification

Run `python tools/audit_stg_collection.py` for all three views, or add `--module` for one. Run the normal full regression suite and distribution, filter, alternatives, master, catalog, documentation and encoding audits. Repeat builds must be unchanged. The existing five-title/20-percent inventory-loss guard runs independently for every view and prevents writes on a large unexpected loss.

Historical master versions and expansion evidence remain available. The current update preserves row order, appends nine approved rows and changes only Soukyugurentai's orientation and TATE type among existing rows. Other title values, source authorities and matched inventories remain unchanged. Physical MiSTer game launch, external ROM lookup, display/peripheral compatibility and account/device authorization still need hardware validation. No playable-game guarantee is made from metadata checks alone.

## TAITO F3

The [F3 inspection](taito-f3-inspection.md) records five verified shooter identities and the approved versioned expansion. Gekirindan, RayForce / Gunlock, Grid Seeker and Twin Cobra II enter TATE; Darius Gaiden enters YOKO. Complete includes all five. Keep MeatCores enabled for the upstream-owned F3 core.

F3 destination alternatives use `_alternatives/`; source paths and URLs stay unchanged. Other systems retain their existing paths. See [F3 correction and cleanup](taito-f3-alternatives.md).

## Hyper Duel

The [Hyper Duel curation correction](hyper-duel-stg.md) adds one official MiSTer primary and its Set 2 alternative to YOKO and Complete. The TECHNOSOFT module and original hyprduel core ownership remain unchanged. Magical Error wo Sagase is excluded from STG. That earlier correction left TATE unchanged. The later approved refresh below updates all three views. CAVE 68000 and Ikaruga remain deferred.

## CV1000, SKNS and ST-V refresh

The [versioned approval](../data/stg-master-expansions/cv1000-skns-stv.json) records the exact master additions and orientation correction. [Integration and verification](stg-cv1000-skns-stv.md) lists the selected titles, dependencies and before/after coverage.

CV1000 contributes ten TATE and three YOKO primaries from the approved experimental Managed / Hybrid system. SKNS contributes Cyvern and Sengeki Striker through its approved Reserve / Assets implementation, without graduating SKNS. These reuse the existing system manifests, payload URLs and primary/alternative relationships.

ST-V uses the established official MiSTer source. Radiant Silvergun, Cotton 2, Cotton Boomerang and Guardian Force enter YOKO. Soukyugurentai / Terra Diver moves from TATE to YOKO. Shienryu remains TATE. The current upstream ST-V alternatives belong to other games; none are assigned to these shooters.

Use the relevant system subscriptions or Arcade Systems Complete for required cores. STG owns only MRAs. Normal Downloader reconciliation retires the previously tracked Soukyugurentai TATE record according to the user's deletion preferences. With deletion disabled, that old tracked copy may remain; no custom cleanup or deletion of user files is performed.
