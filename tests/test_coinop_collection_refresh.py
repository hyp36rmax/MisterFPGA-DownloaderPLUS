"""Dedicated December refresh: source parity, access, coexistence and isolation."""
import ast
import copy
import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from urllib.parse import quote

from tools.build import build
from tools.common.database import ValidationError, digest, package, unpack
from tools.common.engine import ROOT, effective_url, load_module, transform, validate_module_collisions, validate_output
from tools.common.filters import filter_counts, installable, parse_filter
from tools.common.selection import core_matches_reference

FIXTURE = ROOT/'tests/fixtures/coinop-collection-refresh-2026-12-02'
SOURCE = ROOT/'tests/fixtures/coinop-cps15-2026-12-02'
IDS = {'dino_mister', 'mbombrd_mister', 'slammast_mister', 'punisher_mister', 'wof_mister'}


def upstream_function(filename, name):
    tree = ast.parse((FIXTURE/filename).read_text(encoding='utf-8'))
    node = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == name)
    module = ast.Module(body=[ast.ImportFrom(module='__future__', names=[ast.alias(name='annotations')], level=0), node], type_ignores=[])
    env = {}
    exec(compile(ast.fix_missing_locations(module), filename, 'exec'), env)
    return env[name]


class CoinOpCollectionRefreshTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = (SOURCE/'coinop-db.json.zip').read_bytes()
        cls.source = unpack(cls.raw)
        cls.previous = unpack((FIXTURE/'previous.json.zip').read_bytes())
        # Preserve the December 2 historical contract independently of later releases.
        cls.current = unpack((ROOT/'tests/fixtures/coinop-cps2-2026-12-04/previous-coinop-collection.json.zip').read_bytes())
        cls.config, cls.policy = load_module('coinop-collection')
        cls.refs = json.loads((SOURCE/'references.json').read_bytes())
        cls.delta = json.loads((FIXTURE/'comparison.json').read_bytes())
        cls.provenance = json.loads((FIXTURE/'provenance.json').read_bytes())
        cls.proofs = json.loads((FIXTURE/'payload-verification.json').read_bytes())

    def test_verified_revision_identity_and_exact_source_transform(self):
        p = self.provenance
        self.assertEqual(p['db_branch_revision'], 'c6f7befde98ef18ce3b6a465b42c793260830964')
        self.assertEqual(p['release_revision'], 'e10bc9a87b818bcc36424287827dd79f3c008808')
        self.assertEqual(digest(self.raw), p['database_zip_sha256'])
        self.assertEqual(digest((FIXTURE/'previous.json.zip').read_bytes()), p['previous_zip_sha256'])
        for name, sha in p['source_files'].items():self.assertEqual(digest((FIXTURE/name).read_bytes()), sha)
        self.assertEqual(self.current, transform(self.source, self.config, self.policy))
        self.assertEqual(self.current['db_id'], 'hyp36rmax/MisterFPGA-DownloaderPLUS/coinop-collection')
        self.assertEqual(self.current['base_files_url'], 'https://raw.githubusercontent.com/Coin-OpCollection/Distribution-MiSTerFPGA/'+p['release_revision']+'/')
        report = validate_output(self.source, self.current, self.config, self.policy)
        for key in ('hashes_changed','sizes_changed','tags_changed','tangles_changed','effective_source_urls_changed','unexpected_metadata_differences'):
            self.assertEqual(report[key], 0)
        for path, record in self.source['files'].items():
            target = self.policy.destination(path, 'files')
            self.assertEqual(effective_url(self.current,target,self.current['files'][target]), effective_url(self.source,path,record))
            self.assertEqual({k:v for k,v in self.current['files'][target].items() if k!='url'}, {k:v for k,v in record.items() if k!='url'})
        for path, record in self.source['folders'].items():self.assertEqual(self.current['folders'][self.policy.destination(path,'folders')], record)

    def test_exact_added_removed_and_retained_payloads(self):
        old, new = self.previous['files'], self.current['files']
        self.assertEqual((len(old),len(new)), (503,526))
        self.assertEqual(sorted(new.keys()-old.keys()), self.delta['added'])
        self.assertEqual(sorted(old.keys()-new.keys()), self.delta['removed'])
        self.assertEqual((len(new.keys()-old.keys()),len(old.keys()-new.keys()),len(old.keys()&new.keys())), (50,27,476))
        for path in old.keys()&new.keys():
            self.assertEqual((old[path]['hash'],old[path]['size']), (new[path]['hash'],new[path]['size']))
            meanings = lambda d,r:{k for k,v in d['tag_dictionary'].items() if v in r['tags']}
            self.assertEqual(meanings(self.previous,old[path]), meanings(self.current,new[path]))
            self.assertEqual(old[path].get('tangle'),new[path].get('tangle'))
        self.assertTrue(all(p.endswith('_20261031.rbf') for p in old.keys()-new.keys()))
        counts = filter_counts(self.current)
        self.assertEqual((counts['selected_primary_mras'],counts['selected_alternative_mras']), (114,324))
        self.assertEqual(sum(p.endswith('.rbf') for p in new),88)
        self.assertFalse(any('_Coin-Op Collection/_CAPCOM CPS1.5' in p or '_Coin-Op Collection/cores' in p for p in new))

    def test_five_new_families_all_alternatives_keys_and_current_cores(self):
        from tools.common.stg_sources import mra_bytes
        import xml.etree.ElementTree as ET
        evidence = unpack((SOURCE/'mra-evidence.json.zip').read_bytes())
        selected = {p:r for p,r in self.source['files'].items() if self.refs.get(p) in IDS}
        self.assertEqual(len(selected),18)
        self.assertEqual(sum('/_alternatives/' not in p for p in selected),5)
        for path, record in selected.items():
            core = '_Arcade/cores/'+self.refs[path]+'_20261202.rbf'
            self.assertIn(core,self.current['files'])
            self.assertTrue(core_matches_reference(core,self.refs[path]))
            tree = ET.fromstring(mra_bytes(evidence[path]))
            key = tree.find("rom[@index='37']")
            self.assertEqual(key.get('zip'),'coinopkey.zip')
            self.assertEqual(key.find('part').get('name'),'coinop.key')
            self.assertIn(self.policy.destination(path,'files'),self.current['files'])
        self.assertFalse(any('coinopkey' in p for p in self.current['files']))

    def test_default_and_explicit_subscription_filter_use_original_downloader(self):
        self.assertEqual(self.current['default_options'],self.source['default_options'])
        self.assertEqual(self.current['default_options']['filter'],'[MiSTer] !coinop-collection-beta !coinop-collection-alpha')
        merge = upstream_function('db_utils.py.source','build_db_config')
        db = SimpleNamespace(default_options=SimpleNamespace(filter=self.current['default_options']['filter'].lower()))
        global_config = {'filter':'!coinop-collection-beta','user_defined_options':['filter']}
        default = merge(global_config,db,{})['filter']
        explicit = merge(global_config,db,{'options':SimpleNamespace(filter='!coinop-collection-alpha')})['filter']
        inherited = merge(global_config,db,{'options':SimpleNamespace(filter='[MiSTer] !coinop-collection-alpha')})['filter']
        self.assertIn('!coinop-collection-beta',inherited)
        self.assertEqual(explicit,'!coinop-collection-alpha')
        for p,r in self.source['files'].items():
            if self.refs.get(p) not in IDS and not any(p.endswith(i+'_20261202.rbf') for i in IDS):continue
            self.assertFalse(installable(r,parse_filter(default,self.current['tag_dictionary'])))
            self.assertTrue(installable(r,parse_filter(explicit,self.current['tag_dictionary'])))
        counts = filter_counts(self.current)
        self.assertEqual((counts['default_installable_primary_mras'],counts['default_installable_alternative_mras']), (76,188))

    def test_independently_pinned_identical_cores_share_without_rewriting_urls(self):
        databases = [self.current]
        for name in ('capcom-cps1','capcom-cps15','arcade-systems-complete'):
            databases.append(unpack((ROOT/'dist'/name/(name+'.json.zip')).read_bytes()))
        validate_module_collisions(databases+[self.source])
        current = {r['path']:r for r in self.proofs if r['kind']=='current'}
        previous = [r for r in self.proofs if r['kind']=='shared-previous']
        self.assertEqual(len(current),526)
        self.assertEqual(len(previous),56)
        for row in self.proofs:
            if row['kind']=='current':
                record = self.source['files'][row['path']]
                self.assertEqual((row['hash'],row['size']), (record['hash'],record['size']))
                self.assertEqual(row['url'], effective_url(self.source,row['path'],record))
            else:
                self.assertEqual(row['sha256'],current[row['path']]['sha256'])
                self.assertNotEqual(row['url'],current[row['path']]['url'])
        # Execute upstream's path-based duplicate suppression with two pinned sources.
        class SharedSet:
            def __init__(self):self.values=set()
            def __enter__(self):return self.values
            def __exit__(self,*args):return False
        owner = SimpleNamespace(_processed_files_set=SharedSet())
        add = upstream_function('reporters.py.source','add_processed_files')
        path = previous[0]['path'];a=SimpleNamespace(rel_path=path);b=SimpleNamespace(rel_path=path)
        self.assertEqual(add(owner,[a]),([a],[]))
        self.assertEqual(add(owner,[b]),([],[path]))

    def test_core_pin_equivalence_rejects_changed_payloads_mutable_or_foreign_urls(self):
        path = next(p for p in self.current['files'] if p.endswith('.rbf'))
        url = effective_url(self.current,path,self.current['files'][path])
        record = dict(self.current['files'][path],url=url)
        db = {'files':{path:record},'folders':{}}
        revision=self.provenance['release_revision']
        valid=copy.deepcopy(db);valid['files'][path]['url']=url.replace(revision,'a'*40)
        validate_module_collisions([db,valid])
        variants=[dict(record,hash='0'*32),dict(record,size=record['size']+1)]
        for replacement in ('main','a'*39,'A'*40):variants.append(dict(record,url=url.replace(revision,replacement)))
        for wrong in (url+'?download=1',url+'#fragment',url.replace('Coin-OpCollection','Other'),url.replace('/cores/','/other/'),url.replace('.rbf','-other.rbf')):
            variants.append(dict(record,url=wrong))
        for changed in variants:
            with self.subTest(record=changed),self.assertRaises(ValidationError):
                validate_module_collisions([db,{'files':{path:changed},'folders':{}}])

    def test_normal_retirement_obeys_other_owners_and_deletion_preferences(self):
        from test_cps1_migration import DownloaderCleanupTests
        helper = DownloaderCleanupTests()
        for path in self.delta['removed']:
            self.assertFalse(helper.run_cleanup(relative=path,allow_delete='old_rbf')[0])
            self.assertTrue(helper.run_cleanup(relative=path,allow_delete='none')[0])
            for owner in ('coinop','capcom-cps1','arcade-systems-complete'):
                self.assertTrue(helper.run_cleanup(relative=path,other_owner=owner)[0])
        helper.test_nonempty_folder_is_never_removed(relative='_Arcade/cores')

    def test_live_build_gate_repeat_schema_rejection_and_artifact_isolation(self):
        url = self.config['upstream_url']
        cache = {url:self.raw,('coinop-normalized',url):(self.source,self.refs)}
        before={p:digest(p.read_bytes()) for p in (ROOT/'dist').rglob('*') if p.is_file()}
        with tempfile.TemporaryDirectory() as tmp:
            self.assertTrue(build('coinop-collection',output_root=tmp,source_cache=cache)['changed'])
            target=Path(tmp)/'coinop-collection.json.zip'
            self.assertEqual(target.read_bytes(),package(self.current))
            self.assertFalse(build('coinop-collection',output_root=tmp,source_cache=cache)['changed'])
            self.assertEqual(transform(self.current,self.config,self.policy),self.current)
            last=target.read_bytes()
            bad=copy.deepcopy(self.source);bad['unsupported_schema_feature']=True
            with self.assertRaises(ValidationError):
                build('coinop-collection',output_root=tmp,source_cache={url:package(bad)})
            self.assertEqual(target.read_bytes(),last)
        self.assertEqual(before,{p:digest(p.read_bytes()) for p in before})
