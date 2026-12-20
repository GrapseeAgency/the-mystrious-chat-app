import Foundation

/// Composer-only memory. Each part is a separate authorized send; this is not a
/// synthetic nested discussion or a draft saved to the server. An opaque receipt
/// alone must never be used as the parent ID for subsequent text.
struct UpdateThreadPlan {
    struct Part: Identifiable, Equatable { let id=UUID(); var text="" }
    enum Step: Equatable { case next(String), finished(String?), needsRoot }
    static let limit=8
    private(set) var root:String?
    private(set) var sent=0
    var waiting:[Part]=[]
    var active:Bool {root != nil || !waiting.isEmpty}
    var current:Int {sent+1}
    var total:Int {current+waiting.count}
    var canAppend:Bool {total<Self.limit}
    var valid:Bool {waiting.allSatisfy{!$0.text.trimmingCharacters(in:.whitespacesAndNewlines).isEmpty && !$0.text.utf8.contains(0) && $0.text.unicodeScalars.count<=5000}}
    mutating func add(){if canAppend {waiting.append(Part())}}
    func queuedText(_ id:UUID)->String? {waiting.first{$0.id==id}?.text}
    @discardableResult mutating func editQueued(_ id:UUID,text:String)->Bool {
        guard let index=waiting.firstIndex(where:{$0.id==id}) else{return false}
        waiting[index].text=text;return true
    }
    mutating func removeQueued(_ id:UUID){waiting.removeAll{$0.id==id}}

    mutating func confirmed(_ publishedID:String?) -> Step {
        guard !waiting.isEmpty else{return .finished(root)}
        if root==nil {guard let publishedID,!publishedID.isEmpty else{return .needsRoot};root=publishedID}
        sent+=1
        return .next(waiting.removeFirst().text)
    }
}

/// Use the same Unicode-scalar publication limit as the editor, preserving the whole emoji.
func appendUpdateEmoji(_ text:String,_ symbol:String)->String? {
    guard !symbol.trimmingCharacters(in:.whitespacesAndNewlines).isEmpty, !symbol.utf8.contains(0),
          text.unicodeScalars.count+symbol.unicodeScalars.count<=5000 else{return nil}
    return text+symbol
}

/// A native text field can outlive the array element that produced it (IME,
/// accessibility and focus callbacks). Never retain an array-index Binding.
/// The root field is scoped too: a callback from part 1 cannot edit part 2.
struct UpdateDraftField:Hashable {
    let epoch:UUID, editor:String, part:UUID?
    private func owns(_ current:UUID,_ key:String)->Bool {epoch==current && !editor.isEmpty && editor==key}
    func text(epoch current:UUID,editor key:String,body:String,plan:UpdateThreadPlan)->String? {
        guard owns(current,key) else{return nil}
        if let part{return plan.queuedText(part)};return body
    }
    enum Edit:Equatable {case body(String), queued(UUID,String)}
    func edit(_ value:String,epoch current:UUID,editor key:String,editable:Bool,plan:UpdateThreadPlan)->Edit? {
        guard owns(current,key),editable else{return nil}
        if let part {
            guard plan.queuedText(part) != nil else{return nil}
            return .queued(part,value)
        }
        return .body(value)
    }
}

/// One per authenticated feed, shared by the native inline field and the
/// expanded editor. Only the publication ID enters the existing journal.
/// Text remains in memory unless the user explicitly chooses Save draft.
struct UpdatePostDraft {
    let owner:UUID?
    var key=UUID().uuidString
    var text=""
    private(set) var field=UUID()
    init(owner:UUID?=nil){self.owner=owner}
    mutating func handOff(){field=UUID()}
    mutating func editInline(_ value:String,epoch:UUID,key expected:String,field source:UUID,visible:Bool)->Bool {
        guard owner==epoch,key==expected,field==source,visible,!value.utf8.contains(0),value.unicodeScalars.count<=5000 else{return false}
        text=value;return true
    }
}

/// A settlement state without a server post ID is never a discussion target.
func confirmedUpdateDestination(threadRoot:String?,signedID:String?,originalPost:Bool)->String? {
    if let threadRoot,!threadRoot.isEmpty{return threadRoot}
    return originalPost ? signedID.flatMap{$0.isEmpty ? nil : $0} : nil
}

enum UpdateEditorExit:Equatable {case leave,confirmDiscard,reviewReceipt,retireInline}

/// Identity of the signed durable copy loaded or written in this expanded editor.
struct UpdateDurableDraftVisit {
    let owner:UUID,key:String,field:UUID,revision:Int64
    func matches(_ draft:UpdatePostDraft,epoch:UUID?,revision:Int64?)->Bool {
        self.revision>0 && revision==self.revision && epoch==owner && draft.owner==owner &&
            draft.key==key && draft.field==field
    }
}

func decideUpdateEditorExit(dirty:Bool,durable:UpdateDurableDraftVisit?,draft:UpdatePostDraft,
                            epoch:UUID?,revision:Int64?,journalReady:Bool,pending:Bool)->UpdateEditorExit {
    guard !dirty else{return .confirmDiscard}
    guard durable?.matches(draft,epoch:epoch,revision:revision)==true else{return .leave}
    guard journalReady,!pending else{return .reviewReceipt}
    return .retireInline
}
