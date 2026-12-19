#if DEBUG && targetEnvironment(simulator)
import Foundation

/// In-process REST fixture for running the normal Updates UI on the simulator.
/// Requires the reference-only launch flag, the simulator-only session, and
/// the Updates test flag; the production service and real accounts aren't used.
enum PulseUpdatesFixture {
    static var enabled:Bool {PulseReferenceFixture.enabled && ProcessInfo.processInfo.environment["PULSE_UPDATES_QA"]=="1"}
    private typealias Row=[String:Any]
    private final class Store:@unchecked Sendable {
        let lock=NSLock()
        var likes=Set<String>(),rows:[String:Row]=[:],order:[String]=[],replies:[String:[String]]=[:]
        var receipts:[String:Row]=[:]
        func read<T>(_ body:()->T)->T {lock.lock();defer{lock.unlock()};return body()}
    }
    private static let store=Store()
    static let root="updates-qa-garden", picture="updates-qa-sea"
    private static func note(_ id:String,_ body:String,author:String,name:String,kind:String="post",parent:String?=nil)->Row{
        var row:Row=["id":id,"kind":kind,"author":["id":author,"name":name],"audience":"connections",
                     "createdAt":"2026-12-18T10:30:00Z","body":body,"nodded":false,"saved":false,"media":[],"originalUnavailable":false]
        if let parent{row["parentId"]=parent};return row
    }
    private static func seed(_ owner:String){
        guard store.rows[root]==nil else{return}
        var first=note(root,"The last blue patch before evening.",author:"reference-maya",name:"Maya Chen")
        first["media"]=[["id":picture,"mime":"image/jpeg","description":"Sunlit coastal path","hasPoster":false]]
        let second=note("updates-qa-small","Two things I want to remember about today.",author:owner,name:"Sam Rivera")
        let reply=note("updates-qa-one","That light was worth waiting for.",author:"reference-nora",name:"Nora Reed",kind:"reply",parent:root)
        store.rows=[root:first,"updates-qa-small":second,"updates-qa-one":reply];store.order=[root,"updates-qa-small"];store.replies[root]=["updates-qa-one"]
    }
    private static func row(_ id:String)->Row? {
        guard var found=store.rows[id] else{return nil}
        found["nodded"]=store.likes.contains(id);return found
    }
    private static func body(_ request:URLRequest)->Row? {
        var data=request.httpBody
        if data==nil,let stream=request.httpBodyStream{
            stream.open();defer{stream.close()};var buffer=[UInt8](repeating:0,count:4096),read=Data()
            while read.count<=32768 {
                let count=stream.read(&buffer,maxLength:buffer.count)
                guard count>=0 else{return nil};if count==0{break};read.append(contentsOf:buffer.prefix(count))
            }
            data=read
        }
        guard let data,data.count<=32768 else{return nil}
        return (try? JSONSerialization.jsonObject(with:data)) as? Row
    }
    private static func json(_ row:Row,_ status:Int=200)->PulseReferenceFixture.Response {
        PulseReferenceFixture.Response(status:status,headers:["Content-Type":"application/json","Cache-Control":"no-store"],
            data:(try? JSONSerialization.data(withJSONObject:row,options:[.sortedKeys])) ?? Data())
    }
    /// The existing reference protocol already verified its simulator-only auth
    /// before entering here. The synthetic media follows the normal viewer/variant receipt.
    static func response(_ request:URLRequest,_ segments:[String],query:[String:String],owner:String,image:Data?)->PulseReferenceFixture.Response? {
        guard enabled,segments.starts(with:["api","v2","updates"]),owner=="reference-owner" else{return nil}
        return store.read{
            seed(owner)
            let path=Array(segments.dropFirst(3)),verb=request.httpMethod ?? "GET",missing=json(["error":"No synthetic Updates route"],404)
            if verb=="GET",path==["feed"] {
                guard let mode=query["mode"],["for-you","following","saved"].contains(mode) else{return missing}
                var out:Row=["viewerId":owner,"mode":mode,"items":mode=="saved" ? [] : store.order.compactMap(row)]
                if mode=="for-you"{out["snapshot"]="updates-qa-window"}
                if let a=query["anchor"],let i=store.order.firstIndex(of:a){out["anchorId"]=a;out["anchorIndex"]=i}
                return json(out)
            }
            if verb=="GET",path==["feed","freshness"] {return json(["viewerId":owner,"head":query["head"] ?? "","count":0,"hasMore":false])}
            if verb=="GET",path==["media",picture],let image {return PulseReferenceFixture.Response(headers:["Content-Type":"image/jpeg","Cache-Control":"no-store","Content-Length":String(image.count),"X-Anuxeve-Update-Media":picture,"X-Anuxeve-Update-Viewer":owner,"X-Anuxeve-Update-Variant":"original"],data:image)}
            if verb=="GET",path.count==2,path[0]=="publication-receipts" {return json(["viewerId":owner,"clientId":path[1],"state":store.receipts[path[1]]==nil ? "notObserved":"committed"])}
            if verb=="GET",path.count==2,path[0]=="posts",let result=row(path[1]){return json(result)}
            if verb=="GET",path.count==3,path[0]=="posts",path[2]=="discussion",let parent=row(path[1]),let kind=parent["kind"] as? String,["post","quote"].contains(kind),let text=parent["body"] as? String {
                var header=parent;header["body"]=String(text.unicodeScalars.prefix(360));header["hasMore"]=text.unicodeScalars.count>360
                return json(["viewerId":owner,"rootId":path[1],"order":query["order"] ?? "latest","requestedCursor":"","parent":header,
                    "items":store.replies[path[1],default:[]].reversed().compactMap(row)])
            }
            if verb=="PUT",path.count==4,path[0]=="posts",path[2]=="signals",path[3]=="nod",row(path[1]) != nil,
               let value=body(request)?["enabled"] as? Bool{
                if value{store.likes.insert(path[1])}else{store.likes.remove(path[1])}
                return json(["viewerId":owner,"postId":path[1],"signal":"nod","enabled":value])
            }
            let posting=path==["posts"],replying=path.count==3 && path[0]=="posts" && path[2]=="discussion"
            if verb=="POST",(posting || replying),let b=body(request),let client=b["clientId"] as? String,UUID(uuidString:client) != nil,
               let value=b["body"] as? String,!value.isEmpty,let audience=b["audience"] as? String,["connections","public"].contains(audience) {
                let target=replying ? path[1]:nil
                guard (b["parentId"] as? String)==target,(b["kind"] as? String)==(replying ? "reply":"post"),target.map({["post","quote"].contains(store.rows[$0]?["kind"] as? String ?? "")}) ?? true else{return missing}
                if var confirmed=store.receipts[client]{confirmed["replayed"]=true;return json(confirmed)}
                let id="published-"+client
                var n=note(id,value,author:owner,name:"Sam Rivera",kind:replying ? "reply":"post",parent:target);n["audience"]=audience;store.rows[id]=n
                var confirmed:Row=["viewerId":owner,"id":id,"clientId":client,"replayed":false]
                if let target {confirmed["parentId"]=target;store.replies[target,default:[]].append(id)}else{store.order.insert(id,at:0)}
                store.receipts[client]=confirmed;return json(confirmed)
            }
            return missing
        }
    }
}
#endif
