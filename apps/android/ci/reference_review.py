#!/usr/bin/env python3
"""Walk the actual native Android app using a disposable offline QA install (no server)."""
import argparse, hashlib, json, os, pathlib, re, subprocess, time, xml.etree.ElementTree as ET
a=None
PKG='app.pulse.chat.demo.debug'
checks=[]; snapshots={}; draft_warnings=[]
def adb(*args,binary=False):
    out=subprocess.check_output(['adb',*args],timeout=35)
    return out if binary else out.decode(errors='replace')
def wait_boot():
    # The Actions emulator runner can return before the user storage/launcher and
    # AccessibilityManager are fully ready. Do not treat their startup as an app result.
    adb('wait-for-device');deadline=time.monotonic()+85
    while time.monotonic()<deadline:
        if adb('shell','getprop','sys.boot_completed').strip()=='1' and adb('shell','pm','path',PKG).strip().startswith('package:'):
            adb('shell','input','keyevent','KEYCODE_WAKEUP')
            adb('shell','wm','dismiss-keyguard');return
        time.sleep(1)
    raise RuntimeError('Disposable device/installed QA package not ready')

def screen(timeout=38):
    end=time.monotonic()+timeout;last='no window'
    while time.monotonic()<end:
        try:
            # Shell-owned temp dir works before /sdcard is mounted. Unique name +
            # successful dump sentinel prevent accidentally validating stale prior XML.
            target='/data/local/tmp/reference-qa-'+str(time.monotonic_ns())+'.xml'
            summary=adb('shell','uiautomator','dump',target).strip()
            if 'dumped to' not in summary.lower():
                last=summary[:240] or 'empty dump';time.sleep(.5);continue
            raw=adb('exec-out','cat',target)
            adb('shell','rm','-f',target)  # Only the file this read just created.
            start=raw.find('<hierarchy');stop=raw.rfind('</hierarchy>')
            if start<0 or stop<start:
                last=raw[:180] or 'empty hierarchy';time.sleep(.45);continue
            h=ET.fromstring(raw[start:stop+len('</hierarchy>')])
            if h.tag=='hierarchy' and h.find('.//node') is not None:return h
            last='accessibility root not mounted'
        except (subprocess.SubprocessError,ET.ParseError) as problem:
            last=repr(problem)[:240]
        time.sleep(.45)
    raise RuntimeError('No fresh accessibility window: '+last)
def labels(n):
    # Android's accessibility bridge joins descendant descriptions with commas.
    whole=[v.strip() for key in ('text','content-desc') for v in n.attrib.get(key,'').split('\n') if v.strip()]
    return whole+[v.strip() for row in whole for v in row.split(', ') if v.strip() not in whole]
def find(root,label):
    hits=[n for n in root.iter('node') if label in labels(n)]
    # Prefer an independently exposed target before a merged container.
    return next((n for n in hits if n.get('clickable')=='true'),hits[0] if hits else None)
def require(*labels_,timeout=56):
    end=time.monotonic()+timeout;r=ET.Element("hierarchy")
    while time.monotonic()<end:
        try:r=screen(timeout=min(10,max(1,end-time.monotonic())))
        except (RuntimeError,subprocess.SubprocessError,ET.ParseError): time.sleep(1);continue
        if all(find(r,s) is not None for s in labels_):
            checks.extend(labels_);return r
        time.sleep(.4)
    try: connected=adb('get-state').strip()=='device'
    except subprocess.SubprocessError: connected=False
    if not connected:raise RuntimeError('Emulator ADB transport lost while awaiting '+repr(labels_)+'; UI result unknown')
    raise AssertionError('Missing '+repr(labels_)+'; visible: '+str([labels(n) for n in r.iter('node') if labels(n)]))
def tap(s):
    n=find(require(s),s)
    x,y,xx,yy=map(int,re.findall(r'-?\d+',n.get('bounds','')))
    if xx<=x or yy<=y:raise AssertionError('Offscreen '+s)
    adb('shell','input','tap',str((xx+x)//2),str((yy+y)//2));time.sleep(.6)
def expose_scroll_target(label, guard):
    """Scroll only the currently visible attachment tray's accessibility bounds."""
    require(guard)
    for _ in range(7):
        r=screen()
        if find(r,label) is not None: return
        root=next((n for n in r.iter('node') if n.get('scrollable')=='true' and
            any(guard in labels(child) for child in n.iter('node'))),None)
        if root is None:
            # Some native accessibility bridges expose a sticky heading as a
            # sibling of the scrolling tray. Only pick a lower app scroll pane.
            h=max(int(re.findall(r'-?\d+',n.get('bounds','[0,0][0,0]'))[-1]) for n in r.iter('node'))
            panes=[n for n in r.iter('node') if n.get('scrollable')=='true' and n.get('package')==PKG]
            panes=[n for n in panes if int(re.findall(r'-?\d+',n.get('bounds'))[1])>h*.35]
            root=panes[-1] if panes else None
        if root is None:break
        x,y,xx,yy=map(int,re.findall(r'-?\d+',root.get('bounds')))
        mid=str((x+xx)//2);delta=yy-y
        adb('shell','input','swipe',mid,str(round(y+.84*delta)),mid,str(round(y+.23*delta)),'380')
        time.sleep(.35)
    require(label,timeout=6)
def snap(name, *assertions):
    r=require(*assertions)
    (a.output/(name+'.xml')).write_bytes(ET.tostring(r))
    if name in ('02-album','04-sticker'):
        warning=any(t=='Check saved choice' or 'interactive draft can’t be reviewed' in t for n in r.iter('node') for t in labels(n))
        if warning:draft_warnings.append(name)
    time.sleep(.7)
    import struct,zlib
    deadline=time.monotonic()+13;data=b'';reason='screenshot unavailable'
    while time.monotonic()<deadline:
        try:
            candidate=adb('exec-out','screencap','-p',binary=True)
            if candidate[:8]!=b'\x89PNG\r\n\x1a\n':raise ValueError('OS returned no valid PNG ('+str(len(candidate))+' bytes)')
            pos=8;blobs=[]
            while pos<len(candidate):
                size=struct.unpack('>I',candidate[pos:pos+4])[0];typ=candidate[pos+4:pos+8]
                if typ==b'IDAT':blobs.append(candidate[pos+8:pos+8+size])
                pos+=size+12
            if len(set(zlib.decompress(b''.join(blobs))))<48 or len(candidate)<18000:raise ValueError('blank or unrendered frame')
            data=candidate;break
        except (ValueError,zlib.error,struct.error,subprocess.SubprocessError) as ex:
            reason=str(ex);time.sleep(.7)
    if not data:
        # Record the missing visual as a gap, not as success. Never bypass secure
        # windows. Other independent routes and interactions still deserve testing.
        snapshots[name]={'captureStatus':'unavailable','reason':reason,'hierarchyVerified':True,
                         'verifiedLabels':list(assertions)}
        try:
            lines=adb('shell','dumpsys','window','windows').splitlines()
            selected=[]
            for ix,line in enumerate(lines):
                if 'Window #' in line and PKG in line:
                    selected.extend(lines[ix:ix+20])
            (a.output/(name+'-window.txt')).write_text('\n'.join(selected))
        except Exception:pass
        return False
    (a.output/(name+'.png')).write_bytes(data)
    snapshots[name]={'captureStatus':'captured','hierarchyVerified':True,'verifiedLabels':list(assertions),
                     'sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data)}
    # Normalized glass-width geometry is distinct from measured Android dp.
    device_w=int.from_bytes(data[16:20],'big');device_h=int.from_bytes(data[20:24],'big')
    if device_w<240 or device_h<=device_w:raise AssertionError('Expected portrait phone screenshot')
    density_info=adb('shell','wm','density').strip()
    unit=float(re.findall(r'\d+(?:\.\d+)?',density_info)[-1])/160
    anchors={}
    possible=['Chats','Field Notes Crew','Mira Sen','Nico Vale','Instant Chat','Profile','Album of 3 photos',
        '@mira.sen','Messages: 9','Groups: 1','Spaces: 1','Media and photos','Open shared photo',
        'Sticker: paw','Open message tools','Record voice message','Camera']
    for label in possible:
        hits=[n for n in r.iter('node') if label in labels(n) and n.get('bounds')]
        if not hits:continue
        def box(n):return list(map(int,re.findall(r'-?\d+',n.get('bounds'))))
        def area(n):
            x,y,x2,y2=box(n);return (x2-x)*(y2-y)
        x,y,x2,y2=box(min(hits,key=area))
        anchors[label]={'px':[x,y,x2,y2], 'sizeDp':[round((x2-x)/unit,1),round((y2-y)/unit,1)],
                        'glass390':[round(v*390/device_w,1) for v in [x,y,x2,y2]]}
    snapshots[name].update(width=device_w,height=device_h,density=density_info,anchors=anchors)
def back():
    adb('shell','input','keyevent','4');time.sleep(.6)
def launch_native():
    result=adb('shell','am','start','-W','-n',PKG+'/app.pulse.android.MainActivity')
    if 'Error' in result or 'Exception' in result: raise RuntimeError('Native activity launch failed: '+result[:700])

def deny_startup_permission(root):
    """AOSP and Google permission controllers localize/capitalize button text.
    At enrollment this is the optional notification prompt. Never press Allow
    and never treat a similarly worded app view as an OS permission surface."""
    controllers={'com.android.permissioncontroller','com.google.android.permissioncontroller'}
    for n in root.iter('node'):
        owner=n.get('package','')
        if owner not in controllers:continue
        rid=n.get('resource-id','')
        denied=rid in {pkg+':id/permission_deny_button' for pkg in controllers}
        fallback=any(t.casefold().replace('’',"'") in ("don't allow",'deny') for t in labels(n))
        if not (denied or fallback):continue
        x,y,xx,yy=map(int,re.findall(r'-?\d+',n.get('bounds','')))
        if xx<=x or yy<=y:continue
        adb('shell','input','tap',str((x+xx)//2),str((y+yy)//2));time.sleep(.65);return True
    return False

def startup(preferred,timeout=105):
    """Only recover from the identified OS launcher ANR, never an app ANR."""
    end=time.monotonic()+timeout;dismissals=0;relaunches=0;r=ET.Element('hierarchy')
    while time.monotonic()<end:
        try:r=screen(timeout=min(12,max(1,end-time.monotonic())))
        except RuntimeError:continue
        rows=[(n,txt) for n in r.iter('node') for txt in labels(n)]
        crash=[txt for _,txt in rows if "isn't responding" in txt.lower() or "isn’t responding" in txt.lower() or 'keeps stopping' in txt.lower()]
        if crash:
            launcher_only=all(t.startswith('Pixel Launcher ') for t in crash)
            button=find(r,'Close app')
            if not launcher_only or button is None or button.get('package')!='android' or dismissals>=2:
                raise RuntimeError('Unexpected crash or ANR on screen: '+repr(crash))
            x,y,xx,yy=map(int,re.findall(r'-?\d+',button.get('bounds')))
            adb('shell','input','tap',str((x+xx)//2),str((y+yy)//2));dismissals+=1
            time.sleep(1.5);launch_native();continue
        if deny_startup_permission(r):continue
        if find(r,preferred) is not None:return
        if rows and all(n.get('package','') in ('com.google.android.apps.nexuslauncher','com.android.launcher3','com.android.systemui') for n,_ in rows):
            crashes=adb('logcat','-b','crash','-d','-t','50')
            if 'Process: '+PKG in crashes:raise RuntimeError('The review app crashed: '+crashes[-2400:])
            if relaunches<2:
                relaunches+=1;time.sleep(1);launch_native()
        time.sleep(.5)
    raise AssertionError('Startup did not reach '+preferred+'; visible: '+str([labels(n) for n in r.iter('node') if labels(n)]))

def main():
    # Refuse to clear an installed app on a physical/user device.
    if adb('shell','getprop','ro.kernel.qemu').strip()!='1' or not adb('get-serialno').strip().startswith('emulator-'):
        raise RuntimeError('A disposable emulator is required')
    if os.environ.get('GITHUB_ACTIONS')!='true' and not a.disposable_emulator:
        raise RuntimeError('Outside CI, confirm --disposable-emulator before clearing the QA package')
    prepare_fresh_home()
    if a.only_scene:
        {'home':home_scene,'album':album_scene,'contact':contact_scene,'sticker':sticker_scene}[a.only_scene]()
        return
    home_scene()
    album_scene();tap('Back to chats')
    contact_scene();tap('Back to conversation');tap('Back to chats')
    sticker_scene()

def prepare_fresh_home():
    # This helper owns a destructive QA reset. Guard here as well as at every
    # entry point, so future callers can't reset a real phone/app accidentally.
    if adb('shell','getprop','ro.kernel.qemu').strip()!='1' or not adb('get-serialno').strip().startswith('emulator-'):
        raise RuntimeError('A disposable Android emulator is required to reset the offline QA fixture')
    wait_boot()
    assert adb('shell','pm','clear',PKG).strip()=='Success'
    launch_native()
    entry='Enter demo as Anuxeve Demo'
    startup(entry);tap(entry)
    startup('Open group Field Notes Crew')

def home_scene():
    # Runtime notification permission may be presented before or after entry.
    home=('Chats','Instant Chat','Call','Updates','Explore','Profile','Open group Field Notes Crew','Open chat with Mira Sen','Open chat with Nico Vale','View stories by Mira Sen','View stories by Nico Vale')
    snap('01-home',*home)
    tap('Call'); require('Calls')
    tap('Updates'); require('Updates needs a signed-in connection.')
    tap('Explore'); require('Find by name or @username')
    tap('Profile'); require('Anuxeve Demo','Edit profile')
    tap('Instant Chat'); require('Chats','Mira Sen')

def album_scene():
    tap('Open group Field Notes Crew')
    snap('02-album','Field Notes Crew','Album of 3 photos','3 thumbnails loaded','Open message tools','Camera','Record voice message')
    if a.expect_isolated_room:
        r=ET.parse(a.output/'02-album.xml').getroot()
        hidden=[t for t in ('Search chats and messages','Create photo update','Open group Field Notes Crew',
            'Open chat with Sana Noor','Open chat with Lena Ray','Open chat with Mira Sen','Open chat with Nico Vale') if find(r,t) is not None]
        if hidden:raise AssertionError('Covered inbox actions exposed through the room: '+str(hidden))
        if find(r,'Open group information for Field Notes Crew') is None or find(r,'Back to chats') is None:
            raise AssertionError('The actual room header or Back target was obscured')
        checks.append('Visible group room owns traversal; covered inbox actions absent and the album reports three decoded thumbnail successes.')
    if a.expect_tail_avatar:
        root=require('Album of 3 photos','Mira Sen profile photo','We can use my dad’s van.')
        def rect(n):return tuple(map(int,re.findall(r'-?\d+',n.get('bounds',''))))
        x,y,xx,yy=rect(find(root,'Album of 3 photos'))
        anchored=False
        for n in root.iter('node'):
            if 'Mira Sen profile photo' not in labels(n):continue
            ax,ay,axx,ayy=rect(n)
            if axx<=x and 0<=yy-ayy<=(yy-y)*.13 and ayy-ay>0:anchored=True
        if not anchored:raise AssertionError('Expected the actual incoming author avatar at the lower left of the album')
        checks.append('One same-author text→album rail; verified sender avatar bounds at end of fan.')
    tap('Album of 3 photos')
    r=require('Shared photo')
    if find(r,'Album of 3 photos') is not None:raise AssertionError('Group album did not expand')
    # Native row keys stay intact; scroll the real river to the first member
    # if expanding three photos moved its Collapse control out of the viewport.
    for _ in range(3):
        current=screen()
        if find(current,'Collapse 3 photos') is not None:break
        panes=[n for n in current.iter('node') if n.get('scrollable')=='true' and n.get('package')==PKG]
        if not panes:break
        def bounds(n): return tuple(map(int,re.findall(r'-?\d+',n.get('bounds',''))))
        viewport=max((bounds(n) for n in panes),key=lambda r:(r[2]-r[0])*(r[3]-r[1]))
        x,y,xx,yy=viewport; mid=str((x+xx)//2)
        adb('shell','input','swipe',mid,str(y+(yy-y)//3),mid,str(y+(yy-y)*4//5),'380')
    tap('Collapse 3 photos')
    require('Album of 3 photos','3 thumbnails loaded')

def contact_scene():
    tap('Open chat with Mira Sen');require('Open message tools');tap('Open contact profile for Mira Sen')
    snap('03-contact','Mira Sen','@mira.sen','Messages: 9','Groups: 1','Spaces: 1','Media and photos','Open shared photo','Media visibility','Bookmarked')
    if a.expect_isolated_contact:
        contact=require('Media and photos','@mira.sen','Back to conversation')
        covered=[s for s in ('Open chat with Mira Sen','Open contact profile for Mira Sen','Back to chats','Open message tools','Chats') if find(contact,s) is not None]
        if covered:raise AssertionError('Covered routes visible to accessibility: '+str(covered))
        checks.append('DM contact owns accessibility; retained room and chats have no exposed actions.')
    tap('Media visibility');require('Any network','Unmetered','Manual')
    tap('Media visibility')

def inspect_sticker_context():
    # Only the genuine initial device frame is evidence of initial visibility.
    # A temporary, bounded scroll can distinguish offscreen media from an
    # absent/unverified image. It never adds the scrolled result to that frame.
    first=ET.parse(a.output/'04-sticker.xml').getroot()
    def rect(n):return tuple(map(int,re.findall(r'-?\d+',n.get('bounds',''))))
    def present(r):
        if find(r,'Load earlier messages') is not None:
            raise AssertionError('Finite fixture falsely offers more native history')
        return [list(rect(n)) for n in r.iter('node') if 'Shared photo' in labels(n)
                and n.get('package')==PKG and rect(n)[3]>rect(n)[1]]
    seen=present(first)
    observation={'initial':'visible' if seen else 'not-visible','initialBoundsPx':seen}
    snapshots['04-sticker']['receivedContextPhoto']=observation
    if seen:return
    # The inbox is still composed behind a room. Use the actual sticker's
    # scrollable ancestor only; do not drive an unidentified background list.
    parents={child:node for node in first.iter() for child in node}
    pane=find(first,'Sticker: paw')
    while pane is not None and not (pane.get('scrollable')=='true' and pane.get('package')==PKG):
        pane=parents.get(pane)
    if pane is None:
        observation['earlierScroll']='not verified; no identified message list';return
    x,y,xx,yy=rect(pane);cx=str((x+xx)//2);hi=str(round(y+(yy-y)*.24));lo=str(round(y+(yy-y)*.72))
    count=0
    try:
        for _ in range(2):
            adb('shell','input','swipe',cx,hi,cx,lo,'350');time.sleep(.3);count+=1
            r=screen();later=present(r)
            if later:
                observation.update(earlierScroll='revealed earlier in same room; cropped from initial viewport',earlierBoundsPx=later)
                return
        observation['earlierScroll']='not verified in bounded scroll'
    finally:
        for _ in range(count):adb('shell','input','swipe',cx,lo,cx,hi,'350');time.sleep(.25)

def sticker_scene():
    tap('Open chat with Nico Vale')
    snap('04-sticker','Nico Vale','Sticker: paw','Only if you pick the place.','Perfect, let\'s risk it.','Open message tools','Camera','Record voice message')
    if a.expect_sticker_context:inspect_sticker_context()
    # Exercise both actual composer modes; don't send, record or take a photo.
    tap('Message');adb('shell','input','text','draft');require('Send message')
    for _ in range(5): adb('shell','input','keyevent','KEYCODE_DEL')
    require('Record voice message')
    if 'mInputShown=true' in adb('shell','dumpsys','input_method'): back()
    tap('Open message tools');expose_scroll_target('Sticker','Close attachments');tap('Sticker');require('Stamps','Nature')
    tap('Nature');require('Send paw stamp from Nature')

def command():
    global a
    p=argparse.ArgumentParser()
    p.add_argument('--output',type=pathlib.Path,required=True)
    p.add_argument('--disposable-emulator',action='store_true',help='Confirm the selected emulator is disposable outside Actions')
    p.add_argument('--expect-clear-draft',action='store_true',help='Require no saved-choice error in the enrolled local draft fixture')
    p.add_argument('--expect-isolated-room',action='store_true',help='Require the opaque group room to own accessibility without hidden inbox actions')
    p.add_argument('--expect-isolated-contact',action='store_true',help='Assert no covered room or inbox targets are exposed to contact traversal')
    p.add_argument('--expect-tail-avatar',action='store_true',help='Check exact sender avatar position against an actual same-author album')
    p.add_argument('--expect-sticker-context',action='store_true',help='Reject false history paging; report actual prior photo visibility without fabricating a viewport match')
    p.add_argument('--only-scene',choices=('home','album','contact','sticker'),help='Run and label just one independently reachable scene; never full acceptance')
    a=p.parse_args();a.output.mkdir(parents=True,exist_ok=True)
    try:
        main()
        missing=[k for k,v in snapshots.items() if v.get('captureStatus')!='captured']
        if a.expect_clear_draft and draft_warnings:raise AssertionError('Unresolved interactive draft in seeded clean room: '+str(draft_warnings))
        if missing:
            status='interactions-passed-incomplete-captures'
            raise RuntimeError('Completed interactions. Missing genuine device captures: '+str(missing))
        status='passed-selected-scene' if a.only_scene else 'passed'
    except Exception:
        # Capture each diagnostic independently. A broken accessibility service or
        # secure screenshot must not erase the other evidence.
        for filename,read in [('failure.png',lambda:adb('exec-out','screencap','-p',binary=True)),
                              ('failure.xml',lambda:ET.tostring(screen(timeout=10))),
                              ('failure-activity.txt',lambda:adb('shell','dumpsys','activity','activities').encode()),
                              ('failure-crash-log.txt',lambda:adb('logcat','-b','crash','-d','-t','200').encode())]:
            try: (a.output/filename).write_bytes(read())
            except Exception:pass
        if locals().get('status')!='interactions-passed-incomplete-captures':status='failed'
        raise
    finally:
        (a.output/'review.json').write_text(json.dumps({'scope':a.only_scene or 'all-four-scenes','status':locals().get('status','failed'),'snapshots':snapshots,'draftWarningScenes':draft_warnings,'assertions':checks},indent=2))

if __name__=="__main__": command()
