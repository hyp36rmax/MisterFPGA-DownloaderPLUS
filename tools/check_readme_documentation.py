"""Report README hardware inventory and local documentation link mismatches."""
import json
import configparser
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit

if __package__ in (None, ''):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools.check_module_catalog import published_inventory
from tools.common.arcade_systems import ROOT, PUBLIC_BASE, NAMESPACE, eligible_modules, registry
from tools.common.engine import load_module, discover_modules
from tools.common.database import ValidationError, unpack
from tools.common.archives import expanded_inventory
from tools.common.file_types import is_mra, alternative_directory


def system_inventory(root=ROOT):
    published = {item['name'] for item in published_inventory(root)}
    entries = registry(root)['modules']
    groups = json.loads((root / 'docs/arcade-systems-presentation.json').read_text(encoding='utf-8'))
    owners = {}
    active, reserve = {}, {item['display_name'] for item in registry(root).get('catalog_only_systems',[])}
    for module in eligible_modules(root):
        if module not in published:
            raise ValidationError('Registered system lacks published artifact: ' + module)
        entry = entries[module]
        for destination in entry['destination_roots']:
            name = destination.rsplit('/', 1)[1][1:]
            if entry['management_state'] == 'reserve':
                reserve.add(name)
                continue
            matches = [g for g in groups if name == g['prefix'] or name.startswith(g['prefix'] + ' ')]
            if len(matches) != 1:
                raise ValidationError('System grouping needs review: ' + name)
            group = matches[0]
            label = name[len(group['prefix']) + 1:] if group['strip_prefix'] and name != group['prefix'] else name
            key = (group['group'], label)
            from tools.common.native_runtime import shares_navigation
            if key in active and not shares_navigation(owners[key],module,destination):
                raise ValidationError('Duplicate registry system: ' + name)
            active[key] = name
            owners[key] = module
    return active, reserve


def validate_systems(text, active, reserve):
    issues, seen, reserve_seen = [], set(), set()
    section = text.split('## Available Arcade Systems\n', 1)[1].split('\n## ', 1)[0]
    available, reserved = section.split('### Reserve Systems\n', 1)
    for line in available.splitlines():
        if not line.startswith('|'):
            continue
        cells = [c.strip() for c in line.strip('|').split('|')]
        if cells[0] == 'Manufacturer or family' or set(cells[0]) <= {'-', ':'}:
            continue
        if len(cells) != 2:
            issues.append('Invalid systems table row: ' + line)
            continue
        for label in cells[1].split(', '):
            key = (cells[0], label)
            if key in seen:
                issues.append('Duplicate system: ' + str(key))
            seen.add(key)
            if key not in active:
                issues.append('Unavailable or incorrectly grouped system: ' + str(key))
    for line in reserved.splitlines():
        if line.startswith('- '):
            name = line[2:]
            if name in reserve_seen:
                issues.append('Duplicate Reserve system: ' + name)
            reserve_seen.add(name)
            if name not in reserve:
                issues.append('Unavailable or misclassified Reserve system: ' + name)
    issues.extend('Missing system: ' + str(key) for key in sorted(active.keys() - seen))
    issues.extend('Missing Reserve system: ' + name for name in sorted(reserve - reserve_seen))
    return issues


def individual_inventory(root=ROOT):
    """Read published individual identities and artifacts; grouping is presentation only."""
    entries = registry(root)['modules']
    groups = json.loads((root / 'docs/arcade-systems-presentation.json').read_text(encoding='utf-8'))
    inventory = []
    for item in published_inventory(root):
        entry = entries.get(item['name'])
        if load_module(item['name'],root)[0].get('source_mode')=='native-runtime' and item['name']!='namco-system246':
            continue  # Separate native setup subscriptions are documented outside hardware-only choices.
        if not entry or (entry['management_state'] == 'reserve' and load_module(item['name'],root)[0].get('source_mode') not in {'coinop-family','asset-backed'}) or not item['destination'].startswith(NAMESPACE):
            continue
        name = item['destination'].rstrip('/').rsplit('/', 1)[1][1:]
        matches = [g for g in groups if name == g['prefix'] or name.startswith(g['prefix'] + ' ')]
        if len(matches) != 1:
            raise ValidationError('Individual subscription grouping needs review: ' + name)
        config, _ = load_module(item['name'], root)
        inventory.append({'group': matches[0]['group'], 'db_id': config['derived_db_id'],
                          'url': PUBLIC_BASE + 'dist/' + item['name'] + '/' + item['artifact']})
    return inventory


def validate_individuals(text, inventory):
    issues, seen = [], set()
    expected = {item['db_id']: item for item in inventory}
    if '\n## Individual Arcade Systems\n' not in text:
        return ['Missing Individual Arcade Systems section']
    section = text.split('\n## Individual Arcade Systems\n', 1)[1].split('\n## ', 1)[0]
    group = None
    for block in re.split(r'(^### .+$)', section, flags=re.M):
        if block.startswith('### '):
            group = block[4:].strip()
            continue
        for contents in re.findall(r'```ini\n(.*?)\n```', block, re.S):
            parser = configparser.ConfigParser(interpolation=None)
            try:
                parser.read_string(contents)
            except configparser.Error as exc:
                issues.append('Invalid individual configuration in ' + str(group) + ': ' + str(exc))
                continue
            if parser.defaults():
                issues.append('Unexpected default configuration in ' + str(group))
            for identity in parser.sections():
                if identity in seen:
                    issues.append('Duplicate individual subscription: ' + identity)
                seen.add(identity)
                if identity not in expected:
                    issues.append('Unavailable or excluded individual subscription: ' + identity)
                    continue
                item = expected[identity]
                if group != item['group']:
                    issues.append('Incorrect subscription group: ' + identity)
                if dict(parser[identity]) != {'db_url': item['url']}:
                    issues.append('Incorrect subscription configuration or artifact URL: ' + identity)
    issues.extend('Missing individual subscription: ' + identity for identity in sorted(expected.keys() - seen))
    return issues


def documentation_issues(root=ROOT):
    issues = []
    files = [root / 'README.md', *sorted((root / 'docs').rglob('*.md')), *sorted((root / 'modules').rglob('*.md'))]
    for file in files:
        text = file.read_text(encoding='utf-8')
        for number, line in enumerate(text.splitlines(), 1):
            if 'gitee' in line.casefold():
                issues.append(f'{file.relative_to(root)}:{number}: public source wording')
            for target in re.findall(r'\]\(([^)]+)\)', line):
                target = target.split(' "', 1)[0].strip('<>')
                url = urlsplit(target)
                if url.scheme or target.startswith('//'):
                    continue
                destination = file.parent / unquote(url.path) if url.path else file
                if not destination.exists():
                    issues.append(f'{file.relative_to(root)}:{number}: missing link {target}')
                elif url.fragment and destination.suffix == '.md':
                    headings = re.findall(r'^#{1,6} (.+)$', destination.read_text(encoding='utf-8'), re.M)
                    anchors = {re.sub(r'[^\w\- ]', '', heading.lower()).replace(' ', '-') for heading in headings}
                    if unquote(url.fragment) not in anchors:
                        issues.append(f'{file.relative_to(root)}:{number}: missing heading {target}')
    return issues


def module_facts(root=ROOT):
    """Read documentation facts from published records, without rewriting any files."""
    entries=registry(root)['modules'];facts={}
    for name in discover_modules(root):
        config,_=load_module(name,root)
        artifact=root/'dist'/name/(name+'.json.zip')
        if not artifact.is_file():continue
        database=unpack(artifact.read_bytes());files=expanded_inventory(database)['files']
        mode=config.get('source_mode','transformation')
        status=entries[name]['management_state'].title() if name in entries else {
            'complete':'Aggregate','collection':'Collection'}.get(mode,'Standalone')
        authority=config.get('authority',config.get('upstream_db_id',config.get('repository')))
        if mode=='collection':authority='Multiple approved sources'
        facts[name]={'authority':authority,'status':status,'rbfs':sum(p.lower().endswith('.rbf') for p in files),
                     'primaries':sum(is_mra(p) and not alternative_directory(p) for p in files),
                     'alternatives':sum(is_mra(p) and bool(alternative_directory(p)) for p in files),'files':len(files),
                     'db_id':config['derived_db_id'],'url':PUBLIC_BASE+'dist/'+name+'/'+name+'.json.zip'}
    return facts


def table_rows(text,columns):
    header='| '+' | '.join(columns)+' |'
    lines=text.splitlines()
    if header not in lines:raise ValidationError('Missing documentation table: '+header)
    if lines.count(header)!=1:raise ValidationError('Duplicate documentation table: '+header)
    rows=[]
    for line in lines[lines.index(header)+2:]:
        if not line.startswith('|'):break
        cells=[v.strip().strip('`') for v in line.strip('|').split('|')]
        if len(cells)!=len(columns):raise ValidationError('Invalid documentation table row: '+line)
        rows.append(cells)
    return rows


def validate_current_tables(text,facts):
    issues=[];seen=set()
    for name,authority,status,cores in table_rows(text,['Module','Authority','Status','RBF records']):
        if name in seen:issues.append('Duplicate module facts: '+name)
        seen.add(name)
        if name not in facts:
            issues.append('Unavailable module facts: '+name);continue
        expected=facts[name]
        for field,value in [('authority',authority),('status',status),('rbfs',cores)]:
            if value!=str(expected[field]):issues.append('Incorrect '+field+' in module facts: '+name)
    issues.extend('Missing module facts: '+name for name in sorted(set(facts)-seen))
    expected_counts={label:str(facts['arcade-systems-complete'][key]) for label,key in
                     [('Primary MRAs','primaries'),('Alternative MRAs','alternatives'),('RBF records','rbfs'),('Unique file destinations','files')]}
    rows=table_rows(text,['Complete record','Count'])
    # Runtime releases can add approved files without editing public prose.
    # A live inventory reference must point to the exact verified Complete manifest.
    inventory_reference='[Complete manifest](../dist/arcade-systems-complete/manifest.json)'
    if dict(rows).get('Unique file destinations')==inventory_reference:
        expected_counts['Unique file destinations']=inventory_reference
    if len(rows)!=len(expected_counts) or dict(rows)!=expected_counts:issues.append('Incorrect current Complete inventory')
    return issues


def subscription_issues(text,expected):
    issues=[]
    for contents in re.findall(r'```ini\n(.*?)\n```',text,re.S):
        if not re.search(r'^\[hyp36rmax/MisterFPGA-DownloaderPLUS/',contents,re.M):continue
        parser=configparser.ConfigParser(interpolation=None)
        try:parser.read_string(contents)
        except configparser.Error as exc:
            issues.append('Invalid subscription example: '+str(exc));continue
        for identity in parser.sections():
            if not identity.startswith('hyp36rmax/MisterFPGA-DownloaderPLUS/'):continue
            if identity not in expected:issues.append('Unavailable subscription: '+identity)
            elif parser.get(identity,'db_url',fallback=None)!=expected[identity]:issues.append('Incorrect subscription URL: '+identity)
    return issues


def validate_installation_table(text,expected):
    rows=table_rows(text,['Installer owner','Installed file','Activation'])
    # Version slots describe release packages, not a second pinned release list.
    # installer_facts still verifies each exact package against published records.
    documented=[]
    for owner,path,activation in expected:
        from tools.common.native_runtime import GAMES
        game=GAMES.get(owner,('',))[0]
        if game and activation=='Package' and re.fullmatch(
                rf'Scripts/{game}-mister-\d+\.\d+(?:\.\d+)?\.tar\.gz',path):
            path=f'Scripts/{game}-mister-<version>.tar.gz'
        documented.append((owner,path,activation))
    if len(rows)!=len(documented) or {tuple(r) for r in rows}!=set(documented):
        return ['Incorrect current installer ownership or activation']
    return []


def installer_facts(root=ROOT):
    rows=[('pinedra-gpu','downloader_pinedra_gpu.ini','Next Update All')]
    from tools.common.native_runtime import GAMES
    for name,(game,upper,source) in GAMES.items():
        manifest=json.loads((root/'dist'/name/'manifest.json').read_bytes())
        rows.extend([(name,'Scripts/'+game+'_setup.sh','Manual'),
                     (name,'Scripts/'+manifest['source_snapshot']['asset']['name'],'Package')])
    rows.append(('naomi-mvc2','Scripts/downloaderplus_mvc2_setup_unlock_all.sh','Manual'))
    # The setup script is an official dependency, never a competing derived claim.
    official=json.loads((root/'dist/pinedra-gpu/manifest.json').read_bytes())['source_snapshot']['database']
    if 'Scripts/pinedra_setup.sh' not in official['files']:raise ValidationError('Official Pinedra setup record missing')
    rows.append(('pinedra_gpu','Scripts/pinedra_setup.sh','Manual'))
    for owner,path,_ in rows:
        if owner=='pinedra_gpu':continue
        files=expanded_inventory(unpack((root/'dist'/owner/(owner+'.json.zip')).read_bytes()))['files']
        if path not in files:raise ValidationError('Documented installer absent from published records: '+path)
    return rows


def current_documentation_issues(root=ROOT):
    facts=module_facts(root);issues=validate_current_tables((root/'docs/available-modules.md').read_text(encoding='utf-8'),facts)
    urls={r['db_id']:r['url'] for r in facts.values()}
    files=[root/'README.md',*sorted((root/'modules').glob('*/README.md'))]
    for name in facts:
        path=root/'modules'/name/'README.md'
        if not path.is_file():issues.append('Missing module README: '+name)
        else:
            config,_=load_module(name,root)
            expected=config.get('display_name')
            heading=path.read_text(encoding='utf-8').splitlines()[0].removeprefix('# ').removesuffix(' module')
            if expected and heading!=expected:issues.append('Outdated module name: '+name)
    # Historical report examples remain evidence of their inspected snapshot.
    for path in sorted((root/'docs').glob('*.md')):
        text=path.read_text(encoding='utf-8')
        if '<!-- documentation: historical -->' not in text[:1800]:files.append(path)
    for path in files:
        issues.extend(str(path.relative_to(root))+': '+issue for issue in subscription_issues(path.read_text(encoding='utf-8'),urls))
    issues+=validate_installation_table((root/'docs/naomi-pinedra.md').read_text(encoding='utf-8'),installer_facts(root))
    # Current CPS authority/inventory is data, not a hard-coded prose assertion.
    cps=table_rows((root/'docs/arcade-systems.md').read_text(encoding='utf-8'),['Module','Authority','Primaries','Alternatives','Cores'])
    expected={name:['Coin-Op Collection',str(facts[name]['primaries']),str(facts[name]['alternatives']),str(facts[name]['rbfs'])]
              for name in facts if load_module(name,root)[0].get('preserve_source_filter')}
    if len(cps)!=len(expected) or {r[0]:r[1:] for r in cps}!=expected:issues.append('Incorrect current CPS authority or inventory')
    return issues


def main():
    try:
        active, reserve = system_inventory()
        issues = validate_systems((ROOT / 'README.md').read_text(encoding='utf-8'), active, reserve)
        individuals = individual_inventory()
        issues += validate_individuals((ROOT / 'README.md').read_text(encoding='utf-8'), individuals)
        issues += documentation_issues()
        issues += current_documentation_issues()
        print(json.dumps({'available_systems': len(active), 'reserve_systems': len(reserve),
                          'individual_subscriptions': len(individuals),
                          'status': 'FAIL' if issues else 'PASS', 'issues': issues}, indent=2))
        return bool(issues)
    except (ValueError, IndexError, KeyError, OSError) as exc:
        print('README documentation validation failed: ' + str(exc), file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
