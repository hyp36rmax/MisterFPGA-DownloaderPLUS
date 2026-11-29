"""Pinned Downloader discovery and safe, explicit root subscription registration."""
import ast
import configparser
import glob
import hashlib
import io
import json
import os
import re
import subprocess
import tempfile
import unittest
from collections import namedtuple
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock

import test_naomi_pinedra as native_tests
BASH=native_tests.BASH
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


@unittest.skipUnless(BASH,'Bash is required for isolated helper tests')
class PinedraRegistrationTests(unittest.TestCase):
    def setUp(self):
        self.harness=native_tests.NativeSetupTests();self.harness.setUp();self.addCleanup(self.harness.doCleanups)
        self.root=self.harness.root

    def run_helper(self,success=True):return self.harness.run_helper('pinedra-gpu',success)

    def test_fresh_exact_root_file_repeated_setup_and_custom_options(self):
        main=self.root/'downloader.ini';content=b'[MiSTer]\nfilter = custom\nallow_delete = none\n';main.write_bytes(content)
        result=self.run_helper();target=self.root/'downloader_pinedra_gpu.ini'
        self.assertEqual(target.read_bytes(),EXPECTED);self.assertIn('Step 2: Run Update All',result.stdout)
        self.run_helper();self.assertEqual(target.read_bytes(),EXPECTED);self.assertEqual(main.read_bytes(),content)

    def test_existing_directory_subscription_and_custom_options_are_preserved(self):
        folder=self.root/'downloader';folder.mkdir();p=folder/'gpu.ini'
        content=b'[PINEDRA_GPU] ; original\r\ndb_url : "https://pinedra.ai/install/pinedra_gpu.json.zip" ; keep\r\nfilter = custom\r\n'
        p.write_bytes(content);self.run_helper();self.assertEqual(p.read_bytes(),content)
        self.assertFalse((self.root/'downloader_pinedra_gpu.ini').exists())

    def test_duplicates_across_both_drop_in_locations_refuse_without_writes(self):
        folder=self.root/'downloader';folder.mkdir();a=folder/'gpu.ini';a.write_bytes(EXPECTED)
        b=self.root/'downloader_custom.ini';b.write_bytes(EXPECTED)
        self.run_helper(False);self.assertEqual(a.read_bytes(),EXPECTED);self.assertEqual(b.read_bytes(),EXPECTED)
        self.assertFalse((self.root/'downloader_pinedra_gpu.ini').exists())

    def test_duplicate_sections_in_one_file_refuse_without_writes(self):
        p=self.root/'downloader.ini';content=EXPECTED+EXPECTED;p.write_bytes(content)
        self.run_helper(False);self.assertEqual(p.read_bytes(),content)

    def test_wrong_case_sensitive_url_refuses_without_writes(self):
        p=self.root/'downloader.ini';content=EXPECTED.replace(b'/install/',b'/INSTALL/');p.write_bytes(content)
        self.run_helper(False);self.assertEqual(p.read_bytes(),content)

    def test_partial_or_unrelated_root_file_is_never_replaced(self):
        target=self.root/'downloader_pinedra_gpu.ini'
        for content in (b'',b'[pinedra_gpu]\n',b'[unrelated]\nfilter = keep\n'):
            target.write_bytes(content);self.run_helper(False);self.assertEqual(target.read_bytes(),content)

    def test_interrupted_write_is_reported_and_retry_does_not_overwrite_partial_file(self):
        script=str(ROOT/'dist/pinedra-gpu/setup.sh').replace('\\','/')
        env=dict(os.environ,DOWNLOADERPLUS_NAOMI_FAT=self.harness.shellroot)
        code='printf() { builtin printf "[pinedra_gpu]\\n"; return 1; }; export -f printf; bash "$1"'
        result=subprocess.run([BASH,'-c',code,'bash',script],env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
        self.assertNotEqual(result.returncode,0,result.stdout)
        target=self.root/'downloader_pinedra_gpu.ini';partial=target.read_bytes();self.assertEqual(partial,b'[pinedra_gpu]\n')
        self.run_helper(False);self.assertEqual(target.read_bytes(),partial)

    def test_custom_configuration_paths_require_review_without_writes(self):
        env=dict(os.environ,DOWNLOADERPLUS_NAOMI_FAT=self.harness.shellroot,EXTRA_DROP_IN_DATABASE_FILES='/custom/gpu.ini')
        script=str(ROOT/'dist/pinedra-gpu/setup.sh').replace('\\','/')
        result=subprocess.run([BASH,script],env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
        self.assertNotEqual(result.returncode,0,result.stdout)
        self.assertFalse((self.root/'downloader_pinedra_gpu.ini').exists())

    def test_root_configuration_remains_user_owned_in_complete_and_individual(self):
        source,_=verify_one('pinedra-gpu',verbose=False);complete,_=verify_one('arcade-systems-complete',verbose=False)
        self.assertEqual(source['files']['Scripts/downloaderplus_pinedra_setup.sh'],complete['files']['Scripts/downloaderplus_pinedra_setup.sh'])
        self.assertNotIn('downloader_pinedra_gpu.ini',source['files']);self.assertNotIn('downloader_pinedra_gpu.ini',complete['files'])
        bad={**source,'files':{**source['files'],'downloader_pinedra_gpu.ini':next(iter(source['files'].values()))}}
        config,policy=load_module('pinedra-gpu')
        with self.assertRaises(ValidationError):policy.validate_schema(bad,config)


if __name__=='__main__':unittest.main()
