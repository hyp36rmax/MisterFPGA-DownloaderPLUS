"""Native release provenance, isolated setup lifecycle and user-owned configuration."""
import ast
import copy
import hashlib
import io
import json
import os
import shutil
import subprocess
import tarfile
import tempfile
import unittest
import zipfile
from pathlib import Path

from tools.build import build
from tools.common.database import ValidationError, canonical_json, unpack
from tools.common.engine import ROOT, load_module, validate_module_collisions
from tools.common.native_runtime import (GAMES as ALL_GAMES,NAV,PINEDRA_URL,generate,read_package,runtime_zip,
                                         verify_runtime_zip,validate_snapshot,latest_snapshot)
from tools.common.archives import expanded_inventory,validate_archives
from tools.common.arcade_systems import registry,eligible_modules
from tools.common.stg_sources import approvals
from tools.verify_dist import verify_one

FIXTURE=ROOT/'tests/fixtures/naomi-pinedra-2026-11-28'
NAMES=('pinedra-gpu','naomi-mvc2','naomi-cvs2')
GAMES={name:ALL_GAMES[name] for name in NAMES if name in ALL_GAMES}
BASH=shutil.which('bash') if os.name!='nt' else next((str(p) for p in [Path('C:/Program Files/Git/bin/bash.exe')] if p.exists()),None)

def runtime_file(name):
    snapshot=json.loads((ROOT/'dist'/name/'manifest.json').read_bytes())['source_snapshot']
    return ROOT/'dist'/name/('runtime-'+snapshot['archive_sha256']+'.zip')


class NativeNaomiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.modules={n:verify_one(n,verbose=False) for n in NAMES}

    def test_source_release_integrity_and_original_manifest(self):
        for name in GAMES:
            c,_=load_module(name);d,m=self.modules[name];snapshot=m['source_snapshot']
            validate_snapshot(c,snapshot)
            raw=runtime_file(name).read_bytes();verify_runtime_zip(raw,snapshot,c)
            self.assertFalse(snapshot['release']['prerelease']);self.assertFalse(snapshot['release']['draft'])
            self.assertEqual(snapshot['asset']['digest'],'sha256:'+snapshot['archive_sha256'])
            self.assertTrue(all(p.startswith(('_Other/','games/','Scripts/','MiSTer_')) for p in snapshot['entries']))
            self.assertEqual(d['archives']['runtime']['extract'],'selective')
            self.assertNotIn('target_folder',d['archives']['runtime'])

    def test_gpu_remains_only_in_original_subscription(self):
        official=self.modules['pinedra-gpu'][1]['source_snapshot']['database']
        self.assertEqual(official['db_id'],'pinedra_gpu')
        for d,m in self.modules.values():
            paths=expanded_inventory(d)['files']
            self.assertFalse(set(paths)&set(official['files']))
            self.assertFalse(any(p.startswith('pinedra/') or p.endswith('.rbf') for p in paths))
            self.assertEqual(m['validation']['gpu_records_owned'],0)

    def test_protected_paths_never_enter_managed_inventory(self):
        for d,m in self.modules.values():
            for path in expanded_inventory(d)['files']:
                self.assertNotIn(path,{'MiSTer.ini','games/mvc2/mvc2.cfg','games/cvs2/cvs2.cfg'})
                if path!='downloader_pinedra_gpu.ini':self.assertFalse(path.endswith(('.cfg','.ini','.chd','.iso','.gdi','.map','.vmu')))
                self.assertNotIn('/roms/',path);self.assertNotIn('/saves/',path)
            self.assertEqual(m['validation']['user_configuration_records'],0)

    def test_original_other_launchers_and_setup_bytes_are_preserved(self):
        import xml.etree.ElementTree as ET
        for name,(game,upper,repo) in GAMES.items():
            d,m=self.modules[name];s=m['source_snapshot']
            with zipfile.ZipFile(runtime_file(name)) as z:
                for path,r in s['entries'].items():
                    raw=z.read(path);self.assertEqual(hashlib.sha256(raw).hexdigest(),r['sha256'])
                    self.assertEqual((z.getinfo(path).external_attr>>16)&0o777,r['mode'])
                    if path.endswith('.mgl'):
                        self.assertTrue(path.startswith('_Other/'))
                        tree=ET.fromstring(raw);self.assertEqual(tree.findtext('rbf'),'pinedra/config/Pinedra Collection')
                        self.assertEqual(tree.find('setname').get('same_dir'),'1')
            with zipfile.ZipFile(runtime_file(name)) as z:
                launcher=z.read(f'_Other/{GAMES[name][1]} Arcade (Pinedra).mgl')
            self.assertEqual((ROOT/'dist'/name/'launcher.mgl').read_bytes(),launcher)
            title={'mvc2':'Marvel vs. Capcom 2','cvs2':'Capcom vs. SNK 2'}[game]
            self.assertEqual(d['files'][NAV+f'/{title} Arcade (Pinedra).mgl']['hash'],hashlib.md5(launcher).hexdigest())

    def test_native_scope_is_in_complete_and_excluded_from_stg(self):
        before=json.loads((FIXTURE/'registry-before.json').read_bytes());current=json.loads((ROOT/'tests/fixtures/native-expansion-20261228/registry-before.json').read_bytes())
        for n in NAMES:
            self.assertEqual(current['modules'][n]['management_state'],'managed')
            self.assertTrue(current['modules'][n]['include_in_arcade_systems_complete'])
            self.assertIn(n,eligible_modules());current['modules'].pop(n)
        self.assertEqual(current['modules']['capcom-cps15']['authority'],'Coin-OpCollection/Distribution-MiSTerFPGA')
        before['modules']['capcom-cps15']['authority']='Coin-OpCollection/Distribution-MiSTerFPGA'
        self.assertEqual(current['modules']['capcom-cps2']['authority'],'Coin-OpCollection/Distribution-MiSTerFPGA')
        before['modules']['capcom-cps2']['authority']='Coin-OpCollection/Distribution-MiSTerFPGA'
        self.assertEqual(current['modules'].pop('sega-naomi')['include_in_arcade_systems_complete'],False)
        self.assertEqual(current['modules']['capcom-cps3']['authority'],'Coin-OpCollection/Distribution-MiSTerFPGA')
        before['modules']['capcom-cps3']['authority']='Coin-OpCollection/Distribution-MiSTerFPGA'
        before['reserved_authorities']['_CAPCOM CPS3']='Coin-OpCollection/Distribution-MiSTerFPGA'
        promoted=current['modules']['pgm2-ezio-arcade-systems']
        self.assertEqual(promoted['authority'],'hyp36rmax/PGM-Mister-EZIOCHIU')
        self.assertEqual(promoted['management_state'],'managed')
        before['modules']['pgm2-ezio-arcade-systems']=copy.deepcopy(promoted)
        before['modules']['arcade-systems-reserve']['destination_roots'].remove('_Arcade/_Arcade Systems/_PGM2 (EZIO)')
        from tools.common.asset_sources import activation_registry
        plan=json.loads((ROOT/'data/asset-module-review.json').read_bytes())
        before=activation_registry(plan['modules'],before)
        self.assertEqual(before,current)
        self.assertFalse(set(NAMES)&{n for entry in approvals().values() for n in entry['configs']})

    def test_native_build_does_not_modify_existing_published_files_or_data(self):
        # Compare around this build, rather than freezing unrelated future upstream updates.
        paths=[p for directory in ('dist','data') for p in (ROOT/directory).rglob('*')
               if p.is_file() and not any(p.is_relative_to(ROOT/'dist'/n) for n in NAMES)]
        before={p:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
        for name in NAMES:
            snapshot=self.modules[name][1]['source_snapshot']
            raw=runtime_file(name).read_bytes() if name in GAMES else None
            build(name,source_cache={('native-runtime',name):(snapshot,raw)})
        self.assertEqual(before,{p:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})

    def test_collisions_and_tampered_archives_fail(self):
        databases=[d for d,m in self.modules.values()]
        validate_module_collisions(databases)
        c,_=load_module('naomi-mvc2');s=self.modules['naomi-mvc2'][1]['source_snapshot'];raw=runtime_file('naomi-mvc2').read_bytes()
        for mutation in ('byte','extra','case'):
            with zipfile.ZipFile(io.BytesIO(raw)) as z:files={p:z.read(p) for p in z.namelist()};modes={p:r['mode'] for p,r in s['entries'].items()}
            path=next(iter(files))
            if mutation=='byte':files[path]+=b'changed'
            else:files[path.swapcase() if mutation=='case' else 'games/mvc2/mvc2.cfg']=b'bad';modes[next(reversed(files))]=0o644
            with self.assertRaises((ValidationError,ValueError,KeyError)):verify_runtime_zip(runtime_zip(files,modes),s,c)

    def test_title_specific_upstream_update_script_paths(self):
        from tools.common.native_runtime import allowed_file, managed_destination
        for name,(game,upper,repo) in GAMES.items():
            path=f'Scripts/{game}_update.sh'
            other='cvs2' if game=='mvc2' else 'mvc2'
            self.assertTrue(allowed_file(path,game,upper))
            self.assertTrue(managed_destination(path,'files'))
            for bad in (f'Scripts/{other}_update.sh','Scripts/unknown_update.sh',
                        f'Scripts/{game}_update.sh.bak',f'games/{game}/{game}.cfg'):
                self.assertFalse(allowed_file(bad,game,upper))

    def test_unsafe_source_members_configs_and_links_fail_closed(self):
        for name,kind in [('../escape','file'),('games/mvc2/mvc2.cfg','file'),('MiSTer_MVC2','link')]:
            buf=io.BytesIO()
            with tarfile.open(fileobj=buf,mode='w:gz') as t:
                info=tarfile.TarInfo(name);info.mode=0o644
                if kind=='link':info.type=tarfile.SYMTYPE;info.linkname='../../outside';t.addfile(info)
                else:info.size=1;t.addfile(info,io.BytesIO(b'x'))
            with self.assertRaises((ValidationError,ValueError)):read_package(buf.getvalue(),'mvc2','MVC2')

    def test_failed_source_update_keeps_last_good_outputs(self):
        for n in NAMES:
            c,_=load_module(n);m=self.modules[n][1];z=runtime_file(n).read_bytes() if n in GAMES else None
            cache={('native-runtime',n):(m['source_snapshot'],z)}
            with tempfile.TemporaryDirectory(dir=ROOT.parent) as tmp:
                output=Path(tmp);self.assertTrue(output.resolve().is_relative_to(ROOT.parent.resolve()))
                build(n,output_root=output,source_cache=cache);before={p.name:p.read_bytes() for p in output.iterdir()}
                self.assertFalse(build(n,output_root=output,source_cache=cache)['changed'])
                self.assertEqual(before,{p.name:p.read_bytes() for p in output.iterdir()})
                if n in GAMES:
                    bad=copy.deepcopy(m['source_snapshot']);bad['archive_sha256']='0'*64
                    cache[('native-runtime',n)]=(bad,z)
                    with self.assertRaises(ValidationError):build(n,output_root=output,source_cache=cache)
                    self.assertEqual(before,{p.name:p.read_bytes() for p in output.iterdir()})

    def test_release_download_counters_do_not_change_generated_source_identity(self):
        name='naomi-mvc2';c,_=load_module(name);saved=self.modules[name][1]['source_snapshot']
        with zipfile.ZipFile(runtime_file(name)) as z:files={p:z.read(p) for p in z.namelist()}
        buffer=io.BytesIO()
        with tarfile.open(fileobj=buffer,mode='w:gz') as t:
            for path,data in files.items():
                info=tarfile.TarInfo(path);info.mode=saved['entries'][path]['mode'];info.size=len(data);t.addfile(info,io.BytesIO(data))
        raw=buffer.getvalue();asset=copy.deepcopy(saved['asset']);asset.update(size=len(raw),digest='sha256:'+hashlib.sha256(raw).hexdigest())
        checksum=(hashlib.sha256(raw).hexdigest()+'  '+asset['name']+'\n').encode()
        check_asset=copy.deepcopy(saved['checksum_asset']);check_asset.update(size=len(checksum),digest='sha256:'+hashlib.sha256(checksum).hexdigest())
        release=copy.deepcopy(saved['release']);release['assets']=[asset,check_asset]
        nightly=copy.deepcopy(release);nightly.update(prerelease=True,published_at='2099-01-01T00:00:00Z',tag_name='nightly')
        draft=copy.deepcopy(release);draft.update(draft=True,published_at='2099-01-02T00:00:00Z')
        older=copy.deepcopy(release);older.update(published_at='2000-01-01T00:00:00Z',tag_name='0.0')
        def fetcher(url):
            if url.endswith('/releases?per_page=20'):return json.dumps([nightly,older,release,draft]).encode()
            if '/commits/' in url:return json.dumps({'sha':saved['source_revision']}).encode()
            if url==asset['browser_download_url']:return raw
            if url==check_asset['browser_download_url']:return checksum
            self.fail(url)
        first,first_zip=latest_snapshot(c,fetcher)
        self.assertEqual(first['release']['tag_name'],saved['release']['tag_name'])
        release['download_count']=900;asset['download_count']=899;check_asset['download_count']=888
        second,second_zip=latest_snapshot(c,fetcher)
        self.assertEqual(first,second);self.assertEqual(first_zip,second_zip)

    def test_original_downloader_uses_selective_archive_without_fallback_or_empty_root(self):
        evidence=json.loads((FIXTURE/'downloader.json').read_bytes())
        for file,sha in evidence['source_sha256'].items():
            self.assertEqual(hashlib.sha256((FIXTURE/(file+'.source')).read_bytes()).hexdigest(),sha)
        key='jobs__process_zip_index_worker.py';raw=(FIXTURE/(key+'.source')).read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(),evidence['source_sha256'][key])
        tree=ast.parse(raw.decode());node=next(n for n in ast.walk(tree) if isinstance(n,ast.FunctionDef) and n.name=='_create_target_package')
        # Execute the original function: selective archives require no target package.
        node.decorator_list=[]
        import types
        env={'ZipKind':types.SimpleNamespace(EXTRACT_ALL_CONTENTS='all',EXTRACT_SINGLE_FILES='selective')}
        module=ast.Module(body=[ast.ImportFrom(module='__future__',names=[ast.alias(name='annotations')],level=0),node],type_ignores=[])
        exec(compile(ast.fix_missing_locations(module),'original_downloader','exec'),env)
        self.assertEqual(env['_create_target_package'](None,'selective',{}),(None,None))
        for n in GAMES:
            desc=self.modules[n][0]['archives']['runtime']
            self.assertNotIn('target_folder',desc)
            validate_archives(self.modules[n][0],{'derived_db_id':self.modules[n][0]['db_id'],'selection_archives':['runtime'],'selection_tags':[]},rootless_selective=True)
            with self.assertRaises(ValidationError):validate_archives(self.modules[n][0],{'derived_db_id':self.modules[n][0]['db_id'],'selection_archives':['runtime'],'selection_tags':[]})
        self.assertIn("if not needs_extracting_single_files and less_file_count and less_accumulated_mbs:",raw.decode())

    def test_normal_tracked_runtime_retirement_preserves_untracked_and_shared_files(self):
        from test_cps1_migration import DownloaderCleanupTests
        helper=DownloaderCleanupTests();path='games/mvc2/bin/retired-runtime'
        self.assertFalse(helper.run_cleanup(relative=path)[0])
        self.assertTrue(helper.run_cleanup(relative=path,shared=True)[0])
        self.assertTrue(helper.run_cleanup(relative=path,allow_delete='none')[0])
        helper.test_nonempty_folder_is_never_removed(relative='games/mvc2')

    def test_versioned_installer_records_preserve_authoritative_sources_and_checksums(self):
        for name in GAMES:
            d,m=self.modules[name];snapshot=m['source_snapshot']
            asset=snapshot['asset'];checks=snapshot['checksum_asset'];text=snapshot['checksum_text'].encode('ascii')
            self.assertEqual(d['files']['Scripts/'+asset['name']],
                {'hash':snapshot['archive_md5'],'size':asset['size'],'tags':[],'url':asset['browser_download_url']})
            self.assertEqual(d['files']['Scripts/'+checks['name']],
                {'hash':hashlib.md5(text).hexdigest(),'size':len(text),'tags':[],'url':checks['browser_download_url']})
            self.assertFalse(any(p.startswith('Scripts/.config/downloaderplus/') for p in expanded_inventory(d)['files']))
            self.assertEqual(hashlib.sha256(text).hexdigest(),checks['digest'][7:])
        from test_cps1_migration import DownloaderCleanupTests
        helper=DownloaderCleanupTests();path='Scripts/cvs2-mister-0.3.1.tar.gz'
        self.assertFalse(helper.run_cleanup(relative=path)[0])
        self.assertTrue(helper.run_cleanup(relative=path,shared=True)[0])
        self.assertTrue(helper.run_cleanup(relative=path,allow_delete='none')[0])
        helper.test_nonempty_folder_is_never_removed(relative='Scripts')

    def test_documented_subscription_and_user_config_contract(self):
        guide=(ROOT/'docs/naomi-pinedra.md').read_text(encoding='utf-8')
        for n in GAMES:self.assertIn('['+load_module(n)[0]['derived_db_id']+']',guide)
        self.assertIn('[pinedra_gpu]',guide)
        self.assertIn('unlock = all',guide);self.assertIn('not a Downloader record',guide)

@unittest.skipUnless(BASH,'A Bash shell is required for isolated setup lifecycle tests')
class NativeSetupTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(prefix='naomi-test-',dir=ROOT.parent);self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name);self.assertTrue(self.root.resolve().is_relative_to(ROOT.parent.resolve()))
        if os.name=='nt':self.shellroot=subprocess.check_output([BASH,'-c','cygpath -u "$1"','bash',str(self.root)],text=True).strip()
        else:self.shellroot=str(self.root)

    def run_helper(self,name,success=True):
        self.assertEqual(name,'naomi-mvc2')
        env=dict(os.environ,DOWNLOADERPLUS_NAOMI_FAT=self.shellroot)
        script=ROOT/'dist'/name/'setup.sh'
        r=subprocess.run([BASH,str(script).replace('\\','/')],env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf-8')
        if success:self.assertEqual(r.returncode,0,r.stdout)
        else:self.assertNotEqual(r.returncode,0,r.stdout)
        return r

    def stage_game(self,name='naomi-mvc2',source_zip=None):
        from tools.common.native_runtime import GAMES
        game,upper,_=GAMES[name];m=json.loads((ROOT/'dist'/name/'manifest.json').read_bytes());s=m['source_snapshot']
        with zipfile.ZipFile(source_zip or runtime_file(name)) as z:
            files={p:z.read(p) for p in z.namelist()}
            modes={p:(z.getinfo(p).external_attr>>16)&0o777 for p in z.namelist()}
        version=files[f'games/{game}/VERSION'].decode().strip()
        asset_name=f'{game}-mister-{version}.tar.gz'
        # Construct an isolated package with the original payload bytes and modes.
        # No ARM program is executed. The unchanged upstream installer validates its manifest.
        cache=self.root/'Scripts';cache.mkdir(parents=True,exist_ok=True)
        pkg=cache/asset_name
        with tarfile.open(pkg,'w:gz') as t:
            for path,data in files.items():
                info=tarfile.TarInfo(path);info.mode=modes[path];info.size=len(data);t.addfile(info,io.BytesIO(data))
        (cache/asset_name.replace('.tar.gz','.sha256')).write_bytes((hashlib.sha256(pkg.read_bytes()).hexdigest()+'  '+pkg.name+'\n').encode('ascii'))
        setup=self.root/'Scripts'/f'{game}_setup.sh';setup.write_bytes(files[f'Scripts/{game}_setup.sh'])
        for path in ('pinedra/lib/libGL.so.1','pinedra/config/Pinedra Collection.rbf','pinedra/VERSION'):
            q=self.root/path;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(b'20261129b\n' if path.endswith('VERSION') else b'synthetic dependency sentinel')
        return cache

    def run_original(self,name):
        game=name[6:];script=self.root/'Scripts'/f'{game}_setup.sh'
        env=dict(os.environ,**{game.upper()+'_FAT':self.shellroot})
        result=subprocess.run([BASH,self.shellroot+f'/Scripts/{game}_setup.sh'],cwd=self.root,env=env,
                              stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
        self.assertEqual(result.returncode,0,result.stdout)
        self.assertIn('Package:',result.stdout)
        return result

    def test_original_scripts_discover_packages_without_arguments(self):
        for name in ('naomi-mvc2','naomi-cvs2'):
            self.stage_game(name);self.run_original(name)
            snapshot=json.loads((ROOT/'dist'/name/'manifest.json').read_bytes())['source_snapshot']
            version=self.root/'games'/name[6:]/'VERSION'
            self.assertEqual(version.read_text().strip(),snapshot['release']['tag_name'])
        cfg=self.root/'games/mvc2/mvc2.cfg'
        self.assertFalse(cfg.exists())
        self.run_helper('naomi-mvc2');self.assertEqual(cfg.read_bytes(),b'unlock = all\n')

    def test_original_cvs2_upgrade_and_repeat_preserve_user_files(self):
        old=ROOT/'dist/naomi-cvs2/runtime-f515ba5375bed3c5fb72f6a9c2dfca2276b0fb0e1e7265a281a0fa4f67612b35.zip'
        scripts=self.stage_game('naomi-cvs2',old);self.run_original('naomi-cvs2')
        self.assertEqual((self.root/'games/cvs2/VERSION').read_text().strip(),'0.3.1')
        user=self.root/'games/cvs2/cvs2.cfg';user.write_bytes(b'custom = keep\n')
        unrelated=scripts/'user-provided.tar.gz';unrelated.write_bytes(b'user archive')
        old_archive=scripts/'cvs2-mister-0.3.1.tar.gz';os.utime(old_archive,(1,1))
        self.stage_game('naomi-cvs2');self.run_original('naomi-cvs2');self.run_original('naomi-cvs2')
        latest=json.loads((ROOT/'dist/naomi-cvs2/manifest.json').read_bytes())['source_snapshot']['release']['tag_name']
        self.assertEqual((self.root/'games/cvs2/VERSION').read_text().strip(),latest)
        self.assertEqual(user.read_bytes(),b'custom = keep\n');self.assertEqual(unrelated.read_bytes(),b'user archive')
        self.assertTrue(old_archive.exists())  # The unchanged installer does not delete arbitrary archives.

    def test_fresh_default_and_repeat_setup_preserve_user_data(self):
        self.stage_game();self.run_helper('naomi-mvc2')
        cfg=self.root/'games/mvc2/mvc2.cfg';self.assertEqual(cfg.read_bytes(),b'unlock = all\n')
        sentinels={'games/mvc2/env.txt':b'MVC2_ROM=/custom\n','games/mvc2/saves/user.vmu':b'synthetic save',
                   'games/mvc2/roms/mvsc2/user.zip':b'synthetic game-data sentinel','config/inputs/user.map':b'custom map'}
        for path,data in sentinels.items():q=self.root/path;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(data)
        ini=self.root/'MiSTer.ini';original=ini.read_bytes();cfg.write_bytes(b'# user choice\nunlock = none\nrate = arcade15\n')
        self.run_helper('naomi-mvc2');self.assertEqual(cfg.read_bytes(),b'# user choice\nunlock = none\nrate = arcade15\n')
        self.assertEqual(ini.read_bytes(),original)
        for path,data in sentinels.items():self.assertEqual((self.root/path).read_bytes(),data)

    def test_missing_option_append_only_and_explicit_preferences_unchanged(self):
        self.stage_game();cfg=self.root/'games/mvc2/mvc2.cfg';cfg.parent.mkdir(parents=True)
        for initial,expected in [(b'rate = arcade\n# unlock = none\n',b'rate = arcade\n# unlock = none\nunlock = all\n'),
                                 (b'custom = value',b'custom = value\nunlock = all\n'),
                                 (b'unlock = none\ncustom = value\n',b'unlock = none\ncustom = value\n'),
                                 (b'  unlock\t= custom\r\n',b'  unlock\t= custom\r\n')]:
            cfg.write_bytes(initial);self.run_helper('naomi-mvc2');self.assertEqual(cfg.read_bytes(),expected)

    def test_existing_ini_sections_are_not_rewritten(self):
        self.stage_game();ini=self.root/'MiSTer.ini';before=b'[MiSTer]\nvideo_mode=custom\n[MVC2 Pinedra]\nmain=UserCustomMain\n';ini.write_bytes(before)
        self.run_helper('naomi-mvc2');self.assertEqual(ini.read_bytes(),before)

    def test_missing_outdated_dependency_and_interrupted_package_refuse_setup(self):
        cache=self.stage_game();version=self.root/'pinedra/VERSION';version.write_text('20261115\n')
        self.run_helper('naomi-mvc2',False);self.assertFalse((self.root/'games/mvc2/mvc2.cfg').exists());self.assertFalse((self.root/'MiSTer.ini').exists())
        version.write_text('20261129b\n');next(cache.glob('mvc2-mister-*.tar.gz')).write_bytes(b'interrupted transfer')
        self.run_helper('naomi-mvc2',False);self.assertFalse((self.root/'MiSTer.ini').exists())
        (self.root/'pinedra/lib/libGL.so.1').unlink();self.run_helper('naomi-mvc2',False)

    def test_cvs2_original_initial_setup_preserves_existing_cfg(self):
        self.stage_game('naomi-cvs2');cfg=self.root/'games/cvs2/cvs2.cfg';cfg.parent.mkdir(parents=True);cfg.write_bytes(b'unlock = none\ncustom = yes\n')
        self.run_original('naomi-cvs2');self.assertEqual(cfg.read_bytes(),b'unlock = none\ncustom = yes\n');self.assertIn(b'[CVS2 Pinedra]',(self.root/'MiSTer.ini').read_bytes())

    def test_update_and_reinstall_do_not_reset_cfg_or_game_data(self):
        self.stage_game();self.run_helper('naomi-mvc2')
        cfg=self.root/'games/mvc2/mvc2.cfg';choice=b'unlock = none\nrate = arcade15\n';cfg.write_bytes(choice)
        sentinel=self.root/'games/mvc2/disc/user.chd';sentinel.write_bytes(b'synthetic data')
        with zipfile.ZipFile(runtime_file('naomi-mvc2')) as z:
            for path in z.namelist():
                target=self.root/path;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(z.read(path))
        self.assertEqual(cfg.read_bytes(),choice);self.assertEqual(sentinel.read_bytes(),b'synthetic data')
        (self.root/'MiSTer_MVC2').unlink();self.run_helper('naomi-mvc2')
        self.assertTrue((self.root/'MiSTer_MVC2').is_file());self.assertEqual(cfg.read_bytes(),choice)

    def test_noncanonical_existing_game_section_requires_review_without_changes(self):
        self.stage_game();ini=self.root/'MiSTer.ini';before=b'[MiSTer]\n  [mvc2 pinedra]\nmain=UserChoice\n';ini.write_bytes(before)
        self.run_helper('naomi-mvc2',False);self.assertEqual(ini.read_bytes(),before)

    def test_optional_mvc2_title_and_purpose_are_clear(self):
        self.stage_game();result=self.run_helper('naomi-mvc2')
        self.assertIn('MVC2 Setup + Unlock All — DownloaderPLUS',result.stdout)
        self.assertIn('fighters, colors and stages',result.stdout)
        self.assertIn('explicit unlock preferences',result.stdout)


if __name__=='__main__':unittest.main()
