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
