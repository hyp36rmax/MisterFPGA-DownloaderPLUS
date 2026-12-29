"""Official Pinedra configuration discovery and retired-helper safety."""
import ast
import configparser
import glob
import hashlib
import io
import json
import os
import re
import tempfile
import unittest
from collections import namedtuple
from pathlib import Path
from unittest.mock import MagicMock

from tools.common.engine import ROOT,load_module
from tools.common.database import ValidationError
from tools.verify_dist import verify_one

FIXTURE=ROOT/'tests/fixtures/pinedra-subscription-2026-11-29'
LEGACY=b'[pinedra_gpu]\ndb_url = https://pinedra.ai/install/pinedra_gpu.json.zip\n'
EXPECTED=LEGACY+b'filter = pinedra vr2core\n'


def original_reader():
    tree=ast.parse((FIXTURE/'config_reader.py.source').read_text(encoding='utf-8'))
    nodes=[n for n in tree.body if isinstance(n,ast.ClassDef) and n.name in {'ConfigReader','IniConfig','IniParser'}
           or isinstance(n,ast.FunctionDef) and n.name in {'_deduplicate_drop_in_files','_is_eligible_drop_in'}]
    env=dict(configparser=configparser,glob=glob,io=io,os=os,re=re,Path=Path,
             FOLDER_downloader='downloader',DISTRIBUTION_MISTER_DB_ID='distribution_mister',
             InvalidConfigParameter=ValueError,K_DB_URL='db_url',K_DESCRIPTION='description',
             IgnoredDatabase=namedtuple('IgnoredDatabase','file section ctx line first_line',defaults=[0]))
    module=ast.Module(body=[ast.ImportFrom(module='__future__',names=[ast.alias(name='annotations')],level=0),*nodes],type_ignores=[])
    exec(compile(ast.fix_missing_locations(module),'original_config_reader','exec'),env)
    reader=env['ConfigReader'](MagicMock(),{'EXTRA_DROP_IN_DATABASE_FILES':''},0)
    # Keep discovery, INI parsing, URL parsing and duplicate handling unmodified.
    # Option conversion is outside this narrow test; preserve its supplied filter.
    class Options(dict):
        def any(self):return bool(self)
    reader._parse_database_options=lambda parser,section:Options(filter=parser.get_string('filter',''))
    return reader


class DownloaderDropInTests(unittest.TestCase):
    def test_source_provenance(self):
        evidence=json.loads((FIXTURE/'provenance.json').read_bytes())
        for name,sha in evidence['source_sha256'].items():
            self.assertEqual(hashlib.sha256((FIXTURE/name).read_bytes()).hexdigest(),sha)

    def test_configuration_is_read_before_the_download_run(self):
        tree=ast.parse((FIXTURE/'main.py.source').read_text(encoding='utf-8'))
        calls=[n for n in ast.walk(tree) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute)]
        read=next(n.lineno for n in calls if n.func.attr=='read_rest_env_and_config_file')
        run=next(n.lineno for n in calls if n.func.attr=='full_run')
        self.assertLess(read,run)

    def test_next_read_discovers_root_and_directory_drop_ins(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);(root/'downloader').mkdir();reader=original_reader()
            main=str(root/'downloader.ini')
            self.assertEqual(reader._discover_drop_in_files(main),[])
            target=root/'downloader_pinedra_gpu.ini';target.write_bytes(EXPECTED)
            other=root/'downloader/extra.ini';other.write_bytes(b'[extra]\ndb_url=https://example.org/db.zip\n')
            (root/'downloader/.hidden.ini').write_bytes(EXPECTED)
            self.assertEqual(reader._discover_drop_in_files(main),[str(other),str(target)])
            result={'databases':{},'database_sources':{},'ignored_databases':[]}
            reader._load_drop_in_databases(main,result,{'section':'distribution_mister','db_url':'https://example.org/main.zip'})
            self.assertEqual(result['databases']['pinedra_gpu']['db_url'],'https://pinedra.ai/install/pinedra_gpu.json.zip')
            self.assertEqual(result['database_sources']['pinedra_gpu'],str(target))

    def test_original_duplicate_handling_preserves_first_database_options(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);(root/'downloader').mkdir();reader=original_reader()
            first=root/'downloader/first.ini';first.write_bytes(LEGACY+b'filter = custom\n')
            second=root/'downloader_pinedra_gpu.ini';second.write_bytes(EXPECTED)
            result={'databases':{},'database_sources':{},'ignored_databases':[]}
            default={'section':'distribution_mister','db_url':'https://example.org/main.zip'}
            reader._load_drop_in_databases(str(root/'downloader.ini'),result,default)
            self.assertEqual(result['databases']['pinedra_gpu']['options']['filter'],'custom')
            self.assertEqual(len(result['ignored_databases']),1)
            self.assertEqual(result['database_sources']['pinedra_gpu'],str(first))


class PinedraEnrollmentTests(unittest.TestCase):
    def test_exact_drop_in_and_complete_record_identity(self):
        source,_=verify_one('pinedra-gpu',verbose=False)
        complete,_=verify_one('arcade-systems-complete',verbose=False)
        path='downloader_pinedra_gpu.ini';record=source['files'][path]
        self.assertEqual((ROOT/'dist/pinedra-gpu'/path).read_bytes(),EXPECTED)
        self.assertEqual(record,complete['files'][path])
        self.assertEqual(record,{'hash':hashlib.md5(EXPECTED).hexdigest(),'size':len(EXPECTED),
            'tags':[],'overwrite':False,'url':'https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/pinedra-gpu/'+path})
        config,policy=load_module('pinedra-gpu')
        for field,value in [('overwrite',True),('url','https://example.org/other.ini'),('hash','0'*32)]:
            bad={**source,'files':{path:{**record,field:value}}}
            with self.subTest(field=field),self.assertRaises(ValidationError):policy.validate_schema(bad,config)

    def test_normal_downloader_install_repeat_and_existing_file_preservation(self):
        from types import SimpleNamespace
        # Run the original file-check and overwrite branches, with real temporary files.
        path=ROOT/'tests/fixtures/cps1-migration-2026-10-31/process_db_index_worker.py.source'
        tree=ast.parse(path.read_text(encoding='utf-8'))
        nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in
               {'process_check_file_packages','process_validate_packages'}]
        env={'ReadOnlyFileSystem':lambda fs:fs}
        exec(compile(ast.fix_missing_locations(ast.Module(body=[ast.ImportFrom(module='__future__',names=[ast.alias(name='annotations')],level=0),*nodes],type_ignores=[])),str(path),'exec'),env)
        record=verify_one('pinedra-gpu',verbose=False)[0]['files']['downloader_pinedra_gpu.ini']
        cases=(None,EXPECTED,LEGACY,LEGACY+b'filter = custom\n',b'[pinedra_gpu]\ndb_url = https://example.org/custom.zip\n',b'[pinedra_gpu]\n')
        for original in cases:
            with self.subTest(original=original),tempfile.TemporaryDirectory() as tmp:
                root=Path(tmp);target=root/'downloader_pinedra_gpu.ini'
                if original is not None:target.write_bytes(original)
                pkg=SimpleNamespace(full_path=str(target),rel_path=target.name,description=record)
                fs=SimpleNamespace(are_files=lambda pkgs:([p for p in pkgs if Path(p.full_path).is_file()],[p for p in pkgs if not Path(p.full_path).is_file()]),
                    hash=lambda p:hashlib.md5(Path(p).read_bytes()).hexdigest())
                ctx=SimpleNamespace(file_system=fs,logger=MagicMock(),file_download_session_logger=MagicMock())
                store=SimpleNamespace(invalid_hashes=lambda pkgs:[True for p in pkgs])
                for run in range(2):
                    missing,check,installed=env['process_check_file_packages'](ctx,[pkg],'complete',store,'test')
                    valid,skipped,updates=env['process_validate_packages'](ctx,check)
                    self.assertEqual(updates,[])
                    if original is None and run==0:
                        self.assertEqual(missing,[pkg])
                        # Simulate the requested download using the exact published resource bytes.
                        target.write_bytes((ROOT/'dist/pinedra-gpu'/target.name).read_bytes())
                    else:self.assertEqual(missing,[])
                    self.assertEqual(target.read_bytes(),EXPECTED if original is None else original)
                    if original not in (None,EXPECTED):self.assertEqual(skipped,[pkg])
                result={'databases':{},'database_sources':{},'ignored_databases':[]}
                reader=original_reader()
                if original==b'[pinedra_gpu]\n':
                    with self.assertRaises(ValueError):reader._load_drop_in_databases(str(root/'downloader.ini'),result,{'section':'distribution_mister','db_url':'https://example.org/main.zip'})
                    continue
                reader._load_drop_in_databases(str(root/'downloader.ini'),result,{'section':'distribution_mister','db_url':'https://example.org/main.zip'})
                if original is None:
                    self.assertEqual(result['databases']['pinedra_gpu']['db_url'],'https://pinedra.ai/install/pinedra_gpu.json.zip')

    def test_existing_main_subscription_takes_precedence(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);(root/'downloader_pinedra_gpu.ini').write_bytes(EXPECTED)
            existing={'db_url':'https://example.org/user-selected.zip','options':{'filter':'custom'}}
            result={'databases':{'pinedra_gpu':existing},'database_sources':{'pinedra_gpu':'downloader.ini'},'ignored_databases':[]}
            main=root/'downloader.ini';main.write_bytes(b'[pinedra_gpu]\ndb_url = https://example.org/user-selected.zip\nfilter = custom\n')
            reader=original_reader();reader._load_drop_in_ini(str(main))
            result['database_sources']['pinedra_gpu']=str(main)
            reader._load_drop_in_databases(str(main),result,{'section':'distribution_mister','db_url':'https://example.org/main.zip'})
            self.assertEqual(result['databases']['pinedra_gpu'],existing)
            self.assertEqual(len(result['ignored_databases']),1)

    def test_tracked_drop_in_cleanup_uses_normal_ownership_and_deletion_rules(self):
        from test_cps1_migration import DownloaderCleanupTests
        helper=DownloaderCleanupTests();path='downloader_pinedra_gpu.ini'
        self.assertFalse(helper.run_cleanup(relative=path)[0])
        self.assertTrue(helper.run_cleanup(relative=path,other_owner='complete')[0])
        self.assertTrue(helper.run_cleanup(relative=path,current_owner='complete')[0])
        self.assertTrue(helper.run_cleanup(relative=path,allow_delete='none')[0])


class PinedraCleanupTests(unittest.TestCase):
    def test_compatibility_database_delivers_only_the_official_drop_in(self):
        source,_=verify_one('pinedra-gpu',verbose=False)
        self.assertEqual(set(source['files']),{'downloader_pinedra_gpu.ini'})
        self.assertIs(source['files']['downloader_pinedra_gpu.ini']['overwrite'],False)
        self.assertNotIn('archives',source)
        self.assertEqual(source['db_id'],'hyp36rmax/MisterFPGA-DownloaderPLUS/pinedra-gpu')
        self.assertFalse((ROOT/'dist/pinedra-gpu/setup.sh').exists())
        self.assertFalse((ROOT/'tools/templates/pinedra_subscription_setup.sh').exists())

    def test_original_downloader_accepts_the_enrollment_database(self):
        source,_=verify_one('pinedra-gpu',verbose=False)
        tree=ast.parse((ROOT/'tests/fixtures/naomi-pinedra-2026-11-28/db_entity.py.source').read_text(encoding='utf-8'))
        nodes=[n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=='DbEntity'
               or isinstance(n,ast.FunctionDef) and n.name=='_fix_folders']
        env={'DbOptions':dict,'DbEntityValidationException':ValueError}
        module=ast.Module(body=[ast.ImportFrom(module='__future__',names=[ast.alias(name='annotations')],level=0),*nodes],type_ignores=[])
        exec(compile(ast.fix_missing_locations(module),'original_db_entity','exec'),env)
        entity=env['DbEntity'](source,source['db_id'])
        self.assertEqual(entity.files,source['files'])

    def test_no_retired_helpers_are_published(self):
        from tools.common.archives import expanded_inventory
        retired={'Scripts/downloaderplus_pinedra_setup.sh','Scripts/downloaderplus_cvs2_setup.sh',
                 'Scripts/downloaderplus_mvc2_setup.sh'}
        for name in ('pinedra-gpu','naomi-mvc2','naomi-cvs2','arcade-systems-complete'):
            database,_=verify_one(name,verbose=False)
            self.assertFalse(retired & set(expanded_inventory(database)['files']))
        for name in ('naomi-mvc2','arcade-systems-complete'):
            database,_=verify_one(name,verbose=False)
            self.assertIn('Scripts/downloaderplus_mvc2_setup_unlock_all.sh',database['files'])
        self.assertFalse((ROOT/'dist/naomi-cvs2/setup.sh').exists())

    def test_previously_tracked_helpers_retire_under_normal_deletion_preferences(self):
        from test_cps1_migration import DownloaderCleanupTests
        helper=DownloaderCleanupTests()
        for game in ('pinedra','mvc2','cvs2'):
            path='Scripts/downloaderplus_'+game+'_setup.sh'
            self.assertFalse(helper.run_cleanup(relative=path)[0])
            self.assertTrue(helper.run_cleanup(relative=path,shared=True)[0])
            self.assertTrue(helper.run_cleanup(relative=path,allow_delete='none')[0])
        helper.test_nonempty_folder_is_never_removed(relative='Scripts')

    def test_setup_retirement_protects_the_official_subscription_owner(self):
        from test_cps1_migration import DownloaderCleanupTests
        helper=DownloaderCleanupTests();path='Scripts/pinedra_setup.sh'
        # Execute original Downloader candidate selection and ownership/deletion logic.
        self.assertTrue(helper.run_cleanup(relative=path,other_owner='pinedra_gpu')[0])
        self.assertTrue(helper.run_cleanup(relative=path,current_owner='pinedra_gpu')[0])
        self.assertTrue(helper.run_cleanup(relative=path,shared=True)[0])
        self.assertFalse(helper.run_cleanup(relative=path)[0])
        self.assertTrue(helper.run_cleanup(relative=path,allow_delete='none')[0])
        helper.test_nonempty_folder_is_never_removed(relative='Scripts')

    def test_no_official_pinedra_payload_has_downloaderplus_ownership(self):
        from tools.common.archives import expanded_inventory
        source,manifest=verify_one('pinedra-gpu',verbose=False)
        complete,_=verify_one('arcade-systems-complete',verbose=False)
        official=set(manifest['source_snapshot']['database']['files'])
        for name,database in (('pinedra-gpu',source),('complete',complete),
                              ('mvc2',verify_one('naomi-mvc2',verbose=False)[0]),
                              ('cvs2',verify_one('naomi-cvs2',verbose=False)[0])):
            with self.subTest(module=name):self.assertFalse(official & set(expanded_inventory(database)['files']))
        config,policy=load_module('pinedra-gpu')
        record=manifest['source_snapshot']['database']['files']['Scripts/pinedra_setup.sh']
        bad={**source,'files':{'Scripts/pinedra_setup.sh':{**record,'tags':[]}}}
        with self.assertRaises(ValidationError):policy.validate_schema(bad,config)

    def test_pr40_upgrade_removes_only_the_duplicate_setup_record(self):
        from tools.common.archives import expanded_inventory
        from tools.common.database import unpack
        fixture=ROOT/'tests/fixtures/pinedra-final-cleanup-2026-11-29'
        baseline=json.loads((fixture/'baseline.json').read_bytes())
        before=unpack((fixture/'complete-pr40.json.zip').read_bytes())
        # Replay the recorded cohort so future approved game updates are not frozen.
        from tools.common.arcade_systems import merge_complete
        cohort=unpack((fixture/'contributors-pr40.json.zip').read_bytes())
        cohort['source_databases']['pinedra-gpu']=verify_one('pinedra-gpu',verbose=False)[0]
        after,_=merge_complete(load_module('arcade-systems-complete')[0],cohort['source_databases'],cohort['registry_snapshot'])
        a=expanded_inventory(before);b=expanded_inventory(after)
        self.assertEqual(set(a['files'])-set(b['files']),{'Scripts/pinedra_setup.sh'})
        self.assertEqual(set(b['files'])-set(a['files']),{'downloader_pinedra_gpu.ini'})
        for p in set(b['files']) & set(a['files']):self.assertEqual(a['files'][p],b['files'][p],p)
        for p in b['folders']:self.assertEqual(a['folders'][p],b['folders'][p],p)
        self.assertEqual(len(a['files']),baseline['complete_files_before'])
        self.assertEqual(len(b['files']),baseline['complete_files_after']+1)

    def test_clean_and_repeat_builds_preserve_all_other_distribution_files(self):
        from tools.build import build
        names=('pinedra-gpu','arcade-systems-complete')
        paths=[p for directory in ('dist','data') for p in (ROOT/directory).rglob('*')
               if p.is_file() and not any(p.is_relative_to(ROOT/'dist'/n) for n in names)]
        before={p:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
        snapshot=json.loads((ROOT/'dist/pinedra-gpu/manifest.json').read_bytes())['source_snapshot']
        cache={('native-runtime','pinedra-gpu'):(snapshot,None)}
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            for n in names:
                out=root/n
                self.assertTrue(build(n,output_root=out,source_cache=cache)['changed'])
                self.assertFalse(build(n,output_root=out,source_cache=cache)['changed'])
                self.assertEqual((out/(n+'.json.zip')).read_bytes(),(ROOT/'dist'/n/(n+'.json.zip')).read_bytes())
        self.assertEqual(before,{p:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})

    def test_legacy_rebuild_preserves_user_configuration(self):
        from tools.build import build
        snapshot=json.loads((ROOT/'dist/pinedra-gpu/manifest.json').read_bytes())['source_snapshot']
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);ini=root/'downloader_pinedra_gpu.ini';before=LEGACY+b'filter = custom\n';ini.write_bytes(before)
            out=root/'output'
            build('pinedra-gpu',output_root=out,source_cache={('native-runtime','pinedra-gpu'):(snapshot,None)})
            self.assertEqual(ini.read_bytes(),before)
            self.assertFalse((out/'setup.sh').exists())


if __name__=='__main__':unittest.main()
