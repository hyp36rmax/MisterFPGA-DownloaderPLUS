# Dedicated Coin-Op December refresh evidence

The authoritative December database and original CPS MRA evidence are reused from `../coinop-cps15-2026-12-02/`; they are not duplicated here. `previous.json.zip` preserves the prior standalone database metadata. No executable, ROM, BIOS or key payloads are stored in this fixture.

`comparison.json` records exact added, removed and retained paths, effective-source differences, semantic tag comparisons and default-filter eligibility. `payload-verification.json` records hash, size and SHA-256 checks of all 526 current upstream files and 56 older pinned shared cores. The paired cores matched SHA-256 despite differing immutable commit URLs. Downloads were transient.

`protected-files.json` preserves SHA-256 fingerprints of all 191 unrelated published files at the refresh baseline. `provenance.json` pins the database/release revisions and original Downloader source hashes. The two unmodified `.source` files come from MiSTer-devel/Downloader_MiSTer at the recorded revision and retain their GPL notices; `DOWNLOADER-LICENSE` accompanies them. Tests execute their original filter precedence and path duplicate-suppression methods. Existing pinned cleanup fixtures exercise original Downloader retirement and shared-owner protection.

Functional upstream classifications remain unchanged, including `coinop-collection-alpha` and `coinop-collection-beta`. Their presence in source metadata and focused access-policy tests is required for exact preservation.

See [refresh verification](../../../docs/coinop-collection-december-refresh.md).
