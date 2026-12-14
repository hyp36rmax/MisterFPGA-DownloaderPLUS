"""Verified CPS2 source migration without authority, access or inventory shortcuts."""
import copy
import hashlib
import json
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import quote
from unittest.mock import patch

from tools.build import build
from tools.common.arcade_systems import registry
from tools.common.coinop_families import URL, family_database, require_approved_inventory
from tools.common.database import ValidationError, digest, package, unpack
from tools.common.engine import ROOT, effective_url, load_module, transform, validate_module_collisions
from tools.common.filters import filter_counts, installable, parse_filter
from tools.common.stg_sources import approvals, metadata, mra_bytes, validate_metadata
from tools.common.archives import expanded_inventory
from tools.verify_dist import verify_one

FIXTURE = ROOT/'tests/fixtures/coinop-cps2-2026-12-04'


def referenced_crcs(proof):
    tree = ET.fromstring(mra_bytes(proof))
    return sorted({part.get('crc').lower() for part in tree.findall("rom[@index='0']//part")
                   if part.get('crc') and not part.get('name','').endswith('.key')})


class CoinOpCPS2MigrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw=(FIXTURE/'coinop-db.json.zip').read_bytes()
        cls.source=unpack(cls.raw)
        cls.refs=json.loads((FIXTURE/'references.json').read_bytes())
        cls.provenance=json.loads((FIXTURE/'provenance.json').read_bytes())
        cls.evidence=unpack((FIXTURE/'coinop-mra-evidence.json.zip').read_bytes())
        cls.jt=unpack((FIXTURE/'jtcores-mra-evidence.json.zip').read_bytes())
        cls.comparison=json.loads((FIXTURE/'coverage-comparison.json').read_bytes())
        cls.proofs=json.loads((FIXTURE/'verified-payloads.json').read_bytes())
        cls.config,_=load_module('capcom-cps2')
        cls.cps=verify_one('capcom-cps2',verbose=False)[0]
        cls.complete=unpack((ROOT/'tests/fixtures/pgm2-ezio-2026-12-06/previous-arcade-systems-complete.json.zip').read_bytes())
        cls.standalone=unpack((ROOT/'tests/fixtures/coinop-cps3-2026-12-13/previous-coinop-collection.json.zip').read_bytes())
        cls.selected={p:cls.evidence[p] for p in cls.provenance['cps2_mra_paths']}

    def test_verified_source_revision_payload_proofs_and_identity(self):
        p=self.provenance
        self.assertEqual(p['db_branch_revision'],'9d342c88a867fe39d0c8a3984e97ca2292a9b3d0')
        self.assertEqual(p['release_revision'],'bcfa1f50aaeb8daff64f94e572a1748bb285d795')
        self.assertEqual(digest(self.raw),p['database_zip_sha256'])
        self.assertEqual(self.source['base_files_url'],'https://raw.githubusercontent.com/Coin-OpCollection/Distribution-MiSTerFPGA/'+p['release_revision']+'/')
        for name,sha in p['previous_files_sha256'].items():self.assertEqual(digest((FIXTURE/name).read_bytes()),sha)
        self.assertEqual(self.config['derived_db_id'],'hyp36rmax/MisterFPGA-DownloaderPLUS/capcom-cps2')
        self.assertEqual(self.cps['db_id'],self.config['derived_db_id'])
        self.assertEqual(registry()['modules']['capcom-cps2']['authority'],'Coin-OpCollection/Distribution-MiSTerFPGA')
        current=[r for r in self.proofs if r['kind']=='coinop']
        self.assertEqual({r['path'] for r in current},set(self.source['files']))
        for r in current:
            record=self.source['files'][r['path']]
            self.assertEqual((r['hash'],r['size']),(record['hash'],record['size']))
            self.assertEqual(r['url'],effective_url(self.source,r['path'],record))
            self.assertEqual(len(r['sha256']),64)
        self.assertEqual(len(self.evidence),705)
        for path,proof in self.evidence.items():
            validate_metadata(proof,path,self.source['files'][path])
            self.assertEqual(self.refs[path],proof['rbf'])

    def test_exact_hardware_classification_all_primaries_alternatives_and_cores(self):
        generated,_,report=family_database(self.config,self.source,self.refs)
        self.assertEqual(generated,self.cps)
        self.assertEqual((report['primary_mras'],report['alternative_mras'],report['current_cores'],len(generated['files'])),(40,227,41,308))
        self.assertEqual({p for p,e in self.evidence.items() if ET.fromstring(mra_bytes(e)).findtext('platform')=='Capcom CP System II Hardware'},set(self.selected))
        self.assertEqual({e['rbf'] for e in self.selected.values()},set(self.config['core_policy']['identities']))
        root='_Arcade/_Arcade Systems/_CAPCOM CPS2'
        expected=set()
        for path,e in self.selected.items():
            tree=ET.fromstring(mra_bytes(e))
            self.assertEqual(tree.findtext('platform'),'Capcom CP System II Hardware')
            target=root+path[len('_Arcade'):];expected.add(target)
            self.assertEqual(self.cps['files'][target],dict(self.source['files'][path],url=effective_url(self.source,path,self.source['files'][path])))
            core='_Arcade/cores/'+e['rbf']+'_20261204.rbf'
            self.assertIn(core,self.cps['files'])
        self.assertEqual({p for p in self.cps['files'] if p.endswith('.mra')},expected)
        self.assertEqual(sum('/_alternatives/' in p for p in expected),227)
        for path,r in self.cps['files'].items():
            if path.endswith('.rbf'):
                self.assertTrue(path.startswith('_Arcade/cores/'))
                self.assertEqual(r,dict(self.source['files'][path],url=effective_url(self.source,path,self.source['files'][path])))
        self.assertFalse(any('jtcps2' in p or '/_CAPCOM CPS2/cores/' in p for p in self.cps['files']))

    def test_exact_jtcores_variant_comparison_is_replayable_from_original_xml(self):
        rows=self.comparison['records'];by={e['setname']:(p,e) for p,e in self.selected.items()}
        self.assertEqual(len(rows),320)
        self.assertEqual({r['jt_path'] for r in rows},set(self.jt))
        self.assertEqual(sum(r['primary'] for r in rows),40)
        self.assertEqual(sum(r['classification']=='Equivalent Coin-Op version available' for r in rows),265)
        missing=[r for r in rows if r['classification']=='JTCORES-only content']
        self.assertEqual(len(missing),55)
        self.assertEqual(sum('bootleg' in r['name'] for r in missing),45)
        self.assertEqual(sum('Tournament Battle variant'==r['note'] for r in missing),7)
        self.assertEqual(sum('Publicity build'==r['note'] for r in missing),2)
        self.assertEqual(sum('Single-PCB variant'==r['note'] for r in missing),1)
        for r in rows:
            proof=self.jt[r['jt_path']];tree=ET.fromstring(mra_bytes(proof))
            self.assertEqual(r['name'],tree.findtext('name'))
            self.assertEqual(r['setname'],proof['setname'])
            self.assertEqual(r['jt_referenced_crcs'],referenced_crcs(proof))
            if r['coinop_path']:
                other=self.selected[r['coinop_path']]
                self.assertEqual(r['coinop_referenced_crcs'],referenced_crcs(other))
                self.assertTrue(set(referenced_crcs(other))<=set(referenced_crcs(proof)))
                self.assertEqual(other['setname'],'progearu' if proof['setname']=='progear' else proof['setname'])
            else:self.assertNotIn(proof['setname'],by)
        self.assertEqual({r['setname'] for r in self.comparison['coinop_only_versions']},{'dstlkb','progear'})
        self.assertTrue(all(r['coinop_path'] for r in rows if r['primary']))
        # The retained independent JTCORES adapter still selects the historical inventory.
        from tools.common.selection import DatabasePolicy, select_database
        old_config=json.loads((ROOT/'data/stg-legacy-cps-sources.json').read_bytes())['capcom-cps2']['config']
        old_source=json.loads((ROOT/'tests/fixtures/managed-core-dependencies-2026-11-24/before.json').read_bytes())
        self.assertIn('capcom-cps2',old_source)
        fixture=unpack((ROOT/'tests/fixtures/jtcores-2026-09-30.db.json.zip').read_bytes(),'jtbindb.json')
        self.assertTrue(select_database(fixture,old_config,DatabasePolicy(old_config))['files'])

    def test_original_access_filters_and_authorization_xml_remain_intact(self):
        for database in (self.cps,self.standalone):
            self.assertEqual(database['default_options'],self.source['default_options'])
            self.assertEqual(database['tag_dictionary'],self.source['tag_dictionary'])
        counts=filter_counts(self.cps)
        self.assertEqual((counts['default_installable_primary_mras'],counts['default_installable_alternative_mras'],counts['filtered_selected_files']),(0,0,308))
        self.assertEqual(self.complete['default_options'],{'filter':'[MiSTer]'})
        complete_filter=parse_filter('[MiSTer]',self.complete['tag_dictionary'])
        for path,e in self.selected.items():
            tree=ET.fromstring(mra_bytes(e));key=tree.find("rom[@index='37']")
            self.assertEqual(key.get('zip'),'coinopkey.zip');self.assertEqual(key.find('part').get('name'),'coinop.key')
            target='_Arcade/_Arcade Systems/_CAPCOM CPS2'+path[len('_Arcade'):]
            record=self.cps['files'][target]
            self.assertFalse(installable(record,parse_filter(self.cps['default_options']['filter'],self.cps['tag_dictionary'])))
            self.assertTrue(installable(record,parse_filter('!coinop-collection-alpha',self.cps['tag_dictionary'])))
            self.assertTrue(installable(self.complete['files'][target],complete_filter))
        self.assertFalse(any('coinopkey' in p for p in self.cps['files']))
        bad=copy.deepcopy(self.config);bad['preserve_source_filter']=False
        with patch('tools.common.engine.parse_json',return_value=bad),self.assertRaises(ValidationError):load_module('capcom-cps2')
        from test_coinop_collection_refresh import upstream_function
        merge=upstream_function('db_utils.py.source','build_db_config')
        from types import SimpleNamespace
        db=SimpleNamespace(default_options=SimpleNamespace(filter=self.source['default_options']['filter'].lower()))
        self.assertEqual(merge({'filter':'!coinop-collection-beta','user_defined_options':['filter']},db,{'options':SimpleNamespace(filter='!coinop-collection-alpha')})['filter'],'!coinop-collection-alpha')

    def test_standalone_exact_delta_current_source_and_shared_core_coexistence(self):
        old=unpack((FIXTURE/'previous-coinop-collection.json.zip').read_bytes())
        config,policy=load_module('coinop-collection')
        self.assertEqual(transform(self.source,config,policy),self.standalone)
        self.assertEqual((len(old['files']),len(self.standalone['files'])),(526,834))
        self.assertFalse(old['files'].keys()-self.standalone['files'].keys())
        self.assertEqual(len(self.standalone['files'].keys()-old['files'].keys()),308)
        for path,r in old['files'].items():self.assertEqual((r['hash'],r['size']),(self.standalone['files'][path]['hash'],self.standalone['files'][path]['size']))
        counts=filter_counts(self.standalone)
        self.assertEqual((counts['selected_primary_mras'],counts['selected_alternative_mras'],sum(p.endswith('.rbf') for p in self.standalone['files'])),(154,551,129))
        self.assertEqual((counts['default_installable_primary_mras'],counts['default_installable_alternative_mras']),(76,188))
        self.assertFalse(any('_Coin-Op Collection/_CAPCOM CPS2' in p or '_Coin-Op Collection/cores' in p for p in self.standalone['files']))
        databases=[self.cps,self.complete,self.standalone,self.source]
        databases += [verify_one(n,verbose=False)[0] for n in ('capcom-cps1','capcom-cps15')]
        validate_module_collisions(databases)
        previous_proofs={r['path']:r for r in json.loads((ROOT/'tests/fixtures/coinop-collection-refresh-2026-12-02/payload-verification.json').read_bytes()) if r['kind']=='current'}
        for r in self.proofs:
            if r['kind']=='coinop' and r['path'].endswith('.rbf') and r['path'] in previous_proofs:
                self.assertEqual(r['sha256'],previous_proofs[r['path']]['sha256'])
                self.assertNotEqual(r['url'],previous_proofs[r['path']]['url'])

    def test_complete_exact_integration_and_unrelated_contributor_semantics(self):
        manifest=json.loads((ROOT/'dist/arcade-systems-complete/manifest.json').read_bytes())
        self.assertEqual(manifest['source_databases']['capcom-cps2'],self.cps)
        counts=filter_counts(self.complete)
        files=expanded_inventory(self.complete)['files']
        self.assertEqual((counts['selected_primary_mras'],counts['selected_alternative_mras'],sum(p.endswith('.rbf') for p in files),len(files)),(699,1318,185,2257))
        old=unpack((FIXTURE/'previous-arcade-systems-complete.json.zip').read_bytes())
        old_cps=unpack((FIXTURE/'previous-capcom-cps2.json.zip').read_bytes())
        before={p:r for p,r in old['files'].items() if p not in old_cps['files']}
        after={p:r for p,r in self.complete['files'].items() if p not in self.cps['files']}
        self.assertEqual(set(before),set(after))
        def semantic(d,r):return {k for k,v in d['tag_dictionary'].items() if v in r.get('tags',[])}
        for path,r in before.items():
            self.assertEqual({k:v for k,v in r.items() if k!='tags'},{k:v for k,v in after[path].items() if k!='tags'})
            self.assertEqual(semantic(old,r),semantic(self.complete,after[path]))
        for path,r in self.cps['files'].items():
            current=self.complete['files'][path]
            self.assertEqual({k:v for k,v in r.items() if k!='tags'},{k:v for k,v in current.items() if k!='tags'})
            self.assertEqual(semantic(self.cps,r),semantic(self.complete,current))

    def test_stg_approvals_canonical_master_and_original_orientations_remain_protected(self):
        manifest=json.loads((ROOT/'dist/arcade-stg-complete/manifest.json').read_bytes())
        self.assertEqual(approvals(),{k:v['approval'] for k,v in manifest['source_inventories'].items()})
        matches={r['canonical_title']:r for r in manifest['match_manifest']['matches']}
        expected={'19XX: The War Against Destiny':'TATE','Great Mahou Daisakusen':'TATE','Mars Matrix':'YOKO','Progear':'YOKO'}
        for title,orientation in expected.items():
            self.assertEqual(matches[title]['orientation'],orientation)
            self.assertEqual(matches[title]['authority'],'jtcores')
            self.assertEqual(matches[title]['match_state'],'MATCHED')
        self.assertNotIn('1944: The Loop Master',matches)
        self.assertNotIn('Giga Wing',matches)
        rotations={'19xx_mister':'Vertical (CCW)','1944_mister':'Horizontal','gigawing_mister':'Horizontal','mmatrix_mister':'Horizontal','progear_mister':'Horizontal','dimahoo_mister':'Vertical (CCW)'}
        for identity,rotation in rotations.items():
            for e in self.selected.values():
                if e['rbf']==identity:self.assertEqual(ET.fromstring(mra_bytes(e)).findtext('rotation'),rotation)
        # Default eligibility cannot silently grant a new collection source takeover.
        parsed=parse_filter(self.source['default_options']['filter'],self.source['tag_dictionary'])
        self.assertTrue(all(not installable(self.source['files'][p],parsed) for p in self.selected))

    def test_retirement_uses_original_downloader_and_protects_independent_owners(self):
        from test_cps1_migration import DownloaderCleanupTests
        helper=DownloaderCleanupTests();old=unpack((FIXTURE/'previous-capcom-cps2.json.zip').read_bytes())
        removed=old['files'].keys()-self.cps['files'].keys()
        self.assertEqual(len(removed),321)
        for path in removed:self.assertFalse(helper.run_cleanup(relative=path)[0])
        sample=[next(iter(removed)),'_Arcade/cores/jtcps2.rbf',self.comparison['records'][-1]['jt_path']]
        for path in sample:
            self.assertTrue(helper.run_cleanup(relative=path,other_owner='jtcores')[0])
            self.assertTrue(helper.run_cleanup(relative=path,allow_delete='none')[0])
        self.assertFalse(helper.run_cleanup(relative='_Arcade/cores/jtcps2.rbf',allow_delete='old_rbf')[0])
        helper.test_nonempty_folder_is_never_removed(relative='_Arcade/_Arcade Systems/_CAPCOM CPS2/_alternatives')

    def test_source_loss_classification_conflicts_and_schema_fail_closed(self):
        path=next(iter(self.selected));core=next(p for p in self.cps['files'] if p.endswith('.rbf'))
        for kind in ('tag','core','cross-family','reference'):
            broken=copy.deepcopy(self.source);refs=dict(self.refs)
            if kind=='tag':broken['tag_dictionary'].pop('arcade'+self.refs[path].replace('_',''))
            elif kind=='core':broken['files'].pop(core)
            elif kind=='cross-family':broken['files'][path]['tags'].append(broken['tag_dictionary']['arcadedinomister'])
            else:refs[path]='jtcps2'
            with self.subTest(kind=kind),self.assertRaises(ValidationError):family_database(self.config,broken,refs)
        config,policy=load_module('coinop-collection');broken=copy.deepcopy(self.source);broken['unsupported_schema']=True
        with self.assertRaises(ValidationError):transform(broken,config,policy)
        self.assertFalse(require_approved_inventory(self.source,self.refs)['issues'])

    def test_three_repeat_builds_preserve_all_unrelated_artifacts(self):
        before={p:digest(p.read_bytes()) for p in (ROOT/'dist').rglob('*') if p.is_file()}
        cache={URL:self.raw,('coinop-normalized',URL):(self.source,self.refs)}
        for r in self.proofs:
            if r['kind']=='coinop' and r['path'].endswith('.rbf'):cache[('verified-core',r['url'],r['hash'],r['size'])]=True
        for name in ('capcom-cps2','coinop-collection','arcade-systems-complete'):
            with tempfile.TemporaryDirectory() as tmp:
                self.assertTrue(build(name,output_root=tmp,source_cache=cache)['changed'])
                baseline={p.name:p.read_bytes() for p in Path(tmp).iterdir() if p.is_file()}
                expected=(ROOT/'tests/fixtures/coinop-cps3-2026-12-13/previous-coinop-collection.json.zip'
                          if name=='coinop-collection' else ROOT/'dist'/name/(name+'.json.zip'))
                self.assertEqual(baseline[name+'.json.zip'],expected.read_bytes())
                self.assertFalse(build(name,output_root=tmp,source_cache=cache)['changed'])
                self.assertEqual(baseline,{p.name:p.read_bytes() for p in Path(tmp).iterdir() if p.is_file()})
        self.assertEqual(before,{p:digest(p.read_bytes()) for p in before})
