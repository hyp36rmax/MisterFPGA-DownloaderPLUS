"""Independently compare an upstream ZIP with a generated ZIP."""
import argparse
import sys
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools.common.database import canonical_json, parse_json, unpack
from tools.common.engine import load_module, validate_output
from tools.common.repository import source_database
from tools.common.selection import select_database


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--module", required=True)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--upstream", type=Path)
    source.add_argument("--manifest", type=Path, help="Repository inventory manifest")
    parser.add_argument("--generated", required=True, type=Path)
    args = parser.parse_args()
    try:
        config, policy = load_module(args.module)
        if args.module == 'arcade-fgc':
            from tools.common.fgc_collection import master, generate
            from tools.common.database import digest
            if not args.manifest:
                raise ValueError('FGC validation requires its source manifest')
            manifest=parse_json(args.manifest.read_bytes())
            if manifest['master_sha256']!=digest(canonical_json(master())):
                raise ValueError('FGC master fingerprint mismatch')
            if manifest['source_semantic_sha256']!=digest(canonical_json(manifest['source_inventory'])):
                raise ValueError('FGC source fingerprint mismatch')
            expected,_,matches,report=generate(config,master(),manifest['source_inventory'])
            if unpack(args.generated.read_bytes())!=expected or manifest['matches']!=matches or manifest['validation']!=report:
                raise ValueError('FGC output differs from approved sources')
            print(canonical_json(report).decode(),end='')
            return
        if config.get('source_mode') == 'collection':
            from tools.common.stg_collection import checked_matrix, collection_matrix, generate, match_changes, collection_label
            from tools.common.database import digest
            if not args.manifest:
                raise ValueError('Collection validation requires its multi-source manifest')
            manifest = parse_json(args.manifest.read_bytes())
            matrix = collection_matrix(config, checked_matrix())
            if manifest['matrix_sha256'] != digest(canonical_json(matrix)):
                raise ValueError('Collection matrix provenance mismatch')
            expected, matches, report, _ = generate(config, matrix, manifest['source_inventories'])
            history = manifest['coverage_changes']
            if history['events'] != match_changes(history['previous_matches'], matches['matches'], collection_label(config)):
                raise ValueError('Collection coverage transition differs from authoritative selection')
            matches['coverage_changes'] = history['events']
            if unpack(args.generated.read_bytes()) != expected or manifest['match_manifest'] != matches or manifest['validation'] != report:
                raise ValueError('Collection output/coverage differs from authoritative selection')
            print(canonical_json(report).decode(), end='')
            return
        if args.manifest:
            manifest = parse_json(args.manifest.read_bytes())
            if config.get("source_mode") == "database":
                upstream = select_database(manifest["source_database"], config, policy)
            elif config.get("source_mode") == "repository":
                upstream = source_database(config, manifest["source_commit"], manifest["source_timestamp"], manifest["source_files"], manifest.get("source_folders", ()))
            else:
                raise ValueError("Inventory manifests require a selected database or repository module")
        else:
            upstream = unpack(args.upstream.read_bytes(), config.get("database_member", "db.json"))
            if config.get("source_mode") == "database":
                from tools.common.archives import hydrate_archives
                upstream = hydrate_archives(upstream,config,offline_directory=args.upstream.parent)
                upstream = select_database(upstream, config, policy)
        if upstream["db_id"] != config["upstream_db_id"]:
            raise ValueError("Expected authoritative upstream identity")
        report = validate_output(upstream, unpack(args.generated.read_bytes()), config, policy)
        print(canonical_json(report).decode(), end="")
    except (ValueError, OSError, KeyError) as exc:
        parser.exit(1, f"Validation failed: {exc}\n")


if __name__ == "__main__":
    main()
