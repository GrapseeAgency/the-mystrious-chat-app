import SwiftUI

private struct ReplyLibraryBinding: Equatable {
    let target: UpdateSavedReplyTarget
    let epoch: UUID
}

private struct ReplyRemovalReview {
    let id = UUID()
    let binding: ReplyLibraryBinding
}

private enum ReplyLibraryIntent {
    case save, remove
    var enabled: Bool { self == .save }
    var success: String { self == .save ? "Reply saved privately." : "Reply removed from Saved." }
}

struct ReplyLibraryControl: View {
    @ObservedObject var session: PulseSession
    let target: UpdateSavedReplyTarget, epoch: UUID, saved: Bool, onSettled: (String) -> Void
    @Environment(\.scenePhase) private var phase
    @State private var ask = false
    @State private var removal: ReplyRemovalReview?
    @State private var mutation: UUID?
    @State private var job: Task<Void, Never>?
    private var current: Bool { phase == .active && session.ownsForegroundSignIn(session.api, epoch: epoch) }
    private var bound: ReplyLibraryBinding { ReplyLibraryBinding(target: target, epoch: epoch) }
    private var busy: Bool { mutation != nil }

    var body: some View {
        Button {
            begin()
        } label: {
            Label(busy ? "Checking…" : (saved ? "Remove saved reply" : "Save reply privately"),
                  systemImage: saved ? "bookmark.fill" : "bookmark")
                .frame(maxWidth: .infinity, minHeight: 44, alignment: .leading)
                .contentShape(Rectangle())
        }
        .buttonStyle(.borderless)
        .disabled(!current || !target.valid || busy)
        .confirmationDialog("Remove this saved reply?", isPresented: $ask, titleVisibility: .visible, presenting: removal) { review in
            Button("Remove from Saved", role: .destructive) { confirm(review) }
            Button("Keep saved", role: .cancel) { retireReview() }
        } message: { _ in
            Text("This only removes your private bookmark, not the reply.")
        }
        .onChange(of: bound) { _, _ in retire() }
        .onChange(of: saved) { _, value in if !value { retireReview() } }
        .onChange(of: current) { _, owns in if !owns { retire() } }
        .onDisappear { retire() }
    }

    private func retireReview() {
        ask = false
        removal = nil
    }

    private func retire() {
        retireReview()
        job?.cancel()
        job = nil
        mutation = nil
    }

    private func begin() {
        guard current, target.valid, !busy else { return }
        if saved {
            removal = ReplyRemovalReview(binding: bound)
            ask = true
        } else {
            submit(.save, binding: bound)
        }
    }

    private func confirm(_ review: ReplyRemovalReview) {
        guard removal?.id == review.id else { return }
        retireReview()
        // A dialog for removing one item cannot save another item, or rewrite
        // an item that a fresh signed reading already shows as removed.
        guard saved, bound == review.binding else { return }
        submit(.remove, binding: review.binding)
    }

    private func submit(_ intent: ReplyLibraryIntent, binding: ReplyLibraryBinding) {
        guard !busy, current, binding == bound, binding.target.valid,
              saved != intent.enabled else { return }
        let api = session.api, ticket = UUID()
        mutation = ticket
        job = Task { @MainActor in
            defer {
                if mutation == ticket { mutation = nil; job = nil }
            }
            do {
                guard !Task.isCancelled, current, binding == bound, mutation == ticket,
                      session.ownsForegroundSignIn(api, epoch: binding.epoch) else { return }
                try await api.setSavedDiscussionReply(binding.target, enabled: intent.enabled)
                guard !Task.isCancelled, current, binding == bound, mutation == ticket,
                      session.ownsForegroundSignIn(api, epoch: binding.epoch) else { return }
                onSettled(intent.success)
            } catch {
                guard !Task.isCancelled, current, binding == bound, mutation == ticket,
                      session.ownsForegroundSignIn(api, epoch: binding.epoch) else { return }
                onSettled((error as? PulseAPIClient.Failure)?.status == 404
                    ? "This reply is no longer available in this discussion."
                    : "The save change was not confirmed. Rechecking the discussion.")
            }
        }
    }
}

private struct ViewedReply{let parent:UpdateThreadHeader,reply:UpdateNote}

struct UpdatesFocusedReplyView:View{
    @ObservedObject var session:PulseSession
    let target:UpdateSavedReplyTarget,epoch:UUID,close:()->Void,all:()->Void
    var followed:UpdateFollowedReplyTarget?=nil
    private var isSaved:Bool{followed==nil}
    private var back:String{isSaved || followed?.surface=="saved" ? "Back to Saved":"Back to feed"}
    @Environment(\.scenePhase) private var phase
    @State private var proof:ViewedReply?
    @State private var message:String?
    @State private var revision=UUID()
    @State private var busy=true
    private var current:Bool{phase == .active && session.ownsForegroundSignIn(session.api,epoch:epoch)}
    private var key:String{[target.root,target.reply,followed?.carrier ?? "",followed?.author ?? "",followed?.surface ?? "saved-reply",followed?.snapshot ?? "",epoch.uuidString,revision.uuidString,current ? "yes":"no"].joined(separator:":")}
    var body:some View{
        NavigationStack{List{
            if busy{ProgressView().accessibilityLabel("Checking conversation")}
            if let message{Text(message)}
            if let c=proof,current,c.parent.id==target.root,c.reply.id==target.reply{
                Section{Text(c.parent.author.name).fontWeight(.semibold)
                    if !c.parent.body.isEmpty{Text(c.parent.body+(c.parent.hasMore ? "…" : "")).font(.subheadline)}}header:{Text("In reply to")}
                Section{Text(c.reply.author.name).fontWeight(.semibold)
                    if !c.reply.body.isEmpty{Text(c.reply.body)}
                    if !c.reply.media.isEmpty{UpdateImages(session:session,items:c.reply.media)}}header:{Text(isSaved ? "Saved reply":"From someone you follow")}
                Button("All replies",action:all)
            }
        }.navigationTitle(isSaved ? "Saved conversation":"Followed reply").toolbar{
            ToolbarItem(placement:.cancellationAction){Button(back,action:close)}
            ToolbarItem(placement:.confirmationAction){Button("Refresh"){proof=nil;revision=UUID()}.disabled(!current || busy)}
        }}.privacySensitive().opacity(current ? 1:0)
        .task(id:key){
            let stamp=key,api=session.api;proof=nil;message=nil;busy=true
            guard current else{return}
            do{
                let fresh:ViewedReply
                if let followed{let v=try await api.readFollowedReplyContext(followed);fresh=ViewedReply(parent:v.parent,reply:v.reply)}
                else{let v=try await api.readSavedReplyContext(target);fresh=ViewedReply(parent:v.parent,reply:v.reply)}
                guard !Task.isCancelled,current,key==stamp,session.ownsForegroundSignIn(api,epoch:epoch) else{return}
                proof=fresh;busy=false;try await Task.sleep(nanoseconds:60_000_000_000)
                guard !Task.isCancelled,current,key==stamp else{return}
                proof=nil;message="This view expired. Check its current access."
            }catch{
                guard !Task.isCancelled,current,key==stamp else{return}
                busy=false;proof=nil;message=(error as? PulseAPIClient.Failure)?.status==404 ? (isSaved ? "This reply is no longer saved or its conversation is unavailable.":"This followed reply is no longer available.") :
                    "Could not confirm this conversation. No previous copy is shown."
            }
        }
    }
}
