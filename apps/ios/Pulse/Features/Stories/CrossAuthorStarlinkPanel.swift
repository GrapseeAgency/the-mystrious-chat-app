import SwiftUI

/// This section is not part of the legacy same-author constellation or its candidate directory.
@MainActor
struct CrossAuthorStarlinkPanel:View {
    @ObservedObject var session:PulseSession
    @ObservedObject private var appLock = PulseAppLock.shared
    let api:PulseAPIClient
    let source:CrossStarlinkRef
    let epoch:UUID
    let holdsOrigin:@MainActor ()->Bool
    let onOpen:@MainActor (CrossStarlinkPair,CrossStarlinkOpen)->Void
    @Environment(\.scenePhase) private var phase
    @State private var page:CrossStarlinkPage?
    @State private var deadline:ContinuousClock.Instant?
    @State private var cursor:String?
    @State private var reload = UUID()
    @State private var visit = UUID()
    @State private var mounted = false
    @State private var unavailableHere = false
    @State private var actionTask:Task<Void,Never>?
    @State private var actionID:UUID?
    @State private var review:Review?
    @State private var note:String?

    private struct Review:Identifiable,Equatable {
        let id:UUID, visit:UUID, peer:CrossStarlinkRow, action:CrossStarlinkAction
    }

    private var current:Bool {
        mounted && !Task.isCancelled && phase == .active && session.isForeground && session.ready &&
        !appLock.needsLock &&
        session.sessionGeneration == epoch && session.viewer?.id == api.userId && session.api.userId == api.userId &&
        session.api.baseURL == api.baseURL && session.api.authToken == api.authToken &&
        api.authToken?.isEmpty == false && holdsOrigin()
    }
    private var fresh:CrossStarlinkPage? {
        guard current,let deadline,deadline>ContinuousClock().now else { return nil }
        return page
    }

    var body:some View {
        Group {
            if let fresh, fresh.canManage || fresh.links.contains(where:{ $0.live }) {
                VStack(alignment:.leading,spacing:12) {
                    Text("Shared constellations").font(.title3.weight(.semibold)).accessibilityAddTraits(.isHeader)
                    if fresh.canManage {
                        Text("A shared link needs both authors’ approval. It never changes who can see either story.")
                            .font(.footnote).foregroundStyle(.secondary)
                    }
                    if let review {
                        reviewCard(review)
                    }
                    ForEach(fresh.links.filter(\.live)) { row in
                        noteRow(row) {
                            Button("Open") { open(row) }.disabled(actionID != nil || review != nil)
                            if fresh.canManage { action("Unlink", .revoke, row) }
                        }
                    }
                    if fresh.canManage {
                        ForEach(fresh.requests.filter(\.live)) { row in
                            noteRow(row) {
                                if row.state == .incoming { action("Review request", .accept, row) }
                                action(row.state == .incoming ? "Decline" : "Withdraw", .revoke, row)
                            }
                        }
                        ForEach(fresh.candidates.filter(\.live)) { row in
                            noteRow(row) { action("Review invitation", .offer, row) }
                        }
                        if let next = fresh.nextCursor {
                            Button("More candidates") { if self.fresh?.nextCursor == next { changePage(next) } }
                                .disabled(actionID != nil || review != nil)
                        }
                        if cursor != nil {
                            Button("First page") { changePage(nil) }.disabled(actionID != nil || review != nil)
                        }
                        if fresh.candidates.isEmpty && fresh.requests.isEmpty && fresh.links.isEmpty {
                            Text("No eligible shared stories on this page.").font(.footnote).foregroundStyle(.secondary)
                        }
                    }
                    if actionID != nil { ProgressView("Confirming…") }
                    if let note { Text(note).font(.footnote) }
                }
                .padding(14)
                .background(.thinMaterial,in:RoundedRectangle(cornerRadius:16))
            } else if current,let note {
                Text(note).font(.footnote)
            }
        }
        .onAppear { mounted = true }
        .onDisappear { mounted = false; retire() }
        .onChange(of: phase) { _, state in if state != .active { retire() } }
        .onChange(of: session.isForeground) { _, foreground in if !foreground { retire() } }
        .onChange(of: current) { _, admitted in if !admitted { retire() } }
        .onChange(of: session.sessionGeneration) { _, _ in retire() }
        .task(id: current && !unavailableHere ? reload : nil) {
            let stamp = visit
            while current,stamp == visit,!unavailableHere {
                if actionID == nil { await refresh(stamp:stamp) }
                do { try await Task.sleep(for:.seconds(5)) } catch { return }
            }
        }
        .task(id: deadline) {
            guard let checked = deadline else { return }
            do { try await ContinuousClock().sleep(until:checked,tolerance:.zero) } catch { return }
            guard !Task.isCancelled,deadline == checked else { return }
            page = nil; deadline = nil; review = nil
        }
    }

    @ViewBuilder private func noteRow<T:View>(_ row:CrossStarlinkRow,@ViewBuilder actions:()->T)->some View {
        VStack(alignment:.leading,spacing:5) {
            Text(row.authorName).font(.subheadline.weight(.semibold))
            Text(row.label).font(.footnote)
            HStack { actions() }.buttonStyle(.bordered)
        }
        .frame(maxWidth:.infinity,alignment:.leading)
    }
    private func action(_ label:String,_ action:CrossStarlinkAction,_ row:CrossStarlinkRow)->some View {
        Button(label) {
            guard actionID == nil,review == nil,isReviewed(row,action:action) else { return }
            note = nil
            review = Review(id:UUID(),visit:visit,peer:row,action:action)
        }.disabled(actionID != nil || review != nil)
    }
    private func reviewCard(_ checked:Review)->some View {
        VStack(alignment:.leading,spacing:6) {
            Text(checked.peer.authorName).font(.headline)
            Text(checked.peer.label).font(.footnote)
            switch checked.action {
            case .offer: Text("Send an invitation to link these two stories? The link stays private until the other author accepts.")
            case .accept: Text("Accept this link? People can open it only if they can already view both stories.")
            case .revoke: Text(checked.peer.state == .linked ? "Remove this link for both authors?" : "Close this request without a link?")
            }
            HStack {
                Button("Cancel") { if review == checked { review = nil } }
                Button(checked.action == .offer ? "Send invitation" : checked.action == .accept ? "Accept link" : "Confirm removal") {
                    confirm(checked)
                }.buttonStyle(.borderedProminent)
            }
        }
    }
    private func isReviewed(_ row:CrossStarlinkRow,action:CrossStarlinkAction)->Bool {
        guard let fresh,fresh.canManage,row.live,action.accepts(row) else { return false }
        return (fresh.links + fresh.requests + fresh.candidates).contains(row)
    }
    private func retire() {
        visit = UUID()
        actionID = nil; actionTask?.cancel(); actionTask = nil
        page = nil; deadline = nil; review = nil; note = nil
    }
    private func changePage(_ next:String?) {
        guard current,actionID == nil,review == nil else { return }
        page = nil; deadline = nil; note = nil; cursor = next; reload = UUID()
    }
    private func refresh(stamp:UUID) async {
        let started = ContinuousClock().now
        let requested = cursor
        do {
            let loaded = try await api.crossStarlinkPage(story:source.story,author:source.author,after:requested)
            guard current,stamp == visit,requested == cursor,actionID == nil else { return }
            let now = Date()
            let firstExpiry = (loaded.links + loaded.requests + loaded.candidates)
                .compactMap { PulseFormat.date($0.expiresAt) }.filter { $0 > now }.min()
            let cap = started.advanced(by:.milliseconds(loaded.displayForMs))
            let expires = firstExpiry.map { min(cap,ContinuousClock().now.advanced(by:.seconds($0.timeIntervalSince(now)))) } ?? cap
            guard expires > ContinuousClock().now else { return }
            page = loaded; deadline = expires
            if let review,!isReviewed(review.peer,action:review.action) { self.review = nil }
        } catch let error as PulseAPIClient.Failure where error.kind == .notFound ||
                    (error.status == 410 && requested != nil) {
            if current,stamp == visit,requested == cursor,actionID == nil {
                page = nil; deadline = nil; review = nil
                if requested == nil { unavailableHere = true }
                else { cursor = nil; reload = UUID() }
            }
        } catch {
            // A transport failure does not extend a previous snapshot or imply a new relationship.
        }
    }
    private func confirm(_ checked:Review) {
        guard review == checked,checked.visit == visit,actionID == nil,isReviewed(checked.peer,action:checked.action) else { return }
        let token = UUID(), operation = UUID(), stamp = visit
        review = nil; actionID = token
        actionTask = Task { @MainActor in
            func owns()->Bool { current && visit == stamp && actionID == token }
            defer { if owns() { actionID = nil; actionTask = nil; reload = UUID() } }
            guard owns(),isReviewed(checked.peer,action:checked.action) else { return }
            do {
                try await api.changeCrossStarlink(source:source,peer:checked.peer,action:checked.action,
                                                 operation:operation,owns:owns)
                guard owns() else { return }
                page = nil; deadline = nil
                note = checked.action == .offer ? "Invitation sent." : checked.action == .accept ? "Link accepted." : "Link or request removed."
            } catch {
                if owns() {
                    page = nil; deadline = nil
                    note = "The change wasn’t confirmed. Review the latest request before making another choice."
                }
            }
        }
    }
    private func open(_ row:CrossStarlinkRow) {
        guard actionID == nil,review == nil,row.live,fresh?.links.contains(row) == true else { return }
        let token = UUID(), stamp = visit
        let binding = CrossStarlinkPair(source:source,target:row.ref,revision:row.revision)
        actionID = token; note = nil
        actionTask = Task { @MainActor in
            func owns()->Bool { current && visit == stamp && actionID == token }
            defer { if owns() { actionID = nil; actionTask = nil } }
            let started = ContinuousClock().now
            do {
                let proof = try await api.openCrossStarlink(binding)
                guard owns(),row.live,fresh?.links.contains(row) == true,
                      started.advanced(by:.milliseconds(proof.validForMs)) > ContinuousClock().now else { return }
                onOpen(binding,proof)
            } catch let error as PulseAPIClient.Failure where error.kind == .notFound {
                if owns() { page = nil; deadline = nil; note = "This shared story is no longer available."; reload = UUID() }
            } catch {
                if owns() { note = "Couldn’t open this shared story. Try again." }
            }
        }
    }
}
