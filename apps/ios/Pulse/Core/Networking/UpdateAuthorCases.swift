import Foundation

enum UpdateCaseScope:String,CaseIterable,Identifiable {
    case active,submitted
    var id:Self{self}
    var label:String{self == .active ? "Active holds" : "My appeals"}
}
private func updateCaseToken(_ value:String)->Bool{
    value.utf8.count<=160 && value.range(of:#"^ac1\.[0-9]{1,19}\.0\.[0-9]{1,19}\.[0-9a-f]{64}$"#,options:.regularExpression) == value.startIndex..<value.endIndex
}
func updateCaseDate(_ value:String)->Date?{
    guard (16...50).contains(value.utf8.count) else{return nil}
    let f=ISO8601DateFormatter();f.formatOptions=[.withInternetDateTime,.withFractionalSeconds]
    return f.date(from:value) ?? ISO8601DateFormatter().date(from:value)
}
struct UpdateCaseRequest {
    let scope:UpdateCaseScope;var cursor=""
    func path()throws->String{
        guard cursor.isEmpty || updateCaseToken(cursor) else{throw PulseAPIClient.Failure(kind:.validation,message:"Case page unavailable.")}
        return "/api/v2/updates/moderation?receipt=1&scope="+scope.rawValue+(cursor.isEmpty ? "" : "&cursor="+cursor)
    }
}
struct UpdateCaseTarget:Hashable,Identifiable {
    let post,hold:String
    var id:String{post+":"+hold}
    var valid:Bool{
        guard !post.isEmpty,post.utf8.count<=128,post.utf8.allSatisfy({(65...90).contains($0) || (97...122).contains($0) || (48...57).contains($0) || $0==45 || $0==95}),
              let n=Int64(hold),n>0,String(n)==hold else{return false}
        return true
    }
    func path()throws->String{
        guard valid else{throw PulseAPIClient.Failure(kind:.validation,message:"Case unavailable.")}
        return "/api/v2/updates/posts/"+post+"/appeal/"+hold+"?receipt=1"
    }
}
struct UpdateAuthorCase:Decodable,Identifiable{
    let postId,holdVersion:String,held:Bool,status,heldAt:String;let submittedAt,resolvedAt:String?
    var target:UpdateCaseTarget{UpdateCaseTarget(post:postId,hold:holdVersion)}
    var id:String{target.id}
    var valid:Bool{
        guard target.valid,updateCaseDate(heldAt) != nil,submittedAt.map({updateCaseDate($0) != nil}) != false,
              resolvedAt.map({updateCaseDate($0) != nil}) != false else{return false}
        switch status{
        case "eligible":return held && submittedAt==nil && resolvedAt==nil
        case "pending":return held && submittedAt != nil && resolvedAt==nil
        case "accepted":return !held && submittedAt != nil && resolvedAt != nil
        case "denied":return submittedAt != nil && resolvedAt != nil
        case "closed":return !held && ((submittedAt==nil)==(resolvedAt==nil))
        default:return false
        }
    }
}
struct UpdateAuthorCases:Decodable{
    let viewerId,scope,requestedCursor:String;let items:[UpdateAuthorCase],next:String?
    func checked(_ viewer:String,_ r:UpdateCaseRequest)throws->Self{
        guard !viewer.isEmpty,viewerId==viewer,scope==r.scope.rawValue,requestedCursor==r.cursor,items.count<=30,
              Set(items.map(\.id)).count==items.count,items.allSatisfy({$0.valid && (r.scope == .active ? $0.held : $0.submittedAt != nil)}),
              next.map({items.count==30 && updateCaseToken($0) && $0 != r.cursor}) != false else{
            throw PulseAPIClient.Failure(kind:.validation,message:"Case page not confirmed.")
        };return self
    }
}
struct UpdateAuthorCaseReceipt:Decodable{
    let viewerId:String,item:UpdateAuthorCase
    func checked(_ viewer:String,_ t:UpdateCaseTarget,submitted:Bool=false)throws->UpdateAuthorCase{
        guard !viewer.isEmpty,viewerId==viewer,item.target==t,item.valid,!submitted || item.submittedAt != nil else{
            throw PulseAPIClient.Failure(kind:.validation,message:"Case not confirmed.")
        };return item
    }
}
