"""Native package integrity, narrow navigation changes and original setup acceptance."""
import copy
import hashlib
import io
import json
import os
import subprocess
import tarfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

from tools.build import build
from tools.common.database import ValidationError,unpack
from tools.common.engine import ROOT,load_module,validate_module_collisions
from tools.common.arcade_systems import registry
from tools.common.archives import expanded_inventory
from tools.common.file_types import is_mra,alternative_directory
from tools.common import native_runtime as native
from tools.verify_dist import verify_one
from tools import scheduled_update as updater
import test_naomi_pinedra as lifecycle
from approved_pinedra_vr2 import assert_approved_pinedra_change, assert_enrollment_record_change, rename_fgc_entries

FIXTURE=ROOT/'tests/fixtures/native-expansion-20261228'
NAMES=('naomi-cvspro','naomi-doa2','namco-system246')
RENAMES={native.NAV+'/MVC2 Arcade (Pinedra).mgl':native.NAV+'/Marvel vs. Capcom 2 Arcade (Pinedra).mgl',
         native.NAV+'/CVS2 Arcade (Pinedra).mgl':native.NAV+'/Capcom vs. SNK 2 Arcade (Pinedra).mgl'}


def tar_package(files,modes):
    output=io.BytesIO()
    with tarfile.open(fileobj=output,mode='w:gz') as archive:
        for path,data in files.items():
            item=tarfile.TarInfo(path);item.size=len(data);item.mode=modes[path];archive.addfile(item,io.BytesIO(data))
    return output.getvalue()


class NativeExpansionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.modules={n:verify_one(n,verbose=False) for n in NAMES}
        # Replay this historical native milestone before the approved Namco 23 additions.
        cls.complete=unpack((ROOT/'tests/fixtures/namco23-20261229/complete-before.json.zip').read_bytes())
        cls.naomi=verify_one('sega-naomi',verbose=False)[0]

    def test_exact_complete_delta_and_all_previous_payloads(self):
        before=expanded_inventory(unpack((FIXTURE/'complete-before.json.zip').read_bytes()))
        after=expanded_inventory(self.complete)
        expected={}
        for name,(db,manifest) in self.modules.items():
            for path,record in expanded_inventory(db)['files'].items():
                copied=copy.deepcopy(record)
                if 'arc_id' in copied:copied['arc_id']=name+'_'+copied['arc_id']
                expected[path]=copied
        self.assertEqual(set(before['files'])-set(after['files']),set(RENAMES))
        self.assertEqual(set(after['files'])-set(before['files']),(set(expected)-set(before['files']))|set(RENAMES.values()))
        for path,record in before['files'].items():
            if path==native.PINEDRA_DROP_IN:assert_enrollment_record_change(self,record,after['files'][path])
            else:self.assertEqual(after['files'][RENAMES.get(path,path)],record,path)
        for path,record in expected.items():self.assertEqual(after['files'][path],record,path)
        self.assertEqual((len(before['files']),len(after['files'])),(2423,2531))
        self.assertEqual(sum(is_mra(p) and not alternative_directory(p) for p in after['files']),735)
        self.assertEqual(sum(is_mra(p) and bool(alternative_directory(p)) for p in after['files']),1431)
        self.assertEqual(sum(p.endswith('.rbf') for p in after['files']),193)

    def test_unified_naomi_and_system246_scope(self):
        files=expanded_inventory(self.naomi)['files'];self.assertEqual(len(files),126)
        for name in ('naomi-cvspro','naomi-doa2'):
            db=self.modules[name][0]
            for path,record in expanded_inventory(db)['files'].items():
                copied=copy.deepcopy(record)
                if 'arc_id' in copied:copied['arc_id']=name+'_'+copied['arc_id']
                self.assertEqual(files[path],copied)
        self.assertFalse(any('/cfj/' in p or '/_NAMCO SYSTEM 246/' in p for p in files))
        self.assertEqual({p.rsplit('/',1)[-1] for p in files if p.startswith(native.NAV+'/') and p.endswith('.mgl')},{'Marvel vs. Capcom 2 Arcade (Pinedra).mgl','Capcom vs. SNK 2 Arcade (Pinedra).mgl','Capcom vs. SNK Arcade (Pinedra).mgl','Capcom vs. SNK Pro Arcade (Pinedra).mgl','Dead or Alive 2 Millennium (Pinedra).mgl'})
        validate_module_collisions([self.complete,self.naomi,*[d for d,m in self.modules.values()],verify_one('arcade-fgc',verbose=False)[0]])

    def test_legacy_runtime_sources_and_installer_payloads_remain_unchanged(self):
        before=json.loads((FIXTURE/'legacy-source-snapshots.json').read_bytes())
        for name,snapshot in before.items():
            database,manifest=verify_one(name,verbose=False)
            self.assertEqual(manifest['source_snapshot'],snapshot)
            self.assertEqual(database['db_id'],'hyp36rmax/MisterFPGA-DownloaderPLUS/'+name)

    def test_existing_installation_content_is_preserved(self):
        before=(FIXTURE/'README-before.md').read_text(encoding='utf-8')
        current=(ROOT/'README.md').read_text(encoding='utf-8')
        prior=json.loads((FIXTURE/'registry-before.json').read_bytes())['modules']
        known={r for entry in prior.values() for r in entry['destination_roots']}
        added={r.rsplit('/',1)[-1] for entry in registry()['modules'].values() for r in entry['destination_roots'] if r not in known}
        prefix=current.split('## Available Arcade Systems\n',1)[0]
        prefix=''.join(line for line in prefix.splitlines(keepends=True) if not any(root+'/' in line for root in added))
        self.assertEqual(before.split('## Available Arcade Systems\n',1)[0],prefix)

    def test_registry_preserves_all_existing_entries(self):
        before=json.loads((FIXTURE/'registry-before.json').read_bytes());after=json.loads((ROOT/'tests/fixtures/namco23-20261229/registry-before.json').read_bytes())
        self.assertEqual({n:e for n,e in after['modules'].items() if n not in NAMES},before['modules'])
        self.assertEqual(after['reserved_authorities'],before['reserved_authorities'])
        self.assertEqual(set(after['modules'])-set(before['modules']),set(NAMES))
        for name in NAMES:
            c,_=load_module(name);entry=after['modules'][name]
            self.assertEqual(entry,{'authority':c['authority'],'management_state':'managed','include_in_arcade_systems_complete':True,'destination_roots':[native.navigation(name)],'include_required_cores':False})
            self.assertEqual(c['collection_scope'],'excluded')

    def test_every_unrelated_module_data_and_asset_is_unchanged(self):
        for path,blob in json.loads((FIXTURE/'protected-git-blobs.json').read_bytes()).items():
            data=(ROOT/path).read_bytes();current=hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
            if current!=blob:
                data=data.replace(b'\r\n',b'\n');current=hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
            if current!=blob and assert_approved_pinedra_change(self,path,blob):continue
            self.assertEqual(current,blob,path)

    def test_fgc_full_name_aliases_and_enrollment_preserve_other_records(self):
        before=unpack((FIXTURE/'fgc-before.json.zip').read_bytes());after=verify_one('arcade-fgc',verbose=False)[0]
        expected=copy.deepcopy(before)
        for old,new in RENAMES.items():expected['files'][new]=expected['files'].pop(old)
        path=native.PINEDRA_DROP_IN;assert_enrollment_record_change(self,expected['files'][path],after['files'][path]);expected['files'][path]=after['files'][path]
        rename_fgc_entries(expected)
        self.assertEqual(after,expected)
        self.assertEqual({p:r for p,r in after['files'].items() if p.startswith('_@rcade FGC/')},{p:r for p,r in expected['files'].items() if p.startswith('_@rcade FGC/')})

    def test_original_runtime_members_checksums_scripts_and_signatures(self):
        for name,(db,manifest) in self.modules.items():
            c,_=load_module(name);snapshot=manifest['source_snapshot'];game,upper,_=native.GAMES[name]
            native.validate_snapshot(c,snapshot)
            raw=lifecycle.runtime_file(name).read_bytes();native.verify_runtime_zip(raw,snapshot,c)
            with zipfile.ZipFile(io.BytesIO(raw)) as z:
                files={p:z.read(p) for p in z.namelist()};modes={p:(z.getinfo(p).external_attr>>16)&0o777 for p in z.namelist()}
            read,source_modes=native.read_package(tar_package(files,modes),game,upper)
            self.assertEqual(read,files);self.assertEqual(source_modes,modes)
            self.assertEqual(snapshot['setup_asset']['digest'],'sha256:'+hashlib.sha256(files['Scripts/'+game+'_setup.sh']).hexdigest())
            self.assertEqual(db['files']['Scripts/'+snapshot['asset']['name']]['url'],snapshot['asset']['browser_download_url'])
            if game in native.SIGNED_RELEASES:
                signature=snapshot['signature'];self.assertEqual(db['files']['Scripts/'+signature['asset']['name']]['url'],signature['asset']['browser_download_url'])
            else:self.assertNotIn('signature',snapshot)
            self.assertEqual(manifest['validation']['gpu_records_owned'],0)
            self.assertTrue(manifest['validation']['initial_setup_required'])
            self.assertEqual(db['archives']['runtime']['extract'],'selective')

    def test_published_signatures_reject_wrong_bytes_names_keys_and_signatures(self):
        for name in ('naomi-cvspro','namco-system246'):
            c,_=load_module(name);snapshot=self.modules[name][1]['source_snapshot'];game=native.GAMES[name][0]
            for mutation in ('signature','name','key','digest'):
                proof=copy.deepcopy(snapshot['signature']);asset=copy.deepcopy(snapshot['asset'])
                if mutation=='signature':
                    proof['text']=('0' if proof['text'][0]!='0' else '1')+proof['text'][1:]
                    proof['asset']['digest']='sha256:'+hashlib.sha256(proof['text'].encode()).hexdigest()
                elif mutation=='name':
                    asset['name']='wrong.tar.gz';asset['browser_download_url']=asset['browser_download_url'].rsplit('/',1)[0]+'/'+asset['name']
                    proof['asset']['name']=asset['name']+'.sig';proof['asset']['browser_download_url']=asset['browser_download_url']+'.sig'
                elif mutation=='key':proof['public_key']='0'*64
                else:proof['archive_blake2b']='0'*128
                with self.subTest(name=name,mutation=mutation),self.assertRaises(ValidationError):native.verify_release_signature(game,asset,snapshot['source_revision'],proof)
            with self.assertRaises(ValidationError):native.verify_release_signature(game,snapshot['asset'],snapshot['source_revision'],snapshot['signature'],b'not the original archive')

    def test_bad_signature_is_rejected_before_archive_parsing(self):
        c,_=load_module('naomi-cvspro');saved=self.modules['naomi-cvspro'][1]['source_snapshot'];raw=b'not an approved archive'
        asset=copy.deepcopy(saved['asset']);asset.update(size=len(raw),digest='sha256:'+hashlib.sha256(raw).hexdigest())
        text=(hashlib.sha256(raw).hexdigest()+'  '+asset['name']+'\n').encode()
        checksum=copy.deepcopy(saved['checksum_asset']);checksum.update(size=len(text),digest='sha256:'+hashlib.sha256(text).hexdigest())
        release=copy.deepcopy(saved['release']);release['assets']=[asset,checksum,saved['signature']['asset']]
        urls={asset['browser_download_url']:raw,checksum['browser_download_url']:text,saved['signature']['asset']['browser_download_url']:saved['signature']['text'].encode(),saved['signature']['key_source']:saved['signature']['key_text'].encode()}
        def fetcher(url):
            if url.endswith('/releases?per_page=100'):return json.dumps([release]).encode()
            if '/commits/' in url:return json.dumps({'sha':saved['source_revision']}).encode()
            return urls[url]
        with patch.object(native,'read_package',side_effect=AssertionError('Unauthenticated archive parsed')),self.assertRaisesRegex(ValidationError,'signature verification failed'):
            native.latest_snapshot(c,fetcher)

    def test_current_publication_cannot_reintroduce_historical_aliases(self):
        for name in ('naomi-mvc2','naomi-cvs2'):
            c,_=load_module(name);database,_=verify_one(name,verbose=False);bad=copy.deepcopy(database)
            old=native.NAV+'/'+native.GAMES[name][1]+' Arcade (Pinedra).mgl'
            new=RENAMES[old];bad['files'][old]=copy.deepcopy(bad['files'][new])
            with patch.object(native,'unpack',return_value=bad),self.assertRaisesRegex(ValidationError,'source/output comparison'):
                native.verify(c)

    def test_dependency_minimums_and_no_competing_pinedra_ownership(self):
        official=verify_one('pinedra-gpu',verbose=False)[0]['files'][native.PINEDRA_DROP_IN]
        for name,(db,manifest) in self.modules.items():
            self.assertEqual(db['files'][native.PINEDRA_DROP_IN],official)
            files=expanded_inventory(db)['files'];self.assertFalse(any(p.startswith('pinedra/') or p.endswith('.rbf') for p in files))
            self.assertFalse(any(p in {'MiSTer.ini'} or (p!=native.PINEDRA_DROP_IN and p.endswith(('.cfg','.ini','.map','.chd','.iso','.gdi','.vmu','.key'))) for p in files))
        proof=self.modules['naomi-doa2'][1]['source_snapshot']['pinedra_dependency']
        self.assertIn('pinedra/vr2core/Pinedra SPEC VR2.rbf',proof['files'])
        self.assertIn('vr2core 0.3.0',proof['texts']['pinedra/VERSIONS'])
        for mutation in ('missing','old'):
            bad=copy.deepcopy(proof)
            if mutation=='missing':bad['files'].pop('pinedra/vr2core/Pinedra SPEC VR2.rbf')
            else:bad['texts']['pinedra/VERSIONS']=bad['texts']['pinedra/VERSIONS'].replace('vr2core 0.3.0','vr2core 0.1.0')
            with self.assertRaises(ValidationError):native.validate_dependency('doa2',bad)

    def test_arcade_modes_and_original_regional_locations(self):
        import xml.etree.ElementTree as ET
        for name,(db,manifest) in self.modules.items():
            game,upper,_=native.GAMES[name]
            with zipfile.ZipFile(lifecycle.runtime_file(name)) as z:
                for source,label in native.arcade_launchers(game,upper).items():
                    data=z.read(source);record=db['files'][native.navigation(name)+'/'+label]
                    self.assertEqual(record['hash'],hashlib.md5(data).hexdigest())
                    self.assertEqual(record['size'],len(data))
            for path in db['files']:
                if path.startswith(native.navigation(name)+'/') and path.endswith('.mgl'):self.assertNotIn('Dreamcast',path)
        cfj=expanded_inventory(self.modules['namco-system246'][0])['files']
        self.assertTrue({'_Other/CFJ '+region+' (Pinedra).mgl' for region in ('EU','JP','US')}<=set(cfj))
        cvs=expanded_inventory(self.modules['naomi-cvspro'][0])['files']
        self.assertEqual(sum(p.startswith('games/cvspro/shortcuts/') and p.endswith('.mgl') for p in cvs),6)
        self.assertEqual(sum(p.endswith('/bin/cvspro-pinedra') for p in cvs),1)

    def test_retired_aliases_preserve_shared_and_untracked_files(self):
        from test_cps1_migration import DownloaderCleanupTests
        runner=DownloaderCleanupTests()
        for path in RENAMES:
            self.assertFalse(runner.run_cleanup(relative=path)[0])
            self.assertTrue(runner.run_cleanup(relative=path,allow_delete='none')[0])
            self.assertTrue(runner.run_cleanup(relative=path,other_owner='independent_subscription')[0])

    def test_repeat_snapshot_builds_do_not_change_any_resources(self):
        for name,(db,manifest) in self.modules.items():
            before={p.name:p.read_bytes() for p in (ROOT/'dist'/name).iterdir()}
            cache={('native-runtime',name):(manifest['source_snapshot'],lifecycle.runtime_file(name).read_bytes())}
            self.assertFalse(build(name,source_cache=cache)['changed'])
            self.assertEqual(before,{p.name:p.read_bytes() for p in (ROOT/'dist'/name).iterdir()})
        for name in ('sega-naomi','arcade-systems-complete'):self.assertFalse(build(name)['changed'])

    def test_latest_release_discovery_and_gpu_updates_do_not_churn_game_records(self):
        name='naomi-doa2';c,_=load_module(name);saved=self.modules[name][1]['source_snapshot']
        with zipfile.ZipFile(lifecycle.runtime_file(name)) as z:
            files={p:z.read(p) for p in z.namelist()};modes={p:(z.getinfo(p).external_attr>>16)&0o777 for p in z.namelist()}
        raw=tar_package(files,modes);asset=copy.deepcopy(saved['asset'])
        asset.update(size=len(raw),digest='sha256:'+hashlib.sha256(raw).hexdigest())
        checks=(hashlib.sha256(raw).hexdigest()+'  '+asset['name']+'\n'+hashlib.sha256(files['Scripts/doa2_setup.sh']).hexdigest()+'  doa2_setup.sh\n').encode()
        checksum=copy.deepcopy(saved['checksum_asset']);checksum.update(size=len(checks),digest='sha256:'+hashlib.sha256(checks).hexdigest())
        release=copy.deepcopy(saved['release']);release['assets']=[asset,checksum,saved['setup_asset']]
        future=copy.deepcopy(release);future.update(draft=True,published_at='2099-01-01T00:00:00Z')
        prerelease=copy.deepcopy(release);prerelease.update(prerelease=True,published_at='2099-01-02T00:00:00Z')
        desktop=copy.deepcopy(release);desktop.update(tag_name='9.9.0',published_at='2098-01-01T00:00:00Z',assets=[{'name':'doa2-windows-9.9.0.zip'}])
        mapping={asset['browser_download_url']:raw,checksum['browser_download_url']:checks,saved['setup_asset']['browser_download_url']:files['Scripts/doa2_setup.sh']}
        def fetcher(url):
            if url.endswith('/releases?per_page=100'):return json.dumps([future,prerelease,desktop,release]).encode()
            if '/commits/' in url:return json.dumps({'sha':saved['source_revision']}).encode()
            return mapping[url]
        with patch.object(native,'dependency_snapshot',return_value=saved['pinedra_dependency']):first,first_zip=native.latest_snapshot(c,fetcher)
        dependency=copy.deepcopy(saved['pinedra_dependency']);dependency['timestamp']+=1;dependency['database_sha256']='f'*64
        release['download_count']=99;asset['download_count']=99
        with patch.object(native,'dependency_snapshot',return_value=dependency):second,second_zip=native.latest_snapshot(c,fetcher,previous=first)
        self.assertEqual(first,second);self.assertEqual(first_zip,second_zip)
        self.assertEqual(second['release']['tag_name'],'0.1.1')

    def test_new_modules_cannot_claim_user_settings_or_overwrite_enrollment(self):
        for name,(database,manifest) in self.modules.items():
            c,_=load_module(name)
            for path in ('MiSTer.ini','games/'+native.GAMES[name][0]+'/input.map'):
                bad=copy.deepcopy(database);bad['files'][path]=copy.deepcopy(next(iter(database['files'].values())))
                with self.assertRaises(ValidationError):native.NativePolicy().validate_schema(bad,c)
            bad=copy.deepcopy(database);bad['files'][native.PINEDRA_DROP_IN]['overwrite']=True
            with self.assertRaises(ValidationError):native.NativePolicy().validate_schema(bad,c)

    def test_scoped_publication_does_not_refresh_other_sources_or_fgc(self):
        names=[*NAMES,'naomi-mvc2','pinedra-gpu','sega-naomi','arcade-systems-complete','arcade-fgc','unrelated']
        def config(name):
            c={'source_mode':'native-runtime' if name in {*NAMES,'naomi-mvc2','pinedra-gpu'} else 'complete' if name in {'sega-naomi','arcade-systems-complete'} else 'collection' if name=='arcade-fgc' else 'database'}
            if name=='sega-naomi':c['collection_scope']='native-runtime'
            return c,None
        built=[]
        with patch.object(updater,'git',return_value=''),patch.object(updater,'discover_modules',return_value=names),patch.object(updater,'load_module',side_effect=config),patch.object(updater,'classification_holds',side_effect=AssertionError('Unrelated source fetch')),patch.object(updater,'update_group',side_effect=lambda n:[n]),patch.object(updater.subprocess,'run') as regression,patch.object(updater,'validate') as audits,patch.object(updater,'build',side_effect=lambda n,**kw:(built.append(n) or {})):
            result=updater.collect(native_modules_only=True)
        self.assertEqual(set(built),set(NAMES)|{'sega-naomi','arcade-systems-complete'})
        self.assertTrue(result['native_modules_only']);self.assertFalse(result['publish'])
        self.assertEqual(audits.call_count,4);regression.assert_called_once()
        with self.assertRaises(ValidationError):updater.collect(asset_modules_only=True,native_modules_only=True)


@unittest.skipUnless(lifecycle.BASH,'Bash is required for isolated original installer tests')
class NativeExpansionSetupTests(unittest.TestCase):
    def test_original_installers_discover_packages_and_preserve_user_files_on_repeat(self):
        for name in NAMES:
            with self.subTest(module=name):
                helper=lifecycle.NativeSetupTests();helper.setUp();self.addCleanup(helper.doCleanups)
                helper.stage_game(name);game,upper,_=native.GAMES[name]
                for path,data in {'pinedra/VERSION':b'20261228c\n','pinedra/VERSIONS':b'release 20261228c\ncore 1.7.0\nvr2core 0.3.0\n','pinedra/vr2core/Pinedra SPEC VR2.rbf':b'synthetic GPU sentinel'}.items():
                    q=helper.root/path;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(data)
                files={f'games/{game}/{game}.cfg':b'custom = keep\n',f'games/{game}/roms/user.bin':b'own data',f'games/{game}/input.map':b'own controls',f'games/{game}/saves/own.bin':b'own save','Scripts/user-provided.tar.gz':b'own archive'}
                for path,data in files.items():
                    q=helper.root/path;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(data)
                (helper.root/'MiSTer.ini').write_bytes(b'[User]\ncustom=keep\n')
                env=dict(os.environ,**{game.upper()+'_FAT':helper.shellroot})
                for iteration in range(2):
                    result=subprocess.run([lifecycle.BASH,helper.shellroot+'/Scripts/'+game+'_setup.sh'],cwd=helper.root,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
                    self.assertEqual(result.returncode,0,result.stdout)
                    for path,data in files.items():self.assertEqual((helper.root/path).read_bytes(),data,path)
                    self.assertEqual((helper.root/'games'/game/'VERSION').read_text().strip(),{'cvspro':'1.2.0','doa2':'0.1.1','cfj':'0.6.3'}[game])
                ini=(helper.root/'MiSTer.ini').read_bytes();self.assertTrue(ini.startswith(b'[User]\ncustom=keep\n'));self.assertEqual(ini.count(('['+upper+' Pinedra]').encode()),1)
                if game=='doa2':
                    (helper.root/'pinedra/vr2core/Pinedra SPEC VR2.rbf').unlink()
                    before=(helper.root/'games/doa2/MANIFEST').read_bytes()
                    failed=subprocess.run([lifecycle.BASH,helper.shellroot+'/Scripts/doa2_setup.sh'],cwd=helper.root,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
                    self.assertNotEqual(failed.returncode,0);self.assertEqual((helper.root/'games/doa2/MANIFEST').read_bytes(),before)
