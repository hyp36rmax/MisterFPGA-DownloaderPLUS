"""Fingerprint only the explicitly approved Hyper Duel master and two-view correction."""
import json
from tools.common.database import digest
from tools.common.engine import ROOT

def assert_approved_stg_change(test, path, previous):
    receipt=json.loads((ROOT/'data/stg-master-expansions/hyper-duel-yoko.json').read_bytes())
    if path not in receipt['approved_artifacts']:
        return False
    test.assertEqual(receipt['status'],'approved')
    test.assertEqual(receipt['baseline_artifacts'][path],previous,path)
    test.assertEqual(digest((ROOT/path).read_bytes()),receipt['approved_artifacts'][path],path)
    return True
