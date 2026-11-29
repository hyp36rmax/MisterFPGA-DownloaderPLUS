"""Source-verified native ARM releases; GPU ownership stays with Pinedra's database."""
import copy
import hashlib
import io
import re
import tarfile
import zipfile
from datetime import datetime
from pathlib import Path

from tools.common.database import atomic_write, canonical_json, digest, fetch, package, parse_json, unpack
from tools.common.repository import require, safe_path
from tools.common.arcade_systems import ROOT, PUBLIC_BASE, empty_database
from tools.common.archives import expanded_inventory, validate_archives
from tools.common.selection import safe_url

PINEDRA_URL='https://pinedra.ai/install/pinedra_gpu.json.zip'
NAV='_Arcade/_Arcade Systems/_SEGA NAOMI'
GAMES={'naomi-mvc2':('mvc2','MVC2','gibletto/mvc2-naomi-dc'),
       'naomi-cvs2':('cvs2','CVS2','gibletto/cvs2-naomi-dc')}


def validate_config(c):
    fields={'name','display_name','source_mode','authority','derived_db_id','policy_version',
            'target_folder','collection_scope','include_required_cores'}
    require(set(c)==fields and c['name'] in {*GAMES,'pinedra-gpu'},'Unapproved native component')
    require(c['source_mode']=='native-runtime' and c['derived_db_id']=='hyp36rmax/MisterFPGA-DownloaderPLUS/'+c['name']
            and c['policy_version']==1 and c['target_folder']=='_Arcade Systems/_SEGA NAOMI'
            and c['collection_scope']=='excluded' and c['include_required_cores'] is False,'Invalid native policy')
    require(c['authority']==(GAMES[c['name']][2] if c['name'] in GAMES else PINEDRA_URL),'Native authority mismatch')


def allowed_file(path, game, upper):
    fixed={f'MiSTer_{upper}',f'Scripts/{game}_setup.sh',f'games/{game}/MANIFEST',
           f'games/{game}/README.md',f'games/{game}/VERSION',f'games/{game}/{game}-pinedra',f'games/{game}/bin/{game}-pinedra'}
    if path in fixed:return True
    if re.fullmatch(r'_Other/'+upper+r' [A-Za-z0-9 ()-]+\.mgl',path):return True
    prefix=f'games/{game}/licenses/'
    return path.startswith(prefix) and (path.endswith(('.txt','.md','.cpp','.patch','.h','.sh'))
            or path.rsplit('/',1)[-1] in {'LICENSE','Makefile.'+game})


def shares_navigation(left,right,destination):
    return {left,right}<={*GAMES,'pinedra-gpu'} and destination==NAV


def installer_file(path,game):
    return re.fullmatch(r'Scripts/'+game+r'-mister-\d+\.\d+(?:\.\d+)?\.(?:tar\.gz|sha256)',path) is not None


def managed_destination(path, category):
    """Only approved native runtime files and their structural parents may leave Arcade Systems."""
    fixed={'Scripts/downloaderplus_mvc2_setup_unlock_all.sh','Scripts/pinedra_setup.sh'}
    for game,upper,_ in GAMES.values():
        if category=='files' and (allowed_file(path,game,upper) or installer_file(path,game)):return True
        if category=='folders':
            parents={f'games/{game}',f'games/{game}/bin',f'games/{game}/licenses',
                     f'games/{game}/licenses/MiSTer_{upper}'}
            if path in parents or path.startswith(f'games/{game}/licenses/'):return True
    if category=='files':return path in fixed
    return path in {'Scripts','games','_Other'}


def read_package(raw, game, upper):
    require(len(raw)<=32*1024*1024,'Native package exceeds size limit')
    files={};modes={};seen=set();total=0
    try:
        with tarfile.open(fileobj=io.BytesIO(raw),mode='r:gz') as archive:
            for member in archive.getmembers():
                path=member.name[2:] if member.name.startswith('./') else member.name
                if path in {'','.'}:continue
                safe_path(path.rstrip('/'))
                key=path.rstrip('/').casefold()
                require(key not in seen,'Case-insensitive native member collision: '+path);seen.add(key)
                require(member.isdir() or member.isfile(),'Native links/devices require explicit review: '+path)
                require(not member.mode & ~0o777,'Unsupported native permission bits')
                if member.isdir():continue
                require(allowed_file(path,game,upper),'Native package contains an unapproved or user-owned path: '+path)
                require(0<member.size<=16*1024*1024,'Invalid native member size')
                total+=member.size;require(total<=32*1024*1024,'Native expanded size limit')
                files[path]=archive.extractfile(member).read();modes[path]=member.mode
    except (tarfile.TarError,OSError) as exc:raise ValueError('Invalid native archive') from exc
    manifest_path=f'games/{game}/MANIFEST'
    require(manifest_path in files,'Native MANIFEST missing')
    listed={}
    for line in files[manifest_path].decode('utf-8').splitlines():
        require(re.fullmatch(r'[0-9a-f]{64}  .+',line) is not None,'Invalid native manifest line')
        path=line[66:];safe_path(path)
        require(path not in listed,'Duplicate native manifest path')
        listed[path]=line[:64]
    require(set(listed)==set(files)-{manifest_path},'Native manifest coverage differs from package')
    for path,sha in listed.items():require(digest(files[path])==sha,'Native member SHA-256 mismatch: '+path)
    required={f'MiSTer_{upper}',f'Scripts/{game}_setup.sh',f'games/{game}/{game}-pinedra',f'games/{game}/bin/{game}-pinedra',
              f'games/{game}/README.md',f'games/{game}/VERSION',f'games/{game}/licenses/LICENSE.txt',
              f'games/{game}/licenses/NOTICE.md',f'games/{game}/licenses/MiSTer_{upper}/LICENSE',
              f'games/{game}/licenses/MiSTer_{upper}/source/{game}_wrapper.cpp'}
    require(required<=set(files),'Missing native executable/setup dependency')
    for path in (f'MiSTer_{upper}',f'games/{game}/bin/{game}-pinedra'):
        data=files[path];require(data[:5]==b'\x7fELF\x01' and int.from_bytes(data[18:20],'little')==40,'Not a 32-bit ARM executable: '+path)
        require(modes[path]&0o111,'Source executable bit missing')
    import xml.etree.ElementTree as ET
    for path,data in files.items():
        if not path.endswith('.mgl'):continue
        require(not re.search(br'<!\s*(DOCTYPE|ENTITY)',data,re.I),'Unsupported MGL declaration')
        tree=ET.fromstring(data)
        require(tree.tag=='mistergamedescription' and tree.findtext('rbf')=='pinedra/config/Pinedra Collection', 'Unexpected native MGL dependency')
        require(tree.findtext('setname')==upper+' Pinedra' and tree.find('setname').get('same_dir')=='1','Unexpected native MGL identity')
        require(all(n.get('path') in {'arcade','arcade-0008','dc'} for n in tree.findall('file')),'Unknown native MGL mode')
    return files,modes


def runtime_zip(files,modes):
    output=io.BytesIO()
    with zipfile.ZipFile(output,'w',compression=zipfile.ZIP_STORED) as archive:
        for path,data in sorted(files.items()):
            info=zipfile.ZipInfo(path,(1980,1,1,0,0,0));info.create_system=3
            info.external_attr=(0o100000|modes[path])<<16
            archive.writestr(info,data)
    return output.getvalue()


def latest_snapshot(c,fetcher=fetch):
    if c['name']=='pinedra-gpu':
        raw=fetcher(PINEDRA_URL);database=unpack(raw,'pinedra_gpu.json')
        require(set(database)=={'v','db_id','timestamp','default_options','files','folders'} and database['db_id']=='pinedra_gpu','Unknown official Pinedra database')
        required={'pinedra/lib/libGL.so.1','pinedra/config/Pinedra Collection.rbf','Scripts/pinedra_setup.sh'}
        require(required<=set(database['files']),'Pinedra dependency disappeared')
        record=database['files']['Scripts/pinedra_setup.sh'];safe_url(record['url'])
        setup=fetcher(record['url'])
        require(len(setup)==record['size'] and hashlib.md5(setup).hexdigest()==record['hash'],'Official Pinedra setup checksum/size mismatch')
        return {'kind':'official-subscription','database':database,'zip_sha256':digest(raw),
                'setup_script':setup.decode('utf-8'),'setup_sha256':digest(setup)},None
    game,upper,repo=GAMES[c['name']]
    releases=parse_json(fetcher('https://api.github.com/repos/'+repo+'/releases?per_page=20'))
    stable=[r for r in releases if not r['draft'] and not r['prerelease']]
    require(bool(stable),'No stable native release')
    release=max(stable,key=lambda r:r['published_at']);tag=release['tag_name']
    require(re.fullmatch(r'\d+\.\d+(?:\.\d+)?',tag) is not None,'Unknown native release version')
    asset_name=f'{game}-mister-{tag}.tar.gz';checksum_name=f'{game}-mister-{tag}.sha256'
    assets={a['name']:a for a in release['assets']}
    require(asset_name in assets and checksum_name in assets,'Missing stable native assets')
    asset=assets[asset_name];checksum_asset=assets[checksum_name]
    prefix=f'https://github.com/{repo}/releases/download/{tag}/'
    require(asset['browser_download_url']==prefix+asset_name and checksum_asset['browser_download_url']==prefix+checksum_name,'Non-authoritative native asset URL')
    raw=fetcher(asset['browser_download_url']);checks=fetcher(checksum_asset['browser_download_url'])
    require(len(raw)==asset['size'] and asset.get('digest')=='sha256:'+digest(raw),'Release asset digest/size mismatch')
    require(checksum_asset.get('digest')=='sha256:'+digest(checks),'Checksum asset digest mismatch')
    published={line[66:].lstrip('*'):line[:64] for line in checks.decode('ascii').splitlines() if re.fullmatch(r'[0-9a-f]{64} [ *].+',line)}
    require(published.get(asset_name)==digest(raw),'Published native checksum does not match archive')
    files,modes=read_package(raw,game,upper)
    require(files[f'games/{game}/VERSION'].decode().strip()==tag,'Native VERSION differs from release')
    commit=parse_json(fetcher('https://api.github.com/repos/'+repo+'/commits/'+tag))
    require(re.fullmatch('[0-9a-f]{40}',commit['sha']) is not None,'Invalid native source revision')
    entries={p:{'hash':hashlib.md5(b).hexdigest(),'sha256':digest(b),'size':len(b),'mode':modes[p]} for p,b in files.items()}
    tested=re.search(rb'^TESTED=(\d{8})$',files[f'Scripts/{game}_setup.sh'],re.M)
    require(tested is not None,'Native setup no longer declares its tested Pinedra release')
    # Download counters and API user objects are not release identity.
    release={k:release[k] for k in ('id','tag_name','published_at','draft','prerelease','html_url')}
    asset={k:asset[k] for k in ('id','name','size','digest','browser_download_url')}
    checksum_asset={k:checksum_asset[k] for k in ('id','name','size','digest','browser_download_url')}
    snapshot={'tested_pinedra_release':int(tested.group(1)), 'kind':'game-release','repository':repo,'release':release,'source_revision':commit['sha'],
              'asset':asset,'checksum_asset':checksum_asset,'checksum_text':checks.decode('ascii'),
              'archive_sha256':digest(raw),'archive_md5':hashlib.md5(raw).hexdigest(),'entries':entries}
    return snapshot,runtime_zip(files,modes)


def validate_snapshot(c,snapshot):
    if c['name']=='pinedra-gpu':
        require(snapshot['kind']=='official-subscription' and snapshot['database']['db_id']=='pinedra_gpu','Pinedra source identity mismatch')
        require(re.fullmatch('[0-9a-f]{64}',snapshot['zip_sha256']) is not None,'Invalid Pinedra provenance')
        setup=snapshot['setup_script'].encode('utf-8');record=snapshot['database']['files']['Scripts/pinedra_setup.sh']
        require(len(setup)==record['size'] and hashlib.md5(setup).hexdigest()==record['hash']
                and digest(setup)==snapshot['setup_sha256'],'Official Pinedra setup source integrity failure')
        safe_url(record['url'])
        return
    game,upper,repo=GAMES[c['name']]
    release=snapshot['release'];tag=release['tag_name']
    require(snapshot['kind']=='game-release' and snapshot['repository']==repo and not release['draft'] and not release['prerelease'],'Native source approval mismatch')
    require(re.fullmatch(r'\d+\.\d+(?:\.\d+)?',tag) is not None and re.fullmatch('[0-9a-f]{40}',snapshot['source_revision']) is not None,'Invalid native source revision/version')
    require(re.fullmatch('[0-9a-f]{64}',snapshot['archive_sha256']) is not None,'Invalid native archive identity')
    asset=snapshot['asset'];checks=snapshot['checksum_asset'];prefix=f'https://github.com/{repo}/releases/download/{tag}/'
    require(asset['name']==f'{game}-mister-{tag}.tar.gz' and asset['browser_download_url']==prefix+asset['name'],'Native asset authority mismatch')
    require(checks['name']==f'{game}-mister-{tag}.sha256' and checks['browser_download_url']==prefix+checks['name'],'Native checksum authority mismatch')
    require(asset['digest']=='sha256:'+snapshot['archive_sha256'] and checks['digest']=='sha256:'+digest(snapshot['checksum_text'].encode('ascii')),'Native published digest contract mismatch')
    published={line[66:].lstrip('*'):line[:64] for line in snapshot['checksum_text'].splitlines() if re.fullmatch(r'[0-9a-f]{64} [ *].+',line)}
    require(published.get(asset['name'])==snapshot['archive_sha256'],'Native published checksum contract mismatch')


def helper(c,root=ROOT,tested_release=None,asset_name=None):
    require(c['name']=='naomi-mvc2','Only MVC2 has an optional DownloaderPLUS setup helper')
    template='mvc2_setup_unlock_all.sh'
    data=(Path(root)/'tools/templates'/template).read_bytes()
    data=data.replace(b'__MIN_PINEDRA__',str(tested_release).encode()).replace(b'__PACKAGE_NAME__',asset_name.encode()).replace(b'__CHECKSUM_NAME__',asset_name.replace('.tar.gz','.sha256').encode())
    return data


def generate(c,snapshot,zip_raw=None,root=ROOT):
    validate_config(c);validate_snapshot(c,snapshot);name=c['name'];resources={}
    timestamp=snapshot['database']['timestamp'] if name=='pinedra-gpu' else int(datetime.fromisoformat(snapshot['release']['published_at'].replace('Z','+00:00')).timestamp())
    result=empty_database(c,timestamp)
    for path in ('_Arcade','_Arcade/_Arcade Systems',NAV):result['folders'][path]={'tags':[]}
    def own(path,data,resource):
        result['files'][path]={'hash':hashlib.md5(data).hexdigest(),'size':len(data),'tags':[],
            'url':PUBLIC_BASE+'dist/'+name+'/'+resource}
    if name=='naomi-mvc2':
        resources['setup.sh']=helper(c,root,snapshot['tested_pinedra_release'],snapshot['asset']['name'])
        own('Scripts/downloaderplus_mvc2_setup_unlock_all.sh',resources['setup.sh'],'setup.sh')
    guidance=(c['display_name']+'\n\nNative ARM/Pinedra integration. Initial setup is required.\n'
        'Pinedra is maintained by its original pinedra_gpu database. Game data is user-supplied.\n'
        'Use the individual Arcade MGL launchers in SEGA NAOMI after setup; original _Other launchers remain available.\n'
        'See https://github.com/hyp36rmax/MisterFPGA-DownloaderPLUS/blob/main/docs/naomi-pinedra.md\n').encode()
    if name=='pinedra-gpu':
        original=snapshot['database']['files']['Scripts/pinedra_setup.sh']
        result['files']['Scripts/pinedra_setup.sh']={k:original[k] for k in ('hash','size','url')}
        result['files']['Scripts/pinedra_setup.sh']['tags']=[]
        guidance=b'Installs only the unchanged official pinedra_setup.sh from its upstream URL. Enable the official pinedra_gpu database and run the script manually after Update All. No subscriptions or GPU binaries are installed by DownloaderPLUS.\n'
    resources['readme.txt']=guidance
    if name in GAMES:
        game,upper,_=GAMES[name]
        require(zip_raw is not None,'Runtime ZIP missing')
        # Copy only the original Arcade launcher bytes; no custom main or GPU binary is moved.
        with zipfile.ZipFile(io.BytesIO(zip_raw)) as archive:
            launcher=archive.read(f'_Other/{upper} Arcade (Pinedra).mgl')
        resources['launcher.mgl']=launcher
        own(NAV+f'/{upper} Arcade (Pinedra).mgl',launcher,'launcher.mgl')
        runtime_name='runtime-'+snapshot['archive_sha256']+'.zip'
        resources[runtime_name]=zip_raw
        entries=snapshot['entries'];summary={'v':1,'files':{},'folders':{}}
        for path,r in entries.items():
            require(allowed_file(path,game,upper),'Unapproved native snapshot path')
            summary['files'][path]={'hash':r['hash'],'size':r['size'],'tags':[],'arc_id':'runtime','arc_at':path}
            for i in range(1,len(path.split('/'))):summary['folders']['/'.join(path.split('/')[:i])]={'tags':[],'arc_id':'runtime'}
        result['archives']={'runtime':{'archive_file':{'hash':hashlib.md5(zip_raw).hexdigest(),'size':len(zip_raw),'url':PUBLIC_BASE+'dist/'+name+'/'+runtime_name},
              'base_files_url':PUBLIC_BASE+'dist/'+name+'/unused/', 'description':c['display_name']+' original runtime files',
              'extract':'selective','format':'zip','raw_files_size':sum(r['size'] for r in entries.values()),
              'summary_inline':summary}}
        asset=snapshot['asset'];checks=snapshot['checksum_asset']
        result['files']['Scripts/'+asset['name']]={'hash':snapshot['archive_md5'],'size':asset['size'],'tags':[],'url':asset['browser_download_url']}
        checksum=snapshot['checksum_text'].encode('ascii')
        result['files']['Scripts/'+checks['name']]={'hash':hashlib.md5(checksum).hexdigest(),'size':len(checksum),'tags':[],'url':checks['browser_download_url']}

    for path in result['files']:
        for i in range(1,len(path.split('/'))):result['folders']['/'.join(path.split('/')[:i])]={'tags':[]}
    NativePolicy().validate_schema(result,c)
    report={'generated_files':len(expanded_inventory(result)['files']),'generated_folders':len(expanded_inventory(result)['folders']),
            'automatic_runtime_updates':name in GAMES,'initial_setup_required':True,'gpu_records_owned':0,'user_configuration_records':0,
            'arcade_launchers_enabled':name in GAMES,'include_in_complete':True,'primary_mras':0,'alternative_mras':0,'current_cores':0}
    return result,resources,report


class NativePolicy:
    def destination(self,path,category):return path
    def validate_schema(self,d,c):
        validate_config(c)
        require(set(d)=={'v','timestamp','db_id','db_url','base_files_url','default_options','tag_dictionary','files','folders'}|({'archives'} if c['name'] in GAMES else set()),'Unknown native database schema')
        require(d['v']==1 and d['db_id']==c['derived_db_id'] and d['tag_dictionary']=={} and d['default_options']=={'filter':'[MiSTer]'},'Invalid native database identity/defaults')
        if 'archives' in d:validate_archives(d,{'derived_db_id':c['derived_db_id'],'selection_archives':['runtime'],'selection_tags':[]},rootless_selective=True)
        if 'archives' in d:require('target_folder' not in d['archives']['runtime'],'Selective native ZIP must use original full member paths')
        inventory=expanded_inventory(d);seen=set()
        for category in ('files','folders'):
            for path,record in inventory[category].items():
                safe_path(path);require(path.casefold() not in seen,'Native destination collision');seen.add(path.casefold())
                require(not path.startswith(('pinedra/','config/','linux/')) and not path.endswith(('.cfg','.ini','.chd','.gdi','.iso','.map','.vmu')),'User/GPU-owned path in native database: '+path)
                require(record.get('tags')==[],'Unexpected native filtering')
                if category=='files':
                    game=GAMES.get(c['name'],('',))[0]
                    approved=(game and path==NAV+f'/{GAMES[c["name"]][1]} Arcade (Pinedra).mgl') or (c['name']=='naomi-mvc2' and path=='Scripts/downloaderplus_mvc2_setup_unlock_all.sh')
                    approved=approved or (c['name']=='pinedra-gpu' and path=='Scripts/pinedra_setup.sh')
                    approved=approved or (game and (allowed_file(path,game,GAMES[c['name']][1]) or installer_file(path,game)))
                    require(approved,'Native path outside approved ownership: '+path)
                    require(re.fullmatch('[0-9a-f]{32}',record.get('hash','')) is not None and type(record.get('size')) is int and record['size']>0,'Invalid native payload')
                    if 'url' in record:safe_url(record['url'])


def verify_runtime_zip(raw,snapshot,c):
    game,upper,_=GAMES[c['name']]
    files={};modes={}
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        names=[i.filename for i in archive.infolist()]
        require(len(names)==len(set(p.casefold() for p in names)) and set(names)==set(snapshot['entries']),'Native ZIP inventory mismatch')
        for info in archive.infolist():
            path=info.filename;safe_path(path);require(allowed_file(path,game,upper),'Unapproved ZIP member')
            require(info.compress_type==zipfile.ZIP_STORED and not info.flag_bits&1,'Unsupported native ZIP encoding')
            r=snapshot['entries'][path];data=archive.read(path);mode=(info.external_attr>>16)&0o777
            require((len(data),digest(data),hashlib.md5(data).hexdigest(),mode)==(r['size'],r['sha256'],r['hash'],r['mode']),'Native ZIP source parity failure: '+path)
            files[path]=data;modes[path]=mode
    require(runtime_zip(files,modes)==raw,'Native ZIP is not deterministic')
    require(files[f'games/{game}/VERSION'].decode().strip()==snapshot['release']['tag_name'],'Native ZIP release VERSION differs')
    tested=re.search(rb'^TESTED=(\d{8})$',files[f'Scripts/{game}_setup.sh'],re.M)
    require(tested is not None and snapshot['tested_pinedra_release']==int(tested.group(1)),'Native Pinedra version contract differs from original setup')
    # Validate the original manifest again, without extracting or executing its files.
    manifest=files[f'games/{game}/MANIFEST'].decode('utf-8')
    listed={line[66:]:line[:64] for line in manifest.splitlines()}
    require(set(listed)==set(files)-{f'games/{game}/MANIFEST'},'Native ZIP MANIFEST differs')
    require(all(digest(files[p])==sha for p,sha in listed.items()),'Native ZIP manifest checksum failure')


def build(c,upstream_file=None,output_root=None,source_cache=None):
    cache={} if source_cache is None else source_cache
    if upstream_file:
        fixture=parse_json(Path(upstream_file).read_bytes());snapshot=fixture['snapshot'];zip_raw=Path(fixture['zip']).read_bytes() if fixture.get('zip') else None
    else:
        key=('native-runtime',c['name'])
        if key not in cache:cache[key]=latest_snapshot(c)
        snapshot,zip_raw=cache[key]
    if c['name'] in GAMES:verify_runtime_zip(zip_raw,snapshot,c)
    database,resources,report=generate(c,snapshot,zip_raw)
    raw=package(database)
    manifest={'module':c['name'],'policy_version':c['policy_version'],'source_mode':'native-runtime','source_snapshot':snapshot,
              'source_semantic_sha256':digest(canonical_json(snapshot)),'generated_zip_sha256':digest(raw),
              'generated_semantic_sha256':digest(canonical_json(database)),'validation':report}
    directory=Path(output_root) if output_root else ROOT/'dist'/c['name'];changed=False
    for path,data in {**resources,c['name']+'.json.zip':raw,'manifest.json':canonical_json(manifest)}.items():changed=atomic_write(directory/path,data) or changed
    return {'module':c['name'],'changed':changed,**report}


def verify(c,root=ROOT):
    directory=Path(root)/'dist'/c['name'];manifest=parse_json((directory/'manifest.json').read_bytes())
    snapshot=manifest['source_snapshot'];raw=(directory/(c['name']+'.json.zip')).read_bytes();database=unpack(raw)
    validate_snapshot(c,snapshot)
    zip_raw=(directory/('runtime-'+snapshot['archive_sha256']+'.zip')).read_bytes() if c['name'] in GAMES else None
    if zip_raw is not None:verify_runtime_zip(zip_raw,snapshot,c)
    expected,resources,report=generate(c,snapshot,zip_raw,root)
    require(database==expected and manifest['validation']==report,'Native source/output comparison failed')
    require(manifest['module']==c['name'] and manifest['policy_version']==c['policy_version'] and manifest['source_mode']=='native-runtime','Native manifest identity mismatch')
    require(manifest['source_semantic_sha256']==digest(canonical_json(snapshot)) and manifest['generated_zip_sha256']==digest(raw)
            and manifest['generated_semantic_sha256']==digest(canonical_json(database)),'Native manifest digest failure')
    for path,data in resources.items():require((directory/path).read_bytes()==data,'Native resource changed: '+path)
    return database,manifest
