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
    q.adb('shell','input','swipe','585','1830' if up else '810','585','833' if up else '1755','370')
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
    if im.size!=(1170,2535) or len(b)<14000 or max(ImageStat.Stat(im.convert('RGB').resize((70,120))).stddev)<5:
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


def preferences():feed();tap('Feed preferences');wait('Search public updates')
def story():feed();tap('Stories');tap('Add a story');save(59,'Native Story composer, text mode','New status','Type your status…','Close composer')
def trending():
    preferences();tap('Search public updates');tap('Browse rising public topics');wait('Rising public topics','Show rising topics')
def trend():trending();tap('Show rising topics');save(60,'Rising public topics','Rising public topics','Nature','Art')
def topic():trending();tap('Show rising topics');tap('Nature');save(61,'Public topic posts','Nature','Back to topics','The last light found the valley before we did.')
def topicnote():
    trending();tap('Show rising topics');tap('Nature');tap('The last light found the valley before we did.')
    save(62,'Public post in selected topic','Public update','Back to topic posts','Valley after dusk')
def activity():
    preferences();tap('Activity on your updates');tap('replied to your update')
    save(63,'Activity detail','Activity detail','Your update','The next frame is my favourite.')
def case():
    preferences();tap('My moderation cases');select('Update ending own_case')
    save(64,'Review own moderation case','My update case','Why should this hold be reviewed?')
def author():
    feed();tap('More update actions');select('Following options · Mira Sen')
    save(65,'Author following options','Following in Updates','You follow this account in Updates.','Done')
def report():
    feed();tap('More update actions');select('Report update')
    save(66,'Unsent post report form','Report update','Details (optional)','Cancel')
def own():
    feed();t=seek('Field notes from my studio.',limit=12)
    # Locate the owning post's own overflow rather than a preceding row's button.
    body=box(pick(t,'Field notes from my studio.'))
    menus=[(box(n),n) for n in hits(t,'More update actions') if box(n)[1]<body[1]]
    if not menus:raise RuntimeError('No overflow above the owned row')
    touch_node(max(menus,key=lambda v:v[0][1])[1]);tap('Manage your update')
    save(67,'Owner post editor, read only','Your update','Caption','Field notes from my studio.')
def labels_():
    editor();select('Add language or topics');save(68,'Post language and topics','Post labels','Find a language by name or tag','Use on this post')
def saved_():
    editor();select('Saved draft');select('Manage saved copy');save(69,'Review saved draft','Review saved copy','Audience: Connections','Light on the last stretch.')
if __name__=='__main__':
    q.prepare_fresh_home()
    idx['device']={k:q.adb('shell','getprop',k).strip() for k in ('ro.product.manufacturer','ro.product.model','ro.build.version.release','ro.build.version.sdk','ro.build.fingerprint','ro.kernel.qemu')}
    idx['dimensions']=q.adb('shell','wm','size').strip();idx['density']=q.adb('shell','wm','density').strip();dump()
    core=[(59,'Story composer',story),(60,'Rising topics',trend),(61,'Topic posts',topic),(62,'Public topic post',topicnote),(63,'Activity detail',activity)]
    extra=[(64,'Case detail',case),(65,'Following on author',author),(66,'Unsent report',report),(67,'Edit own post',own),(68,'Post labels',labels_),(69,'Manage saved draft',saved_)]
    scenes=core if group=='discover-and-story' else extra
    for n,title,fn in scenes:rooted(n,title,fn)
    idx['complete']=all(x.get('captured') for x in idx['scenes'].values());dump();print(json.dumps(idx),flush=True)
    if not idx['complete']:raise SystemExit('Partial native coverage; see explicit gaps.')
