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
EXPECTED=b'[pinedra_gpu]\ndb_url = https://pinedra.ai/install/pinedra_gpu.json.zip\n'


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
            first=root/'downloader/first.ini';first.write_bytes(EXPECTED+b'filter = custom\n')
            second=root/'downloader_pinedra_gpu.ini';second.write_bytes(EXPECTED)
            result={'databases':{},'database_sources':{},'ignored_databases':[]}
            default={'section':'distribution_mister','db_url':'https://example.org/main.zip'}
            reader._load_drop_in_databases(str(root/'downloader.ini'),result,default)
            self.assertEqual(result['databases']['pinedra_gpu']['options']['filter'],'custom')
            self.assertEqual(len(result['ignored_databases']),1)
            self.assertEqual(result['database_sources']['pinedra_gpu'],str(first))


class PinedraCleanupTests(unittest.TestCase):
    def test_only_original_setup_is_delivered_without_registration_or_gpu_ownership(self):
        source,_=verify_one('pinedra-gpu',verbose=False)
        self.assertEqual(set(source['files']),{'Scripts/pinedra_setup.sh'})
        self.assertNotIn('archives',source)
        self.assertEqual(source['db_id'],'hyp36rmax/MisterFPGA-DownloaderPLUS/pinedra-gpu')
        self.assertFalse((ROOT/'dist/pinedra-gpu/setup.sh').exists())
        self.assertFalse((ROOT/'tools/templates/pinedra_subscription_setup.sh').exists())

    def test_original_downloader_accepts_the_setup_database(self):
        source,_=verify_one('pinedra-gpu',verbose=False)
        tree=ast.parse((ROOT/'tests/fixtures/naomi-pinedra-2026-11-28/db_entity.py.source').read_text(encoding='utf-8'))
        nodes=[n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=='DbEntity'
               or isinstance(n,ast.FunctionDef) and n.name=='_fix_folders']
        env={'DbOptions':dict,'DbEntityValidationException':ValueError}
        module=ast.Module(body=[ast.ImportFrom(module='__future__',names=[ast.alias(name='annotations')],level=0),*nodes],type_ignores=[])
        exec(compile(ast.fix_missing_locations(module),'original_db_entity','exec'),env)
        entity=env['DbEntity'](source,source['db_id'])
        self.assertEqual(set(entity.files),{'Scripts/pinedra_setup.sh'})

    def test_setup_payload_and_source_identity_match_official_database(self):
        from tools.common.native_runtime import validate_snapshot
        source,manifest=verify_one('pinedra-gpu',verbose=False)
        complete,_=verify_one('arcade-systems-complete',verbose=False)
        snapshot=manifest['source_snapshot'];original=snapshot['database']['files']['Scripts/pinedra_setup.sh']
        record=source['files']['Scripts/pinedra_setup.sh'];payload=snapshot['setup_script'].encode('utf-8')
        for key in ('hash','size','url'):self.assertEqual(record[key],original[key])
        self.assertEqual(record,complete['files']['Scripts/pinedra_setup.sh'])
        self.assertEqual(len(payload),record['size']);self.assertEqual(hashlib.md5(payload).hexdigest(),record['hash'])
        self.assertEqual(hashlib.sha256(payload).hexdigest(),snapshot['setup_sha256'])
        broken={**snapshot,'setup_script':snapshot['setup_script']+'# modified'}
        with self.assertRaises(ValidationError):validate_snapshot(load_module('pinedra-gpu')[0],broken)
        self.assertFalse((ROOT/'dist/pinedra-gpu/pinedra_setup.sh').exists())

    def test_no_retired_helpers_or_root_ini_are_published(self):
        from tools.common.archives import expanded_inventory
        retired={'Scripts/downloaderplus_pinedra_setup.sh','Scripts/downloaderplus_cvs2_setup.sh',
                 'Scripts/downloaderplus_mvc2_setup.sh','downloader_pinedra_gpu.ini'}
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

    def test_legacy_rebuild_preserves_user_configuration(self):
        from tools.build import build
        snapshot=json.loads((ROOT/'dist/pinedra-gpu/manifest.json').read_bytes())['source_snapshot']
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);ini=root/'downloader_pinedra_gpu.ini';before=EXPECTED+b'filter = custom\n';ini.write_bytes(before)
            out=root/'output'
            build('pinedra-gpu',output_root=out,source_cache={('native-runtime','pinedra-gpu'):(snapshot,None)})
            self.assertEqual(ini.read_bytes(),before)
            self.assertFalse((out/'setup.sh').exists())


if __name__=='__main__':unittest.main()
