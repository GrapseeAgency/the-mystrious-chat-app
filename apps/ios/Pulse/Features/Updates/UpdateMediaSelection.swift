import Foundation

struct UpdateMediaPickReview {
    enum Decision: Equatable {case ignore, overflow, accept}
    let epoch:UUID, draft:String, slots:Int
    enum Stage:Equatable {case wait, discard, ready}
    func stage(epoch current:UUID,editor:String,foreground:Bool,journalReady:Bool,pending:Bool,
               editable:Bool,available:Int,remaining:Int)->Stage {
        guard foreground else{return .wait}
        guard epoch==current,!draft.isEmpty,draft==editor else{return .discard}
        guard journalReady else{return .wait}
        guard !pending,editable,decide(epoch:current,editor:editor,available:available,count:remaining,editable:true) == .accept else{return .discard}
        return .ready
    }
    func decide(epoch current:UUID,editor:String,available:Int,count:Int,editable:Bool)->Decision {
        guard epoch==current,!draft.isEmpty,draft==editor,editable,(1...8).contains(slots),
              (0...8).contains(available),count>0 else{return .ignore}
        return count>min(available,slots) ? .overflow : .accept
    }
}

@MainActor
func stageReviewedUpdateMedia<Media, Receipt>(
    cleared:@MainActor () async -> Bool, read:@MainActor () async throws -> Media,
    upload:@MainActor (Media) async throws -> Receipt, attach:@MainActor (Receipt)->Void
) async throws {
    guard await cleared() else{return}
    let media=try await read()
    guard await cleared() else{return}
    let receipt=try await upload(media)
    if await cleared(){attach(receipt)}
}
