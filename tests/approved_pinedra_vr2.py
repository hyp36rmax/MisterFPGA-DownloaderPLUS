"""Exact approval for the shared enrollment and native display-name correction."""
import hashlib,json
from tools.common.engine import ROOT
from tools.common.native_runtime import PINEDRA_CONFIG,PINEDRA_DROP_IN
from approved_namco23_layout import assert_approved_namco23_change
NAMES=('pinedra-gpu','naomi-cvspro','naomi-doa2','namco-system246','sega-naomi','arcade-fgc','arcade-systems-complete')
ALLOWED={f'dist/{n}/{f}' for n in NAMES for f in (n+'.json.zip','manifest.json')}|{'dist/pinedra-gpu/downloader_pinedra_gpu.ini','modules/pinedra-gpu/README.md','dist/arcade-fgc/coverage.md'}
LEGACY=b'[pinedra_gpu]\ndb_url = https://pinedra.ai/install/pinedra_gpu.json.zip\n'
def assert_approved_pinedra_change(test,path,previous):
    if path not in ALLOWED:return assert_approved_namco23_change(test,path,previous)
    receipt=json.loads((ROOT/'data/pinedra-vr2-receipt.json').read_bytes())
    test.assertEqual(receipt['status'],'approved');test.assertEqual(set(receipt['approved_artifacts']),ALLOWED)
    test.assertIn(previous,{receipt[k][path] for k in ('baseline_sha256','baseline_worktree_sha256','baseline_git_blobs')},path)
    expected=receipt['approved_artifacts'][path]
    if not assert_approved_namco23_change(test,path,expected):test.assertEqual(hashlib.sha256((ROOT/path).read_bytes()).hexdigest(),expected,path)
    return True
def assert_enrollment_record_change(test,before,after):
    expected=dict(before,hash=hashlib.md5(PINEDRA_CONFIG).hexdigest(),size=len(PINEDRA_CONFIG))
    test.assertEqual(before['hash'],hashlib.md5(LEGACY).hexdigest());test.assertEqual(before['size'],len(LEGACY))
    test.assertIs(before['overwrite'],False);test.assertEqual(after,expected)

FGC_RENAMES={}
FGC_FOLDERS={}
for short,title in (('MVC2','Marvel vs. Capcom 2'),('CVS2','Capcom vs. SNK 2')):
    root='_@rcade FGC'
    FGC_RENAMES[root+'/'+short+' Arcade (Pinedra).mgl']=root+'/'+title+' Arcade (Pinedra).mgl'
    FGC_FOLDERS[root+'/_alternatives/'+short]=root+'/_alternatives/'+title
    for edition in (('Dreamcast',) if short=='MVC2' else ('Arcade USA','Dreamcast')):
        FGC_RENAMES[root+'/_alternatives/'+short+'/'+short+' '+edition+' (Pinedra).mgl']=root+'/_alternatives/'+title+'/'+title+' '+edition+' (Pinedra).mgl'
def rename_fgc_entries(database):
    for category,names in (('files',FGC_RENAMES),('folders',FGC_FOLDERS)):
        for old,new in names.items():
            if old in database[category]:database[category][new]=database[category].pop(old)
