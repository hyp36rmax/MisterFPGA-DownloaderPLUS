"""Verified December CP System inventory, access policy and normal tracked retirement."""
import copy
import hashlib
import json
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import quote
from unittest.mock import patch

from tools.common.database import ValidationError,canonical_json,digest,package,unpack
from tools.common.engine import ROOT,load_module,validate_module_collisions
from tools.common.coinop_families import family_database,build_family,URL
from tools.common.filters import parse_filter,installable
from tools.common.stg_sources import mra_bytes,metadata,approvals
from tools.verify_dist import verify_one

FIXTURE=ROOT/'tests/fixtures/coinop-cps15-2026-12-02'
IDENTITIES={'dino_mister','mbombrd_mister','slammast_mister','punisher_mister','wof_mister'}


class CoinOpCPSDashTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source=unpack((FIXTURE/'coinop-db.json.zip').read_bytes())
        cls.refs=json.loads((FIXTURE/'references.json').read_bytes())
        cls.evidence=unpack((FIXTURE/'mra-evidence.json.zip').read_bytes())
        cls.provenance=json.loads((FIXTURE/'provenance.json').read_bytes())

    def test_pinned_source_revision_and_payload_evidence(self):
        self.assertEqual(self.provenance['db_branch_revision'],'c6f7befde98ef18ce3b6a465b42c793260830964')
        self.assertEqual(self.provenance['release_revision'],'e10bc9a87b818bcc36424287827dd79f3c008808')
        self.assertEqual(digest((FIXTURE/'coinop-db.json.zip').read_bytes()),self.provenance['database_zip_sha256'])
        self.assertEqual(self.source['base_files_url'],'https://raw.githubusercontent.com/Coin-OpCollection/Distribution-MiSTerFPGA/'+self.provenance['release_revision']+'/')
        from tools.audit_coinop_coverage import published_coverage
        report=published_coverage()
        self.assertFalse(report['issues'])
        seen=[n for r in report['snapshots'] for n in r['published_modules']]
        self.assertEqual(sorted(seen),report['published_modules'])
        self.assertEqual(len(seen),len(set(seen)))
        self.assertTrue({'capcom-cps1','capcom-cps15'}<=set(seen))
        self.assertEqual(len(self.evidence),156)
        for path,proof in self.evidence.items():
            self.assertEqual(metadata(mra_bytes(proof),path,self.source['files'][path]),proof)
            self.assertEqual(self.refs[path],proof['rbf'])

    def test_exact_inventory_hardware_roots_and_original_metadata(self):
        for name,expected in [('capcom-cps1',(27,111,27)),('capcom-cps15',(5,13,5))]:
            config,_=load_module(name);generated,_,report=family_database(config,self.source,self.refs)
            self.assertEqual((report['primary_mras'],report['alternative_mras'],report['current_cores']),expected)
            self.assertEqual(generated,verify_one(name,verbose=False)[0])
            ids=set(config['core_policy']['identities']);target='_Arcade/_Arcade Systems/_'+config['display_name']
            wanted={p:r for p,r in self.source['files'].items() if p.endswith('.mra') and self.refs[p] in ids}
            self.assertEqual({p for p in generated['files'] if p.endswith('.mra')},{target+p[len('_Arcade'):] for p in wanted})
            for p,r in wanted.items():
                self.assertEqual(generated['files'][target+p[len('_Arcade'):]],dict(r,url=r.get('url',self.source['base_files_url']+quote(p))))
                tree=ET.fromstring(mra_bytes(self.evidence[p]))
                self.assertEqual(tree.findtext('platform'),'Capcom CP System Hardware')
                key=tree.find("rom[@index='37']")
                self.assertEqual(key.get('zip'),'coinopkey.zip');self.assertEqual(key.find('part').get('name'),'coinop.key')
            self.assertEqual(generated['tag_dictionary'],self.source['tag_dictionary'])
            self.assertFalse(any('jotego' in r.get('url','') for r in generated['files'].values()))
            self.assertFalse(any('coinopkey' in p for p in generated['files']))

    def test_every_mra_matches_exact_original_current_core(self):
        self.assertEqual(len(self.provenance['verified_cores']),32)
        for name in ('capcom-cps1','capcom-cps15'):
            generated,_=verify_one(name,verbose=False)
            cores={p:r for p,r in generated['files'].items() if p.endswith('.rbf')}
            for path,proof in self.evidence.items():
                if self.refs[path] not in load_module(name)[0]['core_policy']['identities']:continue
                core='_Arcade/cores/'+proof['rbf']+'_20261202.rbf'
                self.assertIn(core,cores)
            for path,record in cores.items():
                proof=self.provenance['verified_cores'][path]
                self.assertEqual(record,{k:v for k,v in proof.items() if k!='sha256'})
                self.assertEqual({k:v for k,v in record.items() if k!='url'},self.source['files'][path])

    def test_source_filter_and_authorization_survive_complete(self):
        complete,_=verify_one('arcade-systems-complete',verbose=False)
        self.assertEqual(complete['default_options'],{'filter':'[MiSTer]'})
        for name in ('capcom-cps1','capcom-cps15'):
            individual,_=verify_one(name,verbose=False)
            self.assertEqual(individual['default_options'],self.source['default_options'])
            default=parse_filter(individual['default_options']['filter'],individual['tag_dictionary'])
            enabled=parse_filter('[MiSTer]',individual['tag_dictionary'])
            for path,record in individual['files'].items():
                self.assertFalse(installable(record,default),path)
                self.assertTrue(installable(record,enabled),path)
                actual=complete['files'][path]
                self.assertEqual({k:v for k,v in record.items() if k!='tags'},{k:v for k,v in actual.items() if k!='tags'})
                terms=lambda db,r:{k for k,v in db['tag_dictionary'].items() if v in r['tags']}
                self.assertEqual(terms(individual,record),terms(complete,actual))
            config,_=load_module(name);bad={**config};bad.pop('preserve_source_filter')
            with patch('tools.common.engine.parse_json',return_value=bad),self.assertRaises(ValidationError):load_module(name)

    def test_cps_changer_is_explicitly_retained_only_in_upstream_jtcores_view(self):
        previous=unpack((FIXTURE/'previous-cps15.json.zip').read_bytes())
        path=next(p for p in previous['files'] if 'CPS Changer' in p)
        payload=(FIXTURE/'cps-changer.mra').read_bytes()
        self.assertEqual(hashlib.md5(payload).hexdigest(),previous['files'][path]['hash'])
        tree=ET.fromstring(payload)
        self.assertEqual((tree.findtext('setname'),tree.findtext('rbf')),('wofch','jtcps15'))
        self.assertFalse(any('CPS Changer' in p for p in self.source['files']))
        for name in ('capcom-cps15','arcade-systems-complete'):
            database,_=verify_one(name,verbose=False)
            self.assertNotIn(path,database['files']);self.assertNotIn('_Arcade/cores/jtcps15.rbf',database['files'])
        legacy=json.loads((ROOT/'data/stg-legacy-cps-sources.json').read_bytes())['capcom-cps15']
        self.assertEqual(legacy['config']['upstream_db_id'],'jtcores')
        source=json.loads((ROOT/'dist/arcade-stg-complete/manifest.json').read_bytes())['source_inventories']
        self.assertEqual(approvals(),{k:v['approval'] for k,v in source.items()})
        # The future collection refresh still uses the retained JTCORES database adapter.
        from tools.common import stg_sources
        approved={'jtcores':approvals()['jtcores']}
        raw=(ROOT/'tests/fixtures/jtcores-2026-09-30.db.json.zip').read_bytes()
        urls=[]
        def fetcher(url):urls.append(url);return raw
        with patch.object(stg_sources,'approvals',return_value=approved),patch.object(stg_sources,'payloads',side_effect=lambda snapshot,fetcher:snapshot),patch.object(stg_sources,'fetch_selected_alternatives'),patch.object(stg_sources,'review_collection_sources'):
            refreshed=stg_sources.current_sources(fetcher=fetcher)
        self.assertEqual(urls,[legacy['config']['upstream_url']])
        self.assertEqual(refreshed['jtcores']['approval'],approved['jtcores'])
        self.assertIn('jtcps15.rbf',refreshed['jtcores']['core_records'])

    def test_retirement_preserves_other_owners_and_user_files(self):
        from test_cps1_migration import DownloaderCleanupTests
        helper=DownloaderCleanupTests()
        previous=unpack((FIXTURE/'previous-cps15.json.zip').read_bytes())
        self.assertEqual(sum(p.endswith('.mra') for p in previous['files']),19)
        for path in previous['files']:
            self.assertFalse(helper.run_cleanup(relative=path)[0])
            self.assertTrue(helper.run_cleanup(relative=path,other_owner='jtcores')[0])
            self.assertTrue(helper.run_cleanup(relative=path,allow_delete='none')[0])
        helper.test_nonempty_folder_is_never_removed(relative='_Arcade/_Arcade Systems/_CAPCOM CPS1.5')
        validate_module_collisions([verify_one(n,verbose=False)[0] for n in ('capcom-cps1','capcom-cps15','arcade-systems-complete')])

    def test_exact_build_repeat_and_unrelated_file_isolation(self):
        paths=[p for directory in ('dist','data') for p in (ROOT/directory).rglob('*') if p.is_file() and not any(p.is_relative_to(ROOT/'dist'/n) for n in ('capcom-cps1','capcom-cps15','arcade-systems-complete'))]
        before={p:digest(p.read_bytes()) for p in paths}
        cache={('coinop-normalized',URL):(self.source,self.refs)}
        for path,r in self.provenance['verified_cores'].items():cache[('verified-core',r['url'],r['hash'],r['size'])]=True
        for name in ('capcom-cps1','capcom-cps15'):
            config,_=load_module(name)
            with tempfile.TemporaryDirectory() as tmp:
                self.assertTrue(build_family(config,output_root=tmp,cache=cache)['changed'])
                self.assertEqual((Path(tmp)/(name+'.json.zip')).read_bytes(),(ROOT/'dist'/name/(name+'.json.zip')).read_bytes())
                self.assertFalse(build_family(config,output_root=tmp,cache=cache)['changed'])
        self.assertEqual(before,{p:digest(p.read_bytes()) for p in paths})

    def test_source_loss_and_core_mismatch_fail_closed(self):
        config,_=load_module('capcom-cps15')
        broken=copy.deepcopy(self.source)
        broken['files']={p:r for p,r in broken['files'].items() if not p.endswith('dino_mister_20261202.rbf')}
        with self.assertRaises(ValidationError):family_database(config,broken,self.refs)
        wrong=dict(self.refs);path=next(p for p in self.evidence if self.refs[p]=='dino_mister');wrong[path]='jtcps15'
        with self.assertRaises(ValidationError):family_database(config,self.source,wrong)
        # An eligible MRA must never require a core excluded by the same source filter.
        broken=copy.deepcopy(self.source)
        excluded=parse_filter(broken['default_options']['filter'],broken['tag_dictionary'])[1]
        broken['files'][path]['tags']=[t for t in broken['files'][path]['tags'] if t not in excluded]
        with self.assertRaisesRegex(ValidationError,'FILTER CONFLICT'):family_database(config,broken,self.refs)


if __name__=='__main__':unittest.main()
