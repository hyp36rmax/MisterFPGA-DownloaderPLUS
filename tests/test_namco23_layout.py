"""Only the requested Namco additions and CV1000 canonical storage migration."""
import copy,hashlib,json,subprocess,tempfile,unittest
from approved_stg_refresh import assert_approved_stg_refresh_change
from pathlib import Path
from tools.build import build
from tools.common.engine import ROOT,load_module,transform,validate_output,validate_module_collisions
from tools.common.database import ValidationError,unpack,canonical_json
from tools.common.archives import expanded_inventory
from tools.common.arcade_systems import registry
from tools.common.selection import select_database
from tools.common.engine import effective_url
from tools.common.file_types import is_mra,alternative_directory
from tools.common import asset_sources as assets
from tools.verify_dist import verify_one
FIXTURE=ROOT/'tests/fixtures/namco23-20261229'
NAMES=('namco-system23','namco-super-system23')
BASELINE='62049b6'
def previous(path):return subprocess.check_output(['git','show',BASELINE+':'+path],cwd=ROOT)
def meanings(database,record):
    return {k for k,v in database['tag_dictionary'].items() if v in record['tags']}
class Namco23Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source=unpack((FIXTURE/'db.json.zip').read_bytes());cls.headers=json.loads((FIXTURE/'payload-review.json').read_bytes())
        cls.outputs={n:verify_one(n,verbose=False)[0] for n in NAMES}
        cls.complete=unpack((ROOT/'dist/arcade-systems-complete/arcade-systems-complete.json.zip').read_bytes())

    def test_exact_source_selection_and_unchanged_metadata(self):
        for name,counts in zip(NAMES,((4,32,1),(3,24,2))):
            config,policy=load_module(name);selected=select_database(self.source,config,policy);out=self.outputs[name]
            report=validate_output(selected,out,config,policy)
            self.assertEqual((report['primary_mras'],report['alternative_mras'],report['current_cores']),counts)
            self.assertEqual(report['effective_source_urls_changed'],0);self.assertEqual(report['unexpected_metadata_differences'],0)
            ids={self.source['tag_dictionary'][t] for t in config['selection_tags']}
            expected={p for p,r in self.source['files'].items() if ids.intersection(r['tags'])}
            self.assertEqual(set(selected['files']),expected)
            self.assertEqual(transform(out,config,policy),out)
            for path,record in selected['files'].items():
                target=policy.destination(path,'files');actual=out['files'][target]
                self.assertEqual({k:v for k,v in actual.items() if k!='url'},{k:v for k,v in record.items() if k!='url'})
                self.assertEqual(effective_url(out,target,actual),self.headers[path]['url'])
                evidence=self.headers[path];self.assertEqual((evidence['hash'],evidence['size']),(record['hash'],record['size']))
                if is_mra(path):
                    self.assertIn(evidence['rbf'],{r['mra_reference'] for r in config['required_core_records'].values()})
                    self.assertEqual(evidence['large_inline_parts'],[])
            self.assertEqual(out.get('default_options'),selected.get('default_options'))

    def test_cross_system_classification_and_changed_core_are_rejected(self):
        for name in NAMES:
            config,policy=load_module(name);ids={self.source['tag_dictionary'][t] for t in config['selection_tags']}
            selected=next(p for p,r in self.source['files'].items() if is_mra(p) and ids.intersection(r['tags']))
            bad=copy.deepcopy(self.source);bad['files'][selected]['tags'].append(self.source['tag_dictionary']['arcadearcadexnsystem22'])
            with self.assertRaisesRegex(ValidationError,'Ambiguous cross-system'):select_database(bad,config,policy)
            bad=copy.deepcopy(self.source);core=next(iter(config['required_core_records']));bad['files'][core]['hash']='0'*32
            with self.assertRaisesRegex(ValidationError,'Required upstream core'):select_database(bad,config,policy)

    def test_complete_adds_only_63_mras_and_three_cores(self):
        before=unpack((FIXTURE/'complete-before.json.zip').read_bytes());a=expanded_inventory(before);b=expanded_inventory(self.complete)
        expected={p:(database,r) for database in self.outputs.values() for p,r in expanded_inventory(database)['files'].items()}
        self.assertEqual(set(a['files'])-set(b['files']),set());self.assertEqual(set(b['files'])-set(a['files']),set(expected))
        for p,r in a['files'].items():self.assertEqual(b['files'][p],r,p)
        for p,(database,r) in expected.items():
            self.assertEqual({k:v for k,v in b['files'][p].items() if k not in {'tags','url'}},{k:v for k,v in r.items() if k not in {'tags','url'}},p)
            self.assertEqual(effective_url(self.complete,p,b['files'][p]),effective_url(database,p,r),p)
            self.assertEqual(meanings(self.complete,b['files'][p]),meanings(database,r),p)
        self.assertEqual(len(expected),66);self.assertEqual((len(a['files']),len(b['files'])),(2531,2597))
        self.assertEqual(sum(is_mra(p) and not alternative_directory(p) for p in b['files']),742)
        self.assertEqual(sum(is_mra(p) and bool(alternative_directory(p)) for p in b['files']),1487)
        self.assertEqual(sum(p.endswith('.rbf') for p in b['files']),196)
        for key in ('db_id','base_files_url','default_options','tag_dictionary','timestamp'):self.assertEqual(self.complete[key],before[key])
        validate_module_collisions([self.complete,*self.outputs.values()])

    def test_registry_preserves_existing_owners_and_reserves(self):
        before=json.loads((FIXTURE/'registry-before.json').read_bytes());after=registry()
        self.assertEqual({n:e for n,e in after['modules'].items() if n not in NAMES},before['modules'])
        self.assertEqual(set(after['modules'])-set(before['modules']),set(NAMES));self.assertEqual(after['reserved_authorities'],before['reserved_authorities'])
        for name in NAMES:
            c,_=load_module(name);e=after['modules'][name]
            self.assertEqual(e,{'authority':c['upstream_db_id'],'management_state':'managed','include_in_arcade_systems_complete':True,'destination_roots':['_Arcade/'+c['target_folder']],'include_required_cores':True})
            self.assertEqual(c['collection_scope'],'excluded');self.assertEqual(c['core_ownership'],'included')

    def test_existing_databases_and_curated_masters_are_unchanged(self):
        paths=subprocess.check_output(['git','ls-tree','-r','--name-only',BASELINE,'--','dist'],cwd=ROOT,text=True).splitlines()
        for path in paths:
            if path.endswith('.json.zip') and '/arcade-systems-complete/' not in path:
                if assert_approved_stg_refresh_change(self,path,hashlib.sha256(previous(path)).hexdigest()):continue
                self.assertEqual((ROOT/path).read_bytes(),previous(path),path)
        for path in ('data/arcade-stg-master.json','data/arcade-fgc-master.json','dist/pinedra-gpu/downloader_pinedra_gpu.ini'):
            if assert_approved_stg_refresh_change(self,path,hashlib.sha256(previous(path)).hexdigest()):continue
            self.assertEqual((ROOT/path).read_bytes(),previous(path),path)

    def test_readme_is_additive_only(self):
        before=previous('README.md').decode('utf-8');current=(ROOT/'README.md').read_text(encoding='utf-8')
        for label in ('NAMCO SYSTEM 23','NAMCO SUPER SYSTEM 23'):
            current=''.join(l for l in current.splitlines(keepends=True) if '_'+label+'/' not in l)
        for name in NAMES:
            block='[hyp36rmax/MisterFPGA-DownloaderPLUS/'+name+']\ndb_url = https://raw.githubusercontent.com/hyp36rmax/MisterFPGA-DownloaderPLUS/main/dist/'+name+'/'+name+'.json.zip\n'
            self.assertEqual(current.count(block),1);current=current.replace('\n'+block,'',1)
        old=next(l for l in before.splitlines() if l.startswith('| NAMCO |'));new=next(l for l in current.splitlines() if l.startswith('| NAMCO |'))
        self.assertEqual(new,old.replace('SYSTEM 22, SYSTEM 246','SYSTEM 22, SYSTEM 23, SYSTEM 246').replace('SUPER SYSTEM 22 |','SUPER SYSTEM 22, SUPER SYSTEM 23 |'))
        self.assertEqual(current.replace(new,old),before)

    def test_catalog_additions_match_the_two_artifacts(self):
        from tools.check_module_catalog import catalog_rows,source_label
        rows=catalog_rows((ROOT/'README.md').read_text(encoding='utf-8'));old=previous('docs/available-modules.md').decode('utf-8')
        start=old.index('| Module |');section=old[start:].split('\n## ',1)[0]
        oldrows=[line for line in section.splitlines() if line.startswith('|')][2:]
        self.assertEqual(len(rows),len(oldrows)+2)
        byname={r['display_name']:r for r in rows};self.assertEqual(len(byname),len(rows))
        for name in NAMES:
            c,_=load_module(name);row=byname[c['display_name']]
            self.assertEqual((row['source_mode'],row['destination'],row['artifact']),(source_label(c,ROOT),'_Arcade/'+c['target_folder']+'/',name+'.json.zip'))

    def test_repeat_builds_are_deterministic(self):
        for name in NAMES:self.assertFalse(build(name,upstream_file=FIXTURE/'db.json.zip')['changed'])
        self.assertFalse(build('arcade-systems-complete')['changed'])

class CV1000LayoutTests(unittest.TestCase):
    def test_canonical_layout_checks_all_30_original_mras_without_changing_output(self):
        c,_=load_module('cave-cv1000');self.assertEqual(c['asset_directory'],'arcade-systems/cave-cv1000/mra')
        manifest=json.loads((ROOT/'dist/cave-cv1000/manifest.json').read_bytes());records=assets.replay_records(manifest['asset_snapshot'])
        self.assertEqual(len(records),30)
        with tempfile.TemporaryDirectory() as tmp:
            folder=Path(tmp)/c['asset_directory'];folder.mkdir(parents=True);(folder/'source.json').write_bytes(canonical_json(c['provenance']))
            for r in records:
                p=folder/r['path'];p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(r['payload'])
            checked,report=assets.inspect_local(c,tmp);self.assertEqual((report['primary_mras'],report['alternatives'],report['staged_cores']),(16,14,0))
            generated,_=assets.generate(c,checked,fetcher=None);self.assertEqual(generated,unpack(previous('dist/cave-cv1000/cave-cv1000.json.zip')))
            (folder/'unreviewed.mra').write_bytes(b'unreviewed')
            with self.assertRaisesRegex(ValidationError,'Unmanifested'):assets.inspect_local(c,tmp)
        for name in ('cave-cv1000','kaneko-super-nova-system'):
            before=json.loads(previous('dist/'+name+'/manifest.json'));after=json.loads((ROOT/'dist'/name/'manifest.json').read_bytes())
            self.assertEqual(before['asset_snapshot'],after['asset_snapshot']);self.assertEqual(before['generated_zip_sha256'],after['generated_zip_sha256'])
        plan=json.loads((ROOT/'data/asset-module-review.json').read_bytes())
        for entry in plan['modules']:self.assertEqual(entry,load_module(entry['name'])[0])

    def test_legacy_review_paths_remain_readable_but_other_layouts_are_rejected(self):
        c,_=load_module('cave-cv1000');legacy=copy.deepcopy(c);legacy['asset_directory']='arcade-systems/cave-cv1000';assets.validate_config(legacy)
        for path in ('arcade-systems/cave-cv1000/other','../cave-cv1000','arcade-systems/kaneko-super-nova-system/mra'):
            bad=copy.deepcopy(c);bad['asset_directory']=path
            with self.assertRaises(ValidationError):assets.validate_config(bad)
