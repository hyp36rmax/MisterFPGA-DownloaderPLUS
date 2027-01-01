"""Exact approval and frozen history for the CV1000/SKNS/ST-V STG refresh."""
import json,subprocess
from tools.common.database import digest,unpack
from tools.common.engine import ROOT

REVIEW='data/stg-master-expansions/cv1000-skns-stv.json'
FIXTURE=ROOT/'tests/fixtures/stg-approved-refresh'

def historical_master():
    return json.loads((FIXTURE/'master-before.json').read_bytes())

def historical_collection(name):
    review=json.loads((ROOT/REVIEW).read_bytes())
    raw=subprocess.check_output(['git','show',review['baseline_commit']+':dist/'+name+'/manifest.json'],cwd=ROOT)
    return unpack((FIXTURE/(name+'-before.json.zip')).read_bytes()),json.loads(raw)

def assert_approved_stg_refresh_change(test,path,previous):
    review=json.loads((ROOT/REVIEW).read_bytes())
    if path not in review['approved_artifacts']:return False
    if previous not in {review['baseline_artifacts'][path],review['baseline_git_blobs'][path]}:return False
    test.assertEqual(review['status'],'approved')
    test.assertIn(previous,{review['baseline_artifacts'][path],review['baseline_git_blobs'][path]},path)
    test.assertEqual(digest((ROOT/path).read_bytes()),review['approved_artifacts'][path],path)
    return True
