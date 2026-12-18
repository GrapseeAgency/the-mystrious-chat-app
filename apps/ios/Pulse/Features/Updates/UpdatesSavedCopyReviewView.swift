import SwiftUI

struct UpdateSavedCopyVisit: Identifiable {
    let id = UUID()
    let epoch: UUID
}

struct UpdatesSavedCopyReviewView:View {
    @ObservedObject var session:PulseSession
    let visit:UpdateSavedCopyVisit,onAbsent:(Bool)->Void
    @Environment(\.dismiss) private var dismiss
    @Environment(\.scenePhase) private var phase
    @State private var proof:UpdateDraftWindow?
    @State private var busy=true
    @State private var loading=UUID()
    @State private var problem:String?
    @State private var clearing:Task<Void,Never>?
    private var current:Bool{phase == .active && session.ownsForegroundSignIn(session.api,epoch:visit.epoch)}
    private var readTaskID: String { loading.uuidString + (current ? "-active" : "-idle") }

    private var expiryTaskID: String {
        let revision = proof.map { String($0.revision) } ?? ""
        return revision + (busy ? "busy" : "idle")
    }

    var body: some View {
        NavigationStack {
            reviewList
                .navigationTitle("Review saved copy")
                .toolbar {
                    ToolbarItem(placement: .cancellationAction) {
                        Button("Close") { dismiss() }.disabled(busy)
                    }
                }
        }
        .privacySensitive()
        .opacity(current ? 1 : 0)
        .interactiveDismissDisabled(busy)
        .task(id: readTaskID) { await readSavedCopy() }
        .task(id: expiryTaskID) { await expireReview() }
        .onDisappear { clearing?.cancel() }
    }

    private var reviewList: some View {
        List {
            if busy {
                ProgressView().accessibilityLabel("Checking the saved copy")
            }
            if let proof, let draft = proof.draft {
                savedCopySection(draft, unavailableIDs: proof.unavailableMediaIds)
                deleteSection(revision: proof.revision)
            }
            if let problem {
                retrySection(problem)
            }
        }
    }

    private struct AttachmentRow: Identifiable {
        let id: String
        let label: String
    }

    private func savedCopySection(_ draft: UpdateDraftData, unavailableIDs: [String]) -> some View {
        let attachments: [AttachmentRow] = (draft.media ?? []).enumerated().map { index, media in
            let status = unavailableIDs.contains(media.id) ? " · Unavailable" : ""
            let detail = media.description.isEmpty ? "" : ": " + media.description
            return AttachmentRow(id: media.id, label: "Attachment " + String(index + 1) + status + detail)
        }
        return Section("Saved on your account") {
            Text(draft.audience == "public" ? "Audience: Public" : "Audience: Connections").font(.caption)
            Text(draft.body.isEmpty ? "No draft text" : draft.body)
            if let language = draft.language, !language.isEmpty {
                Text("Language: " + language)
            }
            if let topics = draft.topics, !topics.isEmpty {
                Text("Topics: " + topics.joined(separator: ", "))
            }
            ForEach(attachments) { attachment in
                Text(attachment.label).font(.footnote)
            }
        }
    }

    private func deleteSection(revision: Int64) -> some View {
        Section {
            Button("Delete saved copy", role: .destructive) { clear(revision) }.disabled(!current || busy)
            Text("Deleting this saved copy will not change the open editor or a published update.")
                .font(.footnote)
                .foregroundStyle(.secondary)
        }
    }

    private func retrySection(_ problem: String) -> some View {
        Section {
            Text(problem)
            Button("Check saved copy") { loading = UUID() }.disabled(busy || !current)
        }
    }

    @MainActor
    private func readSavedCopy() async {
        let api = session.api
        proof = nil
        problem = nil
        busy = true
        guard current else { return }
        do {
            let receipt = try await api.readUpdateDraft()
            guard !Task.isCancelled, current, session.ownsForegroundSignIn(api, epoch: visit.epoch) else { return }
            busy = false
            if receipt.draft == nil { onAbsent(false) } else { proof = receipt }
        } catch {
            if !Task.isCancelled, current {
                busy = false
                problem = "The saved copy could not be checked. Your editor is unchanged."
            }
        }
    }

    @MainActor
    private func expireReview() async {
        guard !busy, let reviewed = proof else { return }
        do { try await Task.sleep(nanoseconds: 60_000_000_000) } catch { return }
        if current, !busy, proof?.revision == reviewed.revision {
            proof = nil
            problem = "This review expired. Check the saved copy again."
        }
    }

    private func clear(_ revision:Int64){
        let api=session.api;guard current,!busy,proof?.revision==revision else{return}
        busy=true;clearing=Task{@MainActor in
            do{
                let pending=try await UpdatePublicationJournal.shared.pending(owner:api.userId,gateway:api.baseURL)
                guard !Task.isCancelled,current,session.ownsForegroundSignIn(api,epoch:visit.epoch) else{return}
                if pending != nil{busy=false;proof=nil;problem="Return to the editor and check the pending send before changing a saved copy.";return}
                try await api.clearReviewedUpdateDraft(expected:revision)
                guard !Task.isCancelled,current,session.ownsForegroundSignIn(api,epoch:visit.epoch) else{return}
                busy=false;onAbsent(true)
            }catch{
                guard !Task.isCancelled,current,session.ownsForegroundSignIn(api,epoch:visit.epoch) else{return}
                busy=false;proof=nil;problem=(error as? PulseAPIClient.Failure)?.status==409 ?
                    "The saved copy changed. Check it again; your editor is unchanged." :
                    "Clearance was not confirmed. Check the saved copy before trying again."
            }
        }
    }
}
