#!/usr/bin/env python3
"""Prepare only the simulator HTTP fixture, never a production view or persistent data."""
from pathlib import Path
import hashlib
p=Path('apps/ios/Pulse/Core/Support/PulseUpdatesFixture.swift')
b=p.read_bytes()
assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()=='cf62201e1acbd11f6464a8c39dc7331c7951f0a7'
s=b.decode()
def after(needle,extra):
    global s
    assert s.count(needle)==1
    s=s.replace(needle,needle+extra)
after('store.replies[root]=["updates-qa-one"]','''
        if ProcessInfo.processInfo.environment["PULSE_SCREEN_INVENTORY"]=="1" {
            var pair=note("inventory-two-skies","Two colors, two skies.",author:"reference-nora",name:"Nora Reed")
            pair["media"]=[["id":"inventory-indigo","mime":"image/jpeg","description":"Indigo morning sky","hasPoster":false],
                            ["id":"inventory-rose","mime":"image/jpeg","description":"Rose evening sky","hasPoster":false]]
            store.rows["inventory-two-skies"]=pair;store.order.insert("inventory-two-skies",at:1)
        }''')
after('let path=Array(segments.dropFirst(3)),verb=request.httpMethod ?? "GET",missing=json(["error":"No synthetic Updates route"],404)','''
            if ProcessInfo.processInfo.environment["PULSE_SCREEN_INVENTORY"]=="1",verb=="GET",path.count==2,path[0]=="media",
               let index=["inventory-indigo":3,"inventory-rose":4][path[1]],
               let text=ProcessInfo.processInfo.environment["PULSE_REFERENCE_IMAGE_"+String(index)],let jpeg=Data(base64Encoded:text) {
                return PulseReferenceFixture.Response(headers:["Content-Type":"image/jpeg","Cache-Control":"no-store",
                    "Content-Length":String(jpeg.count),"X-Anuxeve-Update-Media":path[1],"X-Anuxeve-Update-Viewer":owner,
                    "X-Anuxeve-Update-Variant":"original"],data:jpeg)
            }''')
assert s.startswith('#if DEBUG && targetEnvironment(simulator)')
p.write_text(s)
