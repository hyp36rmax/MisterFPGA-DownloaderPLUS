"""Accept only exact, approved native expansion and shared-label artifacts."""
import json
from tools.common.database import digest
from tools.common.engine import ROOT
from approved_pinedra_vr2 import assert_approved_pinedra_change

ALLOWED={
    'dist/arcade-systems-complete/arcade-systems-complete.json.zip','dist/arcade-systems-complete/manifest.json',
    'dist/sega-naomi/sega-naomi.json.zip','dist/sega-naomi/manifest.json',
    'dist/arcade-fgc/arcade-fgc.json.zip','dist/arcade-fgc/manifest.json',
    'dist/naomi-mvc2/naomi-mvc2.json.zip','dist/naomi-mvc2/manifest.json',
    'dist/naomi-cvs2/naomi-cvs2.json.zip','dist/naomi-cvs2/manifest.json',
    'modules/arcade-systems.json','modules/naomi-mvc2/README.md','modules/naomi-cvs2/README.md',
    'modules/sega-naomi/README.md','modules/arcade-systems-complete/README.md',
}


def assert_approved_native_change(test,path,previous):
    if path not in ALLOWED:return assert_approved_pinedra_change(test,path,previous)
    receipt=json.loads((ROOT/'data/native-expansion-receipt.json').read_bytes())
    test.assertEqual(set(receipt['approved_artifacts']),ALLOWED)
    test.assertEqual(receipt['status'],'approved')
    test.assertIn(previous,{receipt[field][path] for field in ('baseline_artifacts','baseline_git_sha256','baseline_git_blobs')},path)
    expected=receipt['approved_artifacts'][path]
    if not assert_approved_pinedra_change(test,path,expected):test.assertEqual(digest((ROOT/path).read_bytes()),expected,path)
    return True
