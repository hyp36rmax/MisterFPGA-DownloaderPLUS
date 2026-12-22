"""Check distributed ZIPs against their provenance manifests without networking."""
import sys
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools.common.database import ValidationError, canonical_json, digest, parse_json, unpack
from tools.common.engine import ROOT, discover_modules, load_module, transform, validate_module_collisions, validate_output
from tools.common.repository import source_database, navigation_inventory
from tools.common.selection import select_database


def verify_assembly(name,root=ROOT):
    from tools.common.arcade_systems import documentation_database, merge_complete, eligible_modules, registry
    config,policy=load_module(name,root);directory=Path(root)/'dist'/name
    raw=(directory/(name+'.json.zip')).read_bytes();database=unpack(raw);manifest=parse_json((directory/'manifest.json').read_bytes())
    policy.validate_schema(database,config)
    mode=config['source_mode'];resources={}
    if mode=='asset-backed':
        from tools.common.asset_sources import generate, replay_records
        plan=parse_json((Path(root)/'data/asset-module-review.json').read_bytes())
        if manifest['assets_revision']!=plan['assets_revision']:raise ValidationError('Asset staging pin differs from review')
        fingerprint=digest(canonical_json({'assets_revision':manifest['assets_revision'],'provenance':config['provenance']}))
        if manifest.get('source_semantic_sha256')!=fingerprint:raise ValidationError('Asset source fingerprint differs')
        expected,report=generate(config,replay_records(manifest['asset_snapshot']),fetcher=None)
        if any(manifest['validation'].get(k)!=v for k,v in report.items()):raise ValidationError('Asset validation report mismatch')
    elif mode=='public-distribution':
        from tools.common.public_distribution import generate
        snapshot=manifest['source_snapshot']
        if digest(canonical_json(snapshot))!=manifest['source_semantic_sha256']:raise ValidationError('Public source provenance mismatch')
        expected,report=generate(config,snapshot)
        if manifest['validation']!={'generated_files':len(expected['files']),'generated_folders':len(expected['folders']),**report}:raise ValidationError('Public validation report mismatch')
    elif mode=='documentation':
        expected,resources=documentation_database(config,config['systems'])
    elif mode=='coinop-family':
        from tools.common.coinop_families import family_database
        authoritative=manifest['source_database']
        parent,parent_policy=load_module('coinop-collection',root);parent_policy.validate_schema(authoritative,parent)
        if digest(canonical_json(authoritative))!=manifest['source_semantic_sha256']:raise ValidationError('Coin-Op provenance mismatch')
        expected,resources,report=family_database(config,authoritative,manifest['source_references'],Path(root))
        approval=registry(root)['modules'][name]
        if report['state']!=approval['management_state']:raise ValidationError('Coin-Op registry state mismatch: '+name)
        if report['state']=='reserve' and any(not p.endswith('/_READ ME.txt') for p in database['files']):
            raise ValidationError('Reserve contains payloads: '+name)
        if any(manifest['validation'].get(k)!=v for k,v in report.items()):raise ValidationError('Coin-Op validation report mismatch')
    else:
        if config.get('collection_scope')=='native-runtime':
            from tools.common.arcade_systems import aggregate_members
            if set(manifest['source_databases'])!=set(aggregate_members(config,root)):
                raise ValidationError('Native aggregate contributor inventory mismatch')
            for member in aggregate_members(config,root):
                if manifest['registry_snapshot'].get(member)!=registry(root)['modules'][member]:
                    raise ValidationError('Native aggregate ownership is stale: '+member)
                if manifest['source_databases'][member]!=verify_one(member,root,verbose=False)[0]:
                    raise ValidationError('Native aggregate contributor is stale: '+member)
        contributors=manifest['source_databases']
        fingerprints={n:digest(canonical_json(d)) for n,d in contributors.items()}
        expected,report=merge_complete(config,contributors,manifest['registry_snapshot'],root)
        if fingerprints!=manifest['contributors']:raise ValidationError('Complete contributor snapshot changed')
        if any(manifest['validation'].get(k)!=v for k,v in report.items()):raise ValidationError('Complete validation report mismatch')
    if manifest['module']!=name or manifest['policy_version']!=config['policy_version']:raise ValidationError('Assembly identity/policy mismatch')
    if expected!=database or manifest['generated_zip_sha256']!=digest(raw) or manifest['generated_semantic_sha256']!=digest(canonical_json(database)):
        raise ValidationError('Assembly provenance/output mismatch: '+name)
    for path,payload in resources.items():
        if (Path(root)/path).read_bytes()!=payload:raise ValidationError('Guidance content mismatch')
    print('Verified '+name+': '+str(len(database['files']))+' direct files')
    return database,manifest


def verify_one(name,root=ROOT,verbose=True):
    if not verbose:
        import contextlib,io
        with contextlib.redirect_stdout(io.StringIO()):return verify_one(name,root,True)
    config, policy = load_module(name,root)
    if config.get('source_mode') == 'native-runtime':
        from tools.common.native_runtime import verify
        result=verify(config,root)
        print('Verified '+name+': native release integrity and user-data boundary')
        return result
    if name == 'arcade-fgc':
        from tools.common.fgc_collection import verify_collection
        result=verify_collection(config,root)
        print('Verified arcade-fgc: approved games, source bytes and shared native ownership')
        return result
    if config.get('source_mode') == 'collection':
        from tools.common.stg_collection import verify_collection
        result = verify_collection(config, root)
        print('Verified ' + name + ': ' + str(len(result[0]['files'])) + ' direct MRAs')
        return result
    if config.get('source_mode') in {'coinop-family','documentation','complete','public-distribution','asset-backed'}:
        return verify_assembly(name,root)
    config, policy = load_module(name,root)
    directory = Path(root) / "dist" / name
    raw = (directory / f"{name}.json.zip").read_bytes()
    database = unpack(raw)
    manifest = parse_json((directory / "manifest.json").read_bytes())
    policy.validate_schema(database, config)
    expected = {
        "module": name, "policy_version": config["policy_version"],
        "generated_zip_sha256": digest(raw),
        "generated_semantic_sha256": digest(canonical_json(database)),
    }
    if config.get("source_mode") == "repository":
        expected.update({"source_mode": "repository", "source_repository": config["repository"],
                         "source_timestamp": database["timestamp"]})
        source = source_database(config, manifest["source_commit"], manifest["source_timestamp"], manifest["source_files"], manifest.get("source_folders", ()))
        if digest(canonical_json(source)) != manifest["upstream_semantic_sha256"]:
            raise ValidationError("Source inventory digest mismatch")
        entries = [{key: entry[key] for key in ("path", "size", "sha")} for entry in manifest["source_files"]]
        source_config = load_module(config['source_module'])[0] if 'source_module' in config else config
        if digest(canonical_json({"policy": source_config, "files": entries, "folders": manifest.get("source_folders", [])})) != manifest["source_fingerprint"]:
            raise ValidationError("Source fingerprint mismatch")
        if validate_output(source, database, config, policy) != manifest["validation"]:
            raise ValidationError("Source/output comparison mismatch")
    else:
        expected.update({"upstream_url": config["upstream_url"], "upstream_db_id": config["upstream_db_id"],
                         "upstream_db_url": database["db_url"], "upstream_base_files_url": database["base_files_url"],
                         "upstream_timestamp": database["timestamp"]})
        if config.get("source_mode") == "database":
            authoritative = manifest["source_database"]
            expected.update({"source_mode": "database", "selection_tags": config["selection_tags"],
                             "source_semantic_sha256": digest(canonical_json(authoritative))})
            source = select_database(authoritative, config, policy)
            if digest(canonical_json(source)) != manifest["upstream_semantic_sha256"] or validate_output(source, database, config, policy) != manifest["validation"]:
                raise ValidationError("Selected database source/output comparison mismatch")
    if any(manifest.get(key) != value for key, value in expected.items()):
        raise ValidationError(f"Distribution manifest mismatch: {name}")
    if database["db_id"] != config["derived_db_id"] or transform(database, config, policy) != database:
        raise ValidationError(f"Distribution is not fully transformed: {name}")
    report = manifest["validation"]
    if report["generated_files"] != len(database["files"]) or report["generated_folders"] != len(database["folders"]):
        raise ValidationError(f"Distribution count mismatch: {name}")
    for field in ("non_arcade_destinations_changed", "effective_source_urls_changed", "hashes_changed",
                  "sizes_changed", "tags_changed", "tangles_changed", "unexpected_metadata_differences"):
        if report[field] != 0:
            raise ValidationError(f"Distribution has failed validation: {field}")
    print(f"Verified {name}: {len(database['files'])} files, {len(database['folders'])} folders")
    return database,manifest


def verify_distribution():
    databases=[];views={}
    for name in discover_modules():
        database,manifest=verify_one(name)
        config,_=load_module(name)
        databases.append(database);views[name]=(config,database,manifest)
    for name, (config, database, manifest) in views.items():
        if 'source_module' not in config or config.get('source_mode')!='repository': continue
        parent_config, parent_database, parent_manifest = views[config['source_module']]
        for key in ('source_repository','source_commit','source_timestamp','source_fingerprint','source_files','source_folders','upstream_semantic_sha256'):
            if manifest.get(key) != parent_manifest.get(key):
                raise ValidationError('Presentation source inventory differs from its source module')
        if navigation_inventory(database, '_Arcade/'+config['target_folder']) != navigation_inventory(parent_database, '_Arcade/'+parent_config['target_folder']):
            raise ValidationError('Presentation navigation parity mismatch')
        for category in ('files','folders'):
            child_cores={p:r for p,r in database[category].items() if p == '_Arcade/cores' or p.startswith('_Arcade/cores/')}
            parent_cores={p:r for p,r in parent_database[category].items() if p == '_Arcade/cores' or p.startswith('_Arcade/cores/')}
            if child_cores != parent_cores:
                raise ValidationError('Presentation shared core metadata mismatch')
        print(f'Verified presentation parity: {name}')
    validate_module_collisions([d for n,(c,d,m) in views.items() if c.get('source_mode') not in {'complete','documentation','coinop-family'}])
    print("Verified cross-module destination compatibility")


if __name__ == "__main__":
    try:
        verify_distribution()
    except (ValueError, OSError, KeyError) as exc:
        sys.exit(f"Distribution verification failed: {exc}")
