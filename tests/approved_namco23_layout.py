"""Exact approved Namco additions and CV1000 storage metadata changes."""
import json,hashlib
from tools.common.engine import ROOT
from approved_stg_curation import assert_approved_stg_change
ALLOWED={'modules/arcade-systems.json','dist/arcade-systems-complete/arcade-systems-complete.json.zip','dist/arcade-systems-complete/manifest.json','modules/cave-cv1000/module.json','dist/cave-cv1000/manifest.json','dist/kaneko-super-nova-system/manifest.json','data/asset-module-review.json','modules/arcade-systems-complete/README.md','docs/available-modules.md','docs/arcade-systems.md','docs/cv1000-skns-assets.md','README.md'}
def assert_approved_namco23_change(test,path,previous):
    if path not in ALLOWED:return assert_approved_stg_change(test,path,previous)
    receipt=json.loads((ROOT/'data/namco23-layout-receipt.json').read_bytes())
    test.assertEqual(receipt['status'],'approved');test.assertEqual(set(receipt['approved_artifacts']),ALLOWED)
    test.assertIn(previous,{receipt[k][path] for k in ('baseline_sha256','baseline_git_blobs')},path)
    test.assertEqual(hashlib.sha256((ROOT/path).read_bytes()).hexdigest(),receipt['approved_artifacts'][path],path)
    return True
