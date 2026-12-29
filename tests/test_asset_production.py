"""Exact approved activation delta, source delivery and ownership regressions."""
import copy
import hashlib
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tools.common.database import canonical_json, package, unpack
from tools.common.arcade_systems import registry
from tools.common.archives import expanded_inventory
from tools.common.engine import ROOT, load_module, validate_module_collisions
from tools.common import asset_sources as assets
from tools.verify_dist import verify_one
from tools import scheduled_update as updater
from test_asset_sources import fixture
from approved_native_expansion import assert_approved_native_change

FIXTURE = ROOT / "tests/fixtures/asset-activation-20261222"
NAMES = ("cave-cv1000", "kaneko-super-nova-system")


class AssetProductionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.modules = {name:verify_one(name,verbose=False) for name in NAMES}
        # Replay this historical milestone independently of the later approved native expansion.
        cls.complete = unpack((ROOT/"tests/fixtures/native-expansion-20261228/complete-before.json.zip").read_bytes())

    def test_complete_has_only_the_exact_approved_delta(self):
        old = expanded_inventory(unpack((FIXTURE / "arcade-systems-complete-before.json.zip").read_bytes()))
        new = expanded_inventory(self.complete)
        retired = {"_Arcade/_Arcade Systems/_CAVE CV1000/_READ ME.txt", "_Arcade/_Arcade Systems/_KANEKO SUPER NOVA SYSTEM/_READ ME.txt"}
        expected = {path:record for database,_ in self.modules.values() for path,record in database["files"].items()}
        self.assertEqual(set(old["files"])-set(new["files"]),retired)
        self.assertEqual(set(new["files"])-set(old["files"]),set(expected))
        self.assertEqual(len(expected),74)
        for path,record in old["files"].items():
            if path not in retired:self.assertEqual(new["files"][path],record,path)
        for path,record in expected.items():self.assertEqual(new["files"][path],record,path)
        for field in ("db_id","base_files_url","default_options","tag_dictionary","timestamp"):
            self.assertEqual(self.complete[field],unpack((FIXTURE/"arcade-systems-complete-before.json.zip").read_bytes())[field])
        self.assertEqual((len(old["files"]),len(new["files"])),(2351,2423))

    def test_registry_preserves_every_other_owner_and_reservation(self):
        old=json.loads((FIXTURE/'registry-before.json').read_bytes())
        current=json.loads((ROOT/"tests/fixtures/native-expansion-20261228/registry-before.json").read_bytes())
        self.assertEqual(current['reserved_authorities'],old['reserved_authorities'])
        self.assertEqual(set(current['modules'])-set(old['modules']),set(NAMES))
        for name,entry in old['modules'].items():
            if name!='arcade-systems-reserve':self.assertEqual(current['modules'][name],entry,name)
        before=copy.deepcopy(old['modules']['arcade-systems-reserve'])
        before['destination_roots']=[p for p in before['destination_roots'] if not p.endswith(('/_CAVE CV1000','/_KANEKO SUPER NOVA SYSTEM'))]
        self.assertEqual(current['modules']['arcade-systems-reserve'],before)

    def test_all_original_payload_hashes_and_mra_bytes_are_preserved(self):
        baseline=json.loads((FIXTURE/"payload-baseline.json").read_bytes())
        for name,(_,manifest) in self.modules.items():
            config,_=load_module(name)
            current={f["path"]:{k:f[k] for k in ["sha256","md5","size","git_blob_sha1"]} for f in config["provenance"]["files"]}
            self.assertEqual(current,baseline[name])
            for entry in assets.replay_records(manifest["asset_snapshot"]):
                if entry["path"].endswith(".mra"):
                    self.assertEqual(hashlib.sha256(entry["payload"]).hexdigest(),baseline[name][entry["path"]]["sha256"])

    def test_core_locations_licenses_and_classifications(self):
        expected={"cave-cv1000":("managed",16,14,"_Arcade/cores/ikacore_CV1k_20261024.rbf"),
                  "kaneko-super-nova-system":("reserve",15,25,"_Arcade/cores/Arcade-SKNS.rbf")}
        for name,(database,manifest) in self.modules.items():
            state,primaries,alternatives,core=expected[name]
            self.assertEqual(registry()["modules"][name]["management_state"],state)
            self.assertEqual((manifest["validation"]["primary_mras"],manifest["validation"]["alternatives"]),(primaries,alternatives))
            self.assertEqual({p for p in database["files"] if p.endswith('.rbf')},{core})
            self.assertEqual(sum(p.endswith('/_LICENSE.txt') for p in database["files"]),1)
            self.assertFalse(any('/mra/' in p or '/_alternative/' in p for p in database["files"]))
            self.assertTrue(all('/releases/download/arcade-assets-' in r['url'] or r['url'].startswith('https://raw.githubusercontent.com/ika-musume/ikacore_CV1k/') for r in database['files'].values()))
        self.assertEqual(self.modules['cave-cv1000'][0]['files'][expected['cave-cv1000'][3]]['size'],4064604)
        self.assertEqual(self.modules['kaneko-super-nova-system'][0]['files'][expected['kaneko-super-nova-system'][3]]['size'],3980196)
        validate_module_collisions([self.complete,*[d for d,_ in self.modules.values()]])

    def test_all_other_published_modules_and_curated_data_are_unchanged(self):
        for path,blob in json.loads((FIXTURE/'protected-blobs.json').read_bytes()).items():
            if assert_approved_native_change(self,path,blob):continue
            data=(ROOT/path).read_bytes()
            if not path.endswith('.zip') and b'\0' not in data:data=data.replace(b'\r\n',b'\n')
            self.assertEqual(hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest(),blob,path)

    def test_reserve_retires_only_the_two_owned_guidance_records(self):
        old=unpack((FIXTURE/'arcade-systems-reserve-before.json.zip').read_bytes())
        new=verify_one('arcade-systems-reserve',verbose=False)[0]
        retired={"_Arcade/_Arcade Systems/_CAVE CV1000/_READ ME.txt","_Arcade/_Arcade Systems/_KANEKO SUPER NOVA SYSTEM/_READ ME.txt"}
        self.assertEqual(set(old['files'])-set(new['files']),retired)
        self.assertEqual({p:r for p,r in old['files'].items() if p not in retired},new['files'])
        from test_cps1_migration import DownloaderCleanupTests
        runner=DownloaderCleanupTests()
        for path in retired:
            # The original Downloader implementation, not a new cleanup routine.
            self.assertFalse(runner.run_cleanup(relative=path)[0])
            self.assertTrue(runner.run_cleanup(relative=path,allow_delete='none')[0])
            self.assertTrue(runner.run_cleanup(relative=path,other_owner='independent_subscription')[0])

    def test_public_build_needs_no_private_checkout_and_is_deterministic(self):
        config,records,urls=fixture()
        urls['https://raw.githubusercontent.com/MiSTer-devel/Distribution_MiSTer/main/db.json.zip']=package({'files':{},'tag_dictionary':{}})
        with tempfile.TemporaryDirectory() as temp,patch.dict(os.environ,{'DOWNLOADERPLUS_ASSETS_DIRECTORY':''}),patch.object(assets,'fetch',side_effect=urls.__getitem__):
            self.assertTrue(assets.build(config,output_root=temp)['changed'])
            first={p.name:p.read_bytes() for p in Path(temp).iterdir()}
            self.assertFalse(assets.build(config,output_root=temp)['changed'])
            self.assertEqual(first,{p.name:p.read_bytes() for p in Path(temp).iterdir()})

    def test_compliance_download_mismatch_prevents_output(self):
        config,records,urls=fixture();payload=b'synthetic license notice'
        url=assets.PUBLIC_ASSETS_PREFIX+'test/notice.txt'
        config['provenance']['redistribution']['documents']=[{'destination_name':'_LICENSE.txt','url':url,'size':len(payload),'sha256':hashlib.sha256(payload).hexdigest(),'md5':hashlib.md5(payload).hexdigest()}]
        urls[url]=payload
        database,_=assets.generate(config,records,fetcher=urls.__getitem__)
        self.assertIn('_Arcade/'+config['target_folder']+'/_LICENSE.txt',database['files'])
        urls[url]=b'changed'
        with self.assertRaisesRegex(ValueError,'compliance document differs'):assets.generate(config,records,fetcher=urls.__getitem__)

    def test_unrelated_registry_changes_preserve_native_manifest_and_owner_checks(self):
        from tools.build import build
        path=ROOT/'dist/sega-naomi/manifest.json'
        before=path.read_bytes()
        self.assertFalse(build('sega-naomi')['changed'])
        self.assertEqual(path.read_bytes(),before)
        bad=json.loads(before)
        bad['registry_snapshot']['naomi-cvs2']['authority']='other/source'
        with patch('tools.verify_dist.parse_json',return_value=bad),self.assertRaisesRegex(ValueError,'ownership is stale'):
            verify_one('sega-naomi',verbose=False)

    def test_scoped_workflow_cannot_refresh_unrelated_sources(self):
        names=['unrelated','cave-cv1000','kaneko-super-nova-system','arcade-systems-reserve','arcade-systems-complete']
        configs={name:{'source_mode':'asset-backed' if name in NAMES else 'complete' if name=='arcade-systems-complete' else 'documentation' if name=='arcade-systems-reserve' else 'database'} for name in names}
        called=[]
        with patch.object(updater,'git',return_value=''),patch.object(updater,'discover_modules',return_value=names),patch.object(updater,'load_module',side_effect=lambda n:(configs[n],None)),patch.object(updater,'update_group',side_effect=lambda n:[n]),patch.object(updater.subprocess,'run') as regressions,patch.object(updater,'classification_holds',side_effect=AssertionError('Unrelated source fetch')),patch.object(updater,'build',side_effect=lambda n,**kw:(called.append(n) or {})),patch.object(updater,'validate') as validation:
            result=updater.collect(asset_modules_only=True)
        self.assertEqual(set(called),set(names)-{'unrelated'})
        self.assertTrue(result['asset_modules_only'])
        regressions.assert_called_once()
        self.assertIn('discover',regressions.call_args.args[0])
        self.assertEqual(validation.call_count,4)


if __name__=='__main__':unittest.main()
