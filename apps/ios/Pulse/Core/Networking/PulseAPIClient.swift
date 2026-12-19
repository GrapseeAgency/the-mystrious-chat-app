import Foundation
import CoreFoundation
import CryptoKit

struct AuthorizedProfileAudio:Sendable {
    let bytes:Data
    let subject:String,kind:String,path:String,digest:String
    let deadline:ContinuousClock.Instant
    let visibilityReceipt: String?
}


/// REAL URLSession REST client - the exact routes the web app calls,
/// identified by `userId` (web parity), failures mapped to the same kinds
/// as Android's PulseResult.
/// N3-b: additive identity / DM-create / reaction / wallet endpoints, and
/// response shapes verified against the live routes (send + react return
/// `{ message }`, conversation create returns `{ conversation }`).
public struct PulseAPIClient: Sendable {
    public struct ReadRetirement: Decodable, Equatable, Sendable {
        let version: Int
        let userId: String, conversationId: String, messageId: String, readIntent: String
        func matches(owner: String, room: String, message: String, intent: String) -> Bool {
            version == 1 && !owner.isEmpty && !room.isEmpty && !message.isEmpty && !intent.isEmpty &&
                userId == owner && conversationId == room && messageId == message && readIntent == intent
        }
    }
    private struct ReadRetirementEnvelope: Decodable { let readRetirement: ReadRetirement }

    struct StoryUploadExpiry: Decodable, Equatable, Sendable {
        let version: Int
        let ownerId: String, path: String, mediaType: String
        let uploadKey: String?, digest: String?, publicationId: String?
        var hasManagedPath: Bool {
            let suffix: String
            switch mediaType {
            case "image/jpeg": suffix = "jpg"
            case "image/png": suffix = "png"
            case "image/webp": suffix = "webp"
            case "video/mp4": suffix = "mp4"
            default: return false
            }
            return path.range(of: "^[a-f0-9]{32}[.]" + suffix + "$", options: .regularExpression) != nil
        }
    }
    private struct StoryUploadExpiryEnvelope: Decodable { let storyUploadExpiry: StoryUploadExpiry }

    struct ProfileAudioExpiry: Decodable, Equatable, Sendable {
        let version: Int
        let ownerId: String, path: String, mediaType: String, uploadKey: String, digest: String
    }
    private struct ProfileAudioExpiryEnvelope: Decodable { let profileAudioExpiry: ProfileAudioExpiry }

    struct DeleteItemRefusal: Decodable, Equatable, Sendable {
        let version:Int
        let ownerId:String,roomId:String,messageId:String,reason:String
    }
    private struct DeleteItemRefusalEnvelope:Decodable {let deletionRefusal:DeleteItemRefusal}

    public struct Failure: Error, Equatable {
        public enum Kind: Equatable { case network, auth, forbidden, rateLimited, notFound, validation, server, unknown }
        public let kind: Kind
        public let message: String?
        var invalidatesPrivateGameSnapshot: Bool { [.auth, .forbidden, .notFound].contains(kind) }
        /// N3-b - machine code from the body (e.g. "username_taken").
        public var code: String?
        /// N3-b - server-suggested alternative (username_taken flow).
        public var suggestion: String?
        /// Onboarding - raw HTTP status (409 name-clash vs username-taken branches).
        public var status: Int?
        /// REM-B F-MS-20 - slow-mode 429s: seconds the server asked us to
        /// wait (body { error, retryAfter } or the Retry-After header).
        public var retryAfter: Int?
        public var receiptClientId: String?
        public var readRetirement: ReadRetirement?
        var credentialProofVersion: Int? = nil
        var groupCallRetirement: GoGroupAdmissionRetirement? = nil
        var storyUploadExpiry: StoryUploadExpiry? = nil
        var profileAudioExpiry: ProfileAudioExpiry? = nil

        func provesProfileAudioExpiry(owner: String, key: String, bytes: Data, expectedPath: String?) -> Bool {
            guard status == 410, code == "profile_audio_expired", let proof = profileAudioExpiry,
                  proof.version == 1, proof.ownerId == owner, proof.uploadKey == key, proof.mediaType == "audio/wav",
                  proof.path.range(of: #"^[a-f0-9]{32}[.]wav$"#, options: .regularExpression) != nil else { return false }
            if let expectedPath {
                let prefix = "/api/uploads/"
                let path = expectedPath.hasPrefix(prefix) ? String(expectedPath.dropFirst(prefix.count)) : expectedPath
                guard proof.path == path else { return false }
            }
            return proof.digest == SHA256.hash(data: bytes).map { String(format: "%02x", $0) }.joined()
        }
        var deletionRefusal:DeleteItemRefusal? = nil

        func confirmedDeleteItemRefusal(owner:String,room:String,id:String)->String? {
            guard code == "message_delete_item_refused",let proof=deletionRefusal,proof.version==1,
                  proof.ownerId==owner,proof.roomId==room,proof.messageId==id else{return nil}
            if (proof.reason=="window_closed" && status==403)||(proof.reason=="expired" && status==410){return proof.reason}
            return nil
        }

        func provesStoryUploadExpiry(owner: String, key: String, mime: String, bytes: Data) -> Bool {
            guard status == 410, code == "story_upload_expired", let proof = storyUploadExpiry,
                  proof.version == 1, proof.ownerId == owner, proof.uploadKey == key, proof.mediaType == mime,
                  proof.publicationId == nil, proof.hasManagedPath else { return false }
            return proof.digest == SHA256.hash(data: bytes).map { String(format: "%02x", $0) }.joined()
        }

        func provesStoryPublicationUploadExpiry(owner: String, id: String, path: String?) -> Bool {
            guard status == 410, code == "story_upload_expired", let proof = storyUploadExpiry,
                  proof.version == 1, proof.ownerId == owner, proof.publicationId == id,
                  proof.uploadKey == nil, proof.digest == nil, proof.hasManagedPath, let path else { return false }
            let prefix = "/api/uploads/"
            return proof.path == (path.hasPrefix(prefix) ? String(path.dropFirst(prefix.count)) : path)
        }
        func retiresRead(owner: String, room: String, message: String, intent: String) -> Bool {
            [403, 404, 410].contains(status ?? 0) &&
                readRetirement?.matches(owner: owner, room: room, message: message, intent: intent) == true
        }

        public init(kind: Kind, message: String?, code: String? = nil, suggestion: String? = nil, status: Int? = nil, retryAfter: Int? = nil, receiptClientId: String? = nil, readRetirement: ReadRetirement? = nil) {
            self.kind = kind
            self.message = message
            self.code = code
            self.suggestion = suggestion
            self.status = status
            self.retryAfter = retryAfter
            self.receiptClientId = receiptClientId
            self.readRetirement = readRetirement
        }
    }

    public let baseURL: URL
    public let userId: String
    /// Wave 8 - the raw session token from the Keychain. Every outbound
    /// request carries `Authorization: Bearer <token>` when present; the
    /// server's optional-verify proxy accepts header-less requests (web
    /// migration parity) and 401s present-but-invalid ones (Failure.kind
    /// == .auth → the session layer clears the token + surfaces re-login).
    public let authToken: String?
    private let session: URLSession
    private let decoder = JSONDecoder()
    private let creationOperations: PulseWalletOperations

    public init(baseURL: URL, userId: String, authToken: String? = nil, session: URLSession = .shared) {
        self.baseURL = baseURL
        self.userId = userId
        self.authToken = authToken
        self.session = session
        self.creationOperations = .roomCreations
    }

    init(baseURL: URL, userId: String, session: URLSession, creationOperations: PulseWalletOperations) {
        self.baseURL = baseURL; self.userId = userId; self.authToken = nil
        self.session = session; self.creationOperations = creationOperations
    }

    /// Identity-independent client (onboarding: no viewer yet - users routes
    /// never need one).
    public init(baseURL: URL, session: URLSession = .shared) {
        self.init(baseURL: baseURL, userId: "", authToken: nil, session: session)
    }

    // Service detection is intentionally unauthenticated. Credentials
    // are used only on the account-owned API once a Go origin is confirmed.
    func anuxeveGoBackend() async -> Bool? {
        var request = URLRequest(url: url("/api/health"), cachePolicy: .reloadIgnoringLocalCacheData, timeoutInterval: 5)
        request.setValue("no-cache, no-store", forHTTPHeaderField: "Cache-Control")
        do {
            let (data, response) = try await session.data(for: request, delegate: SignedGatewayNoRedirect())
            guard let http = response as? HTTPURLResponse, (200..<300).contains(http.statusCode),
                  let root = try JSONSerialization.jsonObject(with: data) as? [String: Any],
                  let health = root["ok"] as? NSNumber, CFGetTypeID(health) == CFBooleanGetTypeID(),
                  health.boolValue, root["database"] as? String == "up",
                  let service = root["service"] as? String else { return nil }
            switch service {
            case "anuxeve-go": return true
            case "pulse-gateway": return false
            default: return nil
            }
        } catch { return nil }
    }
    private func signedFreshRead<T: Decodable>(_ path: String, timeoutCap: TimeInterval = 6,
                                                mayDispatch: (@MainActor @Sendable () -> Bool)? = nil) async throws -> T {
        guard authToken?.isEmpty == false, !userId.isEmpty else { throw Failure(kind: .auth, message: "Sign in again.") }
        var request = URLRequest(url: url(path), cachePolicy: .reloadIgnoringLocalCacheData)
        request.setValue("no-cache, no-store", forHTTPHeaderField: "Cache-Control")
        let data = try await send(request, timeoutCap: timeoutCap, rejectsRedirects: true, mayDispatch: mayDispatch)
        return try decoder.decode(T.self, from: data)
    }

    func updatesPage(_ window: UpdateWindow) async throws -> UpdatePage {
        let page: UpdatePage = try await signedFreshRead(try window.path())
        return try page.checked(for: userId, request: window)
    }
    func readProfilePosts(_ window: ProfilePostWindow) async throws -> ProfilePostPage {
        let page: ProfilePostPage = try await signedFreshRead(try window.path())
        return try page.checked(window)
    }

    func updatesWaiting(head:String) async throws -> UpdateFreshness {
        guard head.isEmpty || Self.validUpdateId(head) else{throw Failure(kind:.validation,message:"Following head unavailable.")}
        let proof:UpdateFreshness=try await signedFreshRead("/api/v2/updates/feed/freshness"+(head.isEmpty ? "" : "?head="+head))
        guard proof.viewerId==userId,proof.head==head,(0...99).contains(proof.count),!proof.hasMore || proof.count==99 else{
            throw Failure(kind:.validation,message:"Freshness could not be confirmed.")
        }
        return proof
    }
    func markUpdate(_ id: String, signal: UpdateSignal, enabled: Bool) async throws {
        guard !userId.isEmpty, authToken?.isEmpty == false, Self.validUpdateId(id) else {
            throw Failure(kind: .auth, message: "Return to the signed-in feed.")
        }
        let data = try await updatesPut("/api/v2/updates/posts/\(id)/signals/\(signal.rawValue)?receipt=1", ["enabled": enabled])
        let proof = try decoder.decode(UpdateSignalReceipt.self, from: data)
        guard proof.viewerId == userId, proof.postId == id, proof.signal == signal.rawValue, proof.enabled == enabled else {
            throw Failure(kind: .validation, message: "Update action was not confirmed.")
        }
    }
    static func validUpdateId(_ id: String) -> Bool {
        (1...128).contains(id.utf8.count) && id.utf8.allSatisfy { (65...90).contains($0) || (97...122).contains($0) || (48...57).contains($0) || $0 == 45 || $0 == 95 }
    }
    private func updatesPut(_ path: String, _ body: [String: Any]) async throws -> Data {
        guard !userId.isEmpty, authToken?.isEmpty == false else { throw Failure(kind: .auth, message: "Sign in again.") }
        var r = URLRequest(url: url(path), cachePolicy: .reloadIgnoringLocalCacheData)
        r.httpMethod = "PUT"; r.setValue("application/json", forHTTPHeaderField: "Content-Type")
        r.setValue("no-cache, no-store", forHTTPHeaderField: "Cache-Control"); r.httpBody = try JSONSerialization.data(withJSONObject: body)
        return try await send(r, rejectsRedirects: true)
    }
    func readQuotedUpdate(_ target:UpdateQuoteTarget)async throws->UpdateQuotedSource{
        let review:UpdateQuoteRead=try await signedFreshRead(try target.path())
        return try review.checked(userId,target)
    }
    func readUpdatePostTopics()async throws->[UpdateTopic]{
        let value:UpdatePostCatalog=try await signedFreshRead("/api/v2/updates/topics?receipt=1")
        return try value.checked(userId)
    }
    func readUpdateInterests() async throws -> UpdateInterests {
        let value:UpdateInterests=try await signedFreshRead("/api/v2/updates/interests?receipt=1")
        return try value.checked(userId)
    }
    func writeUpdateInterests(expected:UpdateInterestReview,selected:Set<String>) async throws->UpdateInterestReview {
        _ = try expected.checked(userId)
        let sorted=selected.sorted()
        guard sorted.count<=25,sorted.allSatisfy(UpdateTopic.valid),expected.revision<Int64.max else{throw Failure(kind:.validation,message:"Review interest choices.")}
        let prior=try JSONSerialization.jsonObject(with:JSONEncoder().encode(expected))
        let data=try await updatesPut("/api/v2/updates/interests?receipt=1",["expected":prior,"topics":sorted])
        let proof=try decoder.decode(UpdateInterestReview.self,from:data).checked(userId)
        guard proof.topics==sorted,proof.revision==expected.revision+(expected.topics==sorted ? 0 : 1) else{throw Failure(kind:.validation,message:"Interest changes were not confirmed.")}
        return proof
    }
    func readUpdateActivity(unread:Bool,before:String?)async throws->UpdateActivityWindow {
        guard before.map({n in Int64(n).map({$0>0 && String($0)==n})==true}) != false else{throw Failure(kind:.validation,message:"Invalid activity cursor.")}
        let path="/api/v2/updates/activity?receipt=1&unread="+(unread ? "true" : "false")+(before.map{"&before="+$0} ?? "")
        let result:UpdateActivityWindow=try await signedFreshRead(path)
        return try result.checked(userId,unread:unread,before:before)
    }
    func readUpdateActivityDetail(_ item:UpdateActivityEvent)async throws->UpdateActivityDetail {
        guard item.valid(userId) else{throw Failure(kind:.validation,message:"Activity unavailable.")}
        let result:UpdateActivityDetail=try await signedFreshRead("/api/v2/updates/activity/"+item.id)
        return try result.checked(userId,item:item)
    }
    func markUpdateActivityRead(_ ids:Set<String>)async throws->[String] {
        let ordered=ids.sorted()
        guard (1...30).contains(ordered.count),ordered.allSatisfy(Self.validUpdateId) else{throw Failure(kind:.validation,message:"Choose up to thirty activity events.")}
        let bytes=try await updatesPut("/api/v2/updates/activity/read?receipt=1",["eventIds":ordered])
        return try decoder.decode(UpdateActivityReceipt.self,from:bytes).checked(userId,requested:ordered)
    }
    func readFollowedReplyContext(_ t:UpdateFollowedReplyTarget)async throws->UpdateFollowedReplyRead{
        let v:UpdateFollowedReplyRead=try await signedFreshRead(try t.path());return try v.checked(userId,t)
    }
    func readSavedReplyContext(_ t:UpdateSavedReplyTarget)async throws->UpdateSavedReplyContext{
        let v:UpdateSavedReplyContext=try await signedFreshRead(try t.path());return try v.checked(userId,t)
    }
    func setSavedDiscussionReply(_ t:UpdateSavedReplyTarget,enabled:Bool)async throws{
        let data=try await updatesPut(try t.path(),["enabled":enabled]);try decoder.decode(UpdateReplySaveReceipt.self,from:data).check(userId,t,enabled)
    }
    /// Raw post detail is never presented by itself: the caller still requires
    /// the subsequent verified discussion projection to agree with this identity.
    func readDiscussionPost(_ root:String)async throws->UpdateNote {
        guard Self.validUpdateId(root) else{throw Failure(kind:.validation,message:"Invalid post.")}
        let note:UpdateNote=try await signedFreshRead("/api/v2/updates/posts/"+root)
        guard note.id==root,["post","quote"].contains(note.kind),note.allowedProjection,note.body.unicodeScalars.count<=5000
        else{throw Failure(kind:.validation,message:"Post detail could not be confirmed.")};return note
    }
    func readUpdateThread(_ input:UpdateThreadWindow)async throws->UpdateThreadPage{
        let page:UpdateThreadPage=try await signedFreshRead(try input.path())
        return try page.checked(userId,input)
    }
    func updateDiscussion(root:String,before:String?) async throws -> UpdateDiscussion {
        guard Self.validUpdateId(root),before.map({(Int64($0) ?? 0)>0}) != false else{throw Failure(kind:.validation,message:"Replies unavailable.")}
        let result:UpdateDiscussion=try await signedFreshRead("/api/v2/updates/posts/\(root)/replies?order=latest"+(before.map{"&before="+$0} ?? ""))
        return try result.checked(owner:userId,root:root,before:before)
    }
    func readUpdateReportHistory(_ r:UpdateReportReviewPage)async throws->UpdateReportHistory{
        guard !userId.isEmpty,authToken?.isEmpty==false,r.valid else{throw Failure(kind:.validation,message:"Report history unavailable.")}
        let data=try await postRaw("/api/v2/updates/reports/history",body:["cursor":r.cursor,"afterPostId":r.after],rejectsRedirects:true,noStore:true)
        return try decoder.decode(UpdateReportHistory.self,from:data).checked(userId,r)
    }
    func readUpdateCases(_ r:UpdateCaseRequest)async throws->UpdateAuthorCases{
        let value:UpdateAuthorCases=try await signedFreshRead(try r.path())
        return try value.checked(userId,r)
    }
    func readUpdateCase(_ t:UpdateCaseTarget)async throws->UpdateAuthorCase{
        let value:UpdateAuthorCaseReceipt=try await signedFreshRead(try t.path())
        return try value.checked(userId,t)
    }
    func submitUpdateAppeal(_ t:UpdateCaseTarget,statement:String)async throws->UpdateAuthorCase{
        let text=statement.trimmingCharacters(in:.whitespacesAndNewlines)
        guard (1...1000).contains(text.unicodeScalars.count),!text.utf8.contains(0) else{throw Failure(kind:.validation,message:"Review the appeal text.")}
        let data=try await updatesPut(try t.path(),["statement":text])
        return try decoder.decode(UpdateAuthorCaseReceipt.self,from:data).checked(userId,t,submitted:true)
    }
    func updateReport(post:String,reason:String,details:String="",replyRoot:String?=nil) async throws{
        guard !userId.isEmpty,authToken?.isEmpty==false,Self.validUpdateId(post),
              replyRoot.map({Self.validUpdateId($0) && $0 != post}) != false,
              ["spam","harassment","inappropriate","scam","other"].contains(reason),
              details.unicodeScalars.count<=500,!details.utf8.contains(0) else{
            throw Failure(kind:.validation,message:"Report unavailable.")
        }
        let route=replyRoot.map{"/api/v2/updates/posts/"+$0+"/discussion/"+post+"/report"} ?? "/api/v2/updates/posts/"+post+"/report"
        let raw=try await postRaw(route+"?receipt=1",body:["reason":reason,"details":details],rejectsRedirects:true)
        struct Receipt:Decodable{let received:Bool;let viewerId,postId:String;let rootId:String?}
        let receipt=try decoder.decode(Receipt.self,from:raw)
        guard receipt.received,receipt.viewerId==userId,receipt.postId==post,receipt.rootId==replyRoot else{throw Failure(kind:.validation,message:"Report not confirmed.")}
    }
    func readOwnedUpdate(post:String)async throws->UpdateOwnerEdit{
        guard Self.validUpdateId(post) else{throw Failure(kind:.validation,message:"Update unavailable.")}
        let edit:UpdateOwnerEdit=try await signedFreshRead("/api/v2/updates/posts/"+post+"/text?editor=1")
        return try edit.checked(owner:userId,post:post)
    }
    func writeOwnedUpdate(post:String,expected:Int64,body:String,media:[UpdateAttachmentInput])async throws->UpdateOwnerEdit{
        let text=body.trimmingCharacters(in:.whitespacesAndNewlines)
        guard Self.validUpdateId(post),expected>=0,expected<Int64.max,(!text.isEmpty || !media.isEmpty),
              UpdateDraftData(body:text,audience:"",media:media).valid else{throw Failure(kind:.validation,message:"Review the caption and attachment descriptions.")}
        let list=media.map{["id":$0.id,"description":$0.description]}
        let data=try await updatesPut("/api/v2/updates/posts/"+post+"/text?editor=1",["expectedRevision":expected,"body":text,"mediaDescriptions":list])
        let value=try decoder.decode(UpdateOwnerEdit.self,from:data).checked(owner:userId,post:post)
        guard value.body==text,value.media==media,(expected...expected+1).contains(value.revision) else{throw Failure(kind:.validation,message:"Update edit not confirmed.")};return value
    }
    func changeOwnedUpdate(post:String,action:UpdateOwnerAction)async throws{
        guard Self.validUpdateId(post),!userId.isEmpty,authToken?.isEmpty==false else{throw Failure(kind:.validation,message:"Update unavailable.")}
        let path="/api/v2/updates/posts/"+post
        let data:Data
        switch action{case .restrict:data=try await updatesPut(path+"/restrict?receipt=1",[:])
        case .delete:data=try await deleteRaw(path+"?receipt=1",body:[:],rejectsRedirects:true)}
        struct Proof:Decodable{let postId,viewerId,action:String}
        let proof=try decoder.decode(Proof.self,from:data)
        guard proof.viewerId==userId,proof.postId==post,proof.action==action.rawValue else{throw Failure(kind:.validation,message:"Update action not confirmed.")}
    }
    func readUpdateRankControls()async throws->UpdateRankControls{
        let value:UpdateRankControls=try await signedFreshRead("/api/v2/updates/preferences?receipt=1")
        return try value.checked(userId)
    }
    func writeUpdateRankControls(expected:UpdateRankControls,wanted:UpdateRankControls,reset:Bool)async throws->UpdateRankControls{
        _ = try expected.checked(userId);_ = try wanted.checked(userId)
        guard expected.revision==wanted.revision,expected.canSharePublicFollows==wanted.canSharePublicFollows,!reset || expected==wanted else{throw Failure(kind:.validation,message:"Review these settings again.")}
        let prior=try JSONSerialization.jsonObject(with:JSONEncoder().encode(expected))
        let d=try await updatesPut("/api/v2/updates/preferences?receipt=1",["expected":prior,"languages":wanted.languages,"learnFromActivity":wanted.learnFromActivity,"recordFeedImpressions":wanted.recordFeedImpressions,"sharePublicFollowsForDiscovery":wanted.sharePublicFollowsForDiscovery,"resetLearning":reset])
        let proof=try decoder.decode(UpdateRankControlsReceipt.self,from:d),v=try proof.preferences.checked(userId)
        guard proof.resetApplied==reset,v.revision>=expected.revision,((expected==wanted && !reset) || v.revision>expected.revision),
              v.languages==wanted.languages,v.learnFromActivity==wanted.learnFromActivity,v.recordFeedImpressions==wanted.recordFeedImpressions,
              v.sharePublicFollowsForDiscovery==wanted.sharePublicFollowsForDiscovery,v.canSharePublicFollows==wanted.canSharePublicFollows else{
            throw Failure(kind:.validation,message:"Feed settings were not confirmed.")
        };return v
    }
    func readUpdateDraft()async throws -> UpdateDraftWindow{
        let draft:UpdateDraftWindow=try await signedFreshRead("/api/v2/updates/draft")
        return try draft.checked(userId)
    }
    func clearReviewedUpdateDraft(expected:Int64)async throws{
        guard !userId.isEmpty,authToken?.isEmpty==false,expected>0,expected<Int64.max else{throw Failure(kind:.validation,message:"Review the saved copy first.")}
        let raw=try await postRaw("/api/v2/updates/draft/clear",body:["expectedRevision":expected],rejectsRedirects:true)
        struct Receipt:Decodable{let viewerId,state:String;let reviewedRevision,revision:Int64}
        let receipt=try decoder.decode(Receipt.self,from:raw)
        guard receipt.viewerId==userId,receipt.reviewedRevision==expected,receipt.revision==expected+1,receipt.state=="absent" else{throw Failure(kind:.validation,message:"Saved copy clearance was not confirmed.")}
    }
    func writeUpdateDraft(expected:Int64,data:UpdateDraftData)async throws->UpdateDraftWindow {
        guard expected>=0,expected<Int64.max,data.valid else{throw Failure(kind:.validation,message:"Review your draft.")}
        let d=try JSONSerialization.jsonObject(with:JSONEncoder().encode(data))
        let raw=try await updatesPut("/api/v2/updates/draft",["expectedRevision":expected,"draft":d])
        let r=try decoder.decode(UpdateDraftWindow.self,from:raw).checked(userId)
        guard r.revision==expected+1,let saved=r.draft,saved.body==data.body,saved.audience==data.audience,
              (saved.language ?? "")==(data.language ?? ""),(saved.media ?? [])==(data.media ?? []),(saved.topics ?? [])==(data.topics ?? []) else{
            throw Failure(kind:.validation,message:"Saved draft was not confirmed.")
        };return r
    }
    func uploadUpdateAttachment(bytes:Data,mime:String,key:String) async throws -> String {
        guard !userId.isEmpty,authToken?.isEmpty==false,(1...10*1024*1024).contains(bytes.count),["image/jpeg","image/png","video/mp4"].contains(mime),
              Self.validUpdateId(key) else{throw Failure(kind:.validation,message:"Choose JPEG, PNG or MP4 up to 10 MiB.")}
        let hash=SHA256.hash(data:bytes).map{String(format:"%02x",$0)}.joined()
        var r=URLRequest(url:url("/api/v2/updates/media?receipt=1"),cachePolicy:.reloadIgnoringLocalCacheData,timeoutInterval:35)
        r.httpMethod="POST";r.httpBody=bytes;r.setValue(mime,forHTTPHeaderField:"Content-Type");r.setValue(key,forHTTPHeaderField:"Idempotency-Key")
        r.setValue("no-cache, no-store",forHTTPHeaderField:"Cache-Control")
        let data=try await send(r,timeoutCap:35,rejectsRedirects:true)
        let p=try decoder.decode(UpdateUploadProof.self,from:data)
        guard p.viewerId==userId,p.clientId==key,p.mime==mime,p.inputSha256==hash,Self.validUpdateId(p.id) else{
            throw Failure(kind:.validation,message:"Upload was not confirmed.")
        }
        return p.id
    }
    func updatePublicationStatus(key:String,cancel:Bool=false)async throws->UpdateSendState{
        guard Self.validUpdateId(key),key.utf8.count>=16 else{throw Failure(kind:.validation,message:"Invalid publication receipt.")}
        let path="/api/v2/updates/publication-receipts/"+key
        let r:UpdatePublicationStatus
        if cancel{r=try decoder.decode(UpdatePublicationStatus.self,from:await updatesPut(path+"/cancel",[:]))}
        else{r=try await signedFreshRead(path)}
        guard r.viewerId==userId,r.clientId==key,(!cancel || r.state != .notObserved) else{throw Failure(kind:.validation,message:"Publication receipt not confirmed.")};return r.state
    }
    func publishTextUpdate(clientId: String, body: String, audience: String, target: UpdateTarget = UpdateTarget(kind:.post),media:[UpdateAttachmentInput]=[],draft:UpdateDraftSettings=UpdateDraftSettings(),stillAuthorized:@MainActor @Sendable ()->Bool) async throws -> String {
        guard !userId.isEmpty, authToken?.isEmpty == false, ["public","connections"].contains(audience) else {
            throw Failure(kind: .validation, message: "Review the audience before publishing.")
        }
        guard media.count<=8,Set(media.map(\.id)).count==media.count,media.allSatisfy({Self.validUpdateId($0.id) && $0.description.unicodeScalars.count<=1000 && !$0.description.utf8.contains(0)}),
              target.kind != .repost || media.isEmpty else{throw Failure(kind:.validation,message:"Review the attachments.")}
        var fields:[String:Any]=["clientId":clientId,"body":body,"kind":target.kind.rawValue,"audience":audience,
            "media":media.map{["id":$0.id,"description":$0.description]}]
        if let revision=draft.revision{guard target.kind == .post,revision>0 else{throw Failure(kind:.validation,message:"Draft scope unavailable.")};fields["draftRevision"]=revision}
        if let lang=draft.language,!lang.isEmpty{fields["language"]=lang};if !draft.topics.isEmpty{fields["topics"]=draft.topics}
        if target.kind != .post {
            guard let id=target.post,Self.validUpdateId(id) else{throw Failure(kind:.validation,message:"Update unavailable.")}
            fields[target.kind == .reply ? "parentId" : "originalId"]=id
        }
        let journal=UpdatePublicationJournal.shared
        try await journal.reserve(owner:userId,gateway:baseURL,key:clientId)
        try Task.checkCancellation()
        guard await stillAuthorized() else{throw Failure(kind:.auth,message:"Updates session changed.")}
        let parent = target.kind == .reply ? target.post : nil
        let route = parent.map{"/api/v2/updates/posts/"+$0+"/discussion"} ?? "/api/v2/updates/posts?receipt=1"
        let raw = try await postRaw(route,body:fields,rejectsRedirects:true)
        let receipt = try decoder.decode(UpdatePublication.self,from:raw)
        guard Self.validUpdateId(receipt.id),receipt.viewerId==userId,receipt.clientId==clientId,receipt.parentId==parent,receipt.id != parent else { throw Failure(kind: .validation, message: "Publication not confirmed.") }
        try? await journal.clear(owner:userId,gateway:baseURL,key:clientId)
        return receipt.id
    }
    func reviewRisingUpdates(_ r:UpdateTrendRequest)async throws->UpdateTrendPage{
        guard !userId.isEmpty,authToken?.isEmpty==false,r.valid else{throw Failure(kind:.validation,message:"Invalid public topic request.")}
        let data=try await postRaw("/api/v2/updates/trends/review",body:["requestId":r.requestId,"language":r.language,"topic":r.topic,"cursor":r.cursor,"openId":r.openId],rejectsRedirects:true,noStore:true)
        return try decoder.decode(UpdateTrendPage.self,from:data).checked(userId,r)
    }
    func searchPublicUpdates(_ input:UpdateSearchRequest)async throws->UpdateSearchPage{
        guard input.valid,!userId.isEmpty,authToken?.isEmpty==false else{throw Failure(kind:.validation,message:"Open a signed-in search first.")}
        var r=URLRequest(url:url("/api/v2/updates/search/review"),cachePolicy:.reloadIgnoringLocalCacheData)
        r.httpMethod="POST";r.setValue("application/json",forHTTPHeaderField:"Content-Type");r.setValue("no-cache, no-store",forHTTPHeaderField:"Cache-Control")
        r.httpBody=try JSONEncoder().encode(["query":input.query,"requestId":input.requestId,"cursor":input.cursor,"openId":input.openId])
        let raw=try await send(r,timeoutCap:6,rejectsRedirects:true)
        return try decoder.decode(UpdateSearchPage.self,from:raw).checked(userId,input)
    }
    func readUpdateManaged(kind:UpdateRelationKind,after:String?,revision:Int64?)async throws->UpdateManagedPage{
        guard (after==nil)==(revision==nil),after.map(Self.validUpdateId) != false,revision.map({$0>=0}) != false else{throw Failure(kind:.validation,message:"Invalid relationship cursor.")}
        let suffix=(after.flatMap{a in revision.map{"&after="+a+"&revision="+String($0)}} ?? "")
        let page:UpdateManagedPage=try await signedFreshRead("/api/v2/updates/"+kind.path+"?receipt=1"+suffix)
        return try page.checked(userId,kind:kind,after:after,generation:revision)
    }
    func removeUpdateManaged(kind:UpdateRelationKind,page:UpdateManagedPage,entry:UpdateManagedAccount)async throws{
        guard page.viewerId==userId,page.relationship==kind.rawValue,page.items.contains(where:{$0.id==entry.id}),entry.id != userId,Self.validUpdateId(entry.id) else{throw Failure(kind:.validation,message:"Review this relationship again.")}
        let expected:[String:Any]=["viewerId":userId,"authorId":entry.id,"relationship":kind.rawValue,"revision":page.revision]
        let raw=try await updatesPut("/api/v2/updates/"+kind.path+"/"+entry.id+"?manage=1",["enabled":false,"expected":expected])
        guard try decoder.decode(UpdateManagedReceipt.self,from:raw).valid(userId,kind:kind,from:page,entry:entry) else{throw Failure(kind:.validation,message:"The relationship change was not confirmed.")}
    }
    func readUpdateFollow(_ target:UpdateFollowTarget)async throws->UpdateFollowCard {
        guard target.valid(userId) else{throw Failure(kind:.validation,message:"Updates author unavailable.")}
        let v:UpdateFollowCard=try await signedFreshRead("/api/v2/updates/following/"+target.authorId+"?post="+target.postId+"&role="+target.role)
        return try v.checked(userId,target)
    }
    func writeUpdateFollow(_ target:UpdateFollowTarget,expected:UpdateFollowReview,enabled:Bool)async throws->UpdateFollowReview{
        _ = try expected.checked(userId,target)
        let old=try JSONSerialization.jsonObject(with:JSONEncoder().encode(expected))
        let data=try await updatesPut("/api/v2/updates/following/"+target.authorId+"?review=1&post="+target.postId+"&role="+target.role,["expected":old,"enabled":enabled])
        return try decoder.decode(UpdateFollowReceipt.self,from:data).checked(userId,target,expected,enabled)
    }
    func muteUpdateAuthor(_ author:String,enabled:Bool)async throws {
        guard author != userId,Self.validUpdateId(author) else{throw Failure(kind:.validation,message:"Choose another account.")}
        let d=try await updatesPut("/api/v2/updates/mutes/"+author+"?receipt=1",["enabled":enabled])
        let p=try decoder.decode(UpdateRelationReceipt.self,from:d)
        guard p.viewerId==userId,p.authorId==author,p.relationship=="mute",p.enabled==enabled else{throw Failure(kind:.validation,message:"Mute change not confirmed.")}
    }
    // Files are private to active playback, never general feed caches. Recover leftovers
    // from an interrupted process without removing another sheet's active movie.
    private static let updatesMovieProcess:String = {
        let owner=UUID().uuidString.lowercased(),base=FileManager.default.temporaryDirectory
        let pattern=#"^anuxeve-update-[a-f0-9-]{36}\.[a-f0-9-]{36}\.mp4$"#
        if let files=try? FileManager.default.contentsOfDirectory(at:base,includingPropertiesForKeys:nil){
            for f in files where f.lastPathComponent.range(of:pattern,options:.regularExpression) != nil {try? FileManager.default.removeItem(at:f)}
        }
        return owner
    }()
    static func prepareUpdatesMovieFiles(){_ = updatesMovieProcess}
    func reviewUpdateMovie(_ id:String)async throws{
        guard Self.validUpdateId(id),!userId.isEmpty,let token=authToken,!token.isEmpty else{throw Failure(kind:.validation,message:"Video is unavailable.")}
        let address=url("/api/v2/updates/media/"+id)
        var request=URLRequest(url:address,cachePolicy:.reloadIgnoringLocalCacheData,timeoutInterval:4.5)
        request.httpMethod="HEAD";request.setValue("no-cache, no-store",forHTTPHeaderField:"Cache-Control")
        let (_,raw)=try await Self.protectedStoryMediaSession.data(for:Self.authorized(request,token:token),delegate:SignedGatewayNoRedirect())
        guard let r=raw as? HTTPURLResponse,r.url==address,r.statusCode==200,r.mimeType=="video/mp4",
              r.value(forHTTPHeaderField:"X-Anuxeve-Update-Viewer")==userId,r.value(forHTTPHeaderField:"X-Anuxeve-Update-Media")==id,
              r.value(forHTTPHeaderField:"X-Anuxeve-Update-Variant")=="original" else{throw Failure(kind:.validation,message:"Video is no longer available.")}
    }
    func updateMovieFile(_ id:String) async throws -> URL {
        guard Self.validUpdateId(id),!userId.isEmpty,let token=authToken,!token.isEmpty else{throw Failure(kind:.validation,message:"Video is unavailable.")}
        var length:Int64 = 0
        let bytes=try await downloadProtectedPhoto(url("/api/v2/updates/media/"+id),token:token,mediaTypes:["video/mp4"]) { r in
            length=r.expectedContentLength
            return (1...10*1024*1024).contains(length) && r.value(forHTTPHeaderField:"X-Anuxeve-Update-Viewer")==userId &&
                r.value(forHTTPHeaderField:"X-Anuxeve-Update-Media")==id && r.value(forHTTPHeaderField:"X-Anuxeve-Update-Variant")=="original"
        }
        try Task.checkCancellation()
        guard bytes.count==Int(length) else{throw Failure(kind:.validation,message:"Video was incomplete.")}
        let file=FileManager.default.temporaryDirectory.appendingPathComponent("anuxeve-update-"+Self.updatesMovieProcess+"."+UUID().uuidString.lowercased()+".mp4")
        do {try bytes.write(to:file,options:[.atomic,.completeFileProtection]);try Task.checkCancellation();return file}
        catch{try? FileManager.default.removeItem(at:file);throw error}
    }
    func updatePicture(_ media: UpdateAttachment) async throws -> Data {
        guard !userId.isEmpty, let token = authToken, !token.isEmpty, Self.validUpdateId(media.id),
              ["image/jpeg","image/png"].contains(media.mime) || (media.mime == "video/mp4" && media.hasPoster) else {
            throw Failure(kind: .validation, message: "Picture is unavailable.")
        }
        let poster = media.mime == "video/mp4"
        let address = url("/api/v2/updates/media/\(media.id)" + (poster ? "?variant=poster" : ""))
        return try await downloadProtectedPhoto(address,token:token) { response in
            response.mimeType == (poster ? "image/jpeg" : media.mime) && response.value(forHTTPHeaderField:"X-Anuxeve-Update-Media")==media.id && response.value(forHTTPHeaderField:"X-Anuxeve-Update-Viewer")==userId &&
                response.value(forHTTPHeaderField:"X-Anuxeve-Update-Variant")==(poster ? "poster" : "original")
        }
    }

    func nativeVideoQualityLeaseMillis(voice: Bool = false) async throws -> Int64 {
        struct Receipt: Decodable {
            let version: Int
            let ownerId: String
            let validForMillis: Int64
        }
        let r: Receipt = try await signedFreshRead(voice ? "/api/anuxeve/call-voice-quality" : "/api/anuxeve/call-video-quality", timeoutCap: 0.8)
        guard r.version == 1, r.ownerId == userId, (0...25_000).contains(r.validForMillis) else {
            throw Failure(kind: .validation, message: "Call video quality was not confirmed.")
        }
        return r.validForMillis
    }

    func anuxeveCallConfig()async throws->[PulseIceServer]?{
        let r:AnuxeveNativeCallConfig=try await signedFreshRead("/api/v2/calls/config")
        guard r.ownerId==userId else{throw Failure(kind:.validation,message:"Call configuration owner mismatch.")}
        if !r.available{
            guard r.iceServers.isEmpty else{throw Failure(kind:.validation,message:"Invalid call availability.")}
            return nil
        }
        guard !r.iceServers.isEmpty,r.iceServers.count<=4,r.iceServers.allSatisfy({ ice in
            !ice.urls.isEmpty && ice.urls.count<=4 && ice.urls.allSatisfy{$0.hasPrefix("turn:") || $0.hasPrefix("turns:")} &&
            ice.username?.isEmpty==false && ice.credential?.isEmpty==false
        }),let expiry=r.expiresAt,let date=ISO8601DateFormatter().date(from:expiry),date>Date() else{
            throw Failure(kind:.validation,message:"Call relay credentials are invalid or expired.")
        }
        return r.iceServers
    }
    func confirmNativeCallAlert(_ alert:PulseNativeCallAlert) async throws->Date{
        guard let expiry=try await nativeCallAlertState(alert) else{
            throw Failure(kind:.validation,message:"Call alert unavailable.")
        }
        return expiry
    }

    /// An exact authenticated not-ringing receipt returns nil; unknowns throw.
    func nativeCallAlertState(_ alert:PulseNativeCallAlert, timeoutCap:TimeInterval=6) async throws->Date?{
        struct Receipt:Decodable{
            let version:Int
            let ownerId:String,conversationId:String,callId:String,kind:String
            let ringing:Bool
            let expiresAt:String?
        }
        func unavailable()->Failure {Failure(kind:.validation,message:"Call alert unavailable.")}
        guard alert.validFor(owner:userId,gateway:baseURL.absoluteString) else{throw unavailable()}
        let receipt:Receipt=try await signedFreshRead("/api/v2/native-call-alerts/\(q(alert.callId))?kind=\(q(alert.kind))&roomId=\(q(alert.roomId))", timeoutCap:timeoutCap)
        try Task.checkCancellation()
        let now=Date()
        guard receipt.version==1,receipt.ownerId==userId,receipt.conversationId==alert.roomId,
              receipt.callId==alert.callId,receipt.kind==alert.kind else{throw unavailable()}
        if !receipt.ringing{
            guard receipt.expiresAt==nil else{throw unavailable()}
            return nil
        }
        guard let expires=PulseFormat.date(receipt.expiresAt),expires>now,
              expires.timeIntervalSince(now)<=120 else{throw unavailable()}
        let effectiveExpiry = min(expires, alert.expires)
        return effectiveExpiry > now ? effectiveExpiry : nil
    }

    func anuxeveCallFeed(after: Int64, retainedCallId: String? = nil) async throws -> AnuxeveNativeCallFeed {
        let path = "/api/v2/native-calls/feed?after=\(after)&mediaLeaseVersion=1" +
            (retainedCallId.map { "&retainedCallId=" + q($0) } ?? "")
        let page: AnuxeveNativeCallFeed = try await signedFreshRead(path)
        guard page.confirmed(userId, after: after), page.confirmsMediaLease(retainedCallId) else {
            throw Failure(kind: .validation, message: "Call feed not confirmed.")
        }
        return page
    }
    func anuxeveCallSend(event: String, payload: [String: Any],
                         retryWhile: (@MainActor () -> Bool)? = nil) async throws {
        guard authToken?.isEmpty == false, !userId.isEmpty else { throw Failure(kind: .auth, message: "Sign in again.") }
        let nonce = UUID().uuidString
        let path = "/api/v2/native-calls/signals?receiptNonce=" + q(nonce)
        var request = URLRequest(url: url(path), cachePolicy: .reloadIgnoringLocalCacheData)
        request.httpMethod = "POST"
        request.setValue("application/json", forHTTPHeaderField: "Content-Type")
        request.httpBody = try JSONSerialization.data(withJSONObject: ["event": event, "payload": payload])
        func submit() async throws {
            let raw = try await send(request, timeoutCap: 3, rejectsRedirects: true)
            let ack = try decoder.decode(AnuxeveNativeCallAck.self, from: raw)
            guard ack.ownerId == userId, ack.event == event, ack.callId == payload["callId"] as? String,
                  ack.accepted, ack.confirmedScope(nonce: nonce, payload: payload) else {
                throw Failure(kind: .validation, message: "Call signal not acknowledged.")
            }
        }
        do {
            try await submit()
        } catch {
            let failure = error as? Failure
            let transportError = (error as? URLError).map {
                [URLError.Code.timedOut, .networkConnectionLost, .notConnectedToInternet, .cannotConnectToHost,
                 .cannotFindHost, .dnsLookupFailed].contains($0.code)
            } ?? false
            let ambiguous = transportError || failure?.kind == .network || [408, 502, 504].contains(failure?.status ?? 0)
            guard ambiguous, !Task.isCancelled, let retryWhile, await retryWhile() else { throw error }
            try await Task.sleep(nanoseconds: UInt64.random(in: 180_000_000..<340_000_000))
            guard !Task.isCancelled, await retryWhile() else { throw error }
            try await submit()
        }
    }
    /// Account-bound invalidations only. All state comes from the normal
    /// authenticated snapshot, even when the stream requests a refresh.
    func anuxeveRefreshStream(onRefresh: @MainActor @Sendable () -> Void,
                              onRetirementHint: @MainActor @Sendable () async -> Void) async -> Bool {
        struct Frame: Decodable { let ownerId: String; let kind: String }
        guard let token = authToken, !token.isEmpty, !userId.isEmpty else { return false }
        let address = url("/api/v2/events")
        var request = URLRequest(url: address, cachePolicy: .reloadIgnoringLocalCacheData, timeoutInterval: 9)
        request.setValue("text/event-stream", forHTTPHeaderField: "Accept")
        let started = ProcessInfo.processInfo.systemUptime
        var confirmed = false
        var verifyRetirement = false
        do {
            let (body, response) = try await session.bytes(for: Self.authorized(request, token: token), delegate: SignedGatewayNoRedirect())
            guard let http = response as? HTTPURLResponse, http.url == address else { return false }
            if http.statusCode == 401 { await onRetirementHint(); return false }
            guard http.statusCode == 200, http.mimeType == "text/event-stream" else { return false }
            var line = Data()
            var received = 0
            var event: String?
            var data: Data?
            for try await byte in body {
                received += 1
                guard received <= 128 * 1024 else { return false }
                if received % 256 == 1 {
                    try Task.checkCancellation()
                    guard ProcessInfo.processInfo.systemUptime - started < 27 else { break }
                }
                if byte != 10 {
                    guard line.count < 1024 else { return false }
                    line.append(byte)
                    continue
                }
                if line.last == 13 { line.removeLast() }
                guard let field = String(data: line, encoding: .utf8) else { return false }
                line.removeAll(keepingCapacity: true)
                if field.isEmpty {
                    let kind = event
                    let payload = data
                    event = nil
                    data = nil
                    guard let kind, let payload, kind == "refresh" || kind == "closed" else { continue }
                    let frame = try decoder.decode(Frame.self, from: payload)
                    guard frame.ownerId == userId, frame.kind == kind else { return false }
                    try Task.checkCancellation()
                    if kind == "closed" {
                        verifyRetirement = true
                        break
                    }
                    // A connection welcome doesn't demand a second full sync.
                    if confirmed { await onRefresh() }
                    confirmed = true
                } else if field.hasPrefix("event:") {
                    guard event == nil else { return false }
                    let value = field.dropFirst(6)
                    event = String(value.first == " " ? value.dropFirst() : value)
                } else if field.hasPrefix("data:") {
                    guard data == nil else { return false }
                    let value = field.dropFirst(5)
                    data = Data((value.first == " " ? value.dropFirst() : value).utf8)
                }
            }
        } catch {
            // Polling stays available when a gateway cannot stream.
        }
        if verifyRetirement, !Task.isCancelled { await onRetirementHint() }
        return confirmed
    }

    /// A typed signed session read is authoritative; the stream frame is not.
    enum SignedSessionProofError: Error { case credentialRetired }

    func confirmAnuxeveSession() async throws {
        struct Identity: Decodable { let id: String }
        struct Proof: Decodable { let sessionProofVersion: Int; let ownerId: String; let user: Identity }
        do {
            let proof: Proof = try await signedFreshRead("/api/anuxeve/auth/session", timeoutCap: 4)
            guard proof.sessionProofVersion == 1, proof.ownerId == userId, proof.user.id == userId else {
                throw Failure(kind: .validation, message: "Sign-in proof did not match the original session.")
            }
        } catch let rejection as Failure
            where rejection.status == 401 && rejection.code == "credential_unavailable" &&
                  rejection.credentialProofVersion == 1 {
            throw SignedSessionProofError.credentialRetired
        }
    }

    func anuxeveRoomPresence(room:String) async throws -> AnuxeveRoomPresence {
        let result:AnuxeveRoomPresence=try await signedFreshRead("/api/v2/rooms/\(q(room))/presence")
        guard result.confirmed(owner:userId,room:room) else{throw CocoaError(.coderInvalidValue)}
        return result
    }

    func anuxeveLive()async throws->AnuxeveLiveSnapshot{
        let r: AnuxeveLiveSnapshot = try await signedFreshRead("/api/v2/native-live?userId=\(q(userId))")
        guard r.confirmed(userId) else{throw Failure(kind:.validation,message:"Live session not confirmed.")}
        return r
    }
    func anuxevePresence(profileAudio:Bool,activityRevision:Int64)async throws->Int64{
        struct Receipt:Decodable{let ownerId:String;let ok:Bool;let activityRevision:Int64}
        var body:[String:Any]=["profileAudio":profileAudio]
        if activityRevision>0 { body["activityRevision"]=activityRevision }
        let raw=try await postRaw("/api/v2/presence",body:body, timeoutCap: 4, rejectsRedirects: true)
        let r=try decoder.decode(Receipt.self,from:raw)
        guard r.ownerId == userId, r.ok, r.activityRevision >= 0 else {
            throw Failure(kind: .validation, message: "Presence not confirmed.")
        }
        return r.activityRevision
    }
    func anuxeveTyping(room:String,active:Bool)async throws{
        struct Receipt:Decodable{let ownerId:String,roomId:String;let active:Bool}
        guard authToken?.isEmpty == false, !userId.isEmpty else { throw Failure(kind: .auth, message: "Sign in again.") }
        let raw = try await postRaw("/api/v2/rooms/\(q(room))/typing", body: ["active":active], rejectsRedirects: true)
        let r=try decoder.decode(Receipt.self,from:raw)
        guard r.ownerId==userId,r.roomId==room else{throw Failure(kind:.validation,message:"Typing not confirmed.")}
    }
    // reads
    public func conversations() async throws -> [WireConversationSummary] {
        guard authToken?.isEmpty == false else { throw Failure(kind: .auth, message: "Sign in to refresh the inbox.") }
        let path = "/api/conversations?userId=\(q(userId))"
        let request = URLRequest(url: url(path), cachePolicy: .reloadIgnoringLocalCacheData, timeoutInterval: 12)
        let data = try await send(request, rejectsRedirects: true)
        let page = try decoder.decode(WireConversationsPage.self, from: data)
        let rooms = page.conversations
        guard rooms.allSatisfy({ !$0.id.isEmpty }), Set(rooms.map(\.id)).count == rooms.count else {
            throw Failure(kind: .validation, message: "The inbox contains invalid or duplicate rooms.")
        }
        if page.carriesNativeSnapshotProof {
            guard page.inboxVersion == 1, page.ownerId == userId, page.complete == true, rooms.allSatisfy({ room in
                let ids = room.members.map(\.id)
                return ids.filter { $0 == userId }.count == 1 && ids.allSatisfy { !$0.isEmpty } &&
                    Set(ids).count == ids.count && (room.isSelf != true || (!room.isGroup && ids.count == 1))
            }) else { throw Failure(kind: .validation, message: "A complete inbox was not confirmed for this account.") }
        }
        try Task.checkCancellation()
        return rooms
    }

    /// Timeline pages: newest-first page (limit=200 default), older pages via
    /// the `before` cursor (ISO of the oldest loaded), in-conversation search
    /// via `q` (server matches content + fileName), topic-filtered views
    /// via `topicId` (W2-DATA-B spec §0 - General is the unfiltered room) and
    /// D47 delta-sync refreshes via `since` (only rows strictly newer).
    /// Pure query building lives in messagesPath so unit tests can pin the
    /// wire shape without network.
    private struct RoomReadScope: Decodable {
        let carriesScope: Bool
        let version: Int?
        let ownerId: String?
        let conversationId: String?

        enum CodingKeys: String, CodingKey { case historyScopeVersion, ownerId, conversationId }

        init(from decoder: Decoder) throws {
            let fields = try decoder.container(keyedBy: CodingKeys.self)
            carriesScope = fields.contains(.historyScopeVersion) || fields.contains(.ownerId)
            version = try fields.decodeIfPresent(Int.self, forKey: .historyScopeVersion)
            ownerId = try fields.decodeIfPresent(String.self, forKey: .ownerId)
            conversationId = try fields.decodeIfPresent(String.self, forKey: .conversationId)
        }
    }

    private func signedRoomRead(_ path: String, conversationId: String, rejectsRedirects: Bool = true, timeoutCap:TimeInterval=6) async throws -> Data {
        guard !conversationId.isEmpty, !userId.isEmpty, let authToken, !authToken.isEmpty else {
            throw Failure(kind: .auth, message: "Sign in to refresh this chat.")
        }
        var request = URLRequest(url: url(path), cachePolicy: .reloadIgnoringLocalCacheData)
        request.httpMethod = "GET"
        request.setValue("no-cache, no-store", forHTTPHeaderField: "Cache-Control")
        let data = try await send(request, timeoutCap: timeoutCap, rejectsRedirects: rejectsRedirects)
        // Older deployments do not echo the scope. Their replies still must
        // come from this signed transport and pass endpoint-specific validation.
        _ = try confirmRoomReadScope(data, conversationId: conversationId)
        return data
    }

    private func confirmRoomReadScope(_ data: Data, conversationId: String) throws -> Bool {
        let scope = try decoder.decode(RoomReadScope.self, from: data)
        guard !scope.carriesScope || (scope.version == 1 && scope.ownerId == userId && scope.conversationId == conversationId) else {
            throw Failure(kind: .validation, message: "The response belongs to a different account or conversation.")
        }
        return scope.carriesScope
    }

    func threadCounts(room: String, roots: [String]) async throws -> (counts: [String: Int], validForMs: Int) {
        struct Item: Decodable { let rootId: String; let available: Bool; let replyCount: Int? }
        struct Proof: Decodable {
            let threadCountVersion: Int
            let ownerId: String
            let roomId: String
            let validForMs: Int
            let items: [Item]
        }
        guard authToken?.isEmpty == false, !room.isEmpty, (1...48).contains(roots.count),
              Set(roots).count == roots.count else {
            throw Failure(kind: .validation, message: "Choose the current thread roots.")
        }
        let data = try await postRaw("/api/v2/rooms/\(q(room))/thread-counts?retainedThread=1", body: ["rootIds": roots], rejectsRedirects: true)
        let proof = try decoder.decode(Proof.self, from: data)
        guard proof.threadCountVersion == 1, proof.ownerId == userId, proof.roomId == room,
              (0...25_000).contains(proof.validForMs), proof.items.map(\.rootId) == roots,
              proof.items.allSatisfy({ $0.available ? ($0.replyCount.map { $0 >= 0 } == true) : $0.replyCount == nil }) else {
            throw Failure(kind: .validation, message: "Thread totals were not confirmed.")
        }
        return (Dictionary(uniqueKeysWithValues: proof.items.map { ($0.rootId, $0.replyCount ?? 0) }), proof.validForMs)
    }

    public func messageWindow(conversationId: String, anchorId: String? = nil, threadId: String? = nil,
                              before: WireMessageWindowPosition? = nil, after: WireMessageWindowPosition? = nil,
                              center: WireMessageWindowPosition? = nil, rejectsRedirects: Bool = true) async throws -> WireMessageWindow {
        var query = URLComponents()
        query.queryItems = [("messageId", anchorId), ("threadId", threadId),
            ("before", before?.createdAt), ("beforeId", before?.id),
            ("after", after?.createdAt), ("afterId", after?.id), ("center", center?.createdAt), ("centerId", center?.id), ("userId", userId)].compactMap { key, value in
                value.map { URLQueryItem(name: key, value: $0) }
            }
        let page: WireMessageWindow
        do {
            let data = try await signedRoomRead("/api/conversations/\(q(conversationId))/message-window?\(query.percentEncodedQuery ?? "")",
                                                conversationId: conversationId, rejectsRedirects: rejectsRedirects)
            page = try decoder.decode(WireMessageWindow.self, from: data)
        }
        catch let failure as Failure {
            if threadId != nil, [403, 404, 410].contains(failure.status ?? 0) {
                let expected = failure.status == 403 ? "thread_access" : failure.status == 404 ? "thread_missing" : "thread_gone"
                if failure.code != expected {
                    throw Failure(kind: .validation, message: "This reply or gateway could not be verified. Refresh the thread.", code: failure.code, status: 409)
                }
            }
            throw failure
        }
        let positions = page.messages.map { PulseHistoryCursor(createdAt: $0.createdAt, id: $0.id) }
        let older = page.olderCursor.map { PulseHistoryCursor(createdAt: $0.createdAt, id: $0.id) }
        let newer = page.newerCursor.map { PulseHistoryCursor(createdAt: $0.createdAt, id: $0.id) }
        let beforePosition = before.map { PulseHistoryCursor(createdAt: $0.createdAt, id: $0.id) }
        let afterPosition = after.map { PulseHistoryCursor(createdAt: $0.createdAt, id: $0.id) }
        guard (positions + [older, newer].compactMap { $0 }).allSatisfy({
            !$0.id.isEmpty && !$0.id.hasPrefix("local_") && PulseFormat.date($0.createdAt) != nil
        }), Set(positions.map(\.id)).count == positions.count,
              zip(positions, positions.dropFirst()).allSatisfy({ pair in pair.0.precedes(pair.1) }),
              !page.hasOlder || older != nil, !page.hasNewer || newer != nil,
              older == nil || !positions.contains(where: { $0.precedes(older!) }),
              newer == nil || !positions.contains(where: { newer!.precedes($0) }),
              beforePosition == nil || positions.allSatisfy({ $0.precedes(beforePosition!) }),
              afterPosition == nil || positions.allSatisfy({ afterPosition!.precedes($0) }) else {
            throw Failure(kind: .validation, message: "Invalid message window order or continuation.")
        }
        guard page.messageWindowVersion == 1, page.conversationId == conversationId, page.anchorId == anchorId,
              threadId == nil || page.threadId == threadId, page.messages.count <= 200,
              page.messages.allSatisfy({ $0.conversationId == conversationId && $0.parentId == page.threadId }),
              anchorId == nil || page.messages.contains(where: { $0.id == anchorId }) else {
            throw Failure(kind: .validation, message: "Unexpected message window.")
        }
        if let root = page.threadId {
            guard let parent = page.parent, parent.id == root, !root.isEmpty, !root.hasPrefix("local_"),
                  parent.conversationId == conversationId, parent.parentId == nil,
                  !page.messages.contains(where: { $0.id == root }) else {
                throw Failure(kind: .validation, message: "Unexpected thread parent.")
            }
        } else if page.parent != nil {
            throw Failure(kind: .validation, message: "Unexpected thread parent.")
        }
        return page
    }

    public func messages(
        conversationId: String,
        limit: Int = 200,
        before: String? = nil,
        query: String? = nil,
        topicId: String? = nil,
        since: String? = nil,
        syncFrom: String? = nil,
        syncCursor: String? = nil,
        beforeId: String? = nil
    ) async throws -> WireMessagesPage {
        let path = Self.messagesPath(
            conversationId: q(conversationId), limit: limit, before: before, query: query, topicId: topicId,
            since: since, syncFrom: syncFrom, syncCursor: syncCursor, beforeId: beforeId
        ) + "&userId=\(q(userId))"
        let data = try await signedRoomRead(path, conversationId: conversationId)
        let page = try decoder.decode(WireMessagesPage.self, from: data)
        let topic = topicId?.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !page.hasMore || !page.messages.isEmpty,
              Set(page.messages.map(\.id)).count == page.messages.count, page.messages.allSatisfy({
            !$0.id.isEmpty && !$0.id.hasPrefix("local_") && $0.conversationId == conversationId &&
                (topic == nil || topic == "" || $0.topicId == topic)
        }) else {
            throw Failure(kind: .validation, message: "The message page contains invalid or duplicate rows.")
        }
        return page
    }

    /// GET /api/conversations/{id}/messages?limit=&before=&q=&topicId=&since=
    /// - the exact pagination/search/topic contract from spec §0/§1 plus the
    /// D47 delta-sync cursor: `since` is an ISO date (validated by the route,
    /// 400 on junk) returning only rows STRICTLY NEWER than it, same shape
    /// and limits. Blank search strings, topic ids AND since cursors are
    /// omitted (the server would match nothing useful).
    static func messagesPath(
        conversationId: String,
        limit: Int,
        before: String?,
        query: String?,
        topicId: String? = nil,
        since: String? = nil,
        syncFrom: String? = nil,
        syncCursor: String? = nil,
        beforeId: String? = nil
    ) -> String {
        var path = "/api/conversations/\(conversationId)/messages?limit=\(limit)"
        if let before { path += "&before=\(queryEncoded(before))" }
        if let query {
            let trimmed = query.trimmingCharacters(in: .whitespacesAndNewlines)
            if !trimmed.isEmpty { path += "&q=\(queryEncoded(trimmed))" }
        }
        if let topicId {
            let trimmed = topicId.trimmingCharacters(in: .whitespacesAndNewlines)
            if !trimmed.isEmpty { path += "&topicId=\(queryEncoded(trimmed))" }
        }
        if let since {
            let trimmed = since.trimmingCharacters(in: .whitespacesAndNewlines)
            if !trimmed.isEmpty { path += "&since=\(queryEncoded(trimmed))" }
        }
        if let syncFrom { path += "&syncFrom=\(queryEncoded(syncFrom))" }
        if let syncCursor { path += "&syncCursor=\(queryEncoded(syncCursor))" }
        if let beforeId { path += "&beforeId=\(queryEncoded(beforeId))" }
        return path
    }

    /// Percent-encoding for query VALUES - plain `.urlQueryAllowed` keeps the
    /// reserved `&=?#+` literal, so a search string containing "&" would split
    /// into bogus params. Subtracting them forces percent-encoding.
    private static func queryEncoded(_ value: String) -> String {
        let allowed = CharacterSet.urlQueryAllowed.subtracting(CharacterSet(charactersIn: "&=?#+"))
        return value.addingPercentEncoding(withAllowedCharacters: allowed) ?? value
    }

    /// N3-b - every identity on this Pulse (contacts + onboarding picker).
    private struct DirectoryReadProof: Decodable {
        let version, limit: Int
        let viewerId, query, after: String
    }

    private struct ConfirmedDirectoryResponse: Decodable {
        let users: [WireUser]
        let nextCursor: String?
        let hasMore: Bool?
        let directoryScope: DirectoryReadProof?
    }

    private func directoryRead(_ path: String, query: String, after: String, limit: Int) async throws -> ConfirmedDirectoryResponse {
        let page: ConfirmedDirectoryResponse
        if authToken?.isEmpty == false { page = try await signedFreshRead(path) }
        else { page = try await get(path, rejectsRedirects: true) } // older public identity picker only
        guard page.users.allSatisfy({ !$0.id.isEmpty }), Set(page.users.map(\.id)).count == page.users.count else {
            throw Failure(kind: .server, message: "The contact directory response was not confirmed.")
        }
        if let scope = page.directoryScope {
            guard authToken?.isEmpty == false, scope.version == 1, scope.viewerId == userId, scope.query == query,
                  scope.after == after, scope.limit == limit, page.users.count <= limit,
                  let more = page.hasMore, more == (page.nextCursor != nil),
                  page.nextCursor.map({ !$0.isEmpty && $0 != after }) ?? true else {
                throw Failure(kind: .server, message: "The contact directory did not match this request.")
            }
        }
        return page
    }

    public func users(query: String = "") async throws -> [WireUser] {
        let path = query.isEmpty ? "/api/users" : "/api/users?q=" + Self.queryEncoded(query)
        return try await directoryRead(path, query: query, after: "", limit: 100).users
    }

    /// Onboarding - live @handle availability (web check-username).
    public func checkUsername(_ username: String) async throws -> WireUsernameCheck {
        let query = username.addingPercentEncoding(withAllowedCharacters: .urlQueryAllowed) ?? username
        return try await get("/api/users/check-username?username=\(query)")
    }

    /// Offline-first @handle verdict: live server first; when it can't answer
    /// (unreachable / route-less static CDN / 5xx) fall back to the repo's
    /// registry JSON, then a local verdict. Definitive 400/409 stay errors.
    public func checkUsernameWithFallback(_ username: String) async throws -> WireUsernameCheck {
        do {
            return try await checkUsername(username)
        } catch let failure as Failure where failure.status == 400 || failure.status == 409 {
            throw failure
        } catch {
            return await registryVerdict(username)
        }
    }

    /// Static CDN registry (registry/handles.json) → local verdict last resort.
    func registryVerdict(_ username: String) async -> WireUsernameCheck {
        do {
            let request = URLRequest(url: url("/registry/handles.json"))
            let data = try await send(request)
            let registry = try decoder.decode(WireHandleRegistry.self, from: data)
            let claimed = ((registry.taken ?? []) + (registry.reserved ?? [])).map { $0.lowercased() }
            if claimed.contains(username.lowercased()) {
                return WireUsernameCheck(available: false, suggestion: username + "_")
            }
            return WireUsernameCheck(available: true, suggestion: nil)
        } catch {
            if Self.reservedHandles.contains(username.lowercased()) {
                return WireUsernameCheck(available: false, suggestion: username + "_")
            }
            return WireUsernameCheck(available: true, suggestion: nil)
        }
    }

    /// Handles nobody may claim - mirrors registry/handles.json (offline net).
    static let reservedHandles: Set<String> = [
        "admin", "administrator", "root", "system", "support", "help", "team",
        "official", "moderator", "mod", "pulse", "staff", "security", "noreply",
        "notifications", "bot", "api", "gs",
    ]

    /// Onboarding - case-insensitive name lookup ("that's me - log in").
    /// 404 means the name is free - surfaced as nil, not an error.
    public func lookupUserByName(_ name: String) async throws -> WireUser? {
        let query = name.addingPercentEncoding(withAllowedCharacters: .urlQueryAllowed) ?? name
        do {
            let envelope: WireUserEnvelope = try await get("/api/users?name=\(query)")
            return envelope.user
        } catch let failure as Failure where failure.kind == .notFound {
            return nil
        }
    }

    /// N3-b - Hub wallet (real coins / gems / streak numbers).
    public func wallet() async throws -> WireWallet {
        let page: WireWalletPage = try await get("/api/hub/wallet?userId=\(userId)")
        return page.wallet ?? WireWallet(userId: nil, coins: nil, gems: nil, streak: nil, lastCheckIn: nil, checkedInToday: nil)
    }

    // writes
    /// Send a message - TEXT is the default (outbox parity); thread replies
    /// ride `parentId` (the thread-ROOT id - NEVER the inline-quote
    /// replyToId, spec §1.1), media sends carry their upload paths + sizes.
    /// Only non-nil fields enter the body; `kind` defaults to text (the
    /// server whitelist is text|image|audio|sticker|location|file).
    public func sendMessage(
        conversationId: String,
        clientId: String = UUID().uuidString,
        content: String,
        replyToId: String? = nil,
        parentId: String? = nil,
        imagePath: String? = nil,
        audioPath: String? = nil,
        durationMs: Double? = nil,
        filePath: String? = nil,
        fileName: String? = nil,
        fileSize: Int? = nil,
        kind: String? = nil,
        viewOnce: Bool? = nil,
        topicId: String? = nil,
        payload: [String: Any]? = nil,
        anon: Bool? = nil
    ) async throws -> WireChatMessage {
        try await sendMessageWithStreak(
            conversationId: conversationId,
            clientId: clientId,
            content: content,
            replyToId: replyToId,
            parentId: parentId,
            imagePath: imagePath,
            audioPath: audioPath,
            durationMs: durationMs,
            filePath: filePath,
            fileName: fileName,
            fileSize: fileSize,
            kind: kind,
            viewOnce: viewOnce,
            topicId: topicId,
            payload: payload,
            anon: anon,
        ).message
    }

    public func sendReviewedForward(conversationId: String, clientId: String, content: String,
                                    envelope: PulseOutboxForward) async throws -> PulseSendResult {
        struct Proof: Decodable { let forwardedSourceMessageId: String }
        struct Wrapper: Decodable { let message: Proof }
        guard authToken?.isEmpty == false, let source = envelope.reviewedSource, let kind = envelope.kind,
              envelope.parentId == nil, envelope.topicId == nil, envelope.replyToId == nil,
              envelope.viewOnce != true, envelope.anon != true, envelope.maskSessionId == nil,
              envelope.uploadDataUrl == nil else {
            throw Failure(kind: .validation, message: "The original forward review is unavailable.")
        }
        var review: [String: Any] = ["roomId": source.roomId, "messageId": source.messageId, "updatedAt": source.updatedAt]
        if let parent = source.parentId { review["parentId"] = parent }
        if let topic = source.topicId { review["topicId"] = topic }
        var body: [String: Any] = ["senderId": userId, "clientId": clientId, "content": content,
                                   "kind": kind, "forwardReview": review]
        if let path = envelope.imagePath { body["imagePath"] = path }
        if let path = envelope.audioPath { body["audioPath"] = path }
        if let duration = envelope.durationMs { body["durationMs"] = duration }
        if let path = envelope.filePath { body["filePath"] = path }
        if let name = envelope.fileName { body["fileName"] = name }
        if let size = envelope.fileSize { body["fileSize"] = size }
        if let raw = envelope.payload {
            guard let payload = try JSONSerialization.jsonObject(with: Data(raw.utf8)) as? [String: Any] else {
                throw Failure(kind: .validation, message: "The saved forward is damaged.")
            }
            body["payload"] = payload
        }
        let path = "/api/conversations/\(q(conversationId))/reviewed-forward"
        let bytes = try await postRaw(path, body: body, rejectsRedirects: true)
        let proof = try decoder.decode(Wrapper.self, from: bytes)
        let receipt = try WireMessageEnvelope.extractSendResult(from: bytes)
        let message = receipt.message
        let canonicalMedia = "/api/v2/rooms/\(conversationId)/attachments/\(message.id)"
        let media = kind == "image" ? message.imagePath : kind == "audio" ? message.audioPath : message.filePath
        guard proof.message.forwardedSourceMessageId == source.messageId, message.sendClientId == clientId,
              message.senderId == userId, message.conversationId == conversationId, message.kind == kind,
              !message.id.isEmpty, !message.id.hasPrefix("local_"), message.parentId == nil, message.topicId == nil,
              message.deletedAt == nil, message.viewOnce != true, message.mask == nil, message.anon != true,
              message.content == content.trimmingCharacters(in: .whitespacesAndNewlines),
              kind != "file" || (message.fileName == envelope.fileName && message.fileSize == envelope.fileSize),
              kind != "audio" || message.durationMs == envelope.durationMs,
              !(["image", "audio", "file"].contains(kind)) || media == canonicalMedia ||
                (kind == "image" && media == canonicalMedia + "?media=gif") else {
            throw Failure(kind: .server, message: "Forward delivery wasn't confirmed. Retry with the same identity.")
        }
        return receipt
    }

    /// R5-A Item 5 - the same POST /api/conversations/{id}/messages wire call,
    /// returning the FULL send response: { message, streak?, xpAwarded }. The
    /// streak sibling rides ONLY when this send changed the streak (route.ts
    /// :678-706) - the room's text-send path toasts from it (web chat-room
    /// sendMessage.onSuccess parity); every other send path keeps the plain
    /// sendMessage wrapper above.
    public func sendMessageWithStreak(
        conversationId: String,
        clientId: String = UUID().uuidString,
        content: String,
        replyToId: String? = nil,
        parentId: String? = nil,
        imagePath: String? = nil,
        audioPath: String? = nil,
        durationMs: Double? = nil,
        filePath: String? = nil,
        fileName: String? = nil,
        fileSize: Int? = nil,
        kind: String? = nil,
        viewOnce: Bool? = nil,
        topicId: String? = nil,
        payload: [String: Any]? = nil,
        anon: Bool? = nil
    ) async throws -> PulseSendResult {
        var body: [String: Any] = ["senderId": userId, "clientId": clientId, "content": content, "kind": kind ?? "text"]
        if let replyToId { body["replyToId"] = replyToId }
        if let parentId { body["parentId"] = parentId }
        if let imagePath { body["imagePath"] = imagePath }
        if let audioPath { body["audioPath"] = audioPath }
        if let durationMs { body["durationMs"] = durationMs }
        if let filePath { body["filePath"] = filePath }
        if let fileName { body["fileName"] = fileName }
        if let fileSize { body["fileSize"] = fileSize }
        // W2-UI-B - view-once enters the body ONLY when true (server contract
        // spec §0: viewOnce===true REQUIRES imagePath); topicId files the row
        // under a topic (spec §1 rows 9/10 - thread replies never pass it).
        if viewOnce == true { body["viewOnce"] = true }
        if let topicId { body["topicId"] = topicId }
        // REM-B - rich-object payload (sticker {emoji,pack} / effect
        // {effect:…}) rides the JSON object (server serializes to the row);
        // anon is the F-MS-17 incognito flag (groups only, server clamps).
        if let payload { body["payload"] = payload }
        if anon == true { body["anon"] = true }
        let requestedEffect = WireChatMessage.receiptBoundEffect(in: payload)
        let data = try await postRaw("/api/conversations/\(q(conversationId))/messages", body: body,
                                     rejectsRedirects: true)
        let receipt = try WireMessageEnvelope.extractSendResult(from: data)
        let returnedEffect = WireChatMessage.receiptBoundEffect(receipt.message.payload)
        if kind == "poll" || receipt.message.kind == "poll" || receipt.message.poll != nil {
            guard kind == "poll", let definition = WireChatMessage.receiptBoundPoll(in: payload),
                  receipt.message.sendClientId == clientId,
                  receipt.message.confirmsPoll(definition, parent: parentId, topic: topicId) else {
                throw Failure(kind: .server, message: "Poll delivery was not confirmed. Retry with the same identity.")
            }
        }
        guard receipt.message.senderId == userId, receipt.message.conversationId == conversationId,
              !receipt.message.id.isEmpty, !receipt.message.id.hasPrefix("local_"),
              receipt.message.sendClientId == clientId ||
                (receipt.message.sendClientId == nil && requestedEffect == nil && returnedEffect == nil) else {
            throw Failure(kind: .server, message: "Send receipt was not confirmed. Retry with the same identity.")
        }
        if requestedEffect != returnedEffect ||
            requestedEffect.map({ !receipt.message.confirmsInteraction($0) }) == true ||
            (requestedEffect == PulseEmojiBurstStyle.wire &&
             receipt.message.content != content.trimmingCharacters(in: .whitespacesAndNewlines)) ||
            ((requestedEffect == "magic" || requestedEffect == "whisperline" || requestedEffect == "soundword" || requestedEffect == "emoji_pop") &&
             (receipt.message.content != content.trimmingCharacters(in: .whitespacesAndNewlines) ||
              receipt.message.parentId != parentId || receipt.message.topicId != topicId)) {
            throw Failure(kind: .server, message: "Interactive message delivery was not confirmed. Retry with the same identity.")
        }
        return receipt
    }

    public func nativeMaskSessions(conversationId: String, before: String? = nil, pendingStart: String? = nil) async throws -> WireOwnedMaskPage {
        let invalid = Failure(kind: .server, message: "Mask history could not be confirmed.")
        if let before, before.range(of: #"^[a-f0-9]{32}$"#, options: .regularExpression) == nil { throw invalid }
        if let pendingStart, before != nil || pendingStart.range(of: #"^[A-Fa-f0-9-]{36}$"#, options: .regularExpression) == nil { throw invalid }
        let path = "/api/conversations/\(q(conversationId))/mask-sessions?maskVersion=2"
        let result: WireNativeMaskSessions
        if let pendingStart {
            let data = try await postRaw(path, body: ["action": "inspect", "clientId": pendingStart])
            result = try JSONDecoder().decode(WireNativeMaskSessions.self, from: data)
        } else {
            let suffix = before.map { "&before=\($0)" } ?? ""
            result = try await get(path + suffix, as: WireNativeMaskSessions.self)
        }
        guard result.ownerId == userId, result.roomId == conversationId, let sessions = result.sessions,
              sessions.count <= 30, Set(sessions.map(\.id)).count == sessions.count,
              sessions.filter({ $0.endedAt == nil }).count <= (before == nil ? 1 : 0),
              sessions.allSatisfy({ Self.validOwnedMask($0) && $0.id != before }),
              result.nextBefore == nil || (sessions.count == 30 && result.nextBefore == sessions.last?.id) else { throw invalid }
        guard let available = result.transportAvailable,
              result.maskVersion == "2" || (result.maskVersion == nil && !available) else { throw invalid }
        if !available {
            guard before == nil, result.nextBefore == nil, sessions.count <= 1,
                  sessions.allSatisfy({ $0.endedAt == nil && $0.revealedAt == nil }),
                  result.retiredStartClientId == pendingStart else { throw invalid }
        } else if result.retiredStartClientId != nil { throw invalid }
        return WireOwnedMaskPage(sessions: sessions, nextBefore: result.nextBefore,
                                 transportAvailable: available, audienceEligible: available && result.audienceEligible == true,
                                 retiredStartClientId: result.retiredStartClientId,
                                 authoritativeActiveSnapshot: before == nil && result.maskVersion == "2")
    }

    private static func validOwnedMask(_ session: WireNativeMaskSession) -> Bool {
        session.id.range(of: #"^[a-f0-9]{32}$"#, options: .regularExpression) != nil &&
            session.alias.range(of: #"^Mask [a-f0-9]{16}$"#, options: .regularExpression) != nil &&
            ["hare", "heron", "moth", "fox"].contains(session.avatar) &&
            (session.revealedAt == nil || session.endedAt != nil)
    }

    func reportMaskedMessage(_ message: WireChatMessage, reason: String) async throws {
        let room = message.conversationId
        guard let mask = message.mask, message.senderId != userId, message.deletedAt == nil,
              room.hasPrefix("g_"), !message.id.hasPrefix("local_"),
              ["spam", "harassment", "unsafe", "other"].contains(reason) else {
            throw Failure(kind: .validation, message: "Choose a live masked message.")
        }
        let data = try await postRaw("/api/v2/rooms/\(q(room))/mask-reports", body: [
            "messageId": message.id, "sessionId": mask.id, "reason": reason, "content": message.content
        ], rejectsRedirects: true)
        let expected = ["viewerId": userId, "roomId": room, "messageId": message.id,
                        "sessionId": mask.id, "reason": reason, "state": "accepted"]
        guard try JSONDecoder().decode([String: String].self, from: data) == expected else {
            throw Failure(kind: .server, message: "The report could not be confirmed.")
        }
    }

    public func startNativeMask(conversationId: String, avatar: String, clientId: String) async throws -> WireNativeMaskSession {
        try await mutateNativeMask(conversationId: conversationId,
                                   body: ["action": "start", "avatar": avatar, "clientId": clientId],
                                   expectedId: nil, expectedAvatar: avatar)
    }

    public func endNativeMask(conversationId: String, id: String, reveal: Bool) async throws -> WireNativeMaskSession {
        try await mutateNativeMask(conversationId: conversationId,
                                   body: ["action": reveal ? "reveal" : "end", "id": id],
                                   expectedId: id, expectedAvatar: nil)
    }

    private func mutateNativeMask(conversationId: String, body: [String: String], expectedId: String?,
                                  expectedAvatar: String?) async throws -> WireNativeMaskSession {
        let data = try await postRaw("/api/conversations/\(q(conversationId))/mask-sessions?maskVersion=2",
                                     body: body.mapValues { $0 as Any })
        let result = try JSONDecoder().decode(WireNativeMaskSessions.self, from: data)
        guard result.ownerId == userId, result.roomId == conversationId, let session = result.session,
              Self.validOwnedMask(session), result.startClientId == body["clientId"],
              let available = result.transportAvailable,
              result.maskVersion == "2" || (body["action"] == "end" && result.maskVersion == nil && !available),
              body["action"] == "end" || available,
              expectedId == nil || session.id == expectedId,
              expectedAvatar == nil || session.avatar == expectedAvatar,
              body["action"] == "start" || session.endedAt != nil,
              body["action"] != "reveal" || session.revealedAt != nil,
              body["action"] != "end" || session.revealedAt == nil else {
            throw Failure(kind: .server, message: "Mask change could not be confirmed.")
        }
        return session
    }

    public func nativeMaskRevealProofs(conversationId: String, references: [WireMaskRevealReference]) async throws -> [WireMaskRevealProof] {
        let invalid = Failure(kind: .server, message: "Mask reveal proof was not confirmed.")
        guard conversationId.range(of: #"^g_[A-Za-z0-9_-]{1,126}$"#, options: .regularExpression) != nil,
              (1...64).contains(references.count) else { throw invalid }
        var expected: [String: String] = [:]
        for ref in references {
            guard !ref.messageId.isEmpty, ref.messageId.utf8.count <= 256,
                  !ref.messageId.hasPrefix("local_"), !ref.messageId.utf8.contains(0),
                  ref.messageId == ref.messageId.trimmingCharacters(in: .whitespacesAndNewlines),
                  ref.sessionId.range(of: #"^[a-f0-9]{32}$"#, options: .regularExpression) != nil,
                  expected[ref.messageId] == nil else { throw invalid }
            expected[ref.messageId] = ref.sessionId
        }
        let entries = references.map { ["messageId": $0.messageId, "sessionId": $0.sessionId] }
        let data = try await postRaw("/api/v2/rooms/\(q(conversationId))/mask-reveal-proofs", body: ["version": 2, "references": entries])
        let result = try JSONDecoder().decode(WireMaskRevealEnvelope.self, from: data)
        guard result.version == 2, result.viewerId == userId, result.roomId == conversationId, result.proofs.count <= expected.count,
              Set(result.proofs.map(\.messageId)).count == result.proofs.count,
              result.proofs.allSatisfy({ proof in
                  expected[proof.messageId] == proof.sessionId && proof.authorId == nil &&
                      !proof.authorName.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty &&
                      proof.authorName.utf8.count <= 256 && PulseFormat.date(proof.revealedAt) != nil
              }) else { throw invalid }
        return result.proofs
    }

    /// Use only the dedicated route. Never downgrade a failed mask to named text.
    public func sendMaskedText(conversationId: String, clientId: String, content: String,
                               maskSessionId: String) async throws -> WireChatMessage {
        let data = try await postRaw("/api/v2/rooms/\(q(conversationId))/masked-messages?maskVersion=2", body: [
            "senderId": userId, "clientId": clientId, "content": content,
            "kind": "text", "maskSessionId": maskSessionId,
        ])
        let message = try WireMessageEnvelope.extractSendResult(from: data).message
        guard message.sendClientId == clientId, message.sendMaskSessionId == maskSessionId,
              let mask = message.mask, mask.id == maskSessionId,
              message.anon == true, message.anonAlias == mask.alias,
              message.senderId == userId, message.conversationId == conversationId,
              !message.id.isEmpty, !message.id.hasPrefix("local_") else {
            throw Failure(kind: .server, message: "Masked send receipt was not confirmed.")
        }
        return message
    }

    public func unreadCount(conversationId: String, threadId: String? = nil, topicId: String? = nil) async throws -> Int {
        try await readScopeState(conversationId: conversationId, threadId: threadId, topicId: topicId).unread()
    }

    public func readScopeState(conversationId: String, threadId: String? = nil, topicId: String? = nil) async throws -> WireReadScopeState {
        let query = "userId=\(q(userId))" + (threadId.map { "&threadId=\(q($0))" } ?? "") + (topicId.map { "&topicId=\(q($0))" } ?? "")
        let snapshot: WireReadScopeState = try await signedFreshRead("/api/conversations/\(q(conversationId))/read-state?\(query)")
        guard snapshot.readStateVersion == 1, snapshot.conversationId == conversationId, snapshot.userId == userId,
              snapshot.threadId == threadId, snapshot.topicId == topicId, snapshot.unreadCount >= 0 else {
            throw Failure(kind: .validation, message: "Read scope was not confirmed.")
        }
        var remaining = snapshot.unreadCount
        for bucket in snapshot.unreadExpirations ?? [] {
            guard bucket.count >= 0, bucket.count <= remaining, PulseFormat.date(bucket.expiresAt) != nil else {
                throw Failure(kind: .validation, message: "Read scope expiration was not confirmed.")
            }
            remaining -= bucket.count
        }
        return snapshot
    }

    public func messageReadState(conversationId: String, messageId: String) async throws -> (available: Bool, memberships: [String]) {
        struct Proof: Decodable {
            let messageReadStateVersion: Int; let conversationId: String; let userId: String
            let messageId: String; let messageAvailable: Bool; let readByMembershipIds: [String]
        }
        let proof: Proof = try await signedFreshRead("/api/messages/\(q(messageId))/read-state?userId=\(q(userId))&conversationId=\(q(conversationId))")
        guard proof.messageReadStateVersion == 1, proof.userId == userId, proof.conversationId == conversationId,
              proof.messageId == messageId, (proof.messageAvailable || proof.readByMembershipIds.isEmpty), Set(proof.readByMembershipIds).count == proof.readByMembershipIds.count,
              proof.readByMembershipIds.allSatisfy({ !$0.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty }) else {
            throw Failure(kind: .validation, message: "Message read state was not confirmed.")
        }
        try Task.checkCancellation()
        return (proof.messageAvailable, proof.readByMembershipIds)
    }

    public func notificationMessageUnread(conversationId: String, messageId: String) async throws -> Bool {
        struct Proof: Decodable {
            let notificationStateVersion: Int; let conversationId: String; let userId: String
            let messageId: String; let messageUnread: Bool
        }
        let proof: Proof = try await signedFreshRead("/api/conversations/\(q(conversationId))/read-state?userId=\(q(userId))&messageId=\(q(messageId))")
        try Task.checkCancellation()
        guard proof.notificationStateVersion == 1, proof.userId == userId, proof.conversationId == conversationId,
              proof.messageId == messageId else { throw Failure(kind: .validation, message: "Notification state was not confirmed.") }
        return proof.messageUnread
    }

    struct NotificationStateTarget: Hashable, Sendable {
        let conversationId: String
        let messageId: String
    }

    func notificationMessagesUnread(_ targets: [NotificationStateTarget]) async throws -> [Bool] {
        struct Row: Decodable {
            let conversationId: String
            let messageId: String
            let messageUnread: Bool
        }
        struct Batch: Decodable {
            let notificationBatchVersion: Int
            let userId: String
            let proofs: [Row]
        }
        guard authToken?.isEmpty == false, !userId.isEmpty else {
            throw Failure(kind: .auth, message: "Sign in again.")
        }
        guard (1...32).contains(targets.count), Set(targets).count == targets.count else {
            throw Failure(kind: .validation, message: "Invalid notification proof batch.")
        }
        let inputs = targets.map { ["conversationId": $0.conversationId, "messageId": $0.messageId] }
        let data: Data
        do {
            data = try await postRaw("/api/v2/notifications/message-state",
                body: ["userId": userId, "targets": inputs], rejectsRedirects: true)
        } catch let unavailable as Failure where unavailable.status == 404 {
            // Only a missing route allows fallback. A malformed receipt has no authority.
            var legacy: [Bool] = []
            for target in targets {
                try Task.checkCancellation()
                legacy.append(try await notificationMessageUnread(conversationId: target.conversationId,
                                                                  messageId: target.messageId))
            }
            return legacy
        }
        try Task.checkCancellation()
        let batch = try decoder.decode(Batch.self, from: data)
        guard batch.notificationBatchVersion == 1, batch.userId == userId, batch.proofs.count == targets.count,
              zip(batch.proofs, targets).allSatisfy({ proof, target in
                  proof.conversationId == target.conversationId && proof.messageId == target.messageId
              }) else { throw Failure(kind: .validation, message: "Notification states were not confirmed.") }
        return batch.proofs.map(\.messageUnread)
    }

    public func captureReadIntent(conversationId: String) async throws -> String {
        struct Receipt: Decodable { let readIntentVersion: Int; let conversationId: String; let userId: String; let readIntent: String }
        let receipt: Receipt = try await signedFreshRead("/api/conversations/\(q(conversationId))/read-intent?userId=\(q(userId))")
        guard receipt.readIntentVersion == 2, receipt.conversationId == conversationId, receipt.userId == userId,
              !receipt.readIntent.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty, receipt.readIntent.utf16.count <= 128 else {
            throw Failure(kind: .validation, message: "Read intent was not confirmed.")
        }
        try Task.checkCancellation()
        return receipt.readIntent
    }

    public func markRead(conversationId: String, messageId: String? = nil, minimumReadAt: String? = nil,
                         readIntent: String? = nil, privateRead: Bool = false) async throws {
        struct Receipt: Decodable {
            let ok: Bool; let readReceiptVersion: Int; let conversationId: String; let userId: String
            let readIntent: String
            let mode: String; let messageId: String?; let lastReadAt: String
            let privateReadVersion: Int?
        }
        guard authToken?.isEmpty == false, !userId.isEmpty else { throw Failure(kind: .auth, message: "Sign in again.") }
        let intent: String
        if let readIntent { intent = readIntent } else { intent = try await captureReadIntent(conversationId: conversationId) }
        let mode = messageId == nil ? "all" : "visible"
        var body = ["userId": userId, "mode": mode, "readIntent": intent]
        if let messageId { body["messageId"] = messageId }
        let suffix = privateRead ? "/private" : ""
        let data = try await postRaw("/api/conversations/\(q(conversationId))/read-state" + suffix, body: body, rejectsRedirects: true)
        let receipt = try decoder.decode(Receipt.self, from: data)
        guard receipt.ok, receipt.readReceiptVersion == 3, receipt.readIntent == intent, receipt.conversationId == conversationId,
              receipt.userId == userId, receipt.mode == mode, receipt.messageId == messageId,
              (!privateRead || receipt.privateReadVersion == 1),
              let acknowledged = PulseFormat.date(receipt.lastReadAt) else {
            throw Failure(kind: .validation, message: "Read state was not confirmed.")
        }
        if let minimumReadAt {
            guard let minimum = PulseFormat.date(minimumReadAt), acknowledged >= minimum else {
                throw Failure(kind: .validation, message: "The displayed read boundary was not confirmed.")
            }
        }
    }

    public struct ConversationPreferenceReceipt: Sendable {
        public let timestamp: String?
        public var date: Date? { timestamp.flatMap { PulseFormat.date($0) } }
    }
    private struct ConversationPreferenceWire: Decodable {
        let ok: Bool
        let conversationPreferenceVersion: Int
        let conversationId: String
        let userId: String
        let pinned: Bool?
        let pinnedAt: String?
        let archived: Bool?
        let archivedAt: String?
        let mutePreset: String?
        let mutedUntil: String?
    }
    private func preferenceReceipt(_ data: Data, room: String, action: String, enabled: Bool, preset: String? = nil) throws -> ConversationPreferenceReceipt {
        let receipt = try decoder.decode(ConversationPreferenceWire.self, from: data)
        let fields = try JSONSerialization.jsonObject(with: data) as? [String: Any]
        guard receipt.ok, receipt.conversationPreferenceVersion == 1, receipt.conversationId == room, receipt.userId == userId else {
            throw Failure(kind: .server, message: "The conversation setting was not confirmed for this account.")
        }
        let stamp: String?
        let timestampKey: String
        switch action {
        case "pin":
            guard receipt.pinned == enabled else { throw Failure(kind: .server, message: "The pin was not confirmed.") }
            stamp = receipt.pinnedAt; timestampKey = "pinnedAt"
        case "archive":
            guard receipt.archived == enabled else { throw Failure(kind: .server, message: "The archive was not confirmed.") }
            stamp = receipt.archivedAt; timestampKey = "archivedAt"
        default:
            guard fields?.keys.contains("mutePreset") == true, receipt.mutePreset == preset else {
                throw Failure(kind: .server, message: "The mute duration was not confirmed.")
            }
            stamp = receipt.mutedUntil; timestampKey = "mutedUntil"
        }
        guard fields?.keys.contains(timestampKey) == true,
              enabled ? stamp.flatMap { PulseFormat.date($0) } != nil : stamp == nil else {
            throw Failure(kind: .server, message: "The conversation setting timestamp was not confirmed.")
        }
        return ConversationPreferenceReceipt(timestamp: stamp)
    }

    @discardableResult
    public func setPinned(conversationId: String, pinned: Bool) async throws -> ConversationPreferenceReceipt {
        guard authToken?.isEmpty == false, !userId.isEmpty else { throw Failure(kind: .auth, message: "Sign in again.") }
        let data = try await patchRaw("/api/conversations/\(q(conversationId))/pin", body: ["userId": userId, "pinned": pinned], rejectsRedirects: true)
        return try preferenceReceipt(data, room: conversationId, action: "pin", enabled: pinned)
    }

    /// Server-confirmed absolute timestamp; do not restart the mute on a slow reply.
    @discardableResult
    public func setMuted(conversationId: String, until preset: String?) async throws -> ConversationPreferenceReceipt {
        guard authToken?.isEmpty == false, !userId.isEmpty else { throw Failure(kind: .auth, message: "Sign in again.") }
        guard preset.map({ ["8h", "1w", "always"].contains($0) }) ?? true else {
            throw Failure(kind: .validation, message: "Unknown mute duration.")
        }
        let body: [String: Any] = ["userId": userId, "until": preset ?? NSNull()]
        let data = try await patchRaw("/api/conversations/\(q(conversationId))/mute", body: body, rejectsRedirects: true)
        return try preferenceReceipt(data, room: conversationId, action: "mute", enabled: preset != nil, preset: preset)
    }

    public func setMuted(conversationId: String, muted: Bool) async throws {
        _ = try await setMuted(conversationId: conversationId, until: muted ? "8h" : nil)
    }

    @discardableResult
    public func archive(conversationId: String, archived: Bool) async throws -> ConversationPreferenceReceipt {
        guard authToken?.isEmpty == false, !userId.isEmpty else { throw Failure(kind: .auth, message: "Sign in again.") }
        let data = try await patchRaw("/api/conversations/\(q(conversationId))/archive", body: ["userId": userId, "archived": archived], rejectsRedirects: true)
        return try preferenceReceipt(data, room: conversationId, action: "archive", enabled: archived)
    }

    /// N3-b - per-viewer unread dot (PATCH, body { userId, on }).
    public func markUnread(conversationId: String, on: Bool) async throws {
        struct Receipt: Decodable {
            let ok: Bool; let unreadReceiptVersion: Int; let conversationId: String; let userId: String
            let manualUnread: Bool; let readIntent: String
        }
        let intent = try await captureReadIntent(conversationId: conversationId)
        let data = try await patchRaw("/api/conversations/\(q(conversationId))/mark-unread", body: ["userId": userId, "on": on, "readIntent": intent], rejectsRedirects: true)
        let receipt = try decoder.decode(Receipt.self, from: data)
        guard receipt.ok, receipt.unreadReceiptVersion == 2, receipt.readIntent == intent, receipt.conversationId == conversationId,
              receipt.userId == userId, receipt.manualUnread == on else {
            throw Failure(kind: .validation, message: "Unread state was not confirmed. Refresh before retrying.")
        }
    }

    private func interactionPath(messageID: String, action: String, room: String?) -> String {
        let scope = room.map { "?conversationId=\(q($0))" } ?? ""
        return "/api/messages/\(q(messageID))/\(action)\(scope)"
    }

    private func validateInteractionScope(version: Int?, owner: String?, room: String?, expectedRoom: String?) throws {
        if version == nil && owner == nil && room == nil { return }
        guard version == 1, owner == userId, let room, !room.isEmpty, expectedRoom == nil || room == expectedRoom else {
            throw Failure(kind: .validation, message: "Message action did not match the signed room.")
        }
    }

    /// Explicit desired state. An older gateway must refuse, never fall back to a toggle.
    public func react(messageId: String, emoji: String, present: Bool, expectedRoom: String? = nil) async throws -> WireChatMessage {
        struct Receipt: Decodable {
            let messageId: String; let emoji: String; let present: Bool
            let scopeVersion: Int?; let ownerId: String?; let roomId: String?
        }
        struct Envelope: Decodable { let message: WireChatMessage; let reaction: Receipt }
        guard authToken?.isEmpty == false, !userId.isEmpty else { throw Failure(kind: .auth, message: "Sign in again.") }
        let data = try await postRaw(interactionPath(messageID: messageId, action: "react-state", room: expectedRoom),
            body: ["userId": userId, "emoji": emoji, "present": present], rejectsRedirects: true)
        let response = try decoder.decode(Envelope.self, from: data)
        let receipt = response.reaction
        try validateInteractionScope(version: receipt.scopeVersion, owner: receipt.ownerId, room: receipt.roomId, expectedRoom: expectedRoom)
        let confirmed = (response.message.reactions ?? []).contains { $0.emoji == emoji && $0.userIds.contains(userId) }
        guard response.message.id == messageId, receipt.messageId == messageId,
              expectedRoom == nil || response.message.conversationId == expectedRoom,
              receipt.emoji == emoji, receipt.present == present, confirmed == present else {
            throw Failure(kind: .validation, message: "Reaction state was not confirmed.")
        }
        return response.message
    }

    // W1-DATA-B - Wave 1 message actions (spec §1.1)

    /// PATCH /api/messages/{id} {userId, content} - sender-only edit; the
    /// server stamps editedAt and replies with the fresh row.
    public func editMessage(id: String, userId: String, content: String) async throws -> WireChatMessage {
        let data = try await patchRaw("/api/messages/\(id)", body: ["userId": userId, "content": content])
        let message = try WireMessageEnvelope.extract(from: data)
        guard message.id == id, message.senderId == userId, message.deletedAt == nil, message.editedAt != nil,
              message.content == content.trimmingCharacters(in: .whitespacesAndNewlines) else {
            throw Failure(kind: .validation, message: "The message edit was not confirmed.")
        }
        return message
    }

    private struct MessagePinReceipt: Decodable {
        let messageId: String; let pinned: Bool
        let scopeVersion: Int?; let ownerId: String?; let roomId: String?
        let unpinReviewVersion: Int?; let expectedPinnedAt: String?; let removed: Bool?
    }

    /// Explicit addition; an old gateway must refuse rather than toggle on retry.
    public func pinMessage(id: String, userId: String, expectedRoom: String? = nil) async throws -> WireChatMessage {
        struct Envelope: Decodable { let message: WireChatMessage; let pin: MessagePinReceipt }
        guard userId == self.userId, authToken?.isEmpty == false else { throw Failure(kind: .auth, message: "Sign in again.") }
        let data = try await postRaw(interactionPath(messageID: id, action: "pin-state", room: expectedRoom),
                                     body: ["userId": userId, "pinned": true], rejectsRedirects: true)
        let response = try decoder.decode(Envelope.self, from: data)
        try validateInteractionScope(version: response.pin.scopeVersion, owner: response.pin.ownerId,
                                     room: response.pin.roomId, expectedRoom: expectedRoom)
        guard response.pin.messageId == id, response.pin.pinned, response.message.id == id,
              expectedRoom == nil || response.message.conversationId == expectedRoom,
              response.message.deletedAt == nil, response.message.viewOnce != true, response.message.pinnedAt != nil else {
            throw Failure(kind: .validation, message: "The pin update was not confirmed.")
        }
        return response.message
    }

    private struct UnpinAck: Decodable { let unpinned: Bool; let pin: MessagePinReceipt? }
    public func unpinMessage(id: String, userId: String, expectedRoom: String? = nil) async throws {
        guard userId == self.userId, authToken?.isEmpty == false else { throw Failure(kind: .auth, message: "Sign in again.") }
        let data = try await deleteRaw(interactionPath(messageID: id, action: "pin", room: expectedRoom),
                                       body: ["userId": userId], rejectsRedirects: true)
        let receipt = try decoder.decode(UnpinAck.self, from: data)
        guard receipt.unpinned else { throw Failure(kind: .validation, message: "The pin was not removed.") }
        if let pin = receipt.pin {
            try validateInteractionScope(version: pin.scopeVersion, owner: pin.ownerId, room: pin.roomId, expectedRoom: expectedRoom)
            guard pin.messageId == id, !pin.pinned else {
                throw Failure(kind: .validation, message: "The pin removal did not match this message.")
            }
        }
    }

    /// Older gateways do not recognize this route and cannot silently drop the comparison.
    func unpinReviewedMessage(_ reviewed: WireChatMessage) async throws {
        struct Envelope: Decodable { let message: WireChatMessage; let pin: MessagePinReceipt; let unpinned: Bool }
        guard authToken?.isEmpty == false, let expected = reviewed.pinnedAt, PulseFormat.date(expected) != nil,
              reviewed.deletedAt == nil, reviewed.viewOnce != true else {
            throw Failure(kind: .validation, message: "Review the current pin before removing it.")
        }
        let path = interactionPath(messageID: reviewed.id, action: "reviewed-unpin", room: reviewed.conversationId)
        let data = try await postRaw(path, body: ["userId": userId, "expectedPinnedAt": expected], rejectsRedirects: true)
        let response = try decoder.decode(Envelope.self, from: data)
        let pin = response.pin
        guard response.unpinned, pin.scopeVersion == 1, pin.ownerId == userId, pin.roomId == reviewed.conversationId,
              pin.messageId == reviewed.id, !pin.pinned, pin.unpinReviewVersion == 1, pin.expectedPinnedAt == expected,
              pin.removed != nil, response.message.id == reviewed.id, response.message.conversationId == reviewed.conversationId,
              response.message.pinnedAt == nil, response.message.deletedAt == nil, response.message.viewOnce != true else {
            throw Failure(kind: .validation, message: "The reviewed pin removal was not confirmed.")
        }
    }

    func savedStates(ids: [String]) async throws -> [WireSavedStateReceipt] {
        guard authToken?.isEmpty == false, ids.count <= 100, Set(ids).count == ids.count else { throw Failure(kind: .validation, message: "Invalid saved-state batch.") }
        let data = try await postRaw("/api/users/\(q(userId))/saved-state", body: ["ids": ids], rejectsRedirects: true)
        let page = try decoder.decode(PulseSavedStates.self, from: data)
        guard page.savedStateVersion == 2, page.userId == userId, page.states.count == ids.count,
              Set(page.states.map(\.messageId)) == Set(ids) else { throw Failure(kind: .validation, message: "Saved states were not confirmed.") }
        for state in page.states { try state.validate(owner: userId, id: state.messageId) }
        return page.states
    }
    func applySavedIntent(_ intent: PulseSavedIntent) async throws -> WireSavedStateReceipt {
        guard intent.owner == userId, authToken?.isEmpty == false else { throw CancellationError() }
        var body: [String: Any] = ["userId": userId, "saved": intent.saved, "clientId": intent.clientId]
        if let version = intent.expectedRevision { body["expectedRevision"] = version }
        if let prior = intent.predecessorClientId { body["predecessorClientId"] = prior }
        let data = try await postRaw("/api/messages/\(q(intent.messageId))/save-state", body: body, rejectsRedirects: true)
        let receipt = try decoder.decode(WireSavedStateReceipt.self, from: data)
        try receipt.validate(owner: userId, id: intent.messageId, intent: intent)
        return receipt
    }

    /// Explicit save/remove only; no fallback to a legacy toggle.
    public func setMessageSaved(id: String, userId: String, saved: Bool) async throws -> WireSavedStateReceipt {
        guard userId == self.userId, authToken?.isEmpty == false else { throw CancellationError() }
        let data = try await postRaw("/api/messages/\(q(id))/save-state", body: ["userId": userId, "saved": saved], rejectsRedirects: true)
        let receipt = try decoder.decode(WireSavedStateReceipt.self, from: data)
        guard receipt.savedReceiptVersion == 1, receipt.messageId == id, receipt.userId == userId, receipt.saved == saved,
              saved ? receipt.savedAt.flatMap(PulseFormat.date) != nil : receipt.savedAt == nil else {
            throw Failure(kind: .validation, message: "Saved state was not confirmed.")
        }
        return receipt
    }

    /// A complete pin snapshot comes from the current signed room, not an
    /// HTTP status or a cached/redirected response.
    public func pinnedMessages(conversationId: String, userId: String) async throws -> [WireChatMessage] {
        struct Snapshot: Decodable {
            let messages: [WireChatMessage]
            let pinSnapshotVersion: Int?
            let ownerId: String?
            let roomId: String?
            let complete: Bool?
        }
        guard userId == self.userId, authToken?.isEmpty == false else { throw CancellationError() }
        var request = URLRequest(url: url("/api/conversations/\(q(conversationId))/pinned?userId=\(q(userId))"),
                                 cachePolicy: .reloadIgnoringLocalCacheData)
        request.setValue("no-cache, no-store", forHTTPHeaderField: "Cache-Control")
        let data = try await send(request, rejectsRedirects: true)
        let page = try decoder.decode(Snapshot.self, from: data)
        let raw = try JSONSerialization.jsonObject(with: data) as? [String: Any]
        let versioned = raw?.keys.contains("pinSnapshotVersion") == true
        let scoped = versioned || raw?.keys.contains("ownerId") == true || raw?.keys.contains("roomId") == true
        if scoped {
            let complete = versioned ? (page.pinSnapshotVersion == 1 && page.complete == true) : page.messages.count < 100
            guard page.ownerId == userId, page.roomId == conversationId, complete else {
                throw Failure(kind: .validation, message: "A complete pin snapshot was not confirmed for this chat.")
            }
        }
        guard Set(page.messages.map(\.id)).count == page.messages.count,
              page.messages.allSatisfy({ row in
                  !row.id.isEmpty && !row.id.hasPrefix("local_") && row.conversationId == conversationId &&
                      row.pinnedAt.flatMap(PulseFormat.date) != nil && row.deletedAt == nil && row.viewOnce != true
              }) else {
            throw Failure(kind: .validation, message: "The pin snapshot contains invalid or duplicate messages.")
        }
        return page.messages
    }

    /// Complete native history; never accept a truncated legacy thread response.
    public func thread(rootId: String, userId: String, retainedOnly: Bool = false) async throws -> WireThreadPage {
        try await PulseCompleteThread.load(rootId: rootId, retainedOnly: retainedOnly) { cursor in
            var query = URLComponents()
            query.queryItems = [URLQueryItem(name: "limit", value: "100"), URLQueryItem(name: "userId", value: userId)] +
                (retainedOnly ? [URLQueryItem(name: "retainedThread", value: "1")] : []) +
                (cursor.map { [URLQueryItem(name: "cursor", value: $0)] } ?? [])
            do {
                let path = "/api/messages/\(self.q(rootId))/thread-page?\(query.percentEncodedQuery ?? "")"
                if retainedOnly {
                    var request = URLRequest(url: self.url(path), cachePolicy: .reloadIgnoringLocalCacheData,
                                             timeoutInterval: 10)
                    request.setValue("no-cache, no-store", forHTTPHeaderField: "Cache-Control")
                    let data = try await self.send(request, rejectsRedirects: true)
                    return try self.decoder.decode(WireThreadSlice.self, from: data)
                }
                return try await self.get(path)
            }
            catch let failure as Failure {
                let expected: String?
                switch failure.status { case 403: expected = "thread_access"; case 404: expected = "thread_missing"; case 410: expected = "thread_gone"; default: expected = nil }
                if let expected, failure.code != expected {
                    throw Failure(kind: .validation, message: "The gateway could not verify this thread. Update it and try again.", status: 409)
                }
                throw failure
            }
        }
    }

    /// POST /api/uploads {dataUrl, clientKey?} - JSON body (NOT multipart); returns the
    /// stored filePath the message body then references. Callers downscale
    /// images (≤1280px JPEG q0.82) and stay under the size ceilings BEFORE
    /// calling - the server rejects oversized payloads. `clientKey` is the
    /// R42 stable upload receipt: a lost-ack retry with the same key replays
    /// the SAME stored file instead of a second orphan copy server-side.
    public func uploadMedia(dataUrl: String, clientKey: String? = nil, requireReceipt: Bool = false) async throws -> String {
        var body: [String: Any] = ["dataUrl": dataUrl]
        if let clientKey, !clientKey.isEmpty { body["clientKey"] = clientKey }
        let data = try await postRaw("/api/uploads", body: body, rejectsRedirects: true)
        let result = try decoder.decode(WireUploadResult.self, from: data)
        if requireReceipt, result.receipt == nil || clientKey?.isEmpty != false {
            throw Failure(kind: .server, message: "Photo upload could not be confirmed.")
        }
        if let proof = result.receipt, let clientKey, !clientKey.isEmpty {
            let segments = dataUrl.split(separator: ",", maxSplits: 1)
            guard segments.count == 2, segments[0].hasPrefix("data:"), segments[0].hasSuffix(";base64"),
                  proof.version == 1, proof.ownerId == userId, proof.clientKey == clientKey,
                  proof.mediaType == String(segments[0].dropFirst(5).dropLast(7)),
                  let bytes = Data(base64Encoded: String(segments[1])),
                  SHA256.hash(data: bytes).map({ String(format: "%02x", $0) }).joined() == proof.digest else {
                throw Failure(kind: .server, message: "Upload receipt was not confirmed. The original attachment is kept.")
            }
        }
        guard let filePath = result.filePath, !filePath.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty else {
            throw Failure(kind: .validation, message: "Upload response missing filePath")
        }
        if dataUrl.hasPrefix(AnuxeveGIF.prefix), !AnuxeveGIF.exactPath(filePath) {
            throw Failure(kind: .validation, message: "GIF upload was not confirmed.")
        }
        return filePath
    }

    func composerState(_ intent: PulseComposerIntent) async throws -> PulseComposerReceipt {
        guard intent.owner == userId else { throw Failure(kind: .validation, message: "Composer belongs to another account.") }
        return try await signedFreshRead("/api/composer-state?userId=\(q(userId))&kind=\(q(intent.kind))&targetId=\(q(intent.targetId))" +
            (intent.rootId.map { "&rootId=\(q($0))" } ?? ""))
    }
    func writeComposer(_ intent: PulseComposerIntent, flight: PulseComposerFlight) async throws -> PulseComposerReceipt {
        guard intent.owner == userId else { throw Failure(kind: .validation, message: "Composer belongs to another account.") }
        guard authToken?.isEmpty == false, !userId.isEmpty else { throw Failure(kind: .auth, message: "Sign in again.") }
        var body: [String: Any] = ["userId": userId, "kind": intent.kind, "targetId": intent.targetId,
            "text": flight.text, "clientId": flight.clientId, "expectedRevision": flight.expectedRevision]
        if let root = intent.rootId { body["rootId"] = root }
        return try decoder.decode(PulseComposerReceipt.self, from: await patchRaw("/api/composer-state", body: body, rejectsRedirects: true))
    }

    /// PATCH /api/conversations/{id}/draft {userId, draft} - server-side draft
    /// mirror ("" clears). The local draft stays authoritative; the mirror
    /// only seeds cross-device. Call sites are allowed to silent-fail this.
    public func setDraft(conversationId: String, userId: String, draft: String) async throws {
        guard !conversationId.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty,
              !userId.isEmpty, userId == self.userId, draft.utf16.count <= 2000 else {
            throw Failure(kind: .validation, message: "Draft cannot be mirrored; complete local text is kept.")
        }
        struct Receipt: Decodable {
            let ok: Bool
            let draftReceiptVersion: Int
            let conversationId: String
            let userId: String
            let draft: String
        }
        let data = try await patchRaw("/api/conversations/\(q(conversationId))/draft", body: ["userId": userId, "draft": draft])
        let receipt = try decoder.decode(Receipt.self, from: data)
        guard receipt.ok, receipt.draftReceiptVersion == 1, receipt.conversationId == conversationId,
              receipt.userId == userId, receipt.draft.utf16.elementsEqual(draft.utf16) else {
            throw Failure(kind: .server, message: "Draft mirror was not confirmed.")
        }
    }

    /// GET /api/conversations/{id}?userId= - one conversation. The detail is
    /// a superset of the summary shape; the tolerant envelope handles both
    /// the {conversation: …} wrapper and the bare object.
    struct RetainedReplyAttachmentData {
        let bytes: Data
        let mime: String
        let digest: String
    }

    private func retainedReplyAttachmentPath(_ message: WireChatMessage, proof: Bool) throws -> String {
        let valid = #"^[A-Za-z0-9_-]{1,128}$"#
        guard baseURL.scheme?.lowercased() == "https", authToken?.isEmpty == false,
              let root = message.parentId, root != message.id, !message.id.hasPrefix("local_"),
              [root, message.conversationId, message.id].allSatisfy({ $0.range(of: valid, options: .regularExpression) != nil }),
              message.deletedAt == nil, message.viewOnce != true, PulseRemediationLogic.isAlive(message.expiresAt),
              (message.kind == "file" && message.filePath != nil || message.kind == "audio" && message.audioPath != nil) else {
            throw Failure(kind: .validation, message: "Attachment unavailable.")
        }
        return "/api/v2/rooms/\(message.conversationId)/attachments/\(message.id)" +
            (proof ? "/proof" : "") + "?retainedRoot=\(root)"
    }

    func retainedReplyAttachment(_ message: WireChatMessage) async throws -> RetainedReplyAttachmentData {
        let address = url(try retainedReplyAttachmentPath(message, proof: false))
        let voice = message.kind == "audio"
        let types: Set<String> = voice
            ? ["audio/mp4","audio/x-m4a","audio/aac","audio/webm","audio/mpeg","audio/ogg","audio/wav","audio/x-wav"]
            : ["text/plain","text/csv","application/pdf"]
        var request = URLRequest(url: address, cachePolicy: .reloadIgnoringLocalCacheData, timeoutInterval: 15)
        request.setValue("no-cache, no-store", forHTTPHeaderField: "Cache-Control")
        let (bytes, response) = try await Self.protectedStoryMediaSession.bytes(
            for: Self.authorized(request, token: authToken), delegate: SignedGatewayNoRedirect()
        )
        let unavailable = Failure(kind: .validation, message: "Attachment unavailable.")
        guard let http = response as? HTTPURLResponse, http.statusCode == 200, http.url == address,
              let mime = http.mimeType, types.contains(mime),
              let length = Int(exactly: http.expectedContentLength),
              (1...(voice ? 10_485_760 : mime == "application/pdf" ? 4_194_304 : 524_288)).contains(length),
              http.value(forHTTPHeaderField: "X-Anuxeve-Retained-Root") == message.parentId,
              http.value(forHTTPHeaderField: "X-Anuxeve-Attachment-Room") == message.conversationId,
              http.value(forHTTPHeaderField: "X-Anuxeve-Attachment-Message") == message.id else { throw unavailable }
        var data = Data()
        data.reserveCapacity(length)
        for try await byte in bytes {
            guard data.count < length else { throw unavailable }
            data.append(byte)
            if data.count & 0x3fff == 0 { try Task.checkCancellation() }
        }
        try Task.checkCancellation()
        guard data.count == length else { throw unavailable }
        let digest = SHA256.hash(data: data).map { String(format: "%02x", $0) }.joined()
        return RetainedReplyAttachmentData(bytes: data, mime: mime, digest: digest)
    }

    func renewRetainedReplyAttachment(_ message: WireChatMessage, content: RetainedReplyAttachmentData) async throws -> Date? {
        struct Proof: Decodable {
            let attachmentProofVersion, byteLength: Int
            let userId, conversationId, messageId, retainedRootId, mediaType, sha256: String
            let expiresAt: String?
        }
        let path = try retainedReplyAttachmentPath(message, proof: true)
        let proof: Proof = try await signedFreshRead(path)
        let unavailable = Failure(kind: .validation, message: "Attachment unavailable.")
        guard proof.attachmentProofVersion == 1, proof.userId == userId,
              proof.conversationId == message.conversationId, proof.messageId == message.id,
              proof.retainedRootId == message.parentId, proof.mediaType == content.mime,
              proof.sha256 == content.digest, proof.byteLength == content.bytes.count else { throw unavailable }
        try Task.checkCancellation()
        guard let stamp = proof.expiresAt else { return nil }
        guard let until = PulseFormat.date(stamp), until > Date() else { throw unavailable }
        return until
    }

    func confirmDownloadedRoomAttachment(room: String, message: String, mime: String, length: Int64, digest: String,
                                         timeoutCap: TimeInterval = 6) async throws -> Date? {
        struct Proof: Decodable {
            let attachmentProofVersion: Int
            let userId, conversationId, messageId, mediaType, sha256: String
            let byteLength: Int64
            let retainedRootId, expiresAt: String?
        }
        let proof: Proof = try await signedFreshRead("/api/v2/rooms/\(q(room))/attachments/\(q(message))/proof", timeoutCap: timeoutCap)
        let until = proof.expiresAt.flatMap(PulseFormat.date)
        let live = proof.expiresAt == nil || until.map { $0 > Date() } == true
        guard live, (proof.retainedRootId ?? "").isEmpty, proof.attachmentProofVersion == 1, proof.userId == userId, proof.conversationId == room,
              proof.messageId == message, proof.mediaType == mime, proof.byteLength == length, proof.sha256 == digest else {
            throw Failure(kind: .validation, message: "The downloaded attachment could not be confirmed.")
        }
        try Task.checkCancellation()
        return until
    }

    public func conversationDetail(id: String, userId: String, rejectsRedirects: Bool = true, timeoutCap:TimeInterval=6) async throws -> WireConversationSummary {
        guard !id.isEmpty, !userId.isEmpty, userId == self.userId else {
            throw Failure(kind: .validation, message: "The room session changed. Reopen the chat before refreshing it.")
        }
        let data = try await signedRoomRead("/api/conversations/\(q(id))?userId=\(q(userId))",
                                            conversationId: id, rejectsRedirects: rejectsRedirects, timeoutCap:timeoutCap)
        let detail = try WireConversationEnvelope.extract(from: data)
        guard detail.id == id, !userId.isEmpty, detail.members.contains(where: { $0.id == userId }) else {
            throw Failure(kind: .server, message: "The room response did not confirm your membership in this chat.")
        }
        return detail
    }

    /// N3-b - create (or dedupe into) a DM/group. Tolerant { conversation } envelope.
    private struct ConversationCreationAck: Decodable {
        let clientId: String
        let replayed: Bool
    }

    private func groupCreationIntent(memberIds: [String], name: String?) -> [String] {
        let members = Set(memberIds + [userId]).sorted()
        let trimmed = (name ?? "").trimmingCharacters(in: .whitespacesAndNewlines)
        return [PulseWalletOperations.gatewayKey(baseURL), userId, "conversation-group",
                trimmed.isEmpty ? "Group of \(members.count)" : trimmed] + members
    }

    public func createConversation(memberIds: [String], isGroup: Bool, name: String? = nil) async throws -> WireConversationSummary {
        var body: [String: Any] = ["creatorId": userId, "memberIds": memberIds, "isGroup": isGroup]
        if let name { body["name"] = name }
        if !isGroup {
            let expected=Set(memberIds+[userId])
            guard expected.count==2,expected.allSatisfy({!$0.isEmpty}),authToken?.isEmpty==false else {
                throw Failure(kind:.validation,message:"Choose one other person in the signed-in account.")
            }
            let room=try WireConversationEnvelope.extract(from:try await postRaw("/api/conversations",body:body,rejectsRedirects:true))
            try Task.checkCancellation()
            guard !room.id.isEmpty,!room.isGroup,room.isSelf != true,room.broadcastMode != true,
                  room.members.count==2,Set(room.members.map(\.id))==expected else{
                throw Failure(kind:.validation,message:"The returned direct chat did not match both participants.")
            }
            return room
        }
        let intent = groupCreationIntent(memberIds: memberIds, name: name)
        let id = try await creationOperations.begin(intent)
        body["clientId"] = id
        let data = try await postRoomCreation("/api/conversations/create-v2", body: body, intent: intent, id: id)
        let ack = try decoder.decode(ConversationCreationAck.self, from: data)
        var room = try WireConversationEnvelope.extract(from: data)
        let expected = Set(memberIds + [userId])
        guard ack.clientId == id, !room.id.isEmpty, room.isGroup, room.isSelf != true, room.broadcastMode != true,
              room.members.contains(where: { $0.id == userId }),
              ack.replayed || (room.members.count == expected.count && Set(room.members.map(\.id)) == expected) else {
            throw Failure(kind: .server, message: "Group creation receipt wasn't confirmed. Retry the same details.")
        }
        room.creationClientId = id; room.creationReplayed = ack.replayed
        try Task.checkCancellation()
        return room // caller must accept local history before retiring this intent
    }

    public func acknowledgeGroupCreation(memberIds: [String], name: String?, receipt: WireConversationSummary) async throws {
        guard receipt.isGroup, let id = receipt.creationClientId else { return }
        try await creationOperations.finish(groupCreationIntent(memberIds: memberIds, name: name), id: id)
    }

    /// N3-b / Wave 8 - create a new identity. 409 username_taken surfaces
    /// code + suggestion. The 201 envelope now ALSO carries the raw session
    /// token (`{ user, token }` - decode tolerantly, the web ignores it).
    public func createAccount(name: String, color: String, username: String? = nil) async throws -> WireAuthEnvelope {
        var body: [String: Any] = ["name": name, "color": color]
        if let username, !username.isEmpty { body["username"] = username }
        let data = try await postRaw("/api/users", body: body)
        return try decoder.decode(WireAuthEnvelope.self, from: data)
    }

    /// Wave 8 - POST /api/users/login { name } - the reclaim confirm ("log
    /// in instead"). 200 { user, token } | 400 "Name is required." |
    /// 404 "No identity with that name on this Pulse." (honest copy lands
    /// verbatim through Failure.message). Login ROTATES the stored hash -
    /// the previous token 401s afterwards (last login wins).
    public func login(name: String) async throws -> WireAuthEnvelope {
        let data = try await postRaw("/api/users/login", body: ["name": name])
        return try decoder.decode(WireAuthEnvelope.self, from: data)
    }

    public func anuxeveAuthMode() async throws -> Bool {
        struct Mode: Decodable { let enabled:Bool;let available:Bool? }
        let result:Mode=try await get("/api/anuxeve/auth/status")
        guard !result.enabled || result.available==true else {throw Failure(kind:.server,message:"Account verification is unavailable.")}
        return result.enabled
    }
    public func anuxeveAuthStart(_ action:String, fields:[String:String]) async throws -> String {
        struct Challenge:Decodable {let challengeId:String;let expiresInSeconds:Int}
        guard baseURL.scheme?.lowercased()=="https", ["signup-start","reset-start"].contains(action) else {throw Failure(kind:.validation,message:"Protected accounts require HTTPS.")}
        let data = try await postRaw("/api/anuxeve/auth/"+action, body: fields, timeoutCap: 15, rejectsRedirects: true)
        let result=try decoder.decode(Challenge.self,from:data)
        guard result.challengeId.range(of:"^[a-f0-9]{48}$",options:.regularExpression) != nil,result.expiresInSeconds==600 else {throw Failure(kind:.validation,message:"Verification request not confirmed.")}
        return result.challengeId
    }
    public func anuxeveAuthEnter(_ action:String,fields:[String:String]) async throws -> WireAuthEnvelope {
        guard baseURL.scheme?.lowercased()=="https", ["signup-verify","login"].contains(action) else {throw Failure(kind:.validation,message:"Protected accounts require HTTPS.")}
        let data = try await postRaw("/api/anuxeve/auth/"+action, body: fields, timeoutCap: 15,
                                     rejectsRedirects: true, signInPlatform: "ios")
        let result=try decoder.decode(WireAuthEnvelope.self,from:data)
        guard !result.user.id.isEmpty,let token=result.token,token.range(of:"^[a-f0-9]{64}$",options:.regularExpression) != nil else {throw Failure(kind:.validation,message:"Account session not confirmed.")}
        return result
    }
    public func anuxeveAuthReset(_ fields:[String:String]) async throws {
        struct Receipt:Decodable {let ok:Bool}
        guard baseURL.scheme?.lowercased()=="https" else {throw Failure(kind:.validation,message:"Protected accounts require HTTPS.")}
        let data = try await postRaw("/api/anuxeve/auth/reset-verify", body: fields, timeoutCap: 15, rejectsRedirects: true)
        guard try decoder.decode(Receipt.self,from:data).ok else {throw Failure(kind:.validation,message:"Password reset not confirmed.")}
    }

    // Wave 8 - settings blob (PulsePrefs server sync)

    /// GET /api/settings?userId= → 200 { preferences } (defaults merged
    /// server-side). 404 = identity unknown (offline-created local ids).
    /// Section 13 - the envelope also carries the per-user monotonic
    /// `revision` + per-field `fieldStamps` when the relay supports them.
    public func settings() async throws -> WirePulsePrefs {
        guard let preferences = try await settingsRead().preferences else {
            throw Failure(kind: .validation, message: "Settings snapshot is missing.")
        }
        return preferences
    }

    /// Section 13 - the same GET with the revision/stamp envelope exposed
    /// (PulsePrefs stores the revision so a stale later reply cannot claim
    /// newer server state).
    public func settingsRead() async throws -> WirePrefsEnvelope {
        guard authToken?.isEmpty == false, !userId.isEmpty else { throw Failure(kind: .auth, message: "Sign in again.") }
        var request = URLRequest(url: url("/api/settings?userId=\(q(userId))"), cachePolicy: .reloadIgnoringLocalCacheData)
        request.setValue("no-cache, no-store", forHTTPHeaderField: "Cache-Control")
        let data = try await send(request, rejectsRedirects: true)
        let raw = try JSONSerialization.jsonObject(with: data) as? [String: Any]
        let snapshot = try decoder.decode(WirePrefsEnvelope.self, from: data)
        guard let raw, let fields = raw["preferences"] as? [String: Any], !fields.isEmpty,
              snapshot.preferences != nil,
              !raw.keys.contains("ownerId") || (snapshot.ownerId == userId && snapshot.revision != nil),
              !raw.keys.contains("revision") || (snapshot.revision ?? -1) >= 0 else {
            throw Failure(kind: .validation, message: "Settings were not confirmed for this account.")
        }
        return snapshot
    }

    func privateAccountSnapshot() async throws -> WirePrefsEnvelope {
        let snapshot = try await settingsRead()
        guard snapshot.ownerId == userId, (snapshot.revision ?? -1) >= 0, snapshot.preferences?.privateAccount != nil else {
            throw Failure(kind: .server, message: "Private account status was not confirmed.")
        }
        return snapshot
    }

    /// PATCH /api/settings { userId, preferences: Partial } → 200
    /// { preferences } (shallow-merged + clamped server-side). Only the
    /// non-nil patch fields ride the body.
    public func updateSettings(patch: WirePulsePrefs) async throws -> WirePulsePrefs {
        try await updateSettingsDurable(patch: patch).preferences ?? WirePulsePrefs()
    }

    /// Section 13 items 1-3 - the durable settings patch. `clientId` /
    /// `intentAt` / `fieldTimes` ride the BODY ROOT next to
    /// { userId, preferences } (never inside the preferences blob): with a
    /// clientId the write is durable - retrying the same identity with the
    /// same instructions returns the STORED result (`replayed: true`), a
    /// mismatched replay is refused 409 settings_operation_mismatch. All
    /// identity parameters stay optional so the legacy call shape is intact.
    public func updateSettingsDurable(patch: WirePulsePrefs, clientId: String? = nil,
                                      intentAt: String? = nil, fieldTimes: [String: String] = [:]) async throws -> WireSettingsMutation {
        var body: [String: Any] = ["userId": userId, "preferences": patch.asPatchBody()]
        if let clientId { body["clientId"] = clientId }
        if let intentAt { body["intentAt"] = intentAt }
        if !fieldTimes.isEmpty { body["fieldTimes"] = fieldTimes }
        guard authToken?.isEmpty == false, !userId.isEmpty else { throw Failure(kind: .auth, message: "Sign in again.") }
        let data = try await patchRaw("/api/settings", body: body, rejectsRedirects: true)
        let raw = try JSONSerialization.jsonObject(with: data) as? [String: Any]
        let receipt = try decoder.decode(WireSettingsMutation.self, from: data)
        guard let raw, let preferences = receipt.preferences, !preferences.settingsKeys.isEmpty,
              !raw.keys.contains("ownerId") || (receipt.ownerId == userId && receipt.revision != nil),
              !raw.keys.contains("revision") || (receipt.revision ?? -1) >= 0 else {
            throw Failure(kind: .validation, message: "Settings were not confirmed for this account.")
        }
        return receipt
    }

    private struct BlockReceipt: Decodable {
        let ok: Bool
        let blockReceiptVersion: Int
        let actorId: String
        let targetId: String
        let blocked: Bool
        let blockedAt: String?
        let clientId: String?
        let intentAt: String?
        let stale: Bool?
    }
    private func confirmedBlock(_ data: Data, target: String, desired: Bool? = nil) throws -> Bool {
        let receipt = try decoder.decode(BlockReceipt.self, from: data)
        guard receipt.ok, receipt.blockReceiptVersion == 1, receipt.actorId == userId, receipt.targetId == target,
              desired == nil || receipt.blocked == desired else {
            throw Failure(kind: .server, message: "The block state was not confirmed for this account.")
        }
        return receipt.blocked
    }
    /// Section 8 item 6: a durable offline intent carries clientId + the
    /// ORIGINAL client clock; the server orders opposite writes by intentAt.
    public func block(userId target: String, clientId: String? = nil, intentAt: String? = nil) async throws {
        var body: [String: Any] = ["userId": userId]
        if let clientId { body["clientId"] = clientId }
        if let intentAt { body["intentAt"] = intentAt }
        guard authToken?.isEmpty == false else { throw Failure(kind: .auth, message: "Sign in again.") }
        let data = try await postRaw("/api/users/\(q(target))/block", body: body, rejectsRedirects: true)
        try confirmBlockMutation(data, target: target, desired: true, clientId: clientId, intentAt: intentAt)
    }
    public func unblock(userId target: String, clientId: String? = nil, intentAt: String? = nil) async throws {
        var body: [String: Any] = ["userId": userId]
        if let clientId { body["clientId"] = clientId }
        if let intentAt { body["intentAt"] = intentAt }
        guard authToken?.isEmpty == false else { throw Failure(kind: .auth, message: "Sign in again.") }
        let data = try await deleteRaw("/api/users/\(q(target))/block?userId=\(q(userId))", body: body, rejectsRedirects: true)
        try confirmBlockMutation(data, target: target, desired: false, clientId: clientId, intentAt: intentAt)
    }
    public func unblockReviewed(userId target: String, blockedAt: String) async throws {
        guard authToken?.isEmpty == false else { throw Failure(kind: .auth, message: "Sign in again.") }
        let data = try await postRaw("/api/users/\(q(target))/block-review",
            body: ["userId": userId, "blockedAt": blockedAt], rejectsRedirects: true)
        struct Review: Decodable { let reviewedBlockedAt: String }
        let review = try decoder.decode(Review.self, from: data)
        guard review.reviewedBlockedAt == blockedAt else {
            throw Failure(kind: .validation, message: "The reviewed block was not confirmed.")
        }
        _ = try confirmedBlock(data, target: target, desired: false)
    }

    private func confirmBlockMutation(_ data: Data, target: String, desired: Bool,
                                      clientId: String?, intentAt: String?) throws {
        let actual = try confirmedBlock(data, target: target)
        let receipt = try decoder.decode(BlockReceipt.self, from: data)
        if let clientId {
            guard let stamp = intentAt.flatMap(PulseFormat.date), receipt.intentAt.flatMap(PulseFormat.date) == stamp,
                  receipt.clientId == nil || receipt.clientId == clientId else {
                throw Failure(kind: .validation, message: "The response did not confirm this block request.")
            }
        }
        if actual != desired, receipt.stale == true, clientId != nil {
            throw Failure(kind: .validation, message: "The block changed on another device. Review its current state.",
                          code: "stale_block_intent", status: 409)
        }
        guard actual == desired else { throw Failure(kind: .validation, message: "The requested block state was not confirmed.") }
    }
    /// POST /api/users/{id}/report { userId, reason, details? } - repeat with
    /// the same reason refreshes the row → { reported, updated: true }.
    /// Section 8 item 7: an offline report journals its clientId; a lost-ACK
    /// replay with the SAME identity returns the SAME stored receipt.
    public func report(userId target: String, reason: String, details: String?, clientId: String? = nil) async throws -> WireReportVerdict {
        guard authToken?.isEmpty == false, !userId.isEmpty else {
            throw Failure(kind: .auth, message: "Sign in to send a private report.")
        }
        var body: [String: Any] = ["userId": userId, "reason": reason]
        if let details { body["details"] = details }
        if let clientId { body["clientId"] = clientId }
        struct Receipt: Decodable {
            let ok: Bool; let reportReceiptVersion: Int; let reporterId: String; let reportedId: String
            let reported: Bool; let updated: Bool; let reason: String; let details: String; let reportedAt: String
            let replayed: Bool?; let reportId: String?; let evidenceRev: Int?; let clientId: String?
        }
        let data = try await postRaw("/api/users/\(q(target))/report", body: body, rejectsRedirects: true)
        let receipt = try decoder.decode(Receipt.self, from: data)
        guard receipt.ok, receipt.reported, receipt.reportReceiptVersion == 1, receipt.reporterId == userId,
              receipt.reportedId == target, receipt.reason == reason, receipt.details == (details ?? ""),
              PulseFormat.date(receipt.reportedAt) != nil,
              receipt.clientId == nil || receipt.clientId == clientId,
              (clientId == nil || (receipt.replayed != nil && receipt.reportId?.isEmpty == false && (receipt.evidenceRev ?? -1) >= 0)) else {
            throw Failure(kind: .server, message: "The report was not confirmed for this account and content.")
        }
        return WireReportVerdict(reported: true, updated: receipt.updated,
                                 replayed: receipt.replayed, reportId: receipt.reportId, evidenceRev: receipt.evidenceRev)
    }

    // Wave 6 - social graph & discovery (F-CP/F-SM/F-FD/F-CH)

    /// GET /api/users/{id} → { user } (AppUser mirror; 404 = gone).
    public func user(_ id: String) async throws -> WireUser {
        try await confirmedProfile(id).user
    }

    func confirmedProfile(_ subject: String) async throws -> WireProfileReceipt {
        struct Scope: Decodable {
            let version: Int
            let viewerId, subjectId: String
            let revision: Int64
        }
        struct Envelope: Decodable {
            let user: WireUser
            let revision: Int64?
            let profileScope: Scope?
        }
        let path = "/api/users/\(q(subject))"
        let result: Envelope
        if authToken?.isEmpty == false { result = try await signedFreshRead(path) }
        else { result = try await get(path, rejectsRedirects: true) }
        let failure = Failure(kind: .server, message: "The profile did not match this request.")
        guard !subject.isEmpty, result.user.id == subject, !result.user.name.isEmpty,
              result.revision.map({ $0 >= 0 }) ?? true else { throw failure }
        if let scope = result.profileScope {
            guard authToken?.isEmpty == false, scope.version == 1, scope.viewerId == userId, scope.subjectId == subject,
                  scope.revision == result.revision else { throw failure }
        }
        return WireProfileReceipt(user: result.user, revision: result.revision, replayed: nil,
                                  hasSignedScope: result.profileScope != nil)
    }

    /// GET /api/users?limit=&after= - bounded contact directory.
    public func directoryPage(limit: Int = 200, after: String? = nil) async throws -> WireDirectoryPage {
        let cap = min(max(limit, 1), 500)
        var path = "/api/users?limit=\(cap)"
        if let after { path += "&after=\(q(after))" }
        let page = try await directoryRead(path, query: "", after: after ?? "", limit: cap)
        guard let more = page.hasMore, more == (page.nextCursor != nil), page.users.count <= cap else {
            throw Failure(kind: .server, message: "Contact directory paging was not confirmed.")
        }
        return WireDirectoryPage(users: page.users, nextCursor: page.nextCursor, hasMore: more)
    }

    /// Private account footprint, never a visitor's activity feed.
    public func userStats(_ id: String) async throws -> WireUserStats {
        guard !id.isEmpty, id == userId else {
            throw Failure(kind: .notFound, message: "Account activity is private.")
        }
        let page: WireUserStatsPage = try await signedFreshRead("/api/users/\(q(id))/stats")
        let stats = page.stats
        guard page.footprintScope.version == 1, page.footprintScope.viewerId == id,
              page.footprintScope.subjectId == id,
              let messages = stats.messages, let photos = stats.photos, let voice = stats.voiceNotes,
              let rooms = stats.chats, let groups = stats.groups,
              let reactions = stats.reactions, let days = stats.days,
              [messages, photos, voice, rooms, groups, reactions, days].allSatisfy({ $0 >= 0 }),
              photos <= messages, voice <= messages, groups <= rooms,
              stats.joinedAt?.isEmpty == false else {
            throw Failure(kind: .validation, message: "Account activity could not be confirmed.")
        }
        return stats
    }

    private func validatedRoomTheme(_ state: PulseRoomThemeState, room: String) throws -> PulseRoomThemeState {
        guard state.version == 1, state.ownerId == userId, state.roomId == room,
              state.revision >= 0, state.settingsRevision >= state.revision else {
            throw Failure(kind: .validation, message: "Chat theme did not match this room.")
        }
        if let value = state.theme {
            guard let wallpaper = value.wallpaper, PulseWallpaper(rawValue: wallpaper) != nil,
                  value.tint.map({ ["emerald", "rose", "amber", "violet", "teal"].contains($0) }) ?? true else {
                throw Failure(kind: .validation, message: "The current chat theme could not be confirmed.")
            }
        }
        return state
    }

    func roomTheme(_ room: String) async throws -> PulseRoomThemeState {
        let state: PulseRoomThemeState = try await signedFreshRead("/api/conversations/\(q(room))/theme")
        return try validatedRoomTheme(state, room: room)
    }

    func setRoomTheme(_ room: String, intent: PulseRoomThemeIntent) async throws -> (PulseRoomThemeState, superseded: Bool) {
        guard authToken?.isEmpty == false, !userId.isEmpty else { throw Failure(kind: .auth, message: "Sign in again.") }
        func encode(_ value: WireConvTheme?) -> Any {
            guard let value, let wallpaper = value.wallpaper else { return NSNull() }
            var result = ["wallpaper": wallpaper]
            if let tint = value.tint { result["tint"] = tint }
            return result
        }
        let data = try await patchRaw("/api/conversations/\(q(room))/theme", body: [
            "clientId": intent.clientId, "expectedRevision": intent.expectedRevision,
            "reviewedTheme": encode(intent.reviewed), "theme": encode(intent.desired)
        ], rejectsRedirects: true)
        struct Result: Decodable {
            let clientId: String
            let expectedRevision: Int64
            let appliedRevision: Int64
            let requestedTheme: WireConvTheme?
            let replayed: Bool
        }
        let receipt = try decoder.decode(Result.self, from: data)
        let state = try validatedRoomTheme(decoder.decode(PulseRoomThemeState.self, from: data), room: room)
        let raw = try JSONSerialization.jsonObject(with: data) as? [String: Any]
        guard raw?["theme"] != nil, raw?["requestedTheme"] != nil,
              receipt.clientId == intent.clientId, receipt.expectedRevision == intent.expectedRevision,
              receipt.appliedRevision > intent.expectedRevision, receipt.requestedTheme == intent.desired,
              state.revision >= receipt.appliedRevision,
              state.revision == receipt.appliedRevision ? state.theme == intent.desired : receipt.replayed else {
            throw Failure(kind: .validation, message: "Chat theme update was not confirmed.")
        }
        return (state, state.revision != receipt.appliedRevision)
    }

    public func anuxevePair(_ peer: String) async throws -> AnuxevePair? {
        do {
            let pair: AnuxevePair = try await signedFreshRead("/api/anuxeve/connections/\(q(peer))?ownerId=\(q(userId))&recovery=1")
            return try pair.confirm(owner: userId, peer: peer)
        } catch let failure as Failure where failure.kind == .notFound { return nil }
    }
    public func anuxeveChange(_ peer:String,action:String,revision:Int,operation:String?=nil,
        fence:String?=nil,cancelPending:Bool=false) async throws -> AnuxevePair {
        let (pair,_) = try await postReviewedConnection(peer,action:action,revision:revision,operation:operation,
            fence:fence,cancelPending:cancelPending,resident:nil)
        return pair
    }
    private func postReviewedConnection(_ peer:String,action:String,revision:Int,operation:String?,
        fence:String?,cancelPending:Bool,resident:NativeResidentPost?) async throws -> (AnuxevePair,String?) {
        guard authToken?.isEmpty == false,!userId.isEmpty else{throw Failure(kind:.auth,message:"Sign in again.")}
        var body:[String:Any]=["action":action,"revision":revision]
        if let operation{body["operationId"]=operation}
        if let fence{body["reviewedFence"]=fence}
        if cancelPending{body["cancelPending"]=true}
        let first = resident.flatMap { post -> NativeResidentPost? in
            guard !cancelPending, operation != nil, fence != nil,
                  (action == "accept" && post.kind == .accepted) || (action == "remove" && post.kind == .removed) else { return nil }
            return post
        }
        if let first { body["treeResidentReview"] = ["policyVersion":1,"sceneKey":first.scene,"scopeKey":first.from,"proof":first.proof] as [String:Any] }
        let data=try await postRaw("/api/anuxeve/connections/\(q(peer))?ownerId=\(q(userId))&autoAcceptReceipt=1",body:body,rejectsRedirects:true,noStore:first != nil)
        let result=try decoder.decode(AnuxevePair.self,from:data).confirm(owner:userId,peer:peer)
        if let operation {
            guard result.confirmsOperation(operation,action:action,reviewed:revision),
                  fence==nil || result.operation?.reviewedFence==fence else{
                throw Failure(kind:.validation,message:"The exact connection change was not confirmed.")
            }
        }else if !result.confirmsTransition(action:action,prior:revision) {
            throw Failure(kind:.validation,message:"The connection change was not confirmed.")
        }
        let scope = first.flatMap { post -> String? in
            guard result.operation?.cancelled != true, result.confirmsTransition(action:action,prior:revision) else { return nil }
            return ProfileTreeWire.directResidentScope(data,kind:post.kind.rawValue,scene:post.scene,from:post.from)
        }
        return (result,scope)
    }

    @MainActor
    func anuxeveReviewedChange(_ peer:String,action:String,revision:Int,modern:Bool,
        tree:NativeProfileTreeAccess?=nil,owns:()->Bool) async throws -> AnuxevePair {
        guard owns() else{throw CancellationError()}
        let operation=modern ? UUID().uuidString.lowercased() : nil
        let reviewed:AnuxevePair?
        if modern{reviewed=try await anuxevePair(peer)}else{reviewed=nil}
        guard owns() else{throw CancellationError()}
        if modern,reviewed?.revision != revision{throw Failure(kind:.validation,message:"The connection changed. Review the current request.")}
        let intent=operation.flatMap{id in reviewed?.recoveryFence.map{ConnectionRecoveryIntent(peer:peer,action:action,
            revision:revision,reviewedFence:$0,operationId:id)}}
        let journal=PulseConnectionRecoveryJournal(owner:userId,gateway:baseURL)
        if let intent{try journal.record(intent)}
        var post: NativeResidentPost?
        if intent != nil, let reviewed, reviewed.connectionOperationVersion == 1 {
            post = tree?.beginResidentPost(client:self,action:action,prior:reviewed.state)
        }
        if post != nil, !owns() { throw CancellationError() }
        let result:AnuxevePair
        let directScope:String?
        do {
            (result,directScope) = try await postReviewedConnection(peer,action:action,revision:revision,operation:operation,
                fence:intent?.reviewedFence,cancelPending:false,resident:post)
        }
        catch is CancellationError{throw CancellationError()}
        catch{
            guard let operation,owns() else{throw error}
            let observed=try? await anuxevePair(peer)
            guard owns(),let observed,observed.confirmsOperation(operation,action:action,reviewed:revision),
                  intent==nil || intent?.matches(observed)==true else{throw error}
            result=observed; directScope=nil // state recovery never carries a first-commit witness
        }
        guard owns() else{throw CancellationError()}
        if let intent,intent.matches(result){try journal.remove(intent)}
        guard result.operation?.cancelled != true, result.confirmsTransition(action:action,prior:revision) else {
            throw Failure(kind:.validation,message:"The connection change was not confirmed.")
        }
        if let post { tree?.settleResidentPost(post,directScope:directScope) }
        return result
    }
    public func anuxeveAutoAcceptRules(after: String) async throws -> AnuxeveAutoAcceptPage? {
        do {
            let page: AnuxeveAutoAcceptPage = try await signedFreshRead("/api/anuxeve/connection-auto-accept?ownerId=\(q(userId))&after=\(q(after))")
            let peers = page.rules.map(\.peerId)
            guard !userId.isEmpty,page.ownerId==userId,peers.count<=50,
                  page.operationVersion==nil||page.operationVersion==1,
                  peers.allSatisfy({ !$0.isEmpty && $0 != userId && $0 > after }),
                  Set(peers).count == peers.count, peers == peers.sorted(),
                  page.rules.allSatisfy({ ["spark", "flare"].contains($0.signal) && $0.revision > 0 }),
                  page.nextCursor == nil || (peers.count == 50 && page.nextCursor == peers.last) else {
                throw Failure(kind: .validation, message: "Auto-accept page was not confirmed.")
            }
            return page
        } catch let failure as Failure where failure.kind == .notFound { return nil }
    }
    @MainActor
    func setAnuxeveAutoAcceptRule(peer:String,signal:String,revision:Int,modern:Bool,owns:()->Bool) async throws -> AnuxeveAutoAcceptRule {
        struct Receipt:Decodable {let ownerId:String;let peerId:String;let rule:AnuxeveAutoAcceptRule}
        guard authToken?.isEmpty==false,!userId.isEmpty,owns() else{throw CancellationError()}
        let operation=modern ? UUID().uuidString.lowercased() : nil
        var body:[String:Any]=["signal":signal,"revision":revision]
        if let operation{body["operationId"]=operation}
        do{
            let data=try await postRaw("/api/anuxeve/connections/\(q(peer))/auto-accept?ownerId=\(q(userId))",body:body,rejectsRedirects:true)
            let result=try decoder.decode(Receipt.self,from:data)
            guard !peer.isEmpty,userId != peer,result.ownerId==userId,result.peerId==peer,result.rule.isValid,
                result.rule.signal==signal,result.rule.revision>=revision,
                operation.map({result.rule.confirms($0,reviewed:revision,desired:signal)}) ?? true else{
                throw Failure(kind:.validation,message:"Auto-accept was not confirmed.")
            }
            return result.rule
        }catch is CancellationError{throw CancellationError()}
        catch{
            guard let operation,owns() else{throw error}
            let fresh=try? await anuxevePair(peer)
            if owns(),let rule=fresh?.autoAcceptRule,rule.confirms(operation,reviewed:revision,desired:signal){return rule}
            throw error
        }
    }
    public func anuxeveConnections(after: String) async throws -> AnuxeveConnections? {
        do {
            let page: AnuxeveConnections = try await signedFreshRead("/api/anuxeve/connections?ownerId=\(q(userId))&after=\(q(after))")
            let ids = page.connections.map(\.peerId)
            guard page.ownerId == userId,page.matchesPage(filter:"all",after:after), ids.count <= 50, Set(ids).count == ids.count,
                  ids.allSatisfy({ !$0.isEmpty && $0 != userId && $0 > after }),
                  ids == ids.sorted(), page.connections.allSatisfy({ ["incoming","outgoing","connected"].contains($0.state) && $0.revision > 0 && validConnectionSignal($0.signalKind) }),
                  page.nextCursor == nil || (ids.count == 50 && page.nextCursor == ids.last)
            else { throw Failure(kind:.validation,message:"Connection page was not confirmed.") }
            return page
        } catch let failure as Failure where failure.kind == .notFound { return nil }
    }
    public func anuxeveConnectionPreferences() async throws -> AnuxeveConnectionPreferences? {
        do {
            let result: AnuxeveConnectionPreferences = try await signedFreshRead("/api/anuxeve/connection-preferences?ownerId=\(q(userId))")
            return try result.confirm(owner: userId)
        } catch let failure as Failure where failure.kind == .notFound { return nil }
    }

    @MainActor
    func setAnuxeveConnectionPreferences(revision:Int,signal:String?,spark:Bool?,flare:Bool?,limit:Int?,
        modern:Bool,owns:()->Bool) async throws -> AnuxeveConnectionPreferences {
        var body:[String:Any]=["revision":revision]
        if let signal{body["preferredSignal"]=signal}
        if let spark{body["acceptsSpark"]=spark}
        if let flare{body["acceptsFlare"]=flare}
        if let limit{body["connectionLimit"]=limit}
        guard authToken?.isEmpty==false,!userId.isEmpty,owns() else{throw CancellationError()}
        let operation=modern ? UUID().uuidString.lowercased():nil
        if let operation{body["operationId"]=operation}
        let requested=ConnectionPreferencesReviewedRequest(revision:revision,preferredSignal:signal,acceptsSpark:spark,acceptsFlare:flare,connectionLimit:limit)
        do{
            let data=try await postRaw("/api/anuxeve/connection-preferences?ownerId=\(q(userId))",body:body,rejectsRedirects:true)
            let result=try decoder.decode(AnuxeveConnectionPreferences.self,from:data).confirm(owner:userId)
            guard result.matches(signal:signal,spark:spark,flare:flare,limit:limit),result.revision>=revision,
                  operation.map({result.confirms($0,request:requested)}) ?? true else{
                throw Failure(kind:.validation,message:"Connection preference not confirmed.")
            }
            return result
        }catch is CancellationError{throw CancellationError()}
        catch{
            guard let operation,owns() else{throw error}
            let fresh=try? await anuxeveConnectionPreferences()
            if owns(),let fresh,fresh.confirms(operation,request:requested){return fresh}
            throw error
        }
    }
    public func anuxeveIncomingSparkCount() async throws -> Int? {
        struct Receipt: Decodable { let ownerId: String; let pendingCount: Int }
        do {
            let result: Receipt = try await signedFreshRead("/api/anuxeve/connections/incoming-count?ownerId=\(q(userId))")
            guard !userId.isEmpty, result.ownerId == userId, result.pendingCount >= 0 else {
                throw Failure(kind: .validation, message: "Spark count not confirmed.")
            }
            return result.pendingCount
        } catch let failure as Failure where failure.kind == .notFound { return nil }
    }
    public func anuxeveIncomingSparks(after: String) async throws -> AnuxeveConnections? {
        try await anuxevePendingSparks(after: after, direction: "incoming")
    }

    public func anuxeveOutgoingSparks(after: String) async throws -> AnuxeveConnections? {
        try await anuxevePendingSparks(after: after, direction: "outgoing")
    }

    private func anuxevePendingSparks(after: String, direction: String) async throws -> AnuxeveConnections? {
        do {
            let page: AnuxeveConnections = try await signedFreshRead("/api/anuxeve/connections?filter=\(q(direction))&ownerId=\(q(userId))&after=\(q(after))")
            let ids = page.connections.map(\.peerId)
            guard page.ownerId == userId,page.matchesPage(filter:direction,after:after), ids.count <= 50, Set(ids).count == ids.count, ids == ids.sorted(),
                  ids.allSatisfy({ !$0.isEmpty && $0 != userId && $0 > after }),
                  page.connections.allSatisfy({ $0.state == direction && $0.revision > 0 && validConnectionSignal($0.signalKind) }),
                  page.nextCursor == nil || (ids.count == 50 && page.nextCursor == ids.last) else {
                throw Failure(kind: .validation, message: "Connection requests could not be confirmed.")
            }
            return page
        } catch let failure as Failure where failure.kind == .notFound { return nil }
    }
    public func anuxeveTree() async throws -> AnuxeveTree? {
        do {
            let tree: AnuxeveTree = try await get("/api/anuxeve/tree?ownerId=\(q(userId))")
            guard tree.ownerId == userId, ["oak","willow","pine"].contains(tree.treeStyle ?? "oak"), (0...5).contains(tree.stage), min(tree.friends,tree.stories,tree.recentMessages) >= 0,
                  tree.blossoms == min(8,tree.stories), tree.birds == min(6,tree.friends),
                  (0...100).contains(tree.foliage ?? 100)
            else { throw Failure(kind:.validation,message:"Living tree was not confirmed.") }
            return tree
        } catch let failure as Failure where failure.kind == .notFound { return nil }
    }

    public func starlinkGraph(storyId:String,candidateCursor:String?=nil) async throws -> StarlinkGraph? {
        do{
            let path="/api/anuxeve/starlink/\(q(storyId))?requesterId=\(q(userId))"
            let result:StarlinkGraph=try await get(path+(candidateCursor.map{"&candidateCursor="+q($0)} ?? ""), rejectsRedirects: true)
            guard result.confirmed(viewer:userId,anchor:storyId),result.candidateCursor==candidateCursor else{throw Failure(kind:.validation,message:"Constellation not confirmed.")}
            return result
        }catch let failure as Failure where failure.kind == .notFound{return nil}
    }
    struct StoryPresentationLease: Sendable {
        let validForMs: Int
        let receiptPolicy: String?
    }

    private static func validStoryReceiptPolicy(_ value: String) -> Bool {
        value.utf8.count <= 2048 && value.range(of: #"^[A-Za-z0-9_-]{1,1983}[.][a-f0-9]{64}$"#,
                                               options: .regularExpression) != nil
    }

    func storyPresentationLease(story: String, author: String) async throws -> StoryPresentationLease {
        struct Proof: Decodable {
            let presentationVersion: Int
            let viewerId: String
            let storyId: String
            let authorId: String
            let allowed: Bool
            let validForMs: Int
            let receiptPolicy: String?
        }
        let invalid = Failure(kind: .validation, message: "Story access could not be confirmed.")
        let pattern = "^[a-zA-Z0-9_-]{1,128}$"
        guard authToken?.isEmpty == false, !userId.isEmpty,
              story.range(of: pattern, options: .regularExpression) != nil,
              author.range(of: pattern, options: .regularExpression) != nil else { throw invalid }
        var request = URLRequest(url: url("/api/v2/stories/\(q(story))/presentation?requesterId=\(q(userId))&authorId=\(q(author))"),
                                 cachePolicy: .reloadIgnoringLocalCacheData)
        request.httpMethod = "GET"
        request.setValue("no-cache, no-store", forHTTPHeaderField: "Cache-Control")
        let data = try await send(request, rejectsRedirects: true)
        try Task.checkCancellation()
        let proof = try decoder.decode(Proof.self, from: data)
        guard proof.presentationVersion == 1, proof.viewerId == userId, proof.storyId == story,
              proof.authorId == author, (0...8000).contains(proof.validForMs),
              proof.allowed == (proof.validForMs > 0),
              proof.receiptPolicy.map({ proof.allowed && Self.validStoryReceiptPolicy($0) }) ?? true else { throw invalid }
        return StoryPresentationLease(validForMs: proof.validForMs, receiptPolicy: proof.receiptPolicy)
    }

    // Cross-author links use a different proof and never widen a legacy graph.
    func crossStarlinkPage(story:String, author:String, after:String?) async throws -> CrossStarlinkPage {
        guard CrossStarlinkRef.valid(story), CrossStarlinkRef.valid(author),
              after.map(CrossStarlinkRef.validCursor) != false else { throw invalidCrossStarlink() }
        let path = "/api/v2/stories/\(story)/starlink-cross?requesterId=\(q(userId))&authorId=\(q(author))"
        let page: CrossStarlinkPage = try await get(path + (after.map { "&after=" + q($0) } ?? ""), rejectsRedirects: true)
        try Task.checkCancellation()
        guard page.valid(viewer:userId, story:story, author:author) else { throw invalidCrossStarlink() }
        return page
    }

    @MainActor
    func changeCrossStarlink(source:CrossStarlinkRef, peer:CrossStarlinkRow, action:CrossStarlinkAction,
                             operation:UUID, owns:() -> Bool) async throws {
        guard owns(), source.author == userId, peer.authorId != userId,
              CrossStarlinkRef.valid(source.story), CrossStarlinkRef.valid(peer.id),
              CrossStarlinkRef.valid(peer.authorId), action.accepts(peer) else { throw invalidCrossStarlink() }
        let operationId = operation.uuidString.lowercased()
        let body:[String:Any] = ["authorId":source.author,"peerStoryId":peer.id,"peerAuthorId":peer.authorId,
                                 "action":action.rawValue,"expectedRevision":peer.revision,"operationId":operationId]
        let raw = try await postRaw("/api/v2/stories/\(source.story)/starlink-cross?requesterId=\(q(userId))",
                                    body:body,rejectsRedirects:true)
        try Task.checkCancellation()
        let receipt = try decoder.decode(CrossStarlinkChangeReceipt.self,from:raw)
        guard owns(), receipt.version == 1, receipt.viewerId == userId, receipt.storyId == source.story,
              receipt.authorId == source.author, receipt.peerStoryId == peer.id, receipt.peerAuthorId == peer.authorId,
              receipt.operationId == operationId, receipt.action == action, receipt.state == action.result,
              receipt.revision > peer.revision else { throw invalidCrossStarlink() }
    }

    func openCrossStarlink(_ pair: CrossStarlinkPair) async throws -> CrossStarlinkOpen {
        guard pair.revision > 0, pair.source.story != pair.target.story, pair.source.author != pair.target.author,
              [pair.source.story,pair.source.author,pair.target.story,pair.target.author].allSatisfy(CrossStarlinkRef.valid)
        else { throw invalidCrossStarlink() }
        let path = "/api/v2/stories/\(pair.source.story)/starlink-cross/\(pair.target.story)?requesterId=\(q(userId))"
            + "&authorId=\(q(pair.source.author))&targetAuthorId=\(q(pair.target.author))&revision=\(pair.revision)"
        let receipt:CrossStarlinkOpen = try await get(path,rejectsRedirects:true)
        try Task.checkCancellation()
        guard receipt.valid(viewer:userId, pair:pair) else { throw invalidCrossStarlink() }
        return receipt
    }

    private func invalidCrossStarlink() -> Failure {
        Failure(kind:.validation,message:"Shared Story access could not be confirmed.")
    }

    func openLinkedStory(root: String, target: String, author: String) async throws -> WireStoryItem {
        struct Receipt: Decodable {
            let openVersion: Int
            let viewerId: String, rootId: String, authorId: String
            let story: WireStoryItem
        }
        let ids = #"^[a-zA-Z0-9_-]{1,128}$"#
        guard root != target, !author.isEmpty, root.range(of: ids, options: .regularExpression) != nil,
              target.range(of: ids, options: .regularExpression) != nil else {
            throw Failure(kind: .validation, message: "Story unavailable.")
        }
        let receipt: Receipt = try await get("/api/stories/\(root)/starlink/\(target)?requesterId=\(q(userId))", rejectsRedirects: true)
        try Task.checkCancellation()
        let item = receipt.story
        let path = "/api/v2/stories/\(target)/media"
        let validMedia: Bool
        switch item.kind {
        case "image": validMedia = item.imagePath == path && item.videoPath == nil
        case "video": validMedia = item.videoPath == path && item.imagePath == nil
        case "text": validMedia = item.imagePath == nil && item.videoPath == nil
        default: validMedia = false
        }
        guard receipt.openVersion == 1, receipt.viewerId == userId, receipt.rootId == root, receipt.authorId == author,
              item.id == target, validMedia, let expiry = PulseFormat.date(item.expiresAt), expiry > Date() else {
            throw Failure(kind: .validation, message: "Story unavailable.")
        }
        return item
    }

    @MainActor
    func starlinkChange(storyId:String,targetId:String,linked:Bool,expected:Bool,reviewed:String?,
        owns:()->Bool) async throws -> StarlinkGraph {
        guard owns() else{throw CancellationError()}
        let operation=reviewed.map{_ in UUID().uuidString.lowercased()}
        var body:[String:Any]=["targetId":targetId,"linked":linked,"expectedLinked":expected]
        if let operation,let reviewed{body["operationId"]=operation;body["reviewedRevision"]=reviewed}
        do{
            let data=try await postRaw("/api/anuxeve/starlink/\(q(storyId))?requesterId=\(q(userId))",body:body,rejectsRedirects:true)
            let result=try decoder.decode(StarlinkGraph.self,from:data)
            guard result.confirmed(viewer:userId,anchor:storyId),result.canEdit,result.nodes.contains(where:{$0.id==targetId}),
                  result.linked(storyId,targetId)==linked else{throw Failure(kind:.validation,message:"Link not confirmed.")}
            if let operation,let reviewed,!result.confirmsEdit(operation,reviewed:reviewed,target:targetId,expected:expected,linked:linked){
                throw Failure(kind:.validation,message:"The exact link change was not confirmed.")
            }
            return result
        }catch is CancellationError{throw CancellationError()}
        catch{
            guard let operation,let reviewed,owns() else{throw error}
            let fresh=try? await starlinkGraph(storyId:storyId)
            if owns(),let fresh,fresh.confirmsEdit(operation,reviewed:reviewed,target:targetId,expected:expected,linked:linked){
                return fresh
            }
            throw error
        }
    }

    public func anuxeveDmReceipts(after:String) async throws -> AnuxeveDmReceiptPage? {
        do{
            let request = URLRequest(url: url("/api/anuxeve/dm-deletion/receipts?after=\(q(after))"),
                                     cachePolicy: .reloadIgnoringLocalCacheData)
            let raw = try await send(request, rejectsRedirects: true)
            let page = try decoder.decode(AnuxeveDmReceiptPage.self, from: raw)
            guard page.confirmed(owner:userId,after:after) else{throw Failure(kind:.validation,message:"Retirement page not confirmed.")}
            return page
        }catch let failure as Failure where failure.kind == .notFound{return nil}
    }
    public func anuxeveDmDeletion(room:String) async throws -> AnuxeveDmDeletion? {
        do{
            let result: AnuxeveDmDeletion = try await signedFreshRead("/api/anuxeve/dm-deletion/\(q(room))")
            guard result.confirmed(owner:userId,room:room) else{throw Failure(kind:.validation,message:"Deletion status not confirmed.")}
            return result
        }catch let failure as Failure where failure.kind == .notFound{return nil}
    }
    public func anuxeveDeleteDm(_ snapshot:AnuxeveDmDeletion) async throws -> AnuxeveDmDeletion{
        guard authToken?.isEmpty == false, !userId.isEmpty,
              snapshot.confirmed(owner:userId,room:snapshot.conversationId),snapshot.state=="active",snapshot.eligible==true,
              let at=snapshot.updatedAt,let revision=snapshot.metadataRev else{throw Failure(kind:.validation,message:"Refresh deletion status.")}
        do {
            let data = try await postRaw("/api/anuxeve/dm-deletion/\(q(snapshot.conversationId))",
                body: ["confirm": "delete-for-both", "updatedAt": at, "metadataRev": revision], rejectsRedirects: true)
            let result=try decoder.decode(AnuxeveDmDeletion.self,from:data)
            guard result.confirmed(owner:userId,room:snapshot.conversationId),result.state=="deleted" else{throw Failure(kind:.validation,message:"Deletion not confirmed.")}
            return result
        } catch {
            // A submitted operation can commit even if its response is lost.
            // Read the same room's receipt once; never resend deletion here.
            try Task.checkCancellation()
            if let status = (error as? Failure)?.status, [400, 401, 403, 404].contains(status) { throw error }
            let observed = try? await anuxeveDmDeletion(room: snapshot.conversationId)
            try Task.checkCancellation()
            if let observed, observed.state == "deleted" { return observed }
            throw error
        }
    }
    public func anuxeveGlobalPage(before:String,known:AnuxeveGlobalPage?=nil,
                                  mayDispatch: (@MainActor @Sendable () -> Bool)? = nil) async throws -> AnuxeveGlobalPage? {
        guard authToken?.isEmpty == false, !userId.isEmpty else {
            throw Failure(kind: .auth, message: "Sign in to read Global Chat.")
        }
        let priorToken=known?.tokenFor(owner:userId,before:before)
        let proof=priorToken.map{"&snapshot="+q($0)} ?? ""
        var request=URLRequest(url:url("/api/anuxeve/global-chat?before=\(q(before))\(proof)"),cachePolicy:.reloadIgnoringLocalCacheData)
        request.httpMethod="GET"
        request.setValue("no-cache, no-store",forHTTPHeaderField:"Cache-Control")
        do{
            let data=try await send(request,rejectsRedirects:true,mayDispatch:mayDispatch)
            let page=try decoder.decode(AnuxeveGlobalPage.self,from:data)
            if page.feedSnapshotVersion==nil {
                let object=try JSONSerialization.jsonObject(with:data) as? [String:Any]
                let proofFields: Set<String> = ["feedSnapshotVersion","requestedBefore","snapshotToken","unchanged"]
                guard let object,proofFields.isDisjoint(with:object.keys) else {
                    throw Failure(kind:.validation,message:"Global Chat snapshot was not confirmed.")
                }
            }
            guard let adopted=page.adopting(owner:userId,before:before,known:known) else {
                throw Failure(kind:.validation,message:"Global Chat snapshot was not confirmed.")
            }
            return adopted
        }catch let failure as Failure where failure.kind == .notFound{return nil}
    }
    func globalMembership(mayDispatch: (@MainActor @Sendable () -> Bool)? = nil) async throws -> GlobalMembershipReceipt {
        let receipt: GlobalMembershipReceipt = try await signedFreshRead("/api/anuxeve/global-chat/membership",mayDispatch:mayDispatch)
        guard receipt.valid(owner:userId) else { throw Failure(kind:.validation,message:"Membership was not confirmed.") }
        return receipt
    }

    func changeGlobalMembership(_ intent:GlobalMembershipIntent,cancel:Bool,
                                mayDispatch: (@MainActor @Sendable () -> Bool)? = nil) async throws -> GlobalMembershipReceipt {
        guard intent.valid else { throw Failure(kind:.validation,message:"Review the current Global Chat membership.") }
        let body:[String:Any] = ["userId":userId,"join":intent.join,"rulesVersion":intent.rulesVersion,
                                 "reviewedRevision":intent.reviewedRevision,"operationId":intent.operationId,"cancel":cancel]
        let raw=try await postRaw("/api/anuxeve/global-chat/membership",body:body,rejectsRedirects:true,mayDispatch:mayDispatch)
        let receipt=try decoder.decode(GlobalMembershipReceipt.self,from:raw)
        guard receipt.confirms(owner:userId,intent:intent) else {
            throw Failure(kind:.validation,message:"Membership change was not confirmed.")
        }
        return receipt
    }

    public func anuxeveGlobalAction(_ action:AnuxeveGlobalAction,
                                    mayDispatch: (@MainActor @Sendable () -> Bool)? = nil) async throws -> AnuxeveGlobalReceipt{
        var body:[String:Any]=["action":action.action]
        if let v=action.content{body["content"]=v};if let v=action.clientId{body["clientId"]=v}
        if let v=action.messageId{body["messageId"]=v};if let v=action.reason{body["reason"]=v};if let v=action.rulesVersion{body["rulesVersion"]=v}
        let data=try await postRaw("/api/anuxeve/global-chat",body:body,rejectsRedirects:true,mayDispatch:mayDispatch)
        let r=try decoder.decode(AnuxeveGlobalReceipt.self,from:data)
        guard r.confirmed(owner:userId,request:action) else{throw Failure(kind:.validation,message:"Action not confirmed.")}
        return r
    }
    func anuxeveGlobalModerationReceipt(_ action: AnuxeveGlobalAction,
                                         mayDispatch: (@MainActor @Sendable () -> Bool)? = nil) async throws -> Bool {
        struct Proof: Decodable {
            let version: Int
            let viewerId: String
            let action: String
            let messageId: String
            let reason: String
            let confirmed: Bool
        }
        guard authToken?.isEmpty == false, ["remove", "report"].contains(action.action),
              let id = action.messageId, !id.isEmpty else { throw CocoaError(.coderInvalidValue) }
        let reason = action.reason ?? ""
        let data = try await postRaw("/api/anuxeve/global-chat/action-receipt",
            body: ["action": action.action, "messageId": id, "reason": reason], rejectsRedirects: true, mayDispatch: mayDispatch)
        let proof = try decoder.decode(Proof.self, from: data)
        guard proof.version == 1, proof.viewerId == userId, proof.action == action.action,
              proof.messageId == id, proof.reason == reason else { throw CocoaError(.coderInvalidValue) }
        try Task.checkCancellation()
        return proof.confirmed
    }

    func anuxeveGlobalSendReceipt(clientId: String,
                                  mayDispatch: (@MainActor @Sendable () -> Bool)? = nil) async throws -> AnuxeveGlobalSendReceipt {
        let invalid = Failure(kind: .validation, message: "Global Chat receipt not confirmed.")
        guard AnuxeveGlobalSendReceipt.validId(clientId) else { throw invalid }
        let data = try await postRaw("/api/anuxeve/global-chat/receipt?resolution=2", body: ["clientId": clientId],
                                     rejectsRedirects: true, mayDispatch: mayDispatch)
        let receipt = try decoder.decode(AnuxeveGlobalSendReceipt.self, from: data)
        guard receipt.confirmed(owner: userId, clientId: clientId) else { throw invalid }
        return receipt
    }

    func cancelAnuxeveGlobalSend(clientId: String,
                                 mayDispatch: (@MainActor @Sendable () -> Bool)? = nil) async throws -> AnuxeveGlobalSendReceipt {
        let invalid = Failure(kind: .validation, message: "Public send cancellation was not confirmed.")
        guard authToken?.isEmpty == false, AnuxeveGlobalSendReceipt.validId(clientId) else { throw invalid }
        let data = try await postRaw("/api/anuxeve/global-chat/cancel-send",
            body: ["clientId": clientId], rejectsRedirects: true, mayDispatch: mayDispatch)
        let receipt = try decoder.decode(AnuxeveGlobalSendReceipt.self, from: data)
        guard receipt.confirmed(owner: userId, clientId: clientId), receipt.state != "notObserved" else { throw invalid }
        try Task.checkCancellation()
        return receipt
    }


    func trophyShelf(subject: String) async throws -> TrophyShelfState? {
        do {
            let shelf: TrophyShelfState = try await get("/api/anuxeve/profile-trophies/\(q(subject))")
            guard shelf.confirmed(userId, subject) else { throw Failure(kind: .validation, message: "Trophy shelf not confirmed.") }
            return shelf
        } catch let error as Failure where error.status == 404 { return nil }
    }

    func makeTrophyShelfPrivate(subject:String,revision:Int) async throws -> TrophyShelfState {
        let bytes=try await patchRaw("/api/anuxeve/profile-trophies/\(q(subject))/privacy",body:["expectedRevision":revision])
        let state=try decoder.decode(TrophyShelfState.self,from:bytes)
        guard subject==userId,state.confirmed(userId,subject),state.visibility=="private",
              (revision...revision+1).contains(state.revision) else{
            throw Failure(kind:.validation,message:"Trophy shelf privacy was not confirmed.")
        }
        return state
    }

    func saveTrophyShelf(subject: String, revision: Int, visibility: String, featured: String) async throws -> TrophyShelfState {
        let bytes = try await postRaw("/api/anuxeve/profile-trophies/\(q(subject))",
            body: ["revision": revision, "visibility": visibility, "featured": featured])
        let shelf = try decoder.decode(TrophyShelfState.self, from: bytes)
        guard shelf.confirmed(userId, subject), shelf.canEdit, shelf.revision == revision + 1,
              shelf.visibility == visibility, shelf.featured == featured else {
            throw Failure(kind: .validation, message: "Trophy shelf save was not confirmed.")
        }
        return shelf
    }

    func profileVerification(subject: String) async throws -> WireVerificationBadge? {
        struct Receipt: Decodable {
            let viewerId: String
            let subjectId: String
            let assertion: WireVerificationBadge?
        }
        let receipt: Receipt = try await get("/api/anuxeve/profile-verification/\(q(subject))", rejectsRedirects: true)
        guard receipt.viewerId == userId, receipt.subjectId == subject else {
            throw Failure(kind: .validation, message: "Profile verification was not confirmed.")
        }
        guard let mark = receipt.assertion else { return nil }
        guard ["standard", "community", "premium"].contains(mark.kind),
              let expiry = PulseFormat.date(mark.validUntil), expiry.timeIntervalSinceNow <= 180 else {
            throw Failure(kind: .validation, message: "Profile verification was not confirmed.")
        }
        return mark
    }

    public func anuxeveCircles(search:String,after:String) async throws -> AnuxeveCircles? {
        do{
            let r:AnuxeveCircles=try await signedFreshRead("/api/anuxeve/story-circles?search=\(q(search))&after=\(q(after))")
            guard let page=r.confirmed(userId,search:search,after:after) else{throw Failure(kind:.validation,message:"Circle not confirmed.")}
            return page
        }catch let failure as Failure where failure.kind == .notFound{return nil}
    }
    @MainActor
    func anuxeveCirclesSave(mode:String,revision:Int,peerIds:[String],modern:Bool,owns:()->Bool) async throws -> AnuxeveCircles {
        guard owns() else{throw CancellationError()}
        let operation=modern ? UUID().uuidString.lowercased():nil
        var body:[String:Any]=["mode":mode,"revision":revision,"peerIds":peerIds]
        if let operation{body["operationId"]=operation}
        do {
            let data=try await postRaw("/api/anuxeve/story-circles",body:body,rejectsRedirects:true)
            let r=try decoder.decode(AnuxeveCircles.self,from:data)
            guard revision<Int.max,r.confirmed(userId) != nil,r.mode==mode,r.revision==revision+1,
                  Set(r.selected.map{$0.id})==Set(peerIds),
                  operation.map({r.confirms($0,reviewed:revision,wantedMode:mode,peers:peerIds)}) ?? true else{
                throw Failure(kind:.validation,message:"Circle save not confirmed.")
            }
            return r
        }catch is CancellationError{throw CancellationError()}
        catch{
            guard let operation,owns() else{throw error}
            let fresh=try? await anuxeveCircles(search:"",after:"")
            if owns(),let fresh,fresh.confirms(operation,reviewed:revision,wantedMode:mode,peers:peerIds){return fresh}
            throw error
        }
    }
    func nativeVoiceBioBytes(subject:String,clip:NativeVoiceBioReceipt.Clip) async throws -> AuthorizedProfileAudio {
        guard subject.range(of: "^[A-Za-z0-9_-]{1,128}$", options: .regularExpression) != nil,
              clip.valid(subject: subject) else { throw CocoaError(.coderInvalidValue) }
        return try await boundedProfileWav(subject:subject,kind:"voice-bio",path:clip.path,visibilityReceipt:clip.visibilityReceipt)
    }

    func profileTrack(subject: String) async throws -> ProfileTrackReceipt? {
        do {
            let receipt: ProfileTrackReceipt = try await signedFreshRead("/api/anuxeve/profile-track/\(q(subject))")
            guard receipt.confirmed(viewer: userId, subject: subject) else { throw CocoaError(.coderInvalidValue) }
            return receipt
        } catch let failure as Failure where failure.status == 404 { return nil }
    }

    func saveProfileTrack(url: String, shared: Bool, revision: Int64) async throws -> ProfileTrackReceipt {
        guard authToken?.isEmpty == false, !userId.isEmpty, (0..<(Int64(1) << 62)).contains(revision) else {
            throw CocoaError(.coderInvalidValue)
        }
        let operation = UUID().uuidString.lowercased()
        let removing = url.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty
        let expected = removing ? nil : ProfileTrackReceipt.Track.normalize(url)
        guard removing || expected != nil else {
            throw Failure(kind: .validation, message: "Use a Spotify track or YouTube video HTTPS link.")
        }
        let visibility = shared && expected != nil ? "connections" : "private"
        let data = try await patchRaw("/api/anuxeve/profile-track/\(q(userId))", body: [
            "userId": userId, "url": expected?.url?.absoluteString ?? "", "visibility": visibility,
            "expectedRevision": revision, "operationId": operation
        ], rejectsRedirects: true)
        let receipt = try decoder.decode(ProfileTrackReceipt.self, from: data)
        guard receipt.confirmed(viewer: userId, subject: userId), receipt.operationId == operation,
              let state = receipt.settings, (revision...(revision + 1)).contains(state.revision),
              state.visibility == visibility, receipt.track == expected else {
            throw CocoaError(.coderInvalidValue)
        }
        return receipt
    }

    func profileSoundtrack(subject: String) async throws -> ProfileSoundtrackReceipt? {
        do {
            let receipt: ProfileSoundtrackReceipt = try await signedFreshRead("/api/anuxeve/profile-soundtrack/\(q(subject))")
            guard receipt.confirmed(viewer: userId, subject: subject) else { throw CocoaError(.coderInvalidValue) }
            return receipt
        } catch let failure as Failure where failure.status == 404 { return nil }
    }

    @MainActor
    func updateProfileSoundtrackVisibility(_ visibility:String,revision:Int,asset:String?,owns:()->Bool) async throws -> ProfileSoundtrackReceipt {
        guard owns(),revision>=0,revision<Int.max else{throw CancellationError()}
        let operation=asset.map{_ in UUID().uuidString.lowercased()}
        var body:[String:Any]=["userId":userId,"visibility":visibility,"expectedRevision":revision]
        if let operation,let asset{body["operationId"]=operation;body["expectedAssetId"]=asset}
        do{
            let data=try await patchRaw("/api/anuxeve/profile-soundtrack/\(q(userId))/visibility",body:body,rejectsRedirects:true)
            let receipt=try decoder.decode(ProfileSoundtrackReceipt.self,from:data)
            guard receipt.confirmed(viewer:userId,subject:userId),let settings=receipt.settings,
                  settings.hasRecording,settings.visibility==visibility,(revision...revision+1).contains(settings.revision) else{
                throw CocoaError(.coderInvalidValue)
            }
            if let operation,let asset,settings.sharingOperation?.confirms(operation,asset:asset,prior:revision,visibility:visibility) != true{
                throw CocoaError(.coderInvalidValue)
            }
            return receipt
        }catch is CancellationError{throw CancellationError()}
        catch{
            guard let operation,let asset,owns() else{throw error}
            let receipt=try? await profileSoundtrack(subject:userId)
            if owns(),let receipt,receipt.settings?.sharingOperation?.confirms(operation,asset:asset,prior:revision,visibility:visibility)==true{
                return receipt
            }
            throw error
        }
    }

    func saveProfileSoundtrack(path: String?, visibility: String, revision: Int) async throws -> ProfileSoundtrackReceipt {
        let body: [String: Any] = ["userId": userId, "filePath": path.map { $0 as Any } ?? NSNull(),
                                   "visibility": visibility, "expectedRevision": revision]
        let data = try await patchRaw("/api/anuxeve/profile-soundtrack/\(q(userId))", body: body, rejectsRedirects: true)
        let receipt = try decoder.decode(ProfileSoundtrackReceipt.self, from: data)
        guard receipt.confirmed(viewer: userId, subject: userId), let settings = receipt.settings,
              (revision...(revision + 1)).contains(settings.revision), settings.visibility == visibility else {
            throw CocoaError(.coderInvalidValue)
        }
        if let path {
            let prefix = "/api/uploads/"
            let raw = path.hasPrefix(prefix) ? String(path.dropFirst(prefix.count)) : path
            guard raw.hasSuffix(".wav"), receipt.clip?.path ==
                "/api/uploads/profile-soundtrack/\(userId)/\(raw.dropLast(4))" else { throw CocoaError(.coderInvalidValue) }
        } else if settings.hasRecording || receipt.clip != nil { throw CocoaError(.coderInvalidValue) }
        return receipt
    }

    func profileSoundtrackBytes(subject:String,clip:ProfileSoundtrackReceipt.Clip) async throws -> AuthorizedProfileAudio {
        guard clip.valid(subject: subject) else { throw CocoaError(.coderInvalidValue) }
        return try await boundedProfileWav(subject:subject,kind:"profile-soundtrack",path:clip.path,visibilityReceipt:clip.visibilityReceipt)
    }

    private func boundedProfileWav(subject:String,kind:String,path:String,visibilityReceipt:String?=nil) async throws -> AuthorizedProfileAudio {
        guard let token=authToken,!token.isEmpty,!userId.isEmpty else{throw CocoaError(.coderInvalidValue)}
        let address=url(path)
        var request=URLRequest(url:address,cachePolicy:.reloadIgnoringLocalCacheData,timeoutInterval:15)
        request.setValue("no-cache, no-store",forHTTPHeaderField:"Cache-Control")
        if let visibilityReceipt { request.setValue(visibilityReceipt, forHTTPHeaderField:"X-Anuxeve-Audio-Review") }
        let (bytes,response)=try await Self.protectedStoryMediaSession.bytes(
            for:Self.authorized(request,token:token),delegate:SignedGatewayNoRedirect())
        guard let http = response as? HTTPURLResponse, http.statusCode == 200, http.url == address,
              http.mimeType == "audio/wav", http.expectedContentLength <= 480044 else { throw CocoaError(.fileReadUnknown) }
        var audio = Data()
        for try await byte in bytes {
            guard audio.count < 480044 else { throw CocoaError(.fileReadCorruptFile) }
            audio.append(byte)
            if (audio.count & 0x3fff) == 0 { try Task.checkCancellation() }
        }
        try Task.checkCancellation()
        guard audio.count>=16044 else{throw CocoaError(.fileReadCorruptFile)}
        let digest=SHA256.hash(data:audio).map{String(format:"%02x",$0)}.joined()
        let draft=AuthorizedProfileAudio(bytes:audio,subject:subject,kind:kind,path:path,digest:digest,deadline:ContinuousClock().now,visibilityReceipt:visibilityReceipt)
        let deadline=try await renewProfileAudio(draft)
        return AuthorizedProfileAudio(bytes:audio,subject:subject,kind:kind,path:path,digest:digest,deadline:deadline,visibilityReceipt:visibilityReceipt)
    }

    func observeProfileAudioExpiry(_ choice:PendingProfileAudioSave) async throws -> Bool {
        guard let digest=choice.digest else{return false}
        let raw=try await postRaw("/api/anuxeve/profile-audio/observe-expiry",
            body:["path":choice.path,"uploadKey":choice.key,"sha256":digest],rejectsRedirects:true)
        struct Observation:Decodable {
            let version:Int
            let ownerId:String,state:String
            let path:String?,uploadKey:String?,sha256:String?
        }
        let result=try decoder.decode(Observation.self,from:raw)
        guard result.version==1,result.ownerId==userId else{throw CocoaError(.coderInvalidValue)}
        if result.state=="notObserved",result.path==nil,result.uploadKey==nil,result.sha256==nil{return false}
        guard result.state=="expiredUnused",result.path==choice.path,result.uploadKey==choice.key,result.sha256==digest else{
            throw CocoaError(.coderInvalidValue)
        }
        return true
    }

    func renewProfileAudio(_ audio:AuthorizedProfileAudio) async throws -> ContinuousClock.Instant {
        let asset=audio.path.split(separator:"/").last.map(String.init) ?? ""
        let safeID="^[A-Za-z0-9_-]{1,128}$"
        guard ["voice-bio","profile-soundtrack"].contains(audio.kind),
              audio.subject.range(of:safeID,options:.regularExpression) != nil,
              asset.range(of:safeID,options:.regularExpression) != nil,
              audio.path=="/api/uploads/\(audio.kind)/\(audio.subject)/\(asset)" else{throw CocoaError(.coderInvalidValue)}
        struct UseProof:Decodable {
            let version:Int
            let viewerId:String,subjectId:String,assetId:String,kind:String
            let bytes:Int
            let sha256:String
            let validForMs:Int64
            let visibilityReceipt:String?
        }
        let clock=ContinuousClock()
        let started=clock.now
        let proof:UseProof=try await signedFreshRead(audio.path+"?audioProof=1")
        try Task.checkCancellation()
        guard (1...6000).contains(proof.validForMs) else{throw CocoaError(.fileReadUnknown)}
        let deadline=started.advanced(by:.milliseconds(proof.validForMs))
        guard deadline>clock.now,proof.version==1,proof.viewerId==userId,proof.subjectId==audio.subject,
              proof.assetId==asset,proof.kind==audio.kind,proof.bytes==audio.bytes.count,proof.sha256==audio.digest,
              audio.visibilityReceipt==nil || audio.visibilityReceipt==proof.visibilityReceipt else{
            throw Failure(kind:.validation,message:"Profile audio access couldn’t be confirmed.")
        }
        return deadline
    }

    private func priorityRead<T: Decodable>(_ path: String, as type: T.Type) async throws -> T {
        guard authToken?.isEmpty == false else { throw CocoaError(.coderInvalidValue) }
        let request = URLRequest(url: url(path), cachePolicy: .reloadIgnoringLocalCacheData, timeoutInterval: 12)
        let data = try await send(request, rejectsRedirects: true)
        try Task.checkCancellation()
        return try decoder.decode(type, from: data)
    }

    func nativePriorityContacts(after:String?=nil, available:Bool=false,search:String="") async throws -> NativePriorityListReceipt {
        let path="/api/anuxeve/priority-contacts?after="+q(after ?? "")+(available ? "&view=available" : "")+(search.isEmpty ? "" : "&q="+q(search))
        let value = try await priorityRead(path, as: NativePriorityListReceipt.self)
        guard value.confirmed(owner:userId,cursor:after,expectedAvailable:available,expectedSearch:search) else{throw CocoaError(.coderInvalidValue)}
        return value
    }

    func nativePriorityContact(peer: String) async throws -> NativePriorityContactReceipt {
        let value = try await priorityRead("/api/anuxeve/priority-contacts/\(q(peer))", as: NativePriorityContactReceipt.self)
        guard value.confirmed(owner: userId, peer: peer) else { throw CocoaError(.coderInvalidValue) }
        return value
    }

    func setNativePriorityContact(peer: String, enabled: Bool, revision: Int, connectionRevision: Int,
                                  operation:String?,cancel:Bool=false) async throws -> NativePriorityContactReceipt {
        var body:[String:Any] = ["userId":userId,"enabled":enabled,"expectedRevision":revision,
                                 "expectedConnectionRevision":connectionRevision]
        if let operation {body["operationId"]=operation}
        if cancel {body["cancel"]=true}
        let raw = try await patchRaw("/api/anuxeve/priority-contacts/\(q(peer))", body:body,rejectsRedirects:true)
        let value = try decoder.decode(NativePriorityContactReceipt.self, from: raw)
        guard value.confirmed(owner:userId,peer:peer),value.enabled==enabled || value.operation?.cancelled==true,value.eligible,
              value.revision >= revision, value.revision - revision <= 1,
              value.connectionRevision == connectionRevision,
              operation.map({value.confirmsOperation($0,reviewed:revision,connection:connectionRevision,desired:enabled)}) ?? true else {
            throw CocoaError(.coderInvalidValue)
        }
        return value
    }

    func stageProfileAudio(_ data: Data, clientKey: String) async throws -> String {
        guard (16_044...480_044).contains(data.count), authToken?.isEmpty == false,
              clientKey.range(of: "^[A-Za-z0-9_-]{16,128}$", options: .regularExpression) != nil else {
            throw Failure(kind: .validation, message: "Choose a valid, short profile recording.")
        }
        let response = try await postRaw("/api/uploads", body: [
            "dataUrl": "data:audio/wav;base64," + data.base64EncodedString(), "clientKey": clientKey
        ], timeoutCap: 20, rejectsRedirects: true)
        let result = try decoder.decode(WireUploadResult.self, from: response)
        guard result.receipt != nil, let path = result.filePath,
              path.range(of: #"^(/api/uploads/)?[0-9a-f]{32}\.wav$"#, options: .regularExpression) != nil else {
            throw Failure(kind: .validation, message: "The profile audio upload was not confirmed.")
        }
        try validateScopedUpload(result, bytes: data, mime: "audio/wav", clientKey: clientKey)
        return path
    }

    func nativeVoiceBio(subject: String) async throws -> NativeVoiceBioReceipt? {
        do {
            let receipt: NativeVoiceBioReceipt = try await signedFreshRead("/api/anuxeve/voice-bio/\(q(subject))")
            guard receipt.isConfirmed(viewer: userId, subject: subject) else { throw CocoaError(.coderInvalidValue) }
            return receipt
        } catch let failure as Failure where failure.status == 404 {
            return nil
        }
    }

    @MainActor
    func saveNativeVoiceBio(path:String?,keep:Bool,visibility:String,revision:Int,asset:String?,owns:()->Bool) async throws -> NativeVoiceBioReceipt {
        guard owns(),revision>=0,revision<Int.max else{throw CancellationError()}
        let operation=asset.map{_ in UUID().uuidString.lowercased()}
        var payload:[String:Any]=["userId":userId,"filePath":path.map{$0 as Any} ?? NSNull(),
            "keepCurrent":keep,"visibility":visibility,"expectedRevision":revision]
        if let operation,let asset{payload["operationId"]=operation;payload["expectedAssetId"]=asset}
        do {
            let raw=try await patchRaw("/api/anuxeve/voice-bio/\(q(userId))",body:payload,rejectsRedirects:true)
            let receipt=try decoder.decode(NativeVoiceBioReceipt.self,from:raw)
            guard receipt.isConfirmed(viewer:userId,subject:userId),let settings=receipt.settings,settings.visibility==visibility,
                  (revision...revision+1).contains(settings.revision),settings.hasRecording==(keep||path != nil) else{
                throw CocoaError(.coderInvalidValue)
            }
            if let operation,let asset,settings.sharingOperation?.confirms(operation,asset:asset,prior:revision,visibility:visibility) != true{
                throw CocoaError(.coderInvalidValue)
            }
            if let path{
                let filename=path.split(separator:"/").last ?? ""
                guard filename.hasSuffix(".wav"),receipt.clip?.path=="/api/uploads/voice-bio/\(userId)/\(filename.dropLast(4))" else{
                    throw CocoaError(.coderInvalidValue)
                }
            }
            return receipt
        }catch is CancellationError{throw CancellationError()}
        catch{
            guard let operation,let asset,owns() else{throw error}
            let receipt=try? await nativeVoiceBio(subject:userId)
            if owns(),let receipt,receipt.settings?.sharingOperation?.confirms(operation,asset:asset,prior:revision,visibility:visibility)==true{
                return receipt
            }
            throw error
        }
    }

    func privateScenePack() async throws -> PrivateScenePackReceipt? {
        do {
            let response: PrivateScenePackReceipt = try await signedFreshRead("/api/anuxeve/me/profile-scene-pack")
            guard response.confirmed(owner: userId) else { throw CocoaError(.coderInvalidValue) }
            return response
        } catch let failure as Failure where failure.kind == .notFound { return nil }
    }

    @MainActor
    func writePrivateScenePack(_ write: PrivateScenePackWrite, owns: () -> Bool) async throws -> PrivateScenePackReceipt {
        guard owns(), write.valid, authToken?.isEmpty == false else { throw CancellationError() }
        var request = URLRequest(url: url("/api/anuxeve/me/profile-scene-pack"),
                                 cachePolicy: .reloadIgnoringLocalCacheData)
        request.httpMethod = "PATCH"
        request.httpShouldHandleCookies = false
        request.setValue("application/json", forHTTPHeaderField: "Content-Type")
        request.setValue("no-cache, no-store", forHTTPHeaderField: "Cache-Control")
        request.httpBody = try JSONSerialization.data(withJSONObject: [
            "operationId": write.operationId, "expectedRevision": write.expectedRevision,
            "recipe": write.recipe.map { $0 as Any } ?? NSNull()
        ])
        let bytes = try await send(request, timeoutCap: 8, rejectsRedirects: true)
        guard owns() else { throw CancellationError() }
        guard bytes.count <= 8192 else { throw CocoaError(.coderInvalidValue) }
        let confirmed = try decoder.decode(PrivateScenePackReceipt.self, from: bytes)
        guard confirmed.confirmed(owner: userId), confirmed.confirms(write) else {
            throw CocoaError(.coderInvalidValue)
        }
        return confirmed
    }

    public func anuxeveWorld(subject:String) async throws -> AnuxeveWorldReceipt? {
        do{
            let result:AnuxeveWorldReceipt=try await signedFreshRead("/api/anuxeve/profile-world/\(q(subject))")
            guard result.confirmed(viewer:userId,subject:subject) else{throw Failure(kind:.validation,message:"Profile world not confirmed.")}
            return result
        }catch let failure as Failure where failure.kind == .notFound{return nil}
    }
    func renewAmbientProfileMusic(subject:String,music:String,adaptive:Bool,atmosphere:String,musicReview:String?) async throws -> ContinuousClock.Instant {
        struct Proof:Decodable {
            let viewerId:String, subjectId:String, music:String, sceneAtmosphere:String
            let adaptiveMusic:Bool
            let validForMs:Int
            let musicReview:String?
        }
        let clock=ContinuousClock(), started=ContinuousClock().now
        let proof:Proof=try await signedFreshRead("/api/anuxeve/profile-world/\(q(subject))?musicAccess=1")
        let unavailable=Failure(kind:.validation,message:"Profile music access couldn’t be confirmed.")
        guard proof.viewerId==userId,proof.subjectId==subject,proof.music==music,proof.adaptiveMusic==adaptive,
              proof.sceneAtmosphere==atmosphere,(1...6000).contains(proof.validForMs),
              musicReview==nil || musicReview==proof.musicReview else{throw unavailable}
        let deadline=started.advanced(by:.milliseconds(proof.validForMs))
        guard deadline>clock.now else{throw unavailable}
        return deadline
    }

    public func anuxeveWorldSave(_ settings:AnuxeveWorldSettings,reviewedOperation:Bool=false,owns:()->Bool={true}) async throws -> AnuxeveWorldReceipt{
        let unavailable=Failure(kind:.validation,message:"Profile world settings weren’t confirmed.")
        guard owns(),settings.revision>=0,settings.revision<Int.max else{throw unavailable}
        let operation=reviewedOperation ? UUID().uuidString.lowercased() : nil
        let tree:Any=settings.treeOverride.map{$0 as Any} ?? NSNull()
        var body:[String:Any]=["treeOverride":tree,"music":settings.music,"musicVisibility":settings.musicVisibility,"revision":settings.revision]
        if let operation{body["operationId"]=operation}
        if let adaptive=settings.adaptiveMusic{body["adaptiveMusic"]=adaptive}
        if let scene=settings.scene{
            var options = ["theme":scene.theme,"visibility":scene.visibility]
            if let atmosphere=scene.atmosphere { options["atmosphere"]=atmosphere }
            body["scene"]=options
        }
        do{
            let data=try await postRaw("/api/anuxeve/profile-world/\(q(userId))",body:body,rejectsRedirects:true)
            let result=try decoder.decode(AnuxeveWorldReceipt.self,from:data)
            guard owns(),result.confirmed(viewer:userId,subject:userId),result.confirmsSave(settings,operation:operation) else{throw unavailable}
            return result
        }catch is CancellationError{throw CancellationError()}
        catch{
            guard let operation,owns() else{throw error}
            let receipt=try? await anuxeveWorld(subject:userId)
            if owns(),let receipt,receipt.confirmsSave(settings,operation:operation){return receipt}
            throw error
        }
    }
    func nativeLegacyInvitation() async throws -> NativeLegacyInvitation? {
        struct ViewReceipt: Decodable {
            let version: Int
            let ownerId: String
            let invitation: NativeLegacyInvitation?
        }
        let r:ViewReceipt = try await signedFreshRead("/api/anuxeve/legacy-invitation")
        guard r.version==1, r.ownerId==userId, r.invitation?.valid != false else {
            throw Failure(kind:.validation,message:"Legacy invitation was not confirmed.")
        }
        return r.invitation
    }

    func decideNativeLegacyInvitation(_ invitation: NativeLegacyInvitation, action: String, nonce: UUID) async throws {
        struct Receipt: Decodable {
            let version: Int
            let ownerId, invitationId, action, nonce: String
            let revision: Int64
        }
        let operation=nonce.uuidString.lowercased()
        let bytes=try await patchRaw("/api/anuxeve/legacy-invitation", body: [
            "invitation":invitation.id,"revision":invitation.revision,"action":action,"nonce":operation
        ], rejectsRedirects:true)
        let r=try decoder.decode(Receipt.self,from:bytes)
        guard r.version==1,r.ownerId==userId,r.invitationId==invitation.id,r.action==action,
              r.nonce==operation,r.revision==invitation.revision+1 else {
            throw Failure(kind:.validation,message:"Legacy invitation decision was not confirmed.")
        }
    }

    func nativeCommunityPreview() async throws -> NativeFeaturePreview {
        let r:NativeFeaturePreview = try await signedFreshRead("/api/anuxeve/feature-previews/community-mentions")
        guard r.confirms(userId) else { throw Failure(kind:.validation,message:"Feature preview not confirmed.") }
        return r
    }

    func saveNativeCommunityPreview(_ state: NativeFeaturePreview, enabled: Bool) async throws -> NativeFeaturePreview {
        guard state.confirms(userId), let stage=state.stage, let stageRevision=state.stageRevision else {
            throw Failure(kind:.validation,message:"Review the preview before saving.")
        }
        let body: [String:Any] = ["feature":"community-mentions","stage":stage,"stageRevision":stageRevision,
                                   "revision":state.revision,"enabled":enabled]
        let bytes = try await patchRaw("/api/anuxeve/feature-previews/community-mentions",body:body,rejectsRedirects:true)
        let r = try decoder.decode(NativeFeaturePreview.self,from:bytes)
        guard r.confirms(userId), r.feature==state.feature, r.stage==stage, r.stageRevision==stageRevision,
              r.enabled==enabled, r.revision==state.revision+(state.enabled==enabled ? 0 : 1) else {
            throw Failure(kind:.validation,message:"Preview choice not confirmed.")
        }
        return r
    }

    func nativePaidChatTheme() async throws -> NativePaidChatTheme {
        let r: NativePaidChatTheme = try await signedFreshRead("/api/anuxeve/chat-appearance")
        guard r.confirms(owner: userId) else { throw Failure(kind: .validation, message: "Chat appearance was not confirmed.") }
        return r
    }

    func saveNativePaidChatTheme(_ theme: PaidChatLook, revision: Int64) async throws -> NativePaidChatTheme {
        guard !userId.isEmpty, authToken?.isEmpty == false, (0..<Int64.max).contains(revision) else {
            throw Failure(kind: .validation, message: "Review chat appearance again before saving.")
        }
        let raw = try await patchRaw("/api/anuxeve/chat-appearance", body: ["theme": theme.rawValue, "revision": revision],
                                     rejectsRedirects: true)
        let r = try decoder.decode(NativePaidChatTheme.self, from: raw)
        guard r.confirms(owner: userId), r.theme == theme, r.revision == revision || r.revision == revision + 1 else {
            throw Failure(kind: .validation, message: "Chat appearance was not confirmed.")
        }
        return r
    }

    public func anuxeveSupport(ticketId:String?=nil,cursor:String?=nil) async throws -> AnuxeveSupportReceipt{
        let r:AnuxeveSupportReceipt=try await signedFreshRead("/api/anuxeve/support"+(ticketId.map{"?ticketId="+q($0)} ?? cursor.map{"?cursor="+q($0)} ?? ""))
        guard r.confirmed(owner:userId,expected:ticketId),r.pageCursor==cursor,ticketId != nil || r.ticket == nil else{throw Failure(kind:.validation,message:"Support receipt not confirmed.")}
        return r
    }
    public func anuxeveSupportWrite(_ input:AnuxeveSupportWrite) async throws -> AnuxeveSupportReceipt{
        var body:[String:Any]=["action":input.action,"ticketId":input.ticketId,"clientId":input.clientId,"subject":input.subject,"category":input.category,"body":input.body]
        if input.membershipLane{body["membershipLane"]=true}
        if input.legacyTeamLane{body["legacyTeamLane"]=true}
        if let review=input.closeReview{body["closeReview"]=review}
        if let version=input.messageReceiptVersion{body["messageReceiptVersion"]=version}
        let raw=try await postRaw("/api/anuxeve/support",body:body,rejectsRedirects:true)
        let r=try decoder.decode(AnuxeveSupportReceipt.self,from:raw)
        guard r.confirmed(owner:userId,expected:input.ticketId.isEmpty ? nil:input.ticketId),let ticket=r.ticket else{throw Failure(kind:.validation,message:"Support receipt not confirmed.")}
        if input.action=="close" {
            guard !input.ticketId.isEmpty,ticket.state=="closed",
                  input.closeReview==nil || (r.closedFromReview==input.closeReview && r.closeClientId==input.clientId)
            else{throw Failure(kind:.validation,message:"Support close not confirmed.")}
        }else{
            guard input.action != "create" || (ticket.subject==input.subject&&ticket.category==input.category&&(ticket.membershipLane==true)==input.membershipLane&&(ticket.legacyTeamLane==true)==input.legacyTeamLane),
                  input.messageReceiptVersion==1,r.messageReceiptVersion==1,r.messageClientId==input.clientId,
                  let accepted=r.acceptedMessageId,!accepted.isEmpty,
                  r.messages.contains(where:{$0.id==accepted&&$0.role=="user"&&$0.body==input.body})
            else{throw Failure(kind:.validation,message:"Support message not confirmed.")}
        }
        return r
    }
    func anuxeveSupportOperation(_ input:AnuxeveSupportOperation) async throws -> AnuxeveSupportOperationReceipt{
        guard input.valid else{throw Failure(kind:.validation,message:"Invalid support recovery operation.")}
        let raw=try await postRaw("/api/anuxeve/support/receipt",body:["action":input.action,"ticketId":input.ticketId,"clientId":input.clientId])
        let receipt=try decoder.decode(AnuxeveSupportOperationReceipt.self,from:raw)
        guard receipt.confirms(owner:userId,input) else{throw Failure(kind:.validation,message:"Support operation not confirmed.")}
        return receipt
    }
    private func nativeCommunityPath(_ room: String) throws -> String {
        guard room.range(of: #"^[a-f0-9]{32}$"#, options: .regularExpression) != nil else {
            throw Failure(kind: .validation, message: "Community unavailable.")
        }
        return "/api/v2/communities/" + room
    }

    func nativeCommunityIndex(after: String) async throws -> NativeCommunityIndex {
        let value: NativeCommunityIndex = try await signedFreshRead("/api/v2/communities?after=" + q(after))
        guard value.confirms(userId, after: after) else { throw Failure(kind: .validation, message: "Communities could not be confirmed.") }
        return value
    }

    func nativeReviewCommunity(_ room: String) async throws -> NativeCommunityReview {
        let address = try nativeCommunityPath(room)
        let value: NativeCommunityReview = try await signedFreshRead(address + "/review")
        guard value.confirms(userId, room: room) else { throw Failure(kind: .validation, message: "Community access could not be confirmed.") }
        return value
    }

    func nativeCreateCommunity(name: String, premium: Bool, operation: UUID) async throws -> NativeCommunity {
        guard authToken?.isEmpty == false, (1...60).contains(name.unicodeScalars.count) else {
            throw Failure(kind: .validation, message: "Choose a community name.")
        }
        let key = operation.uuidString.lowercased()
        let bytes = try await postRaw("/api/v2/communities", body: ["name":name, "premium":premium, "clientId":key], rejectsRedirects: true)
        let value = try decoder.decode(NativeCommunityCreateReceipt.self, from: bytes)
        guard value.ownerId == userId, value.clientId == key, value.community.confirms(userId),
              value.community.role == "owner", value.community.name == name, value.community.premium == premium else {
            throw Failure(kind: .validation, message: "Community creation could not be confirmed.")
        }
        return value.community
    }

    func nativeCommunityAction(_ room: String, action: String, revision: Int64, peer: String = "", operation: UUID) async throws {
        let address = try nativeCommunityPath(room)
        let key = operation.uuidString.lowercased()
        var body: [String: Any] = ["action":action, "revision":revision, "nonce":key]
        if !peer.isEmpty { body["peerId"] = peer }
        let bytes = try await postRaw(address + "/membership", body: body, rejectsRedirects: true)
        let value = try decoder.decode(NativeCommunityActionReceipt.self, from: bytes)
        guard value.actionVersion == 1, value.ownerId == userId, value.communityId == room, value.action == action,
              value.reviewedRevision == revision, value.peerId == peer, value.nonce == key else {
            throw Failure(kind: .validation, message: "The community change could not be confirmed.")
        }
    }

    func nativeCommunityRoster(_ room: String) async throws -> NativeCommunityRoster {
        let address = try nativeCommunityPath(room)
        let value: NativeCommunityRoster = try await signedFreshRead(address + "/members")
        guard value.confirms(userId, room: room) else { throw Failure(kind: .validation, message: "Members could not be confirmed.") }
        return value
    }

    func nativeCommunityCandidates(_ room: String, query: String, after: String) async throws -> NativeCommunityInvitePage {
        let address = try nativeCommunityPath(room)
        let value: NativeCommunityInvitePage = try await signedFreshRead(address + "/invite-candidates?q=" + q(query) + "&after=" + q(after))
        guard value.confirms(userId, room: room, query: query, after: after) else {
            throw Failure(kind: .validation, message: "Invite candidates could not be confirmed.")
        }
        return value
    }

    func nativeCommunityMessages(_ room: String, before: String) async throws -> NativeCommunityMessages {
        let address = try nativeCommunityPath(room)
        let value: NativeCommunityMessages = try await signedFreshRead(address + "/messages?before=" + q(before))
        guard value.confirms(userId, room: room) else { throw Failure(kind: .validation, message: "Community messages could not be confirmed.") }
        return value
    }

    func joinNativeLegacyLounge(_ room: String, nonce: UUID) async throws {
        guard room.range(of: #"^[a-f0-9]{32}$"#, options: .regularExpression) != nil else {
            throw Failure(kind: .validation, message: "Legacy Lounge unavailable.")
        }
        struct Receipt: Decodable {
            let version: Int
            let ownerId, communityId, nonce: String
            let joined: Bool
        }
        let operation = nonce.uuidString.lowercased()
        let data = try await postRaw("/api/v2/communities/legacy-lounge/" + room + "/join",
                                     body: ["nonce": operation], rejectsRedirects: true)
        let r = try decoder.decode(Receipt.self, from: data)
        guard r.version == 1, r.ownerId == userId, r.communityId == room, r.nonce == operation, r.joined else {
            throw Failure(kind: .validation, message: "Legacy Lounge entry could not be confirmed.")
        }
    }

    func reportNativeCommunityMessage(_ room: String, message: String, reason: String) async throws {
        struct Receipt: Decodable {
            let version: Int
            let ownerId, communityId, messageId, reason: String
            let accepted: Bool
        }
        let path = try nativeCommunityPath(room) + "/reports"
        let data = try await postRaw(path, body: ["messageId":message, "reason":reason], rejectsRedirects: true)
        let r = try decoder.decode(Receipt.self, from: data)
        guard r.version == 1, r.ownerId == userId, r.communityId == room, r.messageId == message,
              r.reason == reason, r.accepted else { throw Failure(kind:.validation,message:"Report was not confirmed.") }
    }

    func nativeCommunityReviewQueue(_ room: String) async throws -> NativeCommunityReviewQueue {
        let path = try nativeCommunityPath(room) + "/reports/review"
        let r: NativeCommunityReviewQueue = try await signedFreshRead(path)
        guard r.confirms(userId, room: room) else { throw Failure(kind:.validation,message:"Review queue was not confirmed.") }
        return r
    }

    func decideNativeCommunityReport(_ room: String, message: String, action: String, revision: Int64) async throws {
        struct Receipt: Decodable {
            let version: Int
            let ownerId, communityId, messageId, action: String
            let revision: Int64
        }
        let path = try nativeCommunityPath(room) + "/reports/review"
        let data = try await postRaw(path, body: ["messageId":message,"action":action,"revision":revision], rejectsRedirects: true)
        let r = try decoder.decode(Receipt.self, from: data)
        guard r.version == 1, r.ownerId == userId, r.communityId == room, r.messageId == message, r.action == action,
              (1..<Int64.max).contains(revision), r.revision == revision+1 else {
            throw Failure(kind:.validation,message:"Review decision was not confirmed.")
        }
    }

    func nativeCommunityMentions(_ room: String, before: String) async throws -> NativeCommunityMentions {
        let address = try nativeCommunityPath(room)
        let value: NativeCommunityMentions = try await signedFreshRead(address + "/mentions?before=" + q(before))
        guard value.confirms(userId, room: room, cursor: before) else {
            throw Failure(kind: .validation, message: "Community mentions could not be confirmed.")
        }
        return value
    }

    func nativeCommunitySend(_ room: String, body: String, operation: UUID) async throws -> NativeCommunityMessage {
        let address = try nativeCommunityPath(room), key = operation.uuidString.lowercased()
        let bytes = try await postRaw(address + "/messages", body: ["body":body, "clientId":key], rejectsRedirects: true)
        let value = try decoder.decode(NativeCommunitySendReceipt.self, from: bytes)
        guard value.ownerId == userId, value.communityId == room, value.message.valid,
              value.message.senderId == userId, value.message.clientId == key, value.message.body == body else {
            throw Failure(kind: .validation, message: "The community send could not be confirmed.")
        }
        return value.message
    }

    struct NativeStoreOffer: Decodable, Sendable {
        let productId, tier: String
    }

    struct NativeStoreCatalog: Decodable, Sendable {
        let catalogVersion: Int
        let ownerId, provider, applicationId, accountBinding: String
        let environment: String?
        let available: Bool
        let offers: [NativeStoreOffer]
        let checkoutPolicyVersion: String?
        let otherPaidStore: String?
        var checkoutReady: Bool {
            available && checkoutPolicyVersion?.isEmpty == false && (otherPaidStore ?? "").isEmpty
        }
    }

    struct NativeStoreClaim: Decodable, Sendable {
        let claimVersion: Int
        let ownerId, provider, nonce, tier: String
        let environment: String?
        let eligible: Bool
    }

    func nativeAppleStoreCatalog(application: String, forRestore: Bool = false) async throws -> NativeStoreCatalog {
        let path = "/api/anuxeve/billing/catalog?provider=apple" + (forRestore ? "&purpose=restore" : "")
        let result: NativeStoreCatalog = try await signedFreshRead(path)
        let product = #"^[A-Za-z0-9][A-Za-z0-9._-]{0,199}$"#
        guard result.catalogVersion == 1, result.ownerId == userId, result.provider == "apple",
              ["production","review"].contains(result.environment ?? "production"),
              (result.otherPaidStore ?? "").isEmpty ||
                (result.otherPaidStore == "play" && (result.environment ?? "production") == "production" &&
                    (result.checkoutPolicyVersion ?? "").isEmpty),
              result.checkoutPolicyVersion.map({ $0.isEmpty || (result.available &&
                  $0.range(of: #"^[a-f0-9]{64}$"#, options: .regularExpression) != nil) }) ?? true,
              result.offers.count <= 16, Set(result.offers.map(\.productId)).count == result.offers.count,
              result.offers.allSatisfy({ ["pro", "elite"].contains($0.tier) &&
                  $0.productId.range(of: product, options: .regularExpression) != nil }),
              result.available ? (result.applicationId == application && !result.offers.isEmpty &&
                  UUID(uuidString: result.accountBinding) != nil) :
                  (result.applicationId.isEmpty && result.accountBinding.isEmpty && result.offers.isEmpty) else {
            throw Failure(kind: .validation, message: "The membership catalog did not match this account and app.")
        }
        return result
    }

    func claimNativeAppleSubscription(originalID: UInt64, nonce: UUID, storefront: String) async throws -> NativeStoreClaim {
        guard originalID > 0, authToken?.isEmpty == false, !userId.isEmpty,
              ["production","review"].contains(storefront) else {
            throw Failure(kind: .auth, message: "Sign in to restore this membership.")
        }
        let operation = nonce.uuidString.lowercased()
        let raw = try await postRaw("/api/anuxeve/billing/claim", body: [
            "provider": "apple", "reference": String(originalID), "nonce": operation, "environment": storefront,
        ], timeoutCap: 24, rejectsRedirects: true)
        let result = try decoder.decode(NativeStoreClaim.self, from: raw)
        guard result.claimVersion == 1, result.ownerId == userId, result.provider == "apple",
              result.nonce == operation, (result.environment ?? "production") == storefront,
              result.eligible ? ["pro", "elite"].contains(result.tier) : result.tier.isEmpty else {
            throw Failure(kind: .validation, message: "The membership result did not match this store claim.")
        }
        return result
    }

    public func anuxeveAnalytics(days:Int) async throws -> AnuxeveAnalyticsReceipt{
        let r:AnuxeveAnalyticsReceipt=try await get("/api/anuxeve/membership/analytics?days=\(days)", rejectsRedirects: true)
        guard r.ownerId==userId,r.days==days,[7,30].contains(days),["elite","legacy"].contains(r.tier),r.metrics.valid,PulseFormat.date(r.asOf) != nil else{throw Failure(kind:.validation,message:"Analytics not confirmed.")}
        return r
    }
    public func anuxeveUploadQuota() async throws -> AnuxeveUploadQuota{
        let q:AnuxeveUploadQuota=try await get("/api/anuxeve/membership/upload-quota", rejectsRedirects: true)
        guard q.ownerId==userId,q.usedBytes>=0,["basic","pro","elite","legacy"].contains(q.tier),PulseFormat.date(q.resetsAt) != nil,(q.tier=="basic" ? q.limitBytes==100000000 && q.remainingBytes==max(0,100000000-q.usedBytes) : q.limitBytes==nil && q.remainingBytes==nil) else{throw Failure(kind:.validation,message:"Upload allowance not confirmed.")}
        return q
    }
    /// End only the captured credential. No request is queued after local sign-out.
    func revokeCurrentSignIn() async throws {
        struct Receipt: Decodable { let ok: Bool; let logoutVersion: Int; let ownerId: String?; let state: String }
        guard authToken?.isEmpty == false, !userId.isEmpty else {
            throw Failure(kind:.auth,message:"No active sign-in.")
        }
        var request = URLRequest(url: url("/api/anuxeve/auth/session"), cachePolicy: .reloadIgnoringLocalCacheData,
                                 timeoutInterval: 2.4)
        request.httpMethod = "DELETE"
        request.setValue("no-cache, no-store", forHTTPHeaderField: "Cache-Control")
        let bytes = try await send(request, timeoutCap: 2.4, rejectsRedirects: true)
        try Task.checkCancellation()
        let proof = try decoder.decode(Receipt.self, from: bytes)
        guard proof.ok, proof.logoutVersion == 1,
              (proof.state == "revoked" && proof.ownerId == userId) ||
                (proof.state == "unavailable" && proof.ownerId == nil) else {
            throw Failure(kind:.validation,message:"Server sign-out did not match the original credential.")
        }
    }

    func anuxeveSignIns(cursor: String?) async throws -> AnuxeveSignIns {
        let invalid = Failure(kind: .validation, message: "Sign-ins did not match the signed request.")
        guard !userId.isEmpty, authToken?.isEmpty == false else { throw Failure(kind: .auth, message: "Sign in again.") }
        if let cursor, !AnuxeveSignIn.validSeal(cursor) { throw invalid }
        let path = "/api/anuxeve/auth/security/sessions" + (cursor.map { "?cursor=\(q($0))" } ?? "")
        var request = URLRequest(url: url(path), cachePolicy: .reloadIgnoringLocalCacheData)
        request.httpMethod = "GET"
        request.setValue("no-cache, no-store", forHTTPHeaderField: "Cache-Control")
        let data = try await send(request, rejectsRedirects: true)
        try Task.checkCancellation()
        let page = try decoder.decode(AnuxeveSignIns.self, from: data)
        guard page.confirmed(owner: userId, cursor: cursor) else { throw invalid }
        return page
    }

    private func anuxeveSignInDecision(_ reviewed: AnuxeveSignIn, action: String) async throws -> AnuxeveSignInDecision {
        let invalid = Failure(kind: .validation, message: "The selected sign-in decision was not confirmed.")
        guard !userId.isEmpty, authToken?.isEmpty == false, ["observe", "revoke"].contains(action),
              !reviewed.current, reviewed.valid, let review = reviewed.review else { throw invalid }
        let bytes = try await postRaw("/api/anuxeve/auth/security/sessions/\(action)",
            body: ["sessionId": reviewed.id, "review": review], rejectsRedirects: true)
        try Task.checkCancellation()
        let proof = try decoder.decode(AnuxeveSignInDecision.self, from: bytes)
        guard proof.confirmed(owner: userId, reviewed: reviewed, action: action) else { throw invalid }
        return proof
    }

    func revokeReviewedSignIn(_ reviewed: AnuxeveSignIn) async throws -> AnuxeveSignInDecision {
        do {
            return try await anuxeveSignInDecision(reviewed, action: "revoke")
        } catch {
            try Task.checkCancellation()
            if let failure = error as? Failure, failure.kind == .auth || failure.kind == .forbidden { throw error }
            if let observed = try? await anuxeveSignInDecision(reviewed, action: "observe"),
               ["revoked", "expired"].contains(observed.state) { return observed }
            try Task.checkCancellation()
            throw error
        }
    }

    var nativePasswordObservationKey: String? {
        guard !userId.isEmpty, let authToken, !authToken.isEmpty else { return nil }
        let scope = ["native-password-observation-v1", userId, baseURL.absoluteString, authToken]
            .map { "\($0.utf8.count):\($0)" }.joined()
        let digest = SHA256.hash(data: Data(scope.utf8)).map { String(format: "%02x", $0) }.joined()
        return "native-password-operation:v1|" + digest
    }

    private var deletionRequestPath: String { "/api/anuxeve/auth/account-deletion" }

    func anuxeveDeletionRequestState() async throws -> AnuxeveDeletionRequestReceipt {
        let receipt: AnuxeveDeletionRequestReceipt = try await signedFreshRead(deletionRequestPath)
        guard receipt.confirms(owner: userId) else {
            throw Failure(kind: .validation, message: "Deletion request status was not confirmed.")
        }
        return receipt
    }

    func anuxeveRequestDeletion(password: String, operation: String) async throws -> AnuxeveDeletionRequestReceipt {
        guard authToken?.isEmpty == false, !userId.isEmpty else {
            throw Failure(kind: .auth, message: "Sign in again.")
        }
        let body = ["currentPassword": password, "operationId": operation, "confirmation": "request-account-deletion-v1"]
        let raw = try await postRaw(deletionRequestPath, body: body, timeoutCap: 15, rejectsRedirects: true)
        let receipt = try decoder.decode(AnuxeveDeletionRequestReceipt.self, from: raw)
        guard receipt.confirms(owner: userId, submitted: operation) else {
            throw Failure(kind: .validation, message: "Deletion request was not confirmed.")
        }
        return receipt
    }

    func anuxevePasswordChangeState(operation: String? = nil) async throws -> AnuxevePasswordChangeReceipt {
        let query = operation.map { "?operationId=" + q($0) } ?? ""
        let receipt: AnuxevePasswordChangeReceipt = try await signedFreshRead("/api/anuxeve/auth/security/password" + query)
        guard receipt.confirms(owner: userId, operation: operation) else {
            throw Failure(kind: .validation, message: "Password change status was not confirmed.")
        }
        return receipt
    }

    func anuxeveChangePassword(current: String, next: String, operation: String) async throws -> AnuxevePasswordChangeReceipt {
        guard authToken?.isEmpty == false, !userId.isEmpty else { throw Failure(kind: .auth, message: "Sign in again.") }
        do {
            let body = ["currentPassword": current, "newPassword": next, "operationId": operation]
            let raw = try await postRaw("/api/anuxeve/auth/security/password", body: body, timeoutCap: 15, rejectsRedirects: true)
            let receipt = try decoder.decode(AnuxevePasswordChangeReceipt.self, from: raw)
            guard receipt.state == "changed", receipt.confirms(owner: userId, operation: operation) else {
                throw Failure(kind: .validation, message: "Password change was not confirmed.")
            }
            return receipt
        } catch {
            try Task.checkCancellation()
            let status = (error as? Failure)?.status ?? 0
            if ![400, 401, 403, 404, 429].contains(status),
               let observed = try? await anuxevePasswordChangeState(operation: operation), observed.state == "changed" {
                return observed
            }
            throw error
        }
    }

    public func anuxeveSecurity(revoke:Bool,review:String?=nil) async throws -> AnuxeveSecurityReceipt{
        let receipt:AnuxeveSecurityReceipt
        if revoke {
            guard let review, review.range(of:"^[0-9a-f]{64}$",options:.regularExpression) != nil else {
                throw Failure(kind:.validation,message:"Refresh the session review first.")
            }
            let raw = try await postRaw("/api/anuxeve/auth/security", body: ["action":"revoke-others","review":review], rejectsRedirects: true)
            receipt = try decoder.decode(AnuxeveSecurityReceipt.self, from: raw)
        } else { receipt = try await get("/api/anuxeve/auth/security", rejectsRedirects: true) }
        guard receipt.ownerId==userId,receipt.currentSession,receipt.otherSessions>=0,receipt.revoked>=0,
              (receipt.review.map { $0.range(of:"^[0-9a-f]{64}$",options:.regularExpression) != nil } ?? true),
              revoke ? (receipt.otherSessions==0 && receipt.reviewVersion==1 && receipt.revokedFromReview==review) :
                (receipt.revoked==0 && receipt.revokedFromReview==nil) else {
            throw Failure(kind:.validation,message:"Session state not confirmed.")
        }
        return receipt
    }
    public func anuxeveMembership(subject:String) async throws -> AnuxeveMembership? {
        do{
            let value:AnuxeveMembership=try await get("/api/anuxeve/membership/\(q(subject))", rejectsRedirects: true)
            guard value.confirmed(viewer:userId,subject:subject) else{throw Failure(kind:.validation,message:"Membership not confirmed.")}
            return value
        }catch let failure as Failure where failure.kind == .notFound{return nil}
    }
    public func anuxeveExpression(subject:String) async throws -> AnuxeveExpressionReceipt? {
        guard !userId.isEmpty, authToken?.isEmpty == false else {
            throw Failure(kind: .validation, message: "Profile style needs the original signed-in account.")
        }
        do {
            let r:AnuxeveExpressionReceipt=try await signedFreshRead("/api/anuxeve/profile-style/\(q(subject))?ownerId=\(q(userId))")
            guard r.confirmed(viewer:userId,subject:subject) else{throw Failure(kind:.validation,message:"Profile expression not confirmed.")}
            return r
        }catch let failure as Failure where failure.kind == .notFound{return nil}
    }
    public func anuxeveExpressionSave(_ style:AnuxeveProfileExpression,reviewedOperation:Bool=false,owns:()->Bool={true}) async throws -> AnuxeveExpressionReceipt{
        guard owns(),!userId.isEmpty, authToken?.isEmpty == false, (0..<Int.max).contains(style.revision) else {
            throw Failure(kind: .validation, message: "Review the signed-in profile style before saving.")
        }
        var body:[String:Any]=["mood":style.mood,"aura":style.aura,"bioStyle":style.bioStyle,"visibility":style.visibility,"revision":style.revision]
        let operation=reviewedOperation ? UUID().uuidString.lowercased() : nil
        if let operation{body["operationId"]=operation}
        if let layout=style.layout { body["layout"]=layout }
        if let motion=style.nameMotion{body["nameMotion"]=motion}
        if let motion=style.statusMotion{body["statusMotion"]=motion}
        if let expression=style.avatarExpression { body["avatarExpression"]=expression }
        if let font=style.bioFont { body["bioFont"]=font }
        if let gradient=style.bioGradient { body["bioGradient"]=gradient }
        if let animated=style.bioAnimated { body["bioAnimated"]=animated }
        do{
            let data=try await postRaw("/api/anuxeve/profile-style/\(q(userId))?ownerId=\(q(userId))",body:body,rejectsRedirects:true)
            let r=try decoder.decode(AnuxeveExpressionReceipt.self,from:data)
            guard owns(),r.confirmed(viewer:userId,subject:userId),r.confirmsSave(style,operation:operation)
            else{throw Failure(kind:.validation,message:"Profile expression wasn’t confirmed.")}
            return r
        }catch is CancellationError{throw CancellationError()}
        catch{
            guard let operation,owns() else{throw error}
            let receipt=try? await anuxeveExpression(subject:userId)
            if owns(),let receipt,receipt.confirmsSave(style,operation:operation){return receipt}
            throw error
        }
    }
    // Nearby Live is separately negotiated; never drop revision/lease binding or
    // silently substitute the ordinary directory. Only a coarse cell is sent.
    func nearbyLiveCapability(revision:Int64) async throws -> NearbyLiveCapability {
        try requireNearbyLiveTransport(owner:userId)
        guard revision >= 0 else { throw nearbyLiveUnconfirmed() }
        let value:NearbyLiveCapability = try await signedFreshRead("/api/anuxeve/discovery/nearby-live?revision=\(revision)")
        try Task.checkCancellation()
        guard value.version == 1,value.ownerId == userId,value.revision == revision,
              (0..<Int64.max).contains(value.generation),value.leaseSeconds == 90 else { throw nearbyLiveUnconfirmed() }
        return value
    }

    func startNearbyLive(_ attempt:NearbyLiveAttempt,cell:NearbyLiveCell) async throws -> NearbyLiveStart {
        try requireNearbyLiveTransport(owner:attempt.ownerId)
        let raw = try await postRaw("/api/anuxeve/discovery/nearby-live",body:[
            "action":"start","revision":attempt.revision,"generation":attempt.generation,
            "leaseId":attempt.id,"cell":cell.value],rejectsRedirects:true)
        try Task.checkCancellation()
        let value = try decoder.decode(NearbyLiveStart.self,from:raw)
        guard value.version == 1,value.ownerId == userId,value.revision == attempt.revision,
              value.generation == attempt.generation + 1,value.leaseId == attempt.id,
              (1...90_000).contains(value.validForMs) else { throw nearbyLiveUnconfirmed() }
        return value
    }

    func stopNearbyLive(_ attempt:NearbyLiveAttempt) async throws {
        try requireNearbyLiveTransport(owner:attempt.ownerId)
        let raw = try await postRaw("/api/anuxeve/discovery/nearby-live",body:[
            "action":"stop","revision":attempt.revision,"generation":attempt.generation,
            "leaseId":attempt.id],rejectsRedirects:true)
        let value = try decoder.decode(NearbyLiveStop.self,from:raw)
        guard value.version == 1,value.ownerId == userId,value.revision == attempt.revision,
              value.generation == attempt.generation,value.leaseId == attempt.id,value.stopped
              else { throw nearbyLiveUnconfirmed() }
    }

    func nearbyLivePage(_ attempt:NearbyLiveAttempt,generation:Int64) async throws -> NearbyLivePage {
        try requireNearbyLiveTransport(owner:attempt.ownerId)
        guard generation == attempt.generation + 1 else { throw nearbyLiveUnconfirmed() }
        let path = "/api/anuxeve/discovery/nearby-live?revision=\(attempt.revision)&generation=\(generation)&leaseId=\(q(attempt.id))"
        let value:NearbyLivePage = try await signedFreshRead(path)
        try Task.checkCancellation()
        let ids = value.people.map(\.id)
        guard value.version == 1,value.ownerId == userId,value.revision == attempt.revision,
              value.generation == generation,value.leaseId == attempt.id,
              (1...12_000).contains(value.displayForMs),(ids.isEmpty || (3...12).contains(ids.count)),Set(ids).count == ids.count,
              ids.allSatisfy({ !$0.isEmpty && $0.utf8.count <= 128 && $0 != userId })
              else { throw nearbyLiveUnconfirmed() }
        return value
    }

    private func requireNearbyLiveTransport(owner:String) throws {
        guard baseURL.scheme == "https",baseURL.host?.isEmpty == false,
              baseURL.user == nil,baseURL.password == nil,!owner.isEmpty,owner == userId,
              let authToken,!authToken.trimmingCharacters(in:.whitespacesAndNewlines).isEmpty else {
            throw Failure(kind:.notFound,message:"Approximate Nearby is not available.",status:404)
        }
    }

    private func nearbyLiveUnconfirmed()->Failure {
        Failure(kind:.validation,message:"Approximate Nearby could not be confirmed.")
    }

    public func anuxeveDiscoverySettings() async throws -> AnuxeveDiscoverySettings? {
        do{
            let result:AnuxeveDiscoverySettings=try await signedFreshRead("/api/anuxeve/discovery")
            guard result.confirmed(owner:userId) else{throw Failure(kind:.validation,message:"Discovery settings not confirmed.")}
            return result
        }catch let failure as Failure where failure.kind == .notFound{return nil}
    }
    public func anuxeveDiscoverySave(_ pref:AnuxeveDiscoveryPreference,reviewedOperation:Bool=false,owns:()->Bool={true}) async throws -> AnuxeveDiscoverySettings{
        guard owns(),(0..<Int.max).contains(pref.revision) else {
            throw Failure(kind: .validation, message: "Review discovery settings before saving.")
        }
        let operation=reviewedOperation ? UUID().uuidString.lowercased() : nil
        var body: [String: Any] = ["visibility":pref.visibility,"region":pref.region ?? "","revision":pref.revision]
        if let operation{body["operationId"]=operation}
        if let region=pref.worldwideRegion { body["worldwideRegion"]=region }
        do{
            let data=try await postRaw("/api/anuxeve/discovery",body:body,rejectsRedirects:true)
            let result=try decoder.decode(AnuxeveDiscoverySettings.self,from:data)
            guard owns(),result.confirmed(owner:userId),result.confirmsSave(pref,operation:operation,isReadback:false)
            else{throw Failure(kind:.validation,message:"Discovery privacy wasn’t confirmed.")}
            return result
        }catch is CancellationError{throw CancellationError()}
        catch{
            guard let operation,owns() else{throw error}
            let receipt=try? await anuxeveDiscoverySettings()
            if owns(),let receipt,receipt.confirmsSave(pref,operation:operation,isReadback:true){return receipt}
            throw error
        }
    }
    func nativeActivity(subject:String) async throws -> NativeActivityPresence {
        let receipt:NativeActivityPresence=try await get("/api/anuxeve/activity/\(q(subject))")
        guard receipt.confirmed(owner:userId,subject:subject) else{throw CocoaError(.coderInvalidValue)}
        return receipt
    }
    func setNativeActivitySharing(_ sharing:Bool,revision:Int,operation:String) async throws -> NativeActivityPresence {
        let raw=try await patchRaw("/api/anuxeve/activity/\(q(userId))",body:[
            "sharing":sharing,"revision":revision,"operationId":operation])
        let receipt=try decoder.decode(NativeActivityPresence.self,from:raw)
        guard receipt.confirmed(owner:userId,subject:userId),receipt.sharing==sharing,
              receipt.revision==revision+1,receipt.operationId==operation else{throw CocoaError(.coderInvalidValue)}
        return receipt
    }
    func setNativeManualActivity(_ kind:String,revision:Int,operation:String) async throws -> NativeActivityPresence {
        let raw=try await patchRaw("/api/anuxeve/activity/\(q(userId))",body:[
            "manualActivity":kind,"revision":revision,"operationId":operation])
        let receipt=try decoder.decode(NativeActivityPresence.self,from:raw)
        guard receipt.confirmed(owner:userId,subject:userId),receipt.sharing==true,receipt.eligible==true,
              receipt.revision==revision+1,receipt.operationId==operation,receipt.manualActivityVersion==1,
              receipt.manualActivity==(kind=="none" ? nil : kind) else { throw CocoaError(.coderInvalidValue) }
        return receipt
    }
    func discoveryBoost() async throws -> DiscoveryBoostReceipt? {
        do {
            let status:DiscoveryBoostReceipt=try await signedFreshRead("/api/anuxeve/discovery/boost")
            guard status.confirmed(owner:userId) else{throw CocoaError(.coderInvalidValue)}
            return status
        } catch let error as Failure where error.status == 404 { return nil }
    }
    func setDiscoveryBoost(active:Bool,revision:Int,discoveryRevision:Int?,clientId:String,
                           mayDispatch: @escaping @MainActor @Sendable () -> Bool) async throws -> DiscoveryBoostReceipt {
        var body:[String:Any]=["userId":userId,"active":active,"expectedRevision":revision,"clientId":clientId]
        if let discoveryRevision { body["expectedDiscoveryRevision"]=discoveryRevision }
        let raw=try await patchRaw("/api/anuxeve/discovery/boost",body:body,rejectsRedirects:true,mayDispatch:mayDispatch)
        let receipt=try decoder.decode(DiscoveryBoostReceipt.self,from:raw)
        guard receipt.confirmed(owner:userId,operation:clientId),receipt.revision>revision,
              discoveryRevision == nil || receipt.discoveryRevision == discoveryRevision,
              active || !receipt.active else{throw CocoaError(.coderInvalidValue)}
        return receipt
    }
    public func anuxeveDiscover(scope:String,query:String,after:String,inRegion:String?=nil,proofRevision:Int?=nil) async throws -> AnuxeveDiscoveryPage{
        let region = inRegion.map { "&inRegion=" + q($0) } ?? ""
        let revision = proofRevision.map { "&expectedDiscoveryRevision=\($0)&cursorVersion=2" } ?? ""
        let trimmed = query.trimmingCharacters(in: .whitespacesAndNewlines)
        let exact = trimmed.hasPrefix("@")
        let ranked = proofRevision != nil && scope == "global" && !trimmed.isEmpty && !exact
        let preference = ranked ? "&rankPaid=1" : (exact ? "&handleMatch=exact-v1" : "")
        let started = ContinuousClock().now
        var page: AnuxeveDiscoveryPage = try await signedFreshRead("/api/anuxeve/discovery?scope=\(q(scope))&q=\(q(query))&after=\(q(after))\(region)\(revision)\(preference)")
        if let proof=page.proof {
            guard proof.version==1,proof.query.utf8.elementsEqual(query.utf8),proof.after.utf8.elementsEqual(after.utf8),
                  proof.revision>=0,proofRevision==nil || proof.revision==proofRevision
            else {throw Failure(kind:.validation,message:"Discovery search did not match the requested page.")}
        }else if proofRevision != nil {
            throw Failure(kind:.validation,message:"Discovery search was not confirmed.")
        }
        if exact {
            let handle = String(trimmed.dropFirst()).lowercased()
            guard page.proof?.handleMatch == "exact-v1", after.isEmpty, page.nextCursor == nil,
                  page.people.count <= 1, (page.spotlights ?? []).isEmpty,
                  page.people.allSatisfy({ $0.username == handle })
            else { throw Failure(kind:.validation,message:"Exact username search wasn’t confirmed.") }
        }
        let ids=page.people.map(\.id)
        let next = page.nextCursor
        func opaque(_ value: String) -> Bool {
            value.range(of: #"^d2[.][A-Za-z0-9_-]{8,390}[.][a-f0-9]{64}$"#, options: .regularExpression) != nil
        }
        let continuation: Bool
        switch page.proof?.cursorVersion ?? 1 {
        case 1:
            continuation = !after.hasPrefix("d2.") && ids.allSatisfy { $0 > after } &&
                (next == nil || (ids.count == 30 && next == ids.last))
        case 2:
            continuation = (after.isEmpty || opaque(after)) &&
                (next.map { ids.count == 30 && $0 != after && opaque($0) } ?? true)
        default: continuation = false
        }
        let validOrder: Bool
        if let ranks = page.proof?.relevanceRanks {
            validOrder = ranked && page.proof?.cursorVersion == 2 && ranks.count == ids.count &&
                ranks.allSatisfy { (0...3).contains($0) } &&
                ids.indices.dropFirst().allSatisfy { i in
                    ranks[i - 1] < ranks[i] || (ranks[i - 1] == ranks[i] && ids[i - 1] < ids[i])
                }
        } else { validOrder = ids == ids.sorted() }
        let featured=(page.spotlights ?? []).map(\.id)
        guard featured.count<=6,Set(featured).count==featured.count,
              featured.allSatisfy({!$0.isEmpty && $0 != userId}),
              featured.isEmpty || (scope=="global" && after.isEmpty && query.trimmingCharacters(in:.whitespacesAndNewlines).isEmpty && inRegion==nil),
              page.ownerId==userId,page.scope==scope,page.regionQuery==inRegion,ids.count<=30,Set(ids).count==ids.count,validOrder,ids.allSatisfy({!$0.isEmpty && $0 != userId}),continuation else{throw Failure(kind:.validation,message:"Discovery page not confirmed.")}
        let pageMs = page.proof?.displayForMs ?? 20_000
        guard (1...20_000).contains(pageMs) else {
            throw Failure(kind: .validation, message: "Discovery lifetime could not be confirmed.")
        }
        page.pageDeadline = started.advanced(by: .milliseconds(pageMs))
        if let durations = page.spotlightDisplayForMs {
            guard Set(durations.keys) == Set(featured), durations.values.allSatisfy({ (1...20_000).contains($0) }) else {
                throw Failure(kind: .validation, message: "Spotlight lifetime could not be confirmed.")
            }
            page.spotlightDeadlines = durations.mapValues { started.advanced(by: .milliseconds(min($0, pageMs))) }
        }
        return page
    }

    private func confirmedSafety(_ data: Data, peer: String, desired: Bool? = nil) throws -> WireSafetyState {
        struct Receipt: Decodable {
            let ok: Bool; let safetyReceiptVersion: Int; let ownerId: String; let peerId: String
            let safetyNumber: String; let verified: Bool; let verifiedAt: String?
        }
        let receipt = try decoder.decode(Receipt.self, from: data)
        let raw = try JSONSerialization.jsonObject(with: data) as? [String: Any]
        guard receipt.ok, receipt.safetyReceiptVersion == 1, receipt.ownerId == userId, receipt.peerId == peer,
              desired == nil || desired == receipt.verified,
              PulseSafetyNumber.groups(receipt.safetyNumber).count == PulseSafetyNumber.groupCount,
              receipt.verified ? PulseFormat.date(receipt.verifiedAt) != nil : raw?["verifiedAt"] is NSNull else {
            throw Failure(kind: .server, message: "Account comparison state was not confirmed.")
        }
        return WireSafetyState(peerId: receipt.peerId, safetyNumber: receipt.safetyNumber,
            verified: receipt.verified, verifiedAt: receipt.verifiedAt)
    }

    public func safetyState(peerId: String) async throws -> WireSafetyState {
        guard authToken?.isEmpty == false else { throw Failure(kind: .auth, message: "Sign in again.") }
        var request = URLRequest(url: url("/api/users/\(q(peerId))/safety?userId=\(q(userId))"),
                                 cachePolicy: .reloadIgnoringLocalCacheData)
        request.setValue("no-cache, no-store", forHTTPHeaderField: "Cache-Control")
        return try confirmedSafety(try await send(request, rejectsRedirects: true), peer: peerId)
    }

    public func verifySafety(peerId: String) async throws -> WireSafetyVerdict {
        guard authToken?.isEmpty == false else { throw Failure(kind: .auth, message: "Sign in again.") }
        let data = try await postRaw("/api/users/\(q(peerId))/safety", body: ["userId": userId], rejectsRedirects: true)
        let state = try confirmedSafety(data, peer: peerId, desired: true)
        return WireSafetyVerdict(verified: state.verified, verifiedAt: state.verifiedAt)
    }

    public func resetSafety(peerId: String) async throws {
        guard authToken?.isEmpty == false else { throw Failure(kind: .auth, message: "Sign in again.") }
        let data = try await deleteRaw("/api/users/\(q(peerId))/safety?userId=\(q(userId))",
                                       body: ["userId": userId], rejectsRedirects: true)
        _ = try confirmedSafety(data, peer: peerId, desired: false)
    }

    /// Exact pair state. A legacy Bool alone cannot authorize a reviewed unblock.
    func blockSnapshot(target: String) async throws -> (blocked: Bool, blockedAt: String?) {
        let path = "/api/users/\(q(target))/block?userId=\(q(userId))"
        guard authToken?.isEmpty == false else { throw Failure(kind: .auth, message: "Sign in again.") }
        var request = URLRequest(url: url(path), cachePolicy: .reloadIgnoringLocalCacheData)
        request.setValue("no-cache, no-store", forHTTPHeaderField: "Cache-Control")
        let data = try await send(request, rejectsRedirects: true)
        let blocked = try confirmedBlock(data, target: target)
        let receipt = try decoder.decode(BlockReceipt.self, from: data)
        let timestamp = receipt.blockedAt.flatMap { value in PulseFormat.date(value) == nil ? nil : value }
        return (blocked, blocked ? timestamp : nil)
    }

    public func blockState(target: String) async throws -> Bool {
        try await blockSnapshot(target: target).blocked
    }

    struct BlockedPage: Decodable, Sendable {
        let blockListVersion: Int
        let userId: String
        let blocks: [WireBlockedAccount]
        let nextCursor: String?
        let hasMore: Bool
        let pageCursor: String?
    }

    func blockedPage(after cursor: String?) async throws -> BlockedPage {
        let path = "/api/users/\(q(userId))/blocks?userId=\(q(userId))&limit=50" +
            (cursor.map { "&cursor=" + q($0) } ?? "")
        let page: BlockedPage = try await get(path, rejectsRedirects: true)
        let tail = page.blocks.last.flatMap { row in row.blockedAt.map { $0 + "|" + row.id } }
        guard page.blockListVersion == 1, page.userId == userId, page.blocks.count <= 50,
              page.pageCursor == (cursor ?? "") || (cursor == nil && page.pageCursor == nil),
              Set(page.blocks.map(\.id)).count == page.blocks.count,
              page.blocks.allSatisfy({ !$0.id.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty && $0.id != userId && PulseFormat.date($0.blockedAt) != nil }),
              page.hasMore == (page.nextCursor != nil),
              page.nextCursor.map({ $0 == tail && $0 != cursor && page.blocks.count == 50 }) ?? true else {
            throw Failure(kind: .server, message: "This blocked accounts page was not confirmed.")
        }
        return page
    }

    public func blockedAccounts() async throws -> [WireBlockedAccount] {
        try await blockedPage(after: nil).blocks
    }

    func confirmAccountReport(target: String, clientId: String, reason: String) async throws -> Bool {
        struct Receipt: Decodable {
            let observationVersion: Int
            let reporterId: String, reportedId: String, clientId: String, state: String
            let reportId: String?, reason: String?, reportedAt: String?, evidenceRev: Int?
        }
        let r: Receipt = try await signedFreshRead("/api/users/\(q(target))/report-receipt?userId=\(q(userId))&clientId=\(q(clientId))")
        guard r.observationVersion == 1, r.reporterId == userId,
              r.reportedId == target, r.clientId == clientId else {
            throw Failure(kind: .validation, message: "Report status wasn’t confirmed.")
        }
        if r.state == "unconfirmed", r.reportId == nil, r.reason == nil, r.reportedAt == nil, r.evidenceRev == nil { return false }
        guard r.state == "accepted", r.reportId?.isEmpty == false, r.reason == reason,
              (r.evidenceRev ?? 0) >= 1, let at = r.reportedAt, PulseFormat.date(at) != nil else {
            throw Failure(kind: .validation, message: "Report status wasn’t confirmed.")
        }
        return true
    }

    /// GET /api/users/{id}/report?userId={viewer} - MY prior submissions
    /// about this account (private "already reported" hint).
    public func reportHistory(reportedId: String) async throws -> [WireReportReasonRow] {
        struct Page: Decodable { let reportHistoryVersion: Int; let reporterId: String; let reportedId: String; let reasons: [WireReportReasonRow] }
        let page: Page = try await signedFreshRead("/api/users/\(q(reportedId))/report?userId=\(q(userId))")
        let allowed: Set<String> = ["spam", "harassment", "impersonation", "inappropriate", "scam", "other"]
        guard page.reportHistoryVersion == 1, page.reporterId == userId, page.reportedId == reportedId,
              Set(page.reasons.compactMap(\.reason)).count == page.reasons.count,
              page.reasons.allSatisfy({ allowed.contains($0.reason ?? "") && PulseFormat.date($0.at) != nil }) else {
            throw Failure(kind: .server, message: "Report history was not confirmed for this account.")
        }
        return page.reasons
    }

    /// PATCH /api/users/{id} { name?, about?, color?, statusEmoji?,
    /// statusText?, username?, avatar? } → { user }. Explicit keys only -
    /// the server validates limits (name 1-32, about 1-140, statusEmoji ≤8,
    /// statusText ≤48, username 3-20 [a-z0-9_], avatar "/api/uploads/<file>").
    public func updateProfile(userId: String, body: [String: Any]) async throws -> WireUser {
        try await updateProfileDurable(userId: userId, body: body).user
    }

    /// Section 13 item 9 - the durable profile patch. The intent is journaled
    /// (kind "profile-patch") BEFORE the wire and confirmed ONLY on a 2xx
    /// receipt; a lost ACK replays the SAME clientId (launch flush) so the
    /// server's stored operation converges. A permanent 4xx (400s, 409
    /// profile_operation_mismatch / username_taken) drops the intent with the
    /// honest surfaced error - never retried forever. 401/429 and transport
    /// failures keep the intent pending.
    public func updateProfileDurable(userId target: String, body: [String: Any],
                                     reviewed: [String: String]? = nil,
                                     current: @escaping @MainActor () -> Bool = { true }) async throws -> WireProfileReceipt {
        guard target == userId, authToken?.isEmpty == false, await current() else { throw CancellationError() }
        let basis = try await confirmedProfile(target)
        guard await current(), !Task.isCancelled else { throw CancellationError() }
        let revision = basis.hasSignedScope ? basis.revision : nil
        var payload: [String: String] = [:]
        for key in Self.profilePatchFields { if let value = body[key] as? String { payload[key] = value } }
        if let reviewed {
            guard revision != nil, !payload.isEmpty, Set(payload.keys) == Set(reviewed.keys) else {
                throw Failure(kind: .validation, message: "The current profile could not be reviewed.")
            }
            let currentFields = basis.user.profileEditFields
            guard reviewed.allSatisfy({ currentFields[$0.key] == $0.value }) else {
                throw Failure(kind: .validation, message: "The profile fields you edited changed elsewhere. Review the current values before saving.",
                              code: "profile_review_changed", status: 409)
            }
        }
        let gateway = PulseWalletOperations.gatewayKey(baseURL)
        guard let intent = await PulseSection8Journal.shared.enqueueReviewedProfile(owner: userId,
            gateway: gateway, revision: revision, fields: payload) else {
            throw Failure(kind: .server, message: "This profile change could not be saved for a safe retry.")
        }
        guard await current(), !Task.isCancelled else { throw CancellationError() }
        do {
            let fields = await PulseSection8Journal.shared.profilePatchBody(intent)
            let receipt = try await updateProfileCore(userId: target, body: fields, clientId: intent.clientId, expected: revision)
            guard await current(), !Task.isCancelled else { throw CancellationError() }
            await PulseSection8Journal.shared.confirm(owner: userId, clientId: intent.clientId)
            if let present = receipt.currentRevision, present != receipt.revision {
                throw Failure(kind: .validation, message: "Your profile has newer changes. Review the current values before editing.",
                              code: "profile_review_changed", status: 409)
            }
            return receipt
        } catch let failure as Failure {
            guard await current(), !Task.isCancelled else { throw CancellationError() }
            if let status = failure.status, [400, 409].contains(status) {
                await PulseSection8Journal.shared.confirm(owner: userId, clientId: intent.clientId)
            }
            throw failure
        }
    }

    static let profilePatchFields = ["name", "about", "color", "avatar", "coverImage", "statusEmoji", "statusText", "username"]

    /// Exact operation acknowledgements are validated here, but only the
    /// owning current session can retire an on-device journal entry.
    func updateProfileCore(userId target: String, body: [String: Any], clientId: String?, expected: Int64? = nil) async throws -> WireProfileReceipt {
        guard target == userId, authToken?.isEmpty == false else { throw Failure(kind: .auth, message: "Sign in again.") }
        var body = body
        if let clientId { body["clientId"] = clientId }
        let path = "/api/users/\(q(target))" + (expected.map { "?profileRevision=\($0)" } ?? "")
        let data = try await patchRaw(path, body: body, rejectsRedirects: true)
        struct Scope: Decodable {
            let version: Int
            let viewerId, clientId: String
            let expectedRevision, currentRevision: Int64
        }
        struct Envelope: Decodable {
            let user: WireUser?
            let revision: Int64?
            let replayed: Bool?
            let profileWriteScope: Scope?
        }
        let mutation = try decoder.decode(Envelope.self, from: data)
        let failure = Failure(kind: .server, message: "The profile change was not confirmed for this account.")
        guard let user = mutation.user, user.id == target else { throw failure }
        if let expected {
            guard expected < Int64.max, let scope = mutation.profileWriteScope, let revision = mutation.revision,
                  let replayed = mutation.replayed, scope.version == 1, scope.viewerId == target, scope.clientId == clientId,
                  scope.expectedRevision == expected, revision == expected + 1,
                  scope.currentRevision >= revision, replayed || scope.currentRevision == revision else { throw failure }
        }
        return WireProfileReceipt(user: user, revision: mutation.revision, replayed: mutation.replayed,
                                  currentRevision: mutation.profileWriteScope?.currentRevision)
    }

    func validateFeedPage(version: Int?, more: Bool?, next: String?, cursor: String?) throws {
        guard version == 1, let more, more == (next != nil),
              next == nil || (!next!.isEmpty && next!.count <= 2048 && next != cursor) else {
            throw Failure(kind: .validation, message: "Feed pagination was not confirmed. Update the gateway or restart from the newest page.")
        }
    }

    private func readMentions(limit: Int, cursor: String?) async throws -> WireMentionEntriesPage {
        guard authToken?.isEmpty == false, (1...100).contains(limit) else {
            throw Failure(kind: .validation, message: "Sign in to open Mentions.")
        }
        let path = "/api/mentions?userId=\(q(userId))&limit=\(limit)" + (cursor.map { "&cursor=\(q($0))" } ?? "")
        let request = URLRequest(url: url(path), cachePolicy: .reloadIgnoringLocalCacheData, timeoutInterval: 12)
        let data = try await send(request, rejectsRedirects: true)
        let page = try decoder.decode(WireMentionEntriesPage.self, from: data)
        guard (page.nativeMentions != true || page.userId == userId),
              (page.userId == nil || page.userId == userId) else {
            throw Failure(kind: .validation, message: "Mention feed was not confirmed for this account.")
        }
        try validateFeedPage(version: page.feedPageVersion, more: page.hasMore, next: page.nextCursor, cursor: cursor)
        guard let rows = page.items, rows.count <= limit, Set(rows.map(\.id)).count == rows.count,
              rows.allSatisfy({ !$0.id.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty &&
                  !($0.conversationId ?? "").trimmingCharacters(in: .whitespacesAndNewlines).isEmpty }) else {
            throw Failure(kind: .validation, message: "Invalid mention page identities.")
        }
        try Task.checkCancellation()
        return page
    }

    public func mentionPage(cursor: String? = nil) async throws -> WireMentionEntriesPage {
        try await readMentions(limit: 50, cursor: cursor)
    }

    func verifyMention(conversationID: String, messageID: String) async throws -> Bool {
        struct Proof: Decodable {
            let feedPageVersion: Int
            let nativeMentions: Bool
            let userId: String
            let conversationId: String
            let messageId: String
            let available: Bool
        }
        guard authToken?.isEmpty == false else { throw CocoaError(.coderInvalidValue) }
        let path = "/api/mentions/\(q(messageID))?userId=\(q(userId))&roomId=\(q(conversationID))"
        let request = URLRequest(url: url(path), cachePolicy: .reloadIgnoringLocalCacheData, timeoutInterval: 12)
        let data = try await send(request, rejectsRedirects: true)
        let proof = try decoder.decode(Proof.self, from: data)
        guard proof.feedPageVersion == 1, proof.nativeMentions, proof.userId == userId,
              proof.conversationId == conversationID, proof.messageId == messageID else {
            throw Failure(kind: .validation, message: "Mention availability was not confirmed.")
        }
        try Task.checkCancellation()
        return proof.available
    }

    /// Full feed: transport failures are not an authoritative empty result.
    public func mentions(limit: Int = 50) async throws -> [WireMentionEntry] {
        let page = try await readMentions(limit: limit, cursor: nil)
        return (page.items ?? []).filter { $0.isVisible() }
    }

    /// GET /api/channels?userId=[&mine=1] - the broadcast directory
    /// (memberCount desc, createdAt desc; viewer-aware isSubscribed/unread).
    public func channelsPage(mineOnly: Bool = false, cursor: String? = nil) async throws -> WireChannelsPage {
        guard authToken?.isEmpty == false else { throw CocoaError(.coderInvalidValue) }
        var path = "/api/channels?userId=\(q(userId))"
        if mineOnly { path += "&mine=1" }
        if let cursor { path += "&cursor=\(q(cursor))" }
        let request = URLRequest(url: url(path), cachePolicy: .reloadIgnoringLocalCacheData, timeoutInterval: 12)
        let data = try await send(request, rejectsRedirects: true)
        let page = try decoder.decode(WireChannelsPage.self, from: data)
        if let version = page.channelVersion {
            guard version == 1, page.userId == userId, page.mineOnly == mineOnly, page.channels.count <= 40,
                  page.channels.allSatisfy({ row in
                    row.id.hasPrefix("g_") && row.conversationId == row.id && (row.revision ?? -1) >= 0 &&
                    (row.memberCount ?? 0) > 0 && (!mineOnly || row.isSubscribed == true) &&
                    (row.isSubscribed == true || (row.unread != true && row.photo == nil && row.preview == nil))
                  }) else { throw CocoaError(.coderInvalidValue) }
            try validateFeedPage(version: version, more: page.hasMore, next: page.nextCursor, cursor: cursor)
        } else if cursor != nil { throw CocoaError(.coderInvalidValue) }
        guard page.channels.allSatisfy({ !$0.id.isEmpty }), Set(page.channels.map(\.id)).count == page.channels.count else {
            throw CocoaError(.coderInvalidValue)
        }
        try Task.checkCancellation()
        return page
    }

    public func channels(mineOnly: Bool = false) async throws -> [WireChannelSummary] {
        try await channelsPage(mineOnly: mineOnly).channels
    }

    /// POST /api/channels { userId, name(2-40), description?(≤200), photo? }
    /// → 201 { channel } - creator lands as admin with an empty history.
    private func channelCreationIntent(name: String, description: String, photoPath: String?) -> [String] {
        [PulseWalletOperations.gatewayKey(baseURL), userId, "conversation-channel",
         name.trimmingCharacters(in: .whitespacesAndNewlines), description.trimmingCharacters(in: .whitespacesAndNewlines),
         (photoPath ?? "").trimmingCharacters(in: .whitespacesAndNewlines)]
    }

    public func createChannel(name: String, description: String, photoPath: String?) async throws -> WireChannelSummary {
        guard authToken?.isEmpty == false else { throw CocoaError(.coderInvalidValue) }
        let intent = channelCreationIntent(name: name, description: description, photoPath: photoPath)
        let id = try await creationOperations.begin(intent)
        var body: [String: Any] = ["userId": userId, "name": name, "description": description, "clientId": id]
        if let photoPath, !photoPath.isEmpty { body["photo"] = photoPath }
        let data = try await postRoomCreation("/api/channels/create-v2", body: body, intent: intent, id: id, rejectsRedirects: true)
        let ack = try decoder.decode(ConversationCreationAck.self, from: data)
        let created = try decoder.decode(WireChannelCreated.self, from: data)
        guard ack.clientId == id, var channel = created.channel, let room = created.conversation,
              !room.id.isEmpty, channel.id == room.id, channel.conversationId == room.id,
              room.isGroup, room.isSelf != true, room.broadcastMode == true,
              room.members.contains(where: { $0.id == userId }), channel.isSubscribed == true,
              (channel.memberCount ?? 0) > 0 else {
            throw Failure(kind: .validation, message: "Channel creation receipt wasn't confirmed. Retry the same details.")
        }
        if let version = created.channelVersion {
            guard version == 1, created.userId == userId, (channel.revision ?? -1) >= 0 else {
                throw CocoaError(.coderInvalidValue)
            }
            if !ack.replayed {
                guard channel.name == name.trimmingCharacters(in: .whitespacesAndNewlines),
                      (channel.description ?? "") == description.trimmingCharacters(in: .whitespacesAndNewlines),
                      (channel.photo ?? "") == (photoPath ?? "").trimmingCharacters(in: .whitespacesAndNewlines) else {
                    throw CocoaError(.coderInvalidValue)
                }
            }
        }
        channel.creationClientId = id; channel.creationConversation = room
        try Task.checkCancellation()
        return channel
    }

    public func acknowledgeChannelCreation(name: String, description: String, photoPath: String?, receipt: WireChannelSummary) async throws {
        guard let id = receipt.creationClientId else { return }
        try await creationOperations.finish(channelCreationIntent(name: name, description: description, photoPath: photoPath), id: id)
    }

    /// POST /api/channels/{id}/subscribe { userId } → { already, memberCount }.
    public func subscribeChannel(_ id: String, expectedRevision: Int? = nil) async throws -> WireSubscribeResult {
        var body: [String: Any] = ["userId": userId]
        if let expectedRevision { body["expectedRevision"] = expectedRevision }
        let data = try await postRaw("/api/channels/\(q(id))/subscribe", body: body, rejectsRedirects: true)
        try validateChannelMembership(data, id: id, subscribed: true, expected: expectedRevision)
        let result = try decoder.decode(WireSubscribeResult.self, from: data)
        guard result.already != nil, let count = result.memberCount, count > 0 else {
            throw Failure(kind: .server, message: "Channel membership couldn't be confirmed. Refresh before retrying.")
        }
        return result
    }

    public func unsubscribeChannel(_ id: String, expectedRevision: Int? = nil) async throws -> WireUnsubscribeResult {
        var body: [String: Any] = ["userId": userId]
        if let expectedRevision { body["expectedRevision"] = expectedRevision }
        let data = try await deleteRaw("/api/channels/\(q(id))/subscribe", body: body, rejectsRedirects: true)
        try validateChannelMembership(data, id: id, subscribed: false, expected: expectedRevision)
        let result = try decoder.decode(WireUnsubscribeResult.self, from: data)
        guard result.ok == true, let count = result.memberCount, count >= 0 else {
            throw Failure(kind: .server, message: "Leaving the channel couldn't be confirmed. Refresh before retrying.")
        }
        return result
    }

    private func validateChannelMembership(_ data: Data, id: String, subscribed: Bool, expected: Int?) throws {
        struct Proof: Decodable {
            let channelVersion: Int?
            let userId: String?
            let channelId: String?
            let isSubscribed: Bool?
            let previousRevision: Int?
            let revision: Int?
        }
        let proof = try decoder.decode(Proof.self, from: data)
        if proof.channelVersion == nil && expected == nil { return }
        guard proof.channelVersion == 1, proof.userId == userId, proof.channelId == id,
              proof.isSubscribed == subscribed, let before = proof.previousRevision, let after = proof.revision,
              before >= 0, after >= before, after - before <= 1,
              expected.map({ $0 == before || ($0 >= 0 && before > $0 && before - $0 == 1 && before == after) }) ?? true else {
            throw CocoaError(.coderInvalidValue)
        }
        try Task.checkCancellation()
    }

    private func checkedInviteCode(_ code: String) throws -> String {
        let normalized = code.trimmingCharacters(in: .whitespacesAndNewlines).uppercased()
        guard normalized.range(of: #"^[A-Z0-9]{4,16}$"#, options: .regularExpression) != nil else {
            throw Failure(kind: .notFound, message: "This invite link is not valid.")
        }
        return normalized
    }

    /// Signed preview; the group is not accepted from another account or a redirect.
    public func invitePreview(code: String) async throws -> WireInvitePreview {
        let selected = try checkedInviteCode(code)
        guard authToken?.isEmpty == false, !userId.isEmpty else { throw Failure(kind: .auth, message: "Sign in to open the link.") }
        let request = URLRequest(url: url("/api/invite/\(selected)?userId=\(q(userId))"), cachePolicy: .reloadIgnoringLocalCacheData)
        let data = try await send(request, rejectsRedirects: true)
        let preview = try decoder.decode(WireInvitePage.self, from: data).invite
        if preview.conversationId?.hasPrefix("g_") == true {
            guard preview.inviteVersion == 1, preview.ownerId == userId, preview.code == selected, preview.isGroup == true,
                  let count = preview.memberCount, (1...250).contains(count), PulseFormat.date(preview.expiresAt ?? "") != nil else {
                throw Failure(kind: .server, message: "The invite did not match this account.")
            }
        }
        return preview
    }

    /// Idempotent for an active member; joining never substitutes another group.
    public func joinInvite(code: String, expectedRoom: String? = nil) async throws -> WireInviteJoinResult {
        let selected = try checkedInviteCode(code)
        guard authToken?.isEmpty == false, !userId.isEmpty, let expectedRoom, !expectedRoom.isEmpty else {
            throw Failure(kind: .validation, message: "Review the group before joining.")
        }
        var payload = ["userId": userId]
        if expectedRoom.hasPrefix("g_") { payload["expectedRoomId"] = expectedRoom }
        let data = try await postRaw("/api/invite/\(selected)/join", body: payload, rejectsRedirects: true)
        let receipt = try decoder.decode(WireInviteJoinResult.self, from: data)
        guard receipt.conversationId == expectedRoom,
              !expectedRoom.hasPrefix("g_") || (receipt.inviteVersion == 1 && receipt.ownerId == userId &&
                receipt.code == selected && receipt.alreadyMember != nil) else {
            throw Failure(kind: .server, message: "The membership receipt did not match the group you reviewed.")
        }
        return receipt
    }

    private struct FolderReceipt: Decodable {
        let folderVersion: Int
        let userId: String
        let folder: WireFolder?
        let folders: [WireFolder]?
        let folderId: String?
        let deleted: Bool?
        let ok: Bool?
        /// Section 8 items 8/9: replay flag + rail/folder revisions.
        let replayed: Bool?
        let rev: Int?
        let nativeFolders: Bool?
        let clientId: String?
        let previousRevision: Int?
        let previousListRevision: Int?
    }
    private func nativeFolder(_ id: String) -> Bool {
        id.range(of: #"^fd_[0-9a-f]{32}$"#, options: .regularExpression) != nil
    }
    private func folderReceipt(_ data: Data) throws -> FolderReceipt {
        let value = try decoder.decode(FolderReceipt.self, from: data)
        guard value.folderVersion == 1, value.userId == userId, !userId.isEmpty else {
            throw Failure(kind: .server, message: "Folder ownership was not confirmed.")
        }
        return value
    }
    private func validateFolder(_ folder: WireFolder) throws {
        guard !folder.id.isEmpty, !folder.name.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty,
              let icon = folder.emoji, !icon.isEmpty, let position = folder.position, position >= 0,
              let ids = folder.conversationIds, ids.allSatisfy({ !$0.isEmpty }), Set(ids).count == ids.count,
              !nativeFolder(folder.id) || (folder.rev ?? 0)>0 && ids.count <= 200 else {
            throw Failure(kind: .server, message: "Invalid folder snapshot.")
        }
    }
    private func confirmedFolder(_ data: Data, id: String? = nil) throws -> WireFolder {
        let proof = try folderReceipt(data)
        guard var folder = proof.folder, id == nil || folder.id == id else {
            throw Failure(kind: .server, message: "Folder was not confirmed.")
        }
        try validateFolder(folder)
        folder.listRevision = proof.rev
        return folder
    }
    /// Section 8 item 8: with a durable clientId a lost-ACK retry replays the
    /// SAME folder (replayed=true) instead of duplicating the rail.
    public func createFolder(name: String, emoji: String?, clientId: String? = nil) async throws -> WireFolder {
        if let clientId { return try await createFolderCore(name: name, emoji: emoji, clientId: clientId) }
        guard authToken?.isEmpty == false, let intent = await PulseSection8Journal.shared.enqueueOrReuseFolder(
            owner: userId, payload: ["name": name.trimmingCharacters(in: .whitespacesAndNewlines),
                "emoji": PulseFolderIconId.normalize(emoji).rawValue, "_gateway": baseURL.absoluteString]) else {
            throw Failure(kind: .validation, message: "Could not save this folder request.")
        }
        do {
            try Task.checkCancellation()
            let folder = try await createFolderCore(name: name, emoji: emoji, clientId: intent.clientId)
            try Task.checkCancellation()
            await PulseSection8Journal.shared.confirm(owner: userId, clientId: intent.clientId)
            return folder
        } catch let failure as Failure where [400,403,404].contains(failure.status ?? 0) ||
            failure.status == 410 && failure.code == "folder_creation_gone" && failure.receiptClientId == intent.clientId {
            try Task.checkCancellation()
            await PulseSection8Journal.shared.confirm(owner: userId, clientId: intent.clientId)
            throw failure
        }
    }

    private func createFolderCore(name: String, emoji: String?, clientId: String) async throws -> WireFolder {
        var body: [String: Any] = ["userId": userId, "name": name]
        if let emoji, !emoji.isEmpty { body["emoji"] = emoji }
        body["clientId"] = clientId
        let data = try await postRaw("/api/folders", body: body, rejectsRedirects: true)
        let receipt = try folderReceipt(data)
        guard receipt.replayed != nil, (receipt.rev ?? -1) >= 0 else {
            throw Failure(kind: .server, message: "Folder creation receipt was not confirmed; keep the same retry identity.")
        }
        let folder = try confirmedFolder(data)
        if nativeFolder(folder.id) {
            guard receipt.nativeFolders == true, receipt.clientId == clientId else {
                throw Failure(kind: .validation, message: "Folder creation did not confirm this request.")
            }
            if receipt.replayed == true { return folder }
        }
        guard folder.name == name.trimmingCharacters(in: .whitespacesAndNewlines),
              folder.emoji == PulseFolderIconId.normalize(emoji).rawValue else {
            throw Failure(kind: .server, message: "Folder creation was not confirmed.")
        }
        return folder
    }
    public func updateFolder(id: String, name: String?, emoji: String?, position: Int?,
        review: WireFolder? = nil) async throws -> WireFolder {
        var body: [String: Any] = [:]
        let native = nativeFolder(id)
        if native {
            guard let review, review.id == id, let revision = review.rev, position == nil || review.listRevision != nil else {
                throw Failure(kind: .validation, message: "Review the current folder before changing it.")
            }
            body["userId"] = userId; body["expectedRevision"] = revision
            if position != nil { body["expectedListRevision"] = review.listRevision }
        }
        if let name { body["name"] = name }
        if let emoji { body["emoji"] = emoji }
        if let position { body["position"] = position }
        let data = try await patchRaw("/api/folders/\(q(id))", body: body, rejectsRedirects: true)
        let folder = try confirmedFolder(data, id: id)
        if native {
            let receipt = try folderReceipt(data)
            guard receipt.previousRevision == review?.rev,
                  position == nil || receipt.previousListRevision == review?.listRevision else {
                throw Failure(kind: .validation, message: "The reviewed folder changes were not confirmed.")
            }
        }
        guard (name == nil || folder.name == name?.trimmingCharacters(in: .whitespacesAndNewlines)),
              (emoji == nil || folder.emoji == PulseFolderIconId.normalize(emoji).rawValue),
              (position == nil || folder.position == position) else {
            throw Failure(kind: .server, message: "Folder changes were not confirmed.")
        }
        return folder
    }
    public func deleteFolder(id: String, review: WireFolder? = nil) async throws {
        let native = nativeFolder(id)
        var path = "/api/folders/\(q(id))?userId=\(q(userId))"
        if native {
            guard let review, review.id == id, let revision = review.rev else {
                throw Failure(kind: .validation, message: "Review the current folder before deleting it.")
            }
            path += "&expectedRevision=\(revision)"
        }
        var request = URLRequest(url: url(path))
        request.httpMethod = "DELETE"
        request.setValue("application/json", forHTTPHeaderField: "Content-Type")
        request.httpBody = try JSONSerialization.data(withJSONObject: ["userId": userId])
        let bytes = try await send(request, rejectsRedirects: true)
        let receipt = try folderReceipt(bytes)
        guard receipt.folderId == id, receipt.deleted == true, receipt.ok == true,
              !native || receipt.previousRevision == review?.rev else {
            throw Failure(kind: .server, message: "Folder deletion was not confirmed.")
        }
    }

    public func saveFolderMembership(folderId: String, conversationIds: [String], review: WireFolder? = nil) async throws -> WireFolder {
        let native = nativeFolder(folderId)
        var seen = Set<String>()
        let ids = conversationIds.map { $0.trimmingCharacters(in: .whitespacesAndNewlines) }.filter { seen.insert($0).inserted }
        guard !ids.contains("") else {
            throw Failure(kind: .validation, message: "A selected chat was invalid.")
        }
        var body: [String: Any] = ["conversationIds": ids]
        if native {
            guard let review, review.id == folderId, let revision = review.rev, let original = review.conversationIds else {
                throw Failure(kind: .validation, message: "Review the current folder chats before replacing them.")
            }
            body["userId"] = userId; body["expectedRevision"] = revision; body["expectedConversationIds"] = original
        }
        var request = URLRequest(url: url("/api/folders/\(q(folderId))/conversations"))
        request.httpMethod = "PUT"
        request.setValue("application/json", forHTTPHeaderField: "Content-Type")
        request.httpBody = try JSONSerialization.data(withJSONObject: body)
        let data = try await send(request, rejectsRedirects: true)
        let folder = try confirmedFolder(data, id: folderId)
        let receipt = try folderReceipt(data)
        guard folder.conversationIds == ids, !native || receipt.previousRevision == review?.rev else {
            throw Failure(kind: .server, message: "Folder chats were not confirmed.")
        }
        return folder
    }

    // N10-b home-page endpoints (all degrade to nil on failure)

    /// POST /api/conversations/self { userId } - Note to Self create/dedupe.
    public func createSelfChat() async throws -> WireConversationSummary {
        struct Receipt: Decodable { let notebookReceiptVersion: Int; let userId: String; let conversation: WireConversationSummary }
        guard authToken?.isEmpty == false else { throw CocoaError(.coderInvalidValue) }
        let data = try await postRaw("/api/conversations/self", body: ["userId": userId], rejectsRedirects: true)
        let receipt = try decoder.decode(Receipt.self, from: data)
        guard receipt.notebookReceiptVersion == 1, receipt.userId == userId,
              PulseConversationNavigation.selfConversation(in: [receipt.conversation], viewerId: userId) != nil else {
            throw Failure(kind: .server, message: "The returned notebook is not private to this account.")
        }
        try Task.checkCancellation()
        return receipt.conversation
    }

    /// GET /api/stories?requesterId= - 24h status groups (nil = unreachable,
    /// the UI renders only the My-status cell - honest empty, no fakes).
    public func stories() async -> WireStoriesPage? {
        try? await storySnapshot()
    }

    /// Return a complete signed feed or a failure, never a partial prefix.
    public func storySnapshot(isCurrent: @MainActor () -> Bool = { true }) async throws -> WireStoriesPage {
        var collected: [WireStoryGroup] = []
        var cursor: String?
        var visitedCursors = Set<String>()
        var visitedStories = Set<String>()
        for _ in 0..<12 {
            try Task.checkCancellation()
            guard await isCurrent() else { throw CancellationError() }
            let page = try await storiesPage(limit: 60, cursor: cursor)
            try Task.checkCancellation()
            guard await isCurrent() else { throw CancellationError() }
            let groups = page.groups ?? []
            for story in groups.flatMap({ $0.stories ?? [] }) {
                guard let id = story.id, visitedStories.insert(id).inserted else {
                    throw Failure(kind: .validation, message: "Story feed repeated a story.")
                }
            }
            collected += groups
            if page.hasMore == false { return WireStoriesPage(groups: PulseStoryPages.merged(groups: collected)) }
            guard let next = page.nextCursor, visitedCursors.insert(next).inserted else {
                throw Failure(kind: .validation, message: "Story feed did not advance.")
            }
            cursor = next
        }
        throw Failure(kind: .server, message: "Story feed exceeded the safe refresh limit.")
    }

    // Wave 4 - stories write/owner paths (REST only; zero socket)

    /// POST /api/stories { requesterId, caption?, background?, imagePath? }
    /// → 201 { story }. Text stories carry `background` (one of the 8 palette
    /// keys); photo stories carry `imagePath` (from /api/uploads) - the server
    /// forces "emerald" for image stories, so it is never sent.
    /// Section 9 item 1: `clientId` is the durable publication identity the
    /// caller journaled BEFORE calling - a lost-ACK retry reuses the SAME
    /// value and the server answers with the SAME story (replayed=true)
    /// instead of duplicating. Nil keeps the legacy identity-less path.
    public func storyPublicationAudience() async throws -> StoryAudienceReview? {
        do {
            let review: StoryAudienceReview = try await get("/api/stories/publication-audience", rejectsRedirects: true)
            guard review.confirmed(userId) else { throw Failure(kind: .validation, message: "Story audience was not confirmed.") }
            return review
        } catch let failure as Failure where failure.status == 404 { return nil }
    }

    public func postStory(caption: String, background: String?, imagePath: String?, clientId: String? = nil,
                          music: String? = nil, videoPath: String? = nil, videoSticker: String? = nil,
                          videoFilter: String? = nil, audience: StoryAudienceReview? = nil) async throws -> WireStoryItem {
        var body: [String: Any] = ["requesterId": userId]
        let trimmed = caption.trimmingCharacters(in: .whitespacesAndNewlines)
        if !trimmed.isEmpty { body["caption"] = trimmed }
        if let background { body["background"] = background }
        if let imagePath { body["imagePath"] = imagePath }
        if let videoPath { body["videoPath"] = videoPath }
        if let videoSticker, videoSticker != "none" { body["videoSticker"] = videoSticker }
        if let videoFilter, videoFilter != "original" { body["videoFilter"] = videoFilter }
        if let clientId { body["clientId"] = clientId }
        if let music, music != "none" { body["music"] = music }
        if let audience {
            guard audience.confirmed(userId) else { throw Failure(kind: .validation, message: "Review the story audience again.") }
            body["audience"] = ["mode": audience.mode, "revision": audience.revision] as [String: Any]
        }
        let data = try await postRaw("/api/stories", body: body, rejectsRedirects: true)
        let created = try decoder.decode(WireStoryCreated.self, from: data)
        let unconfirmed = Failure(kind: .server,
            message: "The story response could not be confirmed. Retry this same publication.")
        guard let story = created.story, let id = story.id,
              id.range(of: #"^[a-zA-Z0-9_-]{1,128}$"#, options: .regularExpression) != nil,
              let published = story.createdAt.flatMap(PulseFormat.date),
              let expires = story.expiresAt.flatMap(PulseFormat.date),
              expires > published, expires.timeIntervalSince(published) <= 86_460,
              (story.caption ?? "").trimmingCharacters(in: .whitespacesAndNewlines) == trimmed,
              (story.music ?? "none") == (music ?? "none") else { throw unconfirmed }
        func normalized(_ path: String) -> String {
            path.hasPrefix("/api/uploads/") ? String(path.dropFirst("/api/uploads/".count)) : path
        }
        let uploadPath = normalized(videoPath ?? imagePath ?? "")
        let mediaPath = "/api/v2/stories/\(id)/media"
        if let audience, created.publication?.visibility != audience.mode { throw unconfirmed }
        if let receipt = created.publication {
            guard receipt.version == 1, receipt.ownerId == userId, receipt.storyId == id,
                  clientId == nil || receipt.clientId == clientId,
                  receipt.uploadPath == uploadPath else { throw unconfirmed }
        }
        if videoPath != nil {
            let sticker = (videoSticker ?? "none").split(separator: ":", maxSplits: 1, omittingEmptySubsequences: false)
            let expectedAnchor: String? = sticker.count == 2 ? String(sticker[1]) : nil
            guard let expectedDesign = sticker.first,
                  story.kind == "video", story.videoPath == mediaPath, story.imagePath == nil,
                  (story.videoSticker ?? "none") == String(expectedDesign), story.videoStickerAnchor == expectedAnchor,
                  (story.videoFilter ?? "original") == (videoFilter ?? "original") else { throw unconfirmed }
        } else if imagePath != nil {
            guard story.kind == "image", story.videoPath == nil,
                  let returned = story.imagePath, returned == mediaPath || normalized(returned) == uploadPath else { throw unconfirmed }
        } else {
            guard story.kind == "text", story.imagePath == nil, story.videoPath == nil,
                  story.background == (background ?? "emerald") else { throw unconfirmed }
        }
        return story
    }

    static let storyVideoLimit = 10 * 1024 * 1024

    func canPublishStoryVideo() async -> Bool {
        struct Health: Decodable { let service: String?; let nativeVideoStoriesVersion: Int? }
        let health: Health? = try? await get("/api/health", rejectsRedirects: true)
        return health?.service == "anuxeve-go" && health?.nativeVideoStoriesVersion == 1
    }

    private func validateScopedUpload(_ result:WireUploadResult, bytes:Data, mime:String, clientKey:String) throws {
        guard let receipt=result.receipt else{return} // older gateway: strict legacy file-path validation still applies
        let digest=SHA256.hash(data:bytes).map{String(format:"%02x",$0)}.joined()
        guard receipt.version==1,receipt.ownerId==userId,receipt.clientKey==clientKey,
              receipt.mediaType==mime,receipt.digest==digest else{
            throw Failure(kind:.server,message:"The upload did not match the request.")
        }
    }

    func uploadReviewedGroupPhoto(_ jpeg: Data) async throws -> String {
        guard authToken?.isEmpty == false, (1...3_375_000).contains(jpeg.count) else {
            throw Failure(kind: .validation, message: "Sign in and choose a smaller group photo.")
        }
        let key = UUID().uuidString.replacingOccurrences(of: "-", with: "")
        let result = try decoder.decode(WireUploadResult.self, from: await postRaw("/api/uploads",
            body: ["dataUrl": "data:image/jpeg;base64," + jpeg.base64EncodedString(), "clientKey": key],
            timeoutCap: 20, rejectsRedirects: true))
        guard result.receipt != nil, let raw = result.filePath else {
            throw Failure(kind: .server, message: "The selected photo was not confirmed.")
        }
        try validateScopedUpload(result, bytes: jpeg, mime: "image/jpeg", clientKey: key)
        let selected = try PulseAvatarImage.managedPath(raw)
        guard selected.range(of: #"^/api/uploads/[a-f0-9]{32}[.]jpg$"#, options: .regularExpression) != nil else {
            throw Failure(kind: .server, message: "The uploaded photo path was not confirmed.")
        }
        return selected
    }

    func uploadStoryPhoto(_ jpeg:Data,clientKey:String) async throws -> String {
        guard (1...3_375_000).contains(jpeg.count) else{
            throw Failure(kind:.validation,message:"Choose a smaller story photo.")
        }
        let raw=try await postRaw("/api/uploads",body:[
            "dataUrl":"data:image/jpeg;base64,"+jpeg.base64EncodedString(),"clientKey":clientKey
        ],timeoutCap:20,rejectsRedirects:true)
        let result=try decoder.decode(WireUploadResult.self,from:raw)
        try validateScopedUpload(result,bytes:jpeg,mime:"image/jpeg",clientKey:clientKey)
        guard let path=result.filePath else{throw Failure(kind:.server,message:"Story photo upload not confirmed.")}
        return try PulseAvatarImage.managedPath(path)
    }

    func uploadStoryVideo(_ bytes: Data, clientKey: String) async throws -> String {
        guard (1...Self.storyVideoLimit).contains(bytes.count) else {
            throw Failure(kind: .validation, message: "Choose an MP4 no larger than 10 MiB.")
        }
        let data = try await postRaw("/api/stories/video-upload", body: [
            "clientKey": clientKey,
            "dataUrl": "data:video/mp4;base64," + bytes.base64EncodedString()
        ], timeoutCap: 45, rejectsRedirects: true)
        let receipt = try decoder.decode(WireUploadResult.self, from: data)
        try validateScopedUpload(receipt,bytes:bytes,mime:"video/mp4",clientKey:clientKey)
        guard let path = receipt.filePath, path.range(of: #"^[a-f0-9]{32}\.mp4$"#, options: .regularExpression) != nil else {
            throw Failure(kind: .validation, message: "Video upload was not confirmed.")
        }
        return path
    }

    private static let protectedStoryMediaSession: URLSession = {
        #if DEBUG && targetEnvironment(simulator)
        if PulseReferenceFixture.enabled { return PulseReferenceFixture.session }
        #endif
        let configuration = URLSessionConfiguration.ephemeral
        configuration.urlCache = nil
        configuration.httpCookieStorage = nil
        configuration.urlCredentialStorage = nil
        configuration.requestCachePolicy = .reloadIgnoringLocalCacheData
        return URLSession(configuration: configuration)
    }()

    func downloadStoryPhoto(id: String, address: URL) async throws -> Data {
        let anchor = "/api/v2/stories/\(id)/media"
        let legacyPrefix = "/api/uploads/"
        let base = baseURL.absoluteString.hasSuffix("/") ? String(baseURL.absoluteString.dropLast()) : baseURL.absoluteString
        let absolute = address.absoluteString
        let relative = absolute.hasPrefix(base + "/") ? String(absolute.dropFirst(base.count)) : ""
        let file = relative.hasPrefix(legacyPrefix) ? String(relative.dropFirst(legacyPrefix.count)) : ""
        guard let token = authToken, !token.isEmpty,
              id.range(of: #"^[A-Za-z0-9_-]{1,128}$"#, options: .regularExpression) != nil,
              relative == anchor || file.range(of: #"^[A-Za-z0-9][A-Za-z0-9._-]{0,180}$"#, options: .regularExpression) != nil else {
            throw Failure(kind: .validation, message: "Photo address could not be verified.")
        }
        return try await downloadProtectedPhoto(address, token: token)
    }

    private func groupPhotoAddress(room: String, path: String) throws -> (address: URL, file: String, mime: String, token: String) {
        let prefix = "/api/uploads/"
        let file = path.hasPrefix(prefix) ? String(path.dropFirst(prefix.count)) : path
        let base = baseURL.absoluteString.hasSuffix("/") ? String(baseURL.absoluteString.dropLast()) : baseURL.absoluteString
        guard baseURL.scheme?.lowercased() == "https", let token = authToken, !token.isEmpty,
              room.range(of: #"^g_[A-Za-z0-9_-]{1,126}$"#, options: .regularExpression) != nil,
              file.range(of: #"^[a-f0-9]{32}[.](jpg|png|webp)$"#, options: .regularExpression) != nil,
              let address = URL(string: base + "/api/v2/rooms/" + room + "/group-photo/" + file) else {
            throw Failure(kind: .validation, message: "Group photo unavailable.")
        }
        let mime = file.hasSuffix(".png") ? "image/png" : (file.hasSuffix(".webp") ? "image/webp" : "image/jpeg")
        return (address, file, mime, token)
    }

    func downloadGroupPhoto(room: String, path: String) async throws -> Data {
        let expected = try groupPhotoAddress(room: room, path: path)
        return try await downloadProtectedPhoto(expected.address, token: expected.token) {
            matchesGroupPhoto($0, room: room, file: expected.file, mime: expected.mime)
        }
    }

    func confirmGroupPhoto(room: String, path: String, requireOwnSelection: Bool = false) async throws {
        let expected = try groupPhotoAddress(room: room, path: path)
        var request = URLRequest(url: expected.address, cachePolicy: .reloadIgnoringLocalCacheData, timeoutInterval: 6)
        request.httpMethod = "HEAD"
        request.setValue("no-cache, no-store", forHTTPHeaderField: "Cache-Control")
        if requireOwnSelection { request.setValue("1", forHTTPHeaderField: "X-Anuxeve-Group-Photo-Selection") }
        let (_, response) = try await Self.protectedStoryMediaSession.bytes(
            for: Self.authorized(request, token: expected.token), delegate: SignedGatewayNoRedirect()
        )
        try Task.checkCancellation()
        let unavailable = Failure(kind: .server, message: "Group photo unavailable.")
        guard let http = response as? HTTPURLResponse, http.statusCode == 200, http.url == expected.address,
              matchesGroupPhoto(http, room: room, file: expected.file, mime: expected.mime),
              let length = http.value(forHTTPHeaderField: "Content-Length").flatMap({ Int($0) }),
              (1...10_485_760).contains(length) else { throw unavailable }
        if requireOwnSelection {
            guard http.value(forHTTPHeaderField: "X-Anuxeve-Group-Photo-Review") == "1",
                  http.value(forHTTPHeaderField: "X-Anuxeve-Group-Photo-Own-Selection") == "1" else { throw unavailable }
        }
    }

    private func matchesGroupPhoto(_ response: HTTPURLResponse, room: String, file: String, mime: String) -> Bool {
        let version = response.value(forHTTPHeaderField: "X-Anuxeve-Group-Photo-Review")
        let viewer = response.value(forHTTPHeaderField: "X-Anuxeve-Group-Photo-Viewer")
        return response.value(forHTTPHeaderField: "X-Anuxeve-Group-Photo-Room") == room &&
            response.value(forHTTPHeaderField: "X-Anuxeve-Group-Photo-File") == file &&
            response.mimeType == mime && ((version == nil && viewer == nil) || (version == "1" && viewer == userId))
    }

    func downloadProfileCover(subject: String, path: String) async throws -> Data {
        let prefix = "/api/uploads/"
        let file = path.hasPrefix(prefix) ? String(path.dropFirst(prefix.count)) : path
        let base = baseURL.absoluteString.hasSuffix("/") ? String(baseURL.absoluteString.dropLast()) : baseURL.absoluteString
        guard baseURL.scheme?.lowercased() == "https", let token = authToken, !token.isEmpty,
              subject.range(of: #"^[A-Za-z0-9_-]{1,128}$"#, options: .regularExpression) != nil,
              file.range(of: #"^[a-f0-9]{32}\.(jpg|png|webp)$"#, options: .regularExpression) != nil,
              let address = URL(string: base + "/api/anuxeve/profile-cover/" + subject + "/" + file) else {
            throw Failure(kind: .validation, message: "Profile cover address could not be verified.")
        }
        let mime = file.hasSuffix(".png") ? "image/png" : (file.hasSuffix(".webp") ? "image/webp" : "image/jpeg")
        return try await downloadProtectedPhoto(address, token: token) {
            $0.value(forHTTPHeaderField: "X-Anuxeve-Cover-Subject") == subject &&
                $0.value(forHTTPHeaderField: "X-Anuxeve-Cover-File") == file && $0.mimeType == mime
        }
    }

    func downloadReviewedProfileAvatar(subject: String?, rawAsset: String) async throws -> Data {
        let file = rawAsset.hasPrefix("/api/uploads/") ? String(rawAsset.dropFirst("/api/uploads/".count)) : rawAsset
        let identity = #"^[A-Za-z0-9_-]{1,128}$"#
        guard baseURL.scheme?.lowercased() == "https", let token = authToken, !token.isEmpty,
              userId.range(of: identity, options: .regularExpression) != nil,
              subject.map({ $0.range(of: identity, options: .regularExpression) != nil }) ?? true,
              file.range(of: #"^[a-f0-9]{32}[.](jpg|png|webp)$"#, options: .regularExpression) != nil else {
            throw Failure(kind: .validation, message: "Profile avatar unavailable.")
        }
        let base = baseURL.absoluteString.hasSuffix("/") ? String(baseURL.absoluteString.dropLast()) : baseURL.absoluteString
        guard let address = URL(string: base + "/api/anuxeve/profile-avatar/" + file +
                                (subject.map { "?subject=" + $0 } ?? "")) else {
            throw Failure(kind: .validation, message: "Profile avatar unavailable.")
        }
        let expected = file.hasSuffix(".png") ? "image/png" : file.hasSuffix(".webp") ? "image/webp" : "image/jpeg"
        return try await downloadProtectedPhoto(address, token: token) { response in
            guard let actual = response.value(forHTTPHeaderField: "X-Anuxeve-Avatar-Subject"),
                  actual.range(of: identity, options: .regularExpression) != nil else { return false }
            return (subject == nil || subject == actual) && response.value(forHTTPHeaderField: "X-Anuxeve-Avatar-Viewer") == userId &&
                response.value(forHTTPHeaderField: "X-Anuxeve-Avatar-File") == file && response.mimeType == expected
        }
    }

    func confirmReviewedRoomPhoto(_ message: WireChatMessage, length: Int, digest: String, retained: Bool = false) async throws -> Date? {
        let room = message.conversationId, id = message.id, root = message.parentId ?? ""
        let identity = #"^[A-Za-z0-9_-]{1,128}$"#
        let filePattern = #"^[a-f0-9]{32}[.](jpg|png|webp)$"#
        let unavailable = Failure(kind: .validation, message: "Photo unavailable.")
        guard baseURL.scheme?.lowercased() == "https", message.kind == "image", message.viewOnce != true,
              message.deletedAt == nil, PulseRemediationLogic.isAlive(message.expiresAt), !id.hasPrefix("local_"),
              room.range(of: identity, options: .regularExpression) != nil,
              id.range(of: identity, options: .regularExpression) != nil,
              root.isEmpty || root.range(of: identity, options: .regularExpression) != nil,
              !retained || !root.isEmpty,
              let path = message.imagePath, (1...10_485_760).contains(length),
              digest.range(of: #"^[a-f0-9]{64}$"#, options: .regularExpression) != nil else { throw unavailable }
        let route = "/api/v2/rooms/\(room)/attachments/\(id)"
        let asset: String?
        if path == route {
            asset = nil
        } else {
            let prefix = "/api/uploads/"
            let file = path.hasPrefix(prefix) ? String(path.dropFirst(prefix.count)) : path
            guard file.range(of: filePattern, options: .regularExpression) != nil else { throw unavailable }
            asset = file
        }
        struct Proof: Decodable {
            let photoProofVersion: Int
            let viewerId, roomId, messageId, threadRootId, asset, mediaType, sha256: String
            let retainedRootId: String?
            let byteLength: Int
            let expiresAt: String?
        }
        let query = [asset.map { "asset=" + $0 }, retained ? "retainedRoot=" + root : nil].compactMap { $0 }
        let proof: Proof = try await signedFreshRead(route + "/photo-proof" + (query.isEmpty ? "" : "?" + query.joined(separator: "&")))
        let expectedType = asset.map { $0.hasSuffix(".png") ? "image/png" : ($0.hasSuffix(".webp") ? "image/webp" : "image/jpeg") }
        guard proof.photoProofVersion == 1, proof.viewerId == userId, proof.roomId == room,
              proof.messageId == id, proof.threadRootId == root, proof.byteLength == length, proof.sha256 == digest,
              !retained || proof.retainedRootId == root,
              proof.asset.isEmpty || proof.asset.range(of: filePattern, options: .regularExpression) != nil,
              asset == nil || proof.asset == asset, ["image/jpeg", "image/png", "image/webp"].contains(proof.mediaType),
              expectedType == nil || proof.mediaType == expectedType else { throw unavailable }
        try Task.checkCancellation()
        guard let expiry = proof.expiresAt else { return nil }
        guard let at = PulseFormat.date(expiry), at > Date() else { throw unavailable }
        return at
    }

    func downloadReviewedRoomPhoto(_ message: WireChatMessage, unmetered: Bool, retained: Bool = false) async throws -> Data {
        let room = message.conversationId, id = message.id
        let route = "/api/v2/rooms/\(room)/attachments/\(id)"
        let validID = #"^[A-Za-z0-9_-]{1,128}$"#
        let retainedRoot = retained ? message.parentId : nil
        guard !retained || retainedRoot?.range(of: validID, options: .regularExpression) != nil,
              message.kind == "image", message.viewOnce != true, message.deletedAt == nil,
              PulseRemediationLogic.isAlive(message.expiresAt), !id.hasPrefix("local_"),
              let path = message.imagePath, let token = authToken, !token.isEmpty,
              baseURL.scheme?.lowercased() == "https",
              room.range(of: validID, options: .regularExpression) != nil,
              id.range(of: validID, options: .regularExpression) != nil else {
            throw Failure(kind: .validation, message: "Photo unavailable.")
        }
        let asset: String?
        if path == route {
            asset = nil
        } else {
            let prefix = "/api/uploads/"
            let file = path.hasPrefix(prefix) ? String(path.dropFirst(prefix.count)) : path
            guard file.range(of: #"^[a-f0-9]{32}[.](jpg|png|webp)$"#, options: .regularExpression) != nil else {
                throw Failure(kind: .validation, message: "Photo address could not be verified.")
            }
            asset = file
        }
        let base = baseURL.absoluteString.hasSuffix("/") ? String(baseURL.absoluteString.dropLast()) : baseURL.absoluteString
        guard let address = URL(string: base + route + "?photo=1" + (asset.map { "&asset=" + $0 } ?? "") +
                                (retainedRoot.map { "&retainedRoot=" + $0 } ?? "")) else {
            throw Failure(kind: .validation, message: "Photo unavailable.")
        }
        let expectedType = asset.map { $0.hasSuffix(".png") ? "image/png" : ($0.hasSuffix(".webp") ? "image/webp" : "image/jpeg") }
        return try await downloadProtectedPhoto(address, token: token, unmetered: unmetered) { response in
            response.value(forHTTPHeaderField: "X-Anuxeve-Photo-Room") == room &&
                response.value(forHTTPHeaderField: "X-Anuxeve-Photo-Message") == id &&
                (asset == nil || response.value(forHTTPHeaderField: "X-Anuxeve-Photo-Asset") == asset) &&
                (retainedRoot == nil || response.value(forHTTPHeaderField: "X-Anuxeve-Retained-Root") == retainedRoot) &&
                (expectedType == nil || response.mimeType == expectedType)
        }
    }

    private func downloadProtectedPhoto(_ address: URL, token: String, unmetered: Bool = false, oneTimeGrant: String? = nil,
                                        mediaTypes:Set<String> = ["image/jpeg","image/png","image/webp"], confirms: (HTTPURLResponse) -> Bool = { _ in true }) async throws -> Data {
        let limit = 10 * 1024 * 1024
        var request = URLRequest(url: address, cachePolicy: .reloadIgnoringLocalCacheData, timeoutInterval: 30)
        request.setValue("no-cache, no-store", forHTTPHeaderField: "Cache-Control")
        if let oneTimeGrant { request.setValue(oneTimeGrant, forHTTPHeaderField: "X-Anuxeve-Once-Grant") }
        if unmetered {
            request.allowsExpensiveNetworkAccess = false
            request.allowsConstrainedNetworkAccess = false
        }
        let (bytes, response) = try await Self.protectedStoryMediaSession.bytes(
            for: Self.authorized(request, token: token), delegate: SignedGatewayNoRedirect()
        )
        guard let http = response as? HTTPURLResponse, http.statusCode == 200, http.url == address, confirms(http),
              let type = http.mimeType, mediaTypes.contains(type), http.expectedContentLength <= Int64(limit) else {
            throw Failure(kind: .server, message: "Photo is unavailable.")
        }
        var data = Data()
        for try await byte in bytes {
            guard data.count < limit else { throw Failure(kind: .validation, message: "Photo exceeded the download limit.") }
            data.append(byte)
            if (data.count & 0x3fff) == 0 { try Task.checkCancellation() }
        }
        try Task.checkCancellation()
        guard !data.isEmpty else { throw Failure(kind: .server, message: "Photo is unavailable.") }
        return data
    }

    func downloadStoryVideo(id: String, path: String) async throws -> URL {
        guard id.range(of: "^[a-zA-Z0-9_-]{1,128}$", options: .regularExpression) != nil,
              !userId.isEmpty, path == "/api/v2/stories/\(id)/media", let token = authToken, !token.isEmpty else {
            throw Failure(kind: .validation, message: "Video address could not be verified.")
        }
        let address = url(path)
        var request = URLRequest(url: address, cachePolicy: .reloadIgnoringLocalCacheData, timeoutInterval: 30)
        request.setValue("video/mp4", forHTTPHeaderField: "Accept")
        request.setValue("no-cache, no-store", forHTTPHeaderField: "Cache-Control")
        request.setValue("1", forHTTPHeaderField: "X-Anuxeve-Story-Video-Receipt")
        let (bytes, response) = try await Self.protectedStoryMediaSession.bytes(
            for: Self.authorized(request, token: token), delegate: SignedGatewayNoRedirect()
        )
        guard let http = response as? HTTPURLResponse, http.statusCode == 200, http.mimeType == "video/mp4",
              http.url == address, http.value(forHTTPHeaderField: "X-Anuxeve-Story-Video-Version") == "1",
              http.value(forHTTPHeaderField: "X-Anuxeve-Story-Video-Viewer") == userId,
              http.value(forHTTPHeaderField: "X-Anuxeve-Story-Video-Id") == id,
              let length = Int(http.value(forHTTPHeaderField: "X-Anuxeve-Story-Video-Bytes") ?? ""),
              (1...Self.storyVideoLimit).contains(length),
              http.expectedContentLength < 0 || http.expectedContentLength == Int64(length),
              let digest = http.value(forHTTPHeaderField: "X-Anuxeve-Story-Video-Sha256"),
              digest.range(of: "^[a-f0-9]{64}$", options: .regularExpression) != nil else {
            throw Failure(kind: .server, message: "Video is unavailable.", status: (response as? HTTPURLResponse)?.statusCode)
        }
        var data = Data()
        data.reserveCapacity(length)
        for try await byte in bytes {
            guard data.count < length else {
                throw Failure(kind: .validation, message: "Video size did not match its receipt.")
            }
            data.append(byte)
            if (data.count & 0x3fff) == 0 { try Task.checkCancellation() }
        }
        try Task.checkCancellation()
        guard data.count == length,
              SHA256.hash(data: data).map({ String(format: "%02x", $0) }).joined() == digest else {
            throw Failure(kind: .validation, message: "Video could not be confirmed.")
        }
        let file = FileManager.default.temporaryDirectory.appendingPathComponent("pulse-story-" + UUID().uuidString + ".mp4")
        do {
            try data.write(to: file, options: [.atomic, .completeFileProtection])
            try Task.checkCancellation()
            return file
        } catch {
            try? FileManager.default.removeItem(at: file)
            throw error
        }
    }

    // Section 9 item 2 - bounded keyset pages (limit/cursor ride the query).

    /// One feed page: `limit` (1..60) story rows newest-first; `nil` cursor
    /// opens the walk. Continuation contract: hasMore ⇒ nextCursor non-empty.
    public func storiesPage(limit: Int, cursor: String?) async throws -> WireStoriesPage {
        let invalid = Failure(kind: .validation, message: "Story feed page did not match its signed request.")
        guard !userId.isEmpty, authToken?.isEmpty == false else {
            throw Failure(kind: .auth, message: "Sign in to read Stories.")
        }
        guard (1...60).contains(limit) else { throw invalid }
        var path = "/api/stories?requesterId=\(q(userId))&limit=\(limit)&includeVideo=1&feedProtocol=1"
        if let cursor { path += "&cursor=\(q(cursor))" }
        var request = URLRequest(url: url(path), cachePolicy: .reloadIgnoringLocalCacheData)
        request.httpMethod = "GET"
        request.setValue("no-cache, no-store", forHTTPHeaderField: "Cache-Control")
        let data = try await send(request, rejectsRedirects: true)
        let page = try decoder.decode(WireStoriesPage.self, from: data)
        guard let scope = page.scope, scope.version == 1, scope.ownerId == userId,
              scope.requestCursor == (cursor ?? ""), scope.limit == limit, scope.includeVideo,
              let groups = page.groups, let more = page.hasMore,
              groups.allSatisfy({ group in
                  guard let id = group.user?.id, !id.isEmpty else { return false }
                  return group.mine == (id == userId) && group.stories?.isEmpty == false
              }),
              Set(groups.compactMap { $0.user?.id }).count == groups.count else { throw invalid }
        let rows = groups.flatMap { $0.stories ?? [] }
        guard rows.count <= limit, rows.allSatisfy({ $0.id?.isEmpty == false }),
              Set(rows.compactMap(\.id)).count == rows.count else { throw invalid }
        if more {
            guard rows.count == limit, let next = page.nextCursor,
                  !next.isEmpty, next.count <= 2048, next != cursor else { throw invalid }
        } else if page.nextCursor != nil { throw invalid }
        return page
    }

    /// One owner-viewer page: `limit` (1..100) viewer rows oldest-first.
    public func storyViewersPage(id: String, limit: Int, cursor: String?) async throws -> WireStoryViewersPage {
        let invalid = Failure(kind: .validation, message: "Viewers page did not match its signed request.")
        guard authToken?.isEmpty == false, !userId.isEmpty else {
            throw Failure(kind: .auth, message: "Sign in to view Story receipts.")
        }
        guard id.range(of: "^[a-zA-Z0-9_-]{1,128}$", options: .regularExpression) != nil,
              (1...100).contains(limit) else { throw invalid }
        var path = "/api/stories/\(q(id))/view?requesterId=\(q(userId))&limit=\(limit)"
        if let cursor { path += "&cursor=\(q(cursor))" }
        var request = URLRequest(url: url(path), cachePolicy: .reloadIgnoringLocalCacheData)
        request.httpMethod = "GET"
        request.setValue("no-cache, no-store", forHTTPHeaderField: "Cache-Control")
        let data = try await send(request, rejectsRedirects: true)
        let page = try decoder.decode(WireStoryViewersPage.self, from: data)
        guard let scope = page.scope, scope.version == 1, scope.ownerId == userId, scope.storyId == id,
              scope.cursor == (cursor ?? ""), scope.limit == limit, let ttl = scope.validForMs,
              (1...6000).contains(ttl), let viewers = page.viewers, let more = page.hasMore,
              viewers.count <= limit,
              viewers.allSatisfy({ $0.userId?.isEmpty == false && $0.userId != userId }),
              Set(viewers.compactMap(\.userId)).count == viewers.count else { throw invalid }
        if more {
            guard viewers.count == limit, let next = page.nextCursor, !next.isEmpty, next != cursor else { throw invalid }
        } else if page.nextCursor != nil { throw invalid }
        return page
    }

    /// POST /api/stories/{id}/view { requesterId } - idempotent view mark
    /// (owner short-circuits server-side without recording a self-view).
    public func markStoryViewed(id: String, receiptPolicy: String) async throws -> WireStoryViewCount {
        let invalid = Failure(kind: .validation, message: "Story view did not match its signed request.")
        guard authToken?.isEmpty == false, !userId.isEmpty else {
            throw Failure(kind: .auth, message: "Sign in to confirm this Story view.")
        }
        guard id.range(of: "^[a-zA-Z0-9_-]{1,128}$", options: .regularExpression) != nil,
              Self.validStoryReceiptPolicy(receiptPolicy) else { throw invalid }
        let data = try await postRaw("/api/stories/\(q(id))/view",
            body: ["requesterId": userId, "receiptPolicy": receiptPolicy], rejectsRedirects: true)
        try Task.checkCancellation()
        let result = try decoder.decode(WireStoryViewCount.self, from: data)
        guard let count = result.viewCount, count >= 0,
              result.viewReceiptVersion == 1, result.viewerId == userId, result.storyId == id,
              let owner = result.owner, let visible = result.receiptVisible, !owner || !visible else { throw invalid }
        return result
    }

    /// GET /api/stories/{id}/view?requesterId= - owner-only viewers list
    /// (403 otherwise; oldest viewer first). Missing lists are protocol failures.
    public func storyViewers(id: String) async throws -> [WireStoryViewer] {
        var cursor: String?
        var collected: [WireStoryViewer] = []
        var seen = Set<String>()
        var cursors = Set<String>()
        var expires = Double.infinity
        for _ in 0..<20 {
            let started = ProcessInfo.processInfo.systemUptime
            let page = try await storyViewersPage(id: id, limit: 100, cursor: cursor)
            expires = min(expires, started + Double(page.scope?.validForMs ?? 0) / 1000)
            guard expires > ProcessInfo.processInfo.systemUptime else {
                throw Failure(kind: .validation, message: "Viewer access expired during refresh.")
            }
            for viewer in page.viewers ?? [] {
                guard let id = viewer.userId, seen.insert(id).inserted else {
                    throw Failure(kind: .validation, message: "Viewers page repeated a viewer.")
                }
                collected.append(viewer)
            }
            if page.hasMore == false { return collected }
            guard let next = page.nextCursor, cursors.insert(next).inserted else {
                throw Failure(kind: .validation, message: "Viewers page did not advance.")
            }
            cursor = next
        }
        throw Failure(kind: .server, message: "Viewers exceeded the safe refresh limit.")
    }

    /// DELETE /api/stories/{id}?requesterId= - the owner is a query parameter, not a body field.
    public func deleteStory(id: String) async throws {
        struct Receipt: Decodable { let ok: Bool; let deleteReceiptVersion: Int; let ownerId: String; let storyId: String }
        struct Retirement: Decodable { let retirementVersion: Int; let ownerId: String; let storyId: String; let retired: Bool }
        let invalid = Failure(kind: .validation, message: "Story deletion was not confirmed. Refresh before retrying.")
        guard authToken?.isEmpty == false, !userId.isEmpty else { throw Failure(kind: .auth, message: "Sign in to delete this Story.") }
        guard id.range(of: "^[a-zA-Z0-9_-]{1,128}$", options: .regularExpression) != nil else { throw invalid }
        let query = "?requesterId=\(q(userId))"
        do {
            let data = try await deleteRaw("/api/stories/\(q(id))\(query)", body: [:], rejectsRedirects: true)
            guard let receipt = try? decoder.decode(Receipt.self, from: data), receipt.ok,
                  receipt.deleteReceiptVersion == 1, receipt.ownerId == userId, receipt.storyId == id else { throw invalid }
        } catch {
            try Task.checkCancellation()
            if let failure = error as? Failure, failure.kind == .auth || failure.kind == .forbidden { throw error }
            var request = URLRequest(url: url("/api/v2/stories/\(q(id))/retirement\(query)"), cachePolicy: .reloadIgnoringLocalCacheData)
            request.httpMethod = "GET"
            request.setValue("no-cache, no-store", forHTTPHeaderField: "Cache-Control")
            if let bytes = try? await send(request, rejectsRedirects: true),
               let observed = try? decoder.decode(Retirement.self, from: bytes),
               observed.retirementVersion == 1, observed.ownerId == userId, observed.storyId == id, observed.retired {
                try Task.checkCancellation()
                return
            }
            try Task.checkCancellation()
            throw error
        }
    }

    public func folderSnapshot() async throws -> [WireFolder] {
        var request = URLRequest(url: url("/api/folders?userId=\(Self.queryEncoded(userId))"))
        request.cachePolicy = .reloadIgnoringLocalCacheData
        let bytes = try await send(request, rejectsRedirects: true)
        let receipt = try folderReceipt(bytes)
        guard receipt.folderVersion == 1, receipt.userId == userId, !userId.isEmpty,
              let folders = receipt.folders, Set(folders.map(\.id)).count == folders.count else {
            throw Failure(kind: .server, message: "Folder list was not confirmed.")
        }
        if receipt.nativeFolders == true && (folders.count > 24 || (receipt.rev ?? -1) < 0 ||
            !folders.allSatisfy({ nativeFolder($0.id) })) {
            throw Failure(kind: .validation, message: "Invalid signed folder list.")
        }
        return try folders.map {
            try validateFolder($0)
            var row = $0; row.listRevision = receipt.rev; return row
        }
    }
    public func folders() async -> [WireFolder]? { try? await folderSnapshot() }

    /// GET /api/mentions?userId= - mention count for the entry pill (nil → 0).
    public func mentionsCount() async -> Int? {
        (try? await mentions(limit: 50))?.count
    }

    /// Failed search is distinct from a successful empty result.
    public func searchMessages(_ query: String, cursor: String? = nil, requirePagination: Bool = false,
                               room: String? = nil, topic: String? = nil) async throws -> WireSearchPage {
        guard topic == nil || room != nil else {
            throw Failure(kind: .validation, message: "A topic search needs its original room.")
        }
        guard query.trimmingCharacters(in: .whitespacesAndNewlines).utf16.count <= 64 else {
            throw Failure(kind: .validation, message: "Search text must be 64 UTF-16 units or fewer.")
        }
        struct Scope: Decodable {
            let searchScopeVersion: Int?
            let ownerId: String?
            let searchQuery: String?
            let requestCursor: String?
            let searchRoomId: String?
            let searchTopicId: String?
        }
        guard authToken?.isEmpty == false else { throw Failure(kind: .auth, message: "Sign in again.") }
        let path = Self.searchPath(userId: userId, query: query) + (cursor.map { "&cursor=\(q($0))" } ?? "") +
            (room.map { "&roomId=\(q($0))" } ?? "") + (topic.map { "&topicId=\(q($0))" } ?? "")
        var request = URLRequest(url: url(path), cachePolicy: .reloadIgnoringLocalCacheData)
        request.setValue("no-cache, no-store", forHTTPHeaderField: "Cache-Control")
        let data = try await send(request, rejectsRedirects: true)
        let raw = try JSONSerialization.jsonObject(with: data) as? [String: Any]
        let scope = try decoder.decode(Scope.self, from: data)
        if room != nil || raw?.keys.contains("searchScopeVersion") == true || raw?.keys.contains("ownerId") == true {
            guard scope.searchScopeVersion == 1, scope.ownerId == userId,
                  scope.searchQuery?.utf8.elementsEqual(query.utf8) == true, scope.requestCursor == (cursor ?? ""),
                  room == nil || (scope.searchRoomId == room && scope.searchTopicId == (topic ?? "")) else {
                throw Failure(kind: .validation, message: "Search response did not confirm this request.")
            }
        }
        let page = try decoder.decode(WireSearchPage.self, from: data)
        guard page.messages != nil else { throw Failure(kind: .server, message: "Search results are missing.") }
        if requirePagination || room != nil {
            try validateFeedPage(version: page.feedPageVersion, more: page.hasMore, next: page.nextCursor, cursor: cursor)
            guard let rows = page.messages, rows.count <= 30, Set(rows.map(\.id)).count == rows.count,
                  rows.allSatisfy({ !$0.id.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty && !$0.conversationId.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty }) else {
                throw Failure(kind: .validation, message: "Invalid search page identities.")
            }
            if let room {
                let positions = rows.compactMap { hit -> PulseHistoryCursor? in
                    guard hit.conversationId == room, topic == nil || hit.topicId == topic,
                          !hit.id.hasPrefix("local_"), hit.viewOnce == false, hit.deletedAt == nil,
                          hit.imagePath == nil, hit.filePath == nil, hit.payload == nil,
                          let date = hit.createdAt, PulseFormat.date(date) != nil else { return nil }
                    return PulseHistoryCursor(createdAt: date, id: hit.id)
                }
                guard positions.count == rows.count, zip(positions, positions.dropFirst()).allSatisfy({ $0.1.precedes($0.0) }) else {
                    throw Failure(kind: .validation, message: "The room search lost its scope.")
                }
            }
        }
        try Task.checkCancellation()
        return page
    }

    static func searchPath(userId: String, query: String) -> String {
        // Query values must encode &, + and #; urlQueryAllowed admits separators.
        let allowed = CharacterSet.alphanumerics.union(CharacterSet(charactersIn: "-._~"))
        return "/api/search?userId=\(userId.addingPercentEncoding(withAllowedCharacters: allowed) ?? "")&q=\(query.addingPercentEncoding(withAllowedCharacters: allowed) ?? "")"
    }

    /// DELETE /api/messages/{id} { requesterId } - soft-delete MY OWN message
    /// (clear-chat; the route is sender-gated server-side).
    struct OwnDeletionReceipt: Decodable {
        let version:Int
        let ownerId:String, roomId:String, messageId:String, topicId:String?, deletedAt:String
        let applied:Bool
        func matches(owner:String, message:WireChatMessage) -> Bool {
            version == 1 && ownerId == owner && roomId == message.conversationId &&
                messageId == message.id && topicId == message.topicId && deletedAt == message.deletedAt
        }
        func proves(owner:String,message:WireChatMessage)->Bool {applied && matches(owner:owner,message:message)}
    }
    private struct OwnDeletionEnvelope: Decodable { let deletionReceipt:OwnDeletionReceipt? }

    @discardableResult
    public func deleteOwnMessage(id: String) async throws -> WireChatMessage {
        (try await deleteOwnMessageWithReceipt(id:id)).message
    }

    func deleteOwnMessageWithReceipt(id: String, expectedRoom: String? = nil) async throws -> (message: WireChatMessage, receipt: OwnDeletionReceipt?) {
        guard authToken?.isEmpty == false, !userId.isEmpty else { throw Failure(kind: .auth, message: "Sign in again.") }
        let scope = expectedRoom.map { "?conversationId=\(q($0))" } ?? ""
        let data = try await deleteRaw("/api/messages/\(q(id))\(scope)", body: ["requesterId": userId], rejectsRedirects: true)
        let message = try WireMessageEnvelope.extract(from: data)
        let raw = try JSONSerialization.jsonObject(with: data) as? [String: Any]
        let receipt = try decoder.decode(OwnDeletionEnvelope.self, from: data).deletionReceipt
        guard message.id == id, message.senderId == userId, message.deletedAt != nil,
              expectedRoom == nil || message.conversationId == expectedRoom,
              raw?.keys.contains("deletionReceipt") != true || receipt?.matches(owner: userId, message: message) == true else {
            throw Failure(kind: .validation, message: "Message deletion was not confirmed.")
        }
        return (message, receipt)
    }

    /// Complete, server-bounded history including replies. Empty is success;
    /// interrupted, unsupported, stalled or oversized scans throw, never return a prefix.
    public func streamHistory(conversationId: String, isCurrent: () -> Bool = { true },
                              consume: ([WireChatMessage]) throws -> Void) async throws {
        struct ExportPrivacyProof: Decodable {
            let exportPrivacyVersion: Int
            let historyScopeVersion: Int
            let ownerId: String
            let conversationId: String
        }
        try await PulseCompleteHistory.stream(room: conversationId, fetch: { cursor in
            try Task.checkCancellation()
            guard isCurrent() else { throw CancellationError() }
            let suffix = cursor.map { "&cursor=" + self.q($0) } ?? ""
            let data = try await self.signedRoomRead(
                "/api/conversations/\(self.q(conversationId))/export-page?userId=\(self.q(self.userId))\(suffix)",
                conversationId: conversationId)
            try Task.checkCancellation()
            guard isCurrent() else { throw CancellationError() }
            guard let proof = try? decoder.decode(ExportPrivacyProof.self, from: data),
                  proof.exportPrivacyVersion == 1, proof.historyScopeVersion == 1,
                  proof.ownerId == self.userId, proof.conversationId == conversationId else {
                throw Failure(kind: .validation, message: "The server did not confirm protected transcript export.")
            }
            return try decoder.decode(WireMessagesPage.self, from: data)
        }, consume: consume)
    }

    public func fullHistory(conversationId: String, isCurrent: () -> Bool = { true }) async throws -> [WireChatMessage] {
        try await PulseCompleteHistory.load(room: conversationId) { cursor in
            try Task.checkCancellation()
            guard isCurrent() else { throw CancellationError() }
            let page = try await messages(conversationId: conversationId, limit: 200,
                syncFrom: cursor == nil ? PulseCompleteHistory.start : nil, syncCursor: cursor)
            try Task.checkCancellation()
            guard isCurrent() else { throw CancellationError() }
            return page
        }
    }

    // W2-DATA-B - Wave 2 message depth (spec §0 contract)

    /// POST /api/messages/{id}/transcribe {requesterId} - voice notes only
    /// (kind "audio"). → { transcript, transcribedAt, cached } (cached:true
    /// on the second call; 422 empty ASR / 502 service down surface as
    /// Failure.validation / Failure.server).
    public func transcribe(messageId: String, requesterId: String) async throws -> WireTranscribeResult {
        let data = try await postRaw("/api/messages/\(messageId)/transcribe", body: ["requesterId": requesterId])
        return try decoder.decode(WireTranscribeResult.self, from: data)
    }

    /// W5-f - POST /api/voice/transcribe { conversationId, requesterId,
    /// audioBase64 } → { transcript } (≤280 chars). Live-caption ASR for
    /// PTT voice rooms (web parity, voice-room-sheet.tsx). The request
    /// carries up to a 4 s WAV window (~512 KB base64), so THIS call alone
    /// gets a 60 s timeout - every other route keeps the ≤6 s house cap
    /// (additive `timeoutCap` on the private transport, default unchanged).
    /// Error mapping rides the shared send() kinds: 403 → .forbidden,
    /// 422 → .validation, 502 → .server, 413 (window too large) → status
    /// preserved on Failure for honest copy.
    public func transcribeVoice(conversationId: String, requesterId: String, audioBase64: String) async throws -> WireVoiceTranscriptResult {
        guard authToken?.isEmpty == false, requesterId == userId else {
            throw Failure(kind: .auth, message: "Sign in to the original voice room.")
        }
        let data = try await postRaw(
            "/api/voice/transcribe",
            body: ["conversationId": conversationId, "requesterId": requesterId, "audioBase64": audioBase64],
            timeoutCap: 60, rejectsRedirects: true)
        return try decoder.decode(WireVoiceTranscriptResult.self, from: data)
    }

    /// POST /api/messages/{id}/viewed {userId} - consume a view-once
    /// attachment. Idempotent: the FIRST non-sender open stamps
    /// viewedAt/viewedBy forever; the {message} back is authoritative.
    public func markViewed(messageId: String, userId: String) async throws -> WireViewOnceReceipt {
        let data = try await postRaw("/api/messages/\(messageId)/viewed", body: ["userId": userId, "grantVersion": 1])
        return try decoder.decode(WireViewOnceReceipt.self, from: data)
    }

    func claimReviewedViewOnce(_ reviewed: WireChatMessage) async throws -> WireViewOnceReceipt {
        let marker = "/api/messages/\(reviewed.id)/view-once"
        guard baseURL.scheme?.lowercased() == "https", reviewed.viewOnce == true,
              reviewed.imagePath == marker, authToken?.isEmpty == false,
              !reviewed.id.hasPrefix("local_") else {
            throw Failure(kind: .validation, message: "This one-time photo is unavailable.")
        }
        let scope: [String: Any] = ["roomId": reviewed.conversationId, "messageId": reviewed.id,
            "parentId": reviewed.parentId.map { $0 as Any } ?? NSNull()]
        let raw = try await postRaw("/api/messages/\(q(reviewed.id))/viewed",
            body: ["userId": userId, "grantVersion": 2, "review": scope], rejectsRedirects: true)
        let envelope = try JSONSerialization.jsonObject(with: raw) as? [String: Any]
        let proof = envelope?["openScope"] as? [String: Any]
        let result = try decoder.decode(WireViewOnceReceipt.self, from: raw)
        guard let proof, proof["version"] as? Int == 2, proof["viewerId"] as? String == userId,
              proof["roomId"] as? String == reviewed.conversationId, proof["messageId"] as? String == reviewed.id,
              (reviewed.parentId == nil ? proof["parentId"] is NSNull : proof["parentId"] as? String == reviewed.parentId),
              result.message.id == reviewed.id, result.message.conversationId == reviewed.conversationId,
              result.message.parentId == reviewed.parentId, result.message.imagePath == marker,
              result.message.senderId == reviewed.senderId, result.message.viewOnce == true,
              let consumed = result.consumed, result.openURL == nil, envelope?["grantToken"] != nil else {
            throw Failure(kind: .validation, message: "The one-time photo receipt did not match this thread.")
        }
        guard consumed ? (
            result.grantToken?.range(of: #"^[a-f0-9]{48}$"#, options: .regularExpression) != nil &&
            result.message.viewedBy == userId && PulseFormat.date(result.message.viewedAt) != nil
        ) : result.grantToken == nil else {
            throw Failure(kind: .validation, message: "The one-time grant was not confirmed.")
        }
        return result
    }

    func downloadReviewedViewOnce(_ reviewed: WireChatMessage, grant: String) async throws -> Data {
        let validID = #"^[A-Za-z0-9_-]{1,128}$"#
        guard grant.range(of: #"^[a-f0-9]{48}$"#, options: .regularExpression) != nil,
              reviewed.id.range(of: validID, options: .regularExpression) != nil,
              reviewed.conversationId.range(of: validID, options: .regularExpression) != nil,
              reviewed.parentId.map({ $0.range(of: validID, options: .regularExpression) != nil }) ?? true,
              baseURL.scheme?.lowercased() == "https", let token = authToken, !token.isEmpty else {
            throw Failure(kind: .validation, message: "The one-time photo address was not confirmed.")
        }
        let base = baseURL.absoluteString.hasSuffix("/") ? String(baseURL.absoluteString.dropLast()) : baseURL.absoluteString
        let query = "?reviewed=2&roomId=\(reviewed.conversationId)" + (reviewed.parentId.map { "&parentId=" + $0 } ?? "")
        guard let address = URL(string: base + "/api/v2/one-time-photos/" + reviewed.id + query) else {
            throw Failure(kind: .validation, message: "The one-time photo address was not confirmed.")
        }
        return try await downloadProtectedPhoto(address, token: token, oneTimeGrant: grant) { response in
            response.value(forHTTPHeaderField: "X-Anuxeve-Once-Version") == "2" &&
            response.value(forHTTPHeaderField: "X-Anuxeve-Once-Room") == reviewed.conversationId &&
            response.value(forHTTPHeaderField: "X-Anuxeve-Once-Message") == reviewed.id &&
            response.value(forHTTPHeaderField: "X-Anuxeve-Once-Parent") == reviewed.parentId
        }
    }

    /// POST /api/conversations/{id}/poll {senderId, question, options} -
    /// single-choice poll message (2–6 non-blank options server-gated).
    /// → 201 { message } with message.poll populated.
    public func createPoll(
        conversationId: String,
        senderId: String,
        question: String,
        options: [String]
    ) async throws -> WireChatMessage {
        let data = try await postRaw(
            "/api/conversations/\(conversationId)/poll",
            body: ["senderId": senderId, "question": question, "options": options]
        )
        return try WireMessageEnvelope.extract(from: data)
    }

    /// POST /api/polls/{id}/vote {userId, optionId} - single-choice vote
    /// (server moves the vote on revote; closed polls answer 400).
    /// → { message } with the fresh tally.
    public func votePoll(pollId: String, userId: String, optionId: String) async throws -> WireChatMessage {
        guard userId == self.userId else { throw Failure(kind: .forbidden, message: "The poll account changed.") }
        let data = try await postRaw("/api/polls/\(pollId)/vote", body: ["userId": userId, "optionId": optionId])
        let message = try WireMessageEnvelope.extract(from: data)
        guard message.deletedAt == nil, message.poll?.id == pollId, message.poll?.pickFor(userId) == optionId else {
            throw Failure(kind: .validation, message: "Your vote was not confirmed.")
        }
        return message
    }

    /// Close acknowledgement must actually freeze this poll, not merely return HTTP 200.
    public func closePoll(pollId: String, userId: String) async throws -> WireChatMessage {
        guard userId == self.userId else { throw Failure(kind: .forbidden, message: "The poll account changed.") }
        let data = try await postRaw("/api/polls/\(pollId)/close", body: ["userId": userId])
        let message = try WireMessageEnvelope.extract(from: data)
        guard message.deletedAt == nil, message.senderId == userId, message.poll?.id == pollId, message.poll?.closed == true else {
            throw Failure(kind: .validation, message: "Poll closure was not confirmed.")
        }
        return message
    }

    func mutateReviewedPoll(_ reviewed: WireChatMessage, option: String?) async throws -> WireChatMessage {
        guard let poll = reviewed.poll, poll.id == reviewed.id, !reviewed.id.hasPrefix("local_") else {
            throw Failure(kind: .validation, message: "Poll unavailable.")
        }
        let review: [String: Any] = ["version": 1, "roomId": reviewed.conversationId, "messageId": reviewed.id,
            "parentId": reviewed.parentId.map { $0 as Any } ?? NSNull(),
            "topicId": reviewed.topicId.map { $0 as Any } ?? NSNull()]
        var body: [String: Any] = ["userId": userId, "review": review]
        if let option { body["optionId"] = option }
        let action = option == nil ? "close" : "vote"
        let raw = try await postRaw("/api/polls/\(q(poll.id))/\(action)", body: body, rejectsRedirects: true)
        struct Scope: Decodable {
            let version: Int
            let ownerId, roomId, messageId, action: String
            let parentId, topicId, optionId: String?
            let messageRevision: Int64
        }
        struct Envelope: Decodable { let pollScope: Scope }
        let proof = try decoder.decode(Envelope.self, from: raw).pollScope
        let envelope = try JSONSerialization.jsonObject(with: raw) as? [String: Any]
        let shape = envelope?["pollScope"] as? [String: Any]
        guard shape?["parentId"] != nil, shape?["topicId"] != nil, shape?["optionId"] != nil,
              proof.version == 1, proof.ownerId == userId, proof.roomId == reviewed.conversationId,
              proof.messageId == reviewed.id, proof.parentId == reviewed.parentId, proof.topicId == reviewed.topicId,
              proof.action == action, proof.optionId == option, proof.messageRevision >= 0 else {
            throw Failure(kind: .validation, message: "The updated poll did not match this thread or topic.")
        }
        return try WireMessageEnvelope.extract(from: raw)
    }

    /// POST /api/messages/{id}/unfurl {userId} - attach an Open-Graph
    /// preview. → { message: ChatMessage | null } - null is VALID (nothing
    /// link-ish / host unreachable), hence the lenient extract. The link
    /// arrives for everyone else via the link:preview relay envelope.
    public func unfurl(messageId: String, userId: String) async throws -> WireChatMessage? {
        let data = try await postRaw("/api/messages/\(messageId)/unfurl", body: ["userId": userId])
        return WireMessageEnvelope.extractOptional(from: data)
    }

    /// One newest-first saved window. Empty pages may still have continuation.
    public func savedPage(userId: String, cursor: String? = nil) async throws -> WireSavedPage {
        struct Scope: Decodable {
            let savedPageScopeVersion: Int
            let savedContentPolicyVersion: Int
            let ownerId: String
            let requestCursor: String
        }
        guard userId == self.userId, authToken?.isEmpty == false else { throw CancellationError() }
        let path = "/api/users/\(q(userId))/saved?limit=100" + (cursor.map { "&cursor=\(q($0))" } ?? "")
        var request = URLRequest(url: url(path), cachePolicy: .reloadIgnoringLocalCacheData)
        request.setValue("no-cache, no-store", forHTTPHeaderField: "Cache-Control")
        let data = try await send(request, rejectsRedirects: true)
        let scope = try decoder.decode(Scope.self, from: data)
        guard scope.savedPageScopeVersion == 1, scope.savedContentPolicyVersion == 1,
              scope.ownerId == userId, scope.requestCursor == (cursor ?? "") else {
            throw Failure(kind: .validation, message: "Saved page did not match this request.")
        }
        let page = try decoder.decode(WireSavedPage.self, from: data)
        try validateFeedPage(version: page.feedPageVersion, more: page.hasMore, next: page.nextCursor, cursor: cursor)
        guard page.items != nil else { throw Failure(kind: .validation, message: "Saved results are missing.") }
        guard let rows = page.items, rows.count <= 100, Set(rows.map { $0.message.id }).count == rows.count,
              rows.allSatisfy({ $0.message.canUseSavedLibrary && !$0.message.id.isEmpty && !$0.message.conversationId.isEmpty && $0.message.conversationId == $0.conversation.id && PulseFormat.date($0.savedAt) != nil &&
                  ($0.revision == nil || WireSavedStateReceipt.validRevision($0.revision!)) }) else {
            throw Failure(kind: .validation, message: "Invalid saved page identities.")
        }
        try Task.checkCancellation()
        return page
    }

    /// Legacy first-page adapter; production library views use savedPage.
    public func savedLibrary(userId: String) async throws -> [WireSavedItem] {
        try await savedPage(userId: userId).items ?? []
    }

    private func validTopic(_ topic: WireTopic) -> Bool {
        !topic.id.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty &&
        topic.id.utf8.count <= 128 && !topic.id.hasPrefix("local_") &&
        !topic.name.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty
    }

    /// Only a complete signed rail can replace the current cache.
    public func topics(conversationId: String, userId: String) async throws -> [WireTopic] {
        struct TopicPage: Decodable {
            let topics: [WireTopic]
            let historyScopeVersion: Int?
            let complete: Bool?
        }
        guard userId == self.userId else { throw CancellationError() }
        let data = try await signedRoomRead("/api/conversations/\(q(conversationId))/topics?userId=\(q(userId))", conversationId: conversationId)
        let page = try decoder.decode(TopicPage.self, from: data)
        guard page.historyScopeVersion == nil || page.complete == true,
              page.topics.allSatisfy(validTopic),
              Set(page.topics.map(\.id)).count == page.topics.count else {
            throw Failure(kind: .validation, message: "A complete topic list was not confirmed.")
        }
        return page.topics
    }

    public func createTopic(conversationId: String, userId: String, name: String, emoji: String?) async throws -> WireTopic {
        guard userId == self.userId, authToken?.isEmpty == false else { throw CancellationError() }
        var body: [String: Any] = ["userId": userId, "name": name]
        if let emoji { body["emoji"] = emoji }
        let data = try await postRaw("/api/conversations/\(q(conversationId))/topics", body: body, rejectsRedirects: true)
        _ = try confirmRoomReadScope(data, conversationId: conversationId)
        let topic = try WireTopicEnvelope.extract(from: data)
        guard validTopic(topic) else { throw Failure(kind: .validation, message: "Topic creation was not confirmed.") }
        return topic
    }

    /// A retired topic's messages stay in General. Only explicit success may
    /// remove the reviewed topic from the locally cached rail.
    public func retireTopic(conversationId: String, topicId: String, userId: String) async throws {
        struct Receipt: Decodable { let topicId: String; let ok: Bool }
        guard userId == self.userId, authToken?.isEmpty == false else { throw CancellationError() }
        var request = URLRequest(url: url("/api/topics/\(q(topicId))?userId=\(q(userId))&conversationId=\(q(conversationId))"),
                                 cachePolicy: .reloadIgnoringLocalCacheData)
        request.httpMethod = "DELETE"
        let data = try await send(request, rejectsRedirects: true)
        let scoped = try confirmRoomReadScope(data, conversationId: conversationId)
        let receipt = try decoder.decode(Receipt.self, from: data)
        guard scoped, receipt.ok, receipt.topicId == topicId else {
            throw Failure(kind: .validation, message: "Topic removal was not confirmed.")
        }
    }

    // calls (W3-b - Wave 3 native calls)

    /// Recent call history is a complete bounded window, not a full archive.
    public func callHistory(userId: String) async throws -> [WireCallLogItem] {
        struct Window: Decodable {
            let ownerId: String?
            let callHistoryVersion: Int?
            let completeWindow: Bool?
            let items: [WireCallLogItem]
        }
        guard userId == self.userId, authToken?.isEmpty == false else { throw CancellationError() }
        var request = URLRequest(url: url("/api/calls?userId=\(q(userId))"), cachePolicy: .reloadIgnoringLocalCacheData)
        request.setValue("no-cache, no-store", forHTTPHeaderField: "Cache-Control")
        let data = try await send(request, rejectsRedirects: true)
        let raw = try JSONSerialization.jsonObject(with: data) as? [String: Any]
        let page = try decoder.decode(Window.self, from: data)
        let scoped = raw?.keys.contains("ownerId") == true || raw?.keys.contains("callHistoryVersion") == true
        guard page.items.count <= 50,
              !scoped || (page.callHistoryVersion == 1 && page.completeWindow == true && page.ownerId == userId),
              Set(page.items.map(\.id)).count == page.items.count,
              page.items.allSatisfy({ row in
                  let outgoing = row.callerId == userId
                  let peer = outgoing ? row.calleeId : row.callerId
                  return !row.id.isEmpty && !row.conversationId.isEmpty && row.callerId != row.calleeId &&
                      (outgoing || row.calleeId == userId) && !peer.isEmpty && row.outgoing == outgoing &&
                      ((!scoped && row.peer == nil) || row.peer?.id == peer) &&
                      ["voice", "video"].contains(row.kind ?? "voice") &&
                      ["completed", "missed", "declined"].contains(row.status) &&
                      (row.durationSec ?? 0) >= 0 && PulseFormat.date(row.startedAt) != nil
              }) else {
            throw Failure(kind: .validation, message: "A complete recent call history was not confirmed for this account.")
        }
        return page.items
    }

    struct GroupCallHistoryEntry: Decodable, Identifiable, Sendable {
        let id: String
        let roomId: String
        let name: String
        let kind: String
        let joinedAt: String

        var joinedDate: Date? {
            let formatter = ISO8601DateFormatter()
            formatter.formatOptions = [.withInternetDateTime, .withFractionalSeconds]
            return formatter.date(from: joinedAt) ?? ISO8601DateFormatter().date(from: joinedAt)
        }
    }

    struct GroupCallHistoryPage: Decodable, Sendable {
        let ownerId: String
        let version: Int
        let items: [GroupCallHistoryEntry]
        let nextCursor: String?
    }

    func groupCallHistory(before: String?) async throws -> GroupCallHistoryPage {
        guard !userId.isEmpty, authToken?.isEmpty == false else {
            throw Failure(kind: .validation, message: "Group call history requires a signed-in account.")
        }
        let path = "/api/v2/calls/groups?userId=" + q(userId) + (before.map { "&before=" + q($0) } ?? "")
        var request = URLRequest(url: url(path))
        request.cachePolicy = .reloadIgnoringLocalCacheData
        let bytes = try await send(request, rejectsRedirects: true)
        let page = try decoder.decode(GroupCallHistoryPage.self, from: bytes)
        guard page.ownerId == userId, page.version == 1, page.items.count <= 25,
              Set(page.items.map(\.id)).count == page.items.count,
              page.items.allSatisfy({ row in
                  row.id.range(of: #"^gcall_[0-9a-f]{32}$"#, options: .regularExpression) != nil &&
                  row.roomId.range(of: #"^g_[A-Za-z0-9_-]{1,126}$"#, options: .regularExpression) != nil &&
                  !row.name.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty &&
                  (row.kind == "voice" || row.kind == "video") && row.joinedDate != nil
              }),
              page.nextCursor.map({ cursor in
                  guard let last = page.items.last else { return false }
                  return page.items.count == 25 && cursor != before && cursor.hasSuffix("." + last.id) &&
                      cursor.range(of: #"^[0-9]{1,19}[.]gcall_[0-9a-f]{32}$"#, options: .regularExpression) != nil
              }) ?? true else {
            throw Failure(kind: .validation, message: "Group call history was not confirmed for this account.")
        }
        return page
    }

    /// POST /api/calls { userId, conversationId, peerId, kind, status,
    /// durationSec? } → 201 { item }. Single-writer rule: the CALLER's client
    /// writes every terminal row (completed | missed | declined) exactly once;
    /// the callee never writes. Offline failures queue in PulseStore
    /// (callLogQueue) and flush on socket reconnect / app start.
    public func createCallLogRow(_ body: [String: Any]) async throws -> WireCallLogItem {
        let data = try await postRaw("/api/calls", body: body)
        return try WireCallLogEnvelope.extract(from: data)
    }

    // 3-d - push registration + group calls

    public struct PushQuietHours: Decodable, Equatable, Sendable {
        public let startMinute: Int
        public let endMinute: Int
        public let timeZone: String
    }

    public struct PushMessageSound: Decodable, Equatable, Sendable {
        public let enabled: Bool
        public let pack: String
    }

    public struct PushRegistrationReceipt: Sendable {
        public let quietPolicyConfirmed: Bool
        public let messageSoundPolicyConfirmed: Bool
    }

    /// POST /api/push/register { userId, platform: 'ios', token } → { ok, id }.
    /// Upsert keyed by the unique token - re-registrations rebind the user.
    public func registerPushToken(userId: String, platform: String, token: String,
                                   apnsEnvironment: String? = nil, quietHours: PushQuietHours? = nil,
                                   messageSound: PushMessageSound? = nil) async throws -> PushRegistrationReceipt {
        struct Registration: Decodable {
            let ok:Bool
            let registrationVersion:Int?
            let registrationNonce:String?,ownerId:String?,platform:String?,apnsEnvironment:String?
            let readStateHints:Int?
            let quietHours:PushQuietHours?
            let deviceMessageSound:Bool?
            let appliedMessageSound:PushMessageSound?
        }
        guard self.userId==userId,!userId.isEmpty,authToken?.isEmpty==false else{
            throw Failure(kind:.auth,message:"Register this device from your signed-in account.")
        }
        let nonce=UUID().uuidString.lowercased()
        var body: [String: Any] = [
            "userId": userId,
            "platform": platform,
            "readStateHints": 1,
            "token": token,
        ]
        if let apnsEnvironment, !apnsEnvironment.isEmpty {
            body["apnsEnvironment"] = apnsEnvironment
        }
        if let quietHours {
            body["quietHours"] = [
                "startMinute": quietHours.startMinute, "endMinute": quietHours.endMinute,
                "timeZone": quietHours.timeZone
            ] as [String: Any]
        }
        if let messageSound {
            body["messageSound"] = ["enabled": messageSound.enabled, "pack": messageSound.pack] as [String: Any]
        }
        let response=try await postRaw("/api/push/register?registrationNonce=\(nonce)",body:body,rejectsRedirects:true)
        try Task.checkCancellation()
        let receipt=try decoder.decode(Registration.self,from:response)
        let unavailable=Failure(kind:.validation,message:"The gateway didn’t confirm this device policy.")
        guard receipt.ok else{throw unavailable}
        let object=try JSONSerialization.jsonObject(with:response) as? [String:Any]
        guard object?["registrationVersion"] != nil || object?["registrationNonce"] != nil else{
            // Older gateways acknowledge the token, not the exact device policy.
            return .init(quietPolicyConfirmed: false, messageSoundPolicyConfirmed: false)
        }
        guard receipt.registrationVersion==1,receipt.registrationNonce==nonce,receipt.ownerId==userId,
              receipt.platform==platform,receipt.apnsEnvironment==(apnsEnvironment ?? ""),
              receipt.readStateHints==1,object?["quietHours"] != nil,receipt.quietHours==quietHours,let supported=receipt.deviceMessageSound else{
            throw unavailable
        }
        if supported{
            guard let messageSound,receipt.appliedMessageSound==messageSound else{throw unavailable}
        }else if receipt.appliedMessageSound != nil{throw unavailable}
        return .init(quietPolicyConfirmed: true, messageSoundPolicyConfirmed: supported)
    }

    /// DELETE /api/push/register { token } → { ok } (idempotent server-side).
    public func unregisterPushToken(token: String) async throws {
        guard !userId.isEmpty,authToken?.isEmpty==false else {
            throw Failure(kind:.auth,message:"This device registration has no signed-in account.")
        }
        try await deleteEmpty("/api/push/register",body:["token":token],rejectsRedirects:true)
    }

    /// POST /api/conversations/{id}/calls/ring { userId, kind } - after the
    /// socket gcall:join: rings ONLINE members through the relay (gcall:ring)
    /// and pushes OFFLINE ones (APNs/FCM fanout). Fire-and-forget upstream;
    /// failures surface the honest ring toast.
    public func ringGroupCall(conversationId: String, userId: String, kind: CallKind, callId: String) async throws {
        _ = try await postRaw("/api/conversations/\(q(conversationId))/calls/ring", body: [
            "userId": userId,
            "kind": kind.rawValue,
            "callId": callId,
        ])
    }

    /// Viewer-bound ongoing-call receipt. Transport failure is not an empty roster.
    public func groupCallState(conversationId: String) async throws -> PulseGroupCallStateSnapshot {
        struct Receipt: Decodable {
            let callStateVersion: Int; let conversationId: String; let userId: String
            let callId: String; let kind: String; let startedAt: Int64?
            let members: [PulseGroupCallMember]
        }
        let receipt: Receipt = try await get("/api/group-call-state?conversationId=\(q(conversationId))&userId=\(q(userId))")
        guard receipt.callStateVersion == 1, receipt.conversationId == conversationId, receipt.userId == userId,
              ["voice", "video"].contains(receipt.kind), receipt.members.count <= 8,
              receipt.members.allSatisfy({ !$0.id.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty }),
              Set(receipt.members.map(\.id)).count == receipt.members.count,
              receipt.members.isEmpty == receipt.callId.isEmpty,
              receipt.members.isEmpty || (!receipt.callId.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty && (receipt.startedAt ?? -1) >= 0) else {
            throw Failure(kind: .validation, message: "Call state did not match this viewer and conversation.")
        }
        return PulseGroupCallStateSnapshot(callId: receipt.callId.isEmpty ? nil : receipt.callId, kind: receipt.kind,
            startedAtMs: receipt.startedAt, members: receipt.members)
    }

    // The Go gateway uses an account-bound, room-scoped transport; legacy
    // Socket.IO and its HTTP probe keep their original endpoints.
    func goRoomCommand(room: String, attempt: String, instance: String?, name: String, order: Int,
                       fields: [String: Any]) async throws -> GoRoomAck {
        guard authToken?.isEmpty == false else { throw Failure(kind: .auth, message: "Sign in again.") }
        var body = fields
        body["attempt"] = attempt; body["event"] = name; body["order"] = order
        if let instance { body["instance"] = instance }
        let data = try await postRaw("/api/v2/native-rooms/\(q(room))/intent", body: body, rejectsRedirects: true)
        guard let ack = try? decoder.decode(GoRoomAck.self, from: data), ack.version == 1,
              ack.voicePlaneVersion == nil || ack.voicePlaneVersion == 1,
              ack.stageHostReviewVersion == nil || ack.stageHostReviewVersion == 1,
              ack.stageRetired != true || (name == "stage:join" && instance != nil &&
                  fields["restore"] as? Bool == true && ack.stageHostReviewVersion == 1),
              ack.ownerId == userId,
              ack.conversationId == room, ack.attempt == attempt, ack.event == name, ack.order == order,
              ack.instance.range(of: #"^[a-f0-9]{32}$"#, options: .regularExpression) != nil,
              instance == nil || instance == ack.instance else {
            throw Failure(kind: .server, message: "The live room did not confirm this action.")
        }
        return ack
    }

    func goRoomFeed(room: String, attempt: String, instance: String, after: Int, revision: Int, skipBacklog: Bool) async throws -> GoRoomPage {
        let page: GoRoomPage = try await signedFreshRead("/api/v2/native-rooms/\(q(room))/feed" +
            "?attempt=\(q(attempt))&instance=\(q(instance))&after=\(after)&revision=\(revision)" +
            (skipBacklog ? "&fresh=1" : ""))
        guard page.confirmed(owner: userId, room: room, join: attempt, process: instance, after: after, since: revision) else {
            throw Failure(kind: .server, message: "This live room update was not confirmed.")
        }
        return page
    }

    private func goGroupPath(_ room: String, _ action: String) -> String {
        "/api/v2/native-group-calls/\(q(room))/\(action)"
    }

    func goGroupState(room: String) async throws -> GoGroupState {
        let result: GoGroupStateReceipt = try await signedFreshRead(goGroupPath(room, "state"))
        guard result.ownerId == userId, result.version == 1, result.state.confirmed(room: room) else {
            throw Failure(kind: .validation, message: "Group call state was not confirmed.")
        }
        return result.state
    }

    func goGroupSend(room: String, event: String, call: String, attempt: String, body: [String: Any]) async throws -> GoGroupSignalReceipt {
        let data = try await postRaw(goGroupPath(room, "signals"), body: body, rejectsRedirects: true)
        let result = try decoder.decode(GoGroupSignalReceipt.self, from: data)
        guard result.ownerId == userId, result.version == 1, result.conversationId == room,
              result.joinAttemptId == attempt, result.event == event, result.accepted,
              (event == "gcall:join" ? (result.state?.confirmed(room: room) == true && result.callId == result.state?.callId)
                : (result.callId == call && result.state == nil)) else {
            throw Failure(kind: .validation, message: "Group call signal was not confirmed.")
        }
        return result
    }

    func goGroupRing(room: String, call: String, attempt: String) async throws {
        let data = try await postRaw(goGroupPath(room, "ring"), body: ["callId": call, "joinAttemptId": attempt], rejectsRedirects: true)
        let result = try decoder.decode(GoGroupSignalReceipt.self, from: data)
        guard result.ownerId == userId, result.version == 1, result.conversationId == room,
              result.joinAttemptId == attempt, result.callId == call, result.accepted else {
            throw Failure(kind: .validation, message: "Group call ring was not confirmed.")
        }
    }

    func goGroupFeed(room: String, call: String, attempt: String, after: Int64) async throws -> GoGroupFeed {
        let result: GoGroupFeed = try await signedFreshRead(goGroupPath(room, "feed") +
            "?callId=\(q(call))&joinAttemptId=\(q(attempt))&after=\(after)")
        let state = result.state
        guard result.ownerId == userId, result.version == 1, result.joinAttemptId == attempt,
              result.requestedAfter == nil || result.requestedAfter == after, state.confirmed(room: room), state.callId == call,
              state.members.contains(where: { $0.id == userId && $0.participantVersion == attempt }),
              result.signals.count <= 64, !result.hasMore || result.signals.count == 64 else {
            throw Failure(kind: .validation, message: "Group call feed identity was not confirmed.")
        }
        let roster = Dictionary(uniqueKeysWithValues: state.members.compactMap { member -> (String, String)? in
            guard let version = member.participantVersion else { return nil }
            return (member.id, version)
        })
        var cursor = after
        for signal in result.signals {
            let p = signal.payload
            guard signal.seq > cursor, p.to == userId, p.from != userId,
                  p.callId == call, p.conversationId == room, p.recipientVersion == attempt,
                  roster[p.from] == p.senderVersion, p.kind == state.kind,
                  ["gcall:offer", "gcall:answer", "gcall:ice"].contains(signal.event),
                  (signal.event == "gcall:ice" ? (p.candidate?.hasPrefix("candidate:") == true) : (p.sdp?.hasPrefix("v=0") == true)) else {
                throw Failure(kind: .validation, message: "Group call signal scope was not confirmed.")
            }
            cursor = signal.seq
        }
        guard result.nextCursor == cursor else {
            throw Failure(kind: .validation, message: "Group call cursor was not confirmed.")
        }
        return result
    }

    func goGroupRings() async throws -> GoGroupRings {
        let result: GoGroupRings = try await signedFreshRead("/api/v2/native-group-calls/rings")
        guard result.ownerId == userId, result.version == 1, result.rings.count <= 20,
              Set(result.rings.map(\.callId)).count == result.rings.count,
              result.rings.allSatisfy({ $0.conversationId.hasPrefix("g_") && GoGroupState.identity($0.callId) &&
                  ["voice", "video"].contains($0.kind) && !$0.caller.id.isEmpty && $0.caller.id != userId &&
                  PulseFormat.date($0.expiresAt) != nil }) else {
            throw Failure(kind: .validation, message: "Group call rings were not confirmed.")
        }
        return result
    }

    // Wave 7 - collaboration & hub (F-RO / F-HB)

    private func q(_ id: String) -> String {
        id.addingPercentEncoding(withAllowedCharacters: CharacterSet(charactersIn:
            "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-._~")) ?? id
    }

    private func envelope<T: Decodable>(_ type: T.Type, from data: Data) throws -> T {
        try decoder.decode(T.self, from: data)
    }

    // MARK: red packets

    /// POST /api/redpackets { userId, conversationId, total, count, note? } → { message, packet }.
    public func createRedPacket(conversationId: String, total: Int, count: Int, note: String?) async throws -> WireRedPacketCreateResult {
        // Section 10 item 13: journaled packet identity - a lost ACK replays
        // the SAME clientId so the wallet can never be debited twice.
        var packetPayload: [String: String] = ["total": String(total), "count": String(count)]
        if let note { packetPayload["note"] = note }
        let intent = await PulseSection8Journal.shared.enqueue(owner: userId, kind: "redpacket-create", targetId: conversationId, payload: packetPayload)
        do {
            let result = try await createRedPacketCore(conversationId: conversationId, total: total, count: count, note: note, clientId: intent.clientId)
            await PulseSection8Journal.shared.confirm(owner: userId, clientId: intent.clientId)
            return result
        } catch let failure as Failure where failure.kind == .notFound || failure.kind == .forbidden || failure.kind == .validation {
            await PulseSection8Journal.shared.confirm(owner: userId, clientId: intent.clientId) // permanent refusal
            throw failure
        }
    }

    /// Core send with an EXPLICIT identity (the replay path passes the
    /// journaled clientId; nil keeps the legacy identity-less call).
    func createRedPacketCore(conversationId: String, total: Int, count: Int, note: String?, clientId: String?) async throws -> WireRedPacketCreateResult {
        var body: [String: Any] = ["userId": userId, "conversationId": conversationId, "total": total, "count": count]
        if let note, !note.isEmpty { body["note"] = note }
        if let clientId { body["clientId"] = clientId }
        let data = try await postRaw("/api/redpackets", body: body)
        return try envelope(WireRedPacketCreateResult.self, from: data)
    }

    /// GET /api/redpackets/{id}?userId= - lazy refund settles on first read after expiry.
    public func redPacketDetail(_ packetId: String) async throws -> WireRedPacketDetail {
        try await get("/api/redpackets/\(q(packetId))?userId=\(q(userId))")
    }

    /// POST /api/redpackets/{id}/grab { userId } - atomic (409s surface verbatim).
    public func grabRedPacket(_ packetId: String) async throws -> WireRedPacketGrabResult {
        let data = try await postRaw("/api/redpackets/\(q(packetId))/grab", body: ["userId": userId])
        let result = try envelope(WireRedPacketGrabResult.self, from: data)
        guard (1...2_147_483_647).contains(result.amount), let grabbed = result.grabbed, let count = result.count,
              count > 0, grabbed > 0, grabbed <= count else {
            throw Failure(kind: .server, message: "Red packet payout was not confirmed. Refresh before retrying.")
        }
        return result
    }

    // MARK: whiteboard

    private func nativeStroke(_ id: String) -> Bool {
        id.range(of: #"^ws_[0-9a-f]{32}$"#, options: .regularExpression) != nil
    }

    private struct BoardProof: Decodable {
        let boardReceiptVersion: Int
        let ownerId: String
        let conversationId: String
        let resetAt: Int64?
        let previousResetAt: Int64?
        let previousVersion: Int64?
    }

    private func verifyBoardReceipt(_ bytes: Data, room: String) throws -> BoardProof {
        let proof = try decoder.decode(BoardProof.self, from: bytes)
        guard proof.boardReceiptVersion == 1, proof.ownerId == userId, proof.conversationId == room else {
            throw Failure(kind: .validation, message: "The signed board receipt did not match.")
        }
        return proof
    }

    func whiteboardSnapshot(conversationId: String, previous: WireWhiteboardPage? = nil) async throws -> WireWhiteboardPage {
        var first: WireWhiteboardPage?
        var cursor: String?
        var rows: [WireWhiteboardStroke] = []
        var seen = Set<String>()
        var ids = Set<String>()
        for _ in 0..<82 {
            try Task.checkCancellation()
            let page = try await whiteboardPage(conversationId: conversationId, limit: 50, cursor: cursor,
                knownVersion: cursor == nil ? previous?.boardVersion : nil)
            if page.unchanged == true {
                guard cursor == nil, var previous, let priorVersion = previous.boardVersion,
                      page.boardVersion == priorVersion, page.resetAt == previous.resetAt,
                      page.strokes?.isEmpty == true, page.hasMore != true else {
                    throw Failure(kind: .validation, message: "Invalid unchanged board receipt.")
                }
                previous.canDraw = page.canDraw; previous.canClear = page.canClear
                return previous
            }
            if first == nil { first = page }
            guard var initial = first, page.operationsVersion == 1, page.complete != false,
                  page.boardVersion == initial.boardVersion, page.resetAt == initial.resetAt,
                  page.canClear == initial.canClear, page.canDraw == initial.canDraw,
                  let strokes = page.strokes, strokes.count <= 50, rows.count + strokes.count <= 4_100,
                  strokes.allSatisfy({ ids.insert($0.id).inserted }) else {
                throw Failure(kind: .validation, message: "The whiteboard changed before its pages could be confirmed.")
            }
            rows += strokes
            if page.hasMore != true {
                initial.strokes = rows; initial.hasMore = false; initial.nextCursor = nil; initial.complete = true
                return initial
            }
            guard let next = page.nextCursor, !next.isEmpty, seen.insert(next).inserted else {
                throw Failure(kind: .validation, message: "Invalid whiteboard continuation.")
            }
            cursor = next
        }
        throw Failure(kind: .validation, message: "The whiteboard exceeds the supported snapshot size.")
    }

    /// GET /api/conversations/{id}/whiteboard?requesterId=&since= (since = epoch ms; nil = full).
    public func whiteboard(conversationId: String, since: Int64?) async throws -> WireWhiteboardPage {
        var path = "/api/conversations/\(q(conversationId))/whiteboard?requesterId=\(q(userId))"
        if let since { path += "&since=\(since)" }
        return try await get(path, rejectsRedirects: true)
    }

    /// POST /api/conversations/{id}/whiteboard { requesterId, strokes[] } → { ids, created, serverTime }.
    public func postWhiteboardStrokes(conversationId: String, strokes: [WireWhiteboardStrokePost]) async throws -> WireWhiteboardPostResult {
        let strokeArrays: [[String: Any]] = strokes.map { s in
            var row: [String: Any] = ["color": s.color, "width": s.width, "points": s.points]
            if let id = s.clientId { row["clientId"] = id }
            if let epoch = s.baseResetAt { row["baseResetAt"] = epoch }
            return row
        }
        let data = try await postRaw("/api/conversations/\(q(conversationId))/whiteboard",
            body: ["requesterId": userId, "strokes": strokeArrays], rejectsRedirects: true)
        let ack = try envelope(WireWhiteboardPostResult.self, from: data)
        if ack.clientIds != nil || ack.ids?.contains(where: nativeStroke) == true {
            let proof = try verifyBoardReceipt(data, room: conversationId)
            let requested = strokes.compactMap(\.clientId)
            guard requested.count == strokes.count, ack.clientIds == requested, let ids = ack.ids,
                  ids.count == strokes.count, Set(ids).count == ids.count, ids.allSatisfy(nativeStroke),
                  let reset = strokes.first?.baseResetAt, proof.resetAt == reset,
                  let created = ack.created, (0...ids.count).contains(created),
                  (ack.retiredClientIds ?? []).allSatisfy({ requested.contains($0) }) else {
                throw Failure(kind: .validation, message: "The confirmed strokes did not match the sent batch.")
            }
        }
        return ack
    }

    /// POST { action: 'undo' } - deletes only the caller's latest stroke.
    public func undoWhiteboardStroke(conversationId: String) async throws -> WireWhiteboardUndoResult {
        let data = try await postRaw("/api/conversations/\(q(conversationId))/whiteboard", body: ["action": "undo", "requesterId": userId], rejectsRedirects: true)
        return try envelope(WireWhiteboardUndoResult.self, from: data)
    }

    func undoReviewedWhiteboard(conversationId: String, stroke: String, resetAt: Int64) async throws {
        let data = try await postRaw("/api/conversations/\(q(conversationId))/whiteboard", body: [
            "action": "undo", "requesterId": userId, "expectedStrokeId": stroke, "expectedResetAt": resetAt
        ], rejectsRedirects: true)
        let proof = try verifyBoardReceipt(data, room: conversationId)
        let ack = try envelope(WireWhiteboardUndoResult.self, from: data)
        guard ack.success == true, ack.removedId == stroke, proof.resetAt == resetAt else {
            throw Failure(kind: .validation, message: "Undo did not confirm the selected stroke.")
        }
    }

    /// DELETE ?requesterId= - clear all + resetAt watermark.
    public func clearWhiteboard(conversationId: String, version: Int64? = nil, resetAt: Int64? = nil) async throws -> WireWhiteboardClearResult {
        var path = "/api/conversations/\(q(conversationId))/whiteboard?requesterId=\(q(userId))"
        if let version, let resetAt { path += "&expectedVersion=\(version)&expectedResetAt=\(resetAt)" }
        var request = URLRequest(url: url(path))
        request.httpMethod = "DELETE"
        let data = try await send(request, rejectsRedirects: true)
        let ack = try envelope(WireWhiteboardClearResult.self, from: data)
        if let version, let resetAt {
            let proof = try verifyBoardReceipt(data, room: conversationId)
            guard proof.previousVersion == version, proof.previousResetAt == resetAt,
                  ack.success == true, ack.reset == true, let epoch = ack.at, epoch > resetAt else {
                throw Failure(kind: .validation, message: "Clear did not confirm the reviewed board revision.")
            }
        }
        return ack
    }

    // MARK: kanban
    private func nativeKanbanCard(_ id: String) -> Bool {
        id.range(of: #"^kc_[a-f0-9]{32}$"#, options: .regularExpression) != nil
    }

    private func verifyKanbanRoster(_ page: WireKanbanPage) throws {
        if page.canEdit != nil || page.cards.contains(where: { nativeKanbanCard($0.id) }) {
            guard page.canEdit != nil, page.canModerate != nil, let roster = page.assignees, roster.count <= 250,
                  Set(roster.map(\.id)).count == roster.count, roster.allSatisfy({ !$0.id.isEmpty && !$0.name.isEmpty }) else {
                throw Failure(kind: .validation, message: "Invalid task board roster.")
            }
        }
    }

    /// GET /api/conversations/{id}/kanban?userId= → { cards }.
    public func kanbanBoard(conversationId: String) async throws -> WireKanbanPage {
        let page: WireKanbanPage = try await get("/api/conversations/\(q(conversationId))/kanban?userId=\(q(userId))", rejectsRedirects: true)
        guard page.boardReceiptVersion == 1, page.userId == userId, page.conversationId == conversationId,
              page.cards.count <= 500, Set(page.cards.map(\.id)).count == page.cards.count else {
            throw Failure(kind: .validation, message: "Complete board was not confirmed.")
        }
        for card in page.cards { try requireBoardCard(card, room: conversationId) }
        try verifyKanbanRoster(page)
        return page
    }

    /// POST /api/conversations/{id}/kanban { userId, title?, column?, assigneeId?, messageId? } → { card }.
    public func createKanbanCard(conversationId: String, title: String?, column: String?, assigneeId: String?, messageId: String?) async throws -> WireKanbanCard {
        let payload = ["title": title?.trimmingCharacters(in: .whitespacesAndNewlines) ?? "", "column": column ?? "",
            "assigneeId": assigneeId ?? "", "messageId": messageId ?? "", "_gateway": baseURL.absoluteString]
        guard authToken?.isEmpty == false,
              let intent = await PulseSection8Journal.shared.enqueueOrReuseKanban(owner: userId, room: conversationId, payload: payload) else {
            throw Failure(kind: .validation, message: "Could not save this task request.")
        }
        do {
            try Task.checkCancellation()
            let card = try await createKanbanCardCore(conversationId: conversationId, title: title, column: column,
                assigneeId: assigneeId, messageId: messageId, clientId: intent.clientId)
            try Task.checkCancellation()
            await PulseSection8Journal.shared.confirm(owner: userId, clientId: intent.clientId)
            return card
        } catch let failure as Failure where [400,403,404].contains(failure.status ?? 0) ||
            failure.status == 410 && failure.code == "kanban_creation_gone" && failure.receiptClientId == intent.clientId {
            try Task.checkCancellation()
            await PulseSection8Journal.shared.confirm(owner: userId, clientId: intent.clientId)
            throw failure
        }
    }

    /// Core send with an EXPLICIT identity (replay path passes the journaled id).
    func createKanbanCardCore(conversationId: String, title: String?, column: String?, assigneeId: String?, messageId: String?, clientId: String?) async throws -> WireKanbanCard {
        var body: [String: Any] = ["userId": userId]
        if let title { body["title"] = title }
        if let column { body["column"] = column }
        if let assigneeId { body["assigneeId"] = assigneeId }
        if let messageId { body["messageId"] = messageId }
        if let clientId { body["clientId"] = clientId }
        let data = try await postRaw("/api/conversations/\(q(conversationId))/kanban", body: body, rejectsRedirects: true)
        let card = try acceptedBoardCard(data, room: conversationId)
        let native = nativeKanbanCard(card.id)
        if native {
            let proof = try envelope(WireKanbanCardEnvelope.self, from: data)
            guard let clientId, proof.clientId == clientId, proof.reviewedSourceMessageId == (messageId ?? "") else {
                throw Failure(kind: .validation, message: "The task operation was not confirmed.")
            }
            if proof.replayed == true { return card }
        }
        guard card.createdById == userId, card.column == (column ?? "todo"), card.assigneeId == assigneeId,
              card.sourceMessageId == messageId || (native && card.sourceRevoked == true && card.sourceMessageId == nil),
              (title == nil && messageId != nil) || card.title == title?.trimmingCharacters(in: .whitespacesAndNewlines) else {
            throw Failure(kind: .validation, message: "Task creation was not confirmed.")
        }
        return card
    }

    /// Section 10 item 8: bounded board page (limit 1..200) - large boards
    /// load incrementally instead of failing at the 500-card snapshot.
    public func kanbanBoardPage(conversationId: String, limit: Int, cursor: String?) async throws -> WireKanbanPage {
        var path = "/api/conversations/\(q(conversationId))/kanban?userId=\(q(userId))&limit=\(limit)"
        if let cursor { path += "&cursor=\(q(cursor))" }
        let page: WireKanbanPage = try await get(path, rejectsRedirects: true)
        guard page.boardReceiptVersion == 1, page.userId == userId, page.conversationId == conversationId,
              page.cards.count <= limit, Set(page.cards.map(\.id)).count == page.cards.count else {
            throw Failure(kind: .validation, message: "Board page was not confirmed.")
        }
        for card in page.cards { try requireBoardCard(card, room: conversationId) }
        try verifyKanbanRoster(page)
        if page.hasMore == true && ((page.nextCursor ?? "").isEmpty || page.nextCursor == cursor) {
            throw Failure(kind: .server, message: "The gateway did not return a board cursor.")
        }
        return page
    }

    /// PATCH /api/kanban/{cardId} { userId, title?, column?, assigneeId?, position? } → { card }.
    public func updateKanbanCard(_ cardId: String, title: String?, column: String?, assigneeId: String?,
        clearAssignee: Bool, position: Int?, review: WireKanbanCard? = nil) async throws -> WireKanbanCard {
        var body: [String: Any] = ["userId": userId]
        if nativeKanbanCard(cardId) {
            guard let review, review.id == cardId, let room = review.conversationId, let revision = review.cardRevision else {
                throw Failure(kind: .validation, message: "Review the current task before editing.")
            }
            body["conversationId"] = room; body["expectedRevision"] = revision
        }
        if let title { body["title"] = title }
        if let column { body["column"] = column }
        if clearAssignee { body["assigneeId"] = NSNull() }
        else if let assigneeId { body["assigneeId"] = assigneeId }
        if let position { body["position"] = position }
        let data = try await patchRaw("/api/kanban/\(q(cardId))", body: body, rejectsRedirects: true)
        let card = try acceptedBoardCard(data, room: review?.conversationId)
        if let revision = review?.cardRevision, nativeKanbanCard(cardId) {
            let receipt = try envelope(WireKanbanCardEnvelope.self, from: data)
            guard receipt.previousRevision == revision, card.cardRevision == revision || card.cardRevision == revision + 1 else {
                throw Failure(kind: .validation, message: "The task revision was not confirmed.")
            }
        }
        guard card.id == cardId, title == nil || card.title == title?.trimmingCharacters(in: .whitespacesAndNewlines),
              column == nil || card.column == column, position == nil || card.position == position,
              clearAssignee ? card.assigneeId == nil : (assigneeId == nil || card.assigneeId == assigneeId) else {
            throw Failure(kind: .validation, message: "Task update was not confirmed.")
        }
        return card
    }

    /// DELETE /api/kanban/{cardId}?userId= - creator OR group admin.
    public func deleteKanbanCard(_ cardId: String, review: WireKanbanCard? = nil) async throws {
        var path = "/api/kanban/\(q(cardId))?userId=\(q(userId))"
        let native = nativeKanbanCard(cardId)
        if native {
            guard let review, review.id == cardId, let room = review.conversationId, let revision = review.cardRevision else {
                throw Failure(kind: .validation, message: "Review the current task before deleting.")
            }
            path += "&conversationId=\(q(room))&expectedRevision=\(revision)"
        }
        var request = URLRequest(url: url(path))
        request.httpMethod = "DELETE"
        let data = try await send(request, rejectsRedirects: true)
        struct Receipt: Decodable {
            let boardReceiptVersion: Int; let userId: String; let conversationId: String; let cardId: String
            let ok: Bool; let previousRevision: Int64?
        }
        let receipt = try decoder.decode(Receipt.self, from: data)
        guard receipt.boardReceiptVersion == 1, receipt.userId == userId, !receipt.conversationId.isEmpty, receipt.cardId == cardId, receipt.ok,
              !native || (receipt.conversationId == review?.conversationId && receipt.previousRevision == review?.cardRevision) else {
            throw Failure(kind: .validation, message: "Task deletion was not confirmed.")
        }
    }

    private func requireBoardCard(_ card: WireKanbanCard, room: String) throws {
        guard !card.id.isEmpty, card.conversationId == room, let title = card.title, !title.isEmpty, title.unicodeScalars.count <= 120,
              !nativeKanbanCard(card.id) || (card.cardRevision ?? 0)>0,
              ["todo", "doing", "done"].contains(card.column ?? ""), let position = card.position, (0...2_147_483_647).contains(position),
              card.createdAt.flatMap(PulseFormat.date) != nil, card.updatedAt.flatMap(PulseFormat.date) != nil else {
            throw Failure(kind: .validation, message: "Board card was not confirmed.")
        }
    }

    private func acceptedBoardCard(_ data: Data, room: String? = nil) throws -> WireKanbanCard {
        let receipt = try envelope(WireKanbanCardEnvelope.self, from: data)
        guard receipt.boardReceiptVersion == 1, receipt.userId == userId, !receipt.conversationId.isEmpty,
              room == nil || receipt.conversationId == room, let card = receipt.card else {
            throw Failure(kind: .validation, message: "Board action owner was not confirmed.")
        }
        try requireBoardCard(card, room: receipt.conversationId)
        return card
    }

    // MARK: events

    /// GET /api/conversations/{id}/events?userId= - upcoming asc then past desc, ≤50.
    private func isNativeCalendarRoom(_ id: String) -> Bool {
        id.range(of: #"^g_[A-Za-z0-9_-]{1,126}$"#, options: .regularExpression) != nil
    }
    private func isNativeCalendarEvent(_ id: String) -> Bool {
        id.range(of: #"^ge_[0-9a-f]{32}$"#, options: .regularExpression) != nil
    }

    private struct NativeCalendarRoomProof: Decodable {
        let calendarVersion: Int
        let ownerId: String
        let conversationId: String
        let clientId: String?
        struct Item: Decodable { let conversationId: String }
        let events: [Item]?
        let event: Item?
    }
    private func verifyCalendar(_ data: Data, room: String, operation: String? = nil) throws {
        guard isNativeCalendarRoom(room) else { return }
        let proof = try decoder.decode(NativeCalendarRoomProof.self, from: data)
        guard proof.calendarVersion == 1, proof.ownerId == userId, proof.conversationId == room,
              operation.map({ proof.clientId == $0 && proof.event?.conversationId == room })
                ?? (proof.events?.allSatisfy({ $0.conversationId == room }) == true) else {
            throw Failure(kind: .validation, message: "Calendar receipt did not match this signed-in group.")
        }
    }
    private func verifyNativeEventRoom(_ data: Data, eventId: String) throws {
        guard isNativeCalendarEvent(eventId) else { return }
        struct Proof: Decodable { let conversationId: String }
        let proof = try decoder.decode(Proof.self, from: data)
        guard isNativeCalendarRoom(proof.conversationId) else {
            throw Failure(kind: .validation, message: "The event's group was not confirmed.")
        }
    }
    private func loadCalendar(_ path: String, room: String, limit: Int, before: String?) async throws -> WireEventsPage {
        var request = URLRequest(url: url(path))
        request.cachePolicy = .reloadIgnoringLocalCacheData
        let bytes = try await send(request, rejectsRedirects: true)
        try verifyCalendar(bytes, room: room)
        let page = try decoder.decode(WireEventsPage.self, from: bytes)
        if (page.hasMore == true && ((page.nextCursor ?? "").isEmpty || page.nextCursor == before)) ||
            (isNativeCalendarRoom(room) && (page.events.count > limit ||
                Set(page.events.map(\.id)).count != page.events.count ||
                !page.events.allSatisfy({ isNativeCalendarEvent($0.id) && $0.startsAt.flatMap(PulseFormat.date) != nil }))) {
            throw Failure(kind: .server, message: "Invalid group calendar page.")
        }
        return page
    }
    public func events(conversationId: String) async throws -> WireEventsPage {
        try await loadCalendar("/api/conversations/\(q(conversationId))/events?userId=\(q(userId))",
            room: conversationId, limit: 50, before: nil)
    }

    /// POST /api/conversations/{id}/events { userId, title, startsAt, description?, location? } → { event }.
    public func createEvent(conversationId: String, title: String, startsAtIso: String, description: String?, location: String?) async throws -> WireGroupEvent {
        var body: [String: Any] = ["userId": userId, "title": title, "startsAt": startsAtIso]
        if let description { body["description"] = description }
        if let location { body["location"] = location }
        // Section 10 item 1: journaled event-creation identity.
        var eventPayload: [String: String] = ["title": title, "startsAtIso": startsAtIso]
        if let description { eventPayload["description"] = description }
        if let location { eventPayload["location"] = location }
        eventPayload["_gateway"] = baseURL.absoluteString
        guard authToken?.isEmpty == false,
              let intent = await PulseSection8Journal.shared.enqueueOrReuseEvent(owner: userId, room: conversationId, payload: eventPayload) else {
            throw Failure(kind: .validation, message: "Could not save this event request on the signed-in gateway.")
        }
        try Task.checkCancellation()
        do {
            let event = try await createEventCore(conversationId: conversationId, title: title, startsAtIso: startsAtIso,
                description: description, location: location, clientId: intent.clientId)
            try Task.checkCancellation()
            await PulseSection8Journal.shared.confirm(owner: userId, clientId: intent.clientId)
            return event
        } catch let failure as Failure where [400,403,404].contains(failure.status ?? 0) ||
            failure.status == 410 && failure.code == "calendar_creation_gone" && failure.receiptClientId == intent.clientId {
            try Task.checkCancellation()
            await PulseSection8Journal.shared.confirm(owner: userId, clientId: intent.clientId) // explicit refusal
            throw failure
        }
    }

    /// Core send with an EXPLICIT identity (replay path passes the journaled id).
    func createEventCore(conversationId: String, title: String, startsAtIso: String, description: String?, location: String?, clientId: String?) async throws -> WireGroupEvent {
        var body: [String: Any] = ["userId": userId, "title": title, "startsAt": startsAtIso]
        if let description { body["description"] = description }
        if let location { body["location"] = location }
        if let clientId { body["clientId"] = clientId }
        if isNativeCalendarRoom(conversationId) && clientId == nil {
            throw Failure(kind: .validation, message: "This native event is missing its saved request identity.")
        }
        let data = try await postRaw("/api/conversations/\(q(conversationId))/events", body: body, rejectsRedirects: true)
        try verifyCalendar(data, room: conversationId, operation: clientId)
        guard let event = try envelope(WireEventEnvelope.self, from: data).event,
              !event.id.isEmpty, (!isNativeCalendarRoom(conversationId) || isNativeCalendarEvent(event.id)), event.title == title.trimmingCharacters(in: .whitespacesAndNewlines), event.createdById == userId,
              let expected = PulseFormat.date(startsAtIso), event.startsAt.flatMap(PulseFormat.date) == expected else {
            throw Failure(kind: .validation, message: "Event creation was not confirmed.")
        }
        return event
    }

    /// Section 10 item 2: bounded event-history page (limit 1..60).
    public func eventsPage(conversationId: String, limit: Int, cursor: String?) async throws -> WireEventsPage {
        var path = "/api/conversations/\(q(conversationId))/events?userId=\(q(userId))&limit=\(limit)"
        if let cursor { path += "&cursor=\(q(cursor))" }
        return try await loadCalendar(path, room: conversationId, limit: limit, before: cursor)
    }

    /// DELETE /api/events/{id}?userId= - creator OR group admin.
    public func deleteEvent(_ eventId: String) async throws {
        var request = URLRequest(url: url("/api/events/\(q(eventId))?userId=\(q(userId))"))
        request.httpMethod = "DELETE"
        let data = try await send(request, rejectsRedirects: true)
        try verifyNativeEventRoom(data, eventId: eventId)
        struct Receipt: Decodable { let eventReceiptVersion: Int; let eventId: String; let userId: String; let ok: Bool }
        let receipt = try decoder.decode(Receipt.self, from: data)
        guard receipt.eventReceiptVersion == 1, receipt.eventId == eventId, receipt.userId == userId, receipt.ok else {
            throw Failure(kind: .validation, message: "Event deletion was not confirmed.")
        }
    }

    public func rsvpEvent(_ eventId: String, status: String) async throws -> WireRsvpResult {
        let data = try await postRaw("/api/events/\(q(eventId))/rsvp", body: ["userId": userId, "status": status], rejectsRedirects: true)
        try verifyNativeEventRoom(data, eventId: eventId)
        let receipt = try envelope(WireRsvpResult.self, from: data)
        guard receipt.eventReceiptVersion == 1, receipt.eventId == eventId, receipt.userId == userId,
              receipt.rsvp?.id?.isEmpty == false, receipt.rsvp?.eventId == eventId,
              receipt.rsvp?.userId == userId, receipt.rsvp?.status == status,
              ["going", "maybe", "no"].contains(status), let counts = receipt.counts,
              let going = counts.going, let maybe = counts.maybe, let no = counts.no,
              going >= 0, maybe >= 0, no >= 0, (status == "going" ? going : status == "maybe" ? maybe : no) > 0 else {
            throw Failure(kind: .validation, message: "Your RSVP was not confirmed.")
        }
        return receipt
    }

    public func checkinEvent(_ eventId: String) async throws -> WireCheckinResult {
        let data = try await postRaw("/api/events/\(q(eventId))/checkin", body: ["userId": userId], rejectsRedirects: true)
        let receipt = try envelope(WireCheckinResult.self, from: data)
        let legacyReward = !isNativeCalendarEvent(eventId) && receipt.eventReceiptVersion == 1 && receipt.xpAwarded != receipt.alreadyCheckedIn
        let nativeAttendance = receipt.eventReceiptVersion == 2 && receipt.xpAwarded == false &&
            eventId.range(of: #"^ge_[0-9a-f]{32}$"#, options: .regularExpression) != nil &&
            receipt.conversationId?.range(of: #"^g_[A-Za-z0-9_-]{1,126}$"#, options: .regularExpression) != nil
        guard legacyReward || nativeAttendance, receipt.eventId == eventId, receipt.userId == userId,
              let stamp = receipt.checkIn, stamp.id?.isEmpty == false, stamp.eventId == eventId, stamp.userId == userId,
              ["going", "maybe", "no"].contains(stamp.status ?? ""), stamp.checkedInAt.flatMap(PulseFormat.date) != nil,
              let count = receipt.checkedInCount, count > 0, receipt.xpAwarded != nil, receipt.alreadyCheckedIn != nil else {
            throw Failure(kind: .validation, message: "Your attendance was not confirmed.")
        }
        return receipt
    }

    // MARK: reminders
    private func isNativePersonalReminder(_ id: String) -> Bool {
        id.range(of: #"^rem_[0-9a-f]{32}$"#, options: .regularExpression) != nil
    }

    private struct NativeReminderProof: Decodable {
        let reminderVersion: Int
        let ownerId: String
        let dueOnly: Bool?
        let conversationId: String?
        let clientId: String?
        let reviewedMessageId: String?
        let reminderId: String?
        let state: String?
        let ok: Bool?
    }

    private func verifiedReminderProof(_ bytes: Data) throws -> NativeReminderProof {
        let proof = try decoder.decode(NativeReminderProof.self, from: bytes)
        guard proof.reminderVersion == 1, proof.ownerId == userId else {
            throw Failure(kind: .validation, message: "Reminder was not confirmed for this signed-in account.")
        }
        return proof
    }

    /// GET /api/reminders?userId=[&due=1] - due = remindAt ≤ now && firedAt null.
    public func reminders(dueOnly: Bool) async throws -> WireRemindersPage {
        let base = "/api/reminders?userId=\(q(userId))" + (dueOnly ? "&due=1" : "")
        var cursor: String?
        var seen = Set<String>()
        var ids = Set<String>()
        var items: [WireReminderItem] = []
        var native: Bool?
        repeat {
            try Task.checkCancellation()
            let path = base + (cursor.map { "&cursor=\(q($0))" } ?? "")
            var request = URLRequest(url: url(path))
            request.cachePolicy = .reloadIgnoringLocalCacheData
            let bytes = try await send(request, rejectsRedirects: true)
            let page = try decoder.decode(WireRemindersPage.self, from: bytes)
            let fields = try JSONSerialization.jsonObject(with: bytes) as? [String: Any]
            let nativePage = fields?["reminderVersion"] != nil || page.items.contains(where: { isNativePersonalReminder($0.id) })
            guard native == nil || native == nativePage else {
                throw Failure(kind: .validation, message: "Reminder scope changed while paging.")
            }
            native = nativePage
            if nativePage {
                let proof = try verifiedReminderProof(bytes)
                guard proof.dueOnly == dueOnly, page.items.count <= 40,
                      Set(page.items.map(\.id)).count == page.items.count,
                      page.items.allSatisfy({ row in
                          isNativePersonalReminder(row.id) && row.conversation?.id == row.conversationId &&
                          row.snippet == nil && row.remindAt.flatMap(PulseFormat.date) != nil &&
                          (!dueOnly || row.firedAt == nil)
                      }) else { throw Failure(kind: .validation, message: "Invalid signed reminder page.") }
            }
            try Task.checkCancellation()
            items.append(contentsOf: page.items.filter { ids.insert($0.id).inserted })
            cursor = page.nextCursor
            if let cursor, !seen.insert(cursor).inserted || seen.count > 1000 { throw URLError(.badServerResponse) }
        } while cursor != nil
        return WireRemindersPage(items: items, reminderVersion: native == true ? 1 : nil)
    }

    /// POST /api/reminders { userId, conversationId, messageId?, note?, remindAt } → { item }.
    public func createReminder(conversationId: String, messageId: String?, note: String?, remindAtIso: String) async throws -> WireReminderItem {
        let payload = ["messageId": messageId ?? "", "note": note?.trimmingCharacters(in: .whitespacesAndNewlines) ?? "",
            "remindAtIso": remindAtIso, "_gateway": baseURL.absoluteString]
        guard authToken?.isEmpty == false,
              let intent = await PulseSection8Journal.shared.enqueueOrReuseReminder(owner: userId, room: conversationId, payload: payload) else {
            throw Failure(kind: .validation, message: "Could not save this reminder request.")
        }
        do {
            try Task.checkCancellation()
            let item = try await createReminderCore(conversationId: conversationId, messageId: messageId, note: note,
                remindAtIso: remindAtIso, clientId: intent.clientId)
            try Task.checkCancellation()
            await PulseSection8Journal.shared.confirm(owner: userId, clientId: intent.clientId)
            return item
        } catch let failure as Failure where [400,403,404].contains(failure.status ?? 0) ||
            failure.status == 410 && failure.code == "reminder_creation_gone" && failure.receiptClientId == intent.clientId {
            try Task.checkCancellation()
            await PulseSection8Journal.shared.confirm(owner: userId, clientId: intent.clientId)
            throw failure
        }
    }

    /// Core send with an EXPLICIT identity (replay path passes the journaled id).
    func createReminderCore(conversationId: String, messageId: String?, note: String?, remindAtIso: String, clientId: String?) async throws -> WireReminderItem {
        var body: [String: Any] = ["userId": userId, "conversationId": conversationId, "remindAt": remindAtIso]
        if let messageId { body["messageId"] = messageId }
        if let note { body["note"] = note }
        if let clientId { body["clientId"] = clientId }
        let data = try await postRaw("/api/reminders", body: body, rejectsRedirects: true)
        let item: WireReminderItem
        if let page = try? envelope(WireReminderEnvelope.self, from: data), let nested = page.item { item = nested }
        else { item = try envelope(WireReminderItem.self, from: data) }
        if isNativePersonalReminder(item.id) {
            let proof = try verifiedReminderProof(data)
            guard let clientId, proof.clientId == clientId, proof.conversationId == conversationId,
                  item.conversationId == conversationId, proof.reviewedMessageId == (messageId ?? ""),
                  item.messageId == nil || item.messageId == messageId,
                  item.note == (note ?? "").trimmingCharacters(in: .whitespacesAndNewlines),
                  item.snippet == nil, let expected = PulseFormat.date(remindAtIso),
                  item.remindAt.flatMap(PulseFormat.date) == expected else {
                throw Failure(kind: .validation, message: "Reminder creation did not confirm the reviewed request.")
            }
        }
        return item
    }

    /// Section 10 item 10: bounded stroke page (limit 1..500) - boards past
    /// the 4000-stroke snapshot drain incrementally.
    public func whiteboardPage(conversationId: String, limit: Int, cursor: String?, knownVersion: Int64? = nil) async throws -> WireWhiteboardPage {
        var path = "/api/conversations/\(q(conversationId))/whiteboard?requesterId=\(q(userId))&limit=\(limit)"
        if let cursor { path += "&cursor=\(q(cursor))" }
        if let knownVersion { path += "&knownVersion=\(knownVersion)" }
        var request = URLRequest(url: url(path))
        request.cachePolicy = .reloadIgnoringLocalCacheData
        let bytes = try await send(request, rejectsRedirects: true)
        let page = try decoder.decode(WireWhiteboardPage.self, from: bytes)
        if page.boardVersion != nil || page.strokes?.contains(where: { nativeStroke($0.id) }) == true {
            struct Scope: Decodable { let ownerId: String; let conversationId: String }
            let proof = try decoder.decode(Scope.self, from: bytes)
            guard proof.ownerId == userId, proof.conversationId == conversationId,
                  let version = page.boardVersion, version >= 0, let epoch = page.resetAt, epoch >= 0,
                  page.canDraw != nil, page.canClear != nil, let strokes = page.strokes, strokes.count <= limit,
                  strokes.allSatisfy({ row in
                      guard nativeStroke(row.id), let actor = row.userId, !actor.isEmpty,
                            row.clientId == nil || actor == userId,
                            let color = row.color, color.range(of: #"^#[0-9A-Fa-f]{6}([0-9A-Fa-f]{2})?$"#, options: .regularExpression) != nil,
                            let width = row.width, (0.5...40).contains(width),
                            let points = row.points, (2...500).contains(points.count) else { return false }
                      return points.allSatisfy { $0.count == 2 && $0.allSatisfy { (0...1).contains($0) } }
                  }) else { throw Failure(kind: .validation, message: "Invalid signed whiteboard page.") }
        }
        if page.hasMore == true && (page.nextCursor ?? "").isEmpty {
            throw Failure(kind: .server, message: "The gateway did not return a whiteboard cursor.")
        }
        return page
    }

    /// PATCH /api/reminders/{id} { userId } - owner-only resolve.
    public func resolveReminder(_ reminderId: String) async throws -> WireReminderResolve {
        let data = try await patchRaw("/api/reminders/\(q(reminderId))", body: ["userId": userId], rejectsRedirects: true)
        let result = try envelope(WireReminderResolve.self, from: data)
        if isNativePersonalReminder(reminderId) {
            let proof = try verifiedReminderProof(data)
            guard proof.reminderId == reminderId, proof.state == "resolved", proof.ok == true,
                  result.firedAt.flatMap(PulseFormat.date) != nil else {
                throw Failure(kind: .validation, message: "Reminder resolution was not confirmed.")
            }
        }
        return result
    }

    /// DELETE /api/reminders/{id} { userId } - owner-only cancel.
    public func deleteReminder(_ reminderId: String) async throws {
        if !isNativePersonalReminder(reminderId) {
            try await deleteRaw("/api/reminders/\(q(reminderId))", body: ["userId": userId])
            return
        }
        var request = URLRequest(url: url("/api/reminders/\(q(reminderId))"))
        request.httpMethod = "DELETE"
        request.setValue("application/json", forHTTPHeaderField: "Content-Type")
        request.httpBody = try JSONSerialization.data(withJSONObject: ["userId": userId])
        let bytes = try await send(request, rejectsRedirects: true)
        let proof = try verifiedReminderProof(bytes)
        guard proof.reminderId == reminderId, proof.state == "cancelled", proof.ok == true else {
            throw Failure(kind: .validation, message: "Reminder cancellation was not confirmed.")
        }
    }

    // MARK: games

    /// POST /api/games { userId, conversationId, game, opponentId? } → { match, message }.
    private func postRoomCreation(_ path: String, body: [String: Any], intent: [String], id: String,
                                  rejectsRedirects: Bool = false) async throws -> Data {
        do { return try await postRaw(path, body: body, rejectsRedirects: rejectsRedirects) }
        catch let failure as Failure {
            if failure.status == 410, failure.code == "creation_gone" {
                guard failure.receiptClientId == id else {
                    throw Failure(kind: .server, message: "Unconfirmed removal receipt; the original creation is still pending.")
                }
                try await creationOperations.finish(intent, id: id)
            }
            throw failure
        }
    }

    private func creationIntent(_ kind: String, room: String, argument: String) -> [String] {
        [PulseWalletOperations.gatewayKey(baseURL), userId, kind, room, argument]
    }

    public func createGame(conversationId: String, opponentId: String?) async throws -> WireGameMatchCreateResult {
        guard authToken?.isEmpty == false else { throw CocoaError(.coderInvalidValue) }
        let opponent = opponentId?.trimmingCharacters(in: .whitespacesAndNewlines)
        let normalizedOpponent = opponent?.isEmpty == false ? opponent : nil
        let intent = creationIntent("game", room: conversationId, argument: normalizedOpponent ?? "")
        let id = try await creationOperations.begin(intent)
        var body: [String: Any] = ["userId": userId, "conversationId": conversationId, "game": "tictactoe", "clientId": id]
        if let normalizedOpponent { body["opponentId"] = normalizedOpponent }
        let data = try await postRoomCreation("/api/games/create", body: body, intent: intent, id: id, rejectsRedirects: true)
        let result = try envelope(WireGameMatchCreateResult.self, from: data)
        guard result.clientId == id, let match = result.match, !match.id.isEmpty, match.conversationId == conversationId,
              match.playerXId == userId,
              (match.playerOId == normalizedOpponent || (result.replayed == true && normalizedOpponent == nil)),
              let message = result.message, !message.id.isEmpty, message.conversationId == conversationId,
              message.senderId == userId, message.kind == "game",
              PulseWave7Logic.gamePayload(message.payload)?.matchId == match.id else {
            throw Failure(kind: .server, message: "Challenge receipt was not confirmed; retry the same instructions.")
        }
        if match.id.hasPrefix("gm_") { try requireGameScope(data, room: conversationId) }
        _ = try confirmedGame(WireGameDetail(match: match, playerX: nil, playerO: nil), id: match.id)
        try Task.checkCancellation()
        return result // caller must accept the carrier before retiring the intent
    }

    public func acknowledgeGameCreation(conversationId: String, opponentId: String?, receipt: WireGameMatchCreateResult) async throws {
        guard let id = receipt.clientId else { throw Failure(kind: .server, message: "Missing creation receipt.") }
        let intent = creationIntent("game", room: conversationId, argument: (opponentId ?? "").trimmingCharacters(in: .whitespacesAndNewlines))
        try await creationOperations.finish(intent, id: id)
    }

    private struct GameReadScope: Decodable {
        let gameReadVersion: Int
        let userId: String
        let conversationId: String
    }
    private func gameReadData(_ path: String) async throws -> (Data, String) {
        guard authToken?.isEmpty == false else { throw CocoaError(.coderInvalidValue) }
        var request = URLRequest(url: url(path + "?userId=\(q(userId))"), cachePolicy: .reloadIgnoringLocalCacheData, timeoutInterval: 12)
        request.httpMethod = "GET"
        let data = try await send(request, rejectsRedirects: true)
        guard let scope = try? envelope(GameReadScope.self, from: data), scope.gameReadVersion == 1,
              scope.userId == userId, !scope.conversationId.isEmpty else {
            throw Failure(kind: .server, message: "Private game state could not be verified. Update the gateway before retrying.")
        }
        return (data, scope.conversationId)
    }

    /// GET /api/games/{id} → { match, playerX, playerO }.
    public func gameDetail(_ matchId: String) async throws -> WireGameDetail {
        let (data, room) = try await gameReadData("/api/games/\(q(matchId))")
        let result = try confirmedGame(envelope(WireGameDetail.self, from: data), id: matchId)
        guard result.match?.conversationId == room else { throw Failure(kind: .validation, message: "Game room was not confirmed.") }
        return result
    }

    /// GET /api/games?conversationId=[&limit=1..100][&cursor=ms.id] → { matches }.
    /// Section 11 item 11: a page request walks past the legacy 25-row
    /// boundary; without limit/cursor the legacy shape (no paging fields)
    /// is kept.
    public func gamesPage(conversationId: String, limit: Int? = nil, cursor: String? = nil) async throws -> WireGamesPage {
        var path = "/api/games?conversationId=\(q(conversationId))&userId=\(q(userId))"
        if let limit { path += "&limit=\(limit)" }
        if let cursor { path += "&cursor=\(q(cursor))" }
        let request = URLRequest(url: url(path), cachePolicy: .reloadIgnoringLocalCacheData, timeoutInterval: 12)
        let data = try await send(request, rejectsRedirects: true)
        try requireGameScope(data, room: conversationId)
        let page = try envelope(WireGamesPage.self, from: data)
        guard Set(page.matches.map(\.id)).count == page.matches.count,
              page.matches.allSatisfy({ $0.conversationId == conversationId && !$0.id.isEmpty }) else {
            throw CocoaError(.coderInvalidValue)
        }
        if page.hasMore == true && (page.nextCursor ?? "").isEmpty {
            throw Failure(kind: .server, message: "The gateway did not return a game history cursor.")
        }
        return page
    }

    /// POST /api/games/{id}/move { userId, cell 0..8 } → { match, playerX, playerO }.
    public func gameMove(_ matchId: String, cell: Int, expected: Int? = nil) async throws -> WireGameDetail {
        var body: [String: Any] = ["userId": userId, "cell": cell]
        if let expected { body["expectedRevision"] = expected }
        let data = try await postRaw("/api/games/\(q(matchId))/move", body: body, rejectsRedirects: true)
        let result = try confirmedGame(envelope(WireGameDetail.self, from: data), id: matchId)
        if matchId.hasPrefix("gm_") { try requireReviewedGameAction(data, result: result, expected: expected) }
        let side: Character? = result.match?.playerXId == userId ? "X" : result.match?.playerOId == userId ? "O" : nil
        guard (0...8).contains(cell), let side, let board = result.match?.board, Array(board)[cell] == side else {
            throw Failure(kind: .server, message: "Move was not confirmed; refresh the board.")
        }
        return result
    }

    /// POST /api/games/{id}/join { userId } - first-come O seat.
    public func joinGame(_ matchId: String, expected: Int? = nil) async throws -> WireGameDetail {
        var body: [String: Any] = ["userId": userId]
        if let expected { body["expectedRevision"] = expected }
        let data = try await postRaw("/api/games/\(q(matchId))/join", body: body, rejectsRedirects: true)
        let result = try confirmedGame(envelope(WireGameDetail.self, from: data), id: matchId)
        if matchId.hasPrefix("gm_") { try requireReviewedGameAction(data, result: result, expected: expected) }
        guard result.match?.playerOId == userId else { throw Failure(kind: .server, message: "Seat was not confirmed; refresh the board.") }
        return result
    }

    private func requireGameScope(_ data: Data, room: String) throws {
        let scope = try envelope(GameReadScope.self, from: data)
        guard scope.gameReadVersion == 1, scope.userId == userId, scope.conversationId == room else {
            throw Failure(kind: .validation, message: "Game room and account were not confirmed.")
        }
    }

    private func requireReviewedGameAction(_ data: Data, result: WireGameDetail, expected: Int?) throws {
        struct Proof: Decodable { let previousRevision: Int }
        guard let game = result.match, let room = game.conversationId, let expected, expected > 0,
              let accepted = game.revision, accepted >= expected, accepted - expected <= 1,
              (try envelope(Proof.self, from: data)).previousRevision == expected else {
            throw CocoaError(.coderInvalidValue)
        }
        try requireGameScope(data, room: room)
    }

    private func confirmedGame(_ result: WireGameDetail, id: String) throws -> WireGameDetail {
        guard let match = result.match, match.id == id, (!id.hasPrefix("gm_") || (match.revision ?? 0) > 0), let x = match.playerXId, !x.isEmpty,
              let board = match.board, board.count == 9, board.allSatisfy({ "XO ".contains($0) }),
              match.moveCount == board.filter({ $0 != " " }).count,
              let turn = match.turn, ["X", "O"].contains(turn),
              let status = match.status, ["active", "x_won", "o_won", "draw", "abandoned"].contains(status) else {
            throw Failure(kind: .server, message: "Invalid game state; refresh before playing.")
        }
        return result
    }

    // MARK: tournaments

    /// POST /api/tournaments { userId, conversationId, name } → { tournament, message }.
    public func createTournament(conversationId: String, name: String) async throws -> WireTournamentCreateResult {
        guard authToken?.isEmpty == false else { throw CocoaError(.coderInvalidValue) }
        let name = name.trimmingCharacters(in: .whitespacesAndNewlines)
        let intent = creationIntent("tournament", room: conversationId, argument: name)
        let id = try await creationOperations.begin(intent)
        let data = try await postRoomCreation("/api/tournaments/create", body: ["userId": userId, "conversationId": conversationId, "name": name, "game": "tictactoe", "clientId": id], intent: intent, id: id, rejectsRedirects: true)
        let result = try envelope(WireTournamentCreateResult.self, from: data)
        guard result.clientId == id, let season = result.tournament, !season.id.isEmpty, season.name == name,
              let message = result.message, !message.id.isEmpty, message.kind == "tournament",
              message.conversationId == conversationId, message.senderId == userId,
              PulseWave7Logic.tournamentPayload(message.payload)?.tournamentId == season.id else {
            throw Failure(kind: .server, message: "Season receipt was not confirmed; retry the same instructions.")
        }
        if season.id.hasPrefix("trn_") { try requireGameScope(data, room: conversationId) }
        try Task.checkCancellation()
        return result
    }

    public func acknowledgeTournamentCreation(conversationId: String, name: String, receipt: WireTournamentCreateResult) async throws {
        guard let id = receipt.clientId else { throw Failure(kind: .server, message: "Missing creation receipt.") }
        let intent = creationIntent("tournament", room: conversationId, argument: name.trimmingCharacters(in: .whitespacesAndNewlines))
        try await creationOperations.finish(intent, id: id)
    }

    /// GET private standings; only a scoped envelope may be accepted.
    public func tournamentDetail(_ tournamentId: String) async throws -> WireTournamentSummary {
        let (data, room) = try await gameReadData("/api/tournaments/\(q(tournamentId))")
        guard let season = try envelope(WireTournamentEnvelope.self, from: data).tournament,
              season.id == tournamentId, season.conversationId == room,
              (!tournamentId.hasPrefix("trn_") || (season.revision ?? 0) > 0),
              let status = season.status, ["running", "finished"].contains(status), season.entries != nil else {
            throw Failure(kind: .validation, message: "Invalid private tournament state.")
        }
        return season
    }

    /// PATCH /api/tournaments/{id} { userId, status: 'finished' } - creator/admin, idempotent.
    public func finishTournament(_ tournamentId: String, expected: Int? = nil) async throws -> WireTournamentSummary {
        var body: [String: Any] = ["userId": userId, "status": "finished"]
        if let expected { body["expectedRevision"] = expected }
        let data = try await patchRaw("/api/tournaments/\(q(tournamentId))", body: body, rejectsRedirects: true)
        let nested = (try? envelope(WireTournamentEnvelope.self, from: data))?.tournament
        let season = try nested ?? envelope(WireTournamentSummary.self, from: data)
        guard season.id == tournamentId, season.status == "finished" else {
            throw Failure(kind: .server, message: "Season closure was not confirmed.")
        }
        if tournamentId.hasPrefix("trn_") {
            try requireTournamentAction(data, id: tournamentId, room: season.conversationId, expected: expected)
        }
        return season
    }

    /// POST /api/tournaments/{id}/join { userId } - idempotent upsert.
    public func joinTournament(_ tournamentId: String, expected: Int? = nil) async throws -> WireTournamentJoinResult {
        var body: [String: Any] = ["userId": userId]
        if let expected { body["expectedRevision"] = expected }
        let data = try await postRaw("/api/tournaments/\(q(tournamentId))/join", body: body, rejectsRedirects: true)
        if tournamentId.hasPrefix("trn_") { try requireTournamentAction(data, id: tournamentId, room: nil, expected: expected) }
        let result = try envelope(WireTournamentJoinResult.self, from: data)
        guard let entry = result.entry, let id = entry.id, !id.isEmpty, entry.tournamentId == tournamentId, entry.userId == userId else {
            throw Failure(kind: .server, message: "Season membership was not confirmed.")
        }
        return result
    }

    /// GET /api/tournaments?conversationId=[&limit=1..100][&cursor=ms.id] → { tournaments }.
    /// Section 11 item 11: a page request walks past the legacy 5-row
    /// boundary; without limit/cursor the legacy shape (no paging fields)
    /// is kept.
    public func tournamentsPage(conversationId: String, limit: Int? = nil, cursor: String? = nil) async throws -> WireTournamentsPage {
        var path = "/api/tournaments?conversationId=\(q(conversationId))&userId=\(q(userId))"
        if let limit { path += "&limit=\(limit)" }
        if let cursor { path += "&cursor=\(q(cursor))" }
        let request = URLRequest(url: url(path), cachePolicy: .reloadIgnoringLocalCacheData, timeoutInterval: 12)
        let data = try await send(request, rejectsRedirects: true)
        try requireGameScope(data, room: conversationId)
        let page = try envelope(WireTournamentsPage.self, from: data)
        if page.hasMore == true && (page.nextCursor ?? "").isEmpty {
            throw Failure(kind: .server, message: "The gateway did not return a tournament history cursor.")
        }
        return page
    }

    private func requireTournamentAction(_ data: Data, id: String, room: String?, expected: Int?) throws {
        struct Proof: Decodable {
            let tournamentId: String
            let previousRevision: Int
            let revision: Int
        }
        let proof = try envelope(Proof.self, from: data)
        let scope = try envelope(GameReadScope.self, from: data)
        guard let expected, expected > 0, proof.tournamentId == id, proof.previousRevision == expected,
              proof.revision >= expected, proof.revision - expected <= 1,
              scope.gameReadVersion == 1, scope.userId == userId, !scope.conversationId.isEmpty,
              room == nil || scope.conversationId == room else { throw CocoaError(.coderInvalidValue) }
        try Task.checkCancellation()
    }

    // MARK: leaderboard

    /// GET /api/leaderboard?conversationId=&userId= (room) or bare (global top 50).
    public func leaderboard(conversationId: String?) async throws -> WireLeaderboardPage {
        guard let conversationId, !conversationId.isEmpty, authToken?.isEmpty == false else {
            throw Failure(kind: .forbidden, message: "Rankings are private to each room.")
        }
        let path = "/api/leaderboard?conversationId=\(q(conversationId))&userId=\(q(userId))"
        let request = URLRequest(url: url(path), cachePolicy: .reloadIgnoringLocalCacheData, timeoutInterval: 12)
        let data = try await send(request, rejectsRedirects: true)
        let page = try decoder.decode(WireLeaderboardPage.self, from: data)
        guard let rows = page.rows, Set(rows.map(\.userId)).count == rows.count,
              rows.allSatisfy({ !($0.userId ?? "").isEmpty && ($0.messageCount ?? -1) >= 0 &&
                  ($0.gameWins ?? -1) >= 0 && ($0.tournamentPoints ?? -1) >= 0 }) else {
            throw CocoaError(.coderInvalidValue)
        }
        if let version = page.leaderboardVersion {
            guard version == 1, page.userId == userId, page.scope == "room", page.conversationId == conversationId,
                  rows.count <= 250 else { throw CocoaError(.coderInvalidValue) }
        }
        try Task.checkCancellation()
        return page
    }

    // MARK: hub economy (F-HB)

    /// GET /api/hub/wallet?userId=[&ledger=30] - upserts a zero wallet; ledger desc.
    public func walletPage(ledger: Int = 30) async throws -> WireWalletPage {
        let page: WireWalletPage = try await get("/api/hub/wallet?userId=\(q(userId))&ledger=\(ledger)")
        try requireWalletAck(page.wallet)
        guard page.ledger != nil else { throw Failure(kind: .validation, message: "Wallet history was not confirmed.") }
        return page
    }

    /// POST /api/hub/wallet/checkin { userId } - 409 body carries { error, wallet }.
    public func checkinWallet() async throws -> WireCheckinWalletResult {
        let data = try await postRaw("/api/hub/wallet/checkin", body: ["userId": userId])
        let result = try envelope(WireCheckinWalletResult.self, from: data)
        try requireWalletAck(result.wallet)
        guard let reward = result.reward, let streak = result.streak, streak > 0,
              result.wallet?.streak == streak, result.wallet?.lastCheckIn != nil,
              reward == 25 + min(streak - 1, 10) * 2 else {
            throw Failure(kind: .server, message: "Daily reward was not confirmed; refresh the wallet before retrying.")
        }
        return result
    }

    /// POST /api/hub/wallet/transfer { userId, toUsername, amount, note? } → { wallet, to }.
    public func transferCoins(toUsername: String, amount: Int, note: String?) async throws -> WireTransferResult {
        let trimmed = toUsername.trimmingCharacters(in: .whitespacesAndNewlines)
        let handle = (trimmed.hasPrefix("@") ? String(trimmed.dropFirst()) : trimmed).lowercased()
        var body: [String: Any] = ["userId": userId, "toUsername": handle, "amount": amount]
        let normalizedNote = String((note ?? "").trimmingCharacters(in: .whitespacesAndNewlines).prefix(140))
        body["note"] = normalizedNote
        let intent = [PulseWalletOperations.gatewayKey(baseURL), userId, "transfer", handle, String(amount), normalizedNote]
        let id = try await PulseWalletOperations.shared.begin(intent)
        body["clientId"] = id
        let data = try await postRaw("/api/hub/wallet/operations/transfer", body: body)
        let result = try envelope(WireTransferResult.self, from: data)
        try requireWalletAck(result.wallet)
        guard result.clientId == id, let recipient = result.to?.id, !recipient.isEmpty, recipient != userId else {
            throw Failure(kind: .server, message: "Unconfirmed transfer recipient; refresh the ledger before retrying.")
        }
        try await PulseWalletOperations.shared.finish(intent, id: id)
        return result
    }

    /// GET /api/hub/swap → { rates, stats }.
    public func swapRates() async throws -> WireSwapPage {
        try await get("/api/hub/swap")
    }

    /// POST /api/hub/swap { userId, direction, amount } → { wallet, note }.
    public func swap(direction: String, amount: Int) async throws -> WireSwapResult {
        let intent = [PulseWalletOperations.gatewayKey(baseURL), userId, "swap", direction, String(amount)]
        let id = try await PulseWalletOperations.shared.begin(intent)
        let data = try await postRaw("/api/hub/wallet/operations/swap", body: ["userId": userId, "direction": direction, "amount": amount, "clientId": id])
        let result = try envelope(WireSwapResult.self, from: data)
        try requireWalletAck(result.wallet)
        guard result.clientId == id else { throw Failure(kind: .server, message: "Unconfirmed swap operation; retry the same instructions.") }
        try await PulseWalletOperations.shared.finish(intent, id: id)
        return result
    }

    private func requireWalletAck(_ wallet: WireWallet?) throws {
        guard let wallet, wallet.userId == userId, let coins = wallet.coins, let gems = wallet.gems,
              (0...2_147_483_647).contains(coins), (0...2_147_483_647).contains(gems) else {
            throw Failure(kind: .server, message: "Unconfirmed wallet outcome; refresh the ledger before retrying.")
        }
    }

    /// GET /api/hub/tasks?userId= → { tasks } ordered doing → todo → done.
    public func hubTasks() async throws -> WireHubTasksPage {
        try await personalTaskPage(limit: nil, cursor: nil)
    }

    public func createHubTask(title: String, status: String?) async throws -> WireHubTask {
        let normalized = title.trimmingCharacters(in: .whitespacesAndNewlines), lane = status ?? "todo"
        let taskPayload = ["_gateway": baseURL.absoluteString, "title": normalized, "status": lane]
        guard authToken?.isEmpty == false, let intent = await PulseSection8Journal.shared.enqueueOrReusePersonalTask(
            owner: userId, payload: taskPayload) else {
            throw Failure(kind: .validation, message: "Could not save this task request.")
        }
        do {
            try Task.checkCancellation()
            let task = try await createHubTaskCore(title: normalized, status: lane, clientId: intent.clientId)
            try Task.checkCancellation()
            await PulseSection8Journal.shared.confirm(owner: userId, clientId: intent.clientId)
            return task
        } catch let failure as Failure where [400,403,404].contains(failure.status ?? 0) ||
            failure.status == 410 && failure.code == "task_creation_gone" && failure.receiptClientId == intent.clientId {
            try Task.checkCancellation()
            await PulseSection8Journal.shared.confirm(owner: userId, clientId: intent.clientId)
            throw failure
        }
    }

    func createHubTaskCore(title: String, status: String?, clientId: String?) async throws -> WireHubTask {
        var body: [String: Any] = ["userId": userId, "title": title, "status": status ?? "todo"]
        if let clientId { body["clientId"] = clientId }
        let data = try await postRaw("/api/hub/tasks", body: body, rejectsRedirects: true)
        let task = try acceptedHubTask(data)
        if task.id.hasPrefix("ptk_") {
            let proof = try decoder.decode(PersonalTaskProof.self, from: data)
            guard proof.taskVersion == 1, proof.userId == userId, let clientId, proof.clientId == clientId,
                  let replayed = proof.replayed, (task.revision ?? 0) > 0 else { throw CocoaError(.coderInvalidValue) }
            if replayed { return task }
        }
        guard task.title == title.trimmingCharacters(in: .whitespacesAndNewlines), task.status == (status ?? "todo") else {
            throw Failure(kind: .validation, message: "Task creation was not confirmed.")
        }
        return task
    }

    public func hubTasksPage(limit: Int, cursor: String?) async throws -> WireHubTasksPage {
        try await personalTaskPage(limit: limit, cursor: cursor)
    }

    private func personalTaskPage(limit: Int?, cursor: String?) async throws -> WireHubTasksPage {
        guard authToken?.isEmpty == false else { throw CocoaError(.coderInvalidValue) }
        var path = "/api/hub/tasks?userId=\(q(userId))"
        if let limit { path += "&limit=\(limit)" }
        if let cursor { path += "&cursor=\(q(cursor))" }
        let request = URLRequest(url: url(path), cachePolicy: .reloadIgnoringLocalCacheData, timeoutInterval: 12)
        let data = try await send(request, rejectsRedirects: true)
        let page = try decoder.decode(WireHubTasksPage.self, from: data)
        guard page.userId == userId, Set(page.tasks.map(\.id)).count == page.tasks.count else {
            throw Failure(kind: .validation, message: "Task history owner was not confirmed.")
        }
        for task in page.tasks { try requireHubTask(task) }
        if let version = page.taskVersion {
            guard page.tasks.count <= (limit ?? 250), limit != nil || page.hasMore == false else { throw CocoaError(.coderInvalidValue) }
            try validateFeedPage(version: version, more: page.hasMore, next: page.nextCursor, cursor: cursor)
        } else if page.hasMore == true && (page.nextCursor ?? "").isEmpty {
            throw Failure(kind: .server, message: "The gateway did not return a task-history cursor.")
        }
        try Task.checkCancellation()
        return page
    }

    private struct PersonalTaskProof: Decodable {
        let taskVersion: Int?
        let userId: String?
        let taskId: String?
        let previousRevision: Int?
        let clientId: String?
        let replayed: Bool?
        let ok: Bool?
    }

    public func updateHubTask(_ taskId: String, title: String?, status: String?, expected: Int? = nil) async throws -> WireHubTask {
        var body: [String: Any] = ["userId": userId]
        if let title { body["title"] = title }
        if let status { body["status"] = status }
        if let expected { body["expectedRevision"] = expected }
        let data = try await patchRaw("/api/hub/tasks/\(q(taskId))", body: body, rejectsRedirects: true)
        let task = try acceptedHubTask(data)
        guard task.id == taskId, title == nil || task.title == title?.trimmingCharacters(in: .whitespacesAndNewlines),
              status == nil || task.status == status else {
            throw Failure(kind: .validation, message: "Task update was not confirmed.")
        }
        if taskId.hasPrefix("ptk_") {
            try requirePersonalTaskReview(decoder.decode(PersonalTaskProof.self, from: data), id: taskId, expected: expected)
            guard let expected, let revision = task.revision, revision >= expected, revision - expected <= 1 else {
                throw CocoaError(.coderInvalidValue)
            }
        }
        try Task.checkCancellation()
        return task
    }

    public func deleteHubTask(_ taskId: String, expected: Int? = nil) async throws {
        let path = "/api/hub/tasks/\(q(taskId))?userId=\(q(userId))" + (expected.map { "&expectedRevision=\($0)" } ?? "")
        var request = URLRequest(url: url(path))
        request.httpMethod = "DELETE"
        let data = try await send(request, rejectsRedirects: true)
        let proof = try decoder.decode(PersonalTaskProof.self, from: data)
        guard proof.ok == true, proof.userId == userId, proof.taskId == taskId else { throw CocoaError(.coderInvalidValue) }
        if taskId.hasPrefix("ptk_") { try requirePersonalTaskReview(proof, id: taskId, expected: expected) }
        try Task.checkCancellation()
    }

    private func requirePersonalTaskReview(_ proof: PersonalTaskProof, id: String, expected: Int?) throws {
        guard let expected, expected > 0, proof.taskVersion == 1, proof.userId == userId, proof.taskId == id,
              proof.previousRevision == expected else {
            throw Failure(kind: .validation, message: "The reviewed personal task was not confirmed.")
        }
    }

    private func requireHubTask(_ task: WireHubTask) throws {
        guard task.ownerId == userId, !task.id.isEmpty, let title = task.title, !title.isEmpty, title.utf16.count <= 120,
              ["todo", "doing", "done"].contains(task.status ?? ""),
              (!task.id.hasPrefix("ptk_") || (task.revision ?? 0) > 0), task.createdAt.flatMap(PulseFormat.date) != nil,
              task.updatedAt.flatMap(PulseFormat.date) != nil else { throw Failure(kind: .validation, message: "Personal task was not confirmed.") }
    }
    private func acceptedHubTask(_ data: Data) throws -> WireHubTask {
        guard let task = try envelope(WireHubTaskEnvelope.self, from: data).task else { throw Failure(kind: .validation, message: "Personal task was not confirmed.") }
        try requireHubTask(task)
        return task
    }

    private func requireMarketListing(_ row: WireMarketListing) throws {
        guard !row.id.isEmpty, let title = row.title, !title.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty,
              title.utf16.count <= 80, let price = row.price, (1...100_000).contains(price), row.asset == "PC",
              let seller = row.seller?.id, !seller.isEmpty, row.mine == (seller == userId),
              row.createdAt.flatMap(PulseFormat.date) != nil else {
            throw Failure(kind: .validation, message: "Market listing could not be verified.")
        }
        guard (row.status == "open" && row.buyer == nil) || (row.status == "sold" && row.mine == true &&
            (row.buyer == nil || (row.buyer?.id?.isEmpty == false && row.buyer?.id != seller))) else {
            throw Failure(kind: .validation, message: "Market listing state could not be verified.")
        }
    }

    /// GET /api/hub/market?userId=[&limit=1..100][&cursor=status.ms.id] → { listings }.
    /// Section 11 item 3: a page request walks past the legacy 60-row cap;
    /// without limit/cursor the legacy shape (no paging fields) is kept.
    public func market(limit: Int? = nil, cursor: String? = nil) async throws -> WireMarketPage {
        var path = "/api/hub/market?userId=\(q(userId))"
        if let limit { path += "&limit=\(limit)" }
        if let cursor { path += "&cursor=\(q(cursor))" }
        let page: WireMarketPage = try await get(path)
        guard page.marketVersion == 1, page.userId == userId, Set(page.listings.map(\.id)).count == page.listings.count else {
            throw Failure(kind: .validation, message: "Market ownership could not be verified. Update the gateway before retrying.")
        }
        for row in page.listings { try requireMarketListing(row) }
        if page.hasMore == true && (page.nextCursor ?? "").isEmpty {
            throw Failure(kind: .server, message: "The gateway did not return a market cursor.")
        }
        return page
    }

    /// POST /api/hub/market { userId, title, description?, price, clientId? } → { listing }.
    /// Money-adjacent identity: the CALLER passes the durable clientId (the
    /// journaled replay path passes the SAME id; nil keeps the legacy
    /// identity-less call). A 200 replayed:true envelope is an
    /// ACKNOWLEDGEMENT of the earlier creation - the same listing decodes.
    public func createListing(title: String, description: String?, price: Int, clientId: String? = nil) async throws -> WireMarketListing {
        var body: [String: Any] = ["userId": userId, "title": title, "price": price]
        if let description { body["description"] = description }
        if let clientId { body["clientId"] = clientId }
        let data = try await postRaw("/api/hub/market", body: body)
        let receipt = try envelope(WireMarketListingEnvelope.self, from: data)
        guard receipt.marketVersion == 1, receipt.userId == userId, let row = receipt.listing else {
            throw Failure(kind: .validation, message: "Listing ownership was not confirmed.")
        }
        try requireMarketListing(row)
        guard row.mine == true, row.status == "open", row.title == title.trimmingCharacters(in: .whitespacesAndNewlines), row.price == price else {
            throw Failure(kind: .validation, message: "Listing details were not confirmed.")
        }
        return row
    }

    /// POST /api/hub/market/{id}/buy { userId } → { ok, wallet }.
    public func buyListing(_ listingId: String) async throws -> WireMarketBuyResult {
        let data = try await postRaw("/api/hub/market/\(q(listingId))/buy", body: ["userId": userId])
        guard let result = try? envelope(WireMarketBuyResult.self, from: data), result.marketVersion == 1, result.userId == userId, result.listingId == listingId, result.ok == true else { throw Failure(kind: .server, message: "Purchase was not confirmed; refresh the market before retrying.") }
        try requireWalletAck(result.wallet)
        return result
    }

    /// GET /api/hub/logs?limit=&kind= → { logs } desc.
    public func hubLogs(limit: Int, kind: String?) async throws -> WireHubLogsPage {
        var path = "/api/hub/logs?userId=\(q(userId))&limit=\(limit)"
        if let kind, !kind.isEmpty { path += "&kind=\(q(kind))" }
        let page: WireHubLogsPage = try await get(path)
        guard page.activityVersion == 1, page.userId == userId, page.logs.allSatisfy({ $0.user?.id == userId }) else {
            throw Failure(kind: .validation, message: "Private activity could not be verified. Update the gateway before retrying.")
        }
        return page
    }

    private func requireAppIdentity(_ version: Int, _ app: String, _ owner: String, _ expectedApp: String) throws {
        guard version == 1, app == expectedApp, owner == userId else { throw Failure(kind: .validation, message: "App response was not confirmed for this account. Update the gateway before retrying.") }
    }
    private func requireInstallState(_ installed: Bool?, _ status: String?, _ count: Int?) throws {
        guard let installed, let count, count >= 0, installed ? status == "connected" && count > 0 : status == nil else {
            throw Failure(kind: .validation, message: "Connection state was not confirmed.")
        }
    }
    private func requireAppCommunity(_ row: WireAppCommunity, _ appId: String) throws {
        try requireAppIdentity(row.appVersion, row.appId, row.userId, appId)
        guard let joined = row.joined, let count = row.memberCount, count >= 0 else { throw Failure(kind: .validation, message: "Community state was not confirmed.") }
        guard let room = row.conversation else {
            guard !joined, count == 0 else { throw Failure(kind: .validation, message: "Community is missing.") }; return
        }
        guard !room.id.isEmpty, room.isGroup, room.myDraft == nil, room.inviteCode == nil,
              room.members.allSatisfy({ !$0.id.isEmpty }), Set(room.members.map(\.id)).count == room.members.count,
              joined ? room.members.count == count && room.members.contains(where: { $0.id == userId }) : room.members.isEmpty else {
            throw Failure(kind: .validation, message: "Community membership was not confirmed.")
        }
    }

    /// GET /api/hub/apps/{appId}/install?userId= - appId is the numeric matrix id as a string.
    public func appInstallState(appId: String) async throws -> WireAppInstallState {
        let row: WireAppInstallState = try await get("/api/hub/apps/\(q(appId))/install?userId=\(q(userId))")
        try requireAppIdentity(row.appVersion, row.appId, row.userId, appId)
        try requireInstallState(row.installed, row.status, row.installs)
        guard let people = row.installers, people.count <= 6, people.count <= (row.installs ?? -1),
              people.allSatisfy({ $0.id?.isEmpty == false }), Set(people.compactMap(\.id)).count == people.count,
              row.installed != true || row.installedAt.flatMap(PulseFormat.date) != nil else {
            throw Failure(kind: .validation, message: "Connection snapshot was not confirmed.")
        }
        return row
    }

    /// GET /api/hub/apps/installs?userId= - Section 11 item 6: ONE batch
    /// snapshot for the whole catalog (appVersion 2), replacing the per-app
    /// sequential scan. Rows cover every catalog id in server order.
    public func appInstalls() async throws -> WireAppInstallsBatch {
        let batch: WireAppInstallsBatch = try await get("/api/hub/apps/installs?userId=\(q(userId))")
        guard batch.appVersion == 2, batch.userId == userId, let rows = batch.apps,
              Set(rows.map(\.appId)).count == rows.count, rows.allSatisfy({ !$0.appId.isEmpty }) else {
            throw Failure(kind: .validation, message: "App catalog ownership could not be verified. Update the gateway before retrying.")
        }
        return batch
    }

    /// POST /api/hub/apps/{appId}/install { userId, clientId? } - idempotent connect.
    /// Section 11 item 8: the CALLER passes the journaled clientId; a
    /// replayed:true snapshot is an acknowledgement (the untouched current
    /// state), never a hard failure.
    public func installApp(appId: String, clientId: String? = nil) async throws -> WireAppInstallResult {
        var body: [String: Any] = ["userId": userId]
        if let clientId { body["clientId"] = clientId }
        let data = try await postRaw("/api/hub/apps/\(q(appId))/install", body: body)
        let row = try envelope(WireAppInstallResult.self, from: data)
        try requireAppIdentity(row.appVersion, row.appId, row.userId, appId)
        try requireInstallState(row.installed, row.status, row.installs)
        guard row.installed == true else { throw Failure(kind: .validation, message: "Connection change was not confirmed.") }
        return row
    }

    /// DELETE /api/hub/apps/{appId}/install { userId, clientId? } - hard remove.
    public func uninstallApp(appId: String, clientId: String? = nil) async throws -> WireAppInstallResult {
        var body: [String: Any] = ["userId": userId]
        if let clientId { body["clientId"] = clientId }
        let data = try await deleteRaw("/api/hub/apps/\(q(appId))/install", body: body)
        let row = try envelope(WireAppInstallResult.self, from: data)
        try requireAppIdentity(row.appVersion, row.appId, row.userId, appId)
        try requireInstallState(row.installed, row.status, row.installs)
        guard row.installed == false else { throw Failure(kind: .validation, message: "Connection change was not confirmed.") }
        return row
    }

    /// GET /api/hub/apps/{appId}/community?userId= → { conversation|null, memberCount, joined }.
    public func appCommunity(appId: String) async throws -> WireAppCommunity {
        let row: WireAppCommunity = try await get("/api/hub/apps/\(q(appId))/community?userId=\(q(userId))")
        try requireAppCommunity(row, appId)
        return row
    }

    /// POST /api/hub/apps/{appId}/community { userId } - auto-provisions the group; founder = admin.
    public func joinAppCommunity(appId: String) async throws -> WireAppCommunity {
        let data = try await postRaw("/api/hub/apps/\(q(appId))/community", body: ["userId": userId])
        let row = try envelope(WireAppCommunity.self, from: data)
        try requireAppCommunity(row, appId)
        guard row.joined == true, row.conversation != nil else { throw Failure(kind: .validation, message: "Community membership was not confirmed.") }
        return row
    }

    // REM-B - group admin (web group-info-sheet.tsx parity)

    /// PATCH /api/conversations/{id} { requesterId, name?/photo?/broadcast? }
    /// - admin-only group meta. `photo` is an "/api/uploads/<file>" path
    /// ('' clears); `broadcast` toggles announcement mode. Verify against the
    /// live route: name 1-GROUP_NAME_MAX, photo must match the stored-path
    /// regex, 403s surface verbatim.
    private enum ReviewedGroupValue: Decodable, Equatable {
        case name(String), announcement(Bool)
        init(from decoder: Decoder) throws {
            let value = try decoder.singleValueContainer()
            if let flag = try? value.decode(Bool.self) { self = .announcement(flag) }
            else { self = .name(try value.decode(String.self)) }
        }
        var json: Any {
            switch self { case .name(let s): return s; case .announcement(let b): return b }
        }
    }
    func reviewedGroupRename(room: String, previous: String, name: String) async throws -> WireConversationSummary {
        let next = name.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !previous.isEmpty, (1...60).contains(next.unicodeScalars.count) else {
            throw Failure(kind: .validation, message: "Choose a group name from 1 through 60 characters.")
        }
        return try await reviewedGroupMetadata(room: room, field: "name", previous: .name(previous), current: .name(next))
    }
    func reviewedGroupAnnouncement(room: String, previous: Bool, on: Bool) async throws -> WireConversationSummary {
        try await reviewedGroupMetadata(room: room, field: "broadcast", previous: .announcement(previous), current: .announcement(on))
    }
    private func reviewedGroupMetadata(room: String, field: String, previous: ReviewedGroupValue,
                                       current: ReviewedGroupValue) async throws -> WireConversationSummary {
        guard !userId.isEmpty, authToken?.isEmpty == false,
              room.range(of: #"^g_[A-Za-z0-9_-]{1,126}$"#, options: .regularExpression) != nil else {
            throw Failure(kind: .validation, message: "Review the current group setting before saving.")
        }
        let expected = field == "name" ? "expectedName" : "expectedBroadcast"
        let bytes = try await patchRaw("/api/conversations/" + room, body: [
            "requesterId": userId, expected: previous.json, field: current.json
        ], rejectsRedirects: true)
        struct Proof: Decodable {
            let version: Int; let ownerId: String; let roomId: String; let field: String
            let previous: ReviewedGroupValue; let current: ReviewedGroupValue
        }
        struct Verdict: Decodable { let groupMetadataReceipt: Proof; let conversation: WireConversationSummary }
        let result = try decoder.decode(Verdict.self, from: bytes)
        let proof = result.groupMetadataReceipt, group = result.conversation
        let valueMatches: Bool = switch current {
        case .name(let name): group.name == name
        case .announcement(let on): group.broadcastMode == on
        }
        guard proof.version == 1, proof.ownerId == userId, proof.roomId == room, proof.field == field,
              proof.previous == previous, proof.current == current, group.id == room, group.isGroup, valueMatches,
              group.members.contains(where: { $0.id == userId && $0.role == "admin" }) else {
            throw Failure(kind: .server, message: "The confirmed setting did not match this account and group.")
        }
        return group
    }

    func setReviewedGroupPhoto(room: String, previous: String?, selected: String,
                               stillReviewing: @MainActor () -> Bool) async throws -> WireConversationSummary {
        let expected = previous ?? ""
        let path = #"^/api/uploads/[a-f0-9]{32}[.](jpg|png|webp)$"#
        guard !userId.isEmpty, authToken?.isEmpty == false,
              room.range(of: #"^g_[A-Za-z0-9_-]{1,126}$"#, options: .regularExpression) != nil,
              expected.isEmpty || expected.range(of: path, options: .regularExpression) != nil,
              selected != expected, selected.range(of: path, options: .regularExpression) != nil,
              await stillReviewing() else {
            throw Failure(kind: .validation, message: "Reopen group info to review the current photo.")
        }
        struct Receipt: Decodable {
            let version: Int
            let ownerId: String
            let roomId: String
            let previous: String
            let current: String
        }
        struct Envelope: Decodable {
            let groupPhotoReceipt: Receipt
            let conversation: WireConversationSummary
        }
        do {
            let data = try await patchRaw("/api/conversations/" + room, body: [
                "requesterId": userId, "expectedPhoto": expected, "photo": selected
            ], rejectsRedirects: true)
            let result = try decoder.decode(Envelope.self, from: data)
            let proof = result.groupPhotoReceipt, row = result.conversation
            guard proof.version == 1, proof.ownerId == userId, proof.roomId == room,
                  proof.previous == expected, proof.current == selected, row.id == room, row.isGroup,
                  row.photo == selected, row.members.filter({ $0.id == userId }).count == 1 else {
                throw Failure(kind: .server, message: "The group photo did not match this request.")
            }
            try Task.checkCancellation()
            guard await stillReviewing() else { throw CancellationError() }
            return row
        } catch {
            try Task.checkCancellation()
            let original = error
            if let failure = error as? Failure {
                if let status = failure.status {
                    guard status == 408 || (500...599).contains(status) else { throw original }
                } else if ![.network, .server, .unknown].contains(failure.kind) { throw original }
            } else if !(error is DecodingError) && !(error is URLError) { throw original }
            guard await stillReviewing(),
                  let current = try? await conversationDetail(id: room, userId: userId),
                  current.id == room, current.isGroup, current.photo == selected,
                  current.members.filter({ $0.id == userId }).count == 1 else { throw original }
            try Task.checkCancellation()
            guard await stillReviewing() else { throw CancellationError() }
            do { try await confirmGroupPhoto(room: room, path: selected, requireOwnSelection: true) }
            catch { try Task.checkCancellation(); throw original }
            guard await stillReviewing() else { throw CancellationError() }
            return current
        }
    }

    public func patchConversation(
        _ conversationId: String,
        requesterId: String,
        name: String? = nil,
        photo: String?? = nil,
        broadcast: Bool? = nil,
        screenPrivacy: Bool? = nil,
    ) async throws -> WireConversationSummary {
        guard !requesterId.isEmpty, requesterId == userId else {
            throw Failure(kind: .validation, message: "The room settings owner changed. Reopen group info.")
        }
        var body: [String: Any] = ["requesterId": requesterId]
        if let name { body["name"] = name }
        if let photo { body["photo"] = photo ?? "" } // nil-in-optional = clear ('')
        if let broadcast { body["broadcast"] = broadcast }
        if let screenPrivacy { body["screenPrivacy"] = screenPrivacy }
        let data = try await patchRaw("/api/conversations/\(q(conversationId))", body: body)
        let result = try WireConversationEnvelope.extract(from: data)
        let root = try JSONSerialization.jsonObject(with: data) as? [String: Any]
        let fields = (root?["conversation"] as? [String: Any]) ?? root
        guard result.id == conversationId, result.members.contains(where: { $0.id == requesterId }),
              (name == nil && photo == nil && broadcast == nil) || result.isGroup,
              name == nil || !(result.name ?? "").trimmingCharacters(in: .whitespacesAndNewlines).isEmpty,
              photo == nil || fields?.keys.contains("photo") == true,
              broadcast == nil || result.broadcastMode != nil,
              screenPrivacy == nil || result.screenPrivacy != nil else {
            throw Failure(kind: .server, message: "Room settings couldn't be confirmed. Refresh group info.")
        }
        return result
    }

    /// POST /api/conversations/{id}/members { requesterId, userIds } -
    /// admin-only add (dups deduped server-side) → { conversation, added }.
    public func addMembers(_ conversationId: String, requesterId: String, userIds: [String]) async throws -> [String] {
        guard requesterId == userId, authToken?.isEmpty == false else {
            throw Failure(kind: .auth, message: "Sign in to manage this group.")
        }
        let native = conversationId.hasPrefix("g_")
        var body: [String: Any] = ["requesterId": requesterId, "userIds": userIds]
        if native { body["reviewVersion"] = 1 }
        let data = try await postRaw("/api/conversations/\(q(conversationId))/members", body: body, rejectsRedirects: true)
        guard let added = try envelope(WireMembersAdded.self, from: data).added,
              Set(added).count == added.count, Set(added).isSubset(of: Set(userIds)) else {
            throw Failure(kind: .server, message: "Member additions couldn't be confirmed. Refresh group info before retrying.")
        }
        if native {
            struct Proof: Decodable {
                let version: Int; let operation: String; let ownerId: String; let roomId: String; let requested: [String]; let added: [String]
            }
            struct Verdict: Decodable { let ok: Bool; let groupTransition: Proof; let conversation: WireConversationSummary }
            let receipt = try decoder.decode(Verdict.self, from: data)
            let proof = receipt.groupTransition, room = receipt.conversation
            let current = Set(room.members.map(\.id))
            guard receipt.ok, proof.version == 1, proof.operation == "add", proof.ownerId == userId,
                  proof.roomId == conversationId, proof.requested == userIds, proof.added == added,
                  room.id == conversationId, room.isGroup, current.contains(userId), Set(userIds).isSubset(of: current) else {
                throw Failure(kind: .server, message: "Member additions did not match this group and selection.")
            }
        }
        return added
    }

    /// PATCH /api/conversations/{id}/members { requesterId, userId, role } -
    /// admin-only role set ("admin" | "member"); last-admin demote 400s.
    /// → { conversation } refreshed detail.
    public func setMemberRole(_ conversationId: String, requesterId: String, userId: String, role: String) async throws -> WireConversationSummary {
        let data = try await patchRaw(
            "/api/conversations/\(q(conversationId))/members",
            body: ["requesterId": requesterId, "userId": userId, "role": role],
        )
        return try WireConversationEnvelope.extract(from: data)
    }

    /// DELETE /api/conversations/{id}/members/{userId} { requesterId } -
    /// kick a NON-admin member (self-kick 400, admin target 403).
    public func kickMember(_ conversationId: String, requesterId: String, userId: String) async throws {
        try await deleteEmpty(
            "/api/conversations/\(q(conversationId))/members/\(q(userId))",
            body: ["requesterId": requesterId],
        )
    }

    func reviewedGroupMemberChange(room: String, member: String, previous: String, next: String?) async throws -> WireConversationSummary? {
        guard authToken?.isEmpty == false, !userId.isEmpty, member != userId,
              room.range(of: #"^g_[A-Za-z0-9_-]{1,126}$"#, options: .regularExpression) != nil,
              member.range(of: #"^[A-Za-z0-9_-]{1,128}$"#, options: .regularExpression) != nil,
              ["admin", "member"].contains(previous), next != previous,
              next.map({ ["admin", "member"].contains($0) }) ?? (previous == "member") else {
            throw Failure(kind: .validation, message: "Review this member's current role.")
        }
        var body: [String: Any] = ["requesterId": userId, "expectedRole": previous]
        if let next { body["role"] = next }
        let route = "/api/conversations/\(q(room))/members/\(q(member))"
        let bytes: Data
        if next == nil { bytes = try await deleteRaw(route, body: body, rejectsRedirects: true) }
        else { bytes = try await patchRaw(route, body: body, rejectsRedirects: true) }
        struct Proof: Decodable {
            let version: Int
            let ownerId: String
            let roomId: String
            let memberId: String
            let previousRole: String
            let role: String
            let active: Bool
        }
        struct Verdict: Decodable {
            let ok: Bool
            let memberChange: Proof
            let conversation: WireConversationSummary?
        }
        let result = try decoder.decode(Verdict.self, from: bytes)
        let proof = result.memberChange
        guard result.ok, proof.version == 1, proof.ownerId == userId, proof.roomId == room,
              proof.memberId == member, proof.previousRole == previous, proof.role == (next ?? ""),
              proof.active == (next != nil) else {
            throw Failure(kind: .server, message: "The response did not match the reviewed member change.")
        }
        if let next {
            guard let group = result.conversation, group.id == room, group.isGroup,
                  group.members.contains(where: { $0.id == userId && $0.role == "admin" }),
                  group.members.contains(where: { $0.id == member && $0.role == next }) else {
                throw Failure(kind: .server, message: "The new group role could not be confirmed.")
            }
        }
        return result.conversation
    }

    /// DELETE /api/conversations/{id}/members { requesterId } - leave the
    /// group (last-admin succession server-side) → { ok, remainingMembers,
    /// promotedUserId? }.
    public func leaveGroup(_ conversationId: String, requesterId: String) async throws -> WireLeaveResult {
        guard requesterId == userId, authToken?.isEmpty == false else {
            throw Failure(kind: .auth, message: "Sign in before leaving this group.")
        }
        let native = conversationId.hasPrefix("g_")
        var body: [String: Any] = ["requesterId": requesterId]
        if native { body["reviewVersion"] = 1 }
        let data = try await deleteRaw("/api/conversations/\(q(conversationId))/members", body: body, rejectsRedirects: true)
        let result = try envelope(WireLeaveResult.self, from: data)
        if native {
            struct Proof: Decodable { let version: Int; let operation: String; let ownerId: String; let roomId: String; let memberId: String; let active: Bool }
            struct Verdict: Decodable { let groupTransition: Proof }
            let proof = try decoder.decode(Verdict.self, from: data).groupTransition
            guard result.ok == true, proof.version == 1, proof.operation == "leave", proof.ownerId == userId,
                  proof.memberId == userId, proof.roomId == conversationId, !proof.active,
                  let remaining = result.remainingMembers, (0...249).contains(remaining), result.promotedUserId != userId else {
                throw Failure(kind: .server, message: "Departure did not match the reviewed account and group.")
            }
        }
        return result
    }

    /// POST /api/conversations/{id}/invite { requesterId, regenerate? } -
    /// admin-only lazy-create/rotate → { inviteCode }. The shareable link is
    /// "pulse://invite/<code>" (deep-link F-DL) with the web's /join/<code>
    /// shape mirrored by JoinInviteSheet.
    public func inviteCreate(_ conversationId: String, requesterId: String, regenerate: Bool,
                             reviewedCode: String? = nil) async throws -> String {
        guard authToken?.isEmpty == false, !userId.isEmpty, requesterId == userId else {
            throw Failure(kind: .auth, message: "Sign in again to manage this group link.")
        }
        let native = conversationId.hasPrefix("g_")
        var body: [String: Any] = ["requesterId": requesterId, "regenerate": regenerate]
        if native && regenerate {
            guard let reviewedCode else { throw Failure(kind: .validation, message: "Review the current group link before replacing it.") }
            body["expectedCode"] = reviewedCode
        }
        let data = try await postRaw("/api/conversations/\(q(conversationId))/invite", body: body, rejectsRedirects: true)
        let decoded = try envelope(WireInviteCode.self, from: data)
        guard let code = decoded.inviteCode, (try? checkedInviteCode(code)) == code,
              !native || (decoded.inviteVersion == 1 && decoded.ownerId == userId && decoded.conversationId == conversationId &&
                  PulseFormat.date(decoded.inviteExpiresAt ?? "") != nil) else {
            throw Failure(kind: .server, message: "The group invite was not confirmed.")
        }
        return code
    }

    func revokeReviewedGroupInvite(_ room: String, code: String) async throws {
        let exact = try checkedInviteCode(code)
        guard room.hasPrefix("g_"), code == exact, !userId.isEmpty, authToken?.isEmpty == false else {
            throw Failure(kind: .validation, message: "Review the current group link before disabling it.")
        }
        struct Receipt: Decodable { let inviteVersion: Int; let ownerId: String; let conversationId: String; let ok: Bool; let revoked: Bool }
        let data = try await deleteRaw("/api/conversations/\(q(room))/invite",
            body: ["requesterId": userId, "expectedCode": exact], rejectsRedirects: true)
        let result = try decoder.decode(Receipt.self, from: data)
        guard result.inviteVersion == 1, result.ownerId == userId, result.conversationId == room, result.ok, result.revoked else {
            throw Failure(kind: .server, message: "Invite revocation could not be confirmed.")
        }
    }

    /// PATCH /api/conversations/{id}/disappearing { userId, ttlSeconds } -
    /// participant-level TTL (presets 0 · 1d · 1w · 30d server-gated).
    public func setDisappearingTtl(_ conversationId: String, userId: String, ttlSeconds: Int,
                                   reviewed: WireConversationSummary) async throws -> WireConversationSummary {
        guard authToken?.isEmpty == false, !userId.isEmpty, userId == self.userId, reviewed.id == conversationId,
              reviewed.members.contains(where: { $0.id == userId }),
              let previous = reviewed.ttlSeconds,
              [0, 86_400, 604_800, 2_592_000].contains(previous),
              [0, 86_400, 604_800, 2_592_000].contains(ttlSeconds) else {
            throw Failure(kind: .validation, message: "Review the current disappearing-message timer.")
        }
        struct TimerReceipt: Decodable {
            let version: Int
            let conversationId: String
            let userId: String
            let previousTtlSeconds: Int
            let previousTtlRevision: Int64
            let ttlSeconds: Int
            let ttlRevision: Int64
        }
        struct Acknowledgement: Decodable { let timerReceipt: TimerReceipt }
        guard let revision = reviewed.ttlRevision, revision >= 0, revision < Int64.max else {
            throw Failure(kind: .validation, message: "Refresh the disappearing-message timer.")
        }
        let data = try await patchRaw("/api/conversations/\(q(conversationId))/disappearing",
            body: ["userId": userId, "ttlSeconds": ttlSeconds, "expectedTtlSeconds": previous, "expectedTtlRevision": revision],
            rejectsRedirects: true)
        let result = try WireConversationEnvelope.extract(from: data)
        let unconfirmed = Failure(kind: .server, message: "The timer change wasn't confirmed. Refresh chat info.")
        guard result.id == conversationId, result.members.contains(where: { $0.id == userId }),
              result.ttlSeconds == ttlSeconds else { throw unconfirmed }
        let next = revision + (previous == ttlSeconds ? 0 : 1)
        guard let proof = try? decoder.decode(Acknowledgement.self, from: data).timerReceipt,
              proof.version == 1, proof.conversationId == conversationId, proof.userId == userId,
              proof.previousTtlSeconds == previous, proof.previousTtlRevision == revision,
              proof.ttlSeconds == ttlSeconds, proof.ttlRevision == next,
              result.ttlRevision == next else { throw unconfirmed }
        return result
    }

    /// PATCH /api/conversations/{id}/slow-mode { userId, seconds } -
    /// admin-only member throttle (presets 0/5/10/30/60/300).
    public func setSlowMode(_ conversationId: String, userId: String, seconds: Int, reviewedSeconds: Int) async throws -> Int {
        guard authToken?.isEmpty == false, !userId.isEmpty, userId == self.userId else {
            throw Failure(kind: .validation, message: "The room settings owner changed. Reopen chat info.")
        }
        let data = try await patchRaw(
            "/api/conversations/\(q(conversationId))/slow-mode",
            body: ["userId": userId, "seconds": seconds, "expectedSeconds": reviewedSeconds],
            rejectsRedirects: true)
        struct Receipt: Decodable {
            let ok: Bool
            let slowModeReceiptVersion: Int
            let conversationId: String
            let userId: String
            let previousSeconds: Int
            let slowModeSeconds: Int
        }
        guard let result = try? decoder.decode(Receipt.self, from: data),
              result.ok, result.slowModeReceiptVersion == 1, result.conversationId == conversationId,
              result.userId == userId, result.previousSeconds == reviewedSeconds, result.slowModeSeconds == seconds else {
            throw Failure(kind: .server, message: "Slow-mode change couldn't be confirmed. Refresh group info.")
        }
        return seconds
    }

    // REM-B F-MS-18 - scheduled sends

    private struct ScheduledReceipt: Decodable {
        let scheduleVersion: Int
        let clientId: String?
        let replayed: Bool?
        let userId: String
        let conversationId: String
        let items: [WireScheduledItem]?
        let hasMore: Bool?
        let nextCursor: String?
        let item: WireScheduledItem?
        let scheduledId: String?
        let cancelled: Bool?
        let ok: Bool?
    }
    private func validateScheduledScope(_ value: ScheduledReceipt, room: String? = nil) throws {
        guard value.scheduleVersion == 1, value.userId == userId, !userId.isEmpty, !value.conversationId.isEmpty,
              room == nil || value.conversationId == room else {
            throw Failure(kind: .server, message: "Scheduled-message ownership was not confirmed.")
        }
    }
    private func validateScheduled(_ row: WireScheduledItem, room: String) throws {
        guard !row.id.isEmpty, row.conversationId == room, !row.content.isEmpty, row.sentAt == nil,
              PulseFormat.date(row.scheduledAt) != nil,
              row.cancelledAt == nil || PulseFormat.date(row.cancelledAt) != nil else {
            throw Failure(kind: .server, message: "Invalid scheduled message.")
        }
    }
    public func scheduledMessages(conversationId: String, current: @MainActor () -> Bool = { true }) async throws -> [WireScheduledItem] {
        var rows: [WireScheduledItem] = [], ids = Set<String>(), cursors = Set<String>()
        var cursor: String?, bytes = 0
        for _ in 0..<100 {
            try Task.checkCancellation()
            guard await current() else { throw CancellationError() }
            let page: ScheduledReceipt = try await signedFreshRead("/api/conversations/\(q(conversationId))/scheduled?userId=\(q(userId))" + (cursor.map { "&cursor=\(q($0))" } ?? ""))
            try Task.checkCancellation()
            guard await current() else { throw CancellationError() }
            try validateScheduledScope(page, room: conversationId)
            guard let items = page.items, items.count <= 50, let more = page.hasMore,
                  more ? (page.nextCursor?.isEmpty == false && !items.isEmpty) : page.nextCursor == nil else {
                throw Failure(kind: .server, message: "Scheduled list was not completely confirmed.")
            }
            for row in items {
                try validateScheduled(row, room: conversationId)
                guard ids.insert(row.id).inserted else { throw Failure(kind: .server, message: "Scheduled list changed while loading. Retry.") }
                bytes += row.content.utf8.count
            }
            guard bytes <= 8 * 1024 * 1024 else { throw Failure(kind: .server, message: "Scheduled list is too large to confirm safely.") }
            rows.append(contentsOf: items)
            if !more { return rows }
            guard let next = page.nextCursor, cursors.insert(next).inserted else { throw Failure(kind: .server, message: "Scheduled list cursor repeated. Retry.") }
            cursor = next
        }
        throw Failure(kind: .server, message: "Scheduled list exceeded the safe page limit. No partial list was applied.")
    }
    private func scheduledCreationIntent(conversationId: String, content: String, when: String) throws -> [String] {
        guard let date = PulseFormat.date(when) else { throw Failure(kind: .validation, message: "Invalid schedule time.") }
        let millis = date.timeIntervalSince1970 * 1000
        guard millis.isFinite, millis >= Double(Int64.min), millis < Double(Int64.max) else {
            throw Failure(kind: .validation, message: "Schedule time is out of range.")
        }
        return [PulseWalletOperations.gatewayKey(baseURL), userId, "scheduled-send", conversationId,
            content.trimmingCharacters(in: .whitespacesAndNewlines), String(Int64(millis.rounded(.towardZero)))]
    }

    func prepareScheduledCreation(conversationId: String, content: String, scheduledAtIso: String) async throws -> String {
        try await creationOperations.begin(try scheduledCreationIntent(conversationId: conversationId,content: content,when: scheduledAtIso))
    }
    public func scheduleMessage(conversationId: String, content: String, scheduledAtIso: String, clientId: String? = nil) async throws -> WireScheduledItem {
        guard authToken?.isEmpty == false, !userId.isEmpty else { throw Failure(kind: .auth, message: "Sign in again.") }
        let id: String
        if let clientId { id = clientId }
        else { id = try await prepareScheduledCreation(conversationId: conversationId,content: content,scheduledAtIso: scheduledAtIso) }
        // Do not retire on terminal refusal: retry must never resurrect a cancelled/delivered schedule.
        let data = try await postRaw("/api/conversations/\(q(conversationId))/scheduled/create-v2",
            body: ["senderId": userId, "content": content, "scheduledAt": scheduledAtIso, "clientId": id], rejectsRedirects: true)
        let receipt = try decoder.decode(ScheduledReceipt.self, from: data)
        try validateScheduledScope(receipt, room: conversationId)
        guard receipt.clientId == id, receipt.replayed != nil,
              var row = receipt.item, row.content.utf16.elementsEqual(content.trimmingCharacters(in: .whitespacesAndNewlines).utf16),
              row.sentAt == nil, row.cancelledAt == nil, row.cancelledReason == nil,
              let actual = PulseFormat.date(row.scheduledAt), let expected = PulseFormat.date(scheduledAtIso),
              abs(actual.timeIntervalSince(expected)) < 0.001 else {
            throw Failure(kind: .server, message: "The requested scheduled message was not confirmed. Retry the same details.")
        }
        try validateScheduled(row, room: conversationId)
        row.creationClientId = id
        try Task.checkCancellation()
        return row
    }

    public func acknowledgeScheduledCreation(_ item: WireScheduledItem) async throws {
        guard let id = item.creationClientId else { return }
        try await creationOperations.finish(try scheduledCreationIntent(conversationId: item.conversationId,
            content: item.content, when: item.scheduledAt), id: id)
    }
    public func cancelScheduled(_ id: String) async throws {
        guard authToken?.isEmpty == false, !userId.isEmpty else { throw Failure(kind: .auth, message: "Sign in again.") }
        let data = try await deleteRaw("/api/scheduled/\(q(id))", body: ["requesterId": userId], rejectsRedirects: true)
        let receipt = try decoder.decode(ScheduledReceipt.self, from: data)
        try validateScheduledScope(receipt)
        guard receipt.scheduledId == id, receipt.ok == true, receipt.cancelled == true else {
            throw Failure(kind: .server, message: "Scheduled cancellation was not confirmed.")
        }
    }

    // R1-W2B - translation + quick phrases (F-MD-06 / F-MS-29)

    /// POST /api/messages/{id}/translate { userId, lang? } → { message }.
    /// LLM translation persisted per language (translate/route.ts:36-120);
    /// a cached lang returns instantly, 502 = service down. The fresh row
    /// carries message.translations - relays as translation:added to peers.
    public func translateMessage(id: String, lang: String = "en") async throws -> WireChatMessage {
        let data = try await postRaw(
            "/api/messages/\(q(id))/translate",
            body: ["userId": userId, "lang": lang],
            timeoutCap: 30,
        )
        return try WireMessageEnvelope.extract(from: data)
    }

    private func nativeQuickPhrase(_ id: String) -> Bool {
        id.range(of: #"^qp_[0-9a-f]{32}$"#, options: .regularExpression) != nil
    }

    private struct QuickPhraseProof: Decodable {
        let phrasesVersion: Int?
        let userId: String?
        let clientId: String?
        let phraseId: String?
        let previousRevision: Int64?
        let ok: Bool?
        let deleted: Bool?
        let listRev: Int?
    }

    private func phraseProof(_ bytes: Data, clientId: String? = nil) throws -> QuickPhraseProof {
        let proof = try decoder.decode(QuickPhraseProof.self, from: bytes)
        guard proof.phrasesVersion == 1, proof.userId == userId, (proof.listRev ?? -1) >= 0,
              clientId == nil || proof.clientId == clientId else {
            throw Failure(kind: .validation, message: "The signed phrase receipt did not match this account.")
        }
        return proof
    }

    public func quickPhrases() async throws -> [WireQuickPhrase] {
        var request = URLRequest(url: url("/api/users/\(q(userId))/phrases"))
        request.cachePolicy = .reloadIgnoringLocalCacheData
        let bytes = try await send(request, rejectsRedirects: true)
        let page = try decoder.decode(WirePhrasesPage.self, from: bytes)
        guard let phrases = page.phrases, phrases.count <= 12, Set(phrases.map(\.id)).count == phrases.count,
              phrases.allSatisfy({ !$0.id.isEmpty && !$0.text.isEmpty && ($0.position ?? -1) >= 0 }),
              (page.listRev ?? -1) >= 0 else {
            throw Failure(kind: .server, message: "Quick phrases were not confirmed.")
        }
        let marker = try decoder.decode(QuickPhraseProof.self, from: bytes)
        if marker.phrasesVersion != nil || phrases.contains(where: { nativeQuickPhrase($0.id) }) {
            _ = try phraseProof(bytes)
            guard phrases.allSatisfy({ nativeQuickPhrase($0.id) && ($0.phraseRevision ?? 0)>0 }) else {
                throw Failure(kind: .validation, message: "Invalid signed phrase list.")
            }
        }
        return phrases
    }

    private func runPhraseIntent<T>(kind: String, phraseId: String, text: String?, revision: Int64?,
        operation: (String) async throws -> T) async throws -> T {
        var payload: [String: String] = ["_gateway": baseURL.absoluteString]
        if let text { payload["text"] = text.trimmingCharacters(in: .whitespacesAndNewlines) }
        if let revision { payload["revision"] = String(revision) }
        guard authToken?.isEmpty == false, let intent = await PulseSection8Journal.shared.enqueueOrReusePhrase(
            owner: userId, kind: kind, target: phraseId, payload: payload) else {
            throw Failure(kind: .validation, message: "Could not save this quick phrase request.")
        }
        do {
            try Task.checkCancellation()
            let result = try await operation(intent.clientId)
            try Task.checkCancellation()
            await PulseSection8Journal.shared.confirm(owner: userId, clientId: intent.clientId)
            return result
        } catch let failure as Failure where [400,403,404].contains(failure.status ?? 0) ||
            failure.status == 410 && failure.code == "phrase_operation_gone" && failure.receiptClientId == intent.clientId {
            try Task.checkCancellation()
            await PulseSection8Journal.shared.confirm(owner: userId, clientId: intent.clientId)
            throw failure
        }
    }

    public func createQuickPhrase(text: String, clientId: String? = nil) async throws -> WireQuickPhrase {
        if let clientId { return try await postQuickPhrase(text: text, id: nil, revision: nil, clientId: clientId) }
        return try await runPhraseIntent(kind: "phrase-create", phraseId: "", text: text, revision: nil) {
            try await postQuickPhrase(text: text, id: nil, revision: nil, clientId: $0)
        }
    }

    func editQuickPhrase(id: String, text: String, revision: Int64?, clientId: String? = nil) async throws -> WireQuickPhrase {
        if let clientId { return try await postQuickPhrase(text: text, id: id, revision: revision, clientId: clientId) }
        return try await runPhraseIntent(kind: "phrase-edit", phraseId: id, text: text, revision: revision) {
            try await postQuickPhrase(text: text, id: id, revision: revision, clientId: $0)
        }
    }

    private func postQuickPhrase(text: String, id: String?, revision: Int64?, clientId: String) async throws -> WireQuickPhrase {
        var body: [String: Any] = ["text": text, "clientId": clientId]
        let path = "/api/users/\(q(userId))/phrases"
        let bytes: Data
        if let id {
            body["phraseId"] = id
            if let revision { body["expectedRevision"] = revision }
            bytes = try await patchRaw(path, body: body, rejectsRedirects: true)
        } else {
            bytes = try await postRaw(path, body: body, rejectsRedirects: true)
        }
        let envelope = try decoder.decode(WirePhraseEnvelope.self, from: bytes)
        guard let phrase = envelope.phrase, envelope.replayed != nil, (envelope.listRev ?? -1) >= 0,
              !phrase.id.isEmpty, !phrase.text.isEmpty, (phrase.position ?? -1) >= 0, id == nil || phrase.id == id else {
            throw Failure(kind: .validation, message: "The phrase change was not confirmed.")
        }
        let native = nativeQuickPhrase(phrase.id)
        if native {
            let proof = try phraseProof(bytes, clientId: clientId)
            guard proof.phraseId == phrase.id, (phrase.phraseRevision ?? 0)>0,
                  id == nil || (revision != nil && proof.previousRevision == revision) else {
                throw Failure(kind: .validation, message: "The phrase revision was not confirmed.")
            }
        }
        guard (native && envelope.replayed == true) || phrase.text == text.trimmingCharacters(in: .whitespacesAndNewlines) else {
            throw Failure(kind: .validation, message: "The confirmed phrase did not match the request.")
        }
        return phrase
    }

    public func deleteQuickPhrase(_ phraseId: String, clientId: String? = nil, revision: Int64? = nil) async throws {
        if let clientId { try await deleteQuickPhraseCore(phraseId, revision: revision, clientId: clientId); return }
        try await runPhraseIntent(kind: "phrase-delete", phraseId: phraseId, text: nil, revision: revision) {
            try await deleteQuickPhraseCore(phraseId, revision: revision, clientId: $0)
        }
    }

    private func deleteQuickPhraseCore(_ phraseId: String, revision: Int64?, clientId: String) async throws {
        let native = nativeQuickPhrase(phraseId)
        if native && revision == nil { throw Failure(kind: .validation, message: "Review the current phrase before deleting.") }
        var path = "/api/users/\(q(userId))/phrases?phraseId=\(q(phraseId))&clientId=\(q(clientId))"
        if let revision { path += "&expectedRevision=\(revision)" }
        var request = URLRequest(url: url(path))
        request.httpMethod = "DELETE"
        request.setValue("application/json", forHTTPHeaderField: "Content-Type")
        request.httpBody = try JSONSerialization.data(withJSONObject: ["userId": userId])
        let bytes = try await send(request, rejectsRedirects: true)
        let receipt: QuickPhraseProof
        if native { receipt = try phraseProof(bytes, clientId: clientId) }
        else { receipt = try decoder.decode(QuickPhraseProof.self, from: bytes) }
        guard receipt.ok == true, receipt.deleted == true, receipt.userId == userId, receipt.phraseId == phraseId,
              (receipt.listRev ?? -1) >= 0, !native || receipt.previousRevision == revision else {
            throw Failure(kind: .validation, message: "Phrase deletion was not confirmed.")
        }
    }

    // R2-B - AI recap · automations · webhooks · per-viewer veil

    /// POST /api/ai/recap { userId, conversationId } → { recap, basedOn,
    /// cached }. Server gates: 409 below 5 live messages, 502 LLM down -
    /// both throw with the route's verbatim error copy (no fake text here).
    /// The recap is a live LLM call, so the timeout rides the translate cap
    /// (30 s) instead of the house 6 s fail-fast.
    public func aiRecap(conversationId: String) async throws -> WireRecapResult {
        let data = try await postRaw(
            "/api/ai/recap",
            body: ["userId": userId, "conversationId": conversationId],
            timeoutCap: 30,
        )
        return try envelope(WireRecapResult.self, from: data)
    }

    /// GET /api/conversations/{id}/automations?userId=[&limit=&cursor=] →
    /// { automations, revision, page } (participant-only; rows createdAt
    /// desc, creator chip included). Section 12: limit/cursor ride the query
    /// only when set - the legacy no-params call still opens the first page.
    public func automations(conversationId: String, limit: Int? = nil, cursor: String? = nil) async throws -> [WireAutomation] {
        try await automationsPage(conversationId: conversationId, limit: limit, cursor: cursor).automations ?? []
    }

    /// The full automation page verdict (rows + revision + nextCursor) so a
    /// caller can walk the bounded page walk past the legacy single-call
    /// boundary (cursor is the opaque "<epochMs>.<id>" keyset stamp).
    public func automationsPage(conversationId: String, limit: Int? = nil, cursor: String? = nil) async throws -> WireAutomationsPage {
        var path = "/api/conversations/\(q(conversationId))/automations?userId=\(q(userId))"
        if let limit { path += "&limit=\(limit)" }
        if let cursor { path += "&cursor=\(q(cursor))" }
        let page: WireAutomationsPage = try await get(path)
        guard let rows = page.automations, Set(rows.map(\.id)).count == rows.count else { throw Failure(kind: .server, message: "Automation list was not confirmed.") }
        for row in rows { try validateAutomation(row); guard row.conversationId == conversationId else { throw Failure(kind: .server, message: "Wrong automation room.") } }
        return page
    }

    /// POST /api/conversations/{id}/automations { userId, trigger, reply,
    /// clientId? } → 201 { automation, revision, replayed? } (admin-only; 409
    /// duplicate trigger verbatim). Section 12 item 1: the CALLER passes the
    /// journaled clientId - a lost-ACK retry replays the SAME rule and a
    /// receipt without the replay flag is refused.
    public func createAutomation(conversationId: String, trigger: String, reply: String, clientId: String? = nil) async throws -> WireAutomation {
        var body: [String: Any] = ["userId": userId, "trigger": trigger, "reply": reply]
        if let clientId { body["clientId"] = clientId }
        let data = try await postRaw(
            "/api/conversations/\(q(conversationId))/automations",
            body: body,
        )
        let envelope = try decoder.decode(WireAutomationEnvelope.self, from: data)
        if clientId != nil {
            guard envelope.replayed != nil, (envelope.revision ?? -1) >= 0 else {
                throw Failure(kind: .server, message: "Automation replay receipt was not confirmed.")
            }
        }
        guard let row = envelope.automation else {
            throw Failure(kind: .server, message: "Automation creation was not confirmed.")
        }
        try validateAutomation(row)
        guard row.conversationId == conversationId, row.trigger == trigger.trimmingCharacters(in: .whitespacesAndNewlines),
              row.reply == reply.trimmingCharacters(in: .whitespacesAndNewlines), row.enabled == true else {
            throw Failure(kind: .server, message: "Automation creation was not confirmed.")
        }
        return row
    }

    /// PATCH /api/automations/{id} { userId, enabled?/trigger?/reply? }
    /// → { automation } - admin-only flip / R41 trigger rename / reply edit.
    public func updateAutomation(
        _ id: String,
        enabled: Bool? = nil,
        trigger: String? = nil,
        reply: String? = nil,
    ) async throws -> WireAutomation {
        var body: [String: Any] = ["userId": userId]
        if let enabled { body["enabled"] = enabled }
        if let trigger { body["trigger"] = trigger }
        if let reply { body["reply"] = reply }
        let data = try await patchRaw("/api/automations/\(q(id))", body: body)
        let row = try confirmedAutomation(data)
        guard row.id == id, enabled == nil || row.enabled == enabled,
              trigger == nil || row.trigger == trigger?.trimmingCharacters(in: .whitespacesAndNewlines),
              reply == nil || row.reply == reply?.trimmingCharacters(in: .whitespacesAndNewlines) else {
            throw Failure(kind: .server, message: "Automation changes were not confirmed.")
        }
        return row
    }

    /// DELETE /api/automations/{id} { userId, clientId? } → { ok, deleted,
    /// automationId, userId, revision, replayed? } (admin-only). Section 12
    /// item 1: the journaled clientId replays the SAME verdict even though
    /// the row is gone. The owner rides the JSON body, so the identity rides
    /// the body too (the route pairs them).
    public func deleteAutomation(_ id: String, clientId: String? = nil) async throws {
        var body: [String: Any] = ["userId": userId]
        if let clientId { body["clientId"] = clientId }
        let data = try await deleteRaw("/api/automations/\(q(id))", body: body)
        try confirmedControlDeletion(data, target: id, automation: true)
    }

    /// GET /api/webhooks?conversationId=&requesterId=[&limit=&cursor=] →
    /// { webhooks, revision, page } (admin-only; rows createdAt asc and they
    /// include posting credentials). Section 12: limit/cursor ride the query
    /// only when set.
    public func webhooks(conversationId: String, limit: Int? = nil, cursor: String? = nil) async throws -> [WireWebhook] {
        try await webhooksPage(conversationId: conversationId, limit: limit, cursor: cursor).webhooks ?? []
    }

    /// The full webhook page verdict (rows + revision + nextCursor) so a
    /// caller can walk the bounded page walk (createdAt asc keyset).
    public func webhooksPage(conversationId: String, limit: Int? = nil, cursor: String? = nil) async throws -> WireWebhooksPage {
        var path = "/api/webhooks?conversationId=\(q(conversationId))&requesterId=\(q(userId))"
        if let limit { path += "&limit=\(limit)" }
        if let cursor { path += "&cursor=\(q(cursor))" }
        let page: WireWebhooksPage = try await get(path)
        guard let rows = page.webhooks, Set(rows.map(\.id)).count == rows.count else { throw Failure(kind: .server, message: "Webhook list was not confirmed.") }
        try rows.forEach { try validateWebhook($0) }
        return page
    }

    /// POST /api/webhooks { conversationId, name, requesterId, clientId? } →
    /// 201 WebhookDTO + replayed? (admin-only create; token is
    /// server-generated). Section 12 item 1: the CALLER passes the journaled
    /// clientId - a lost-ACK retry replays the SAME token.
    public func createWebhook(conversationId: String, name: String, clientId: String? = nil) async throws -> WireWebhook {
        var body: [String: Any] = ["conversationId": conversationId, "name": name, "requesterId": userId]
        if let clientId { body["clientId"] = clientId }
        let data = try await postRaw("/api/webhooks", body: body)
        let row = try decoder.decode(WireWebhook.self, from: data)
        try validateWebhook(row)
        guard row.name == name.trimmingCharacters(in: .whitespacesAndNewlines), row.createdBy == userId else {
            throw Failure(kind: .server, message: "Webhook creation was not confirmed.")
        }
        if clientId != nil {
            // A receipt without the replay flag is refused when identity was
            // sent - the token must be provably durable.
            guard try decoder.decode(WireWebhookMutation.self, from: data).replayed != nil else {
                throw Failure(kind: .server, message: "Webhook replay receipt was not confirmed.")
            }
        }
        return row
    }

    /// PATCH /api/webhooks/{token} { requesterId, clientId? } - Section 12
    /// item 9 CAPABILITY ROTATION: the server mints a fresh token, stamps
    /// rotatedAt, and the old ingest URL 404s from that instant. A lost-ACK
    /// retry carrying the OLD token replays the SAME fresh token
    /// (replayed:true). The receipt parses as WireWebhookMutation.
    public func rotateWebhook(token: String, requesterId: String, clientId: String? = nil) async throws -> WireWebhookMutation {
        guard !requesterId.isEmpty, requesterId == userId else {
            throw Failure(kind: .validation, message: "The webhook owner changed. Reopen group info.")
        }
        var body: [String: Any] = ["requesterId": requesterId]
        if let clientId { body["clientId"] = clientId }
        let data = try await patchRaw("/api/webhooks/\(q(token))", body: body)
        let mutation = try decoder.decode(WireWebhookMutation.self, from: data)
        try validateWebhookMutation(mutation)
        if clientId != nil {
            guard mutation.replayed != nil else {
                throw Failure(kind: .server, message: "Webhook rotation receipt was not confirmed.")
            }
        }
        return mutation
    }

    /// DELETE /api/webhooks/{token}?requesterId=[&clientId=] → { ok, deleted,
    /// token, userId, revision, replayed? } (admin-only). The requester rides
    /// the query, so the journaled clientId MUST ride the query too (the
    /// route reads the body only when the query is bare) - Section 12 item 1.
    public func deleteWebhook(token: String, clientId: String? = nil) async throws {
        var path = "/api/webhooks/\(q(token))?requesterId=\(q(userId))"
        if let clientId { path += "&clientId=\(q(clientId))" }
        let data = try await deleteRaw(path, body: ["requesterId": userId])
        try confirmedControlDeletion(data, target: token, automation: false)
    }

    private func validateAutomation(_ row: WireAutomation) throws {
        guard !row.id.isEmpty, row.conversationId?.isEmpty == false, (2...40).contains(row.trigger.utf16.count),
              let reply = row.reply, (1...500).contains(reply.utf16.count), row.enabled != nil, (row.hits ?? -1) >= 0 else {
            throw Failure(kind: .server, message: "Invalid automation response.")
        }
    }
    private func confirmedAutomation(_ data: Data) throws -> WireAutomation {
        guard let row = try decoder.decode(WireAutomationEnvelope.self, from: data).automation else {
            throw Failure(kind: .server, message: "Automation was not confirmed.")
        }
        try validateAutomation(row)
        return row
    }
    private func validateWebhook(_ row: WireWebhook) throws {
        guard !row.id.isEmpty, !row.name.isEmpty, !row.token.isEmpty, row.createdBy?.isEmpty == false,
              row.url == "/api/webhooks/\(row.token)" else { throw Failure(kind: .server, message: "Invalid webhook response.") }
    }
    /// Section 12 - the create/rotate receipt must carry the capability
    /// intact: a non-empty token + the matching relative ingest URL.
    private func validateWebhookMutation(_ row: WireWebhookMutation) throws {
        guard let token = row.token, !token.isEmpty, row.url == "/api/webhooks/\(token)" else {
            throw Failure(kind: .server, message: "Invalid webhook mutation response.")
        }
    }
    private func confirmedControlDeletion(_ data: Data, target: String, automation: Bool) throws {
        struct Receipt: Decodable { let ok: Bool; let deleted: Bool; let userId: String; let automationId: String?; let token: String? }
        let value = try decoder.decode(Receipt.self, from: data)
        guard value.ok, value.deleted, value.userId == userId, (automation ? value.automationId : value.token) == target else {
            throw Failure(kind: .server, message: "Deletion was not confirmed.")
        }
    }

    func setReviewedRoomScreenPrivacy(_ room: String, expected: Bool, on: Bool) async throws -> WireConversationSummary {
        guard authToken?.isEmpty == false, !userId.isEmpty else {
            throw Failure(kind: .auth, message: "Sign in again.")
        }
        struct Receipt: Decodable {
            let version: Int
            let userId: String, conversationId: String
            let previous: Bool, current: Bool
        }
        struct Envelope: Decodable {
            let conversation: WireConversationSummary
            let roomPrivacyReceipt: Receipt
        }
        let data = try await patchRaw("/api/conversations/\(q(room))/screen-privacy/room",
            body: ["userId": userId, "expected": expected, "on": on], rejectsRedirects: true)
        guard let result = try? decoder.decode(Envelope.self, from: data),
              result.roomPrivacyReceipt.version == 1, result.roomPrivacyReceipt.userId == userId,
              result.roomPrivacyReceipt.conversationId == room, result.roomPrivacyReceipt.previous == expected,
              result.roomPrivacyReceipt.current == on, result.conversation.id == room,
              result.conversation.members.contains(where: { $0.id == userId }),
              result.conversation.screenPrivacy == on else {
            throw Failure(kind: .server, message: "Room screen security couldn't be confirmed. Refresh chat info.")
        }
        return result.conversation
    }

    struct ReviewedPersonalScreenPrivacy: Decodable {
        let privacyVersion: Int
        let userId, conversationId: String
        let screenPrivacy: Bool
        let revision: String
        let operationId, previousRevision: String?
    }

    private func validatePersonalScreenPrivacy(_ result: ReviewedPersonalScreenPrivacy,
                                               room: String) throws -> ReviewedPersonalScreenPrivacy {
        let revisionFormat = #"^(0|[a-f0-9]{32})$"#
        guard result.privacyVersion == 2, result.userId == userId, result.conversationId == room,
              result.revision.range(of: revisionFormat, options: .regularExpression) != nil else {
            throw Failure(kind: .validation, message: "The signed screen privacy response did not match this chat.")
        }
        if let operation = result.operationId {
            guard operation.range(of: #"^[A-Za-z0-9_-]{16,128}$"#, options: .regularExpression) != nil,
                  let previous = result.previousRevision, previous != result.revision,
                  previous.range(of: revisionFormat, options: .regularExpression) != nil else {
                throw Failure(kind: .validation, message: "The screen privacy receipt did not match.")
            }
        } else if result.previousRevision != nil {
            throw Failure(kind: .validation, message: "The screen privacy receipt was incomplete.")
        }
        return result
    }

    func reviewedPersonalScreenPrivacy(_ room: String) async throws -> ReviewedPersonalScreenPrivacy {
        let result: ReviewedPersonalScreenPrivacy = try await signedFreshRead("/api/conversations/\(q(room))/screen-privacy/reviewed")
        return try validatePersonalScreenPrivacy(result, room: room)
    }

    func setReviewedPersonalScreenPrivacy(_ room: String, on: Bool, expected: String,
                                           operation: String) async throws -> ReviewedPersonalScreenPrivacy {
        guard authToken?.isEmpty == false, !userId.isEmpty else {
            throw Failure(kind: .auth, message: "Sign in again.")
        }
        let data = try await patchRaw("/api/conversations/\(q(room))/screen-privacy/reviewed",
            body: ["userId": userId, "on": on, "reviewedRevision": expected, "operationId": operation], rejectsRedirects: true)
        let result = try validatePersonalScreenPrivacy(decoder.decode(ReviewedPersonalScreenPrivacy.self, from: data), room: room)
        guard result.screenPrivacy == on, result.operationId == operation, result.previousRevision == expected else {
            throw Failure(kind: .validation, message: "The screen privacy receipt did not match the reviewed change.")
        }
        return result
    }

    /// PATCH /api/conversations/{id}/screen-privacy { userId, on }
    /// → the viewer's personal veil flag (participant-only, R42).
    public func setMyScreenPrivacy(_ conversationId: String, on: Bool) async throws -> Bool {
        let data = try await patchRaw(
            "/api/conversations/\(q(conversationId))/screen-privacy",
            body: ["userId": userId, "on": on], rejectsRedirects: true)
        struct Receipt: Decodable {
            let ok: Bool
            let screenPrivacy: Bool
            let privacyReceiptVersion: Int?
            let userId: String?, conversationId: String?
        }
        guard let result = try? decoder.decode(Receipt.self, from: data),
              result.ok, result.screenPrivacy == on,
              result.privacyReceiptVersion == nil || (result.privacyReceiptVersion == 1 &&
                result.userId == userId && result.conversationId == conversationId) else {
            throw Failure(kind: .server, message: "Screen privacy couldn't be confirmed on the server. Your local preference is kept.")
        }
        return on
    }

    // plumbing
    /// Most callers already escape individual IDs/query values. Using `.path`
    /// or `.query` here escapes their percent signs again (%26 becomes %2526).
    private func url(_ path: String) -> URL { Self.requestURL(baseURL: baseURL, path: path) }

    static func requestURL(baseURL: URL, path: String) -> URL {
        guard var components = URLComponents(url: baseURL, resolvingAgainstBaseURL: false) else { return baseURL }
        let pieces = path.split(separator: "?", maxSplits: 1, omittingEmptySubsequences: false)
        let route = String(pieces[0])
        let prefix = components.percentEncodedPath.hasSuffix("/") ? String(components.percentEncodedPath.dropLast()) : components.percentEncodedPath
        components.percentEncodedPath = prefix + (route.hasPrefix("/") ? "" : "/") + escapedRouteComponent(route, allowed: .urlPathAllowed)
        components.percentEncodedQuery = pieces.count == 2 ? escapedRouteComponent(String(pieces[1]), allowed: .urlQueryAllowed) : nil
        components.fragment = nil
        return components.url ?? baseURL
    }

    /// Preserve valid existing escapes while escaping raw Unicode, spaces and
    /// malformed '%' sequences. Assigning unchecked text to percentEncodedQuery
    /// can raise an Objective-C exception; mixed legacy/new callers must be safe.
    private static func escapedRouteComponent(_ value: String, allowed: CharacterSet) -> String {
        let allowed = allowed.subtracting(CharacterSet(charactersIn: "%"))
        let hex = "0123456789abcdefABCDEF"
        var result = "", index = value.startIndex
        while index < value.endIndex {
            let first = value.index(after: index)
            if value[index] == "%", first < value.endIndex {
                let second = value.index(after: first)
                if second < value.endIndex, hex.contains(value[first]), hex.contains(value[second]) {
                    let end = value.index(after: second)
                    result.append(contentsOf: value[index..<end]); index = end; continue
                }
            }
            result += String(value[index..<first]).addingPercentEncoding(withAllowedCharacters: allowed) ?? ""
            index = first
        }
        return result
    }

    private func get<T: Decodable>(_ path: String, as type: T.Type = T.self, rejectsRedirects: Bool = false) async throws -> T {
        var request = URLRequest(url: url(path))
        request.httpMethod = "GET"
        let data = try await send(request, rejectsRedirects: rejectsRedirects)
        return try decoder.decode(T.self, from: data)
    }

    private func postRaw(_ path: String, body: [String: Any], timeoutCap: TimeInterval = 6,
                         rejectsRedirects: Bool = false, signInPlatform: String? = nil, noStore: Bool = false,
                          mayDispatch: (@MainActor @Sendable () -> Bool)? = nil) async throws -> Data {
        var request = URLRequest(url: url(path))
        request.httpMethod = "POST"
        request.setValue("application/json", forHTTPHeaderField: "Content-Type")
        if let signInPlatform { request.setValue(signInPlatform, forHTTPHeaderField: "X-Anuxeve-Sign-In-Platform") }
        if noStore {
            request.cachePolicy = .reloadIgnoringLocalCacheData; request.httpShouldHandleCookies = false
            request.setValue("no-cache, no-store",forHTTPHeaderField:"Cache-Control")
        }
        request.httpBody = try JSONSerialization.data(withJSONObject: body)
        return try await send(request, timeoutCap: timeoutCap, rejectsRedirects: rejectsRedirects, mayDispatch: mayDispatch)
    }

    private func patchRaw(_ path: String, body: [String: Any], rejectsRedirects: Bool = false,
                          mayDispatch: (@MainActor @Sendable () -> Bool)? = nil) async throws -> Data {
        var request = URLRequest(url: url(path))
        request.httpMethod = "PATCH"
        request.setValue("application/json", forHTTPHeaderField: "Content-Type")
        request.httpBody = try JSONSerialization.data(withJSONObject: body)
        return try await send(request, rejectsRedirects: rejectsRedirects, mayDispatch: mayDispatch)
    }

    /// Wave 6 - PUT with a JSON body (folder membership full-replace).
    private func putRaw(_ path: String, body: [String: Any]) async throws -> Data {
        var request = URLRequest(url: url(path))
        request.httpMethod = "PUT"
        request.setValue("application/json", forHTTPHeaderField: "Content-Type")
        request.httpBody = try JSONSerialization.data(withJSONObject: body)
        return try await send(request)
    }

    /// Wave 6 - DELETE with a JSON body + decoded verdict (channel leave).
    private func deleteRaw(_ path: String, body: [String: Any], rejectsRedirects: Bool = false) async throws -> Data {
        var request = URLRequest(url: url(path))
        request.httpMethod = "DELETE"
        request.setValue("application/json", forHTTPHeaderField: "Content-Type")
        request.httpBody = try JSONSerialization.data(withJSONObject: body)
        return try await send(request, rejectsRedirects: rejectsRedirects)
    }

    private func patchEmpty(_ path: String, body: [String: Any]) async throws {
        var request = URLRequest(url: url(path))
        request.httpMethod = "PATCH"
        request.setValue("application/json", forHTTPHeaderField: "Content-Type")
        request.httpBody = try JSONSerialization.data(withJSONObject: body)
        _ = try await send(request)
    }

    private func deleteEmpty(_ path: String, body: [String: Any], rejectsRedirects:Bool=false) async throws {
        var request = URLRequest(url: url(path))
        request.httpMethod = "DELETE"
        request.setValue("application/json", forHTTPHeaderField: "Content-Type")
        request.httpBody = try JSONSerialization.data(withJSONObject: body)
        _ = try await send(request,rejectsRedirects:rejectsRedirects)
    }

    private func postEmpty(_ path: String, body: [String: Any]? = nil) async throws {
        var request = URLRequest(url: url(path))
        request.httpMethod = "POST"
        request.setValue("application/json", forHTTPHeaderField: "Content-Type")
        if let body { request.httpBody = try JSONSerialization.data(withJSONObject: body) }
        _ = try await send(request)
    }

    private func run<T: Decodable>(_ request: URLRequest) async throws -> T {
        let data = try await send(request)
        return try decoder.decode(T.self, from: data)
    }

    /// Shared transport: status check + tolerant error-body enrichment.
    /// `timeoutCap` caps the request timeout (default 6 s - the house
    /// fail-fast rule); ONLY the voice-transcribe call raises it to 60 s.
    private func send(_ request: URLRequest, timeoutCap: TimeInterval = 6, rejectsRedirects: Bool = false,
                      mayDispatch: (@MainActor @Sendable () -> Bool)? = nil) async throws -> Data {
        // Wave 8 - Bearer attach lives on the request-building seam
        // (unit-tested): every outbound call, no exceptions.
        var request = Self.authorized(request, token: authToken)
        // Fail fast - an unreachable gateway must never spin for a minute.
        request.timeoutInterval = min(request.timeoutInterval, timeoutCap)
        if let mayDispatch {
            guard await mayDispatch() else { throw CancellationError() }
            try Task.checkCancellation()
        }
        let (data, response) = try await session.data(for: request, delegate: rejectsRedirects ? SignedGatewayNoRedirect() : nil)
        guard let http = response as? HTTPURLResponse else { throw Failure(kind: .network, message: nil) }
        guard (200..<300).contains(http.statusCode) else {
            var kind = Self.kind(for: http.statusCode)
            var message = String(data: data, encoding: .utf8)
            var code: String?
            var suggestion: String?
            var retryAfter: Int?
            var receiptClientId: String?
            if let body = try? decoder.decode(WireErrorBody.self, from: data) {
                if let error = body.error, !error.isEmpty { message = error }
                code = body.code
                suggestion = body.suggestion
                retryAfter = body.retryAfter
                receiptClientId = body.clientId
                if body.code == "username_taken" { kind = .validation }
            }
            // Respect the stricter positive body/header delay. HTTP dates are
            // relative to the gateway Date header when available, not a skewed phone clock.
            retryAfter = [retryAfter.flatMap { $0 > 0 ? min($0, 86_400) : nil },
                Self.retryAfterSeconds(http.value(forHTTPHeaderField: "Retry-After"), serverDate: http.value(forHTTPHeaderField: "Date"))]
                .compactMap { $0 }.max()
            var failure = Failure(kind: kind, message: message, code: code, suggestion: suggestion, status: http.statusCode, retryAfter: retryAfter, receiptClientId: receiptClientId,
                readRetirement: (try? decoder.decode(ReadRetirementEnvelope.self, from: data))?.readRetirement)
            if code == "group_call_admission_retired", http.statusCode == 410 {
                struct AdmissionRefusal: Decodable { let retirement: GoGroupAdmissionRetirement }
                failure.groupCallRetirement = (try? decoder.decode(AdmissionRefusal.self, from: data))?.retirement
            }
            if code == "credential_unavailable", http.statusCode == 401 {
                struct Rejection: Decodable { let sessionProofVersion: Int }
                failure.credentialProofVersion = (try? decoder.decode(Rejection.self, from: data))?.sessionProofVersion
            }
            if code == "story_upload_expired", http.statusCode == 410 {
                failure.storyUploadExpiry = (try? decoder.decode(StoryUploadExpiryEnvelope.self, from: data))?.storyUploadExpiry
            }
            if code == "profile_audio_expired", http.statusCode == 410 {
                failure.profileAudioExpiry = (try? decoder.decode(ProfileAudioExpiryEnvelope.self, from: data))?.profileAudioExpiry
            }
            if code=="message_delete_item_refused",[403,410].contains(http.statusCode){
                failure.deletionRefusal=(try? decoder.decode(DeleteItemRefusalEnvelope.self,from:data))?.deletionRefusal
            }
            throw failure
        }
        return data
    }

    /// Wave 8 - the request-building auth seam (unit-tested in
    /// Wave8WireTests): attaches `Authorization: Bearer <token>` when a
    /// session token exists, returns the request untouched when it does
    /// not (the server's optional-verify proxy accepts header-less calls).
    static func authorized(_ request: URLRequest, token: String?) -> URLRequest {
        var request = request
        guard let token, !token.isEmpty else { return request }
        request.setValue("Bearer \(token)", forHTTPHeaderField: "Authorization")
        return request
    }

    static func retryAfterSeconds(_ header: String?, serverDate: String?, now: Date = Date()) -> Int? {
        guard let raw = header?.trimmingCharacters(in: .whitespacesAndNewlines), !raw.isEmpty else { return nil }
        if let seconds = Int(raw) { return seconds >= 0 ? min(86_400, max(1, seconds)) : nil }
        let formatter = DateFormatter()
        formatter.locale = Locale(identifier: "en_US_POSIX")
        formatter.timeZone = TimeZone(secondsFromGMT: 0)
        formatter.dateFormat = "EEE, dd MMM yyyy HH:mm:ss zzz"
        guard let deadline = formatter.date(from: raw) else { return nil }
        let origin = serverDate.flatMap { formatter.date(from: $0) } ?? now
        return Int(min(86_400, max(1, ceil(deadline.timeIntervalSince(origin)))))
    }

    static func kind(for status: Int) -> Failure.Kind {
        switch status {
        case 401: return .auth
        case 403: return .forbidden
        case 404: return .notFound
        case 422: return .validation
        case 429: return .rateLimited
        case 500...599: return .server
        default: return .unknown
        }
    }
}


final class SignedGatewayNoRedirect: NSObject, URLSessionTaskDelegate {
    func urlSession(_ session: URLSession, task: URLSessionTask, willPerformHTTPRedirection response: HTTPURLResponse,
                    newRequest request: URLRequest, completionHandler: @escaping (URLRequest?) -> Void) {
        completionHandler(nil)
    }
}

private func validConnectionSignal(_ value: String?) -> Bool {
    value == nil || value == "spark" || value == "flare"
}
struct ConnectionPreferencesReviewedRequest:Decodable,Sendable,Equatable {
    let revision:Int
    let preferredSignal:String?
    let acceptsSpark:Bool?,acceptsFlare:Bool?
    let connectionLimit:Int?
}
struct ConnectionPreferencesOperation:Decodable,Sendable {
    let operationId:String
    let requested:ConnectionPreferencesReviewedRequest
    let revision:Int
}
public struct AnuxeveConnectionPreferences: Decodable, Sendable {
    let ownerId: String
    let preferredSignal: String
    let revision: Int
    let acceptsSpark: Bool?
    let acceptsFlare: Bool?
    let connectionLimit: Int?
    let activeConnections:Int64?
    var operationVersion:Int?=nil
    var operation:ConnectionPreferencesOperation?=nil
    func confirms(_ id:String,request:ConnectionPreferencesReviewedRequest)->Bool {
        guard operationVersion==1,let operation else{return false}
        return operation.operationId==id&&operation.requested==request
    }
    func matches(signal: String?, spark: Bool?, flare: Bool?, limit: Int?) -> Bool {
        (signal == nil || signal == preferredSignal) &&
            (spark == nil || spark == acceptsSpark) && (flare == nil || flare == acceptsFlare) && (limit == nil || limit == connectionLimit)
    }
    func confirm(owner: String) throws -> Self {
        guard !owner.isEmpty, ownerId == owner, revision >= 0, ["spark", "flare"].contains(preferredSignal),
              (0...Int(Int32.max)).contains(connectionLimit ?? 0), (activeConnections ?? 0) >= 0,
              operationVersion==nil||operationVersion==1 else {
            throw PulseAPIClient.Failure(kind: .validation, message: "Connection preference not confirmed.")
        }
        if let operation {
            let r=operation.requested
            guard operationVersion==1,AnuxeveGlobalSendReceipt.validId(operation.operationId),r.revision>=0,
                  operation.revision>=r.revision,operation.revision-r.revision<=1,operation.revision==revision,
                  matches(signal:r.preferredSignal,spark:r.acceptsSpark,flare:r.acceptsFlare,limit:r.connectionLimit) else{
                throw PulseAPIClient.Failure(kind:.validation,message:"Connection preference receipt not confirmed.")
            }
        }
        return self
    }
}
public struct AnuxeveAutoAcceptPage: Decodable, Sendable {
    let ownerId: String
    let rules: [AnuxeveAutoAcceptEntry]
    var operationVersion:Int?=nil
    let nextCursor: String?
}
public struct AnuxeveAutoAcceptEntry: Decodable, Identifiable, Sendable {
    let peerId: String
    let name: String
    let username: String
    let signal: String
    let revision: Int
    public var id: String { peerId }
}
struct AnuxeveAutoAcceptOperation:Decodable,Sendable {
    let operationId:String,signal:String
    let reviewedRevision:Int,revision:Int
}
public struct AnuxeveAutoAcceptRule:Decodable,Sendable {
    let signal:String
    let revision:Int
    var operationVersion:Int?=nil
    var operation:AnuxeveAutoAcceptOperation?=nil
    var isValid:Bool {
        revision>=0&&["off","spark","flare"].contains(signal)&&(signal=="off"||revision>0) &&
        (operationVersion==nil||operationVersion==1) &&
        (operation.map{operationVersion==1&&AnuxeveGlobalSendReceipt.validId($0.operationId) &&
            $0.reviewedRevision>=0&&$0.revision >= $0.reviewedRevision&&$0.revision-$0.reviewedRevision<=1 &&
            $0.revision==revision&&$0.signal==signal} ?? true)
    }
    func confirms(_ id:String,reviewed:Int,desired:String)->Bool {
        guard let operation else{return false}
        return isValid&&operation.operationId==id&&operation.reviewedRevision==reviewed&&operation.signal==desired
    }
}
private func validConnectionFence(_ value:String)->Bool {
    value.range(of:"^(0|[a-f0-9]{32})$",options:.regularExpression) != nil
}
struct ConnectionRecoveryIntent:Codable,Sendable,Equatable {
    let peer:String,action:String,revision:Int,reviewedFence:String,operationId:String
    var cancelRequested:Bool?=nil
    var valid:Bool {
        peer.range(of:"^[A-Za-z0-9_-]{1,128}$",options:.regularExpression) != nil &&
            ["spark","flare","accept","decline","cancel","remove"].contains(action)&&revision>=0 &&
            validConnectionFence(reviewedFence)&&AnuxeveGlobalSendReceipt.validId(operationId)
    }
    func matches(_ state:AnuxevePair)->Bool {
        state.peerId==peer&&state.confirmsOperation(operationId,action:action,reviewed:revision)&&state.operation?.reviewedFence==reviewedFence
    }
    func superseded(_ state:AnuxevePair)->Bool {
        state.peerId==peer&&(state.revision>revision || (state.recoveryFence.map{$0 != reviewedFence} ?? false))
    }
}
struct AnuxeveConnectionOperation:Decodable,Sendable{
    let operationId:String,action:String
    let reviewedRevision:Int,revision:Int
    let autoAcceptSupported:Bool
    let state:String,signalKind:String?
    let fence:String?,reviewedFence:String?,cancelled:Bool?
}
public struct AnuxevePair: Decodable, Sendable {
    let ownerId: String, peerId: String, state: String, revision: Int
    let signalKind: String?
    let supportsFlare: Bool?
    let preferredSignal: String?
    var autoAcceptRule: AnuxeveAutoAcceptRule?
    var connectionOperationVersion:Int?=nil
    var operation:AnuxeveConnectionOperation?=nil
    var recoveryFence:String?=nil
    func confirmsOperation(_ id:String,action:String,reviewed:Int)->Bool{
        guard connectionOperationVersion==1,let operation else{return false}
        return operation.operationId==id&&operation.action==action&&operation.reviewedRevision==reviewed&&operation.autoAcceptSupported
    }
    /// Legacy state validation is separate from exact operation recovery.
    func confirmsTransition(action: String, prior: Int) -> Bool {
        let next = ["spark":"outgoing","flare":"outgoing","accept":"connected","decline":"none","cancel":"none","remove":"none"]
        let acceptedSend = ["spark", "flare"].contains(action) && state == "connected" &&
            autoAcceptRule != nil && signalKind == action
        guard prior >= 0, prior < Int.max, revision == prior + 1, next[action] == state || acceptedSend else { return false }
        if action == "flare" { return signalKind == "flare" }
        if action == "spark" { return signalKind == nil || signalKind == "spark" }
        return true
    }
    func confirm(owner:String,peer:String,action:String? = nil,prior:Int? = nil) throws -> Self {
        guard ownerId == owner, peerId == peer, owner != peer, !owner.isEmpty, !peer.isEmpty,
              ["none","incoming","outgoing","connected"].contains(state), revision >= 0,
              validConnectionSignal(signalKind), validConnectionSignal(preferredSignal), autoAcceptRule?.isValid != false,
              state != "none" || signalKind == nil,
              state == "none" || supportsFlare != true || signalKind != nil else {
            throw PulseAPIClient.Failure(kind:.validation,message:"Connection receipt was not confirmed.")
        }
        guard connectionOperationVersion==nil||connectionOperationVersion==1,
              recoveryFence.map(validConnectionFence) ?? true else{
            throw PulseAPIClient.Failure(kind:.validation,message:"Connection receipt was not confirmed.")
        }
        if let operation {
            let fenceValid:Bool
            if let fence=operation.fence,let reviewed=operation.reviewedFence {
                fenceValid=validConnectionFence(fence)&&validConnectionFence(reviewed)&&fence != "0"&&fence != reviewed&&fence==recoveryFence
            }else{fenceValid=operation.fence==nil&&operation.reviewedFence==nil&&operation.cancelled != true}
            let transition=operation.cancelled==true ?
                operation.reviewedRevision==revision && ["spark","flare","accept","decline","cancel","remove"].contains(operation.action)
                : confirmsTransition(action:operation.action,prior:operation.reviewedRevision)
            guard connectionOperationVersion==1,AnuxeveGlobalSendReceipt.validId(operation.operationId),fenceValid,
                  operation.revision==revision,operation.state==state,operation.signalKind==signalKind,transition else {
                throw PulseAPIClient.Failure(kind:.validation,message:"Connection operation was not confirmed.")
            }
        }
        if let action {
            guard let prior, confirmsTransition(action: action, prior: prior) else {
                throw PulseAPIClient.Failure(kind:.validation,message:"Connection change was not confirmed.")
            }
        }
        return self
    }
}
public struct AnuxeveConnection: Decodable, Identifiable, Sendable {
    let peerId: String, name: String, username: String?, state: String, revision: Int
    let signalKind: String?
    public var id: String { peerId }
}
public struct AnuxeveConnections: Decodable, Sendable {
    let ownerId: String, connections: [AnuxeveConnection], nextCursor: String?
    var pageProof:AnuxeveConnectionPageProof?=nil
    var connectionOperationVersion:Int?=nil

    func matchesPage(filter:String,after:String)->Bool{
        guard connectionOperationVersion==nil||connectionOperationVersion==1 else{return false}
        guard let pageProof else{return true}
        return pageProof.version==1 && pageProof.filter==filter && pageProof.after.utf8.elementsEqual(after.utf8)
    }
}
struct AnuxeveConnectionPageProof:Decodable,Sendable{
    let version:Int,filter:String,after:String
}
public struct AnuxeveTree: Decodable, Sendable {
    let ownerId: String, stage: Int, blossoms: Int, birds: Int, friends: Int, stories: Int, recentMessages: Int
    let treeStyle:String?
    let foliage: Int?
    init(ownerId:String,stage:Int,blossoms:Int,birds:Int,friends:Int,stories:Int,recentMessages:Int,treeStyle:String?=nil,foliage:Int?=nil){
        self.ownerId=ownerId;self.stage=stage;self.blossoms=blossoms;self.birds=birds;self.friends=friends;self.stories=stories;self.recentMessages=recentMessages;self.treeStyle=treeStyle;self.foliage=foliage
    }
}

public struct AnuxeveDiscoveryPreference:Decodable,Sendable,Equatable {
    var visibility:String
    var region:String?
    let revision:Int
    var worldwideRegion:String?=nil
    var valid:Bool{["off","region","global"].contains(visibility) && revision>=0 &&
        (visibility=="region" ? !(region ?? "").isEmpty && (region ?? "").count<=64 : region==nil) &&
        (worldwideRegion.map { visibility=="global" && !$0.isEmpty && $0.utf16.count<=128 } ?? true)}
}
public struct AnuxeveDiscoverySettings:Decodable,Sendable {
    let ownerId:String,preference:AnuxeveDiscoveryPreference
    var canShareWorldwideRegion:Bool?=nil
    var worldwideRegionInput:String?=nil
    var resultProofVersion:Int?=nil
    let saveOperationVersion:Int?
    let saveOperation:AnuxeveProfileSaveOperation?
    func confirmed(owner:String)->Bool{
        ownerId==owner && preference.valid && (saveOperationVersion==nil || saveOperationVersion==1) &&
        (saveOperation==nil || saveOperationVersion==1 && saveOperation?.valid==true && saveOperation?.revision==preference.revision)
    }
    func confirmsSave(_ prior:AnuxeveDiscoveryPreference,operation:String?,isReadback:Bool)->Bool{
        guard prior.revision>=0,prior.revision<Int.max,preference.revision==prior.revision+1,
              preference.visibility==prior.visibility else{return false}
        if let raw=prior.worldwideRegion{
            guard raw.trimmingCharacters(in:.whitespacesAndNewlines).isEmpty == (preference.worldwideRegion==nil),
                  isReadback || worldwideRegionInput==raw else{return false}
        }
        guard let operation else{return !isReadback}
        return saveOperationVersion==1 && saveOperation?.operationId==operation &&
            saveOperation?.reviewedRevision==prior.revision && saveOperation?.revision==preference.revision
    }
}
public struct AnuxeveDiscoveryPerson:Decodable,Sendable,Identifiable {
    public let id:String
    let name:String,username:String?,color:String,avatar:String?,about:String
}
public struct AnuxeveDiscoveryPage:Decodable,Sendable{
    let ownerId:String,scope:String,people:[AnuxeveDiscoveryPerson],nextCursor:String?
    var regionQuery:String?=nil
    var spotlights:[AnuxeveDiscoveryPerson]?=nil
    var proof:AnuxeveDiscoveryPageProof?=nil
    var spotlightDisplayForMs: [String:Int64]? = nil
    var spotlightDeadlines: [String:ContinuousClock.Instant] = [:]
    var pageDeadline: ContinuousClock.Instant? = nil

    private enum CodingKeys: String, CodingKey {
        case ownerId, scope, people, nextCursor, regionQuery, spotlights, proof, spotlightDisplayForMs
    }

    func isDisplayable(at instant: ContinuousClock.Instant) -> Bool {
        pageDeadline.map { $0 > instant } == true
    }

    func currentSpotlights(at instant: ContinuousClock.Instant) -> [AnuxeveDiscoveryPerson] {
        (spotlights ?? []).filter { person in
            spotlightDeadlines[person.id].map { $0 > instant } == true
        }
    }
}
struct AnuxeveDiscoveryPageProof:Decodable,Sendable{
    let version:Int,query:String,after:String,revision:Int
    let cursorVersion:Int?
    let displayForMs:Int64?
    let relevanceRanks:[Int]?
    let handleMatch:String?
}

struct NativeActivityPresence:Decodable,Sendable {
    let ownerId:String,subjectId:String
    let activity:String?,sharing:Bool?,eligible:Bool?,revision:Int?,operationId:String?
    let displayForSeconds:Int?
    let manualActivityVersion:Int?
    let manualActivity:String?
    let manualDisplayForSeconds:Int?
    func confirmed(owner:String,subject:String)->Bool {
        guard owner==ownerId,subject==subjectId else{return false}
        if owner==subject{
            return sharing != nil && eligible != nil && revision.map{$0>=0 && $0<Int.max} == true &&
                activity==nil && displayForSeconds==nil && (manualActivityVersion==nil || manualActivityVersion==1) &&
                (manualActivity.map { manualActivityVersion==1 && sharing==true && eligible==true &&
                    ["declared-game","declared-music"].contains($0) } ?? true) &&
                (manualDisplayForSeconds.map { manualActivity != nil && (0...600).contains($0) } ?? true)
        }
        return sharing==nil && eligible==nil && revision==nil && operationId==nil &&
            manualActivityVersion==nil && manualActivity==nil && manualDisplayForSeconds==nil &&
            (activity.map { ["anuxeve","profile-audio","declared-game","declared-music"].contains($0) } ?? true) &&
            (displayForSeconds.map { activity != nil && (1...12).contains($0) } ?? true)
    }
}
struct DiscoveryBoostReceipt: Decodable,Sendable {
    let boostVersion:Int,ownerId:String,eligible:Bool,active:Bool,revision:Int
    let discoveryRevision:Int?
    let activeUntil:String?,nextAvailableAt:String?,serverTime:String,clientId:String?
    func confirmed(owner:String,operation:String?=nil)->Bool {
        guard boostVersion==1,ownerId==owner,clientId==operation,revision>=0,revision<Int.max,(discoveryRevision ?? 0)>=0,
              let now=PulseFormat.date(serverTime),
              nextAvailableAt==nil || nextAvailableAt.flatMap(PulseFormat.date) != nil else{return false}
        if active {
            guard let until=activeUntil.flatMap(PulseFormat.date) else{return false}
            return eligible && until>now && until.timeIntervalSince(now)<=1860
        }
        return activeUntil==nil
    }
    var canStart:Bool {
        guard eligible,!active,discoveryRevision != nil,let now=PulseFormat.date(serverTime) else{return false}
        return nextAvailableAt.flatMap(PulseFormat.date).map{$0<=now} ?? true
    }
}


public struct StarlinkNode:Decodable,Sendable,Identifiable {
    public let id:String
    let label:String,createdAt:String
}
public struct StarlinkEdge:Decodable,Sendable,Hashable {
    let lowId:String,highId:String
}
private func validStarlinkRevision(_ value:String)->Bool{
    value.range(of:"^(0|[a-f0-9]{32})$",options:.regularExpression) != nil
}
struct StarlinkEditReceipt:Decodable,Sendable {
    let revision:String,operationId:String,reviewedRevision:String,rootId:String,targetId:String
    let expectedLinked:Bool,linked:Bool
    var valid:Bool{
        validStarlinkRevision(revision)&&revision != "0" && validStarlinkRevision(reviewedRevision)&&revision != reviewedRevision &&
        AnuxeveGlobalSendReceipt.validId(operationId) && !rootId.isEmpty && !targetId.isEmpty && rootId != targetId
    }
}
public struct StarlinkGraph:Decodable,Sendable{
    let viewerId:String,authorId:String,storyId:String,canEdit:Bool,nodes:[StarlinkNode],edges:[StarlinkEdge],hasMore:Bool
    var candidateCursor:String?=nil
    var nextCandidatesCursor:String?=nil
    var displayForMs:Int64?=nil
    var editRevision:String?=nil
    var editReceipt:StarlinkEditReceipt?=nil
    func confirmsEdit(_ id:String,reviewed:String,target:String,expected:Bool,linked:Bool)->Bool {
        guard let editReceipt,editReceipt.operationId==id,editReceipt.reviewedRevision==reviewed,editReceipt.targetId==target,
              editReceipt.expectedLinked==expected,editReceipt.linked==linked else{return false}
        return nodes.contains{$0.id==target} && self.linked(storyId,target)==linked
    }
    func visitorView()->StarlinkGraph {
        guard !canEdit else{return self}
        let ids=Set(nodes.filter{$0.id==storyId||linked(storyId,$0.id)}.map(\.id))
        return StarlinkGraph(viewerId:viewerId,authorId:authorId,storyId:storyId,canEdit:false,
            nodes:nodes.filter{ids.contains($0.id)},edges:edges.filter{ids.contains($0.lowId)&&ids.contains($0.highId)},
            hasMore:false,displayForMs:displayForMs)
    }
    func linked(_ a:String,_ b:String)->Bool{
        edges.contains{($0.lowId==a && $0.highId==b)||($0.lowId==b && $0.highId==a)}
    }
    func confirmed(viewer:String,anchor:String)->Bool{
        let ids=Set(nodes.map(\.id))
        return viewerId==viewer && storyId==anchor && !authorId.isEmpty && canEdit==(viewerId==authorId) &&
            (1...24).contains(nodes.count) && ids.count==nodes.count && ids.contains(anchor) &&
            nodes.allSatisfy{!$0.id.isEmpty && $0.label.utf16.count<=80} &&
            edges.count<=36 && Set(edges).count==edges.count &&
            edges.allSatisfy{$0.lowId<$0.highId && ids.contains($0.lowId) && ids.contains($0.highId)} &&
            ids.allSatisfy{id in edges.filter{$0.lowId==id || $0.highId==id}.count<=3} &&
            (displayForMs.map{(0...22_000).contains($0)} ?? true) &&
            (editRevision.map{canEdit&&validStarlinkRevision($0)} ?? true) &&
            (editReceipt.map{canEdit&&$0.valid&&$0.rootId==anchor&&$0.revision==editRevision} ?? true) &&
            (candidateCursor.map{canEdit && (3...150).contains($0.utf8.count)} ?? true) &&
            (nextCandidatesCursor.map{canEdit && hasMore && nodes.count==24 && $0 != candidateCursor && (3...150).contains($0.utf8.count)} ?? true)
    }
}


private let anuxeveStatusMotions = ["still","glimmer","bloom"]
private let anuxeveBioFonts = ["modern","minimal","pixel","calligraphy","legacy"]

public struct AnuxeveProfileExpression:Decodable,Sendable,Equatable{
    var mood:String,aura:String,bioStyle:String,visibility:String
    var revision:Int
    var layout:String?=nil
    var nameMotion:Bool?=nil
    var avatarExpression: Bool? = nil
    var avatarMotion: Bool? = nil
    var bioFont: String? = nil
    var bioGradient: Bool? = nil
    var bioAnimated: Bool? = nil
    var statusMotion: String? = nil
    var valid:Bool{
        ["none","calm","joyful","reflective","focused","dreamy","vibrant","dark","dreamcore"].contains(mood) &&
        ["none","amber","jade","moon","rose","pulse","diamond"].contains(aura) &&
        ["plain","serif","mono","gradient"].contains(bioStyle) &&
        ["private","connections"].contains(visibility) && revision>=0 && revision<Int.max &&
        (layout.map { ["classic","dynamic","immersive"].contains($0) } ?? true) &&
        (bioFont.map { anuxeveBioFonts.contains($0) } ?? true) &&
        (statusMotion.map { anuxeveStatusMotions.contains($0) } ?? true) &&
        ((bioGradient == nil) == (bioAnimated == nil)) &&
        (avatarMotion != true || avatarExpression == true && mood != "none")
    }
}
public struct AnuxeveExpressionReceipt:Decodable,Sendable{
    let viewerId:String,subjectId:String,style:AnuxeveProfileExpression,bio:String
    let options:AnuxeveExpressionOptions?
    let saveOperationVersion:Int?
    let saveOperation:AnuxeveProfileSaveOperation?
    func confirmsSave(_ prior:AnuxeveProfileExpression,operation:String?)->Bool{
        guard prior.revision>=0,prior.revision<Int.max else{return false}
        var expected=prior
        expected.revision+=1
        expected.layout=expected.layout ?? style.layout
        expected.nameMotion=expected.nameMotion ?? style.nameMotion
        expected.statusMotion=expected.statusMotion ?? style.statusMotion
        expected.avatarExpression=expected.avatarExpression ?? style.avatarExpression
        expected.bioFont=expected.bioFont ?? style.bioFont
        expected.bioGradient=expected.bioGradient ?? style.bioGradient
        expected.bioAnimated=expected.bioAnimated ?? style.bioAnimated
        expected.avatarMotion=style.avatarMotion
        guard style==expected else{return false}
        guard let operation else{return true}
        return saveOperationVersion==1 && saveOperation?.operationId==operation &&
            saveOperation?.reviewedRevision==prior.revision && saveOperation?.revision==style.revision
    }
    func allowedDraft(_ draft:AnuxeveProfileExpression)->AnuxeveProfileExpression{
        var projected=draft
        if !(options?.auras ?? ["none","amber","jade","moon","rose"]).contains(draft.aura){projected.aura=style.aura}
        if !(options?.bios ?? ["plain","serif","mono"]).contains(draft.bioStyle){projected.bioStyle=style.bioStyle}
        if !(options?.confirmedBioFonts ?? []).contains(draft.bioFont ?? ""){projected.bioFont=style.bioFont}
        if options?.bioTreatment != true{projected.bioGradient=style.bioGradient}
        if options?.bioAnimation != true{projected.bioAnimated=style.bioAnimated}
        if !(options?.layouts ?? ["classic"]).contains(draft.layout ?? ""){projected.layout=style.layout}
        if options?.nameMotion != true{projected.nameMotion=style.nameMotion}
        if options?.confirmedStatusMotions.contains(draft.statusMotion ?? "") != true{projected.statusMotion=style.statusMotion}
        if options?.avatarExpression != true{projected.avatarExpression=style.avatarExpression}
        projected.avatarMotion=(projected.mood != "none" && projected.avatarExpression==true) ? style.avatarMotion : nil
        return projected
    }
    func confirmed(viewer:String,subject:String)->Bool{
        viewerId==viewer && subjectId==subject && style.valid && (viewer==subject || style.visibility=="connections") &&
        (options?.statusMotions==nil || viewer==subject && style.statusMotion != nil && options?.confirmedStatusMotions.isEmpty==false) &&
        (saveOperationVersion==nil || viewer==subject && saveOperationVersion==1) &&
        (saveOperation==nil || saveOperationVersion==1 && saveOperation?.valid==true && saveOperation?.revision==style.revision)
    }
}


public struct AnuxeveDmDeletion:Decodable,Sendable,Equatable{
    let viewerId:String,conversationId:String,state:String
    let updatedAt:String?,metadataRev:Int?,eligible:Bool?,reason:String?,deletedAt:String?
    func confirmed(owner:String,room:String)->Bool{
        guard viewerId==owner,conversationId==room else{return false}
        if state=="active"{return updatedAt != nil && (metadataRev ?? -1)>=0 && eligible != nil}
        return state=="deleted" && deletedAt?.isEmpty==false
    }
}


public struct AnuxeveDmReceiptPage:Decodable,Sendable{
    let viewerId:String,receipts:[AnuxeveDmDeletion],nextCursor:String?
    func confirmed(owner:String,after:String)->Bool{
        let ids=receipts.map(\.conversationId)
        return viewerId==owner && ids.count<=100 && ids==Array(Set(ids)).sorted() &&
            ids.allSatisfy{$0>after && $0.range(of:"^[A-Za-z0-9_-]{1,128}$",options:.regularExpression) != nil} &&
            (nextCursor==nil || (ids.count==100 && nextCursor==ids.last)) &&
            receipts.allSatisfy{$0.confirmed(owner:owner,room:$0.conversationId) && $0.state=="deleted"}
    }
}


struct AnuxeveVerification:Decodable,Sendable{
 let premium:Bool,community:Bool,standard:Bool
 var badge:String{premium ? "premium" : community ? "community" : standard ? "standard":"none"}
}
struct AnuxeveCollectible:Decodable,Sendable,Identifiable{
 let kind:String,earnedAt:String
 var id:String{kind}
}
struct AnuxeveMembershipProgress:Decodable,Sendable{
 let connections:Int,loyaltyTarget:String,communityAccountAge30Days:Bool
}
struct TrophyShelfState: Decodable, Sendable {
    let version: Int, viewerId: String, subjectId: String, canEdit: Bool
    let revision: Int, visibility: String, featured: String, earned: [String]
    var dormant:Bool?=nil

    func confirmed(_ viewer: String, _ subject: String) -> Bool {
        version == 1 && viewerId == viewer && subjectId == subject && canEdit == (viewer == subject && dormant != true) &&
        (dormant != true || (viewer==subject && featured.isEmpty && earned.isEmpty)) &&
        revision >= 0 && revision < (1 << 62) && ["private", "connections"].contains(visibility) &&
        (canEdit || dormant==true || visibility == "connections") && earned.count <= 2 && Set(earned).count == earned.count &&
        earned.allSatisfy { $0 == "connections-100" || $0 == "loyalty-6-months" } &&
        (featured.isEmpty || earned.contains(featured))
    }
}

struct AnuxeveCommunityParticipation: Decodable, Sendable {
 let total:Int64, today:Int64, multiplier:Int, dailyAwardLimit:Int
 func valid(tier:String)->Bool{
  total>=0 && (0...min(total,16)).contains(today) && dailyAwardLimit==8 &&
   multiplier==(["elite","legacy"].contains(tier) ? 2 : 1)
 }
}

struct AnuxevePremiumCommunityAllowance: Decodable, Sendable {
 let owned:Int, limit:Int, canCreate:Bool
 func valid(tier:String)->Bool{
  owned>=0 && (1...1000).contains(limit) && canCreate==(tier != "basic" && owned<limit)
 }
}

struct AnuxeveMembershipBenefits: Decodable, Sendable {
 let version:Int, paidSince:String?, editDeleteSeconds:Int, pinnedChats:Int, pinnedMessages:Int
 let communityParticipation:AnuxeveCommunityParticipation?
 let premiumCommunityAllowance:AnuxevePremiumCommunityAllowance?
 func valid(tier:String)->Bool{
  let elevated = ["elite","legacy"].contains(tier)
  return version==1 && editDeleteSeconds==(tier=="basic" ? 900 : 86400) &&
    pinnedChats==(elevated ? 30 : 5) && pinnedMessages==(elevated ? 20 : 3) &&
    (communityParticipation?.valid(tier:tier) ?? true) &&
    (premiumCommunityAllowance?.valid(tier:tier) ?? true) &&
    (paidSince==nil || (["pro","elite"].contains(tier) && paidSince.flatMap(PulseFormat.date) != nil))
 }
}

public struct AnuxeveMembership:Decodable,Sendable{
 let viewerId:String,subjectId:String,tier:String,verification:AnuxeveVerification,badge:String,collectibles:[AnuxeveCollectible],ownProgress:AnuxeveMembershipProgress?
 let ownBenefits:AnuxeveMembershipBenefits?
 func confirmed(viewer:String,subject:String)->Bool{
  guard viewerId==viewer,subjectId==subject,["basic","pro","elite","legacy"].contains(tier),
        verification.premium==(tier != "basic"),badge==verification.badge,collectibles.count<=2,
        Set(collectibles.map(\.kind)).count==collectibles.count,
        collectibles.allSatisfy({["connections-100","loyalty-6-months"].contains($0.kind)}) else{return false}
  if viewer==subject{return (ownProgress.map{(0...100).contains($0.connections)} ?? false) &&
   (ownBenefits?.valid(tier:tier) ?? true)}
  return ownProgress==nil && ownBenefits==nil && collectibles.isEmpty
 }
}


enum AnuxeveGlobalText {
    static let limit = 1000
    static func count(_ value: String) -> Int { value.unicodeScalars.count }
    static func clip(_ value: String) -> String {
        if count(value) <= limit { return value }
        return String(String.UnicodeScalarView(value.unicodeScalars.prefix(limit)))
    }
    static func trimmed(_ value: String) -> String {
        let scalars = value.unicodeScalars
        var first = scalars.startIndex, last = scalars.endIndex
        while first != last, scalars[first].properties.isWhitespace { scalars.formIndex(after: &first) }
        while first != last {
            let previous = scalars.index(before: last)
            if !scalars[previous].properties.isWhitespace { break }
            last = previous
        }
        return String(scalars[first..<last])
    }
}

public struct AnuxeveGlobalMessage:Decodable,Sendable,Identifiable{
 public let id:String
 let authorId:String,name:String,username:String?,content:String,createdAt:String
 var valid:Bool{id.range(of:"^[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}$",options:.regularExpression) != nil && !authorId.isEmpty && (1...AnuxeveGlobalText.limit).contains(AnuxeveGlobalText.count(content))}
}
private func validGlobalMembershipRevision(_ value:String)->Bool {
    value.utf8.count==64 && value.utf8.allSatisfy{ (48...57).contains($0) || (97...102).contains($0) }
}
struct GlobalMembershipIntent:Codable,Sendable,Equatable {
    let join:Bool
    let rulesVersion:String
    let reviewedRevision:String
    let operationId:String
    var cancelRequested:Bool? = nil
    var valid:Bool {
        rulesVersion=="global-v1" && validGlobalMembershipRevision(reviewedRevision) &&
        AnuxeveGlobalSendReceipt.validId(operationId)
    }
}
struct GlobalMembershipReceipt:Decodable,Sendable,Equatable {
    let version:Int
    let viewerId:String,revision:String
    let joined:Bool,suspended:Bool
    let rulesVersion:String
    let operationId:String?,reviewedRevision:String?
    let requestedJoin:Bool?,cancelled:Bool?
    func valid(owner:String)->Bool {
        guard version==1,!owner.isEmpty,viewerId==owner,rulesVersion=="global-v1",
              validGlobalMembershipRevision(revision) else{return false}
        if let operationId,let reviewedRevision,let requestedJoin {
            return AnuxeveGlobalSendReceipt.validId(operationId) &&
                validGlobalMembershipRevision(reviewedRevision) && reviewedRevision != revision &&
                (cancelled==true || requestedJoin==joined)
        }
        return operationId==nil && reviewedRevision==nil && requestedJoin==nil && cancelled != true
    }
    func confirms(owner:String,intent:GlobalMembershipIntent)->Bool {
        valid(owner:owner) && intent.valid && requestedJoin==intent.join && rulesVersion==intent.rulesVersion &&
        operationId==intent.operationId && reviewedRevision==intent.reviewedRevision
    }
}

public struct AnuxeveGlobalPage:Decodable,Sendable{
 let viewerId:String,joined:Bool,suspended:Bool,rulesVersion:String,messages:[AnuxeveGlobalMessage],nextCursor:String?
 let canRemoveOwnMessages:Bool?
 let feedSnapshotVersion:Int?,requestedBefore:String?,snapshotToken:String?,unchanged:Bool?
 var membership:GlobalMembershipReceipt?=nil
 private static func validSnapshotToken(_ token:String)->Bool{
  token.utf8.count==64&&token.utf8.allSatisfy{(48...57).contains($0)||(97...102).contains($0)}
 }
 func tokenFor(owner:String,before:String)->String?{
  guard feedSnapshotVersion==1,viewerId==owner,requestedBefore==before,unchanged==false,
        let snapshotToken,Self.validSnapshotToken(snapshotToken) else{return nil}
  return snapshotToken
 }
 func adopting(owner:String,before:String,known:Self?)->Self? {
  if feedSnapshotVersion==nil,requestedBefore==nil,snapshotToken==nil,unchanged==nil {
   return confirmed(owner:owner,before:before) ? self:nil
  }
  guard feedSnapshotVersion==1,viewerId==owner,requestedBefore==before,
        let snapshotToken,Self.validSnapshotToken(snapshotToken),let unchanged else{return nil}
  if !unchanged{return confirmed(owner:owner,before:before) ? self:nil}
  guard let known,known.tokenFor(owner:owner,before:before)==snapshotToken,messages.isEmpty,
        joined==known.joined,suspended==known.suspended,rulesVersion==known.rulesVersion,
        nextCursor==known.nextCursor,canRemoveOwnMessages==known.canRemoveOwnMessages,membership==known.membership else{return nil}
  return known
 }
 func removingMessage(_ id:String)->Self{
  Self(viewerId:viewerId,joined:joined,suspended:suspended,rulesVersion:rulesVersion,
       messages:messages.filter{$0.id != id},nextCursor:nextCursor,canRemoveOwnMessages:canRemoveOwnMessages,
       feedSnapshotVersion:nil,requestedBefore:nil,snapshotToken:nil,unchanged:nil,membership:membership)
 }
 func confirmed(owner:String,before:String="")->Bool{
  viewerId==owner && rulesVersion=="global-v1" && messages.count<=40 && messages.allSatisfy(\.valid) &&
  Set(messages.map(\.id)).count==messages.count && (nextCursor==nil || (messages.count==40 && nextCursor != before &&
       nextCursor?.range(of:#"^u?[0-9]{1,19}\.[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}$"#,options:.regularExpression) != nil &&
       nextCursor?.hasSuffix("."+(messages.last?.id ?? ""))==true)) &&
  ((joined && !suspended) || (messages.isEmpty && nextCursor==nil)) &&
  (membership.map { $0.valid(owner:owner) && $0.joined==joined &&
      $0.suspended==suspended && $0.rulesVersion==rulesVersion } ?? true)
 }
}
public struct AnuxeveGlobalAction:Equatable,Sendable{
 let action:String
 var content:String?=nil,clientId:String?=nil,messageId:String?=nil,reason:String?=nil,rulesVersion:String?=nil
}
struct AnuxeveGlobalSendReceipt: Decodable, Sendable {
 let version: Int
 let viewerId: String, clientId: String, state: String
 let messageId: String?
 static func validId(_ value: String) -> Bool {
  value.range(of: #"^[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}$"#, options: .regularExpression) != nil
 }
 func confirmed(owner: String, clientId: String) -> Bool {
  guard version == 1, !owner.isEmpty, viewerId == owner, self.clientId == clientId, Self.validId(clientId) else { return false }
  switch state {
  case "published", "removed": return messageId.map(Self.validId) == true
  case "notObserved", "cancelled": return messageId == nil
  default: return false
  }
 }
}

public struct AnuxeveGlobalReceipt:Decodable,Sendable{
 let viewerId:String,joined:Bool?,suspended:Bool?,rulesVersion:String?,message:AnuxeveGlobalMessage?,clientId:String?,reportedId:String?,removedId:String?,reportReason:String?
 func confirmed(owner:String,request:AnuxeveGlobalAction)->Bool{
  guard viewerId==owner else{return false}
  switch request.action{
   case "join","leave":return joined==(request.action=="join") && rulesVersion=="global-v1" && suspended != nil
   case "send":return clientId==request.clientId && message?.valid==true && message?.authorId==owner && message?.content==request.content.map(AnuxeveGlobalText.trimmed)
   case "report":return reportedId != nil && reportedId==request.messageId &&
       reportReason==request.reason && reportReason.map{["spam","harassment","unsafe","other"].contains($0)}==true
   case "remove":return removedId != nil && removedId==request.messageId
   default:return false
  }
 }
}


public struct AnuxeveSceneSettings: Decodable, Sendable, Equatable {
 var theme:String,visibility:String
 var atmosphere:String?=nil
 var valid:Bool{
  ["classic","forest","ocean","city"].contains(theme)&&["private","connections"].contains(visibility) &&
  (atmosphere.map { ["natural","mist","honey","moonlit"].contains($0) } ?? true)
 }
}
public struct AnuxeveWorldSettings:Decodable,Sendable,Equatable{
 var scene:AnuxeveSceneSettings?
 var treeOverride:String?
 var music:String,musicVisibility:String
 let revision:Int,canCustomizeTree:Bool,signupTree:String
 var hasInactiveAtmosphere:Bool?=nil
 var adaptiveMusic:Bool?=nil
 func forSave(against latest:Self)->Self?{
  guard revision==latest.revision else{return nil}
  var next=latest
  next.music=music;next.musicVisibility=musicVisibility
  if let available=latest.adaptiveMusic{next.adaptiveMusic=adaptiveMusic ?? available}
  if latest.canCustomizeTree{next.treeOverride=treeOverride}
  if let saved=latest.scene{
   var chosen=scene ?? saved
   if !latest.canCustomizeTree{chosen.theme=saved.theme}
   chosen.atmosphere=saved.atmosphere==nil ? nil : chosen.atmosphere ?? saved.atmosphere
   next.scene=chosen
  }
  return next
 }
 var valid:Bool{
  (treeOverride==nil || ["oak","willow","pine"].contains(treeOverride!)) && ["oak","willow","pine"].contains(signupTree) &&
  ["none","dawn","tide","starlight"].contains(music) && ["private","connections"].contains(musicVisibility) && revision>=0 && revision<Int.max && (scene?.valid ?? true)
 }
}
public struct AnuxeveSharedGrowth: Decodable, Sendable {
 let treeStyle: String
 let stage: Int, blossoms: Int, birds: Int
 let foliage: Int?
 var valid: Bool {
  ["oak","willow","pine"].contains(treeStyle) && (0...5).contains(stage) &&
  (0...8).contains(blossoms) && (0...1).contains(birds) &&
  (0...100).contains(foliage ?? 100)
 }
}
struct AnuxeveProfileSaveOperation:Decodable,Sendable {
 let operationId:String
 let reviewedRevision:Int,revision:Int
 var valid:Bool {
  operationId.range(of:"^[a-f0-9]{8}(-[a-f0-9]{4}){3}-[a-f0-9]{12}$",options:.regularExpression) != nil &&
  reviewedRevision>=0 && reviewedRevision<Int.max && revision==reviewedRevision+1
 }
}
public struct AnuxeveWorldReceipt:Decodable,Sendable{
 let viewerId:String,subjectId:String,music:String,settings:AnuxeveWorldSettings?
 let scene:String?
 let growth:AnuxeveSharedGrowth?
 var sceneAtmosphere:String?=nil
 var adaptiveMusic:Bool?=nil
 var musicReview:String?=nil
 var saveOperationVersion:Int?
 var saveOperation:AnuxeveProfileSaveOperation?
 func confirmsSave(_ prior:AnuxeveWorldSettings,operation:String?)->Bool{
  guard let next=settings,prior.revision>=0,prior.revision<Int.max,next.revision==prior.revision+1,
        next.music==prior.music,next.musicVisibility==prior.musicVisibility,next.treeOverride==prior.treeOverride,
        prior.scene==nil || next.scene==prior.scene,prior.adaptiveMusic==nil || next.adaptiveMusic==prior.adaptiveMusic else{return false}
  guard let operation else{return true}
  return saveOperationVersion==1 && saveOperation?.operationId==operation &&
      saveOperation?.reviewedRevision==prior.revision && saveOperation?.revision==next.revision
 }
 func confirmed(viewer:String,subject:String)->Bool{
  viewerId==viewer && subjectId==subject && ["none","dawn","tide","starlight"].contains(music) &&
  (saveOperationVersion==nil || viewer==subject && saveOperationVersion==1) &&
  (saveOperation==nil || saveOperationVersion==1 && saveOperation?.valid==true && saveOperation?.revision==settings?.revision) &&
  ["classic","forest","ocean","city"].contains(scene ?? "classic") &&
  (adaptiveMusic != true || music != "none") &&
  (musicReview.map { music != "none" && $0.range(of: #"^[a-f0-9]{64}$"#,options:.regularExpression) != nil } ?? true) &&
  (sceneAtmosphere.map { ["natural","mist","honey","moonlit"].contains($0) } ?? true) &&
  (viewer==subject ? growth == nil && settings?.valid==true && settings?.music==music && settings?.scene?.atmosphere==sceneAtmosphere &&
     (adaptiveMusic==true)==(settings?.adaptiveMusic==true && music != "none") :
   settings==nil && (growth?.valid ?? true) && (music != "none" || (scene ?? "classic") != "classic" || growth != nil))
 }
}

public struct AnuxeveCirclePeer:Decodable,Sendable,Identifiable,Equatable{
 public let id:String
 let name:String,username:String?
}
struct CircleEditOperation:Decodable,Sendable {
 let operationId:String,mode:String
 let revision:Int,reviewedRevision:Int
 let peerIds:[String]
}
public struct AnuxeveCircles:Decodable,Sendable{
 let viewerId:String,mode:String,revision:Int,selected:[AnuxeveCirclePeer],nextCursor:String?,maxFriends:Int
 private(set) var candidates:[AnuxeveCirclePeer]
 let candidateSearch:String?,candidateAfter:String?
 var operationVersion:Int?=nil
 var operation:CircleEditOperation?=nil
 func confirms(_ id:String,reviewed:Int,wantedMode:String,peers:[String])->Bool {
  guard operationVersion==1,let operation else{return false}
  return operation.operationId==id&&operation.reviewedRevision==reviewed&&operation.mode==wantedMode&&Set(operation.peerIds)==Set(peers)
 }
 func confirmed(_ owner:String,search:String="",after:String="")->AnuxeveCircles?{
  let id="^[A-Za-z0-9_-]{1,128}$"
  guard viewerId==owner,["peers","close","private"].contains(mode),revision>=0,revision<Int.max,maxFriends==100,
        selected.count<=maxFriends,candidates.count<=50,Set(selected.map{$0.id}).count==selected.count,
        (selected+candidates).allSatisfy({$0.id != owner && $0.id.range(of:id,options:.regularExpression) != nil}),
        candidates.allSatisfy({$0.id>after}),
        zip(candidates,candidates.dropFirst()).allSatisfy({$0.0.id<$0.1.id}),
        nextCursor==nil || (candidates.count==50 && nextCursor==candidates.last?.id) else{return nil}
  guard operationVersion==nil||operationVersion==1 else{return nil}
  if let operation {
   guard operationVersion==1,AnuxeveGlobalSendReceipt.validId(operation.operationId),
         operation.reviewedRevision>=0,operation.reviewedRevision<Int.max,operation.revision==operation.reviewedRevision+1,
         operation.revision==revision,operation.mode==mode,operation.peerIds.count==selected.count,
         Set(operation.peerIds)==Set(selected.map(\.id)) else{return nil}
  }
  if candidateSearch != nil || candidateAfter != nil{
   return candidateSearch==search && candidateAfter==after ? self : nil
  }
  if search.isEmpty{return self}
  var page=self
  page.candidates=candidates.filter{
   $0.name.range(of:search,options:[.caseInsensitive,.literal]) != nil ||
   $0.username?.range(of:search,options:[.caseInsensitive,.literal]) != nil
  }
  return page
 }
}

struct AnuxeveSignIn: Decodable, Equatable, Identifiable, Sendable {
    let id: String
    let openedAt: String
    let expiresAt: String
    let platform: String?
    let current: Bool
    let review: String?

    static func validSeal(_ value: String) -> Bool {
        value.utf8.count <= 2048 && value.range(of: "^[A-Za-z0-9_-]{1,2048}$", options: .regularExpression) != nil
    }
    var valid: Bool {
        guard id.range(of: "^[0-9a-f]{64}$", options: .regularExpression) != nil,
              platform == nil || platform == "ios" || platform == "android",
              let opened = PulseFormat.date(openedAt), let expiry = PulseFormat.date(expiresAt),
              expiry > opened else { return false }
        return current ? review == nil : (review.map(Self.validSeal) == true)
    }
    var label: String {
        if current { return "Current sign-in" }
        if platform == "android" { return "Android sign-in" }
        if platform == "ios" { return "iOS sign-in" }
        return "Other sign-in"
    }
}

struct AnuxeveDeletionRequestReceipt: Decodable, Sendable {
    let deletionRequestVersion: Int
    let ownerId: String, state: String
    let operationId: String?, requestedAt: String?

    func confirms(owner: String, submitted: String? = nil) -> Bool {
        guard deletionRequestVersion == 1, ownerId == owner else { return false }
        if let submitted, state != "pending" || submitted != operationId { return false }
        switch state {
        case "available", "unavailable": return operationId == nil && requestedAt == nil
        case "pending":
            return operationId?.range(of: "^[A-Za-z0-9_-]{16,128}$", options: .regularExpression) != nil &&
                requestedAt.flatMap { PulseFormat.date($0) } != nil
        default: return false
        }
    }
}

struct AnuxevePasswordChangeReceipt: Decodable, Sendable {
    let passwordChangeVersion: Int
    let ownerId: String, state: String
    let operationId: String?, changedAt: String?
    let revokedOtherSessions: Int?

    func confirms(owner: String, operation: String?) -> Bool {
        guard passwordChangeVersion == 1, ownerId == owner, operationId == operation else { return false }
        switch state {
        case "available": return operation == nil && changedAt == nil && revokedOtherSessions == nil
        case "unavailable": return changedAt == nil && revokedOtherSessions == nil
        case "unconfirmed": return operation != nil && changedAt == nil && revokedOtherSessions == nil
        case "changed":
            return operation != nil && changedAt.flatMap({ PulseFormat.date($0) }) != nil && (revokedOtherSessions ?? -1) >= 0
        default: return false
        }
    }
}

struct AnuxeveSignIns: Decodable, Sendable {
    let sessionPageVersion: Int
    let ownerId: String
    let requestCursor: String
    let sessions: [AnuxeveSignIn]
    let nextCursor: String?
    let hasMore: Bool

    func confirmed(owner: String, cursor: String?) -> Bool {
        let currentCount = sessions.filter(\.current).count
        guard sessionPageVersion == 1, ownerId == owner, requestCursor == (cursor ?? ""),
              sessions.count <= (cursor == nil ? 25 : 24), sessions.allSatisfy(\.valid),
              Set(sessions.map(\.id)).count == sessions.count,
              (cursor == nil ? (sessions.first?.current == true && currentCount == 1) : currentCount == 0) else { return false }
        if hasMore {
            guard let nextCursor, nextCursor != cursor, AnuxeveSignIn.validSeal(nextCursor) else { return false }
            return sessions.count - currentCount == 24
        }
        return nextCursor == nil
    }
}

struct AnuxeveSignInDecision: Decodable, Sendable {
    let sessionDecisionVersion: Int
    let ownerId: String
    let sessionId: String
    let review: String
    let action: String
    let state: String

    func confirmed(owner: String, reviewed: AnuxeveSignIn, action expected: String) -> Bool {
        sessionDecisionVersion == 1 && ownerId == owner && sessionId == reviewed.id &&
            !reviewed.current && reviewed.valid && review == reviewed.review && action == expected &&
            (action == "observe" ? ["active", "expired", "revoked", "notObserved"] : ["expired", "revoked", "notObserved"]).contains(state)
    }
}

public struct AnuxeveSecurityReceipt:Decodable,Sendable{
    let ownerId:String,currentSession:Bool,otherSessions:Int,revoked:Int
    var review:String?=nil
    var reviewVersion:Int?=nil
    var revokedFromReview:String?=nil
}

struct NativeLegacyInvitation: Decodable, Sendable, Equatable {
    let id: String
    let revision, displayForMillis: Int64
    var valid: Bool {
        id.range(of: #"^[a-f0-9]{32}$"#, options: .regularExpression) != nil &&
            (1..<Int64.max).contains(revision) && (1...25_000).contains(displayForMillis)
    }
}

struct NativeFeaturePreview: Decodable, Sendable {
    let version: Int
    let ownerId: String
    let feature, stage: String?
    let stageRevision: Int64?
    let eligible, enabled: Bool
    let revision: Int64
    let displayForMillis: Int64?

    func confirms(_ owner: String) -> Bool {
        guard version==1, ownerId==owner, (0..<Int64.max).contains(revision) else { return false }
        if feature==nil { return stage==nil && stageRevision==nil && displayForMillis==nil && revision==0 && !eligible && !enabled }
        return feature=="community-mentions" && ["early","alpha"].contains(stage ?? "") &&
            (1..<Int64.max).contains(stageRevision ?? 0) && (1...25_000).contains(displayForMillis ?? 0)
    }
}

enum PaidChatLook: String, Decodable, CaseIterable, Sendable {
    case standard, aurora, neon, ember
}

struct NativePaidChatTheme: Decodable, Sendable {
    let version: Int
    let ownerId: String
    let theme: PaidChatLook
    let revision: Int64
    let canCustomize: Bool
    let displayForMillis: Int64

    func confirms(owner: String) -> Bool {
        version == 1 && !owner.isEmpty && ownerId == owner && (0..<Int64.max).contains(revision) &&
            (canCustomize ? (1...25_000).contains(displayForMillis) : theme == .standard && displayForMillis == 0)
    }
}

public struct AnuxeveUploadQuota:Decodable,Sendable{let ownerId:String,tier:String,utcDay:String,usedBytes:Int64,limitBytes:Int64?,remainingBytes:Int64?,resetsAt:String}

public struct AnuxeveAnalyticsMetrics:Decodable,Sendable{
 public let sent:Int64,received:Int64,confirmedReads:Int64,activeStories:Int64,visibleStoryReceipts:Int64,connections:Int64
 var valid:Bool{[sent,received,confirmedReads,activeStories,visibleStoryReceipts,connections].allSatisfy{$0>=0}&&confirmedReads<=sent}
}
public struct AnuxeveAnalyticsReceipt:Decodable,Sendable{
 public let ownerId:String
 public let days:Int
 public let tier:String
 public let metrics:AnuxeveAnalyticsMetrics
 public let asOf:String
}

public struct AnuxeveSupportTicket:Decodable,Sendable,Identifiable{
 public let id:String,ownerId:String,subject:String,category:String,state:String,updatedAt:String
 public let priority:Int
 public let closeReview:String?
 public let membershipLane:Bool?
 public let legacyTeamLane:Bool?
}
public struct AnuxeveSupportMessage:Decodable,Sendable,Identifiable{
 public let id:String,role:String,body:String,createdAt:String
}
public struct AnuxeveSupportReceipt:Decodable,Sendable{
 public let ownerId:String
 public let canStaff:Bool,staff:Bool
 public let tickets:[AnuxeveSupportTicket],messages:[AnuxeveSupportMessage]
 public let ticket:AnuxeveSupportTicket?
 public let pageCursor:String?,nextCursor:String?
 public let closedFromReview:String?,closeClientId:String?
 public let messageReceiptVersion:Int?
 public let acceptedMessageId:String?,messageClientId:String?
 public let recoveryVersion:Int?
 public let membershipSupport:Bool?
 public let legacyTeamSupport:Bool?
 public let legacyTeamCanReply:Bool?
 public let threadMessageLimit:Int?
 var remainingThreadMessages:Int?{threadMessageLimit.map{$0-messages.count}}
 func confirmed(owner:String,expected:String?)->Bool{
  ownerId==owner && !staff && tickets.count<=30 && messages.count<=100 && (expected==nil || ticket?.id==expected) &&
  (pageCursor.map{(3...150).contains($0.utf8.count)} ?? true) &&
  (nextCursor.map{(3...150).contains($0.utf8.count) && $0 != pageCursor && !tickets.isEmpty} ?? true) &&
  ((pageCursor==nil && nextCursor==nil) || ticket==nil) &&
  (tickets+(ticket.map{[$0]} ?? [])).allSatisfy{$0.ownerId==owner && !$0.id.isEmpty && ["open","closed"].contains($0.state) && (0...2).contains($0.priority) && ($0.membershipLane != true || (1...2).contains($0.priority)) &&
    ($0.legacyTeamLane != true || $0.priority==2 && $0.membershipLane != true)} &&
  (legacyTeamCanReply==nil || ticket?.legacyTeamLane==true) &&
  (threadMessageLimit.map{limit in
   ticket != nil && (1...100).contains(limit) && messages.count<=limit && Set(messages.map(\.id)).count==messages.count
  } ?? true) &&
  messages.allSatisfy{!$0.id.isEmpty && ["user","staff"].contains($0.role) && !$0.body.isEmpty}
 }
}
public struct AnuxeveSupportWrite:Equatable,Sendable{
 public var action:String,ticketId:String="",clientId:String="",subject:String="",category:String="help",body:String=""
 public var closeReview:String?=nil
 public var messageReceiptVersion:Int?=nil
 public var membershipLane=false
 public var legacyTeamLane=false
}

struct AnuxeveSupportOperation:Codable,Sendable,Equatable{
 let action:String,clientId:String,ticketId:String
 var valid:Bool{
  clientId.utf8.count==36&&UUID(uuidString:clientId) != nil &&
  ((action=="create"&&ticketId.isEmpty)||(action=="reply"&&Self.nativeId(ticketId)))
 }
 static func nativeId(_ value:String?)->Bool{
  guard let value,value.utf8.count==32 else{return false}
  return value.utf8.allSatisfy{(48...57).contains($0)||(97...102).contains($0)}
 }
}
struct AnuxeveSupportOperationReceipt:Decodable,Sendable{
 let version:Int
 let ownerId:String,action:String,clientId:String,requestTicketId:String,state:String
 let ticketId:String?,messageId:String?
 func confirms(owner:String,_ input:AnuxeveSupportOperation)->Bool{
  guard version==1,ownerId==owner,action==input.action,clientId==input.clientId,requestTicketId==input.ticketId else{return false}
  if state=="notObserved"{return ticketId==nil&&messageId==nil}
  return state=="accepted"&&AnuxeveSupportOperation.nativeId(ticketId)&&AnuxeveSupportOperation.nativeId(messageId) &&
    (action=="create"||ticketId==requestTicketId)
 }
}

public struct AnuxeveExpressionOptions:Decodable,Sendable{
 let moods:[String],auras:[String],bios:[String]
 var layouts:[String]?=nil
 var nameMotion:Bool?=nil
 var avatarExpression:Bool?=nil
 var bioFonts:[String]?=nil
 var bioTreatment:Bool?=nil
 var bioAnimation:Bool?=nil
 var statusMotions:[String]?=nil
 var confirmedStatusMotions:[String]{statusMotions==anuxeveStatusMotions ? anuxeveStatusMotions : []}
 var confirmedBioFonts:[String]{anuxeveBioFonts.filter{bioFonts?.contains($0)==true}}
}

struct AnuxeveRoomPresence:Decodable,Sendable{
    let ownerId:String,roomId:String,peerId:String?,availability:String?,lastSeenAt:String?
    func confirmed(owner:String,room:String)->Bool{
        guard ownerId==owner,roomId==room else{return false}
        guard let peerId else{return availability==nil && lastSeenAt==nil}
        return !peerId.isEmpty && peerId != owner && availability.map{["available","away","dnd","offline"].contains($0)} == true &&
            (lastSeenAt == nil || PulseFormat.date(lastSeenAt) != nil)
    }
    var label:String?{
        switch availability {
        case "available":return "Online"
        case "away":return "Away"
        case "dnd":return "Do not disturb"
        case "offline":return lastSeenAt.map{"Last seen "+PulseFormat.rowTime($0)} ?? "Offline"
        default:return nil
        }
    }
}

struct AnuxeveLiveTyper: Decodable, Sendable, Equatable {
    let roomId: String, userId: String, name: String
    let visibleForMillis: Int?
}
struct AnuxeveLiveSnapshot:Decodable,Sendable{
 let ownerId:String,version:Int,fingerprint:String,onlineIds:[String],typers:[AnuxeveLiveTyper]
 func confirmed(_ owner:String)->Bool{
  ownerId==owner && version==1 && fingerprint.range(of:"^[a-f0-9]{64}$",options:.regularExpression) != nil &&
  onlineIds.count<=500 && Set(onlineIds).count==onlineIds.count && onlineIds.allSatisfy{!$0.isEmpty && $0 != owner} &&
  typers.count<=200 && Set(typers.map{$0.roomId+"|"+$0.userId}).count==typers.count &&
  typers.allSatisfy { !$0.roomId.isEmpty && !$0.userId.isEmpty && $0.userId != owner &&
      ($0.visibleForMillis.map { (0...4_000).contains($0) } ?? true) }
 }
}

struct AnuxeveNativeCallConfig:Decodable,Sendable{
    let ownerId:String,available:Bool,iceServers:[PulseIceServer],expiresAt:String?
}
struct AnuxeveNativeCallAck:Decodable{
    let ownerId:String,callId:String,event:String,accepted:Bool
    let receiptVersion: Int?, receiptNonce: String?, conversationId: String?, recipientId: String?, kind: String?

    func confirmedScope(nonce: String, payload: [String: Any]) -> Bool {
        if receiptVersion == nil, receiptNonce == nil, conversationId == nil, recipientId == nil, kind == nil { return true }
        guard let room = payload["conversationId"] as? String, let peer = payload["to"] as? String,
              let mode = payload["kind"] as? String else { return false }
        return receiptVersion == 1 && receiptNonce == nonce && conversationId == room && recipientId == peer && kind == mode
    }
}
struct AnuxeveNativeCallPayload:Decodable,Sendable{
    let callId:String,conversationId:String,from:String,to:String,kind:String
    let sdp:String?,candidate:String?,sdpMid:String?,reason:String?
    let sdpMLineIndex:Int?,durationSec:Int64?
    let callerName:String?,callerColor:String?,callerAvatar:String?
    func valid(_ owner:String)->Bool{
        to==owner && !from.isEmpty && from != owner && !conversationId.isEmpty &&
        callId.range(of:"^[A-Za-z0-9_-]{16,64}$",options:.regularExpression) != nil && ["voice","video"].contains(kind)
    }
    var raw:[String:Any]{
        var r:[String:Any]=["callId":callId,"conversationId":conversationId,"from":from,"to":to,"kind":kind]
        r["sdp"]=sdp;r["candidate"]=candidate;r["sdpMid"]=sdpMid;r["sdpMLineIndex"]=sdpMLineIndex
        r["reason"]=reason;r["durationSec"]=durationSec;r["callerName"]=callerName;r["callerColor"]=callerColor;r["callerAvatar"]=callerAvatar
        return r
    }
}
struct AnuxeveNativeCallSignal:Decodable,Sendable{
    let seq:Int64,event:String,payload:AnuxeveNativeCallPayload
}
struct AnuxeveNativeCallFeed:Decodable,Sendable{
    let ownerId:String,version:Int,nextCursor:Int64,signals:[AnuxeveNativeCallSignal],active:[AnuxeveNativeCallPayload]
    let activeComplete: Bool?
    let requestedAfter: Int64?
    let mediaLeaseVersion: Int?, retainedCallId: String?, mediaLeaseRenewed: Bool?

    func confirmsMediaLease(_ requestedCall: String?) -> Bool {
        guard let mediaLeaseVersion else { return retainedCallId == nil && mediaLeaseRenewed == nil }
        return mediaLeaseVersion == 1 && retainedCallId == (requestedCall ?? "") &&
            mediaLeaseRenewed != nil && (requestedCall != nil || mediaLeaseRenewed == false)
    }

    func confirmed(_ owner:String,after:Int64)->Bool{
        guard ownerId==owner,version==1,requestedAfter==nil || requestedAfter==after,
              signals.count<=100,active.count<=10,
              Set(active.map{$0.callId}).count==active.count,active.allSatisfy({$0.valid(owner)}) else{return false}
        var identities = Dictionary(uniqueKeysWithValues: active.map { ($0.callId, $0) })
        var last=after
        for s in signals{
            guard s.seq>last,s.payload.valid(owner),["call:offer","call:answer","call:ice","call:reject","call:cancel","call:hangup"].contains(s.event) else{return false}
            if let seen = identities[s.payload.callId] {
                guard seen.conversationId == s.payload.conversationId, seen.from == s.payload.from,
                      seen.to == s.payload.to, seen.kind == s.payload.kind else { return false }
            } else { identities[s.payload.callId] = s.payload }
            if ["call:offer","call:answer"].contains(s.event),s.payload.sdp?.hasPrefix("v=0") != true{return false}
            if s.event=="call:ice",s.payload.candidate?.isEmpty != false{return false}
            last=s.seq
        }
        return nextCursor==last
    }
}


struct ProfileAudioShareOperation:Decodable,Sendable {
    let operationId:String,assetId:String,visibility:String
    let reviewedRevision:Int,revision:Int
    func confirms(_ id:String,asset:String,prior:Int,visibility:String)->Bool{
        operationId==id&&assetId==asset&&reviewedRevision==prior&&self.visibility==visibility
    }
}
private func validProfileAudioSharing(_ version:Int?,_ asset:String?,_ op:ProfileAudioShareOperation?,_ revision:Int,
    _ visibility:String,_ hasRecording:Bool)->Bool {
    if version==nil{return asset==nil&&op==nil}
    guard version==1,(asset != nil)==hasRecording,
          asset.map({$0.range(of:"^[a-f0-9]{32}$",options:.regularExpression) != nil}) ?? true else{return false}
    return op.map{AnuxeveGlobalSendReceipt.validId($0.operationId)&&$0.assetId==asset&&$0.reviewedRevision>=0 &&
        $0.revision >= $0.reviewedRevision&&$0.revision-$0.reviewedRevision<=1&&$0.revision==revision&&$0.visibility==visibility} ?? true
}

struct ProfileTrackReceipt: Decodable, Sendable {
    struct Track: Decodable, Equatable, Sendable {
        let provider: String
        let id: String
        var serviceName: String { provider == "spotify" ? "Spotify" : "YouTube" }

        static func normalize(_ input: String) -> Track? {
            let raw = input.trimmingCharacters(in: .whitespacesAndNewlines)
            guard !raw.isEmpty, raw.utf8.count <= 2048, let parts = URLComponents(string: raw),
                  parts.scheme == "https", let host = parts.host?.lowercased(),
                  parts.percentEncodedHost?.lowercased() == host, parts.port == nil,
                  parts.user == nil, parts.password == nil, parts.percentEncodedPath == parts.path else { return nil }
            let path = parts.path
            let segments = String(path.dropFirst()).components(separatedBy: "/")
            let candidate: Track
            switch host {
            case "open.spotify.com":
                let localized = segments.count == 3 &&
                    segments[0].range(of: #"^intl-[a-z]{2}(?:-[A-Za-z]{2})?$"#, options: .regularExpression) != nil
                let track = localized ? Array(segments.dropFirst()) : segments
                guard track.count == 2, track[0] == "track" else { return nil }
                candidate = Track(provider: "spotify", id: track[1])
            case "youtube.com", "www.youtube.com", "m.youtube.com", "music.youtube.com":
                let ids = parts.queryItems?.filter { $0.name == "v" } ?? []
                guard path == "/watch", ids.count == 1, let id = ids.first?.value else { return nil }
                candidate = Track(provider: "youtube", id: id)
            case "youtu.be":
                guard segments.count == 1 else { return nil }
                candidate = Track(provider: "youtube", id: segments[0])
            default: return nil
            }
            return candidate.url == nil ? nil : candidate
        }

        var url: URL? {
            if provider == "spotify", id.range(of: #"^[A-Za-z0-9]{22}$"#, options: .regularExpression) != nil {
                return URL(string: "https://open.spotify.com/track/\(id)")
            }
            if provider == "youtube", id.range(of: #"^[A-Za-z0-9_-]{11}$"#, options: .regularExpression) != nil {
                return URL(string: "https://www.youtube.com/watch?v=\(id)")
            }
            return nil
        }
    }

    struct Settings: Decodable, Equatable, Sendable {
        let visibility: String
        let revision: Int64
        let canLink: Bool
    }

    let trackVersion: Int
    let viewerId: String
    let subjectId: String
    let track: Track?
    let settings: Settings?
    let operationId: String?
    let visibilityReceipt: String?
    let displayForMillis: Int?

    func confirmed(viewer: String, subject: String) -> Bool {
        guard trackVersion == 1, viewerId == viewer, subjectId == subject,
              track == nil || track?.url != nil else { return false }
        if viewer != subject {
            guard settings == nil, track != nil, operationId == nil else { return false }
            if let visibilityReceipt, let displayForMillis {
                return visibilityReceipt.range(of: #"^[a-f0-9]{64}$"#, options: .regularExpression) != nil &&
                    (1...25_000).contains(displayForMillis)
            }
            return visibilityReceipt == nil && displayForMillis == nil
        }
        guard visibilityReceipt == nil, displayForMillis == nil, let settings else { return false }
        return (0..<(Int64(1) << 62)).contains(settings.revision) &&
            (settings.visibility == "private" || (settings.visibility == "connections" && track != nil))
    }
}

struct ProfileSoundtrackReceipt: Decodable, Sendable {
    struct Clip: Decodable, Sendable, Equatable {
        let path: String
        let durationMs: Int
        let visibilityReceipt: String?
        func valid(subject: String) -> Bool {
            let prefix = "/api/uploads/profile-soundtrack/\(subject)/"
            return subject.range(of: #"^[A-Za-z0-9_-]{1,128}$"#, options: .regularExpression) != nil &&
                path.hasPrefix(prefix) && (500...15000).contains(durationMs) &&
                (visibilityReceipt.map { $0.range(of: #"^[a-f0-9]{64}$"#, options: .regularExpression) != nil } ?? true) &&
                String(path.dropFirst(prefix.count)).range(of: #"^[a-f0-9]{32}$"#, options: .regularExpression) != nil
        }
    }
    struct Settings: Decodable, Sendable {
        let revision: Int
        let visibility: String
        let canUpload: Bool
        let hasRecording:Bool
        let sharingVersion:Int?
        let assetId:String?
        let sharingOperation:ProfileAudioShareOperation?
    }
    let soundtrackVersion: Int
    let viewerId: String
    let subjectId: String
    let clip: Clip?
    let settings: Settings?
    func confirmed(viewer: String, subject: String) -> Bool {
        guard soundtrackVersion == 1, viewerId == viewer, subjectId == subject,
              clip?.valid(subject: subject) ?? true else { return false }
        if viewer != subject { return settings == nil && clip != nil }
        guard let settings else { return false }
        return settings.revision >= 0 && ["private", "connections"].contains(settings.visibility) &&
            (clip == nil || (settings.canUpload && settings.hasRecording)) &&
            validProfileAudioSharing(settings.sharingVersion,settings.assetId,settings.sharingOperation,settings.revision,settings.visibility,settings.hasRecording)
    }
}


struct NativeVoiceBioReceipt: Decodable, Sendable {
    struct Clip: Decodable, Sendable, Equatable {
        let path: String
        let durationMs: Int
        let visibilityReceipt: String?
        func valid(subject: String) -> Bool {
            let prefix = "/api/uploads/voice-bio/\(subject)/"
            return path.hasPrefix(prefix) && (500...15000).contains(durationMs) &&
                String(path.dropFirst(prefix.count)).range(of: "^[a-f0-9]{32}$", options: .regularExpression) != nil &&
                (visibilityReceipt.map { $0.range(of: #"^[a-f0-9]{64}$"#, options: .regularExpression) != nil } ?? true)
        }
    }
    struct Settings: Decodable, Sendable {
        let revision: Int
        let visibility: String
        let canRecord: Bool
        let hasRecording:Bool
        let sharingVersion:Int?
        let assetId:String?
        let sharingOperation:ProfileAudioShareOperation?
    }
    let voiceBioVersion: Int
    let viewerId: String
    let subjectId: String
    let clip: Clip?
    let settings: Settings?
    func isConfirmed(viewer: String, subject: String) -> Bool {
        guard voiceBioVersion == 1, viewerId == viewer, subjectId == subject, clip?.valid(subject: subject) ?? true else { return false }
        if viewer != subject { return settings == nil && clip != nil }
        guard let settings else { return false }
        return settings.revision >= 0 && settings.revision < Int.max &&
            ["private", "connections"].contains(settings.visibility) &&
            ((clip != nil) == (settings.canRecord && settings.hasRecording)) &&
            validProfileAudioSharing(settings.sharingVersion,settings.assetId,settings.sharingOperation,settings.revision,settings.visibility,settings.hasRecording)
    }
}


struct NativePriorityListEntry:Decodable,Sendable,Identifiable{
    let peerId:String,name:String,username:String,revision:Int
    let connectionRevision:Int?
    var id:String{peerId}
    var label:String{name.isEmpty ? (username.isEmpty ? "Contact" : "@"+username) : name}
}

struct NativePriorityListReceipt:Decodable,Sendable{
    let priorityVersion:Int,userId:String,after:String
    let entries:[NativePriorityListEntry],next:String?
    let available:Bool?
    let priorityOperationVersion:Int?
    let priorityRecoveryVersion:Int?
    let search:String?
    func confirmed(owner:String,cursor:String?,expectedAvailable:Bool=false,expectedSearch:String="")->Bool{
        priorityVersion==1 && userId==owner && after==(cursor ?? "") && (search ?? "")==expectedSearch && entries.count<=30 &&
        (priorityOperationVersion==nil || priorityOperationVersion==1) && (available ?? false)==expectedAvailable && Set(entries.map(\.peerId)).count==entries.count &&
        entries.allSatisfy{$0.peerId != owner && $0.peerId != after &&
            (expectedAvailable ? ($0.revision>=0 && ($0.connectionRevision ?? 0)>0) :
                ($0.revision>0 && ($0.connectionRevision.map { $0 > 0 } ?? true))) &&
            $0.peerId.range(of:"^[A-Za-z0-9_-]{1,128}$",options:.regularExpression) != nil} &&
        (next==nil || (entries.count==30 && next==entries.last?.peerId))
    }
}

struct NativePriorityOperation:Decodable,Sendable {
    let operationId:String
    let reviewedRevision:Int,revision:Int,connectionRevision:Int
    let enabled:Bool
    let requestedEnabled:Bool?,cancelled:Bool?
    var valid:Bool {
        AnuxeveGlobalSendReceipt.validId(operationId) && reviewedRevision>=0 &&
            revision>=reviewedRevision && revision-reviewedRevision<=1 && connectionRevision>0 &&
            (cancelled==true ? requestedEnabled != nil && revision>reviewedRevision :
                requestedEnabled==nil || requestedEnabled==enabled)
    }
}
struct PriorityRecoveryIntent:Codable,Sendable,Equatable {
    let peer:String
    let enabled:Bool
    let revision:Int,connectionRevision:Int
    let operationId:String
    var cancelRequested:Bool?=nil
    var valid:Bool {
        peer.range(of:"^[A-Za-z0-9_-]{1,128}$",options:.regularExpression) != nil &&
            revision>=0 && connectionRevision>0 && AnuxeveGlobalSendReceipt.validId(operationId)
    }
    func matches(_ state:NativePriorityContactReceipt)->Bool {
        state.peerId==peer && state.confirmsOperation(operationId,reviewed:revision,connection:connectionRevision,desired:enabled)
    }
    func superseded(_ state:NativePriorityContactReceipt)->Bool {
        state.peerId==peer && (!state.eligible || state.connectionRevision != connectionRevision || state.revision>revision)
    }
}

struct NativePriorityContactReceipt: Decodable, Sendable {
    let priorityVersion: Int
    let userId: String, peerId: String
    let revision: Int
    let eligible: Bool, enabled: Bool
    let connectionRevision:Int?
    let priorityOperationVersion:Int?
    let operation:NativePriorityOperation?
    let priorityRecoveryVersion:Int?
    func confirmed(owner: String, peer: String) -> Bool {
        priorityVersion == 1 && userId == owner && peerId == peer && revision >= 0 && (!enabled || eligible) &&
            (connectionRevision.map { eligible && $0 > 0 } ?? true) &&
            (priorityOperationVersion==nil || priorityOperationVersion==1) &&
            (operation.map { priorityOperationVersion==1 && eligible && $0.valid && $0.enabled==enabled &&
                $0.revision==revision && $0.connectionRevision==connectionRevision } ?? true)
    }
    func confirmsOperation(_ id:String,reviewed:Int,connection:Int,desired:Bool)->Bool {
        guard priorityOperationVersion==1,let operation else{return false}
        return operation.operationId==id && operation.reviewedRevision==reviewed &&
            operation.connectionRevision==connection && (operation.requestedEnabled ?? operation.enabled)==desired
    }
}

extension WireUser {
    var profileEditFields: [String: String] {
        ["name": name, "about": about ?? "", "color": color ?? "", "avatar": avatar ?? "",
         "coverImage": coverImage ?? "", "statusEmoji": statusEmoji ?? "", "statusText": statusText ?? "",
         "username": username ?? ""]
    }
}

struct CrossStarlinkRef: Hashable, Sendable {
    let story:String, author:String
    static func valid(_ id:String) -> Bool {
        !id.isEmpty && id.utf8.count <= 128 && id.utf8.allSatisfy { byte in
            (65...90).contains(byte) || (97...122).contains(byte) ||
                (48...57).contains(byte) || byte == 45 || byte == 95
        }
    }
    static func validCursor(_ cursor:String) -> Bool {
        !cursor.isEmpty && cursor.utf8.count <= 2048 && !cursor.unicodeScalars.contains(where: { CharacterSet.controlCharacters.contains($0) })
    }
}

struct CrossStarlinkPair: Hashable, Sendable {
    let source:CrossStarlinkRef, target:CrossStarlinkRef
    let revision:Int64
}

enum CrossStarlinkAction:String,Decodable,Equatable,Sendable {
    case offer, accept, revoke
    var result:String {
        switch self { case .offer: return "pending"; case .accept: return "active"; case .revoke: return "revoked" }
    }
    func accepts(_ row:CrossStarlinkRow)->Bool {
        switch self {
        case .offer: return row.state == .candidate && row.revision == 0
        case .accept: return row.state == .incoming && row.revision > 0
        case .revoke: return row.state != .candidate && row.revision > 0
        }
    }
}

struct CrossStarlinkRow:Decodable,Equatable,Identifiable,Sendable {
    enum Status:String,Decodable,Sendable { case linked, incoming, outgoing, candidate }
    let id:String, authorId:String, authorName:String, authorColor:String?, label:String, expiresAt:String
    let revision:Int64, state:Status
    var ref:CrossStarlinkRef { CrossStarlinkRef(story:id,author:authorId) }
    var live:Bool { PulseFormat.date(expiresAt).map { $0 > Date() } == true }
    func valid(for source:CrossStarlinkRef)->Bool {
        CrossStarlinkRef.valid(id) && CrossStarlinkRef.valid(authorId) &&
        id != source.story && authorId != source.author &&
        !authorName.isEmpty && authorName.utf8.count <= 512 && label.utf8.count <= 2048 &&
        (authorColor?.utf8.count ?? 0) <= 128 && PulseFormat.date(expiresAt) != nil &&
        (state == .candidate ? revision == 0 : revision > 0)
    }
}

struct CrossStarlinkPage:Decodable,Sendable {
    let version:Int, viewerId:String, storyId:String, authorId:String, displayForMs:Int64, canManage:Bool
    let links:[CrossStarlinkRow], requests:[CrossStarlinkRow], candidates:[CrossStarlinkRow], nextCursor:String?
    func valid(viewer:String, story:String, author:String)->Bool {
        let source = CrossStarlinkRef(story:story,author:author)
        let rows = links + requests + candidates
        return version == 1 && viewerId == viewer && storyId == story && authorId == author &&
            (1...30_000).contains(displayForMs) && rows.count <= 128 &&
            (canManage ? viewer == author : requests.isEmpty && candidates.isEmpty && nextCursor == nil) &&
            links.allSatisfy { $0.state == .linked } &&
            requests.allSatisfy { $0.state == .incoming || $0.state == .outgoing } &&
            candidates.allSatisfy { $0.state == .candidate } &&
            Set(rows.map(\.ref)).count == rows.count && rows.allSatisfy { $0.valid(for:source) } &&
            nextCursor.map(CrossStarlinkRef.validCursor) != false
    }
}

private struct CrossStarlinkChangeReceipt:Decodable {
    let version:Int, viewerId:String, storyId:String, authorId:String, peerStoryId:String, peerAuthorId:String
    let operationId:String, action:CrossStarlinkAction, revision:Int64, state:String
}

struct CrossStarlinkOpen:Decodable,Sendable {
    struct Author:Decodable,Sendable {
        let id:String, name:String, color:String?
    }
    let version:Int, viewerId:String, storyId:String, authorId:String, targetStoryId:String, targetAuthorId:String
    let revision:Int64, validForMs:Int64, targetAuthor:Author, story:WireStoryItem
    func valid(viewer:String, pair:CrossStarlinkPair)->Bool {
        let path = "/api/v2/stories/\(pair.target.story)/media"
        let validMedia:Bool
        switch story.kind {
        case "image": validMedia = story.imagePath == path && story.videoPath == nil
        case "video": validMedia = story.videoPath == path && story.imagePath == nil
        case "text": validMedia = story.imagePath == nil && story.videoPath == nil
        default: validMedia = false
        }
        return version == 1 && viewerId == viewer && storyId == pair.source.story && authorId == pair.source.author &&
            targetStoryId == pair.target.story && targetAuthorId == pair.target.author && revision == pair.revision &&
            (1...8_000).contains(validForMs) && targetAuthor.id == targetAuthorId &&
            !targetAuthor.name.isEmpty && targetAuthor.name.utf8.count <= 512 && (targetAuthor.color?.utf8.count ?? 0) <= 128 &&
            story.id == targetStoryId && validMedia && (PulseFormat.date(story.expiresAt).map { $0 > Date() } == true)
    }
}

struct NearbyLiveCell:Sendable {
    let value:String
    init?(latitude:Double,longitude:Double) {
        guard latitude.isFinite,longitude.isFinite,latitude >= -72,latitude < 72,
              longitude >= -180,longitude <= 180 else { return nil }
        let lon = longitude == 180 ? -180 : longitude
        // The validated coordinate interval bounds the real grid. Floating
        // addition at the upper edge can round to the next representable band.
        let y = min(575,max(0,Int(floor((latitude + 72) * 4))))
        let x = min(719,max(0,Int(floor((lon + 180) * 2))))
        value = "r1.\(y).\(x)"
    }
}
struct NearbyLiveAttempt:Hashable,Sendable {
    let ownerId:String
    let revision:Int64, generation:Int64
    private let random = UUID()
    var id:String { random.uuidString.lowercased() }
}
struct NearbyLiveCapability:Decodable,Sendable {
    let version:Int,ownerId:String,revision:Int64,generation:Int64,leaseSeconds:Int
}
struct NearbyLiveStart:Decodable,Sendable {
    let version:Int,ownerId:String,revision:Int64,generation:Int64,leaseId:String,validForMs:Int64
}
private struct NearbyLiveStop:Decodable,Sendable {
    let version:Int,ownerId:String,revision:Int64,generation:Int64,leaseId:String,stopped:Bool
}
struct NearbyLivePage:Decodable,Sendable {
    let version:Int,ownerId:String,revision:Int64,generation:Int64,leaseId:String,displayForMs:Int64
    let people:[AnuxeveDiscoveryPerson]
}
