"""Accept only exact, explicitly approved CV1000/SKNS activation changes."""
import json
from tools.common.database import digest
from tools.common.engine import ROOT
from approved_native_expansion import assert_approved_native_change

ALLOWED = {
    "dist/arcade-systems-complete/arcade-systems-complete.json.zip", "dist/arcade-systems-complete/manifest.json",
    "dist/arcade-systems-reserve/arcade-systems-reserve.json.zip", "dist/arcade-systems-reserve/manifest.json",
    "dist/arcade-systems-reserve/readmes/_CAVE CV1000/_READ ME.txt",
    "dist/arcade-systems-reserve/readmes/_KANEKO SUPER NOVA SYSTEM/_READ ME.txt",
    "modules/arcade-systems-reserve/module.json", "modules/arcade-systems-reserve/README.md",
    "modules/arcade-systems-complete/README.md", "modules/arcade-systems.json",
}


def assert_approved_asset_change(test, path, previous):
    if path not in ALLOWED:return assert_approved_native_change(test,path,previous)
    receipt = json.loads((ROOT / "data/asset-activation-receipt.json").read_bytes())
    test.assertEqual(set(receipt["approved_artifacts"]), ALLOWED)
    test.assertEqual(receipt["status"], "approved")
    test.assertEqual(receipt["baseline_artifacts"][path], previous, path)
    expected = receipt["approved_artifacts"][path]
    if expected is None:test.assertFalse((ROOT / path).exists(), path)
    elif not assert_approved_native_change(test,path,expected):test.assertEqual(digest((ROOT / path).read_bytes()), expected, path)
    return True
