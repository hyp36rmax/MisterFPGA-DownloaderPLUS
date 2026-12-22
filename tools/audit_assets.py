"""Validate private staging without activating modules or publishing payloads."""
import argparse
import json
import subprocess
import sys
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools.common.asset_sources import inspect_local, activation_registry
from tools.common.arcade_systems import ROOT, registry
from tools.common.database import canonical_json, digest, parse_json, unpack
from tools.common.archives import expanded_inventory


def audit(directory):
    plan = parse_json((ROOT / "data/asset-module-review.json").read_bytes())
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=directory, text=True).strip()
    if revision != plan["assets_revision"]:
        raise ValueError("Private staging revision differs from reviewed pin")
    inspected = [inspect_local(config, directory) for config in plan["modules"]]
    reports = [item[1] for item in inspected]
    current = expanded_inventory(unpack((ROOT / "dist/arcade-systems-complete/arcade-systems-complete.json.zip").read_bytes()))
    retired = {"_Arcade/" + config["target_folder"] + "/_READ ME.txt" for config in plan["modules"]}
    if not retired <= set(current["files"]):
        raise ValueError("Expected tracked Reserve guidance changed; review migration")
    proposed_paths = set()
    for config, (records, _) in zip(plan["modules"], inspected):
        paths = ["_Arcade/" + config["target_folder"] + "/" + entry["path"] for entry in records if entry["category"] != "core"]
        core = ("_Arcade/cores/" + Path(config["provenance"]["core"]["path"]).name
                if config["source_policy"] == "hybrid" else "_Arcade/cores/Arcade-SKNS.rbf")
        paths.append(core)
        for path in paths:
            folded = path.casefold()
            if folded in proposed_paths or folded in {old.casefold() for old in current["files"] if old not in retired}:
                raise ValueError("Proposed asset destination collision: " + path)
            proposed_paths.add(folded)
    totals = {"current_complete_file_destinations": len(current["files"]),
              "candidate_payload_destinations": len(proposed_paths), "obsolete_tracked_guidance_records": len(retired),
              "projected_complete_file_destinations": len(current["files"]) - len(retired) + len(proposed_paths),
              "candidate_destination_collisions": 0}
    proposed = activation_registry(plan["modules"], registry())
    return {"state": "REVIEW ONLY", "assets_revision": revision, "modules": reports,
            "proposed_registry_sha256": digest(canonical_json(proposed)),
            "inventory_projection": totals, "production_registry_changed": False, "database_publication": "BLOCKED pending redistribution review and verified public delivery",
            "hardware_uat": "outstanding"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--assets-directory", required=True, type=Path)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    try:
        first = canonical_json(audit(args.assets_directory))
        if first != canonical_json(audit(args.assets_directory)):
            raise ValueError("Nondeterministic private asset audit")
        if args.report:
            args.report.parent.mkdir(parents=True, exist_ok=True)
            args.report.write_bytes(first)
        print(first.decode("utf-8"), end="")
    except (ValueError, OSError, KeyError) as exc:
        parser.exit(1, "Asset audit failed: " + str(exc) + "\n")


if __name__ == "__main__":
    main()
