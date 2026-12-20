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

def check_clock(path,expect_dark):
    im=Image.open(path).convert('RGB')
    assert im.size==(1170,2535)
    # Time glyphs on the left of the real 24dp Android status bar. Sample the neighboring
    # interior of the same top edge for the actual surface; no chrome is drawn by this test.
    px_per_dp=3
    pixels=list(im.crop((10*px_per_dp,3*px_per_dp,54*px_per_dp,22*px_per_dp)).getdata())
    field=list(im.crop((115*px_per_dp,3*px_per_dp,130*px_per_dp,22*px_per_dp)).getdata())
    def lum(rgb):
        v=[c/255 for c in rgb]
        z=[c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in v]
        return .2126*z[0]+.7152*z[1]+.0722*z[2]
    g=sorted(lum(p) for p in pixels);bg=sorted(lum(p) for p in field)[len(field)//2]
    fg=g[len(g)//50] if expect_dark else g[-max(1,len(g)//50)]
    ratio=(max(fg,bg)+.05)/(min(fg,bg)+.05)
    return {'contrast':round(ratio,3),'backgroundLuminance':round(bg,3),'foregroundLuminance':round(fg,3),'dark':fg<bg}

def feed_clocks():
    feed()
    save(1,'Revised feed, full-size original','Update draft','Valley after dusk','The last light found the valley before we did.')
    a=check_clock(out/'01.png',True)
    idx['clockOnCream']=a;idx['hasFloatingWriter']=exists(q.screen(timeout=10),'Write an update');dump()
    tap('Instant Chat');wait('Open group Field Notes Crew','Chats')
    save(26,'Dark inbox after leaving feed','Chats','Open group Field Notes Crew','Profile')
    b=check_clock(out/'26.png',False);idx['clockBackOnInbox']=b;dump()
    if not (a['contrast']>=4.5 and a['dark'] and b['contrast']>=4.5 and not b['dark'] and not idx['hasFloatingWriter']):
        raise AssertionError('Toolbar/clock contrast validation failed; inspect physical pixel and geometry metrics')
def draft():
    feed();exact_input('Update draft','Field notes')
    save(4,'Focused inline draft, not published','Review post','Not posted.','Field notes')
def following():
    feed();tap('Following');wait('Two frames from the walk to the studio.','Street at dawn')
def lane():following();save(2,'Revised native Following feed','Following','Street at dawn','Two frames from the walk to the studio.')
def lightbox():
    following();tap('Street at dawn');tap('Next');save(14,'Gallery second item','Photo','Dune shadows','2 of 2')
def controls():
    following();seek('Next',limit=7)
    tree=wait('Street at dawn','Next')
    pic=box(pick(tree,'Street at dawn'));nxt=box(pick(tree,'Next'))
    idx['galleryFooterBounds']={'media':pic,'next':nxt};dump()
    if nxt[1]<pic[3]-2:raise AssertionError('Native paging control intersects image')
    save(13,'Multi-photo paging controls below the frame','Street at dawn','01 / 02','Next')
if __name__=='__main__':
    q.prepare_fresh_home()
    idx['device']={k:q.adb('shell','getprop',k).strip() for k in ('ro.product.manufacturer','ro.product.model','ro.build.version.release','ro.build.version.sdk','ro.build.fingerprint','ro.kernel.qemu')}
    idx['dimensions']=q.adb('shell','wm','size').strip();idx['density']=q.adb('shell','wm','density').strip();dump()
    for i,n,f in ((1,'Clock and dark inbox restore',feed_clocks),(2,'Following',lane),(4,'Inline draft',draft),(13,'Paging controls',controls),(14,'Second photo',lightbox)):rooted(i,n,f)
    idx['complete']=all(v=='completed' for v in idx['routes'].values());dump();print(json.dumps(idx),flush=True)
    if not idx['complete']:raise SystemExit('See individual native capture and geometry results in manifest')
