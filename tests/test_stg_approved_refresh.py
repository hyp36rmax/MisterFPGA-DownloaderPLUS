"""Only approved CV1000, SKNS and ST-V STG coverage may change."""
import copy,hashlib,json,subprocess,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from tools.common.archives import expanded_inventory
from tools.common.database import ValidationError,canonical_json,digest,unpack
from tools.common.engine import ROOT,load_module,effective_url
from tools.common.file_types import alternative_directory,is_mra
from tools.common.stg_collection import COLLECTIONS,checked_matrix,generate,verify_collection,build_collection,destination
from tools.common.stg_sources import asset_approvals,validate_asset_collection_source,mra_bytes,validate_metadata
from tools.common.stg_matrix import matrix_counts
from approved_stg_refresh import historical_master,FIXTURE

def records(database):
    return {p:{**r,'tags':sorted(k for k,v in database['tag_dictionary'].items() if v in r['tags'])}
            for p,r in expanded_inventory(database)['files'].items()}

class ApprovedSTGRefreshTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.review=json.loads((ROOT/'data/stg-master-expansions/cv1000-skns-stv.json').read_bytes())
        cls.matrix=checked_matrix()
        cls.views={n:verify_collection(load_module(n)[0]) for n in COLLECTIONS}

    def test_exact_versioned_master_delta_and_stable_row_order(self):
        old=historical_master();after=copy.deepcopy(old)
        correction=self.review['corrections'][0]
        index=next(i for i,r in enumerate(after['rows']) if r['canonical_title']=='Soukyugurentai')
        self.assertEqual(after['rows'][index],correction['before'])
        after['rows'][index]=correction['after'];after['rows'].extend(self.review['rows'])
        self.assertEqual(after,self.matrix)
        self.assertEqual(digest(canonical_json(old['rows'])),self.review['baseline_rows_sha256'])
        self.assertEqual({k for k in correction['before'] if correction['before'][k]!=correction['after'][k]}, {'orientation','type'})
        counts=matrix_counts(self.matrix)
        self.assertEqual(tuple(counts[k] for k in ('total_rows','tate_rows','yoko_rows','distinct_designs','distinct_tate_designs')),(235,208,27,234,207))
        self.assertEqual(len(self.review['rows']),9)

    def test_exact_orientation_and_dependency_source_for_all_approved_titles(self):
        complete=self.views['arcade-stg-complete'][1]
        rows={r['canonical_title']:r for r in complete['match_manifest']['matches']}
        approved=asset_approvals()
        for name,entry in approved.items():
            source=complete['source_inventories'][entry['authority']]
            self.assertEqual(source['system_module'],name)
            for title,setname in entry['primaries'].items():
                row=rows[title];self.assertEqual(row['match_state'],'MATCHED',title)
                self.assertEqual(row['authority'],entry['authority'])
                self.assertEqual(source['metadata'][row['primary_mra']]['setname'],setname)
        self.assertEqual(sum(rows[t]['orientation']=='TATE' for t in approved['cave-cv1000']['primaries']),10)
        self.assertEqual(sum(rows[t]['orientation']=='YOKO' for t in approved['cave-cv1000']['primaries']),3)
        for title in ('Cyvern: The Dragon Weapons','Sengeki Striker'):
            self.assertEqual(rows[title]['orientation'],'TATE')
        for title in ('Radiant Silvergun','Cotton 2','Cotton Boomerang','Guardian Force','Soukyugurentai'):
            self.assertEqual((rows[title]['orientation'],rows[title]['match_state'],rows[title]['authority']),('YOKO','MATCHED','distribution_mister'))
        self.assertEqual((rows['Shienryu']['orientation'],rows['Shienryu']['match_state']),('TATE','MATCHED'))

    def test_only_scoped_record_delta_and_normal_tracked_file_retirement(self):
        for name,(database,manifest) in self.views.items():
            before=unpack((FIXTURE/(name+'-before.json.zip')).read_bytes())
            old=records(before);after=records(database);removed=set(old)-set(after)
            if name=='arcade-stg-tate':
                self.assertEqual(removed,{'_Arcade/_Arcade STG (TATE)/Soukyugurentai - Terra Diver (JUET 960821 V1.000).mra'})
            else:self.assertEqual(removed,set())
            for path in set(old)&set(after):self.assertEqual(after[path],old[path],path)
            self.assertEqual((database['db_id'],database['db_url']),(before['db_id'],before['db_url']))
            self.assertFalse(any(p.lower().endswith('.rbf') or '/cores/' in p for p in after))
            self.assertTrue(all(is_mra(p) and not r.get('execute') for p,r in after.items()))
            expected={'arcade-stg-tate':(135,405),'arcade-stg-yoko':(17,21),'arcade-stg-complete':(152,426)}[name]
            self.assertEqual((manifest['validation']['primary_mras'],manifest['validation']['alternatives']),expected)

    def test_original_payload_urls_metadata_and_all_eligible_alternatives(self):
        for name,(database,manifest) in self.views.items():
            files=expanded_inventory(database)['files']
            for authority in ('ika-musume/ikacore_CV1k','srg320/Arcade-SKNS_MiSTer'):
                source=manifest['source_inventories'][authority]
                validate_asset_collection_source(source)
                selected=[r for r in manifest['match_manifest']['matches'] if r['match_state']=='MATCHED' and r['authority']==authority]
                for row in selected:
                    primary=row['primary_mra'];path=destination(primary,load_module(name)[0]['destination'],authority)
                    original=source['database']['files'][primary];actual=files[path]
                    self.assertEqual((actual['hash'],actual['size']),(original['hash'],original['size']))
                    self.assertEqual(effective_url(database,path,actual),effective_url(source['database'],primary,original))
                    proof=source['metadata'][primary];validate_metadata(proof,primary,original)
                    self.assertEqual(hashlib.md5(mra_bytes(proof)).hexdigest(),original['hash'])
            for field in ('missing_alternatives','orphan_alternatives','destination_conflicts','core_duplication','mra_content_differences','effective_source_urls_changed'):
                self.assertEqual(manifest['validation'][field],0,field)
        sources=self.views['arcade-stg-complete'][1]['validation']['sources']
        self.assertEqual(sources['ika-musume/ikacore_CV1k'],{'primary_mras':13,'alternatives':12})
        self.assertEqual(sources['srg320/Arcade-SKNS_MiSTer'],{'primary_mras':2,'alternatives':2})

    def test_complete_is_the_exact_orientation_union_without_duplicate_destinations(self):
        normalized={}
        for name,(database,_) in self.views.items():
            root=load_module(name)[0]['destination'];normalized[name]={p[len(root):]:r for p,r in records(database).items()}
            self.assertEqual(len(normalized[name]),len({p.casefold() for p in normalized[name]}))
        a=normalized['arcade-stg-tate'];b=normalized['arcade-stg-yoko']
        self.assertFalse(a.keys()&b.keys())
        self.assertEqual(normalized['arcade-stg-complete'],{**a,**b})

    def test_unrelated_sources_matches_and_other_distribution_files_unchanged(self):
        from approved_stg_refresh import historical_collection
        olddb,old=historical_collection('arcade-stg-complete');new=self.views['arcade-stg-complete'][1]
        added_stv={'Radiant Silvergun','Cotton 2','Cotton Boomerang','Guardian Force'}
        paths={r['primary_mra'] for r in new['match_manifest']['matches'] if r['canonical_title'] in added_stv}
        for authority,source in old['source_inventories'].items():
            current=copy.deepcopy(new['source_inventories'][authority]);baseline=copy.deepcopy(source)
            if authority=='distribution_mister':
                for path in paths:
                    current['metadata'][path].pop('payload_zlib',None)
                    baseline['metadata'][path].pop('payload_zlib',None)
            self.assertEqual(current,baseline,authority)
        titles=set(self.review['asset_modules']['cave-cv1000']['primaries'])|set(self.review['asset_modules']['kaneko-super-nova-system']['primaries'])|{r['canonical_title'] for r in self.review['rows']}|{'Soukyugurentai'}
        oldrows={r['canonical_title']:r for r in old['match_manifest']['matches']}
        for row in new['match_manifest']['matches']:
            if row['canonical_title'] not in titles:self.assertEqual(row,oldrows[row['canonical_title']],row['canonical_title'])
        paths=subprocess.check_output(['git','ls-tree','-r','--name-only',self.review['baseline_commit'],'--','dist','modules','data'],cwd=ROOT,text=True).splitlines()
        for path in paths:
            if path.startswith('dist/arcade-stg-') or path in self.review['approved_artifacts']:continue
            if path.endswith(('.json.zip','module.json')):
                original=subprocess.check_output(['git','show',self.review['baseline_commit']+':'+path],cwd=ROOT)
                current=(ROOT/path).read_bytes()
                if path.endswith('module.json'):current=current.replace(b'\r\n',b'\n')
                self.assertEqual(current,original,path)
        self.assertEqual(next(r for r in new['match_manifest']['matches'] if r['canonical_title']=='DonPachi')['match_state'],'AUTHORITY HOLD')

    def test_unapproved_binding_or_core_metadata_fails_closed(self):
        source=copy.deepcopy(self.views['arcade-stg-complete'][1]['source_inventories']['ika-musume/ikacore_CV1k'])
        source['identity_bindings'][next(iter(source['identity_bindings']))]='Unapproved title'
        with self.assertRaises(ValidationError):validate_asset_collection_source(source)
        source=copy.deepcopy(self.views['arcade-stg-complete'][1]['source_inventories']['srg320/Arcade-SKNS_MiSTer'])
        source['core_records'].clear()
        with self.assertRaises(ValidationError):validate_asset_collection_source(source)

    def test_main_core_approval_and_live_evidence_boundary(self):
        from tools.common.stg_sources import approved_main_references,reference_key
        allowed=approved_main_references()
        self.assertIn(reference_key('ST-V'),allowed)
        self.assertNotIn(reference_key('Unapproved-New-Main-Core'),allowed)
        proof=json.loads((FIXTURE/'source-verification.json').read_bytes())
        self.assertEqual((proof['verified_title_count'],proof['verified_payload_count']),(21,35))
        for row in proof['titles']:
            self.assertEqual(row['orientation'],'YOKO' if row['mame_rotation'] in {'ROT0','ROT180'} else 'TATE')
        complete=self.views['arcade-stg-complete'][1]
        for path,record in proof['public_payloads'].items():
            sources=[s for s in complete['source_inventories'].values() if path in s['metadata'] and 'payload_zlib' in s['metadata'][path]]
            self.assertEqual(len(sources),1,path)
            raw=mra_bytes(sources[0]['metadata'][path])
            self.assertEqual((len(raw),hashlib.md5(raw).hexdigest(),digest(raw)),(record['size'],record['md5'],record['sha256']))

    def test_same_count_unapproved_master_change_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);(root/'data/stg-master-expansions').mkdir(parents=True)
            (root/'data/stg-master-expansions/cv1000-skns-stv.json').write_bytes((ROOT/'data/stg-master-expansions/cv1000-skns-stv.json').read_bytes())
            changed=copy.deepcopy(self.matrix);changed['rows'][0]['publisher']='Unapproved change'
            (root/'data/arcade-stg-master.json').write_bytes(canonical_json(changed))
            with self.assertRaises(ValidationError):checked_matrix(root)

if __name__=='__main__':unittest.main()
