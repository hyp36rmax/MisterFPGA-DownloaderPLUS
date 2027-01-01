"""Fingerprint only the explicitly approved Hyper Duel master and two-view correction."""
import json
from tools.common.database import digest
from tools.common.engine import ROOT
from approved_stg_refresh import assert_approved_stg_refresh_change

def assert_approved_stg_change(test, path, previous):
    if assert_approved_stg_refresh_change(test,path,previous):return True
    receipt=json.loads((ROOT/'data/stg-master-expansions/hyper-duel-yoko.json').read_bytes())
    if path not in receipt['approved_artifacts']:
        return assert_approved_stg_refresh_change(test,path,previous)
    test.assertEqual(receipt['status'],'approved')
    test.assertEqual(receipt['baseline_artifacts'][path],previous,path)
    expected=receipt['approved_artifacts'][path]
    if not assert_approved_stg_refresh_change(test,path,expected):
        test.assertEqual(digest((ROOT/path).read_bytes()),expected,path)
    return True
