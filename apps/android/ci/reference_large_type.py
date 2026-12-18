#!/usr/bin/env python3
"""A bounded accessibility smoke check, *not* a WCAG or all-viewport audit.
For a disposable Android emulator with the source-only offline QA APK installed.
Temporary display/font overrides are restored, even if an assertion fails.
"""
import argparse,itertools,json,os,pathlib,re,time,xml.etree.ElementTree as ET
import reference_review as rr

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=pathlib.Path,required=True)
    parser.add_argument('--disposable-emulator',action='store_true',help='Confirm the selected emulator is disposable outside Actions')
    parser.add_argument('--fresh-fixture',action='store_true',help='Reset only the disposable offline QA package, sign in normally, and navigate from real Chats')
    parser.add_argument('--profile-only',action='store_true',help='Separate fresh narrow run: detached Profile directly from Inbox, then Back to Chats; no preceding DM')
    args=parser.parse_args()
    if args.profile_only and not args.fresh_fixture:parser.error('--profile-only requires --fresh-fixture')
    if os.environ.get('GITHUB_ACTIONS')!='true' and not args.disposable_emulator:
        raise RuntimeError('Outside CI, confirm --disposable-emulator before display changes')
    out=args.output;out.mkdir(parents=True,exist_ok=True)
    if rr.adb('shell','getprop','ro.kernel.qemu').strip()!='1' or not rr.adb('get-serialno').strip().startswith('emulator-'):
        raise RuntimeError('Refusing to modify display settings outside a disposable emulator')
    package=rr.adb('shell','dumpsys','package',rr.PKG)
    if rr.PKG not in package or 'android.permission.INTERNET: granted=true' in package:
        raise RuntimeError('Expected the INTERNET-less offline review package')
    rr.wait_boot()
    size_info=rr.adb('shell','wm','size').strip()
    saved_override=re.search(r'Override size:\s*(\d+x\d+)',size_info)
    previous_size=saved_override.group(1) if saved_override else 'reset'
    dpi=int(re.findall(r'\d+',rr.adb('shell','wm','density'))[-1])
    previous_font=rr.adb('shell','settings','get','system','font_scale').strip()
    dp=dpi/160.0
    report={'intendedWidthDp':340,'fontScale':1.2,'dpi':dpi,'states':{},'status':'failed',
        'scope':('Independent 340dp/1.2x direct Inbox→Profile→Inbox, without visiting a room' if args.profile_only
            else 'Actual tab and composer actions at one narrow viewport; not comprehensive accessibility coverage.')}
    def capture(name,r):
        (out/(name+'.xml')).write_bytes(ET.tostring(r))
        (out/(name+'.png')).write_bytes(rr.adb('exec-out','screencap','-p',binary=True))
    def rect(n):return tuple(map(int,re.findall(r'-?\d+',n.get('bounds'))))
    def hit_rects(r,names):
        parents={c:p for p in r.iter() for c in p}
        results={}
        for name in names:
            candidates=[]
            for n in r.iter('node'):
                if name not in rr.labels(n):continue
                cur=n
                # Android intentionally exposes an already-selected tab as a
                # focusable selected region but not as a redundant click action.
                while cur is not None and not (cur.get('clickable')=='true' or
                        (name in ('Instant Chat','Call','Updates','Explore','Profile') and
                        cur.get('selected')=='true' and cur.get('focusable')=='true')):
                    cur=parents.get(cur)
                if cur is None:continue
                bounds=rect(cur);x,y,xx,yy=bounds
                if xx>x and yy>y:candidates.append(bounds)
            if not candidates:raise AssertionError('No clickable hit region for '+name)
            # The bottom dock or composer is the lowest matching action.
            results[name]=max(candidates,key=lambda b:(b[1],-(b[2]-b[0])*(b[3]-b[1])))
        for na,nb in itertools.combinations(names,2):
            a,b=results[na],results[nb]
            overlap_x=min(a[2],b[2])-max(a[0],b[0]);overlap_y=min(a[3],b[3])-max(a[1],b[1])
            if overlap_x>2 and overlap_y>2:raise AssertionError('Overlapping targets: '+na+' / '+nb+str((a,b)))
        for name,(x,y,xx,yy) in results.items():
            if min(xx-x,yy-y)/dp<42:raise AssertionError('Target <42dp: '+name+' '+str((x,y,xx,yy)))
        return results
    try:
        rr.adb('shell','wm','size',f'{round(340*dp)}x{round(780*dp)}')
        rr.adb('shell','settings','put','system','font_scale','1.2')
        if args.fresh_fixture:
            rr.prepare_fresh_home()
        else:
            rr.adb('shell','am','force-stop',rr.PKG)
            rr.adb('shell','am','start','-n',rr.PKG+'/app.pulse.android.MainActivity')
            for _ in range(10):
                r=rr.screen()
                if rr.deny_startup_permission(r):continue
                if rr.find(r,'Open group Field Notes Crew') is not None:break
                if rr.find(r,'Enter demo as Anuxeve Demo') is not None:rr.tap('Enter demo as Anuxeve Demo')
                elif rr.find(r,'Instant Chat') is not None:rr.tap('Instant Chat')
                elif rr.find(r,'Back to chats') is not None:rr.tap('Back to chats')
                else:time.sleep(.6)
        dock=['Instant Chat','Call','Updates','Explore','Profile']
        r=rr.require('Open group Field Notes Crew',*dock)
        if args.profile_only:
            # Do not issue an unvalidated screenshot on this separate path.
            # rr.snap writes a PNG only after decoding a nonblank native frame.
            (out/'profile-entry-home.xml').write_bytes(ET.tostring(r))
            report['states']['home']=hit_rects(r,dock)
            rr.tap('Profile');rr.a=args
            rr.snap('narrow-profile','Anuxeve Demo','Edit profile','Instant Chat')
            proof=rr.snapshots['narrow-profile']
            report['states']['profile']={'accountAndEditVerified':True,'captureStatus':proof['captureStatus'],
                'sha256':proof.get('sha256'),'width':proof.get('width'),'height':proof.get('height')}
            rr.tap('Instant Chat');returned=rr.require('Chats','Open group Field Notes Crew','Open chat with Mira Sen')
            (out/'profile-returned-home.xml').write_bytes(ET.tostring(returned))
            report['states']['returnedToInbox']=True
            if proof['captureStatus']!='captured':raise RuntimeError('Real Profile opened and returned; native profile capture unavailable')
            report['status']='passed-direct-profile-only'
            return
        capture('narrow-home',r)
        report['states']['home']=hit_rects(r,dock)
        rr.tap('Open chat with Nico Vale')
        actions=['Open message tools','Camera','Record voice message']
        r=rr.require('Message',*actions);capture('narrow-composer',r)
        report['states']['composer']=hit_rects(r,actions)
        rr.tap('Open message tools');rr.require('Close attachments');rr.tap('Close attachments')
        rr.require('Open message tools','Camera','Record voice message')
        report['states']['composer-tray']='opened and closed'
        # Profile is independent of sizing the dock and composer. Preserve the
        # latter evidence even if an emulator disappears in the former.
        rr.tap('Back to chats');rr.tap('Profile');rr.require('Anuxeve Demo','Edit profile')
        report['states']['profile']='opened via detached dock button'
        report['status']='passed'
    except Exception:
        try:
            if args.profile_only:(out/'profile-failure.xml').write_bytes(ET.tostring(rr.screen(timeout=8)))
            else:capture('failure',rr.screen())
        except Exception:pass
        raise
    finally:
        try:
            rr.adb('shell','wm','size',previous_size)
            if previous_font=='null':rr.adb('shell','settings','delete','system','font_scale')
            else:rr.adb('shell','settings','put','system','font_scale',previous_font)
        finally:(out/('direct-narrow-profile.json' if args.profile_only else 'large-type.json')).write_text(json.dumps(report,indent=2))
if __name__=='__main__':main()
