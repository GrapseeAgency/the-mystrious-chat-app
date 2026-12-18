#!/usr/bin/env python3
"""Deliberate no-grant check of the two actual media controls. NOT hardware QA."""
import argparse,json,os,pathlib,re,time,xml.etree.ElementTree as ET
import reference_review as rr

def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=pathlib.Path,required=True)
    p.add_argument('--disposable-emulator',action='store_true')
    args=p.parse_args();out=args.output;out.mkdir(parents=True,exist_ok=True)
    if os.environ.get('GITHUB_ACTIONS')!='true' and not args.disposable_emulator:raise RuntimeError('Disposable-emulator confirmation required')
    if rr.adb('shell','getprop','ro.kernel.qemu').strip()!='1' or not rr.adb('get-serialno').strip().startswith('emulator-'):
        raise RuntimeError('Never drive these controls on physical devices')
    def denied():
        d=rr.adb('shell','dumpsys','package',rr.PKG)
        if 'Package ['+rr.PKG+']' not in d or 'android.permission.INTERNET' in d:
            raise RuntimeError('Refusing to interact outside the known no-network preview')
        for permission in ('CAMERA','RECORD_AUDIO'):
            states=re.findall(r'^\s*android\.permission\.'+permission+r':\s*granted=(true|false)',d,re.M)
            if set(states)!={'false'}:raise RuntimeError(permission+' is not provably denied')
    report={'scope':'Offline native control feedback only; no hardware permission, capture, recording or sending.',
            'status':'failed','controls':{}}
    try:
        rr.prepare_fresh_home();denied();rr.tap('Open chat with Nico Vale');rr.require('Open message tools','Camera','Record voice message')
        for key,target,notice in [('camera','Camera','Camera isn’t available in this offline preview.'),
              ('mic','Record voice message','Voice notes aren’t available in this offline preview.')]:
            denied();rr.tap(target);end=time.monotonic()+25;found=False
            while time.monotonic()<end:
                r=rr.screen(timeout=8)
                if rr.deny_startup_permission(r):
                    report['controls'][key]='Unexpected OS permission request: denied without capture'
                    raise AssertionError(report['controls'][key])
                if any(n.get('package') not in (None,'',rr.PKG,'com.android.systemui') for n in r.iter('node')):
                    rr.back();raise AssertionError('Unexpected external surface; returned without interacting with it')
                if rr.find(r,notice) is not None and rr.find(r,'Dismiss') is not None:
                    found=True;break
                time.sleep(.25)
            if not found:raise AssertionError('No truthful offline limitation observed for '+key)
            (out/(key+'.xml')).write_bytes(ET.tostring(r))
            report['controls'][key]=notice
            rr.tap('Dismiss');rr.require('Open message tools','Camera','Record voice message');denied()
        report['status']='passed-offline-feedback'
    finally:(out/'offline-media.json').write_text(json.dumps(report,indent=2))
if __name__=='__main__':main()
