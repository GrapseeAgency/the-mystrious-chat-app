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
after('let path=Array(segments.dropFirst(3)),verb=request.httpMethod ?? "GET",missing=json(["error":"No synthetic Updates route"],404)','''
            if ProcessInfo.processInfo.environment["PULSE_SCREEN_INVENTORY"]=="1" {
                let author:Row=["id":"reference-maya","name":"Maya Chen"]
                let other:Row=["id":"reference-nora","name":"Nora Reed"]
                let topics:[Row]=[["id":"art","label":"Art"],["id":"nature","label":"Nature"],["id":"photography","label":"Photography"]]
                let stamp="2026-12-18T10:30:00Z"
                let tracked="updates-qa-small"
                let syntheticCase:Row=["postId":"held-inventory-one","holdVersion":"1","held":true,"status":"eligible","heldAt":stamp]
                if verb=="GET",path==["interests"] {return json(["review":["viewerId":owner,"revision":1,"topics":["photography"]] as Row,"catalog":topics])}
                if verb=="GET",path==["topics"] {return json(["viewerId":owner,"catalog":topics])}
                if verb=="GET",path==["preferences"] {return json(["viewerId":owner,"revision":2,"languages":["en"],"learnFromActivity":true,"recordFeedImpressions":false,"sharePublicFollowsForDiscovery":false,"canSharePublicFollows":true])}
                if verb=="GET",path==["following"] || path==["mutes"] {
                    let follow=path==["following"]
                    return json(["viewerId":owner,"relationship":follow ? "following":"mute","revision":1,"items":[["authorId":follow ? "reference-maya":"reference-nora","profile":follow ? author:other] as Row]])
                }
                if verb=="GET",path==["following","reference-maya"],query["post"]==root,query["role"]=="author" {
                    let proof:Row=["viewerId":owner,"authorId":"reference-maya","postId":root,"role":"author","relationship":"following","enabled":true,"revision":1]
                    return json(["review":proof,"author":author])
                }
                if verb=="GET",path==["activity"] {
                    let event:Row=["eventId":"inventory-event-one","subjectId":tracked,"kind":"reply","createdAt":stamp,"actor":other]
                    return json(["viewerId":owner,"unreadOnly":query["unread"]=="true","items":[event]])
                }
                if verb=="GET",path==["activity","inventory-event-one"],let subject=row(tracked) {
                    return json(["viewerId":owner,"subjectId":tracked,"eventId":"inventory-event-one","subject":subject,"event":note("inventory-event-one","The light shifted so quickly.",author:"reference-nora",name:"Nora Reed",kind:"reply",parent:tracked)])
                }
                if verb=="POST",path==["reports","history"],let b=body(request),b["cursor"] as? String=="",b["afterPostId"] as? String==""{
                    return json(["viewerId":owner,"requestedCursor":"","requestedAfter":"","items":[["postId":"inventory-receipt-one","status":"reviewed","submittedAt":stamp,"reviewedAt":"2026-12-19T09:45:00Z"] as Row]])
                }
                if verb=="GET",path==["moderation"],let scope=query["scope"],["active","submitted"].contains(scope) {
                    return json(["viewerId":owner,"scope":scope,"requestedCursor":"","items":scope=="active" ? [syntheticCase]:[]])
                }
                if verb=="GET",path==["posts","held-inventory-one","appeal","1"] {return json(["viewerId":owner,"item":syntheticCase])}
                if verb=="GET",path==["posts",tracked,"text"],let subject=row(tracked),let message=subject["body"] as? String {
                    return json(["viewerId":owner,"postId":tracked,"revision":1,"body":message,"media":[]])
                }
                if verb=="GET",path==["draft"] {
                    let draft:Row=["body":"A note on the afternoon light.","audience":"connections","language":"en","topics":["photography"],"media":[]]
                    return json(["viewerId":owner,"revision":2,"draft":draft,"unavailableMediaIds":[]])
                }
            }''')
after('let path=Array(segments.dropFirst(3)),verb=request.httpMethod ?? "GET",missing=json(["error":"No synthetic Updates route"],404)','\n            if ProcessInfo.processInfo.environment["PULSE_SCREEN_INVENTORY"]=="1",verb=="POST",\n               (path==["search","review"] || path==["trends","review"]),let b=body(request),\n               let requestId=b["requestId"] as? String,UUID(uuidString:requestId) != nil,\n               b["cursor"] as? String=="",let open=b["openId"] as? String {\n                let valleyID="inventory-public-valley",studioID="inventory-public-studio"\n                var valley=note(valleyID,"The last light found the valley before we did.",author:"inventory-public-mira",name:"Mira Sen")\n                valley["audience"]="public";valley["language"]="en";valley["topics"]=["nature"]\n                valley["media"]=[["id":picture,"mime":"image/jpeg","description":"Valley after dusk","hasPoster":false]]\n                var studio=note(studioID,"Two frames from the walk to the studio.",author:"inventory-public-nico",name:"Nico Vale")\n                studio["audience"]="public";studio["language"]="en";studio["topics"]=["nature","art"]\n                studio["media"]=[["id":"inventory-indigo","mime":"image/jpeg","description":"Street at dawn","hasPoster":false],\n                                 ["id":"inventory-rose","mime":"image/jpeg","description":"Dune shadows","hasPoster":false]]\n                let universe=[valley,studio]\n                var reply:Row=["viewerId":owner,"requestId":requestId,"requestedCursor":"","openId":open]\n                if path==["search","review"] {\n                    guard let q=b["query"] as? String, q==q.trimmingCharacters(in:.whitespacesAndNewlines),\n                          (2...100).contains(q.unicodeScalars.count) else{return missing}\n                    let matches=universe.filter{($0["body"] as? String ?? "").localizedCaseInsensitiveContains(q)}\n                    let exact=matches.filter{open.isEmpty || $0["id"] as? String==open}\n                    guard open.isEmpty || exact.count==1 else{return missing}\n                    reply["items"]=exact\n                } else {\n                    guard let lang=b["language"] as? String,let topic=b["topic"] as? String,\n                          ["","en"].contains(lang),["","nature","art"].contains(topic),\n                          !topic.isEmpty || open.isEmpty else{return missing}\n                    reply["language"]=lang;reply["topic"]=topic\n                    let topics:[Row]=[["topic":"nature","label":"Nature"],["topic":"art","label":"Art"]]\n                    reply["topics"]=topics.filter{topic.isEmpty || $0["topic"] as? String==topic}\n                    let exact=universe.filter{!topic.isEmpty && ($0["topics"] as? [String] ?? []).contains(topic)\n                                              && (open.isEmpty || $0["id"] as? String==open)}\n                    guard open.isEmpty || exact.count==1 else{return missing}\n                    reply["items"]=exact\n                }\n                return json(reply)\n            }')
assert s.startswith('#if DEBUG && targetEnvironment(simulator)')
p.write_text(s)
