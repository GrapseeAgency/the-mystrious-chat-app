#!/usr/bin/env python3
"""Seed one signed archive row in a strictly opt-in synthetic simulator inventory."""
from pathlib import Path
import hashlib
p=Path('apps/ios/Pulse/Core/Support/PulseReferenceFixture.swift')
b=p.read_bytes()
assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()=='f024837bf35e2cef16267367ffe6a9e5bc9e4959'
s=b.decode()
needle='        if index == 0 { room["pinnedAt"] = at(1) }'
assert s.count(needle)==1 and '#if DEBUG && targetEnvironment(simulator)' in s
p.write_text(s.replace(needle,needle+'''
        if id=="reference-quiet-room",ProcessInfo.processInfo.environment["PULSE_SCREEN_INVENTORY"]=="1" {
            room["archivedAt"]=at(-80)
        }'''))
