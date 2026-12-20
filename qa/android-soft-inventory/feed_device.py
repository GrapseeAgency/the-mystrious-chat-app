"""Genuine native Android UI inventory; actual app route, disposable guest and local fixture only."""
import json, pathlib, re, sys, struct, time, datetime, hashlib, traceback, xml.etree.ElementTree as ET, zlib
from types import SimpleNamespace
sys.path.insert(0,str(pathlib.Path("apps/android/ci").resolve()))
import reference_review as q
from PIL import Image,ImageStat
from io import BytesIO
group=sys.argv[1];out=pathlib.Path('evidence')/group;out.mkdir(parents=True,exist_ok=True)
q.a=SimpleNamespace(output=out,expect_clear_draft=False)
idx={'platform':'Android; AOSP API 34 emulator; not Samsung hardware','group':group,'scenes':{},'routes':{}}
idx['product']=(pathlib.Path('evidence')/'source.txt').read_text().strip()
def dump(): (out/'manifest.json').write_text(json.dumps(idx,indent=2))
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def labels(node):return q.labels(node)
def hits(tree,label):
    return [n for n in tree.iter('node') if label in labels(n) and box(n) and n.get('visible-to-user')!='false']
def box(n):
    c=list(map(int,re.findall(r'-?\d+',n.get('bounds',''))))
    if len(c)==4 and c[2]>c[0] and c[3]>c[1]:return c
def pick(tree,label,last=False):
    ns=hits(tree,label)
    if not ns:return None
    # Prefer the actionable merged native control over a text-only descendant.
    live=[n for n in ns if n.get('clickable')=='true' and n.get('enabled','true')=='true']
    if not live:live=[n for n in ns if n.get('enabled','true')=='true'] or ns
    return live[-1] if last else live[0]
def exists(tree,label):return bool(hits(tree,label))
def wait(*names,timeout=16):
    end=time.monotonic()+timeout;tree=None
    while time.monotonic()<end:
        tree=q.screen(timeout=7)
        if all(exists(tree,s) for s in names):return tree
    raise AssertionError('Expected '+repr(names)+'; visible '+str([labels(n) for n in tree.iter('node') if labels(n)][:50]))
def touch_node(n):
    if n is None or n.get('enabled','true')!='true':raise AssertionError('No enabled native target')
    x,y,xx,yy=box(n);q.adb('shell','input','tap',str((x+xx)//2),str((y+yy)//2));time.sleep(.3)
def tap(label,last=False):touch_node(pick(wait(label),label,last=last))
def scroll(up=True):
    # Scroll within the currently open native content, never at the OS edges.
    q.adb('shell','input','swipe','405','1190' if up else '540','405','555' if up else '1170','370')
def seek(label,limit=4,up=True):
    for i in range(limit+1):
        t=q.screen(timeout=9)
        if exists(t,label):return t
        if i<limit:scroll(up)
    raise AssertionError('Could not scroll to '+label)
def select(label,up=True,last=False):touch_node(pick(seek(label,up=up),label,last=last))
def home():
    q.adb('shell','am','force-stop',q.PKG);q.launch_native()
    for _ in range(7):
        t=q.screen(timeout=14)
        if exists(t,'Open group Field Notes Crew'):return
        if exists(t,'Enter demo as Anuxeve Demo'):touch_node(pick(t,'Enter demo as Anuxeve Demo'));continue
        if q.deny_startup_permission(t):continue
        if exists(t,'Instant Chat'):touch_node(pick(t,'Instant Chat'))
        else:q.back()
    wait('Open group Field Notes Crew',timeout=15)
def feed():home();tap('Updates');wait('Update draft','Valley after dusk',timeout=30)
def detail():
    feed();select('Reply');wait('Write a reply','Post',timeout=20)
def editor():feed();tap('Open full update editor');wait('Add part')
def close():q.back()
def rooted(id_,name,fn):
    try: fn();idx['routes'][name]='completed'
    except Exception as exc:
        idx['routes'][name]=repr(exc)[:850]
        if str(id_).zfill(2) not in idx['scenes']:idx['scenes'][str(id_).zfill(2)]={'name':name,'captured':False,'reason':repr(exc)[:350]}
    dump()
def screen_secure():
    s=q.adb('shell','dumpsys','window','windows')
    focus=re.search(r'mCurrentFocus=Window\{([^\s]+)',s)
    if not focus:
        focus=re.search(r'mCurrentFocus=Window\{([^\s]+)',q.adb('shell','dumpsys','window','displays'))
    if not focus:return None
    target=focus.group(1)
    part=next((z for z in re.split(r'(?m)(?=^\s*Window #\d+ Window\{)',s) if re.search(r'Window #\d+ Window\{'+re.escape(target)+r'\s',z)),None)
    if not part:return None
    if re.search(r'\bFLAG_SECURE\b|\bSECURE\b',part):return True
    for m in re.finditer(r'\bfl=(?:0x|#)([0-9a-fA-F]+)\b',part):
        if int(m.group(1),16)&8192:return True
    return False
def save(i,title,*guards,system=False):
    key=f'{i:02}';t=wait(*guards,timeout=16)
    if screen_secure() is True:raise RuntimeError('Native window protected; no screenshot')
    if i in (36,37):raise RuntimeError('Protected contact route; no screenshot')
    pkgs={node.get('package','') for node in t.iter('node')}
    if not system and q.PKG not in pkgs:raise AssertionError('App not in foreground')
    if system and not any(('documentsui' in p or 'providers.media' in p or 'photopicker' in p or 'permissioncontroller' in p) for p in pkgs):
        raise AssertionError('System media/files surface not confirmed')
    b=q.adb('exec-out','screencap','-p',binary=True);im=Image.open(BytesIO(b));im.load()
    if im.size!=(780,1690) or len(b)<14000 or max(ImageStat.Stat(im.convert('RGB').resize((70,120))).stddev)<5:
        raise RuntimeError('Empty or unavailable genuine display capture')
    dh=hashlib.sha256(b).hexdigest()
    if any(s.get('sha256')==dh for s in idx['scenes'].values()):raise RuntimeError('Duplicate screenshot rejected')
    # Do not retain the wrong autoplayed story if its caption changed during capture.
    if i in (7,8) and not all(exists(q.screen(timeout=7),x) for x in guards):raise RuntimeError('Story changed during capture')
    file=out/(key+'.png');file.write_bytes(b);(out/(key+'.xml')).write_bytes(ET.tostring(t))
    idx['scenes'][key]={'name':title,'captured':True,'sha256':dh,'bytes':len(b),'size':im.size,'utc':utc(),'guards':guards,'system':system,'png':file.name};dump()
def sys_capture(i,title,patterns):
    end=time.monotonic()+19
    while time.monotonic()<end:
        t=q.screen(timeout=8);available=[x for x in patterns if exists(t,x)]
        if available:save(i,title,available[0],system=True);return
    raise AssertionError('System picker anchors not observed')
def exact_input(label,text):
    tap(label);q.adb('shell','input','text',text.replace(' ','%s'))
def media_tools():feed();tap('Add photos or video to an update');wait('Choose from Photos','Browse Files')
def groupA():
    def main():feed();save(1,'Updates: For You','Valley after dusk','Update draft','The last light found the valley before we did.')
    def following():feed();tap('Following');save(2,'Following','Street at dawn','Two frames from the walk to the studio.')
    def search():feed();tap('Feed preferences');tap('Search public updates');wait('Words or a phrase');exact_input('Words or a phrase','valley');tap('Search');save(3,'Search public Updates','Search public updates','The last light found the valley before we did.')
    def draft():feed();exact_input('Update draft','The valley looks different tonight');save(4,'Inline draft focused','Review post','Not posted.','The valley looks different tonight')
    def sources():media_tools();save(5,'Media source options','Add media','Choose from Photos','Browse Files')
    for n,t,fn in [(1,'For You feed',main),(2,'Following feed',following),(3,'Public Updates search',search),(4,'Focused inline draft',draft),(5,'Media sources',sources)]:rooted(n,t,fn)
def groupB():
    def stories():feed();tap('Stories');wait('History','Add a story','Mira Sen')
    def history():stories();tap('History');wait('Story history','Yours','Viewed')
    def rail():stories();save(6,'Live Stories','History','Add a story','Your story','Mira Sen')
    def opened():stories();tap('Nico Vale');save(7,'Opened signed synthetic Story','A new field note','Close stories')
    def replay():history();tap('Viewed');tap('Street lights after rain');save(8,'Exact second Story from history','Street lights after rain','Close stories')
    def viewed():history();tap('Viewed');save(9,'Viewed live Story history','Street lights after rain','Valley in the blue hour')
    def yours():history();save(10,'Your live Story history','Notes from my desk','Story history')
    for n,t,fn in [(6,'Live Stories',rail),(7,'Opened Story',opened),(8,'Exact second Story replay',replay),(9,'Viewed history',viewed),(10,'Yours history',yours)]:rooted(n,t,fn)
def groupC():
    def post():detail();save(11,'Single post detail','Post','Valley after dusk','Write a reply')
    def lightbox():feed();tap('Valley after dusk');save(12,'Single photo lightbox','Photo','Valley after dusk','Close')
    def multi():feed();seek('Street at dawn');seek('Next');save(13,'Multi-photo post','Street at dawn','Next','01 / 02')
    def second():feed();select('Street at dawn');tap('Next');save(14,'Second image of different post','Photo','Dune shadows','2 of 2')
    def more():feed();tap('More update actions');save(15,'Post actions','Keep my place','Save privately','Hide post')
    for n,t,fn in [(11,'Post detail',post),(12,'Single photo',lightbox),(13,'Multi-photo post',multi),(14,'Second gallery photo',second),(15,'Post actions',more)]:rooted(n,t,fn)
def groupD():
    def thread():detail();select('Reply actions');save(16,'Replies and discussion actions','I can see the light change.','Hide reply actions','Replies go to the original post. Replies to individual replies aren’t supported.')
    def reply():detail();tap('Write a reply');save(17,'Original-post reply editor','Write your reply…','Reply','Close')
    def open_share(option):
        feed();select('Repost');wait('Quote');tap(option,last=True);wait('Close')
    def repost():open_share('Repost');save(18,'Repost confirmation','Repost','Share the original post with your audience.','Close')
    def quote():open_share('Quote');save(19,'Quote composer','Quote update','Add your thoughts…','Close')
    def like():feed();select('Like');save(20,'Private reaction on post','Liked','Reply','Repost')
    for n,t,fn in [(16,'Discussion',thread),(17,'Root reply',reply),(18,'Review repost',repost),(19,'Quote composer',quote),(20,'Private reaction',like)]:rooted(n,t,fn)
def groupE():
    def full():editor();save(21,'Full update composer','Add part','What’s happening?','Saved draft')
    def part():editor();tap('Add part');select('Continue Part 2');q.adb('shell','input','text','Night%sedition');q.back();save(22,'A second draft part','Part 2','Night edition','Remove')
    def emoji():editor();tap('Add part');select('Append emoji to Part 2');save(23,'Emoji for an individual part','Emoji','Search emoji','Close')
    def photos():media_tools();tap('Choose from Photos');sys_capture(24,'Android system photo picker',('Photos','Albums','Recent','Select photos'))
    def files():media_tools();tap('Browse Files');sys_capture(25,'Android system file picker',('Recent','Downloads','Open from','Images'))
    for n,t,fn in [(21,'Full composer',full),(22,'Queued part',part),(23,'Per-part emoji',emoji),(24,'System Photos',photos),(25,'System Files',files)]:rooted(n,t,fn)
if __name__=='__main__':
    q.prepare_fresh_home()
    props={k:q.adb('shell','getprop',k).strip() for k in ('ro.product.manufacturer','ro.product.model','ro.build.version.release','ro.build.version.sdk','ro.build.fingerprint','ro.kernel.qemu')}
    idx['device']=props;idx['dimensions']=q.adb('shell','wm','size').strip();idx['density']=q.adb('shell','wm','density').strip();dump()
    choices={'feed-stories':[groupA,groupB],'post-discussion':[groupC,groupD],'composer':[groupE]}
    for operation in choices[group]:operation()
    print(json.dumps(idx,indent=2),flush=True)
    expected={'feed-stories':10,'post-discussion':10,'composer':5}[group]
    if sum(item.get('captured') is True for item in idx['scenes'].values())!=expected:
        raise SystemExit('Partial coverage; see manifest for actual identifiers')
