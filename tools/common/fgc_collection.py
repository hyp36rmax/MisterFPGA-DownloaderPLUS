"""Approved fighting-game selection with unchanged source bytes and shared native runtimes."""
import copy
import concurrent.futures
import hashlib
import io
import re
import zipfile
from pathlib import Path
from urllib.parse import quote

from tools.common.arcade_systems import ROOT, empty_database, merge_complete, registry
from tools.common.archives import expanded_inventory, validate_archives
from tools.common.database import atomic_write, canonical_json, digest, fetch, package, parse_json, unpack
from tools.common.engine import effective_url, load_module
from tools.common.file_types import is_mra, alternative_directory
from tools.common.repository import require, safe_path
from tools.common.selection import latest_authoritative_cores, core_matches_reference, safe_url
from tools.common.stg_sources import metadata, validate_metadata

DESTINATION = '_@rcade FGC'
AUTHORITY = 'Coin-OpCollection/Distribution-MiSTerFPGA'
NATIVE = ('naomi-mvc2', 'naomi-cvs2', 'pinedra-gpu')


def master(root=ROOT):
    data = parse_json((Path(root)/'data/arcade-fgc-master.json').read_bytes())
    require(set(data) == {'version', 'rows'} and data['version'] == 1 and len(data['rows']) == 33,
            'FGC master expansion requires a reviewed version change')
    fields = {'id', 'canonical_title', 'hardware_system', 'authority', 'core_reference', 'primary_filename'}
    seen = set()
    for row in data['rows']:
        require(set(row) == fields and row['id'] not in seen, 'Invalid/duplicate FGC identity')
        seen.add(row['id'])
        require(row['authority'] in {AUTHORITY, 'gibletto/mvc2-naomi-dc', 'gibletto/cvs2-naomi-dc'},
                'Unapproved FGC source authority')
        require(row['primary_filename'].endswith('.mra' if row['authority'] == AUTHORITY else '.mgl'),
                'FGC primary type mismatch')
        safe_path(row['primary_filename'])
        require('/' not in row['primary_filename'], 'FGC primary must be flat')
    require(sum(r['authority'] == AUTHORITY for r in data['rows']) == 31, 'FGC authority inventory changed')
    return data


class FGCPolicy:
    def destination(self, path, category):
        return DESTINATION if path == '_Arcade' else path

    def validate_schema(self, database, config):
        require(config['destination'] == DESTINATION and database['db_id'] == config['derived_db_id'],
                'FGC identity/destination mismatch')
        require(database['default_options'].keys() == {'filter'}, 'Invalid FGC defaults')
        safe_url(database['db_url']); safe_url(database['base_files_url'])
        ids = set(database['tag_dictionary'].values())
        seen = set(); files = set()
        from tools.common.native_runtime import managed_destination, NAV
        for cat in ('files', 'folders'):
            for path, record in expanded_inventory(database)[cat].items():
                safe_path(path)
                inside = path == DESTINATION or path.startswith(DESTINATION+'/')
                require(inside or managed_destination(path, cat) or path in {'_Arcade', '_Arcade/_Arcade Systems', NAV}
                        or (cat=='files' and path in {NAV+'/Marvel vs. Capcom 2 Arcade (Pinedra).mgl',NAV+'/Capcom vs. SNK 2 Arcade (Pinedra).mgl'}),
                        'FGC path outside approved ownership: '+path)
                require(path.casefold() not in seen, 'FGC case-insensitive collision: '+path)
                seen.add(path.casefold())
                require(isinstance(record.get('tags'), list) and set(record['tags']) <= ids, 'FGC tag mismatch')
                if cat == 'files':
                    files.add(path.casefold())
                    require(re.fullmatch('[0-9a-f]{32}', record['hash']) and type(record['size']) is int and record['size'] > 0,
                            'Invalid FGC payload')
                    if 'url' in record: safe_url(record['url'])
                    if inside:
                        tail = path[len(DESTINATION)+1:]
                        require(('/' not in tail and tail.endswith(('.mra', '.mgl')))
                                or (tail.startswith('_alternatives/') and tail.endswith(('.mra', '.mgl')))
                                or re.fullmatch(r'cores/[^/]+\.rbf', tail), 'Unapproved FGC content: '+path)
        for path in seen:
            require(not any('/'.join(path.split('/')[:i]) in files for i in range(1,len(path.split('/')))),
                    'FGC file used as parent')
        if database.get('archives'):
            validate_archives(database, {'selection_tags': [], 'selection_archives': list(database['archives']),
                              'derived_db_id': config['derived_db_id']}, rootless_selective=True)


def sources(root=ROOT, cache=None):
    """Share the existing Coin-Op verification cache and original native distributions."""
    from tools.common.coinop_families import verified_inventory
    from tools.verify_dist import verify_one
    cache = {} if cache is None else cache
    database, references = verified_inventory(cache)
    natives = {}
    for name in NATIVE:
        db, manifest = verify_one(name, root, verbose=False)
        natives[name] = {'database': db, 'snapshot': manifest['source_snapshot']}
    return {'database': database, 'references': references, 'metadata': {}, 'core_proofs': {},
            'native': natives}


def generate(config, inventory, source, root=ROOT):
    """Pure replay of selection, payload evidence, release filters and native ownership."""
    from tools.common.native_runtime import generate as native_generate, verify_runtime_zip
    require(inventory == master(root), 'FGC canonical master differs from approved source')
    db = source['database']
    parent, policy = load_module('coinop-collection', root)
    policy.validate_schema(db, parent)
    result = empty_database(config, db['timestamp'])
    result['default_options'] = copy.deepcopy(db['default_options'])
    result['tag_dictionary'] = copy.deepcopy(db['tag_dictionary'])
    result['folders'][DESTINATION] = copy.deepcopy(db['folders']['_Arcade'])
    resources = {}; matches = []; selected = set(); cores = {}
    refs = source['references']
    for row in inventory['rows']:
        if row['authority'] != AUTHORITY: continue
        primary = '_Arcade/'+row['primary_filename']
        candidates = [p for p in db['files'] if is_mra(p) and refs.get(p) == row['core_reference']]
        require([p for p in candidates if not alternative_directory(p)] == [primary],
                'FGC primary revision changed; review before applying: '+row['canonical_title'])
        require(primary in candidates, 'Approved FGC primary unavailable: '+primary)
        alternatives = sorted(p for p in candidates if alternative_directory(p))
        # Hardware/core identity owns each family, not a title-substring heuristic.
        for path in [primary, *alternatives]:
            proof = source['metadata'].get(path)
            require(proof is not None and proof['rbf'] == row['core_reference'], 'Missing FGC MRA identity proof')
            validate_metadata(proof, path, db['files'][path])
            require(not re.search(r'(?i)(?:hack|bootleg|phoenix|rainbow|arranged)', Path(path).name),
                    'Modified FGC alternative requires review: '+path)
            target = DESTINATION+path[len('_Arcade'):]
            require(target not in result['files'], 'FGC MRA destination collision')
            result['files'][target] = {**copy.deepcopy(db['files'][path]), 'url': effective_url(db,path,db['files'][path])}
            selected.add(path)
        matching = {p:r for p,r in db['files'].items() if p.startswith('_Arcade/cores/')
                    and core_matches_reference(Path(p).name, row['core_reference'])}
        chosen = latest_authoritative_cores(matching, {'identities':[row['core_reference']],
                 'immutable_url_prefix':'https://raw.githubusercontent.com/'+AUTHORITY+'/'}, db['base_files_url'])
        require(len(chosen) == 1, 'FGC required core missing/ambiguous')
        cores.update(chosen)
        matches.append({**row, 'primary_source':primary, 'alternative_count':len(alternatives),
                        'status':'PENDING VALIDATION'})
    for path, record in cores.items():
        proof = source['core_proofs'].get(path)
        require(proof is not None and proof['hash'] == record['hash'] and proof['size'] == record['size']
                and proof['url'] == effective_url(db,path,record) and re.fullmatch('[0-9a-f]{64}', proof['sha256']),
                'Missing verified FGC core payload: '+path)
        target = DESTINATION+'/cores/'+Path(path).name
        result['files'][target] = {**copy.deepcopy(record), 'url':effective_url(db,path,record)}
    # Reuse the current original standalone installers, native ZIPs and Pinedra drop-in.
    native_databases = {}
    launcher_bytes = {}
    for name, item in source['native'].items():
        c,_ = load_module(name,root)
        raw = None
        if name != 'pinedra-gpu':
            sha = item['snapshot']['archive_sha256']
            raw = (Path(root)/'dist'/name/('runtime-'+sha+'.zip')).read_bytes()
            verify_runtime_zip(raw, item['snapshot'], c)
            with zipfile.ZipFile(io.BytesIO(raw)) as archive:
                launcher_bytes.update({p:archive.read(p) for p in archive.namelist() if p.endswith('.mgl')})
        expected, _, _ = native_generate(c, item['snapshot'], raw, root)
        require(expected == item['database'], 'FGC native installer ownership or activation mismatch')
        native_databases[name] = expected
    require(set(native_databases) == set(NATIVE), 'FGC native dependency inventory changed')
    aggregate_config = {**config, 'source_mode':'complete', 'include_required_cores':False}
    native, _ = merge_complete(aggregate_config, native_databases, registry(root)['modules'], root)
    for category in ('files','folders'):
        result[category].update(native[category])
    result['archives'] = native['archives']
    result['timestamp'] = max(result['timestamp'],native['timestamp'])
    for row in inventory['rows']:
        if row['authority'] == AUTHORITY: continue
        upper = 'MVC2' if row['authority'].startswith('gibletto/mvc2') else 'CVS2'
        primary = '_Other/'+row['primary_filename']
        require(primary in launcher_bytes, 'Native primary launcher disappeared')
        from tools.common.native_runtime import arcade_launchers, NAV
        module='naomi-mvc2' if upper=='MVC2' else 'naomi-cvs2'
        game=module.removeprefix('naomi-')
        label=arcade_launchers(game,upper)[primary]
        primary_record=source['native'][module]['database']['files'][NAV+'/'+label]
        result['files'][DESTINATION+'/'+label] = copy.deepcopy(primary_record)
        alternatives = sorted(p for p in launcher_bytes if p.startswith('_Other/'+upper+' ') and p != primary)
        for path in alternatives:
            data = launcher_bytes[path]
            resource = 'launchers/'+Path(path).name
            resources[resource] = data
            alternative_label=row['canonical_title']+Path(path).name[len(upper):]
            result['files'][DESTINATION+'/_alternatives/'+row['canonical_title']+'/'+alternative_label] = {
                'hash':hashlib.md5(data).hexdigest(), 'size':len(data), 'tags':[],
                'url':result['base_files_url']+'dist/arcade-fgc/'+quote(resource)}
        matches.append({**row,'primary_source':primary,'alternative_count':len(alternatives),'status':'PENDING VALIDATION'})
    # Original Coin-Op folder records accompany selected MRA paths without changing metadata.
    for path, record in db['folders'].items():
        if path == '_Arcade/cores' or any(p.startswith(path+'/') for p in selected):
            target = DESTINATION+path[len('_Arcade'):]
            result['folders'][target] = copy.deepcopy(record)
    for path in result['files']:
        for i in range(1,len(path.split('/'))):
            result['folders'].setdefault('/'.join(path.split('/')[:i]), {'tags':[]})
    result['files'] = dict(sorted(result['files'].items(), key=lambda kv:kv[0].casefold()))
    FGCPolicy().validate_schema(result,config)
    from tools.common.filters import filter_counts, installable, parse_filter
    parsed = parse_filter(result['default_options']['filter'],result['tag_dictionary'])
    native_files = expanded_inventory(native)['files']
    require(all(installable(r,parsed) for r in native_files.values()), 'Coin-Op defaults suppress native dependencies')
    report = {'primary_games':len(matches), 'primary_mras':len(matches)-2, 'primary_mgls':2,
              'alternative_mras':len(selected)-(len(matches)-2),
              'alternative_mgls':sum(m['alternative_count'] for m in matches if m['authority']!=AUTHORITY),
              'current_cores':len(cores),'native_dependency_files':len(native_files),
              'generated_files':len(expanded_inventory(result)['files']),
              'generated_folders':len(expanded_inventory(result)['folders']),
              'complete_inclusion':False, 'mra_content_differences':0, 'effective_source_urls_changed':0,
              'destination_conflicts':0, **filter_counts(result)}
    return result, resources, sorted(matches,key=lambda m:m['canonical_title'].casefold()), report


def build_collection(config, output_root=None, root=ROOT, source=None, source_cache=None):
    inventory = master(root)
    source = copy.deepcopy(source) if source is not None else sources(root,source_cache)
    db = source['database']
    references = source['references']
    identities = {r['core_reference'] for r in inventory['rows'] if r['authority']==AUTHORITY}
    selected = {p:r for p,r in db['files'].items() if is_mra(p) and references.get(p) in identities}
    def evidence(item):
        path,record = item
        payload = fetch(effective_url(db,path,record))
        return path,metadata(payload,path,record)
    missing = [(p,r) for p,r in selected.items() if p not in source['metadata']]
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        source['metadata'].update(pool.map(evidence,missing))
    candidates = {p:r for p,r in db['files'].items() if p.startswith('_Arcade/cores/')
                  and any(core_matches_reference(Path(p).name,ref) for ref in identities)}
    chosen = latest_authoritative_cores(candidates,{'identities':sorted(identities),
             'immutable_url_prefix':'https://raw.githubusercontent.com/'+AUTHORITY+'/'},db['base_files_url'])
    def core_evidence(item):
        path,record=item
        url=effective_url(db,path,record);payload=fetch(url)
        require(len(payload)==record['size'] and hashlib.md5(payload).hexdigest()==record['hash'], 'FGC core hash/size mismatch')
        return path,{'hash':record['hash'],'size':record['size'],'url':url,'sha256':digest(payload)}
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        source['core_proofs'].update(pool.map(core_evidence,[(p,r) for p,r in chosen.items() if p not in source['core_proofs']]))
    database,resources,matches,report = generate(config,inventory,source,root)
    directory=Path(output_root) if output_root else Path(root)/'dist'/config['name']
    prior_path=directory/'manifest.json'
    if prior_path.exists():
        prior=parse_json(prior_path.read_bytes())['validation']['alternative_mras']
        lost=prior-report['alternative_mras']
        require(not (lost>=5 and lost/max(prior,1)>0.20), 'Unexpected FGC alternative inventory loss; retain last known-good output')
    artifact=package(database)
    manifest={'module':config['name'],'policy_version':config['policy_version'],'source_mode':'collection',
              'master_sha256':digest(canonical_json(inventory)),'source_inventory':source,
              'source_semantic_sha256':digest(canonical_json(source)), 'matches':matches,'validation':report,
              'generated_zip_sha256':digest(artifact),'generated_semantic_sha256':digest(canonical_json(database))}
    directory=Path(output_root) if output_root else Path(root)/'dist'/config['name']
    changed=atomic_write(directory/(config['name']+'.json.zip'),artifact)
    changed=atomic_write(directory/'manifest.json',canonical_json(manifest)) or changed
    changed=atomic_write(directory/'coverage.md',coverage_report(matches,report)) or changed
    for name,data in resources.items(): changed=atomic_write(directory/name,data) or changed
    return {'module':config['name'],'changed':changed,**report}


def verify_collection(config,root=ROOT):
    directory=Path(root)/'dist'/config['name']
    manifest=parse_json((directory/'manifest.json').read_bytes())
    require(manifest['module']==config['name'] and manifest['policy_version']==config['policy_version'],
            'FGC manifest identity mismatch')
    inventory=master(root)
    require(manifest['master_sha256']==digest(canonical_json(inventory)), 'FGC master fingerprint mismatch')
    require(manifest['source_semantic_sha256']==digest(canonical_json(manifest['source_inventory'])), 'FGC source fingerprint mismatch')
    expected,resources,matches,report=generate(config,inventory,manifest['source_inventory'],root)
    raw=(directory/(config['name']+'.json.zip')).read_bytes()
    require(unpack(raw)==expected and digest(raw)==manifest['generated_zip_sha256']
            and digest(canonical_json(expected))==manifest['generated_semantic_sha256'], 'FGC database differs from verified sources')
    require(manifest['matches']==matches and manifest['validation']==report, 'FGC report differs from verified selection')
    for name,data in resources.items():require((directory/name).read_bytes()==data, 'FGC launcher source bytes differ')
    require(set(p.relative_to(directory).as_posix() for p in directory.rglob('*') if p.is_file()) ==
            {'arcade-fgc.json.zip','manifest.json','coverage.md',*resources}, 'Unexpected FGC generated resource')
    require((directory/'coverage.md').read_bytes()==coverage_report(matches,report), 'Stale FGC coverage report')
    require((Path(root)/'docs/arcade-fgc-master.md').read_bytes()==public_master(inventory), 'FGC public/canonical master mismatch')
    return expected,manifest


def public_master(inventory):
    lines=['# Arcade FGC Master', '', 'Version 1: 33 approved titles. Stable row identities and primary filenames come from '
           '[the canonical master](../data/arcade-fgc-master.json). New games and primary revision changes require review.', '',
           '| Game | Hardware | Source | Primary filename | Revision review |',
           '|---|---|---|---|---|']
    for row in sorted(inventory['rows'],key=lambda r:r['canonical_title'].casefold()):
        authority='Coin-Op Collection' if row['authority']==AUTHORITY else 'gibletto / Pinedra'
        lines.append('| '+row['canonical_title']+' | '+row['hardware_system']+' | '+authority+' | '+row['primary_filename']+' | UNDER EVALUATION |')
    lines += ['', 'This is the approved inventory, not a claim of independent PCB parity or tournament acceptance.',
              'See [installation and the acceptance plan](arcade-fgc.md).', '']
    return '\n'.join(lines).encode('utf-8')


def coverage_report(matches,report):
    lines=['# Arcade FGC inventory', '', 'Generated from the versioned 33-title master and verified source snapshots. '
           'Physical MiSTer and gameplay acceptance remain PENDING VALIDATION.', '',
           '| Measure | Count |','|---|---:|']
    for key in ('primary_games','primary_mras','primary_mgls','alternative_mras','alternative_mgls',
                'current_cores','native_dependency_files','generated_files','generated_folders'):
        lines.append('| '+key.replace('_',' ')+' | '+str(report[key])+' |')
    lines += ['', 'Primaries are flat. Coin-Op alternatives retain their original recursive hierarchy. '
              'NAOMI alternatives are grouped beneath _alternatives/Marvel vs. Capcom 2 and _alternatives/Capcom vs. SNK 2. '
              'There are zero primary game subfolders. Structural folder counts include shared native installation paths.', '',
              '| Game | Primary source | Alternatives | Hardware acceptance |',
              '|---|---|---:|---|']
    for row in matches:
        lines.append('| '+row['canonical_title']+' | '+row['primary_source']+' | '+str(row['alternative_count'])+' | '+row['status']+' |')
    lines += ['', 'Source integrity is VALIDATED; competitive primary revision selection is UNDER EVALUATION. '
              'See [source rules and acceptance](../../docs/arcade-fgc.md).', '']
    return '\n'.join(lines).encode('utf-8')
