"""Verify approved asset delivery and individual/Complete ownership."""
import argparse
import json
import subprocess
import sys
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools.common.asset_sources import inspect_local, inspect_public, generate, activation_registry, main_coverage_guard
from tools.common.arcade_systems import ROOT, registry
from tools.common.database import canonical_json, digest, parse_json, unpack, fetch
from tools.common.archives import expanded_inventory


def audit(directory=None):
    from tools.verify_dist import verify_one
    plan = parse_json((ROOT / "data/asset-module-review.json").read_bytes())
    if directory is not None:
        revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=directory, text=True).strip()
        if revision != plan["assets_revision"]:raise ValueError("Private staging revision differs from reviewed pin")
    cache = {}
    def public(url):
        if url not in cache:cache[url] = fetch(url)
        return cache[url]
    current = expanded_inventory(verify_one("arcade-systems-complete",verbose=False)[0])
    reports = []
    claimed = set()
    for config in plan["modules"]:
        records, report = inspect_local(config, directory) if directory is not None else inspect_public(config, public)
        main_coverage_guard(config, public)
        expected, generated = generate(config, records, fetcher=public)
        database, _ = verify_one(config["name"],verbose=False)
        if database != expected:raise ValueError("Public/source module parity mismatch: " + config["name"])
        for path, record in expected["files"].items():
            if path.casefold() in claimed:raise ValueError("Cross-module asset collision: " + path)
            claimed.add(path.casefold())
            if current["files"].get(path) != record:raise ValueError("Complete source/ownership mismatch: " + path)
        if "_Arcade/" + config["target_folder"] + "/_READ ME.txt" in current["files"]:
            raise ValueError("Obsolete guidance still advertised")
        reports.append({**report, **generated, "managed_files": len(database["files"]), "complete_parity": "PASS"})
    proposed = activation_registry(plan["modules"],registry())
    if proposed != registry():raise ValueError("Production registry differs from approved activation")
    return {"state": "ACTIVE / EXPERIMENTAL", "modules": reports, "publication": "PASS",
            "asset_destinations": len(claimed), "complete_file_destinations": len(current["files"]),
            "collisions": 0, "anonymous_downloads_verified": len(cache), "hardware_uat": "outstanding"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--assets-directory", type=Path)
    source.add_argument("--public", action="store_true", help="Verify public delivery without private access")
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    try:
        data = canonical_json(audit(args.assets_directory))
        if args.report:
            args.report.parent.mkdir(parents=True,exist_ok=True)
            args.report.write_bytes(data)
        print(data.decode("utf-8"),end="")
    except (ValueError,OSError,KeyError) as exc:
        parser.exit(1,"Asset audit failed: " + str(exc) + "\n")


if __name__ == "__main__":main()
