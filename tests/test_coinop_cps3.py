"""Coin-Op CPS3 authority, three navigation views and safe tracked-file retirement."""
import copy
import json
import unittest
import xml.etree.ElementTree as ET
from unittest.mock import patch
from tools.build import build
from approved_stg_curation import assert_approved_stg_change
from approved_asset_activation import assert_approved_asset_change
from tools.common.database import ValidationError, digest, unpack, package
from tools.common.engine import ROOT, effective_url, load_module, transform, validate_module_collisions, validate_output
from tools.common.coinop_families import URL, family_database, require_approved_inventory
from tools.common.archives import expanded_inventory
from tools.common.filters import filter_counts, installable, parse_filter
from tools.common.stg_sources import mra_bytes, validate_metadata
from tools.verify_dist import verify_one

FIXTURE=ROOT/'tests/fixtures/coinop-cps3-2026-12-13'
DEST='_Arcade/_Arcade Systems/_CAPCOM CPS3'

def meanings(database,record):
    return {k for k,v in database['tag_dictionary'].items() if v in record.get('tags',[])}

class CoinOpCPS3Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source=unpack((FIXTURE/'coinop-db.json.zip').read_bytes())
        cls.refs=json.loads((FIXTURE/'references.json').read_bytes())
        cls.provenance=json.loads((FIXTURE/'provenance.json').read_bytes())
        cls.evidence=unpack((FIXTURE/'mra-evidence.json.zip').read_bytes())
        cls.config,_=load_module('capcom-cps3')
        cls.cps=verify_one('capcom-cps3',verbose=False)[0]
        cls.collection=verify_one('coinop-collection',verbose=False)[0]
        cls.complete,cls.manifest=verify_one('arcade-systems-complete',verbose=False)

    def test_pinned_source_original_mra_bytes_and_core_proofs(self):
        p=self.provenance
        self.assertEqual(p['db_branch_revision'],'951f27a2e5dc1970cdd9a81261727dcebbd60f2c')
        self.assertEqual(digest((FIXTURE/'coinop-db.json.zip').read_bytes()),p['database_zip_sha256'])
        self.assertEqual(len(p['cps3_mra_paths']),84)
        self.assertEqual(len(self.evidence),789)
        for path in p['cps3_mra_paths']:
            e=self.evidence[path];validate_metadata(e,path,self.source['files'][path])
            self.assertEqual(e['rbf'],self.refs[path])
            tree=ET.fromstring(mra_bytes(e))
            self.assertEqual(tree.findtext('platform'),'Capcom CP System III Hardware')
            self.assertEqual(tree.find("rom[@index='37']").get('zip'),'coinopkey.zip')
            self.assertIn(e['rbf'],self.config['core_policy']['identities'])
            core='_Arcade/cores/'+e['rbf']+'_20261213.rbf'
            self.assertIn(core,self.cps['files'])
        self.assertEqual(len(p['verified_payloads']),7)
        for proof in p['verified_payloads']:
            r=self.source['files'][proof['path']]
            self.assertEqual((r['hash'],r['size']),(proof['hash'],proof['size']))
            self.assertEqual(proof['url'],effective_url(self.source,proof['path'],r))
            self.assertEqual(len(proof['sha256']),64)

    def test_all_three_views_preserve_source_payloads_and_hierarchy(self):
        expected=set()
        for path in self.provenance['cps3_mra_paths']:
            system=DEST+path[len('_Arcade'):]
            collection='_Arcade/_Coin-Op Collection'+path[len('_Arcade'):]
            expected.add(system)
            for database,target in [(self.source,path),(self.cps,system),(self.collection,collection),(self.complete,system)]:
                r=database['files'][target];original=self.source['files'][path]
                self.assertEqual((r['hash'],r['size']),(original['hash'],original['size']))
                self.assertEqual(meanings(database,r),meanings(self.source,original))
                self.assertEqual(effective_url(database,target,r),effective_url(self.source,path,original))
        self.assertEqual({p for p in self.cps['files'] if p.endswith('.mra')},expected)
        self.assertEqual(sum('/_alternatives/' in p for p in expected),78)
        self.assertEqual(len({p.rsplit('/',1)[0] for p in expected if '/_alternatives/' in p}),6)
        self.assertFalse(any('/cores/' in p and not p.startswith('_Arcade/cores/') for p in self.cps['files']))

    def test_source_filters_entitlements_and_shared_core_ownership(self):
        self.assertEqual(self.cps['default_options'],self.source['default_options'])
        counts=filter_counts(self.cps)
        self.assertEqual((counts['selected_primary_mras'],counts['selected_alternative_mras'],counts['default_installable_primary_mras']),(6,78,0))
        enabled=parse_filter('!coinop-collection-alpha',self.cps['tag_dictionary'])
        self.assertTrue(all(installable(r,enabled) for r in self.cps['files'].values()))
        self.assertEqual(self.complete['default_options'],{'filter':'[MiSTer]'})
        self.assertFalse(any('coinopkey' in p or p.endswith(('.key','.cfg','.ini')) for p in self.cps['files']))
        validate_module_collisions([self.source,self.collection,self.cps,self.complete])
        for p,r in self.cps['files'].items():
            if p.endswith('.rbf'):
                self.assertEqual(r,dict(self.source['files'][p],url=effective_url(self.source,p,self.source['files'][p])))
        bad=copy.deepcopy(self.config);bad['preserve_source_filter']=False
        with patch('tools.common.engine.parse_json',return_value=bad),self.assertRaises(ValidationError):load_module('capcom-cps3')

    def test_complete_delta_stable_identity_and_all_other_contributors(self):
        old=unpack((FIXTURE/'previous-arcade-systems-complete.json.zip').read_bytes())
        old_cps=unpack((FIXTURE/'previous-capcom-cps3.json.zip').read_bytes())
        old_manifest=json.loads((FIXTURE/'previous-complete-manifest.json').read_bytes())
        scoped=unpack((FIXTURE/'cps3-only-complete.json.zip').read_bytes())
        scoped_manifest=json.loads((FIXTURE/'cps3-only-complete-manifest.json').read_bytes())
        self.assertEqual(self.cps['db_id'],old_cps['db_id'])
        self.assertEqual(self.manifest['source_databases']['capcom-cps3'],self.cps)
        for name,d in old_manifest['source_databases'].items():
            if name!='capcom-cps3':self.assertEqual(scoped_manifest['source_databases'][name],d,name)
        a,b=expanded_inventory(old)['files'],expanded_inventory(scoped)['files']
        self.assertEqual(set(a)-set(b),set(old_cps['files'])-set(self.cps['files']))
        self.assertEqual(set(b)-set(a),set(self.cps['files'])-set(old_cps['files']))
        for p in a.keys()&b.keys():
            self.assertEqual({k:v for k,v in a[p].items() if k!='tags'},{k:v for k,v in b[p].items() if k!='tags'})
            self.assertEqual(meanings(old,a[p]),meanings(scoped,b[p]))
        counts=filter_counts(scoped)
        self.assertEqual((counts['selected_primary_mras'],counts['selected_alternative_mras'],sum(p.endswith('.rbf') for p in b),len(b)),(704,1392,191,2349))
        self.assertNotIn('_Arcade/cores/jtcps3.rbf',self.complete['files'])

    def test_collection_exact_transform_and_external_extension_metadata(self):
        config,policy=load_module('coinop-collection')
        self.assertEqual(transform(self.source,config,policy),self.collection)
        report=validate_output(self.source,self.collection,config,policy)
        for k in ['hashes_changed','sizes_changed','tags_changed','tangles_changed','effective_source_urls_changed','unexpected_metadata_differences','non_arcade_destinations_changed']:
            self.assertEqual(report[k],0)
        helper='games/mame/sfiii3_hc.zip'
        self.assertEqual(self.collection['files'][helper],self.source['files'][helper])
        self.assertEqual(self.collection['files'][helper]['path'],'pext')
        self.assertNotIn(helper,self.cps['files'])
        self.assertNotIn(helper,self.complete['files'])
        for kind in ['unsupported-storage','unrelated-file']:
            broken=copy.deepcopy(self.source)
            if kind=='unsupported-storage':broken['files'][helper]['path']='fat'
            else:next(r for p,r in broken['files'].items() if p.endswith('.mra'))['path']='pext'
            with self.assertRaises(ValidationError):transform(broken,config,policy)

    def test_wrong_core_missing_tags_and_unrelated_records_fail_closed(self):
        generated,_,report=family_database(self.config,self.source,self.refs)
        self.assertEqual(generated,self.cps)
        self.assertFalse(require_approved_inventory(self.source,self.refs)['issues'])
        for kind in ['core','classification','cross-family','reference']:
            broken=copy.deepcopy(self.source);refs=dict(self.refs)
            path=self.provenance['cps3_mra_paths'][0]
            if kind=='core':broken['files'].pop('_Arcade/cores/'+refs[path]+'_20261213.rbf')
            elif kind=='classification':broken['tag_dictionary'].pop('arcadejojobamister')
            elif kind=='cross-family':broken['files'][path]['tags'].append(broken['tag_dictionary']['arcadedinomister'])
            else:refs[path]='jtcps3'
            with self.subTest(kind=kind),self.assertRaises(ValidationError):family_database(self.config,broken,refs)

    def test_repeat_generation_and_protected_distribution_files(self):
        proof=self.provenance
        cache={URL:(FIXTURE/'coinop-db.json.zip').read_bytes(),('coinop-normalized',URL):(self.source,self.refs)}
        for r in proof['verified_payloads']:cache[('verified-core',r['url'],r['hash'],r['size'])]=True
        for _ in range(2):
            for n in ['coinop-collection','capcom-cps3','arcade-systems-complete']:
                self.assertFalse(build(n,source_cache=cache)['changed'])
        protected=json.loads((FIXTURE/'protected-files.json').read_bytes())
        for path,sha in protected.items():
            if not assert_approved_asset_change(self,path,sha) and not assert_approved_stg_change(self,path,sha):
                self.assertEqual(digest((ROOT/path).read_bytes()),sha,path)

    def test_original_downloader_retires_only_obsolete_owned_records(self):
        from test_cps1_migration import DownloaderCleanupTests
        runner=DownloaderCleanupTests()
        old=unpack((FIXTURE/'previous-capcom-cps3.json.zip').read_bytes())
        obsolete=set(old['files'])-set(self.cps['files'])
        self.assertEqual(len(obsolete),18)
        for path in sorted(obsolete):
            core=path.endswith('.rbf')
            self.assertFalse(runner.run_cleanup(relative=path,core=core)[0])
            self.assertTrue(runner.run_cleanup(relative=path,core=core,shared=True)[0])
        first=next(p for p in obsolete if p.endswith('.mra'))
        self.assertTrue(runner.run_cleanup(relative=first,allow_delete='none')[0])
        self.assertTrue(runner.run_cleanup(relative=first,allow_delete='old_rbf')[0])
        self.assertTrue(runner.run_cleanup(relative=first,failed=True,current_owner='coinop')[0])
