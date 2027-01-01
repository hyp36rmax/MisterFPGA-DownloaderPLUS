"""Current MRA inventories from existing DownloaderPLUS approvals, without new authorities."""
import base64
import concurrent.futures
import copy
import hashlib
import io
import re
import zipfile
import xml.etree.ElementTree as ET
import zlib
from datetime import datetime
from urllib.parse import quote

from tools.common.database import fetch, unpack, parse_json, digest, canonical_json
from tools.common.repository import require, discover, raw_url, mra_reference
from tools.common.file_types import is_mra, alternative_directory
from tools.common.arcade_systems import registry, ROOT
from tools.common.engine import discover_modules, load_module
from tools.common.archives import hydrate_archives, checked_payload, expanded_inventory


# Reviewed collection authorities; adding a registry source alone cannot expand this set.
APPROVED_AUTHORITIES = ('shmupfan', 'alphanu1', 'Coin-OpCollection/Distribution-MiSTerFPGA', 'XelaNotPu/SYSTEM11_MiSTer', 'XelaNotPu/ZN1-Capcom_MiSTer', 'XelaNotPu/ZN1-TaitoFX1B_MiSTer', 'XelaNotPu/ZN2-Capcom_MiSTer', 'distribution_mister', 'hyp36rmax/PGM-Mister-EZIOCHIU', 'jtcores', 'kuzearcade/kuzecores', 'meathax/meatcores', 'zakk4223/Arcade-SeibuSPI_MiSTer', 'ika-musume/ikacore_CV1k', 'srg320/Arcade-SKNS_MiSTer')


def approvals(root=ROOT):
    """Reuse the hardware registry/configuration decisions; do not introduce precedence."""
    registered = registry(root)['modules']
    asset_exceptions = asset_approvals(root)
    # Hardware migrations do not grant replacement authority to STG collections.
    legacy = parse_json((root / 'data/stg-legacy-zn-sources.json').read_bytes())
    result = {authority: copy.deepcopy(entry['approval']) for authority, entry in legacy.items()}
    legacy_cps = parse_json((root / 'data/stg-legacy-cps-sources.json').read_bytes())
    for name in discover_modules(root):
        config, _ = load_module(name, root)
        retained = legacy_cps.get(name)
        if retained:config = retained['config']
        if config.get('source_module') or config.get('source_mode') in {'coinop-family', 'complete', 'documentation', 'collection'}:
            continue
        if name not in registered:
            continue
        if config.get('collection_scope') == 'excluded' and name not in asset_exceptions:
            continue  # Hardware approval does not grant STG collection authority.
        authority = retained['authority'] if retained else registered[name]['authority']
        entry = result.setdefault(authority, {'configs': [], 'roots': [], 'selection_tags': []})
        if config.get('collection_scope') == 'selected':
            entry.setdefault('scope_tags', []).extend(config['selection_tags'])
        entry['configs'].append(name)
        entry['roots'].extend(retained['roots'] if retained else registered[name]['destination_roots'])
        entry['selection_tags'].extend(config.get('selection_tags', []))
    require(set(result) == set(APPROVED_AUTHORITIES), 'STG authority set changed; explicit collection approval required')
    return result


def metadata(payload, path, record):
    checked_payload(record, payload)
    require(not re.search(br'<!\s*(DOCTYPE|ENTITY)', payload, re.I), 'Unsafe MRA XML: ' + path)
    try:
        view = re.sub(br'<!--[\s\S]*?-->', b'', payload)
        tree = ET.fromstring(view)
    except ET.ParseError:
        # Unrelated upstream XML errors are reported, never repaired or published.
        return {'titles': [], 'rbf': None, 'setname': '', 'invalid_xml': True,
                'payload_zlib': base64.b64encode(zlib.compress(payload, 9)).decode('ascii')}
    return {'titles': sorted({n.text.strip() for tag in ('name', 'title', 'description')
                             for n in tree.findall(tag) if n.text and n.text.strip()}),
            'rbf': mra_reference(payload, path),
            'setname': tree.findtext('setname', '').strip(),
            'payload_zlib': base64.b64encode(zlib.compress(payload, 9)).decode('ascii')}


def mra_bytes(proof):
    packed = base64.b64decode(proof['payload_zlib'], validate=True)
    reader = zlib.decompressobj()
    payload = reader.decompress(packed, 16 * 1024 * 1024 + 1)
    require(len(payload) <= 16 * 1024 * 1024 and reader.eof and not reader.unused_data,
            'Invalid/oversized MRA byte evidence')
    return payload


def validate_metadata(proof, path, record):
    observed = metadata(mra_bytes(proof), path, record)
    # Integrity depends on decoded bytes, not platform-specific compression output.
    observed['payload_zlib'] = proof['payload_zlib']
    require(observed == proof, 'MRA title/core evidence differs from payload: ' + path)


def payloads(snapshot, fetcher=fetch):
    """Fetch pinned MRA bytes only; no local transformations of upstream payloads."""
    database = snapshot['database']
    def one(item):
        path, record = item
        return path, metadata(fetcher(record.get('url', database['base_files_url'] + quote(path))), path, record)
    primary = [(p, r) for p, r in database['files'].items() if is_mra(p) and not alternative_directory(p)]
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        result = dict(pool.map(one, primary))
    snapshot['metadata'] = result
    return snapshot


def current_sources(root=ROOT, fetcher=fetch):
    result = {}
    cache = {}
    for authority, approval in sorted(approvals(root).items()):
        legacy = parse_json((root / 'data/stg-legacy-zn-sources.json').read_bytes())
        if authority in legacy:
            config = legacy[authority]['config']
            policy = None  # Historical repository source; never use the migrated hardware config.
        else:
            retained = parse_json((root / 'data/stg-legacy-cps-sources.json').read_bytes()).get(approval['configs'][0])
            if retained:
                from tools.common.selection import DatabasePolicy
                config = retained['config'];policy = DatabasePolicy(config)
            else:config, policy = load_module(approval['configs'][0], root)
        if config.get('source_mode') == 'asset-backed':
            result[authority] = asset_collection_source(config['name'], root)
            continue
        if config.get('source_mode') == 'public-distribution':
            from tools.common.public_distribution import collection_source
            result[authority] = collection_source(approval, root, fetcher=fetcher)
            continue
        if config.get('source_mode') == 'repository':
            api = 'https://api.github.com/repos/' + config['repository']
            commit = parse_json(fetcher(api + '/commits/' + quote(config['ref'], safe='')))
            tree = parse_json(fetcher(api + '/git/trees/' + commit['sha'] + '?recursive=1'))
            releases = parse_json(fetcher(api + '/releases?per_page=1'))
            require(type(releases) is list and (config.get('release_assets', 'review') == 'ignore' or not any(r.get('assets') for r in releases)),
                    'Approved repository release assets changed; review source policy')
            entries = discover(config, tree)
            files = {}
            references = {}
            for entry in entries:
                if not is_mra(entry['path']):
                    continue
                url = raw_url(config, commit['sha'], entry['path'])
                payload = fetcher(url)
                require(len(payload) == entry['size'] and hashlib.sha1(b'blob ' + str(len(payload)).encode() + b'\0' + payload).hexdigest() == entry['sha'], 'Repository MRA blob mismatch')
                path = '_Arcade/' + entry['path'][len(config['distribution_root']) + 1:]
                files[path] = {'hash': hashlib.md5(payload).hexdigest(), 'size': len(payload), 'tags': [], 'url': url}
                references[path] = metadata(payload, path, files[path])
            database = {'v': 1, 'timestamp': int(datetime.fromisoformat(commit['commit']['committer']['date'].replace('Z', '+00:00')).timestamp()),
                        'db_id': authority, 'base_files_url': 'https://raw.githubusercontent.com/' + authority + '/' + commit['sha'] + '/',
                        'tag_dictionary': {}, 'files': files, 'folders': {}}
            folder_paths = set()
            for path in files:
                parts = path.split('/')
                folder_paths.update('/'.join(parts[:i]) for i in range(1, len(parts)))
            for entry in tree['tree']:
                path = entry['path']
                if entry.get('type') == 'tree' and path.startswith(config['distribution_root'] + '/') and alternative_directory(path):
                    folder_paths.add('_Arcade/' + path[len(config['distribution_root']) + 1:])
            database['folders'] = {p: {'tags': []} for p in sorted(folder_paths)}
            snapshot = {'database': database, 'metadata': references, 'source_commit': commit['sha'],
                        'source_url': api, 'source_revision_sha256': digest(canonical_json(tree)), 'approval': approval,
                        'cores': [e['path'].rsplit('/', 1)[-1] for e in entries if e['path'].endswith('.rbf')]}
        else:
            raw = fetcher(config['upstream_url'])
            database = unpack(raw, config.get('database_member', 'db.json'))
            policy.validate_schema(database, config)
            if config.get('collection_scope') == 'selected':
                from tools.common.selection import select_database
                database = select_database(database, config, policy)
            # Existing approved Main configurations identify the authoritative alternatives archive.
            archive_names = sorted({a for name in approval['configs'] for a in load_module(name, root)[0].get('selection_archives', [])})
            database = hydrate_archives(database, {'selection_archives': archive_names}, cache, fetcher=fetcher)
            database = copy.deepcopy(database)
            database['archives'] = {a: d for a, d in database.get('archives', {}).items() if a in archive_names}
            if not database['archives']:
                database.pop('archives')
            cores = [p.rsplit('/', 1)[-1] for p in database['files'] if p.startswith('_Arcade/cores/') and p.endswith('.rbf')]
            database['files'] = {p: r for p, r in database['files'].items() if is_mra(p) and p.startswith('_Arcade/')}
            snapshot = payloads({'database': database, 'source_url': config['upstream_url'],
                                 'source_revision_sha256': digest(raw), 'approval': approval, 'cores': cores,
                                 'core_records': {p.rsplit('/', 1)[-1]: r for p, r in unpack(raw, config.get('database_member', 'db.json'))['files'].items()
                                                  if p.startswith('_Arcade/cores/') and p.endswith('.rbf')}}, fetcher)
        result[authority] = snapshot
    # Structured alternative titles also establish regional parent relationships.
    all_alternatives = {a: {p for p in expanded_inventory(s['database'])['files']
                            if is_mra(p) and alternative_directory(p)} for a, s in result.items()}
    fetch_selected_alternatives(result, all_alternatives, fetcher)
    review_collection_sources(result)
    return result


def review_collection_sources(sources):
    """Live collection fetches inherit the same Coin-Op classification boundary."""
    from tools.common.coinop_families import AUTHORITY, require_approved_inventory, validate_known_source
    if AUTHORITY not in sources:
        return
    snapshot = sources[AUTHORITY]
    database = copy.deepcopy(snapshot['database'])
    database['files'].update({'_Arcade/cores/'+name:record for name,record in snapshot['core_records'].items()})
    refs = {p:proof['rbf'] for p,proof in snapshot['metadata'].items()}
    validate_known_source(database)
    require_approved_inventory(database, refs)


def fetch_selected_alternatives(sources, selected, fetcher=fetch):
    """Verify selected members against their unchanged direct or archive payloads."""
    for authority, paths in selected.items():
        source = sources[authority]
        database = source['database']
        paths = set(paths)
        def direct(path):
            record = database['files'][path]
            return path, metadata(fetcher(record.get('url', database['base_files_url'] + quote(path))), path, record)
        missing = [p for p in sorted(paths.intersection(database['files'])) if p not in source['metadata'] or 'payload_zlib' not in source['metadata'][p]]
        with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
            source['metadata'].update(dict(pool.map(direct, missing)))
        for descriptor in database.get('archives', {}).values():
            members = paths.intersection(descriptor['summary_inline']['files'])
            members = {p for p in members if p not in source['metadata'] or 'payload_zlib' not in source['metadata'][p]}
            if not members:
                continue
            raw = fetcher(descriptor['archive_file']['url'])
            checked_payload(descriptor['archive_file'], raw)
            with zipfile.ZipFile(io.BytesIO(raw)) as archive:
                names = archive.namelist()
                require(len(names) == len(set(names)), 'Duplicate authoritative archive members')
                for path in sorted(members):
                    record = descriptor['summary_inline']['files'][path]
                    source['metadata'][path] = metadata(archive.read(record['arc_at']), path, record)
    return sources


def project_database_update(baseline, update, config):
    """Refresh one approved tagged scope in pinned collection build inputs only.

    Other records keep their payloads, effective URLs, defaults and core evidence.
    Numeric tags are reconciled by their complete upstream alias groups.
    The normal live source fetch and publication safeguards remain unchanged.
    """
    from tools.common.selection import select_database, DatabasePolicy
    authority = config['upstream_db_id']
    require(baseline['database']['db_id'] == authority == update['database']['db_id'],
            'Scoped update authority mismatch')
    old = baseline['database']; fresh = update['database']
    require(old.get('default_options') == fresh.get('default_options'),
            'Scoped update changes shared filter defaults; review required')
    selected = select_database(fresh, config, DatabasePolicy(config))
    # Hardware dependencies must not enter a navigation-only collection source.
    selected['files'] = {p:r for p,r in selected['files'].items() if is_mra(p)}
    result = copy.deepcopy(baseline)
    database = result['database']
    groups = {}
    for term, identifier in fresh['tag_dictionary'].items():
        groups.setdefault(identifier, set()).add(term)
    prefix = config['source_navigation_root']
    scoped = lambda path: path == prefix or path.startswith(prefix + '/')
    tags = {fresh['tag_dictionary'][t] for t in config['selection_tags']}
    core_records = {p:r for p,r in fresh['files'].items() if p.startswith('_Arcade/cores/')
                    and p.endswith('.rbf') and tags.intersection(r['tags'])}
    needed = {t for category in ('files', 'folders') for path,r in selected[category].items()
              if category == 'files' or scoped(path) for t in r['tags']}
    needed.update(t for r in core_records.values() for t in r['tags'])
    mapping = {}
    for identifier, aliases in sorted(groups.items()):
        if identifier not in needed:
            continue
        existing = {database['tag_dictionary'][term] for term in aliases if term in database['tag_dictionary']}
        require(len(existing) <= 1, 'Scoped update splits tag aliases')
        if existing:
            target = next(iter(existing))
            old_aliases = {t for t, value in database['tag_dictionary'].items() if value == target}
            require(old_aliases == aliases, 'Scoped update changes tag aliases; review required')
        else:
            target = max(database['tag_dictionary'].values(), default=-1) + 1
            database['tag_dictionary'].update({term: target for term in aliases})
        mapping[identifier] = target
    def record(original, path=None):
        value = copy.deepcopy(original)
        value['tags'] = [mapping[t] for t in original['tags']]
        if path is not None:
            value['url'] = original.get('url', fresh['base_files_url'] + quote(path))
        return value
    for category in ('files', 'folders'):
        database[category] = {p:r for p,r in database[category].items() if not scoped(p)}
        for path, original in selected[category].items():
            if category == 'folders' and not scoped(path):
                continue  # Existing parent metadata belongs to the pinned inventory.
            database[category][path] = record(original, path if category == 'files' else None)
    result['metadata'] = {p:m for p,m in result['metadata'].items() if not scoped(p)}
    result['metadata'].update({p:copy.deepcopy(update['metadata'][p]) for p in selected['files']})
    for path, original in core_records.items():
        name = path.rsplit('/', 1)[1]
        value = record(original, path)
        require(name not in result.get('core_records', {}) or result['core_records'][name] == value,
                'Scoped update conflicts with pinned core ownership')
        if name not in result['cores']:
            result['cores'].append(name)
        result.setdefault('core_records', {})[name] = value
    result['cores'].sort()
    database['timestamp'] = max(old['timestamp'], fresh['timestamp'])
    result['approval'] = copy.deepcopy(update['approval'])
    result['scope_update'] = {'module': config['name'], 'selection_tags': config['selection_tags'],
                              'baseline_revision_sha256': baseline['source_revision_sha256'],
                              'update_revision_sha256': update['source_revision_sha256'],
                              'baseline_database_sha256': digest(canonical_json(old)),
                              'update_database_sha256': digest(canonical_json(fresh))}
    result['source_revision_sha256'] = digest(canonical_json(result['scope_update']))
    return result


def asset_approvals(root=ROOT):
    """The maintainer approved these two STG exceptions, not general Reserve sourcing."""
    review = parse_json((root / 'data/stg-master-expansions/cv1000-skns-stv.json').read_bytes())
    require(review['status'] == 'approved' and review['version'] == 1,
            'STG asset exception requires maintainer approval')
    entries = review['asset_modules']
    require(set(entries) == {'cave-cv1000', 'kaneko-super-nova-system'}, 'Unapproved STG asset system')
    from tools.common.asset_sources import validate_config
    for name, entry in entries.items():
        config, _ = load_module(name, root)
        validate_config(config)
        require(all(config[k] == entry[k] for k in ('authority', 'classification', 'source_policy')),
                'STG asset source classification differs: ' + name)
        require(registry(root)['modules'][name]['authority'] == entry['authority'],
                'STG asset registry authority differs: ' + name)
    return entries


def asset_collection_source(name, root=ROOT, manifest=None):
    """Reuse a verified system manifest; STG publishes its MRAs and owns no RBFs."""
    from tools.common.asset_sources import generate, replay_records
    from tools.verify_dist import verify_one
    approved = asset_approvals(root)[name]
    config, _ = load_module(name, root)
    if manifest is None:
        database, manifest = verify_one(name, root, verbose=False)
    else:
        database, _ = generate(config, replay_records(manifest['asset_snapshot']), fetcher=None)
        require(digest(canonical_json(database)) == manifest['generated_semantic_sha256'],
                'STG system manifest integrity differs: ' + name)
    original = copy.deepcopy(database)
    records = replay_records(manifest['asset_snapshot'])
    prefix = '_Arcade/' + config['target_folder'] + '/'
    database['files'] = {p:r for p,r in database['files'].items() if is_mra(p)}
    proofs = {prefix + e['path']: metadata(e['payload'], prefix + e['path'], database['files'][prefix + e['path']])
              for e in records if is_mra(e['path']) and prefix + e['path'] in database['files']}
    bindings = {}
    for title, setname in approved['primaries'].items():
        paths = [p for p,m in proofs.items() if not alternative_directory(p) and m['setname'] == setname]
        require(len(paths) == 1, 'Missing/ambiguous approved STG primary: ' + title)
        bindings[paths[0]] = title
    cores = {p.rsplit('/',1)[-1]:r for p,r in original['files'].items() if p.endswith('.rbf')}
    return {'database':database, 'metadata':proofs, 'cores':sorted(cores), 'core_records':cores,
            'approval':approvals(root)[approved['authority']], 'source_url':original['db_url'],
            'source_revision_sha256':digest(canonical_json(manifest)),
            'system_module':name, 'system_manifest':copy.deepcopy(manifest), 'identity_bindings':bindings}


def validate_asset_collection_source(source, root=ROOT):
    expected = asset_collection_source(source['system_module'], root, source['system_manifest'])
    for field in expected.keys() - {'metadata'}:
        require(source[field] == expected[field], 'STG approved asset source differs: ' + field)
    require(set(source['metadata']) == set(expected['metadata']), 'STG asset identity inventory differs')
    for path, proof in source['metadata'].items():
        require({k:v for k,v in proof.items() if k != 'payload_zlib'} ==
                {k:v for k,v in expected['metadata'][path].items() if k != 'payload_zlib'},
                'STG asset identity differs: ' + path)


def approved_main_references(root=ROOT):
    """New Main implementations need review; upstream version updates keep their identity."""
    review = parse_json((root/'data/stg-master-expansions/cv1000-skns-stv.json').read_bytes())
    require(review['status'] == 'approved', 'STG Main implementations need approval')
    return {reference_key(r) for r in review['main_core_references']}


def reference_key(reference):
    return re.sub(r'_\d{8}$', '', re.sub(r'^Arcade-', '', reference, flags=re.I)).casefold()
