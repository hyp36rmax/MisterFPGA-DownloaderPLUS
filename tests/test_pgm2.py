"""PGM2 repository preservation, Reserve promotion and isolated Complete integration."""
import copy
import hashlib
import json
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest.mock import patch

from tools.build import build
from tools.common.database import ValidationError, digest, package, unpack
from tools.common.engine import ROOT, load_module, transform, validate_output, validate_module_collisions, update_group
from tools.common.repository import discover, inspect_repository, source_database, navigation_inventory
from tools.common.arcade_systems import registry, eligible_modules
from tools.common.archives import expanded_inventory
from tools.common.stg_sources import approvals, mra_bytes, validate_metadata
from tools.common.stg_collection import comparable, row_keys, required_authority
from tools.verify_dist import verify_one
from test_repository import mock_source

NAME='pgm2-ezio-arcade-systems'
FIXTURE=ROOT/'tests/fixtures/pgm2-ezio-2026-12-06'
DEST='_Arcade/_Arcade Systems/_PGM2 (EZIO)'
OLD_GUIDANCE=DEST+'/_READ ME.txt'
CORE='_Arcade/cores/PGM2.rbf'


class PGM2Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config,cls.policy=load_module(NAME)
        cls.database,cls.manifest=verify_one(NAME,verbose=False)
        cls.records=json.loads((FIXTURE/'verified-payloads.json').read_bytes())
        cls.tree=json.loads((FIXTURE/'tree.json').read_bytes())
        cls.commit=json.loads((FIXTURE/'commit.json').read_bytes())
        cls.evidence=unpack((FIXTURE/'mra-evidence.json.zip').read_bytes())
        m=cls.manifest
        cls.source=source_database(cls.config,m['source_commit'],m['source_timestamp'],m['source_files'],m['source_folders'])

    def synthetic(self):
        mra=b'<misterromdescription><name>Synthetic game</name><rbf>PGM2</rbf></misterromdescription>'
        return {'_PGM2/Game.mra':mra,'_PGM2/_alternatives/_Game/Deep/Variant.mra':mra,'_PGM2/cores/PGM2.rbf':b'synthetic core'}

    def test_exact_revision_git_inventory_and_original_xml(self):
        self.assertEqual(self.commit['sha'],'15ff7d47e235a80e8877d2d334d315e87154af4f')
        self.assertEqual(self.manifest['source_commit'],self.commit['sha'])
        self.assertEqual(self.manifest['source_repository'],'hyp36rmax/PGM-Mister-EZIOCHIU')
        selected=discover(self.config,self.tree)
        self.assertEqual(len(selected),13)
        self.assertEqual({r['path'] for r in selected},{r['path'] for r in self.records})
        tree={r['path']:r for r in self.tree['tree']}
        self.assertEqual(len(self.evidence),12)
        for r in self.records:
            self.assertEqual((r['sha'],r['size']),(tree[r['path']]['sha'],tree[r['path']]['size']))
            self.assertTrue(r['url'].startswith('https://raw.githubusercontent.com/'+self.config['repository']+'/'+self.commit['sha']+'/_PGM2/'))
            if r['path'].endswith('.mra'):
                proof=self.evidence[r['path']];raw=mra_bytes(proof)
                validate_metadata(proof,r['path'],{'hash':r['md5'],'size':r['size']})
                self.assertEqual(hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest(),r['sha'])
                self.assertEqual(hashlib.sha256(raw).hexdigest(),r['sha256'])
                self.assertEqual(ET.fromstring(raw).findtext('rbf'),'PGM2')
        self.assertFalse(any('.gitkeep' in p or '/utils/' in p or '/_PGM/' in p for p in self.database['files']))

    def test_five_primary_sets_seven_alternatives_three_game_folders(self):
        primary={r['xml']['setname'] for r in self.records if 'xml' in r and '/_alternatives/' not in r['path']}
        self.assertEqual(primary,{'ddpdojt','kov2nl','kov3','orleg2','kof98umh'})
        alternate={r['xml']['setname'] for r in self.records if 'xml' in r and '/_alternatives/' in r['path']}
        self.assertEqual(alternate,{'kov2nl_300','kov2nl_301','kov3_100','kov3_101','kov3_102','orleg2_101','orleg2_103'})
        files,alternatives,folders=navigation_inventory(self.database,DEST)
        self.assertEqual((len(files)-len(alternatives),len(alternatives)),(5,7))
        self.assertEqual(set(folders),{'_alternatives','_alternatives/_Knights of Valour 2 New Legend','_alternatives/_Knights of Valour 3','_alternatives/_Oriental Legend 2'})
        self.assertEqual(self.database['db_id'],'hyp36rmax/MisterFPGA-DownloaderPLUS/'+NAME)
        self.assertEqual(transform(self.source,self.config,self.policy),self.database)
        report=validate_output(self.source,self.database,self.config,self.policy)
        self.assertEqual((report['primary_mras'],report['alternative_mras'],report['current_cores']),(5,7,1))
        self.assertEqual(report['alternative_folders'],4)  # Three game folders plus their container.
        for key in ('hashes_changed','sizes_changed','effective_source_urls_changed','unexpected_metadata_differences'):
            self.assertEqual(report[key],0)
        for path,r in self.source['files'].items():self.assertEqual(self.database['files'][self.policy.destination(path,'files')],r)

    def test_original_core_fingerprint_standard_placement_and_shared_ownership(self):
        r=next(r for r in self.records if r['path'].endswith('.rbf'))
        self.assertEqual((r['sha'],r['md5'],r['size']),('9ca0ec63afea7549ec8813787aae2cc09de180ec','7dd994f815bce9c4380683963a88eb49',4630728))
        self.assertEqual(r['sha256'],'23ebcf3d2c1da0938e2736f9e24b26c61d1f219714fc13f119c8dd2cc13a0fa5')
        self.assertEqual(self.database['files'][CORE],{'hash':r['md5'],'size':r['size'],'url':r['url'],'tangle':[NAME+':pgm2']})
        self.assertFalse(any(p.endswith('.rbf') and p!=CORE for p in self.database['files']))
        complete=verify_one('arcade-systems-complete',verbose=False)[0]
        self.assertEqual({k:v for k,v in complete['files'][CORE].items() if k!='tags'},self.database['files'][CORE])
        databases=[verify_one(n,verbose=False)[0] for n in ('pgm-ezio','pgm-ezio-arcade-systems')]
        self.assertTrue(all(len([p for p in d['files'] if p.endswith('.rbf')])==3 for d in databases))
        self.assertTrue(all(CORE not in d['files'] for d in databases))
        validate_module_collisions([self.database,complete,*databases])
        for field,value in (('hash','a'*32),('size',r['size']+1),('url','https://example.org/other.rbf')):
            bad=copy.deepcopy(self.database);bad['files'][CORE][field]=value
            with self.subTest(field=field),self.assertRaises(ValidationError):validate_module_collisions([self.database,bad])

    def test_managed_registration_keeps_original_destination_and_strict_source_binding(self):
        r=registry();entry=r['modules'][NAME]
        self.assertEqual(entry,{'authority':'hyp36rmax/PGM-Mister-EZIOCHIU','management_state':'managed','include_in_arcade_systems_complete':True,'destination_roots':[DEST],'include_required_cores':True})
        self.assertIn(NAME,eligible_modules())
        self.assertNotIn(DEST,r['modules']['arcade-systems-reserve']['destination_roots'])
        self.assertEqual(r['reserved_authorities']['_PGM2 (EZIO)'],'ezio')
        for field,value in (('authority','unapproved/source'),('destination_roots',['_Arcade/_Arcade Systems/_PGM2 (EZIO)'])):
            bad=copy.deepcopy(r)
            if field=='authority':bad['modules'][NAME][field]=value
            else:bad['reserved_authorities']['_PGM2 (EZIO)']='other-authority'
            with tempfile.TemporaryDirectory() as tmp:
                p=Path(tmp)/'modules';p.mkdir();(p/'arcade-systems.json').write_text(json.dumps(bad),encoding='utf-8')
                with self.assertRaises(ValidationError):registry(Path(tmp))

    def test_complete_promotion_exact_delta_and_other_records_unchanged(self):
        old=unpack((FIXTURE/'previous-arcade-systems-complete.json.zip').read_bytes())
        snapshot=ROOT/'tests/fixtures/coinop-cps3-2026-12-13'
        new=unpack((snapshot/'previous-arcade-systems-complete.json.zip').read_bytes())
        manifest=json.loads((snapshot/'previous-complete-manifest.json').read_bytes())
        # Compare the promotion outside independently updated native runtimes.
        # Current native releases are verified independently against their modules.
        native=set()
        for name in ('naomi-mvc2','naomi-cvs2'):
            current=manifest['source_databases'][name]
            native.update(expanded_inventory(current)['files'])
        before,after=expanded_inventory(old),expanded_inventory(new)
        native.update(p for p in before['files'] if p.startswith(('games/mvc2/','games/cvs2/','Scripts/mvc2','Scripts/cvs2')))
        # The promotion must preserve every non-native record as releases advance.
        before['files']={p:r for p,r in before['files'].items() if p not in native}
        after['files']={p:r for p,r in after['files'].items() if p not in native}
        self.assertEqual(set(after['files'])-set(before['files']),set(self.database['files']))
        self.assertEqual(set(before['files'])-set(after['files']),{OLD_GUIDANCE})
        self.assertEqual(len(after['files'])-len(before['files']),12)
        self.assertEqual(manifest['source_databases'][NAME],self.database)
        def tags(d,r):return {k for k,v in d.get('tag_dictionary',{}).items() if v in r.get('tags',[])}
        for path in before['files'].keys()&after['files'].keys():
            a,b=before['files'][path],after['files'][path]
            self.assertEqual({k:v for k,v in a.items() if k!='tags'},{k:v for k,v in b.items() if k!='tags'})
            self.assertEqual(tags(old,a),tags(new,b))
        from tools.common.filters import filter_counts
        counts=filter_counts(new)
        self.assertEqual((counts['selected_primary_mras'],counts['selected_alternative_mras'],sum(p.endswith('.rbf') for p in after['files'])),(704,1325,186))
        old_reserve=unpack((FIXTURE/'previous-arcade-systems-reserve.json.zip').read_bytes())
        # The PGM2 promotion precedes the independent CV1000/SKNS activation.
        reserve=unpack((ROOT/'tests/fixtures/asset-activation-20261222/arcade-systems-reserve-before.json.zip').read_bytes())
        self.assertEqual(set(old_reserve['files'])-set(reserve['files']),{OLD_GUIDANCE})
        self.assertFalse(set(reserve['files'])-set(old_reserve['files']))
        for path,record in reserve['files'].items():self.assertEqual(record,old_reserve['files'][path])

    def test_source_verification_missing_corrupt_ambiguous_and_unsafe_payloads_fail(self):
        payloads=self.synthetic();_,tree,fetcher=mock_source(self.config,payloads)
        good,basis=inspect_repository(self.config,fetcher=fetcher)
        self.assertEqual(len(good['files']),3)
        core_url=next(r['url'] for p,r in good['files'].items() if p.endswith('.rbf'))
        def corrupt(url):return b'corrupt bytes' if url==core_url else fetcher(url)
        with self.assertRaises(ValidationError):inspect_repository(self.config,fetcher=corrupt)
        def missing(url):
            if url==core_url:raise OSError('missing payload')
            return fetcher(url)
        with self.assertRaises(OSError):inspect_repository(self.config,fetcher=missing)
        for kind in ('missing-core','ambiguous-core','wrong-reference','malformed-xml'):
            changed=dict(payloads)
            if kind=='missing-core':changed.pop('_PGM2/cores/PGM2.rbf')
            elif kind=='ambiguous-core':changed['_PGM2/cores/Arcade-PGM2.rbf']=b'second same-family core'
            elif kind=='wrong-reference':changed['_PGM2/Game.mra']=b'<misterromdescription><rbf>PGM</rbf></misterromdescription>'
            else:changed['_PGM2/Game.mra']=b'not XML'
            _,_,bad=mock_source(self.config,changed)
            with self.subTest(kind=kind),self.assertRaises(ValidationError):inspect_repository(self.config,fetcher=bad)
        for kind in ('truncated','link','unknown-file','case-collision'):
            changed=copy.deepcopy(tree)
            if kind=='truncated':changed['truncated']=True
            elif kind=='link':changed['tree'][0]['mode']='120000'
            elif kind=='unknown-file':changed['tree'].append({'path':'_PGM2/unknown.bin','type':'blob','mode':'100644','size':3,'sha':'a'*40})
            else:changed['tree'].append({**changed['tree'][0],'path':changed['tree'][0]['path'].upper()})
            with self.subTest(kind=kind),self.assertRaises(ValidationError):discover(self.config,changed)

    def test_only_verified_empty_placeholders_are_excluded_and_scope_is_validated(self):
        selected=discover(self.config,self.tree)
        placeholders=[r for r in self.tree['tree'] if r['path'].startswith('_PGM2/') and r['path'].endswith('.gitkeep')]
        self.assertEqual(len(placeholders),2)
        for field,value in (('size',1),('sha','a'*40),('mode','120000')):
            bad=copy.deepcopy(self.tree);entry=next(r for r in bad['tree'] if r['path']==placeholders[0]['path']);entry[field]=value
            with self.subTest(field=field),self.assertRaises(ValidationError):discover(self.config,bad)
        self.assertTrue(all(r['path'].endswith(('.mra','.rbf')) for r in selected))
        bad={**self.config,'collection_scope':'selected'};bad.pop('upstream_db_id')
        with patch('tools.common.engine.parse_json',return_value=bad),self.assertRaises(ValidationError):load_module(NAME)
        self.assertEqual(update_group(NAME),[NAME])

    def test_old_guidance_uses_original_downloader_retirement_and_user_protection(self):
        from test_cps1_migration import DownloaderCleanupTests
        helper=DownloaderCleanupTests()
        self.assertFalse(helper.run_cleanup(relative=OLD_GUIDANCE)[0])
        self.assertTrue(helper.run_cleanup(relative=OLD_GUIDANCE,allow_delete='none')[0])
        self.assertTrue(helper.run_cleanup(relative=OLD_GUIDANCE,allow_delete='old_rbf')[0])
        self.assertTrue(helper.run_cleanup(relative=OLD_GUIDANCE,other_owner='independent-reserve')[0])
        helper.test_nonempty_folder_is_never_removed(relative=DEST)
        helper.test_nonempty_folder_is_never_removed(relative=DEST+'/_alternatives')

    def test_tamashii_identity_is_existing_tate_candidate_without_stg_approval_changes(self):
        rows=json.loads((ROOT/'data/arcade-stg-master.json').read_bytes())['rows']
        row=next(r for r in rows if r['canonical_title']=='DoDonPachi DaiOuJou Tamashii')
        proof=next(e for e in self.evidence.values() if e['setname']=='ddpdojt')
        self.assertEqual((row['hardware_system'],row['orientation'],row['type'],row['canonical_parent']),('IGS PGM2','TATE','T2','DoDonPachi DaiOuJou'))
        self.assertEqual(ET.fromstring(mra_bytes(proof)).findtext('rotation'),'vertical')
        self.assertTrue(any(comparable(t) in row_keys(row) for t in proof['titles']))
        self.assertEqual(required_authority(row),'ezio')
        self.assertEqual(self.config['collection_scope'],'excluded')
        self.assertNotIn(NAME,approvals()['hyp36rmax/PGM-Mister-EZIOCHIU']['configs'])
        manifest=json.loads((ROOT/'dist/arcade-stg-complete/manifest.json').read_bytes())
        self.assertEqual(approvals(),{k:v['approval'] for k,v in manifest['source_inventories'].items()})
        match=next(r for r in manifest['match_manifest']['matches'] if r['canonical_title']==row['canonical_title'])
        self.assertNotEqual(match['match_state'],'MATCHED')

    def test_repeat_builds_idempotence_pgm1_and_unrelated_artifact_isolation(self):
        before={p:digest(p.read_bytes()) for p in (ROOT/'dist').rglob('*') if p.is_file()}
        basis={k:self.manifest[k] for k in ('source_mode','source_repository','source_commit','source_timestamp','source_fingerprint','source_files','source_folders')}
        cache={('repository',NAME):(self.source,basis)}
        for name in (NAME,'arcade-systems-reserve','arcade-systems-complete'):
            with tempfile.TemporaryDirectory() as tmp:
                self.assertTrue(build(name,output_root=tmp,source_cache=cache)['changed'])
                baseline={p.relative_to(tmp).as_posix():p.read_bytes() for p in Path(tmp).rglob('*') if p.is_file()}
                self.assertEqual(baseline[name+'.json.zip'],(ROOT/'dist'/name/(name+'.json.zip')).read_bytes())
                self.assertFalse(build(name,output_root=tmp,source_cache=cache)['changed'])
                self.assertEqual(baseline,{p.relative_to(tmp).as_posix():p.read_bytes() for p in Path(tmp).rglob('*') if p.is_file()})
        self.assertEqual(before,{p:digest(p.read_bytes()) for p in before})
        self.assertEqual(transform(self.database,self.config,self.policy),self.database)
        _,_,fetcher=mock_source(self.config,self.synthetic())
        first,basis=inspect_repository(self.config,fetcher=fetcher)
        second,new_basis=inspect_repository(self.config,previous=basis,fetcher=fetcher)
        self.assertEqual((first,basis),(second,new_basis))
