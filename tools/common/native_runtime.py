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
PINEDRA_DROP_IN='downloader_pinedra_gpu.ini'
PINEDRA_FILTER='pinedra vr2core'
PINEDRA_CONFIG=('[pinedra_gpu]\ndb_url = '+PINEDRA_URL+'\nfilter = '+PINEDRA_FILTER+'\n').encode('ascii')
NAV='_Arcade/_Arcade Systems/_SEGA NAOMI'
GAMES={'naomi-mvc2':('mvc2','MVC2','gibletto/mvc2-naomi-dc'),
       'naomi-cvs2':('cvs2','CVS2','gibletto/cvs2-naomi-dc'),
       'naomi-cvspro':('cvspro','CVSPRO','gibletto/cvs-naomi-dc'),
       'naomi-doa2':('doa2','DOA2','gibletto/doa2-naomi'),
       'namco-system246':('cfj','CFJ','gibletto/capcom-fighting-jam-decomp')}
NEW_GAMES={'cvspro','doa2','cfj'}
SYSTEM246='_Arcade/_Arcade Systems/_NAMCO SYSTEM 246'
SIGNED_RELEASES={
    'cvspro':('cvspro-update','ad23c9f559a3ff35a5ca7238aaefa83ebe9955c236ec686f730b99d6442e9566','ports/port/dist/update_key.pub'),
    'cfj':('cfj-mister-update','e0940dfc3cf47d0d6888c1eab1a14acbbb411ba63f772c2282376675afed56ad','ports/tools/mister/update_key.pub'),
}


def navigation(name):
    return SYSTEM246 if name=='namco-system246' else NAV


def arcade_launchers(game,upper):
    if game=='cvspro':return {f'games/cvspro/shortcuts/{short} Arcade (Pinedra).mgl':f'{title} Arcade (Pinedra).mgl' for short,title in (('CVS','Capcom vs. SNK'),('CVSPRO','Capcom vs. SNK Pro'))}
    if game=='doa2':return {'_Other/DOA2 (Pinedra).mgl':'Dead or Alive 2 Millennium (Pinedra).mgl'}
    if game=='cfj':return {'_Other/CFJ Arcade (Pinedra).mgl':'Capcom Fighting Jam Arcade (Pinedra).mgl'}
    if game in {'mvc2','cvs2'}:
        title={'mvc2':'Marvel vs. Capcom 2','cvs2':'Capcom vs. SNK 2'}[game]
        return {f'_Other/{upper} Arcade (Pinedra).mgl':f'{title} Arcade (Pinedra).mgl'}
    return {f'_Other/{upper} Arcade (Pinedra).mgl':f'{upper} Arcade (Pinedra).mgl'}


def validate_config(c):
    fields={'name','display_name','source_mode','authority','derived_db_id','policy_version',
            'target_folder','collection_scope','include_required_cores'}
    require(set(c)==fields and c['name'] in {*GAMES,'pinedra-gpu'},'Unapproved native component')
    require(c['source_mode']=='native-runtime' and c['derived_db_id']=='hyp36rmax/MisterFPGA-DownloaderPLUS/'+c['name']
            and c['policy_version']==1 and '_Arcade/'+c['target_folder']==navigation(c['name'])
            and c['collection_scope']=='excluded' and c['include_required_cores'] is False,'Invalid native policy')
    require(c['authority']==(GAMES[c['name']][2] if c['name'] in GAMES else PINEDRA_URL),'Native authority mismatch')


def allowed_file(path, game, upper):
    fixed={f'MiSTer_{upper}',f'Scripts/{game}_setup.sh',f'Scripts/{game}_update.sh',f'games/{game}/MANIFEST',
           f'games/{game}/README.md',f'games/{game}/VERSION',f'games/{game}/{game}-pinedra',f'games/{game}/bin/{game}-pinedra'}
    if game=='cfj':
        fixed.discard('games/cfj/bin/cfj-pinedra')
        fixed|={f'games/cfj/bin/cfj_mister_{region}' for region in ('arcade','eu','jp','us')}|{'games/cfj/bin/cfj_verify'}
    if game=='doa2':fixed.add('games/doa2/bin/clock.sh')
    if game=='cvspro' and path in {'_Other/Capcom vs. SNK (Pinedra).mgl',*[f'games/cvspro/shortcuts/{label} (Pinedra).mgl' for label in ('CVS Arcade','CVSPRO Arcade','CVSPRO Dreamcast','CVS Dreamcast Europe','CVS Dreamcast Japan','CVS Dreamcast USA')]}:return True
    if game=='doa2' and path=='_Other/DOA2 (Pinedra).mgl':return True
    if path in fixed:return True
    if re.fullmatch(r'_Other/'+upper+r' [A-Za-z0-9 ()-]+\.mgl',path):return True
    prefix=f'games/{game}/licenses/'
    return path.startswith(prefix) and (path.endswith(('.txt','.md','.cpp','.patch','.h','.sh'))
            or path.rsplit('/',1)[-1] in {'LICENSE','Makefile.'+game}|({'COPYING','COPYING.LESSER'} if game in NEW_GAMES else set()))


def shares_navigation(left,right,destination):
    return {left,right}<={name for name in {*GAMES,'pinedra-gpu'} if navigation(name)==destination} and destination in {NAV,SYSTEM246}


def installer_file(path,game):
    return re.fullmatch(r'Scripts/'+game+r'-mister-\d+\.\d+(?:\.\d+)?\.(?:tar\.gz|sha256|tar\.gz\.sig)',path) is not None


def managed_destination(path, category):
    """Only approved native runtime files and their structural parents may leave Arcade Systems."""
    fixed={'Scripts/downloaderplus_mvc2_setup_unlock_all.sh',PINEDRA_DROP_IN}
    for game,upper,_ in GAMES.values():
        if category=='files' and (allowed_file(path,game,upper) or installer_file(path,game)):return True
        if category=='folders':
            parents={f'games/{game}',f'games/{game}/bin',f'games/{game}/licenses',
                     f'games/{game}/licenses/MiSTer_{upper}'}
            if game=='cvspro':parents.add('games/cvspro/shortcuts')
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
    if game=='cfj':required.remove('games/cfj/bin/cfj-pinedra')
    required|=set(arcade_launchers(game,upper))
    require(required<=set(files),'Missing native executable/setup dependency')
    executables={f'MiSTer_{upper}'}|({f'games/cfj/bin/cfj_mister_{region}' for region in ('arcade','eu','jp','us')}|{'games/cfj/bin/cfj_verify'} if game=='cfj' else {f'games/{game}/bin/{game}-pinedra'})
    for path in executables:
        data=files[path];require(data[:5]==b'\x7fELF\x01' and int.from_bytes(data[18:20],'little')==40,'Not a 32-bit ARM executable: '+path)
        require(game=='doa2' or modes[path]&0o111,'Source executable bit missing')
    import xml.etree.ElementTree as ET
    for path,data in files.items():
        if not path.endswith('.mgl'):continue
        require(not re.search(br'<!\s*(DOCTYPE|ENTITY)',data,re.I),'Unsupported MGL declaration')
        tree=ET.fromstring(data)
        dependency='pinedra/vr2core/Pinedra SPEC VR2' if game=='doa2' else 'pinedra/config/Pinedra Collection'
        require(tree.tag=='mistergamedescription' and tree.findtext('rbf')==dependency, 'Unexpected native MGL dependency')
        require(tree.findtext('setname')==upper+' Pinedra' and tree.find('setname').get('same_dir')=='1','Unexpected native MGL identity')
        modes_allowed={'last','cvs-arcade','arcade','dc','cvs-europe','cvs-japan','cvs-usa'} if game=='cvspro' else {'arcade','eu','jp','us'} if game=='cfj' else {'arcade','arcade-0008','dc'}
        require(all(n.get('path') in modes_allowed for n in tree.findall('file')),'Unknown native MGL mode')
        if game=='doa2':require(not tree.findall('file'),'Unexpected DOA2 launcher mode')
        if game in {'cvspro','cfj'}:
            if game=='cvspro':
                expected_modes={'_Other/Capcom vs. SNK (Pinedra).mgl':'last',**{f'games/cvspro/shortcuts/{label} (Pinedra).mgl':mode for label,mode in [('CVS Arcade','cvs-arcade'),('CVSPRO Arcade','arcade'),('CVSPRO Dreamcast','dc'),('CVS Dreamcast Europe','cvs-europe'),('CVS Dreamcast Japan','cvs-japan'),('CVS Dreamcast USA','cvs-usa')]}}
            else:expected_modes={'_Other/CFJ '+label+' (Pinedra).mgl':mode for label,mode in [('Arcade','arcade'),('EU','eu'),('JP','jp'),('US','us')]}
            require(path in expected_modes and len(tree.findall('file'))==1 and tree.find('file').attrib=={'delay':'0','type':'f','index':'0','path':expected_modes[path]},'Native version-specific launcher differs')
    return files,modes


def runtime_zip(files,modes):
    output=io.BytesIO()
    with zipfile.ZipFile(output,'w',compression=zipfile.ZIP_STORED) as archive:
        for path,data in sorted(files.items()):
            info=zipfile.ZipInfo(path,(1980,1,1,0,0,0));info.create_system=3
            info.external_attr=(0o100000|modes[path])<<16
            archive.writestr(info,data)
    return output.getvalue()



def verify_release_signature(game,asset,revision,proof,raw=None):
    context,key,key_path=SIGNED_RELEASES[game]
    repo=next(repo for name,(g,upper,repo) in GAMES.items() if g==game)
    require(proof['public_key']==key and proof['key_source']=='https://raw.githubusercontent.com/'+repo+'/'+revision+'/'+key_path,'Unapproved native release signing key')
    keys=re.findall(r'(?m)^[0-9a-f]{64}$',proof['key_text'])
    require(keys==[key],'Native signing key source differs')
    signature=proof['text'];record=proof['asset']
    require(re.fullmatch(r'[0-9a-fA-F]{128}\r?\n?',signature) is not None,'Invalid native signature encoding')
    require(record['name']==asset['name']+'.sig' and record['browser_download_url']==asset['browser_download_url']+'.sig'
            and record['size']==len(signature.encode('ascii')) and record['digest']=='sha256:'+digest(signature.encode('ascii')),'Native signature asset differs')
    require(re.fullmatch('[0-9a-f]{128}',proof['archive_blake2b']) is not None,'Invalid signed native digest')
    if raw is not None:require(hashlib.blake2b(raw).hexdigest()==proof['archive_blake2b'],'Signed archive bytes differ')
    try:from monocypher import signature_check
    except ImportError as exc:raise ValueError('Native signature verification requires tools/requirements.txt') from exc
    message=(context+'\n'+asset['name']+'\n').encode('ascii')+bytes.fromhex(proof['archive_blake2b'])
    require(signature_check(bytes.fromhex(signature.strip()),bytes.fromhex(key),message),'Native release signature verification failed')


def dependency_snapshot(game,fetcher):
    raw=fetcher(PINEDRA_URL);database=unpack(raw,'pinedra_gpu.json')
    require(database['db_id']=='pinedra_gpu','Incorrect official Pinedra database')
    paths={'pinedra/lib/libGL.so.1','pinedra/config/Pinedra Collection.rbf','pinedra/VERSION','pinedra/VERSIONS'}
    if game=='doa2':paths.add('pinedra/vr2core/Pinedra SPEC VR2.rbf')
    records={};texts={}
    for path in sorted(paths):
        require(path in database['files'],'Required official Pinedra dependency missing: '+path)
        record=database['files'][path];safe_url(record['url'])
        require(record['url'].startswith('https://pinedra.ai/'),'Non-authoritative Pinedra dependency URL')
        payload=fetcher(record['url'])
        require(len(payload)==record['size'] and hashlib.md5(payload).hexdigest()==record['hash'],'Official Pinedra dependency checksum differs')
        records[path]={**record,'sha256':digest(payload)}
        if path.endswith(('VERSION','VERSIONS')):texts[path]=payload.decode('utf-8')
    proof={'url':PINEDRA_URL,'db_id':'pinedra_gpu','database_sha256':digest(raw),'timestamp':database['timestamp'],'files':records,'texts':texts}
    validate_dependency(game,proof)
    from tools.common.filters import installable, parse_filter
    selection=parse_filter(PINEDRA_FILTER,{})
    require(all(installable(record,selection) for record in records.values()),'Required Pinedra dependency excluded by enrollment filter')
    return proof


def validate_dependency(game,proof):
    minimum={'cvspro':20261123,'doa2':20261221,'cfj':20261207}[game]
    require(proof['url']==PINEDRA_URL and proof['db_id']=='pinedra_gpu','Native Pinedra dependency authority differs')
    require(re.fullmatch('[0-9a-f]{64}',proof['database_sha256']) is not None,'Invalid Pinedra database proof')
    version=proof['texts']['pinedra/VERSION'].strip()
    require(re.fullmatch(r'\d{8}[a-z]?',version) is not None and int(version[:8])>=minimum,'Official Pinedra release is too old')
    release=re.search(r'(?m)^release (\d{8}[a-z]?)$',proof['texts']['pinedra/VERSIONS'])
    require(release is not None and release.group(1)==version,'Official Pinedra version files disagree')
    expected={'pinedra/lib/libGL.so.1','pinedra/config/Pinedra Collection.rbf','pinedra/VERSION','pinedra/VERSIONS'}
    if game=='doa2':
        expected.add('pinedra/vr2core/Pinedra SPEC VR2.rbf')
        match=re.search(r'(?m)^vr2core (\d+)\.(\d+)\.(\d+)$',proof['texts']['pinedra/VERSIONS'])
        require(match is not None and tuple(map(int,match.groups()))>=(0,2,0),'Required SPEC VR2 release is unavailable')
    require(set(proof['files'])==expected,'Unexpected native GPU dependency inventory')
    for path,record in proof['files'].items():
        safe_url(record['url'])
        require(type(record['size']) is int and record['size']>0 and re.fullmatch('[0-9a-f]{32}',record['hash']) is not None,'Invalid official GPU metadata')
        require(record['url'].startswith('https://pinedra.ai/') and re.fullmatch('[0-9a-f]{64}',record['sha256']) is not None,'Invalid official GPU source proof')
        if path in proof['texts']:
            payload=proof['texts'][path].encode('utf-8')
            require(len(payload)==record['size'] and hashlib.md5(payload).hexdigest()==record['hash'] and digest(payload)==record['sha256'],'Pinedra version metadata differs')


def latest_snapshot(c,fetcher=fetch,previous=None):
    if c['name']=='pinedra-gpu':
        raw=fetcher(PINEDRA_URL);database=unpack(raw,'pinedra_gpu.json')
        require(set(database)=={'v','db_id','timestamp','default_options','files','folders'} and database['db_id']=='pinedra_gpu','Unknown official Pinedra database')
        required={'pinedra/lib/libGL.so.1','pinedra/config/Pinedra Collection.rbf','Scripts/pinedra_setup.sh'}
        require(required<=set(database['files']),'Pinedra dependency disappeared')
        return {'kind':'official-subscription','database':database,'zip_sha256':digest(raw)},None
    game,upper,repo=GAMES[c['name']]
    page_size=100 if game in NEW_GAMES else 20
    releases=parse_json(fetcher('https://api.github.com/repos/'+repo+'/releases?per_page='+str(page_size)))
    stable=[r for r in releases if not r['draft'] and not r['prerelease']]
    if game in NEW_GAMES:
        stable=[r for r in stable if any(a['name'].startswith(game+'-mister-') for a in r['assets'])]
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
    commit=parse_json(fetcher('https://api.github.com/repos/'+repo+'/commits/'+tag))
    require(re.fullmatch('[0-9a-f]{40}',commit['sha']) is not None,'Invalid native source revision')
    signature=None
    if game in SIGNED_RELEASES:
        signature_name=asset_name+'.sig';require(signature_name in assets,'Signed native release is missing its signature')
        signature_asset=assets[signature_name]
        require(signature_asset['browser_download_url']==prefix+signature_name,'Non-authoritative native signature URL')
        text=fetcher(signature_asset['browser_download_url']).decode('ascii')
        key_url='https://raw.githubusercontent.com/'+repo+'/'+commit['sha']+'/'+SIGNED_RELEASES[game][2]
        key_text=fetcher(key_url).decode('utf-8')
        signature={'asset':{k:signature_asset[k] for k in ('id','name','size','digest','browser_download_url')},'text':text,
            'archive_blake2b':hashlib.blake2b(raw).hexdigest(),'public_key':SIGNED_RELEASES[game][1],'key_source':key_url,'key_text':key_text}
        verify_release_signature(game,asset,commit['sha'],signature,raw)
    elif game in NEW_GAMES:require(asset_name+'.sig' not in assets,'New DOA2 signature requires signing-key review')
    files,modes=read_package(raw,game,upper)
    require(files[f'games/{game}/VERSION'].decode().strip()==tag,'Native VERSION differs from release')
    entries={p:{'hash':hashlib.md5(b).hexdigest(),'sha256':digest(b),'size':len(b),'mode':modes[p]} for p,b in files.items()}
    tested=re.search(rb'^TESTED=(\d{8})$',files[f'Scripts/{game}_setup.sh'],re.M)
    require(tested is not None or game=='doa2','Native setup no longer declares its tested Pinedra release')
    # Download counters and API user objects are not release identity.
    release={k:release[k] for k in ('id','tag_name','published_at','draft','prerelease','html_url')}
    asset={k:asset[k] for k in ('id','name','size','digest','browser_download_url')}
    checksum_asset={k:checksum_asset[k] for k in ('id','name','size','digest','browser_download_url')}
    snapshot={'tested_pinedra_release':int(tested.group(1)) if tested is not None else None, 'kind':'game-release','repository':repo,'release':release,'source_revision':commit['sha'],
              'asset':asset,'checksum_asset':checksum_asset,'checksum_text':checks.decode('ascii'),
              'archive_sha256':digest(raw),'archive_md5':hashlib.md5(raw).hexdigest(),'entries':entries}
    if game in NEW_GAMES:
        setup_name=game+'_setup.sh';require(setup_name in assets,'Original native setup asset missing')
        setup=assets[setup_name];setup_raw=fetcher(setup['browser_download_url'])
        require(setup['browser_download_url']==prefix+setup_name and len(setup_raw)==setup['size'] and setup.get('digest')=='sha256:'+digest(setup_raw)
                and setup_raw==files['Scripts/'+setup_name] and published.get(setup_name)==digest(setup_raw),'Original setup source integrity mismatch')
        snapshot['setup_asset']={k:setup[k] for k in ('id','name','size','digest','browser_download_url')}
        if signature is not None:snapshot['signature']=signature
        proof=dependency_snapshot(game,fetcher)
        # GPU updates stay with their official owner and do not churn an unchanged game release.
        if previous is not None and all(previous.get(k)==snapshot[k] for k in ('release','asset','checksum_asset','source_revision','archive_sha256','entries')):
            validate_snapshot(c,previous)
            proof=previous['pinedra_dependency']
        snapshot['pinedra_dependency']=proof
    return snapshot,runtime_zip(files,modes)


def validate_snapshot(c,snapshot):
    if c['name']=='pinedra-gpu':
        require(snapshot['kind']=='official-subscription' and snapshot['database']['db_id']=='pinedra_gpu','Pinedra source identity mismatch')
        require(re.fullmatch('[0-9a-f]{64}',snapshot['zip_sha256']) is not None,'Invalid Pinedra provenance')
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
    if game in NEW_GAMES:
        setup=snapshot['setup_asset'];entry=snapshot['entries']['Scripts/'+game+'_setup.sh']
        require(setup['name']==game+'_setup.sh' and setup['browser_download_url']==prefix+setup['name'] and setup['size']==entry['size']
                and setup['digest']=='sha256:'+entry['sha256'] and published.get(setup['name'])==entry['sha256'],'Original setup provenance differs')
        if game in SIGNED_RELEASES:verify_release_signature(game,asset,snapshot['source_revision'],snapshot['signature'])
        else:require('signature' not in snapshot,'Unreviewed native signature')
        validate_dependency(game,snapshot['pinedra_dependency'])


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
    target=navigation(name)
    for path in ('_Arcade','_Arcade/_Arcade Systems',target):result['folders'][path]={'tags':[]}
    def own(path,data,resource):
        result['files'][path]={'hash':hashlib.md5(data).hexdigest(),'size':len(data),'tags':[],
            'url':PUBLIC_BASE+'dist/'+name+'/'+resource}
    if name=='pinedra-gpu' or (name in GAMES and GAMES[name][0] in NEW_GAMES):
        if name=='pinedra-gpu':resources[PINEDRA_DROP_IN]=PINEDRA_CONFIG
        result['files'][PINEDRA_DROP_IN]={'hash':hashlib.md5(PINEDRA_CONFIG).hexdigest(),'size':len(PINEDRA_CONFIG),'tags':[],
            'url':PUBLIC_BASE+'dist/pinedra-gpu/'+PINEDRA_DROP_IN,'overwrite':False}
    if name=='naomi-mvc2':
        resources['setup.sh']=helper(c,root,snapshot['tested_pinedra_release'],snapshot['asset']['name'])
        own('Scripts/downloaderplus_mvc2_setup_unlock_all.sh',resources['setup.sh'],'setup.sh')
    if name in GAMES:
        game,upper,_=GAMES[name]
        require(zip_raw is not None,'Runtime ZIP missing')
        # Copy only the original Arcade launcher bytes; no custom main or GPU binary is moved.
        with zipfile.ZipFile(io.BytesIO(zip_raw)) as archive:
            for index,(source,destination) in enumerate(arcade_launchers(game,upper).items()):
                launcher=archive.read(source)
                resource=('launcher-'+str(index+1)+'.mgl') if game=='cvspro' else 'launcher.mgl'
                resources[resource]=launcher
                own(target+'/'+destination,launcher,resource)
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
        if 'signature' in snapshot:
            signature=snapshot['signature'];data=signature['text'].encode('ascii');record=signature['asset']
            result['files']['Scripts/'+record['name']]={'hash':hashlib.md5(data).hexdigest(),'size':len(data),'tags':[],'url':record['browser_download_url']}

    for path in result['files']:
        for i in range(1,len(path.split('/'))):result['folders']['/'.join(path.split('/')[:i])]={'tags':[]}
    NativePolicy().validate_schema(result,c)
    report={'generated_files':len(expanded_inventory(result)['files']),'generated_folders':len(expanded_inventory(result)['folders']),
            'automatic_runtime_updates':name in GAMES,'initial_setup_required':name in GAMES,'gpu_records_owned':0,'user_configuration_records':0,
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
                require(not path.startswith(('pinedra/','config/','linux/')) and (not path.endswith(('.cfg','.ini','.chd','.gdi','.iso','.map','.vmu')) or (path==PINEDRA_DROP_IN and (c['name']=='pinedra-gpu' or GAMES.get(c['name'],('',))[0] in NEW_GAMES))),'User/GPU-owned path in native database: '+path)
                require(record.get('tags')==[],'Unexpected native filtering')
                if category=='files':
                    game=GAMES.get(c['name'],('',))[0]
                    approved=(game and path in {navigation(c['name'])+'/'+label for label in arcade_launchers(game,GAMES[c['name']][1]).values()}) or (c['name']=='naomi-mvc2' and path=='Scripts/downloaderplus_mvc2_setup_unlock_all.sh')
                    # Read known historical aliases for reconciliation and frozen cohort replay.
                    # Current publication is still compared with generate(), which emits full titles only.
                    approved=approved or (game in {'mvc2','cvs2'} and path==NAV+'/'+GAMES[c['name']][1]+' Arcade (Pinedra).mgl')
                    approved=approved or (game and (allowed_file(path,game,GAMES[c['name']][1]) or installer_file(path,game)))
                    approved=approved or ((c['name']=='pinedra-gpu' or game in NEW_GAMES) and path==PINEDRA_DROP_IN)
                    if path==PINEDRA_DROP_IN:
                        require(record.get('overwrite') is False and record=={'hash':hashlib.md5(PINEDRA_CONFIG).hexdigest(),'size':len(PINEDRA_CONFIG),'tags':[],
                            'url':PUBLIC_BASE+'dist/pinedra-gpu/'+PINEDRA_DROP_IN,'overwrite':False},'Invalid Pinedra drop-in record')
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
    require((tested is not None and snapshot['tested_pinedra_release']==int(tested.group(1))) or (game=='doa2' and tested is None and snapshot['tested_pinedra_release'] is None
            and b"CORE='pinedra/vr2core/Pinedra SPEC VR2.rbf'" in files['Scripts/doa2_setup.sh']),'Native Pinedra version contract differs from original setup')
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
        if key not in cache:
            if c['name'] in GAMES and GAMES[c['name']][0] in NEW_GAMES:
                previous_path=(Path(output_root) if output_root else ROOT/'dist'/c['name'])/'manifest.json'
                previous=parse_json(previous_path.read_bytes())['source_snapshot'] if previous_path.exists() else None
                def cached_fetch(url):
                    source_key=('native-download',url)
                    if source_key not in cache:cache[source_key]=fetch(url)
                    return cache[source_key]
                cache[key]=latest_snapshot(c,cached_fetch,previous=previous)
            else:cache[key]=latest_snapshot(c)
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
