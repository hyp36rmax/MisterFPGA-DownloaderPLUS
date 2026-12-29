from approved_asset_activation import assert_approved_asset_change
"""FGC inventory, source integrity, root lookup and native ownership regressions."""
import copy
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from tools.common.engine import ROOT,load_module,effective_url,validate_module_collisions
from tools.common.database import ValidationError,canonical_json,digest,package
from tools.common.archives import expanded_inventory
from tools.common.filters import installable,parse_filter
from tools.common.fgc_collection import AUTHORITY,DESTINATION,NATIVE,master,generate,build_collection,verify_collection
from tools.common.stg_sources import validate_metadata
from tools.verify_dist import verify_one
import test_cps1_migration as cleanup_tests

class ArcadeFGCTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config,_=load_module('arcade-fgc')
        cls.db,cls.manifest=verify_collection(cls.config)
        cls.source=cls.manifest['source_inventory'];cls.master=master()
        cls.files=expanded_inventory(cls.db)['files']

    def test_exact_33_approved_primaries_flat_and_alphabetical(self):
        rows=self.master['rows']
        self.assertEqual(len(rows),33);self.assertEqual(len({r['id'] for r in rows}),33)
        from collections import Counter
        self.assertEqual(Counter(r['hardware_system'] for r in rows),
                         {'CAPCOM CPS1':3,'CAPCOM CPS1.5':2,'CAPCOM CPS2':20,'CAPCOM CPS3':6,'SEGA NAOMI':2})
        primary=[p for p in self.files if p.startswith(DESTINATION+'/') and '/' not in p[len(DESTINATION)+1:]]
        self.assertEqual({Path(p).name for p in primary},{r['primary_filename'] if r['authority']==AUTHORITY else r['canonical_title']+' Arcade (Pinedra).mgl' for r in rows})
        self.assertEqual(primary,sorted(primary,key=str.casefold))
        report=self.manifest['validation']
        self.assertEqual([report[k] for k in ['primary_mras','primary_mgls','alternative_mras','alternative_mgls','current_cores']],
                         [31,2,258,3,31])

    def test_mra_payloads_metadata_urls_tags_and_original_filters(self):
        source=self.source['database']
        self.assertEqual(self.db['default_options'],source['default_options'])
        self.assertEqual(self.db['tag_dictionary'],source['tag_dictionary'])
        for target,record in self.files.items():
            if target.startswith(DESTINATION+'/') and target.endswith('.mra'):
                p='_Arcade'+target[len(DESTINATION):]
                self.assertEqual(record,{**source['files'][p],'url':effective_url(source,p,source['files'][p])})
                validate_metadata(self.source['metadata'][p],p,record)

    def test_core_copies_retain_source_identity_and_never_write_standard_cores(self):
        cores={p:r for p,r in self.files.items() if p.endswith('.rbf')}
        self.assertEqual(len(cores),31)
        for p,r in cores.items():
            self.assertTrue(p.startswith(DESTINATION+'/cores/'))
            old='_Arcade/cores/'+Path(p).name;s=self.source['database']
            self.assertEqual(r,{**s['files'][old],'url':effective_url(s,old,s['files'][old])})
            self.assertEqual(self.source['core_proofs'][old]['hash'],r['hash'])
        self.assertFalse(any(p.startswith('_Arcade/cores/') for p in self.files))

    def test_recursive_official_alternatives_and_unique_destinations(self):
        for row in self.master['rows']:
            if row['authority']!=AUTHORITY:continue
            paths={DESTINATION+p[len('_Arcade'):] for p,ref in self.source['references'].items()
                   if ref==row['core_reference'] and '/_alternatives/' in p}
            self.assertTrue(paths<=self.files.keys())
        self.assertEqual(len({p.casefold() for p in self.files}),len(self.files))
        self.assertFalse(any('/_alternative/' in p for p in self.files))

    def added(self,name):
        source=copy.deepcopy(self.source);row=self.master['rows'][0]
        old='_Arcade/'+row['primary_filename'];p='_Arcade/_alternatives/_Street Fighter II/Regional/'+name+'.mra'
        source['database']['files'][p]=copy.deepcopy(source['database']['files'][old])
        source['references'][p]=row['core_reference'];source['metadata'][p]=copy.deepcopy(source['metadata'][old])
        return source,p

    def test_new_official_revision_is_selected_without_expanding_master(self):
        source,p=self.added('Verified Revision')
        db,_,_,r=generate(self.config,self.master,source)
        self.assertIn(DESTINATION+p[len('_Arcade'):],db['files'])
        self.assertEqual(r['primary_games'],33);self.assertEqual(r['alternative_mras'],259)
        self.assertEqual(master(),self.master)

    def test_unapproved_modified_versions_fail_closed_and_unrelated_games_excluded(self):
        source,p=self.added('Hack')
        with self.assertRaisesRegex(ValidationError,'Modified FGC alternative'):generate(self.config,self.master,source)
        self.assertFalse(any('Puzzle Fighter' in p or 'Eco Fighters' in p for p in self.files))

    def test_changed_primary_requires_review(self):
        source=copy.deepcopy(self.source);old='_Arcade/'+self.master['rows'][0]['primary_filename'];new=old.replace('.mra',' New.mra')
        source['database']['files'][new]=source['database']['files'].pop(old)
        source['references'][new]=source['references'].pop(old)
        with self.assertRaisesRegex(ValidationError,'primary revision changed'):generate(self.config,self.master,source)

    def test_missing_or_changed_payload_evidence_rejected(self):
        for key in ['metadata','core_proofs']:
            source=copy.deepcopy(self.source);source[key]={}
            with self.subTest(key=key),self.assertRaises(ValidationError):generate(self.config,self.master,source)
        source=copy.deepcopy(self.source);next(iter(source['metadata'].values()))['setname']='changed'
        with self.assertRaises(ValidationError):generate(self.config,self.master,source)

    def test_native_dependencies_and_all_applicable_launchers_reuse_sources(self):
        paths=set()
        for name in NATIVE:
            db,_=verify_one(name,verbose=False)
            for p,r in expanded_inventory(db)['files'].items():
                paths.add(p)
                self.assertEqual({k:v for k,v in self.files[p].items() if k!='arc_id'},
                                 {k:v for k,v in r.items() if k!='arc_id'})
        self.assertEqual(len(paths),57)
        for title in ('Marvel vs. Capcom 2','Capcom vs. SNK 2'):
            self.assertIn(DESTINATION+'/'+title+' Arcade (Pinedra).mgl',self.files)
            self.assertIn(DESTINATION+'/_alternatives/'+title+'/'+title+' Dreamcast (Pinedra).mgl',self.files)
        self.assertIn(DESTINATION+'/_alternatives/Capcom vs. SNK 2/Capcom vs. SNK 2 Arcade USA (Pinedra).mgl',self.files)

    def test_gpu_user_data_and_automatic_execution_remain_protected(self):
        self.assertNotIn('Scripts/pinedra_setup.sh',self.files)
        self.assertFalse(self.files['downloader_pinedra_gpu.ini']['overwrite'])
        for p,r in self.files.items():
            self.assertFalse(p.startswith(('pinedra/','config/','linux/')))
            self.assertFalse(p.endswith(('.cfg','.chd','.iso','.rom','.vmu','.nvm','.dip')))
            self.assertFalse(r.get('execute'))

    def test_native_installer_activation_guard_is_retained(self):
        source=copy.deepcopy(self.source);db=source['native']['naomi-mvc2']['database']
        path=next(p for p in db['files'] if p.endswith('.tar.gz'));db['files'].pop(path)
        with self.assertRaisesRegex(ValidationError,'ownership or activation'):generate(self.config,self.master,source)

    def test_source_filter_does_not_suppress_naomi(self):
        parsed=parse_filter(self.db['default_options']['filter'],self.db['tag_dictionary'])
        for p,r in self.files.items():
            if not p.startswith(DESTINATION+'/') or p.endswith('.mgl'):self.assertTrue(installable(r,parsed),p)
            elif p.endswith(('.mra','.rbf')):
                source=self.source['database'];original='_Arcade'+p[len(DESTINATION):]
                source_filter=parse_filter(source['default_options']['filter'],source['tag_dictionary'])
                self.assertEqual(installable(r,parsed),installable(source['files'][original],source_filter),p)
        enabled=parse_filter('[MiSTer]',self.db['tag_dictionary'])
        self.assertTrue(all(installable(r,enabled) for r in self.files.values()))

    def test_existing_artifacts_master_and_complete_are_unchanged(self):
        protected=json.loads((ROOT/'tests/fixtures/arcade-fgc-2026-12-14/protected.json').read_bytes())
        for p,sha in protected.items():
            if assert_approved_asset_change(self,p,sha):continue
            if p == 'data/arcade-stg-master.json':
                expansion=json.loads((ROOT/'data/stg-master-expansions/hyper-duel-yoko.json').read_bytes())
                current=json.loads((ROOT/p).read_bytes())
                self.assertEqual(expansion['status'],'approved')
                self.assertEqual(expansion['baseline_file_sha256'],sha)
                self.assertEqual(current['rows'][225:],expansion['rows'])
                self.assertEqual(digest(canonical_json({**current,'rows':current['rows'][:225]})),expansion['baseline_master_sha256'])
            elif p.startswith(('dist/arcade-stg-yoko/','dist/arcade-stg-complete/')):
                expansion=json.loads((ROOT/'data/stg-master-expansions/hyper-duel-yoko.json').read_bytes())
                self.assertEqual(expansion['status'],'approved')
                self.assertEqual(expansion['baseline_artifacts'][p],sha,p)
                name=p.split('/')[1]
                self.assertEqual(verify_one(name,verbose=False)[1]['module'],name)
            else:self.assertEqual(digest((ROOT/p).read_bytes()),sha,p)
        from tools.common.arcade_systems import registry
        self.assertNotIn('arcade-fgc',registry()['modules'])
        complete=verify_one('arcade-systems-complete',verbose=False)[0]
        validate_module_collisions([self.db,complete,*[verify_one(n,verbose=False)[0] for n in NATIVE]])
        self.assertFalse(any(p.startswith(DESTINATION) for p in expanded_inventory(complete)['files']))

    def test_offline_replay_is_deterministic_and_does_not_reorder_master(self):
        before=canonical_json(master())
        with tempfile.TemporaryDirectory() as tmp,patch('tools.common.fgc_collection.fetch',side_effect=AssertionError('Unexpected network')):
            out=Path(tmp)
            self.assertTrue(build_collection(self.config,out,source=self.source)['changed'])
            first={p.relative_to(out).as_posix():p.read_bytes() for p in out.rglob('*') if p.is_file()}
            self.assertFalse(build_collection(self.config,out,source=self.source)['changed'])
            self.assertEqual(first,{p.relative_to(out).as_posix():p.read_bytes() for p in out.rglob('*') if p.is_file()})
            self.assertEqual(first['arcade-fgc.json.zip'],package(self.db))
        self.assertEqual(before,canonical_json(master()))

    def test_large_inventory_loss_preserves_last_known_good_artifact(self):
        source=copy.deepcopy(self.source)
        paths=[p for p in source['database']['files'] if '/_alternatives/' in p and p in source['metadata']][:60]
        self.assertEqual(len(paths),60)
        for path in paths:
            source['database']['files'].pop(path)
            source['references'].pop(path)
            source['metadata'].pop(path)
        with tempfile.TemporaryDirectory() as tmp:
            output=Path(tmp)
            build_collection(self.config,output,source=self.source)
            before={p.relative_to(output).as_posix():p.read_bytes() for p in output.rglob('*') if p.is_file()}
            with self.assertRaisesRegex(ValidationError,'alternative inventory loss'):
                build_collection(self.config,output,source=source)
            self.assertEqual(before,{p.relative_to(output).as_posix():p.read_bytes() for p in output.rglob('*') if p.is_file()})

    def test_wrong_config_and_nonflat_files_are_rejected(self):
        config=copy.deepcopy(self.config);config['destination']='_Arcade/_FGC'
        with patch('tools.common.engine.parse_json',return_value=config),self.assertRaises(ValidationError):load_module('arcade-fgc')
        db=copy.deepcopy(self.db);db['files'][DESTINATION+'/Bad/Not Flat.mra']=copy.deepcopy(next(iter(db['files'].values())))
        with self.assertRaises(ValidationError):load_module('arcade-fgc')[1].validate_schema(db,self.config)

    def test_core_retirement_uses_downloader_and_preserves_user_files(self):
        cleanup=cleanup_tests.DownloaderCleanupTests('test_default_update_removes_only_tracked_obsolete_mra')
        old=DESTINATION+'/cores/old.rbf';new=DESTINATION+'/cores/current.rbf'
        self.assertFalse(cleanup.run_cleanup(relative=old,replacement=new,allow_delete='old_rbf')[0])
        self.assertTrue(cleanup.run_cleanup(relative=old,replacement=new,allow_delete='none')[0])
        self.assertTrue(cleanup.run_cleanup(relative=old,replacement=new,current_owner='independent')[0])

    def test_pinned_root_loader_menu_and_special_character_contract(self):
        f=ROOT/'tests/fixtures/arcade-fgc-2026-12-14';proof=json.loads((f/'compatibility.json').read_bytes())
        loader=(f/'mra_loader.cpp.source').read_bytes();fileio=(f/'file_io.cpp.source').read_bytes()
        self.assertEqual(digest(loader),proof['mra_loader_sha256']);self.assertEqual(digest(fileio),proof['file_io_sha256'])
        for expression in ['strstr(arcade_root, "/_")',"strchr(p + 1, '/')",'"%s/cores", arcade_root']:
            self.assertIn(expression,loader.decode())
        for xml in ['Game.mra','_alternatives/Game/Revision.mra']:
            path='/media/fat/'+DESTINATION+'/'+xml
            first=path.find('/_');end=path.find('/',first+1)
            self.assertEqual(path[:end]+'/cores','/media/fat/'+DESTINATION+'/cores')
        for ext in ['mra','mgl']:self.assertIn('strcasecmp(path + len - 4, ".'+ext+'")',fileio.decode())
        self.assertEqual(sorted(['_Arcade',DESTINATION],key=str.casefold),[DESTINATION,'_Arcade'])

    def test_scheduler_refreshes_collection_before_native_ownership_validation(self):
        from tools import scheduled_update as updater
        configs={'naomi-mvc2':{'source_mode':'native-runtime'},'arcade-fgc':{'source_mode':'collection'},'arcade-systems-complete':{'source_mode':'complete'}}
        events=[]
        def git(*args,**kwargs):return 'dist/arcade-fgc/manifest.json\0' if args[:2]==('diff','--name-only') else ''
        with patch.object(updater,'discover_modules',return_value=list(configs)),patch.object(updater,'load_module',side_effect=lambda n:(configs[n],None)),patch.object(updater,'git',side_effect=git),patch.object(updater,'classification_holds',return_value=(set(),[])),patch.object(updater.subprocess,'run'),patch.object(updater,'validate',side_effect=lambda *a:events.append('validate')),patch.object(updater,'update_group',side_effect=lambda n:[n]),patch.object(updater,'build',side_effect=lambda n,**kw:events.append(n)):
            updater.collect()
        self.assertEqual(events[:3],['naomi-mvc2','arcade-fgc','validate'])
        self.assertIn('arcade-fgc',events[3:])

if __name__=='__main__':unittest.main()
