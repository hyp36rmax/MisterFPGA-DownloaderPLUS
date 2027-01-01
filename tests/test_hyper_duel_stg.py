from approved_asset_activation import assert_approved_asset_change
"""Hyper Duel curation adds exactly one YOKO family without changing other views."""
import copy
from approved_stg_refresh import historical_master,historical_collection,assert_approved_stg_refresh_change
import json
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest.mock import patch

from tools.common.archives import expanded_inventory
from tools.common.database import ValidationError,canonical_json,digest,package,unpack
from tools.common.engine import ROOT,load_module,effective_url
from tools.common.stg_collection import collection_matrix,checked_matrix,build_collection,verify_collection
from tools.common.stg_matrix import load_matrix,matrix_counts
from tools.common.stg_sources import mra_bytes,validate_metadata

FIXTURE=ROOT/'tests/fixtures/hyper-duel-stg'
PRIMARY='_Arcade/Hyper Duel.mra'
ALTERNATIVE='_Arcade/_alternatives/_Hyper Duel/Hyper Duel (Set 2).mra'

def semantic(record,database):
    result=copy.deepcopy(record)
    result['tags']=sorted(k for k,v in database['tag_dictionary'].items() if v in record.get('tags',[]))
    return result

class HyperDuelSTGTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.baseline=json.loads((FIXTURE/'baseline.json').read_bytes())
        cls.evidence=json.loads((FIXTURE/'evidence.json').read_bytes())
        cls.expansion=json.loads((ROOT/'data/stg-master-expansions/hyper-duel-yoko.json').read_bytes())
        cls.matrix=historical_master()
        cls.views={name:historical_collection(name) for name in cls.baseline['collections']}

    def test_approved_yoko_row_preserves_all_225_original_rows(self):
        self.assertEqual(self.expansion['status'],'approved')
        self.assertEqual(digest(canonical_json(self.matrix['rows'][:225])),self.baseline['rows_sha256'])
        self.assertEqual(self.matrix['rows'][225:],self.expansion['rows'])
        row=self.matrix['rows'][225]
        self.assertEqual((row['canonical_title'],row['developer'],row['publisher'],row['year']),
                         ('Hyper Duel','Technosoft','Taito',1993))
        self.assertEqual((row['orientation'],row['type'],row['canonical_parent']),('YOKO',None,None))
        counts=matrix_counts(self.matrix)
        self.assertEqual(tuple(counts[k] for k in ['total_rows','tate_rows','yoko_rows','distinct_designs','distinct_tate_designs']),
                         (226,205,21,225,204))
        self.assertFalse(any(r['canonical_title']=='Ikaruga' for r in self.matrix['rows']))

    def test_verified_live_primary_alternative_and_original_core(self):
        selected=self.evidence['selected_database'];files=expanded_inventory(selected)['files']
        self.assertEqual({p for p in files if p.endswith('.mra')},
                         {PRIMARY,ALTERNATIVE,'_Arcade/Magical Error wo Sagase.mra'})
        for path,setname in [(PRIMARY,'hyprduel'),(ALTERNATIVE,'hyprduel2')]:
            proof=self.evidence['mras'][path];validate_metadata(proof,path,files[path])
            tree=ET.fromstring(mra_bytes(proof))
            self.assertEqual(tree.findtext('rbf'),'hyprduel')
            self.assertEqual(tree.findtext('setname'),setname)
            self.assertEqual(tree.findtext('rotation'),'horizontal')
            self.assertEqual(tree.findtext('year'),'1993')
        core='_Arcade/cores/Hyprduel_20261004.rbf'
        proof=self.evidence['cores'][core]
        self.assertEqual((proof['hash'],proof['size']),('69b75bf9feadc529cd886ee28bf67935',4335316))
        self.assertEqual(proof['sha256'],'e9c954b0d39ed5dbc40aeebc698e2a5b349ac5761511840c3c463c3229f77fc0')
        from tools.verify_dist import verify_one
        technosoft=expanded_inventory(verify_one('technosoft',verbose=False)[0])['files']
        self.assertEqual((technosoft[core]['hash'],technosoft[core]['size']),(proof['hash'],proof['size']))

    def test_exact_two_destination_delta_preserves_all_previous_records(self):
        for name,(after,manifest) in self.views.items():
            before=unpack((FIXTURE/('previous-'+name+'.json.zip')).read_bytes())
            old=expanded_inventory(before);new=expanded_inventory(after)
            target=load_module(name)[0]['destination']
            expected={target+'/Hyper Duel.mra',target+'/_alternatives/_Hyper Duel/Hyper Duel (Set 2).mra'}
            self.assertEqual(set(new['files'])-set(old['files']),expected)
            self.assertFalse(set(old['files'])-set(new['files']))
            for path,record in old['files'].items():
                self.assertEqual(semantic(record,before),semantic(new['files'][path],after),path)
            for path,record in old['folders'].items():
                self.assertEqual(semantic(record,before),semantic(new['folders'][path],after),path)
            self.assertEqual(before['db_id'],after['db_id']);self.assertEqual(before['db_url'],after['db_url'])
            self.assertEqual(before['timestamp'],after['timestamp'])
            for archive,desc in before.get('archives',{}).items():
                for field in desc.keys()-{'summary_inline'}:
                    self.assertEqual(desc[field],after['archives'][archive][field],field)
            self.assertFalse(any('magical error' in p.casefold() for p in new['files']))
            self.assertFalse(any(p.endswith('.rbf') for p in new['files']))

    def test_original_urls_hashes_metadata_and_recursive_alternative_path(self):
        for name,(database,manifest) in self.views.items():
            source=manifest['source_inventories']['distribution_mister']['database']
            source_files=expanded_inventory(source)['files'];target=load_module(name)[0]['destination']
            for path in [PRIMARY,ALTERNATIVE]:
                destination=target+path[len('_Arcade'):]
                record=expanded_inventory(database)['files'][destination]
                original=source_files[path]
                self.assertEqual((record['hash'],record['size']),(original['hash'],original['size']))
                self.assertEqual(semantic(record,database)['tags'],semantic(original,source)['tags'])
                if 'arc_id' in original:
                    self.assertEqual(record['arc_at'],original['arc_at'])
                    descriptor=database['archives'][record['arc_id']]
                    previous=source['archives'][original['arc_id']]
                    self.assertEqual(descriptor['archive_file'],previous['archive_file'])
                    self.assertEqual(descriptor['base_files_url'],previous['base_files_url'])
                else:self.assertEqual(record['url'],effective_url(source,path,original))

    def test_source_authorities_and_other_matches_are_unchanged(self):
        for name,(database,manifest) in self.views.items():
            before=self.baseline['collections'][name]
            for authority,source in manifest['source_inventories'].items():
                self.assertEqual(digest(canonical_json(source['database'])),before['source_databases'][authority])
                self.assertEqual(source['source_revision_sha256'],before['source_fingerprints'][authority])
                self.assertEqual(digest(canonical_json({p:v for p,v in source['metadata'].items() if 'Hyper Duel' not in p})),
                                 before['metadata'][authority])
            rows=manifest['match_manifest']['matches']
            self.assertEqual([r for r in rows if r['canonical_title']!='Hyper Duel'],before['matches'])
            row=next(r for r in rows if r['canonical_title']=='Hyper Duel')
            self.assertEqual((row['match_state'],row['authority'],row['primary_mra'],row['alternative_count']),
                             ('MATCHED','distribution_mister',PRIMARY,1))

    def test_expected_yoko_complete_counts_and_no_tate_changes(self):
        expected={'arcade-stg-yoko':(9,21),'arcade-stg-complete':(133,412)}
        for name,(_,manifest) in self.views.items():
            self.assertEqual((manifest['validation']['primary_mras'],manifest['validation']['alternatives']),expected[name])
        for path,sha in self.baseline['protected'].items():
            if assert_approved_stg_refresh_change(self,path,sha):continue
            if assert_approved_asset_change(self,path,sha):continue
            raw=(ROOT/path).read_bytes()
            if not path.endswith('.zip') and b'\0' not in raw:raw=raw.replace(b'\r\n',b'\n')
            self.assertEqual(digest(raw),sha,path)
        matrix={**self.matrix,'rows':self.matrix['rows'][:225]}
        self.assertEqual(digest(canonical_json(matrix)),self.baseline['master_semantic_sha256'])
        self.assertEqual(len(matrix['rows']),225)
        self.assertEqual(collection_matrix(load_module('arcade-stg-tate')[0],matrix),matrix)

    def test_tate_snapshot_guard_rejects_changed_historical_rows_or_orientation(self):
        for index in [0,225]:
            matrix=copy.deepcopy(load_matrix())
            matrix['rows'][index]['orientation']='TATE' if index==225 else 'YOKO'
            with tempfile.TemporaryDirectory() as tmp:
                root=Path(tmp);(root/'data/stg-master-expansions').mkdir(parents=True)
                (root/'data/arcade-stg-master.json').write_bytes(canonical_json(matrix))
                (root/'data/stg-master-expansions/cv1000-skns-stv.json').write_bytes((ROOT/'data/stg-master-expansions/cv1000-skns-stv.json').read_bytes())
                with self.assertRaises(ValidationError):checked_matrix(root)

    def test_existing_cli_validates_both_corrected_views_and_unchanged_tate(self):
        import subprocess,sys
        for name,count in [('arcade-stg-yoko',17),('arcade-stg-complete',152),('arcade-stg-tate',135)]:
            directory=ROOT/'dist'/name
            result=subprocess.run([sys.executable,str(ROOT/'tools/validate.py'),'--module',name,
                                   '--manifest',str(directory/'manifest.json'),'--generated',str(directory/(name+'.json.zip'))],
                                  cwd=ROOT,capture_output=True,text=True,encoding='utf-8')
            self.assertEqual(result.returncode,0,result.stderr)
            self.assertEqual(json.loads(result.stdout)['primary_mras'],count)

    def test_offline_repeat_builds_and_public_master_generation_are_deterministic(self):
        from tools.audit_stg_master import audit
        self.assertFalse(audit(write=True)['changed'])
        before=canonical_json(load_matrix())
        current_views={name:verify_collection(load_module(name)[0]) for name in self.views}
        for name,(_,manifest) in current_views.items():
            with tempfile.TemporaryDirectory() as tmp,patch('tools.common.stg_sources.fetch',side_effect=AssertionError('Unexpected source refresh')):
                directory=Path(tmp);config=load_module(name)[0];sources=manifest['source_inventories']
                self.assertTrue(build_collection(config,directory,sources=sources)['changed'])
                first={p.name:p.read_bytes() for p in directory.iterdir()}
                self.assertFalse(build_collection(config,directory,sources=sources)['changed'])
                self.assertEqual(first,{p.name:p.read_bytes() for p in directory.iterdir()})
                self.assertEqual(first[name+'.json.zip'],package(current_views[name][0]))
        self.assertEqual(before,canonical_json(load_matrix()))

if __name__=='__main__':unittest.main()
