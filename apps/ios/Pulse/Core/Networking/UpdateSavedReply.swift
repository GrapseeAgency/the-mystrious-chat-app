import Foundation

struct UpdateSavedReplyTarget:Hashable{
    let root,reply:String
    private func validID(_ text:String)->Bool{!text.isEmpty && text.utf8.count<=128 && text.utf8.allSatisfy{
        (65...90).contains($0) || (97...122).contains($0) || (48...57).contains($0) || $0==45 || $0==95}}
    var valid:Bool{root != reply && validID(root) && validID(reply)}
    func path()throws->String{guard valid else{throw PulseAPIClient.Failure(kind:.validation,message:"Invalid saved discussion.")};return "/api/v2/updates/posts/"+root+"/discussion/"+reply+"/saved"}
}
struct UpdateSavedReplyContext:Decodable{
    let viewerId,rootId,replyId:String;let parent:UpdateThreadHeader,reply:UpdateNote
    func checked(_ viewer:String,_ t:UpdateSavedReplyTarget)throws->Self{
        guard !viewer.isEmpty,viewerId==viewer,t.valid,rootId==t.root,replyId==t.reply,parent.matchesRoot(t.root),
              reply.id==t.reply,reply.kind=="reply",reply.parentId==t.root,reply.allowedProjection,reply.saved else{
            throw PulseAPIClient.Failure(kind:.validation,message:"The saved conversation did not match this reply.")
        };return self
    }
}
struct UpdateReplySaveReceipt:Decodable{
    let viewerId,rootId,replyId:String,saved:Bool
    func check(_ viewer:String,_ t:UpdateSavedReplyTarget,_ enabled:Bool)throws{
        guard !viewer.isEmpty,viewerId==viewer,t.valid,rootId==t.root,replyId==t.reply,saved==enabled else{
            throw PulseAPIClient.Failure(kind:.validation,message:"Reply save was not confirmed.")
        }
    }
}
