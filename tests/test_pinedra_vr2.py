"""SPEC VR2 filter eligibility and full-name aliases without competing GPU ownership."""
import copy,hashlib,io,json,subprocess,unittest,zipfile
from unittest.mock import patch
from tools.common.database import ValidationError,unpack,canonical_json
from tools.common.engine import ROOT,load_module
from tools.common.archives import expanded_inventory
from tools.common.filters import parse_filter,installable
from tools.common import native_runtime as native
from tools.verify_dist import verify_one
from approved_pinedra_vr2 import NAMES,FGC_RENAMES,rename_fgc_entries
BASELINE='cc71a37351085d55d2583e6881922d756eda49fe'
RENAMES={native.NAV+'/CVS Arcade (Pinedra).mgl':native.NAV+'/Capcom vs. SNK Arcade (Pinedra).mgl',native.NAV+'/CVSPRO Arcade (Pinedra).mgl':native.NAV+'/Capcom vs. SNK Pro Arcade (Pinedra).mgl',native.NAV+'/DOA2 (Pinedra).mgl':native.NAV+'/Dead or Alive 2 Millennium (Pinedra).mgl',native.SYSTEM246+'/CFJ Arcade (Pinedra).mgl':native.SYSTEM246+'/Capcom Fighting Jam Arcade (Pinedra).mgl'}
def previous(path):return subprocess.check_output(['git','show',BASELINE+':'+path],cwd=ROOT)
class PinedraVR2Tests(unittest.TestCase):
    def test_official_default_excludes_vr2_but_new_enrollment_selects_base_and_vr2(self):
        proof=json.loads((ROOT/'tests/fixtures/pinedra-vr2-20261229.json').read_bytes())
        old=parse_filter(proof['default_options']['filter'],{});new=parse_filter(native.PINEDRA_FILTER,{})
        vr2={p:r for p,r in proof['files'].items() if 'vr2core' in r['tags']}
        self.assertEqual(set(vr2),{'pinedra/vr2core/'+p for p in ('Pinedra SPEC VR2.rbf','adjust.py','adjust.sh','splash')})
        self.assertTrue(all(not installable(r,old) and installable(r,new) for r in vr2.values()))
        self.assertTrue(all(installable(r,new) for r in proof['files'].values()))
        self.assertTrue(installable(proof['folders']['pinedra/vr2core'],new))
        self.assertEqual(native.PINEDRA_CONFIG,b'[pinedra_gpu]\ndb_url = https://pinedra.ai/install/pinedra_gpu.json.zip\nfilter = pinedra vr2core\n')

    def test_only_enrollment_and_approved_full_names_change(self):
        for name in NAMES:
            before=unpack(previous('dist/'+name+'/'+name+'.json.zip'))
            after=unpack((ROOT/'tests/fixtures/namco23-20261229/complete-before.json.zip').read_bytes()) if name=='arcade-systems-complete' else verify_one(name,verbose=False)[0]
            expected=copy.deepcopy(before)
            if name=='arcade-fgc':rename_fgc_entries(expected)
            for old,new in RENAMES.items():
                if old in expected['files']:expected['files'][new]=expected['files'].pop(old)
            if native.PINEDRA_DROP_IN in expected['files']:
                record=expected['files'][native.PINEDRA_DROP_IN];record.update(hash=hashlib.md5(native.PINEDRA_CONFIG).hexdigest(),size=len(native.PINEDRA_CONFIG))
                self.assertIs(record['overwrite'],False)
            self.assertEqual(after,expected,name)
            self.assertEqual(len(expanded_inventory(before)['files']),len(expanded_inventory(after)['files']),name)
        complete=expanded_inventory(verify_one('arcade-systems-complete',verbose=False)[0])['files']
        self.assertTrue(set(RENAMES.values())<=set(complete));self.assertFalse(set(RENAMES)&set(complete))

    def test_original_releases_archives_and_setup_remain_unchanged(self):
        for name in ('pinedra-gpu','naomi-cvspro','naomi-doa2','namco-system246'):
            before=json.loads(previous('dist/'+name+'/manifest.json'));db,after=verify_one(name,verbose=False)
            self.assertEqual(before['source_snapshot'],after['source_snapshot'],name)
            if name!='pinedra-gpu':
                old=unpack(previous('dist/'+name+'/'+name+'.json.zip'));self.assertEqual(db['archives'],old['archives'],name)
        before=json.loads(previous('dist/arcade-fgc/manifest.json'))['source_inventory'];after=verify_one('arcade-fgc',verbose=False)[1]['source_inventory']
        expected=copy.deepcopy(before);expected['native']['pinedra-gpu']['database']=verify_one('pinedra-gpu',verbose=False)[0]
        self.assertEqual(after,expected)

    def test_build_dependency_check_rejects_the_old_filter(self):
        texts={'pinedra/VERSION':b'20261228c\n','pinedra/VERSIONS':b'release 20261228c\nvr2core 0.3.0\n'}
        paths=('pinedra/lib/libGL.so.1','pinedra/config/Pinedra Collection.rbf',*texts,'pinedra/vr2core/Pinedra SPEC VR2.rbf')
        db={'db_id':'pinedra_gpu','timestamp':1,'files':{}};payloads={}
        for i,path in enumerate(paths):
            payload=texts.get(path,b'synthetic GPU dependency');url='https://pinedra.ai/fixture/'+str(i);payloads[url]=payload
            db['files'][path]={'url':url,'hash':hashlib.md5(payload).hexdigest(),'size':len(payload),'tags':['vr2core' if '/vr2core/' in path else 'pinedra']}
        raw=io.BytesIO()
        with zipfile.ZipFile(raw,'w') as z:z.writestr('pinedra_gpu.json',canonical_json(db))
        payloads[native.PINEDRA_URL]=raw.getvalue()
        native.dependency_snapshot('doa2',payloads.__getitem__)
        with patch.object(native,'PINEDRA_FILTER','pinedra'),self.assertRaisesRegex(ValidationError,'excluded by enrollment filter'):native.dependency_snapshot('doa2',payloads.__getitem__)

    def test_no_competing_gpu_ownership_or_custom_configuration_overwrite(self):
        record=verify_one('pinedra-gpu',verbose=False)[0]['files'][native.PINEDRA_DROP_IN]
        for name in NAMES:
            files=expanded_inventory(verify_one(name,verbose=False)[0])['files']
            self.assertEqual(files[native.PINEDRA_DROP_IN],record,name)
            self.assertFalse(any(p.startswith('pinedra/') or p=='Scripts/pinedra_setup.sh' for p in files),name)
        self.assertIs(record['overwrite'],False)

    def test_old_tracked_aliases_use_normal_retirement(self):
        from test_cps1_migration import DownloaderCleanupTests
        helper=DownloaderCleanupTests()
        for path in {**RENAMES,**FGC_RENAMES}:
            self.assertFalse(helper.run_cleanup(relative=path)[0])
            self.assertTrue(helper.run_cleanup(relative=path,other_owner='other')[0])
            self.assertTrue(helper.run_cleanup(relative=path,allow_delete='none')[0])

    def test_fgc_primary_and_edition_labels_are_full_names(self):
        files=expanded_inventory(verify_one('arcade-fgc',verbose=False)[0])['files']
        self.assertTrue(set(FGC_RENAMES.values())<=set(files));self.assertFalse(set(FGC_RENAMES)&set(files))
        self.assertEqual(sum(p.startswith('_@rcade FGC/') and p.endswith('.mgl') for p in files),5)
