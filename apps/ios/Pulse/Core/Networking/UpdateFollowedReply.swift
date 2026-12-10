import Foundation

struct UpdateFollowedReplyTarget:Hashable{
    let carrier,root,reply,author,surface:String;let snapshot:String?
    private static func validID(_ v:String)->Bool{
        !v.isEmpty && v.utf8.count<=128 && v.utf8.allSatisfy{
            (65...90).contains($0) || (97...122).contains($0) || (48...57).contains($0) || $0==45 || $0==95
        }
    }
    var valid:Bool{
        let scopeOK=surface=="for-you" ? snapshot.map(Self.validID)==true : snapshot==nil
        return [carrier,root,reply,author].allSatisfy(Self.validID) && reply != root && reply != carrier &&
            ["saved","following","for-you"].contains(surface) && scopeOK
    }
    func path()throws->String{guard valid else{throw PulseAPIClient.Failure(kind:.validation,message:"Invalid followed reply.")};return "/api/v2/updates/posts/"+carrier+"/followed-replies/"+reply+"?surface="+surface+(snapshot.map{"&snapshot="+$0} ?? "")}
}
extension UpdateNote{
    func followedTarget(lane:UpdateLane,snapshot:String?)->UpdateFollowedReplyTarget?{
        guard let h=followedReply,(lane != .saved || saved),let author=h.authorId,!h.name.trimmingCharacters(in:.whitespacesAndNewlines).isEmpty,
              h.body.unicodeScalars.count<=240,(0...8).contains(h.mediaCount) else{return nil}
        let expected:String?;switch kind{case "post","quote":expected=id;case "repost":expected=original?.id;default:expected=nil}
        guard let expected,h.rootId==expected else{return nil}
        let t=UpdateFollowedReplyTarget(carrier:id,root:expected,reply:h.id,author:author,surface:lane.rawValue,snapshot:lane == .forYou ? snapshot:nil)
        return t.valid ? t:nil
    }
}
struct UpdateFollowedReplyRead:Decodable{
    let viewerId,carrierId,rootId,replyId,authorId,surface:String;let snapshot:String?;let parent:UpdateThreadHeader,reply:UpdateNote
    func checked(_ owner:String,_ t:UpdateFollowedReplyTarget)throws->Self{
        guard !owner.isEmpty,viewerId==owner,t.valid,carrierId==t.carrier,rootId==t.root,replyId==t.reply,authorId==t.author,surface==t.surface,snapshot==t.snapshot,
              parent.matchesRoot(t.root),reply.id==t.reply,reply.author.id==t.author,reply.kind=="reply",reply.parentId==t.root,reply.allowedProjection else{
            throw PulseAPIClient.Failure(kind:.validation,message:"This reply did not match the feed item.")};return self
    }
}
