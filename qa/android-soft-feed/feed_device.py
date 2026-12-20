"""Exercise the normal offline launcher, Updates tab and actual Compose feed on a disposable emulator."""
import argparse, json, pathlib, re, sys, traceback, xml.etree.ElementTree as ET
from types import SimpleNamespace
sys.path.insert(0,str(pathlib.Path('apps/android/ci').resolve()))
import reference_review as q
args=argparse.ArgumentParser()
args.add_argument('version',choices=['before','after'])
a=args.parse_args()
p=pathlib.Path('evidence');p.mkdir(exist_ok=True)
q.a=SimpleNamespace(output=p,expect_clear_draft=False)
result={'version':a.version,'checks':[]}
def ok(value,label):
    if not value:raise AssertionError(label)
    result['checks'].append(label)
def bounds(node):
    if node is None:return None
    return list(map(int,re.findall(r'-?\d+',node.get('bounds',''))))
def snap(name,*names):
    q.snap(name,*names)
    ok((p/(name+'.png')).is_file(),'Captured '+name)
try:
    q.prepare_fresh_home()
    q.tap('Updates')
    q.require('Open full update editor','Update draft','Add photos or video to an update')
    q.require('The last light found the valley before we did.','Valley after dusk','Next')
    snap('01-android-feed','Stories','Feed preferences','Update draft','Valley after dusk','Next')
    tree=ET.parse(p/'01-android-feed.xml').getroot()
    img=bounds(q.find(tree,'Valley after dusk'));next_=bounds(q.find(tree,'Next'))
    floating=q.find(tree,'Write an update') is not None
    result.update(photo=img,next=next_,extraFloatingWriter=floating)
    if a.version=='after':
        ok(not floating,'No second compose button while inline composer is visible')
        ok(next_[1]>=img[3]-1,'Photo and Next control do not overlap')
        for label in ('Open full update editor','Add photos or video to an update','Stories','Feed preferences'):
            button=bounds(q.find(tree,label));ok(button is not None and button[2]-button[0]>=95 and button[3]-button[1]>=95,label+' touch target at least 48dp (1px tolerance)')
    q.tap('Next')
    snap('02-android-feed-next','Street at dawn','Previous','Update draft')
    q.tap('Previous');q.require('Valley after dusk')
    q.tap('Following');q.require('A quieter corner of the studio today.')
    ok(q.find(q.screen(),'Valley after dusk') is None,'Following shows its own selected-lane content')
    q.tap('For You');q.require('Valley after dusk')
    q.tap('Update draft');q.adb('shell','input','text','Quiet%stwilight')
    q.require('Review post','Not posted.')
    ok(True,'Native editable inline field reveals the review action, without publishing')
    q.back()
    result['status']='passed'
except BaseException as exc:
    result['status']='failed';result['error']=str(exc)[:1900]
    try:(p/'failure.xml').write_bytes(ET.tostring(q.screen(timeout=8)))
    except Exception:pass
    print(traceback.format_exc(),flush=True);raise
finally:
    (p/'result.json').write_text(json.dumps(result,indent=2));print(json.dumps(result),flush=True)
