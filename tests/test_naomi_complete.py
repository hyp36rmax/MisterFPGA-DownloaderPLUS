"""Complete enrollment preserves native source identity and existing assembly boundaries."""
import copy
import tempfile
import unittest
from pathlib import Path

from tools.common.arcade_systems import (AssemblyPolicy, build_complete, eligible_modules,
    merge_complete, registry, validate_boundaries)
from tools.common.archives import expanded_inventory
from tools.common.database import ValidationError, package
from tools.common.engine import load_module, validate_module_collisions
from tools.verify_dist import verify_one

NAMES=('pinedra-gpu','naomi-mvc2','naomi-cvs2')


class NaomiCompleteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config,_=load_module('arcade-systems-complete')
        cls.complete,cls.manifest=verify_one('arcade-systems-complete',verbose=False)
        cls.sources={n:verify_one(n,verbose=False)[0] for n in NAMES}
        cls.inventory=expanded_inventory(cls.complete)

    def test_registry_and_complete_include_every_native_file(self):
        for name,source in self.sources.items():
            self.assertIn(name,eligible_modules())
            self.assertEqual(self.manifest['source_databases'][name],source)
            self.assertTrue(registry()['modules'][name]['include_in_arcade_systems_complete'])
            for path,record in source['files'].items():
                self.assertEqual(self.inventory['files'][path],record)
            if name=='naomi-mvc2':self.assertIn('Scripts/downloaderplus_mvc2_setup_unlock_all.sh',self.inventory['files'])

    def test_archive_members_and_container_source_identity_are_unchanged(self):
        for name in ('naomi-mvc2','naomi-cvs2'):
            source=self.sources[name]['archives']['runtime']
            merged=self.complete['archives'][name+'_runtime']
            self.assertNotIn('target_folder',merged)
            for field in source:
                if field!='summary_inline':self.assertEqual(merged[field],source[field])
            for cat in ('files','folders'):
                self.assertEqual(set(merged['summary_inline'][cat]),set(source['summary_inline'][cat]))
                for path,record in source['summary_inline'][cat].items():
                    expected={**record,'arc_id':name+'_runtime'}
                    self.assertEqual(merged['summary_inline'][cat][path],expected)
            self.assertIn('MiSTer_'+name[6:].upper(),self.inventory['files'])
        validate_module_collisions([self.complete,*self.sources.values()])

    def test_existing_contributors_and_inventory_are_unchanged(self):
        sources={n:d for n,d in self.manifest['source_databases'].items() if n not in NAMES}
        before,_=merge_complete(self.config,sources,self.manifest['registry_snapshot'])
        old=expanded_inventory(before)
        for cat in ('files','folders'):
            for path,record in old[cat].items():self.assertEqual(self.inventory[cat][path],record)
        added=set(self.inventory['files'])-set(old['files'])
        native={p for d in self.sources.values() for p in expanded_inventory(d)['files']}
        self.assertEqual(added,native-set(old['files']))
        self.assertEqual(before['tag_dictionary'],self.complete['tag_dictionary'])
        for name,desc in before.get('archives',{}).items():self.assertEqual(self.complete['archives'][name],desc)

    def test_complete_owns_no_gpu_or_user_configuration(self):
        native={p for d in self.sources.values() for p in expanded_inventory(d)['files']}
        self.assertFalse(any(p.startswith('pinedra/') or p.endswith('.rbf') for p in native))
        for path in native:
            self.assertNotEqual(path,'MiSTer.ini')
            if path!='downloader_pinedra_gpu.ini':self.assertFalse(path.endswith(('.cfg','.ini','.chd','.iso','.gdi','.vmu','.map')))
            self.assertNotIn('/roms/',path);self.assertNotIn('/saves/',path)
        for name in ('naomi-mvc2','naomi-cvs2'):
            launchers={p for p in expanded_inventory(self.sources[name])['files'] if p.endswith('.mgl')}
            self.assertTrue(any(p.startswith('_Other/') for p in launchers))
            self.assertTrue(all(p.startswith(('_Other/','_Arcade/_Arcade Systems/_SEGA NAOMI/')) for p in launchers))

    def test_native_exception_does_not_expand_conventional_contributor_boundaries(self):
        native=self.sources['naomi-mvc2']
        with self.assertRaisesRegex(ValidationError,'namespace violation'):validate_boundaries(native)
        validate_boundaries(native,native=True)
        with self.assertRaisesRegex(ValidationError,'namespace violation'):
            merge_complete(self.config,{'conventional':native},{'conventional':registry()['modules']['naomi-mvc2']})
        for path in ('MiSTer.ini','games/mvc2/mvc2.cfg','games/mvc2/roms/game.zip','pinedra/lib/libGL.so.1','Scripts/unapproved.sh'):
            broken=copy.deepcopy(native);broken['files'][path]=next(iter(native['files'].values()))
            with self.subTest(path=path),self.assertRaises(ValidationError):
                merge_complete(self.config,{'naomi-mvc2':broken},{'naomi-mvc2':registry()['modules']['naomi-mvc2']})

    def test_unknown_rootless_archive_and_collisions_fail(self):
        broken=copy.deepcopy(self.complete)
        broken['archives']['unapproved_runtime']=broken['archives'].pop('naomi-mvc2_runtime')
        with self.assertRaisesRegex(ValidationError,'archive schema'):AssemblyPolicy().validate_schema(broken,self.config)
        path='_Arcade/_Arcade Systems/_SEGA NAOMI/Marvel vs. Capcom 2 Arcade (Pinedra).mgl'
        a=copy.deepcopy(self.sources['naomi-mvc2'])
        b={'v':1,'timestamp':0,'db_id':'test','base_files_url':'https://example.org/',
           'default_options':{'filter':'[MiSTer]'},'tag_dictionary':{},'folders':{},
           'files':{path:{**a['files'][path],'hash':'1'*32}}}
        approvals={'naomi-mvc2':registry()['modules']['naomi-mvc2'],
                   'other':{'include_in_arcade_systems_complete':True,'include_required_cores':False,
                            'destination_roots':['_Arcade/_Arcade Systems/_SEGA NAOMI']}}
        with self.assertRaisesRegex(ValidationError,'collision'):
            merge_complete(self.config,{'naomi-mvc2':a,'other':b},approvals)

    def test_naomi_folder_contains_only_individual_arcade_launchers(self):
        import xml.etree.ElementTree as ET
        prefix='_Arcade/_Arcade Systems/_SEGA NAOMI/'
        files={p for p in self.inventory['files'] if p.startswith(prefix)}
        self.assertEqual(files,{prefix+name for name in ('Marvel vs. Capcom 2 Arcade (Pinedra).mgl','Capcom vs. SNK 2 Arcade (Pinedra).mgl','Capcom vs. SNK Arcade (Pinedra).mgl','Capcom vs. SNK Pro Arcade (Pinedra).mgl','Dead or Alive 2 Millennium (Pinedra).mgl')})
        for name,upper in (('naomi-mvc2','MVC2'),('naomi-cvs2','CVS2')):
            title={'MVC2':'Marvel vs. Capcom 2','CVS2':'Capcom vs. SNK 2'}[upper]
            path=prefix+title+' Arcade (Pinedra).mgl'
            resource=Path(__file__).resolve().parents[1]/'dist'/name/'launcher.mgl'
            root=ET.fromstring(resource.read_bytes())
            self.assertEqual(root.findtext('rbf'),'pinedra/config/Pinedra Collection')
            self.assertEqual(root.findtext('setname'),upper+' Pinedra')
            self.assertEqual(root.find('file').get('path'),'arcade')
            self.assertEqual(self.complete['files'][path],self.sources[name]['files'][path])
        self.assertFalse(any(p.endswith('.rbf') for p in files))

    def test_shared_navigation_exception_is_limited_to_native_components(self):
        from tools.common.native_runtime import shares_navigation
        from tools.check_readme_documentation import system_inventory
        destination='_Arcade/_Arcade Systems/_SEGA NAOMI'
        self.assertTrue(shares_navigation('naomi-mvc2','naomi-cvs2',destination))
        self.assertTrue(shares_navigation('pinedra-gpu','naomi-cvs2',destination))
        self.assertFalse(shares_navigation('conventional','naomi-cvs2',destination))
        self.assertFalse(shares_navigation('naomi-mvc2','naomi-cvs2',destination+' OTHER'))
        active,_=system_inventory()
        self.assertEqual(list(active.values()).count('SEGA NAOMI'),1)

    def test_complete_repeat_build_is_deterministic(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertTrue(build_complete(self.config,tmp)['changed'])
            path=Path(tmp)/'arcade-systems-complete.json.zip';raw=path.read_bytes()
            self.assertEqual(raw,package(self.complete))
            self.assertFalse(build_complete(self.config,tmp)['changed'])
            self.assertEqual(path.read_bytes(),raw)


if __name__=='__main__':unittest.main()
