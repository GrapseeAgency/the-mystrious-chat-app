import Foundation

enum UpdateLane: String, CaseIterable, Identifiable {
    case forYou = "for-you", following, saved
    var id: Self { self }
    var label: String {switch self {case .forYou:return "For You";case .following:return "Following";case .saved:return "Saved updates"}}
}
private extension String {
    var updateIdentifier: Bool {
        !isEmpty && utf8.count <= 128 && utf8.allSatisfy {
            (65...90).contains($0) || (97...122).contains($0) || (48...57).contains($0) || $0 == 45 || $0 == 95
        }
    }
}
struct UpdateWindow: Equatable {
    let lane: UpdateLane
    var snapshot: String? = nil, after: Int? = nil, before: String? = nil, anchor: String? = nil
    func path() throws -> String {
        guard snapshot?.updateIdentifier != false, anchor?.updateIdentifier != false,
              before.map({ s in !s.isEmpty && s.utf8.allSatisfy { (48...57).contains($0) } && (Int64(s) ?? 0) > 0 }) != false,
              after.map({(0...300).contains($0)}) != false,
              anchor == nil || (after == nil && before == nil),
              lane == .forYou ? (before == nil && (snapshot == nil) == (after == nil && anchor == nil)) : (snapshot == nil && after == nil)
        else { throw PulseAPIClient.Failure(kind: .validation, message: "Reading position is invalid.") }
        var p = "/api/v2/updates/feed?mode=" + lane.rawValue
        if let snapshot { p += "&snapshot=" + snapshot }; if let after { p += "&after=" + String(after) }
        if let before { p += "&before=" + before }; if let anchor { p += "&anchor=" + anchor }
        return p
    }
}
struct UpdateAuthor: Decodable { let id, name: String; let username: String?; let avatar:String? }
struct UpdateAttachment: Decodable, Identifiable { let id, mime, description: String; let hasPoster: Bool }
struct UpdateOriginal: Decodable { let id, body: String; let audience,createdAt:String?; let author: UpdateAuthor; let media: [UpdateAttachment];let truncated:Bool? }
struct UpdateQuoteTarget:Equatable{
    let quote,original:String,saved:Bool
    var surface:String{saved ? "saved":"feed"}
    func path()throws->String{guard quote.updateIdentifier,original.updateIdentifier,quote != original else{
        throw PulseAPIClient.Failure(kind:.validation,message:"Quoted original unavailable.")
    };return "/api/v2/updates/posts/"+quote+"/quoted-original/"+original+"?surface="+surface}
}
struct UpdateQuotedSource:Decodable{let id,kind,audience,createdAt,body:String;let author:UpdateAuthor;let media:[UpdateAttachment]}
struct UpdateQuoteRead:Decodable{
    let viewerId,quoteId,originalId,surface:String,source:UpdateQuotedSource
    func checked(_ owner:String,_ target:UpdateQuoteTarget)throws->UpdateQuotedSource{
        guard !owner.isEmpty,viewerId==owner,quoteId==target.quote,originalId==target.original,quoteId != originalId,surface==target.surface,
              source.id==originalId,source.kind=="post",["public","connections"].contains(source.audience),source.author.id.updateIdentifier,
              source.body.unicodeScalars.count<=5000,source.media.count<=8,Set(source.media.map(\.id)).count==source.media.count,
              source.media.allSatisfy({$0.id.updateIdentifier && ["image/jpeg","image/png","video/mp4"].contains($0.mime) && $0.description.unicodeScalars.count<=1000})
        else{throw PulseAPIClient.Failure(kind:.validation,message:"Quoted original could not be confirmed.")};return source
    }
}
struct UpdateReplyHint: Decodable { let id, name, body: String; let mediaCount: Int;let authorId,rootId:String?;let hasMoreText:Bool? }
struct UpdateNote: Decodable, Identifiable {
    let id, kind, audience, body, createdAt: String
    let author: UpdateAuthor; let media: [UpdateAttachment]; let original: UpdateOriginal?
    let originalUnavailable: Bool; var nodded, saved: Bool; let followedReply: UpdateReplyHint?;let parentId:String?
    let language:String?;let topics:[String]?
}
extension UpdateNote {
    var allowedProjection:Bool {
        func checkedMedia(_ rows:[UpdateAttachment])->Bool { rows.count<=8 && Set(rows.map(\.id)).count==rows.count &&
            rows.allSatisfy{$0.id.updateIdentifier && ["image/jpeg","image/png","video/mp4"].contains($0.mime)} }
        guard id.updateIdentifier,author.id.updateIdentifier,["public","connections"].contains(audience),checkedMedia(media) else{return false}
        switch kind {
        case "post","reply": return original==nil && !originalUnavailable
        case "quote","repost": if originalUnavailable{return kind=="quote" && original==nil}
            guard let o=original else{return false};return o.id != id && o.id.updateIdentifier && o.author.id.updateIdentifier && checkedMedia(o.media) &&
                (o.truncated != true || (kind=="quote" && o.body.unicodeScalars.count==400))
        default:return false
        }
    }
}
struct UpdatePage: Decodable {
    let viewerId, mode: String; let items: [UpdateNote]; let snapshot, nextBefore, anchorId: String?
    let nextAfter, anchorIndex: Int?
    func checked(for owner: String, request: UpdateWindow) throws -> Self {
        let firstBefore = request.before.flatMap(Int64.init) ?? Int64.max
        guard !owner.isEmpty, viewerId == owner, mode == request.lane.rawValue, items.count <= 30,
              Set(items.map(\.id)).count == items.count, items.allSatisfy({$0.allowedProjection && (request.lane != .saved || $0.saved)}),
              request.lane == .forYou ? (snapshot?.updateIdentifier == true && (request.snapshot == nil || snapshot == request.snapshot) && nextBefore == nil &&
                    nextAfter.map({$0 > (request.after ?? 0) && $0 <= 300}) != false) :
                    (snapshot == nil && nextAfter == nil && nextBefore.map({ s in Int64(s).map({ $0 > 0 && $0 < firstBefore }) == true }) != false),
              request.anchor == nil ? (anchorId == nil && anchorIndex == nil) :
                    (anchorId == request.anchor && anchorIndex.map({ items.indices.contains($0) && items[$0].id == anchorId }) == true)
        else { throw PulseAPIClient.Failure(kind: .validation, message: "Reading position could not be confirmed.") }
        return self
    }
    var continuation: UpdateWindow? {
        if mode == "for-you", let nextAfter, let snapshot { return UpdateWindow(lane: .forYou, snapshot: snapshot, after: nextAfter) }
        if (mode == "following" || mode == "saved"), let nextBefore { return UpdateWindow(lane: mode=="saved" ? .saved : .following, before: nextBefore) }
        return nil
    }
}
struct UpdateSearchRequest {
    let query,requestId:String;var cursor="",openId=""
    static func cursorOK(_ s:String)->Bool{s.utf8.count<=160 && s.range(of:#"^s1\.[0-9]{1,19}\.[0-9]{1,7}\.[0-9]{1,19}\.[0-9a-f]{64}$"#,options:.regularExpression) != nil}
    var valid:Bool{query.trimmingCharacters(in:.whitespacesAndNewlines)==query && (2...100).contains(query.unicodeScalars.count) &&
        !query.unicodeScalars.contains(where:{$0.value==0}) && UUID(uuidString:requestId) != nil &&
        (cursor.isEmpty || Self.cursorOK(cursor)) && (openId.isEmpty || (cursor.isEmpty && openId.updateIdentifier))}
}
struct UpdateSearchPage:Decodable{
    let viewerId,requestId,requestedCursor,openId:String;let items:[UpdateNote];let next:String?
    func checked(_ owner:String,_ r:UpdateSearchRequest)throws->Self{
        guard r.valid,!owner.isEmpty,viewerId==owner,requestId==r.requestId,requestedCursor==r.cursor,openId==r.openId,
              items.count<=30,Set(items.map(\.id)).count==items.count,items.allSatisfy({$0.allowedProjection && ["post","quote"].contains($0.kind) &&
                $0.audience=="public" && ($0.original==nil || $0.original?.audience=="public")}),
              next.map({items.count==30 && $0 != requestedCursor && UpdateSearchRequest.cursorOK($0)}) != false,
              openId.isEmpty || (next==nil && items.count==1 && items.first?.id==openId)
        else{throw PulseAPIClient.Failure(kind:.validation,message:"This search result could not be confirmed.")}
        return self
    }
}
enum UpdateSignal: String { case nod, save, hide, notInterested = "not-interested" }
struct UpdateFreshness: Decodable { let viewerId,head:String; let count:Int; let hasMore:Bool }
struct UpdateSignalReceipt: Decodable { let viewerId, postId, signal: String; let enabled: Bool }
enum UpdateRelationKind:String,CaseIterable,Identifiable {
    case following,muted="mute"
    var id:Self{self}
    var path:String{self == .following ? "following" : "mutes"}
    var label:String{self == .following ? "Following" : "Muted"}
}
struct UpdateManagedAccount:Decodable,Identifiable{let authorId:String,profile:UpdateAuthor?;var id:String{authorId}}
struct UpdateManagedPage:Decodable{
    let viewerId,relationship:String,revision:Int64,requestedAfter:String?,items:[UpdateManagedAccount],nextAfter:String?
    func checked(_ owner:String,kind:UpdateRelationKind,after:String?,generation:Int64?)throws->Self{
        let ids=items.map(\.id)
        guard !owner.isEmpty,viewerId==owner,relationship==kind.rawValue,requestedAfter==after,revision>=0,
              generation==nil || generation==revision,(after==nil)==(generation==nil),items.count<=50,Array(Set(ids)).sorted()==ids,
              items.allSatisfy({row in row.authorId.updateIdentifier && row.authorId != owner && (after.map{row.authorId>$0} ?? true) &&
                    (row.profile==nil || row.profile?.id==row.authorId)}),
              nextAfter==nil || (items.count==50 && nextAfter==ids.last) else{throw PulseAPIClient.Failure(kind:.validation,message:"Relationship list unavailable.")}
        return self
    }
}
struct UpdateManagedReceipt:Decodable{
    let viewerId,authorId,relationship,outcome:String,revision:Int64,enabled:Bool
    func valid(_ owner:String,kind:UpdateRelationKind,from:UpdateManagedPage,entry:UpdateManagedAccount)->Bool{
        viewerId==owner && authorId==entry.id && relationship==kind.rawValue && !enabled && from.revision>=0 && from.revision<Int64.max &&
        revision==from.revision+1 && ["removed","notPresent"].contains(outcome)
    }
}
struct UpdateFollowTarget{
    let postId,authorId,role:String
    func valid(_ owner:String)->Bool{!owner.isEmpty && authorId != owner && authorId.updateIdentifier && postId.updateIdentifier && ["author","reposter"].contains(role)}
}
struct UpdateFollowReview:Codable,Equatable{
    let viewerId,authorId,postId,role,relationship:String
    let enabled:Bool,revision:Int64
    func checked(_ owner:String,_ t:UpdateFollowTarget)throws->Self{
        guard t.valid(owner),viewerId==owner,authorId==t.authorId,postId==t.postId,role==t.role,relationship=="following",revision>=0 else{
            throw PulseAPIClient.Failure(kind:.validation,message:"Updates follow state unavailable.")
        };return self
    }
}
struct UpdateFollowCard:Decodable{
    let review:UpdateFollowReview,author:UpdateAuthor
    func checked(_ owner:String,_ t:UpdateFollowTarget)throws->Self{
        _ = try review.checked(owner,t);guard author.id==t.authorId else{throw PulseAPIClient.Failure(kind:.validation,message:"Updates author unavailable.")};return self
    }
}
struct UpdateFollowReceipt:Decodable {
    let review:UpdateFollowReview,outcome:String
    func checked(_ owner:String,_ t:UpdateFollowTarget,_ expected:UpdateFollowReview,_ enabled:Bool)throws->UpdateFollowReview{
        _ = try review.checked(owner,t);_ = try expected.checked(owner,t)
        let changed=expected.enabled != enabled
        guard expected.revision<Int64.max,review.enabled==enabled,review.revision==expected.revision+(changed ? 1 : 0),
              outcome=="alreadyCurrent" || (changed && outcome=="changed") else{throw PulseAPIClient.Failure(kind:.validation,message:"Updates follow change was not confirmed.")};return review
    }
}
struct UpdateRelationReceipt:Decodable {let viewerId,authorId,relationship:String;let enabled:Bool}
struct UpdateRankControls:Codable,Equatable{
    let viewerId:String,revision:Int64
    var languages:[String],learnFromActivity:Bool,recordFeedImpressions:Bool,sharePublicFollowsForDiscovery:Bool
    let canSharePublicFollows:Bool
    func checked(_ owner:String)throws->Self{
        guard !owner.isEmpty,viewerId==owner,revision>=0,languages.count<=8,Array(Set(languages)).sorted()==languages,
              languages.allSatisfy({$0.range(of:#"^[a-z]{2,3}(-[a-z0-9]{2,8}){0,3}$"#,options:.regularExpression) != nil}),
              learnFromActivity || !recordFeedImpressions,canSharePublicFollows || !sharePublicFollowsForDiscovery else{throw PulseAPIClient.Failure(kind:.validation,message:"Feed controls could not be confirmed.")}
        return self
    }
}
struct UpdateRankControlsReceipt:Decodable{let preferences:UpdateRankControls;let resetApplied:Bool}
struct UpdateTopic: Decodable, Identifiable {
    let id, label: String
    static func valid(_ slug:String)->Bool {
        (1...48).contains(slug.utf8.count) && slug.utf8.allSatisfy{(48...57).contains($0) || (97...122).contains($0) || $0==45}
    }
}
struct UpdatePostCatalog:Decodable{
    let viewerId:String,catalog:[UpdateTopic]
    func checked(_ owner:String)throws->[UpdateTopic]{
        guard !owner.isEmpty,viewerId==owner,Set(catalog.map(\.id)).count==catalog.count,
              catalog.allSatisfy({UpdateTopic.valid($0.id) && !$0.label.trimmingCharacters(in:.whitespacesAndNewlines).isEmpty})
        else{throw PulseAPIClient.Failure(kind:.validation,message:"Post topics could not be confirmed.")}
        return catalog
    }
}
struct UpdateInterestReview:Codable,Equatable {
    let viewerId:String,revision:Int64,topics:[String]
    func checked(_ owner:String)throws->Self{
        guard !owner.isEmpty,viewerId==owner,revision>=0,topics.count<=25,Array(Set(topics)).sorted()==topics,
              topics.allSatisfy(UpdateTopic.valid) else{throw PulseAPIClient.Failure(kind:.validation,message:"Interest choices could not be confirmed.")}
        return self
    }
}
struct UpdateInterests:Decodable{
    let catalog:[UpdateTopic],review:UpdateInterestReview
    func checked(_ owner:String)throws->Self{
        _ = try review.checked(owner)
        let ids=Set(catalog.map(\.id))
        guard ids.count==catalog.count,catalog.allSatisfy({UpdateTopic.valid($0.id) && !$0.label.trimmingCharacters(in:.whitespacesAndNewlines).isEmpty}),
              ids.isSuperset(of:review.topics) else{throw PulseAPIClient.Failure(kind:.validation,message:"Interest catalog could not be confirmed.")}
        return self
    }
}

struct UpdateActivityEvent:Decodable,Identifiable {
    let eventId,subjectId,kind,createdAt:String
    let readAt:String?,actor:UpdateAuthor
    var id:String{eventId}
    var actionLabel:String{switch kind{case "reply":return "replied to your update";case "quote":return "quoted your update";default:return "reposted your update"}}
    func valid(_ owner:String)->Bool{
        eventId.updateIdentifier && subjectId.updateIdentifier && eventId != subjectId && actor.id.updateIdentifier && actor.id != owner &&
        !actor.name.trimmingCharacters(in:.whitespacesAndNewlines).isEmpty && ["reply","quote","repost"].contains(kind) &&
        !createdAt.isEmpty && readAt?.isEmpty != true
    }
}
struct UpdateActivityWindow:Decodable {
    let viewerId:String,unreadOnly:Bool,requestedBefore:String?,items:[UpdateActivityEvent],nextBefore:String?
    func checked(_ owner:String,unread:Bool,before:String?)throws->Self{
        guard !owner.isEmpty,viewerId==owner,unreadOnly==unread,requestedBefore==before,items.count<=30,
              Set(items.map(\.id)).count==items.count,items.allSatisfy({$0.valid(owner) && (!unread || $0.readAt==nil)}),
              nextBefore.map({n in items.count==30 && Int64(n).map({$0>0 && $0<(before.flatMap(Int64.init) ?? Int64.max)})==true}) != false else{
            throw PulseAPIClient.Failure(kind:.validation,message:"Activity could not be confirmed.")
        };return self
    }
}
struct UpdateActivityDetail:Decodable{
    let viewerId,eventId,subjectId:String
    let event,subject:UpdateNote
    func checked(_ owner:String,item:UpdateActivityEvent)throws->Self{
        guard item.valid(owner),viewerId==owner,eventId==item.id,subjectId==item.subjectId,event.id==eventId,subject.id==subjectId,
              subject.author.id==owner,event.author.id==item.actor.id,event.kind==item.kind,event.allowedProjection,subject.allowedProjection,
              ["post","quote"].contains(subject.kind),(event.kind=="reply" ? event.parentId==subjectId : (event.original?.id==subjectId && !event.originalUnavailable)) else{
            throw PulseAPIClient.Failure(kind:.validation,message:"This activity is unavailable.")
        };return self
    }
}
struct UpdateActivityReceipt:Decodable{
    let viewerId:String,requestedEventIds,readEventIds:[String]
    func checked(_ owner:String,requested:[String])throws->[String]{
        guard viewerId==owner,requestedEventIds==requested,Array(Set(readEventIds)).sorted()==readEventIds,Set(requested).isSuperset(of:readEventIds) else{
            throw PulseAPIClient.Failure(kind:.validation,message:"Activity read confirmation unavailable.")
        };return readEventIds
    }
}
enum UpdateReplyOrder:String,CaseIterable,Identifiable {
    case latest,relevant
    var id:Self{self}
    var label:String{self == .latest ? "Latest" : "Relevant"}
}
struct UpdateThreadWindow {
    let root:String,order:UpdateReplyOrder;var cursor=""
    static func cursorOK(_ s:String)->Bool{s.utf8.count<=160 && s.range(of:#"^r1\.[0-9]{1,19}\.[0-3]\.[0-9]{1,19}\.[0-9a-f]{64}$"#,options:.regularExpression) != nil}
    func path()throws->String{guard root.updateIdentifier,cursor.isEmpty || Self.cursorOK(cursor) else{throw PulseAPIClient.Failure(kind:.validation,message:"Invalid reply page.")};return "/api/v2/updates/posts/"+root+"/discussion?order="+order.rawValue+(cursor.isEmpty ? "" : "&cursor="+cursor)}
}
struct UpdateThreadHeader:Decodable{let id,kind,body:String,hasMore:Bool,audience:String,author:UpdateAuthor}
extension UpdateThreadHeader{
    func matchesRoot(_ root:String)->Bool{id==root && ["post","quote"].contains(kind) && ["public","connections"].contains(audience) && author.id.updateIdentifier &&
        body.unicodeScalars.count<=360 && (!hasMore || body.unicodeScalars.count==360)}
}
extension UpdateThreadHeader {
    func confirms(_ full:UpdateNote)->Bool {
        matchesRoot(full.id) && full.kind==kind && full.audience==audience && full.author.id==author.id &&
        (hasMore ? (full.body.unicodeScalars.count>360 && full.body.unicodeScalars.starts(with:body.unicodeScalars)) : full.body==body)
    }
}
struct UpdateThreadPage:Decodable{
    let viewerId,rootId,order,requestedCursor:String;let parent:UpdateThreadHeader,items:[UpdateNote],next:String?
    func checked(_ owner:String,_ r:UpdateThreadWindow)throws->Self{
        guard !owner.isEmpty,viewerId==owner,rootId==r.root,requestedCursor==r.cursor,order==r.order.rawValue,
              parent.matchesRoot(rootId),
              items.count<=30,Set(items.map(\.id)).count==items.count,items.allSatisfy({$0.id != rootId && $0.kind=="reply" && $0.parentId==rootId && $0.allowedProjection}),
              next.map({items.count==30 && $0 != requestedCursor && UpdateThreadWindow.cursorOK($0)}) != false
        else{throw PulseAPIClient.Failure(kind:.validation,message:"The discussion did not match this update.")}
        return self
    }
}
struct UpdateDiscussion: Decodable {
    let viewerId,rootId:String
    let items:[UpdateNote]; let nextBefore:String?
    func checked(owner:String,root:String,before:String?) throws -> Self {
        guard viewerId==owner,rootId==root,items.count<=30,Set(items.map(\.id)).count==items.count,
              items.allSatisfy({$0.kind=="reply" && $0.parentId==root && $0.allowedProjection}),
              nextBefore.map({num in Int64(num).map({$0>0 && $0<(before.flatMap(Int64.init) ?? Int64.max)})==true}) != false else {
            throw PulseAPIClient.Failure(kind:.validation,message:"Replies could not be confirmed.")
        }
        return self
    }
}
enum UpdatePublicationKind:String {case post,reply,quote,repost}
struct UpdateTarget: Identifiable, Equatable {
    let kind:UpdatePublicationKind; var post:String?=nil
    var id:String {kind.rawValue+":"+(post ?? "")}
    var title:String {switch kind{case .post:return "Write an update";case .reply:return "Reply";case .quote:return "Quote update";case .repost:return "Repost"}}
}

struct UpdateAttachmentInput:Codable,Identifiable,Equatable {let id:String;var description:String=""}
struct UpdateDraftData:Codable,Equatable{
    let body,audience:String;var language:String?=nil;var media:[UpdateAttachmentInput]?=nil;var topics:[String]?=nil
    var valid:Bool{
        let m=media ?? [],t=topics ?? []
        return body.unicodeScalars.count<=5000 && !body.utf8.contains(0) && ["","public","connections"].contains(audience) &&
            ((language ?? "").isEmpty || language?.range(of:#"^[a-z]{2,3}(-[a-z0-9]{2,8}){0,3}$"#,options:.regularExpression) != nil) &&
            t.count<=5 && t.allSatisfy{$0.range(of:#"^[a-z0-9-]{1,48}$"#,options:.regularExpression) != nil} &&
            m.count<=8 && Set(m.map(\.id)).count==m.count && m.allSatisfy{$0.id.updateIdentifier && $0.description.unicodeScalars.count<=1000 && !$0.description.utf8.contains(0)}
    }
}
struct UpdateDraftWindow:Decodable{
    let viewerId:String;let revision:Int64;let draft:UpdateDraftData?;let unavailableMediaIds:[String]
    private enum CodingKeys:String,CodingKey{case viewerId,revision,draft,unavailableMediaIds}
    init(from decoder:Decoder)throws{
        let c=try decoder.container(keyedBy:CodingKeys.self)
        guard c.contains(.draft) else{throw PulseAPIClient.Failure(kind:.validation,message:"Draft state not confirmed.")}
        viewerId=try c.decode(String.self,forKey:.viewerId);revision=try c.decode(Int64.self,forKey:.revision)
        draft=try c.decodeIfPresent(UpdateDraftData.self,forKey:.draft);unavailableMediaIds=try c.decode([String].self,forKey:.unavailableMediaIds)
    }
    func checked(_ owner:String)throws->Self {
        guard viewerId==owner,revision>=0,(draft==nil || (revision>0 && draft?.valid==true)),unavailableMediaIds.count<=8,Set(unavailableMediaIds).count==unavailableMediaIds.count,
              unavailableMediaIds.allSatisfy({id in draft?.media?.contains(where:{$0.id==id})==true}) else{throw PulseAPIClient.Failure(kind:.validation,message:"Draft revision not confirmed.")}
        return self
    }
}
struct UpdateOwnerEdit:Decodable {
    let viewerId,postId,body:String;let revision:Int64;let media:[UpdateAttachmentInput]
    func checked(owner:String,post:String)throws->Self{
        guard !owner.isEmpty,viewerId==owner,postId==post,post.updateIdentifier,revision>=0,
              UpdateDraftData(body:body,audience:"",media:media).valid else{throw PulseAPIClient.Failure(kind:.validation,message:"Update editor not confirmed.")}
        return self
    }
}
enum UpdateOwnerAction:String {case restrict,delete}
struct UpdateDraftSettings{var revision:Int64?=nil;var language:String?=nil;var topics:[String]=[]}
struct UpdateUploadProof:Decodable {let id,mime,viewerId,clientId,inputSha256:String}
struct UpdatePublication:Decodable {let id,viewerId,clientId:String;let replayed:Bool;let parentId:String?}
enum UpdateSendState:String,Decodable {case committed,cancelled,notObserved}
struct UpdatePublicationStatus:Decodable {let viewerId,clientId:String;let state:UpdateSendState}
