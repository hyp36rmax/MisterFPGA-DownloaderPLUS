"""Publication gates and source precedence use neutral synthetic payloads only."""
import copy
import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from tools.common import asset_sources as assets
from tools.common.arcade_systems import ROOT, registry, merge_complete
from tools.common.database import ValidationError, package, canonical_json

PLAN = json.loads((ROOT / "data/asset-module-review.json").read_text(encoding="utf-8"))


def mra(game="sample", core="ikacore_CV1k", title="Sample", crc="12345678", extra=""):
    return (f'<misterromdescription><name>{title}</name><setname>{game}</setname><rbf>{core}</rbf>'
            f'<rom index="0" zip="sample.zip"><part name="sample.bin" crc="{crc}"/></rom>{extra}'
            '</misterromdescription>').encode()


def entry(path, payload, category="primary"):
    return {"path": path, "size": len(payload), "sha256": hashlib.sha256(payload).hexdigest(),
            "md5": hashlib.md5(payload).hexdigest(),
            "git_blob_sha1": hashlib.sha1(b"blob " + str(len(payload)).encode() + b"\0" + payload).hexdigest(),
            "setname": "sample", "category": category, "redistribution_eligible": True,
            "license": "synthetic-test-only", "public_url": assets.PUBLIC_ASSETS_PREFIX + "test/" + Path(path).name}


def fixture(index=0, authorized=True):
    config = copy.deepcopy(PLAN["modules"][index])
    payload = mra(core=config["core_reference"])
    records = [entry("Sample.mra", payload)]
    records[0]["payload"] = payload
    if index:
        core = b"synthetic core fixture"
        records.append({**entry("core/Arcade-SKNS_20260918.rbf", core, "core"), "payload": core})
    else:
        core = b"synthetic upstream core fixture"
        config["provenance"]["core"].update(size=len(core), sha256=hashlib.sha256(core).hexdigest(), md5=hashlib.md5(core).hexdigest())
    config.update(expected_primary_mras=1, expected_alternatives=0)
    manifest = config["provenance"]
    manifest.update(primary_mra_count=1, alternative_mra_count=0,
                    files=[{k: v for k, v in record.items() if k != "payload"} for record in records])
    manifest["redistribution"] = {"status": "authorized" if authorized else "pending-review",
                                  "reviewed_by": "synthetic-test-review", "notices": ["synthetic fixture notice"],
                                  "corresponding_source": manifest["repository"] + "/tree/" + manifest["commit"]}
    urls = {record["public_url"]: record["payload"] for record in records}
    if not index:urls[manifest["core"]["url"]] = core
    return config, records, urls


class PrecedenceTests(unittest.TestCase):
    def test_destination_collision_main_wins(self):
        main = {"path": "Sample.mra", "payload": mra(crc="11111111"), "url": "original"}
        selected, suppressed = assets.main_first([main], [{"path": "Sample.mra", "payload": mra(crc="22222222")}])
        self.assertEqual(selected[0]["payload"], main["payload"])
        self.assertEqual(selected[0]["url"], "original")
        self.assertEqual(suppressed[0]["reason"], "destination")

    def test_identical_checksum_main_wins(self):
        _, suppressed = assets.main_first([{"path": "Main.mra", "payload": mra()}], [{"path": "Other.mra", "payload": mra()}])
        self.assertEqual(suppressed[0]["reason"], "checksum")

    def test_different_display_name_equivalent_runtime(self):
        _, suppressed = assets.main_first([{"path": "Main.mra", "payload": mra(title="Main")}], [{"path": "Other.mra", "payload": mra(title="Other")}])
        self.assertEqual(suppressed[0]["reason"], "equivalent-runtime")

    def test_region_revision_and_core_differences_remain(self):
        main = [{"path": "Main.mra", "payload": mra()}]
        for payload in (mra(game="regional"), mra(crc="87654321"), mra(core="OtherCore")):
            selected, suppressed = assets.main_first(main, [{"path": "Other.mra", "payload": payload}])
            self.assertEqual(len(selected), 2)
            self.assertFalse(suppressed)

    def test_patches_controls_switches_and_unknown_configuration_remain(self):
        for extra in ('<rom index="2"><patch offset="1">00</patch></rom>', '<buttons names="Other"/>',
                      '<switches default="0"/>', '<future-setting value="1"/>'):
            selected, suppressed = assets.main_first([{"path": "Main.mra", "payload": mra()}], [{"path": "Other.mra", "payload": mra(extra=extra)}])
            self.assertEqual(len(selected), 2)
            self.assertFalse(suppressed)

    def test_missing_identity_and_entity_declarations_fail_closed(self):
        for payload in (b'<misterromdescription><rbf>Core</rbf></misterromdescription>',
                        b'<!DOCTYPE test><misterromdescription/>', b'broken'):
            with self.assertRaises(ValidationError):assets.main_first([], [{"path": "Sample.mra", "payload": payload}])

    def test_ambiguous_supplemental_duplicate_fails(self):
        with self.assertRaises(ValidationError):assets.main_first([], [{"path": "A.mra", "payload": mra()}, {"path": "B.mra", "payload": mra()}])

    def test_repeat_resolution_and_source_metadata_are_stable(self):
        main = [{"path": "Main.mra", "payload": mra(), "tags": [4], "hash": "original"}]
        supplemental = [{"path": "Other.mra", "payload": mra(game="other")}]
        before = copy.deepcopy((main, supplemental))
        self.assertEqual(assets.main_first(main, supplemental), assets.main_first(main, supplemental))
        self.assertEqual((main, supplemental), before)


class PublicationTests(unittest.TestCase):
    def test_current_plan_retains_experimental_approval_and_verified_publication(self):
        cv, skns = PLAN["modules"]
        self.assertEqual((cv["expected_primary_mras"], cv["expected_alternatives"]), (16, 14))
        self.assertEqual((skns["expected_primary_mras"], skns["expected_alternatives"]), (15, 25))
        self.assertTrue(cv["provenance"]["compatibility"]["maintainer_reported_testing"])
        self.assertIn("Medal Mahjong", cv["provenance"]["compatibility"]["limitation"])
        self.assertEqual((cv["classification"], skns["classification"]), ("managed", "reserve"))
        for config in PLAN["modules"]:
            assets.validate_config(config)
            self.assertTrue(assets.publication_ready(config, config["provenance"]["files"]))
            self.assertIn(config["name"], registry()["modules"])
            for item in config["provenance"]["files"]:
                self.assertNotIn("payload", item)
                self.assertNotIn("mra_base64", item)
                self.assertTrue(assets.public_asset_url(item["public_url"]))
                self.assertNotIn("untagged-",item["public_url"])

    def test_pending_review_blocks_generation_before_any_download(self):
        config, records, _ = fixture(authorized=False)
        def forbidden(url):self.fail("Unreviewed publication attempted a download")
        with self.assertRaisesRegex(ValidationError, "publication blocked"):
            assets.generate(config, records, fetcher=forbidden)
        with self.assertRaisesRegex(ValidationError, "publication blocked"):
            assets.generate(config, records, fetcher=None)

    def test_private_and_credential_urls_are_rejected(self):
        for url in ("https://raw.githubusercontent.com/private/repo/file.mra", assets.PUBLIC_ASSETS_PREFIX + "test/file?token=secret",
                    assets.PUBLIC_ASSETS_PREFIX + "test/%2e%2e/file", assets.PUBLIC_ASSETS_PREFIX + "test/file%0a",
                    "https://user:password@github.com/repo/file"):
            self.assertFalse(assets.public_asset_url(url))

    def test_approved_public_bytes_and_direct_core_build_deterministically(self):
        config, records, urls = fixture()
        first, report = assets.generate(config, records, fetcher=urls.__getitem__)
        second, _ = assets.generate(config, records, fetcher=urls.__getitem__)
        self.assertEqual(package(first), package(second))
        self.assertEqual((report["primary_mras"], report["alternatives"], report["current_cores"]), (1, 0, 1))
        core = next(path for path in first["files"] if path.endswith(".rbf"))
        self.assertTrue(core.startswith("_Arcade/cores/ikacore_CV1k_"))
        self.assertEqual(first["files"][core]["url"], config["provenance"]["core"]["url"])
        self.assertFalse(any("/mra/" in path for path in first["files"]))

    def test_source_metadata_forgery_and_payload_changes_are_rejected(self):
        config, records, urls = fixture()
        records[0]["public_url"] += "changed"
        with self.assertRaisesRegex(ValidationError, "reviewed provenance"):assets.generate(config, records, fetcher=urls.__getitem__)
        config, records, urls = fixture()
        records[0]["payload"] += b"changed"
        with self.assertRaisesRegex(ValidationError, "payload differs"):assets.generate(config, records, fetcher=urls.__getitem__)

    def test_public_checksum_mismatch_is_rejected(self):
        config, records, urls = fixture()
        urls[records[0]["public_url"]] += b"changed"
        with self.assertRaisesRegex(ValidationError, "Public asset bytes differ"):assets.generate(config, records, fetcher=urls.__getitem__)

    def test_direct_core_checksum_mismatch_is_rejected(self):
        config, records, urls = fixture()
        urls[config["provenance"]["core"]["url"]] = b"changed"
        with self.assertRaisesRegex(ValidationError, "core integrity"):assets.generate(config, records, fetcher=urls.__getitem__)

    def test_reserve_assets_keep_required_stable_core_filename(self):
        config, records, urls = fixture(1)
        database, report = assets.generate(config, records, fetcher=urls.__getitem__)
        self.assertEqual(report["state"], "reserve")
        self.assertIn("_Arcade/cores/Arcade-SKNS.rbf", database["files"])
        config["provenance"]["redistribution"].pop("corresponding_source")
        with self.assertRaisesRegex(ValidationError, "source/notices"):assets.generate(config, records, fetcher=urls.__getitem__)

    def test_approved_snapshot_replays_without_private_access(self):
        for index in (0, 1):
            config, records, urls = fixture(index)
            live, _ = assets.generate(config, records, fetcher=urls.__getitem__)
            replay = assets.replay_records(json.loads(json.dumps(assets.snapshot_records(records))))
            offline, _ = assets.generate(config, replay, fetcher=None)
            self.assertEqual(live, offline)

    def test_registry_plan_does_not_change_protected_reserves_or_current_registry(self):
        before = registry()
        proposed = assets.activation_registry(PLAN["modules"], before)
        self.assertEqual(registry(), before)
        self.assertEqual(proposed["reserved_authorities"], before["reserved_authorities"])
        for name, item in before["modules"].items():
            if name != "arcade-systems-reserve":self.assertEqual(proposed["modules"][name], item)
        for config in PLAN["modules"]:
            self.assertEqual(proposed["modules"][config["name"]]["management_state"], config["classification"])
            self.assertTrue(proposed["modules"][config["name"]]["include_in_arcade_systems_complete"])

    def test_existing_complete_merger_accepts_both_candidates_without_new_aggregator(self):
        contributions = {}
        for index in (0, 1):
            config, records, urls = fixture(index)
            contributions[config["name"]] = assets.generate(config, records, fetcher=urls.__getitem__)[0]
        complete_config = {"name": "arcade-systems-complete", "derived_db_id": "test/complete", "include_required_cores": True}
        approvals = assets.activation_registry(PLAN["modules"], registry())["modules"]
        merged, _ = merge_complete(complete_config, contributions, approvals)
        self.assertEqual(len(merged["files"]), 4)
        self.assertEqual(merged, merge_complete(complete_config, contributions, approvals)[0])

    def test_local_staging_hashes_and_unmanifested_files_are_checked(self):
        config, records, _ = fixture(authorized=False)
        with tempfile.TemporaryDirectory() as temp:
            directory = Path(temp) / config["asset_directory"]
            directory.mkdir(parents=True)
            (directory / "source.json").write_bytes(canonical_json(config["provenance"]))
            (directory / "Sample.mra").write_bytes(records[0]["payload"])
            self.assertEqual(assets.inspect_local(config, temp)[1]["payload_hashes_verified"], 1)
            (directory / "Untracked.mra").write_bytes(mra())
            with self.assertRaisesRegex(ValidationError, "Unmanifested"):assets.inspect_local(config, temp)
            (directory / "Untracked.mra").unlink()
            (directory / "Sample.mra").write_bytes(b"changed")
            with self.assertRaisesRegex(ValidationError, "checksum mismatch"):assets.inspect_local(config, temp)

    def test_approved_source_replays_through_existing_distribution_verifier(self):
        from tools.common.arcade_systems import publish_assembly
        from tools.verify_dist import verify_one
        config, records, urls = fixture()
        database, report = assets.generate(config, records, fetcher=urls.__getitem__)
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            module = root / "modules" / config["name"]
            module.mkdir(parents=True)
            (module / "module.json").write_bytes(canonical_json(config))
            (root / "data").mkdir()
            (root / "data/asset-module-review.json").write_bytes(canonical_json(PLAN))
            publish_assembly(config, database, {"source_mode": "asset-backed", "assets_revision": PLAN["assets_revision"],
                "asset_snapshot": assets.snapshot_records(records), "source_semantic_sha256": assets.digest(canonical_json({"assets_revision": PLAN["assets_revision"], "provenance": config["provenance"]}))}, report, output_root=root / "dist" / config["name"])
            self.assertEqual(verify_one(config["name"], root, verbose=False)[0], database)

    def test_traversal_and_main_coverage_changes_are_held(self):
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaises(ValidationError):assets.checked_path(temp, "../outside")
        for index, tag in ((0, "cv1000"), (1, "skns")):
            config = PLAN["modules"][index]
            assets.main_coverage_guard(config, lambda url: package({"files": {}, "tag_dictionary": {}}))
            with self.assertRaisesRegex(ValidationError, "Main coverage introduced"):
                assets.main_coverage_guard(config, lambda url: package({"files": {}, "tag_dictionary": {tag: 1}}))

    def test_new_main_selection_requires_review_before_generation(self):
        config, records, urls = fixture()
        with self.assertRaisesRegex(ValidationError, "selection and tag reconciliation"):
            assets.generate(config, records, main_records=[{"path": "Main.mra", "payload": mra()}], fetcher=urls.__getitem__)


if __name__ == "__main__":unittest.main()
