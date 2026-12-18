#!/usr/bin/env python3
"""Walk the actual native Android app using a disposable offline QA install (no server)."""
import argparse, hashlib, json, pathlib, re, subprocess, time, xml.etree.ElementTree as ET
p=argparse.ArgumentParser()
p.add_argument('--output',type=pathlib.Path,required=True)
a=p.parse_args(); a.output.mkdir(parents=True,exist_ok=True)
PKG='app.pulse.chat.demo.debug'
checks=[]; snapshots={}
def adb(*args,binary=False):
    out=subprocess.check_output(['adb',*args],timeout=35)
    return out if binary else out.decode(errors='replace')
def screen():
    target='/sdcard/window.xml'
    adb('shell','uiautomator','dump',target)
    return ET.fromstring(adb('exec-out','cat',target))
def labels(n):
    return [v.strip() for key in ('text','content-desc') for v in n.attrib.get(key,'').split('\n') if v.strip()]
def find(root,label):
    hits=[n for n in root.iter('node') if label in labels(n)]
    # Prefer an independently exposed target before a merged container.
    return next((n for n in hits if n.get('clickable')=='true'),hits[0] if hits else None)
def require(*labels_,timeout=56):
    end=time.monotonic()+timeout
    while time.monotonic()<end:
        try:r=screen()
        except (subprocess.SubprocessError,ET.ParseError): time.sleep(1);continue
        if all(find(r,s) is not None for s in labels_):
            checks.extend(labels_);return r
        time.sleep(.4)
    raise AssertionError('Missing '+repr(labels_)+'; visible: '+str([labels(n) for n in r.iter('node') if labels(n)]))
def tap(s):
    n=find(require(s),s)
    x,y,xx,yy=map(int,re.findall(r'-?\d+',n.get('bounds','')))
    if xx<=x or yy<=y:raise AssertionError('Offscreen '+s)
    adb('shell','input','tap',str((xx+x)//2),str((yy+y)//2));time.sleep(.6)
def snap(name, *assertions):
    r=require(*assertions)
    time.sleep(.7)
    data=adb('exec-out','screencap','-p',binary=True)
    assert data[:8]==b'\x89PNG\r\n\x1a\n'
    import struct,zlib
    pos=8; blobs=[]
    while pos<len(data):
        size=struct.unpack('>I',data[pos:pos+4])[0];typ=data[pos+4:pos+8]
        if typ==b'IDAT': blobs.append(data[pos+8:pos+8+size])
        pos+=size+12
    # Explicitly reject SECURE/black or otherwise blank/unrendered captures.
    if len(set(zlib.decompress(b''.join(blobs))))<48 or len(data)<18000:raise AssertionError('Blank evidence '+name)
    (a.output/(name+'.png')).write_bytes(data)
    (a.output/(name+'.xml')).write_bytes(ET.tostring(r))
    snapshots[name]={'sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data)}
def back():
    adb('shell','input','keyevent','4');time.sleep(.6)
def main():
    # Clean only the dedicated synthetic package on the disposable CI emulator.
    assert adb('shell','pm','clear',PKG).strip()=='Success'
    adb('shell','am','start','-n',PKG+'/app.pulse.android.MainActivity')
    # Android 13+ posts a local notification permission prompt on some system images.
    for _ in range(18):
        r=screen()
        entry='Enter demo as Anuxeve Demo'
        if find(r,entry) is not None: break
        for permission in ("Don’t allow", "Don't allow", "Deny", "Allow"):
            if find(r,permission) is not None: tap(permission);break
        time.sleep(.5)
    tap(entry)
    for _ in range(15):
        r=screen()
        if find(r,'Mira Sen') is not None: break
        for permission in ("Don’t allow", "Don't allow", "Deny", "Allow"):
            if find(r,permission) is not None: tap(permission);break
        time.sleep(.5)
    # Runtime notification permission may be presented before or after entry.
    home=('Chats','Instant Chat','Call','Updates','Explore','Profile','Mira Sen','Nico Vale')
    snap('01-home',*home)
    tap('Call'); require('Calls')
    tap('Updates'); require('Updates needs a signed-in connection.')
    tap('Explore'); require('Find by name or @username')
    tap('Profile'); require('Anuxeve Demo','Edit profile')
    tap('Instant Chat'); require('Chats','Mira Sen')
    tap('Mira Sen')
    snap('02-album','Mira Sen','+2 photos','Shared photo','Open message tools','Camera','Record voice message')
    tap('Mira Sen')
    snap('03-contact','Mira Sen','@mira.sen','Messages: 9','Groups: 1','Spaces: 1','Media and photos','Open shared photo','Media visibility','Bookmarked')
    tap('Media visibility');require('Any network','Unmetered','Manual')
    tap('Media visibility')
    tap('Back to conversation');tap('+2 photos')
    r=require('Shared photo')
    if find(r,'+2 photos') is not None:raise AssertionError('Album did not expand')
    tap('Back to chats');tap('Nico Vale')
    snap('04-sticker','Nico Vale','Sticker: paw','Only if you pick the place.','Perfect, let\'s risk it.','Open message tools','Camera','Record voice message')
    tap('Open message tools');require('Sticker');tap('Sticker');require('Stamps','Nature')
    tap('Nature');require('Send paw stamp from Nature')
try:
    main();status='passed'
except Exception:
    try:
        (a.output/'failure.xml').write_bytes(ET.tostring(screen()))
        (a.output/'failure.png').write_bytes(adb('exec-out','screencap','-p',binary=True))
    except Exception:pass
    status='failed';raise
finally:
    (a.output/'review.json').write_text(json.dumps({'status':locals().get('status','failed'),'snapshots':snapshots,'assertions':checks},indent=2))
