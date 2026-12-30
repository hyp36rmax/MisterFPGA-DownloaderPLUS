"""One NAOMI subscription reuses approved native records without duplicate resources."""
import copy
import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from tools.build import build
from tools.common.engine import ROOT,load_module,validate_module_collisions
from tools.common.arcade_systems import aggregate_members,eligible_modules,registry
from tools.common.archives import expanded_inventory
from tools.common.database import ValidationError,package
from tools.common.native_runtime import NAV
from tools.verify_dist import verify_one

class SegaNaomiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config,_=load_module('sega-naomi')
        cls.database,cls.manifest=verify_one('sega-naomi',verbose=False)
        cls.sources={n:verify_one(n,verbose=False)[0] for n in aggregate_members(cls.config)}
        cls.complete=verify_one('arcade-systems-complete',verbose=False)[0]

    def test_exact_approved_union_and_independent_subscriptions(self):
        self.assertTrue({'naomi-mvc2','naomi-cvs2','pinedra-gpu'}<=set(self.sources))
        expected={}
        for name,d in self.sources.items():
            for path,record in expanded_inventory(d)['files'].items():
                r=copy.deepcopy(record)
                if 'arc_id' in r:r['arc_id']=name+'_'+r['arc_id']
                expected[path]=r
        actual=expanded_inventory(self.database)['files']
        self.assertEqual(actual,expected)
        self.assertEqual(self.manifest['source_databases'],self.sources)
        self.assertEqual(set(p.name for p in (ROOT/'dist/sega-naomi').iterdir()),{'sega-naomi.json.zip','manifest.json'})
        self.assertEqual(self.database['db_id'],'hyp36rmax/MisterFPGA-DownloaderPLUS/sega-naomi')
        self.assertNotIn('sega-naomi',eligible_modules())
        self.assertFalse(registry()['modules']['sega-naomi']['include_in_arcade_systems_complete'])
        for n,d in self.sources.items():
            self.assertIn(n,eligible_modules())
            for name,archive in d.get('archives',{}).items():
                expected_archive=copy.deepcopy(archive)
                for category in ('files','folders'):
                    for record in expected_archive['summary_inline'][category].values():
                        if 'arc_id' in record:record['arc_id']=n+'_'+record['arc_id']
                self.assertEqual(self.database['archives'][n+'_'+name],expected_archive)
        validate_module_collisions([self.database,self.complete,*self.sources.values()])

    def test_installer_activation_pinedra_and_user_configuration_protection(self):
        files=expanded_inventory(self.database)['files']
        for game in ['mvc2','cvs2']:
            self.assertIn('Scripts/'+game+'_setup.sh',files)
            self.assertIn('Scripts/'+game+'_update.sh',files)
            title={'mvc2':'Marvel vs. Capcom 2','cvs2':'Capcom vs. SNK 2'}[game]
            self.assertIn(NAV+'/'+title+' Arcade (Pinedra).mgl',files)
        self.assertIn('Scripts/downloaderplus_mvc2_setup_unlock_all.sh',files)
        self.assertEqual(files['downloader_pinedra_gpu.ini'],self.sources['pinedra-gpu']['files']['downloader_pinedra_gpu.ini'])
        self.assertFalse(files['downloader_pinedra_gpu.ini']['overwrite'])
        self.assertNotIn('Scripts/pinedra_setup.sh',files)
        for path,record in files.items():
            self.assertFalse(path.startswith(('pinedra/','config/','linux/')))
            self.assertNotIn(path,{'MiSTer.ini','games/mvc2/mvc2.cfg','games/cvs2/cvs2.cfg'})
            self.assertNotIn('/roms/',path);self.assertNotIn('/saves/',path)
            self.assertFalse(record.get('execute',False))
        for name in ['naomi-mvc2','naomi-cvs2']:
            snapshot=json.loads((ROOT/'dist'/name/'manifest.json').read_bytes())['source_snapshot']
            self.assertFalse(snapshot['release']['draft']);self.assertFalse(snapshot['release']['prerelease'])
            version=snapshot['release']['tag_name']
            self.assertEqual(snapshot['asset']['name'],name.removeprefix('naomi-')+'-mister-'+version+'.tar.gz')
            self.assertIn('Scripts/'+snapshot['asset']['name'],files)

    def test_complete_inventory_is_the_original_union_without_aggregate_inflation(self):
        complete_manifest=json.loads((ROOT/'dist/arcade-systems-complete/manifest.json').read_bytes())
        self.assertNotIn('sega-naomi',complete_manifest['contributors'])
        files=expanded_inventory(self.complete)['files']
        native=expanded_inventory(self.database)['files']
        for path,record in native.items():self.assertEqual(files[path],record)
        expected_paths={p for d in complete_manifest['source_databases'].values() for p in expanded_inventory(d)['files']}
        self.assertEqual(set(files),expected_paths)
        old=json.loads((ROOT/'tests/fixtures/coinop-cps3-2026-12-13/cps3-only-complete-manifest.json').read_bytes())
        for name,d in old['source_databases'].items():
            if name=='arcade-systems-reserve':
                from tools.common.database import unpack
                baseline=unpack((ROOT/'tests/fixtures/asset-activation-20261222/arcade-systems-reserve-before.json.zip').read_bytes())
                self.assertEqual(d,baseline)
                self.assertEqual(complete_manifest['source_databases'][name],verify_one(name,verbose=False)[0])
            elif name=='pinedra-gpu':
                from approved_pinedra_vr2 import assert_enrollment_record_change
                current=copy.deepcopy(complete_manifest['source_databases'][name])
                path='downloader_pinedra_gpu.ini'
                assert_enrollment_record_change(self,d['files'][path],current['files'][path])
                current['files'][path]=d['files'][path]
                self.assertEqual(current,d,name)
            elif name not in {'naomi-mvc2','naomi-cvs2'}:self.assertEqual(complete_manifest['source_databases'][name],d,name)

    def test_registry_discovery_incorporates_future_approved_native_games(self):
        from tools.common import engine
        entries=copy.deepcopy(registry()['modules'])
        entries['future-naomi']={'destination_roots':[NAV]}
        entries['unrelated']={'destination_roots':['_Arcade/_Arcade Systems/_OTHER']}
        configs={'future-naomi':{'source_mode':'native-runtime'},'unrelated':{'source_mode':'native-runtime'}}
        real_load=engine.load_module
        def loader(name,root=ROOT):return (configs[name],None) if name in configs else real_load(name,root)
        with patch('tools.common.arcade_systems.eligible_modules',return_value=[*self.sources,'future-naomi','unrelated']), \
             patch('tools.common.arcade_systems.registry',return_value={'modules':entries}),patch.object(engine,'load_module',side_effect=loader):
            self.assertEqual(set(aggregate_members(self.config)),{*self.sources,'future-naomi'})

    def test_invalid_or_missing_scope_and_registration_fail_closed(self):
        for key,value in [('collection_scope',None),('collection_scope','all'),('include_required_cores',True),('authority','other/source')]:
            bad=copy.deepcopy(self.config)
            if value is None:bad.pop(key)
            else:bad[key]=value
            with self.subTest(key=key,value=value),patch('tools.common.engine.parse_json',return_value=bad),self.assertRaises(ValidationError):
                load_module('sega-naomi')
        with patch('tools.common.arcade_systems.eligible_modules',return_value=['naomi-mvc2','naomi-cvs2']),self.assertRaises(ValidationError):
            aggregate_members(self.config)

    def test_scheduled_cycle_refreshes_the_unified_view_after_native_sources(self):
        from tools import scheduled_update as updater
        names=['naomi-mvc2','sega-naomi','arcade-systems-complete']
        def config(name):
            c={'source_mode':'native-runtime' if name=='naomi-mvc2' else 'complete'}
            if name=='sega-naomi':c['collection_scope']='native-runtime'
            return c,None
        events=[]
        def git(*args,**kwargs):
            return 'dist/sega-naomi/manifest.json\0' if args[:2]==('diff','--name-only') else ''
        with patch.object(updater,'discover_modules',return_value=names), \
             patch.object(updater,'load_module',side_effect=config),patch.object(updater,'git',side_effect=git), \
             patch.object(updater,'classification_holds',return_value=(set(),[])), \
             patch.object(updater.subprocess,'run'),patch.object(updater,'validate',side_effect=lambda *a:events.append('validate')), \
             patch.object(updater,'update_group',side_effect=lambda name:[name]),patch.object(updater,'build',side_effect=lambda name,**kw:(events.append(name) or {})) as build:
            publication=updater.collect()
        self.assertEqual([c.args[0] for c in build.call_args_list],names)
        self.assertLess(events.index('sega-naomi'),events.index('validate'))
        self.assertEqual(publication['modules'],['sega-naomi'])

    def test_missing_or_stale_sources_fail_and_repeat_generation_is_unchanged(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertTrue(build('sega-naomi',output_root=Path(tmp))['changed'])
            self.assertFalse(build('sega-naomi',output_root=Path(tmp))['changed'])
            self.assertEqual((Path(tmp)/'sega-naomi.json.zip').read_bytes(),package(self.database))
        before={p:hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT/'dist').rglob('*') if p.is_file()}
        self.assertFalse(build('sega-naomi')['changed'])
        self.assertEqual(before,{p:hashlib.sha256(p.read_bytes()).hexdigest() for p in before})
        for kind in ['missing','stale']:
            bad=copy.deepcopy(self.manifest)
            if kind=='missing':bad['source_databases'].pop('naomi-cvs2')
            else:next(iter(bad['source_databases']['naomi-cvs2']['files'].values()))['hash']='a'*32
            with self.subTest(kind=kind),patch('tools.verify_dist.parse_json',return_value=bad),self.assertRaises(ValidationError):
                verify_one('sega-naomi',verbose=False)
