import SwiftUI

private func validNativeCommunityID(_ value: String) -> Bool {
    value.range(of: #"^[a-f0-9]{32}$"#, options: .regularExpression) != nil
}

private func validNativeCommunityAccount(_ value: String) -> Bool {
    value.range(of: #"^[A-Za-z0-9_-]{1,128}$"#, options: .regularExpression) != nil
}

struct NativeCommunity: Decodable, Sendable, Identifiable, Equatable {
    let id, name, creatorId, role, state: String
    let premium: Bool
    let revision: Int64
    let legacyOnly: Bool?

    func confirms(_ owner: String) -> Bool {
        validNativeCommunityID(id) && validNativeCommunityAccount(creatorId) &&
            (1...60).contains(name.unicodeScalars.count) && revision >= 0 && revision < Int64.max &&
            ["owner", "member"].contains(role) && ["joined", "invited"].contains(state) &&
            (legacyOnly != true || !premium && state == "joined") && (role == "owner") == (creatorId == owner) && (role != "owner" || state == "joined")
    }
}

struct NativeLegacyLounge: Decodable, Sendable {
    let id, name: String
    let joined: Bool
    let reviewForMillis: Int?
    var valid: Bool {
        validNativeCommunityID(id) && (1...60).contains(name.unicodeScalars.count) &&
            (reviewForMillis.map { (1...25_000).contains($0) } ?? true)
    }
}

struct NativeCommunityIndex: Decodable, Sendable {
    let ownerId: String, communities: [NativeCommunity], nextCursor: String?
    let legacyLounge: NativeLegacyLounge?
    let canCreatePremium: Bool, premiumOwned: Int, premiumLimit: Int

    func confirms(_ owner: String, after: String) -> Bool {
        let ids = communities.map(\.id)
        return ownerId == owner && ids.count <= 50 && ids == Array(Set(ids)).sorted() &&
            ids.allSatisfy { $0 > after } && communities.allSatisfy { $0.confirms(owner) && $0.legacyOnly != true } &&
            (legacyLounge.map { after.isEmpty && $0.valid && !ids.contains($0.id) } ?? true) &&
            premiumOwned >= 0 && premiumLimit == 5 && (!canCreatePremium || premiumOwned < premiumLimit) &&
            (nextCursor == nil || (ids.count == 50 && nextCursor == ids.last))
    }
}

struct NativeCommunityReview: Decodable, Sendable, Equatable {
    let reviewVersion: Int, ownerId: String, community: NativeCommunity
    let canParticipate, canAccept, canManage: Bool
    let mentionsAvailable, reportsAvailable: Bool?
    let reviewRole: String?
    let reviewForMillis: Int?

    func confirms(_ owner: String, room: String) -> Bool {
        reviewVersion == 1 && ownerId == owner && community.id == room && community.confirms(owner) &&
            (reviewForMillis.map { (1...30_000).contains($0) } ?? true) &&
            (mentionsAvailable != true || canParticipate) && (reportsAvailable != true || canParticipate) &&
            ["","owner","reviewer"].contains(reviewRole ?? "") && ((reviewRole ?? "").isEmpty || reportsAvailable == true) &&
            (reviewRole != "owner" || canManage) && (!canParticipate || community.state == "joined") &&
            (!canAccept || (community.state == "invited" && community.role == "member")) &&
            canManage == (community.role == "owner" && community.state == "joined")
    }
}

struct NativeCommunityPerson: Decodable, Sendable, Identifiable {
    let id, name, username: String
    let role, state: String?

    var valid: Bool {
        validNativeCommunityAccount(id) && !name.isEmpty && name.count <= 150 &&
            username.range(of: #"^[A-Za-z0-9_.-]{1,80}$"#, options: .regularExpression) != nil
    }
}

struct NativeCommunityRoster: Decodable, Sendable {
    let ownerId, communityId: String
    let members: [NativeCommunityPerson]

    func confirms(_ owner: String, room: String) -> Bool {
        ownerId == owner && communityId == room && members.count <= 250 &&
            Set(members.map(\.id)).count == members.count && members.allSatisfy {
                $0.valid && ["owner", "member"].contains($0.role ?? "") && ["joined", "invited"].contains($0.state ?? "")
            }
    }
}

struct NativeCommunityInvitePage: Decodable, Sendable {
    let candidateVersion: Int
    let ownerId, communityId, query, after: String
    let candidates: [NativeCommunityPerson]
    let nextCursor: String?

    func confirms(_ owner: String, room: String, query: String, after: String) -> Bool {
        let ids = candidates.map(\.id)
        return candidateVersion == 1 && ownerId == owner && communityId == room &&
            self.query == query && self.after == after && ids.count <= 50 &&
            ids == Array(Set(ids)).sorted() && ids.allSatisfy { $0 > after && $0 != owner } &&
            candidates.allSatisfy { $0.valid && $0.role == nil && $0.state == nil } &&
            (nextCursor == nil || (ids.count == 50 && nextCursor == ids.last))
    }
}

struct NativeCommunityMessage: Decodable, Sendable, Identifiable {
    let id, senderId, name, clientId, body, createdAt: String
    var valid: Bool {
        validNativeCommunityID(id) && validNativeCommunityAccount(senderId) && !name.isEmpty && !clientId.isEmpty &&
            (1...8000).contains(body.unicodeScalars.count) && PulseFormat.date(createdAt) != nil
    }
}

struct NativeCommunityMessages: Decodable, Sendable {
    let ownerId, communityId: String
    let messages: [NativeCommunityMessage]
    let nextCursor: String?

    func confirms(_ owner: String, room: String) -> Bool {
        guard ownerId == owner, communityId == room, messages.count <= 50,
              Set(messages.map(\.id)).count == messages.count, messages.allSatisfy(\.valid) else { return false }
        guard let nextCursor else { return true }
        return messages.count == 50 && messages.last.map { $0.createdAt + "|" + $0.id } == nextCursor
    }
}

struct NativeCommunityMention: Decodable, Sendable, Identifiable {
    let id, name, body, createdAt: String
    let priority: Bool

    var valid: Bool {
        validNativeCommunityID(id) && !name.isEmpty && (1...8000).contains(body.unicodeScalars.count) &&
            PulseFormat.date(createdAt) != nil
    }
}

struct NativeCommunityMentions: Decodable, Sendable {
    let version: Int
    let ownerId, communityId, before, next: String
    let mentions: [NativeCommunityMention]
    let displayForMillis: Int64?

    func confirms(_ owner: String, room: String, cursor: String) -> Bool {
        guard version == 1, ownerId == owner, communityId == room, before == cursor, (1...25_000).contains(displayForMillis ?? 25_000),
              mentions.count <= 40, Set(mentions.map(\.id)).count == mentions.count, mentions.allSatisfy(\.valid),
              mentions.prefix(while: { $0.priority }).count == mentions.filter(\.priority).count,
              mentions.filter(\.priority).count <= 8 else { return false }
        return next.isEmpty || (next != before && mentions.count == 40 && next.utf8.count <= 1400 &&
            next.range(of: #"^[A-Za-z0-9_-]+[.][A-Za-z0-9_-]+$"#, options: .regularExpression) != nil)
    }
}

struct NativeCommunityReviewCase: Decodable, Sendable, Identifiable {
    let messageId, body, name, recommendation: String
    let revision: Int64
    let canRecommend: Bool
    let reports: Int
    let reasons: [String]
    var id: String { messageId }
    var valid: Bool {
        validNativeCommunityID(messageId) && (1...8000).contains(body.unicodeScalars.count) && !name.isEmpty &&
            (1..<Int64.max).contains(revision) && ["","recommend-keep","recommend-remove"].contains(recommendation) &&
            (!canRecommend || recommendation.isEmpty) && reports > 0 && (1...4).contains(reasons.count) &&
            Set(reasons).count == reasons.count && reasons.allSatisfy { ["spam","harassment","unsafe","other"].contains($0) }
    }
}

struct NativeCommunityReviewQueue: Decodable, Sendable {
    let version: Int
    let ownerId, communityId, role: String
    let cases: [NativeCommunityReviewCase]
    func confirms(_ owner: String, room: String) -> Bool {
        version == 1 && ownerId == owner && communityId == room && ["owner","reviewer"].contains(role) &&
            cases.count <= 25 && Set(cases.map(\.id)).count == cases.count && cases.allSatisfy(\.valid)
    }
}

struct NativeCommunityCreateReceipt: Decodable, Sendable {
    let ownerId, clientId: String
    let community: NativeCommunity
}

struct NativeCommunityActionReceipt: Decodable, Sendable {
    let actionVersion: Int, ownerId: String, communityId: String, action: String, reviewedRevision: Int64
    let peerId, nonce: String
}

struct NativeCommunitySendReceipt: Decodable, Sendable {
    let ownerId, communityId: String
    let message: NativeCommunityMessage
}

private struct CommunitySignIn {
    let api: PulseAPIClient
    let epoch: UUID
    let owner: String

    @MainActor func owns(_ session: PulseSession) -> Bool {
        !Task.isCancelled && session.ready && session.ownsForegroundSignIn(api, epoch: epoch)
    }
}

@MainActor
struct NativeCommunitiesEntry: View {
    @ObservedObject var session: PulseSession
    @State private var show = false

    var body: some View {
        Button { show = true } label: {
            Label("Communities", systemImage: "person.3")
        }
        .disabled(!session.ready || session.hasRejectedCurrentSignIn)
        .sheet(isPresented: $show) {
            NativeCommunityBrowser(session: session,
                signIn: CommunitySignIn(api: session.api, epoch: session.sessionGeneration, owner: session.api.userId))
        }
    }
}

@MainActor
private struct NativeCommunityBrowser: View {
    @ObservedObject var session: PulseSession
    let signIn: CommunitySignIn
    @Environment(\.dismiss) private var dismiss
    @Environment(\.scenePhase) private var phase
    @State private var rows: [NativeCommunity]?
    @State private var cursor: String?
    @State private var owned = 0
    @State private var quota = 5
    @State private var canCreatePremium = false
    @State private var detail: String?
    @State private var lounge: NativeLegacyLounge?
    @State private var loungeUntil: TimeInterval = 0
    @State private var loungeJoin: LoungeJoin?

    private struct LoungeJoin: Equatable {
        let room: String
        let nonce: UUID
    }

    private var currentLounge: NativeLegacyLounge? {
        guard signIn.owns(session), ProcessInfo.processInfo.systemUptime < loungeUntil else { return nil }
        return lounge
    }
    @State private var retry = 0
    @State private var creating = false
    @State private var name = ""
    @State private var premium = false
    @State private var creationID: UUID?
    @State private var notice: String?
    @State private var action: Task<Void, Never>?

    var body: some View {
        NavigationStack {
            Group {
                if let detail {
                    NativeCommunityRoom(session: session, signIn: signIn, room: detail) {
                        self.detail = nil; rows = nil; retry += 1
                    }.id(detail)
                } else {
                    List {
                        Section {
                            Text("Premium communities: \(owned) / \(quota)")
                            Button("Create community") { notice = nil; creating = true }
                                .disabled(rows == nil || action != nil)
                            Button("Refresh") { rows = nil; notice = nil; retry += 1 }
                                .disabled(action != nil)
                        }
                        if let offer = currentLounge {
                            Section {
                                Text(offer.name).font(.headline)
                                Text("Legacy members only").font(.caption).foregroundStyle(.secondary)
                                Button(offer.joined ? "Open Legacy Lounge" : "Join Legacy Lounge") { enter(offer) }
                                    .disabled(action != nil)
                            }
                        }
                        if let notice { Text(notice).font(.footnote).foregroundStyle(.secondary) }
                        if let rows {
                            if rows.isEmpty && notice == nil && currentLounge == nil { Text("No communities or invitations yet.") }
                            ForEach(rows) { row in
                                Button {
                                    if signIn.owns(session) { detail = row.id }
                                } label: {
                                    VStack(alignment: .leading) {
                                        Text(row.name)
                                        Text((row.premium ? "Premium" : "Community") + (row.state == "invited" ? " · Invitation" : ""))
                                            .font(.caption).foregroundStyle(.secondary)
                                    }
                                }
                            }
                            if let cursor {
                                Button("Load more") { more(cursor) }.disabled(action != nil)
                            }
                        } else { ProgressView("Confirming your communities…") }
                    }
                }
            }
            .navigationTitle(detail == nil ? "Communities" : "Community")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .cancellationAction) {
                    Button(detail == nil ? "Done" : "Back") {
                        if detail == nil { dismiss() }
                        else { detail = nil; rows = nil; notice = nil; retry += 1 }
                    }
                }
            }
        }
        .task(id: retry) {
            guard detail == nil, signIn.owns(session) else { return }
            do {
                let began = ProcessInfo.processInfo.systemUptime
                let page = try await signIn.api.nativeCommunityIndex(after: "")
                if signIn.owns(session), detail == nil {
                    adopt(page, append: false)
                    acceptLounge(page.legacyLounge, began: began)
                }
            } catch {
                if signIn.owns(session), detail == nil { rows = []; lounge = nil; loungeUntil = 0; notice = "Couldn’t confirm your communities." }
            }
        }
        .task(id: "\(loungeUntil):\(detail ?? "")") {
            let deadline = loungeUntil
            guard deadline > 0, detail == nil else { return }
            do { try await Task.sleep(for: .seconds(max(0, deadline - ProcessInfo.processInfo.systemUptime))) }
            catch { return }
            guard signIn.owns(session), detail == nil, loungeUntil == deadline else { return }
            lounge = nil
            let began = ProcessInfo.processInfo.systemUptime
            let fresh = try? await signIn.api.nativeCommunityIndex(after: "")
            if signIn.owns(session), detail == nil, loungeUntil == deadline {
                acceptLounge(fresh?.legacyLounge, began: began)
            }
        }
        .sheet(isPresented: $creating) {
            NavigationStack {
                Form {
                    TextField("Community name", text: $name).disabled(action != nil)
                    Toggle("Premium members only", isOn: $premium)
                        .disabled(!canCreatePremium || action != nil)
                    if !canCreatePremium { Text("A current premium membership and an open slot are required.").font(.footnote) }
                    if let notice { Text(notice).foregroundStyle(.secondary) }
                }
                .navigationTitle("Create community")
                .toolbar {
                    ToolbarItem(placement: .cancellationAction) { Button("Cancel") { creating = false }.disabled(action != nil) }
                    ToolbarItem(placement: .confirmationAction) {
                        Button("Create", action: create).disabled(action != nil || name.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty ||
                            name.unicodeScalars.count > 60 || (premium && !canCreatePremium))
                    }
                }
            }
            .interactiveDismissDisabled(action != nil)
        }
        .onChange(of: name) { _, _ in creationID = nil }
        .onChange(of: premium) { _, _ in creationID = nil }
        .onChange(of: phase) { _, next in if next != .active { dismiss() } }
        .onChange(of: session.sessionGeneration) { _, _ in dismiss() }
        .onChange(of: session.authRejectedTick) { _, _ in dismiss() }
        .onDisappear { action?.cancel() }
    }

    private func acceptLounge(_ value: NativeLegacyLounge?, began: TimeInterval) {
        let deadline = value.map { began + Double($0.reviewForMillis ?? 12_000) / 1_000 } ?? 0
        lounge = deadline > ProcessInfo.processInfo.systemUptime ? value : nil
        loungeUntil = lounge == nil ? 0 : deadline
        if lounge?.joined == true || loungeJoin?.room != lounge?.id { loungeJoin = nil }
    }

    private func enter(_ offer: NativeLegacyLounge) {
        guard let currentLounge, currentLounge.id == offer.id, signIn.owns(session), detail == nil, action == nil else { return }
        if currentLounge.joined { detail = offer.id; return }
        let join = loungeJoin.flatMap { $0.room == offer.id ? $0 : nil } ?? LoungeJoin(room: offer.id, nonce: UUID())
        loungeJoin = join
        notice = nil
        action = Task {
            defer { action = nil }
            do {
                try await signIn.api.joinNativeLegacyLounge(join.room, nonce: join.nonce)
                guard signIn.owns(session), detail == nil, loungeJoin == join else { return }
                detail = join.room; lounge = nil; loungeUntil = 0; loungeJoin = nil
            } catch {
                if signIn.owns(session), detail == nil, loungeJoin == join {
                    notice = "Lounge entry wasn’t confirmed. Refresh or retry the same join."
                }
            }
        }
    }

    private func adopt(_ page: NativeCommunityIndex, append: Bool) {
        var seen = Set<String>()
        rows = ((append ? (rows ?? []) : []) + page.communities).filter { seen.insert($0.id).inserted }
        owned = page.premiumOwned; quota = page.premiumLimit; canCreatePremium = page.canCreatePremium; cursor = page.nextCursor
    }

    private func more(_ after: String) {
        guard signIn.owns(session), action == nil else { return }
        action = Task {
            defer { action = nil }
            do {
                let result = try await signIn.api.nativeCommunityIndex(after: after)
                if signIn.owns(session), cursor == after, detail == nil { adopt(result, append: true) }
            } catch {
                if signIn.owns(session) { notice = "Couldn’t load more communities." }
            }
        }
    }

    private func create() {
        guard signIn.owns(session), action == nil else { return }
        let label = name.trimmingCharacters(in: .whitespacesAndNewlines), paid = premium
        guard (1...60).contains(label.unicodeScalars.count), !paid || canCreatePremium else { return }
        let operation = creationID ?? UUID()
        creationID = operation
        action = Task {
            defer { action = nil }
            do {
                let row = try await signIn.api.nativeCreateCommunity(name: label, premium: paid, operation: operation)
                guard signIn.owns(session), creationID == operation else { return }
                creating = false; detail = row.id; name = ""; premium = false; creationID = nil; notice = nil
            } catch {
                if signIn.owns(session), creationID == operation {
                    notice = "Creation wasn’t confirmed. Retry the same request or refresh your list."
                }
            }
        }
    }
}

@MainActor
private struct NativeCommunityRoom: View {
    @ObservedObject var session: PulseSession
    let signIn: CommunitySignIn
    let room: String
    let returnToList: () -> Void
    @State private var review: NativeCommunityReview?
    @State private var reviewUntil: TimeInterval = 0
    @State private var messages: [NativeCommunityMessage] = []
    @State private var latestIDs = Set<String>()
    @State private var latestCursor: String?
    @State private var older: String?
    @State private var olderUntil: TimeInterval = 0
    @State private var historyLoaded = false
    @State private var roster: [NativeCommunityPerson]?
    @State private var candidatePage: NativeCommunityInvitePage?
    @State private var candidateRows: [NativeCommunityPerson] = []
    @State private var search = ""
    @State private var submitted = ""
    @State private var searchRevision = 0
    @State private var draft = ""
    @State private var sendID: UUID?
    @State private var retry = 0
    @State private var action: Task<Void, Never>?
    @State private var notice: String?
    @State private var pane = "Chat"
    @State private var mentionPage: NativeCommunityMentions?
    @State private var mentionsBefore = ""
    @State private var mentionsUntil: TimeInterval = 0
    @State private var mentionsFailed = false
    @State private var reviewQueue: NativeCommunityReviewQueue?
    @State private var reviewQueueUntil: TimeInterval = 0
    @State private var reportTarget: ReportTarget?
    @State private var caseDecision: CaseDecision?

    private struct ReportTarget: Identifiable { let id: String }
    private struct CaseDecision: Identifiable {
        let id: String
        let revision: Int64
        let action: String
    }

    private var currentQueue: NativeCommunityReviewQueue? {
        guard current, pane == "Reports", let reviewQueue, reviewQueue.role == review?.reviewRole,
              ProcessInfo.processInfo.systemUptime < reviewQueueUntil else { return nil }
        return reviewQueue
    }
    @State private var decision: Decision?

    private struct Decision: Identifiable {
        let id = UUID()
        let action, title, peer: String
        let revision: Int64
    }

    private var current: Bool {
        signIn.owns(session) && review?.community.id == room && ProcessInfo.processInfo.systemUptime < reviewUntil
    }

    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            if let signed = review, current {
                Text(signed.community.name).font(.title3.weight(.semibold)).padding(.horizontal, 16)
                if signed.community.legacyOnly == true {
                    Text("Legacy members only").font(.caption).foregroundStyle(.secondary).padding(.horizontal, 16)
                }
                if signed.canParticipate {
                    Picker("Community section", selection: $pane) {
                        Text("Chat").tag("Chat")
                        if signed.mentionsAvailable == true { Text("Mentions").tag("Mentions") }
                        Text("Members").tag("Members")
                        if signed.canManage, signed.community.legacyOnly != true { Text("Invite").tag("Invite") }
                    }.pickerStyle(.segmented).padding(.horizontal, 16)
                    if let role = signed.reviewRole, !role.isEmpty {
                        Button(pane == "Reports" ? "Return to chat" : "Review reports") {
                            pane = pane == "Reports" ? "Chat" : "Reports"
                        }.padding(.horizontal, 16)
                    }
                    if pane == "Reports", let role = signed.reviewRole, !role.isEmpty { reviewList(role) }
                    else if pane == "Mentions", signed.mentionsAvailable == true { mentionList }
                    else if pane == "Members" { rosterView(signed) }
                    else if pane == "Invite" && signed.canManage && signed.community.legacyOnly != true { invitationView(signed) }
                    else { conversationView }
                } else {
                    invitationStatus(signed)
                    Spacer(minLength: 12)
                }
                controlBar(signed)
            } else {
                Text(notice ?? "Confirming community access…").padding(.horizontal, 16)
                Button("Refresh community") { notice = nil; retry += 1 }.padding(.horizontal, 16)
                Spacer()
            }
        }
        .task(id: retry) { await refreshRoom() }
        .task(id: "\(pane):\(retry):\(review?.community.revision ?? -1)") { await refreshRoster() }
        .task(id: "\(pane):\(retry):\(review?.reviewRole ?? "")") { await refreshReviewQueue() }
        .task(id: reviewQueueUntil) {
            let deadline = reviewQueueUntil
            guard deadline > 0 else { return }
            do { try await Task.sleep(for: .seconds(max(0, deadline - ProcessInfo.processInfo.systemUptime))) }
            catch { return }
            if !Task.isCancelled, deadline == reviewQueueUntil { reviewQueue = nil; caseDecision = nil }
        }
        .task(id: "\(pane):\(mentionsBefore):\(retry):\(review?.community.revision ?? -1):\(review?.mentionsAvailable == true)") {
            await refreshMentions()
        }
        .task(id: mentionsUntil) {
            let limit = mentionsUntil
            guard limit > 0 else { return }
            do { try await Task.sleep(for: .seconds(max(0, limit - ProcessInfo.processInfo.systemUptime))) }
            catch { return }
            if !Task.isCancelled, mentionsUntil == limit {
                mentionPage = nil; mentionsFailed = true
            }
        }
        .task(id: "\(pane):\(submitted):\(searchRevision):\(retry)") {
            if pane == "Invite" { await refreshCandidates() }
        }
        .task(id: reviewUntil) {
            let limit = reviewUntil
            guard limit > 0 else { return }
            do { try await Task.sleep(for: .seconds(max(0, limit - ProcessInfo.processInfo.systemUptime))) }
            catch { return }
            if !Task.isCancelled, limit == reviewUntil {
                clearPresentation()
                notice = "Refresh to confirm that you can still open this community."
            }
        }
        .task(id: olderUntil) {
            let limit = olderUntil
            guard limit > 0 else { return }
            do { try await Task.sleep(for: .seconds(max(0, limit - ProcessInfo.processInfo.systemUptime))) }
            catch { return }
            if !Task.isCancelled, limit == olderUntil {
                messages = messages.filter { latestIDs.contains($0.id) }
                older = latestCursor
            }
        }
        .confirmationDialog(decision?.title ?? "Community action", isPresented: Binding(
            get: { decision != nil }, set: { if !$0 { decision = nil } }), titleVisibility: .visible) {
                if let decision {
                    Button("Confirm", role: decision.action == "close" ? .destructive : nil) { perform(decision) }
                }
                Button("Cancel", role: .cancel) { decision = nil }
            } message: {
                if decision?.action == "close" {
                    Text("Members will lose access to this community.")
                } else if decision?.action == "remove", review?.community.legacyOnly == true {
                    Text("This member will lose access and cannot rejoin unless the team restores access.")
                } else {
                    Text("This applies to the community you are viewing.")
                }
            }
        .onDisappear { action?.cancel(); clearPresentation() }
    }

    private var conversationView: some View {
        VStack(spacing: 6) {
            List {
                if let older { Button("Earlier messages") { loadEarlier(older) }.disabled(action != nil) }
                if !historyLoaded { Text("Waiting for confirmed messages.").font(.footnote).foregroundStyle(.secondary) }
                if historyLoaded && messages.isEmpty { Text("No messages yet.").foregroundStyle(.secondary) }
                ForEach(messages.reversed()) { message in
                    VStack(alignment: .leading, spacing: 4) {
                        Text(message.name).font(.caption.weight(.semibold))
                        Text(message.body).textSelection(.enabled)
                        if review?.reportsAvailable==true, message.senderId != signIn.owner {
                            Button("Report message") { if current { reportTarget = ReportTarget(id: message.id) } }
                                .buttonStyle(.borderless).disabled(action != nil)
                        }
                    }
                    .accessibilityElement(children: .combine)
                }
            }
            if review?.mentionsAvailable == true {
                Text("Use @username to mention a member.").font(.caption).foregroundStyle(.secondary)
                    .frame(maxWidth: .infinity, alignment: .leading).padding(.horizontal, 16)
            }
            HStack {
                TextField("Write a message", text: $draft, axis: .vertical)
                    .disabled(action != nil || sendID != nil).lineLimit(1...4)
                Button(sendID == nil ? "Send" : "Retry same send", action: send)
                    .disabled(action != nil || draft.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty ||
                              draft.unicodeScalars.count > 8000)
            }
            .padding(.horizontal, 16)
        }
        .confirmationDialog("Report this message?", isPresented: Binding(get: { reportTarget != nil },
            set: { if !$0 { reportTarget = nil } }), titleVisibility: .visible, presenting: reportTarget) { target in
            ForEach(["spam","harassment","unsafe","other"],id:\.self) { reason in
                Button("Report: " + communityReportLabel(reason)) { sendReport(target, reason: reason) }
            }
            Button("Cancel", role: .cancel) { reportTarget = nil }
        } message: { _ in
            Text("Community reviewers won’t see your identity.")
        }
    }

    private func reviewList(_ role: String) -> some View {
        List {
            Text(role=="owner" ? "Review reports and decide what stays in this community." :
                    "You can recommend a decision. Only the community owner can remove a message.")
                .font(.caption).foregroundStyle(.secondary)
            if let queue = currentQueue {
                if queue.cases.isEmpty { Text("No open reports.").foregroundStyle(.secondary) }
                ForEach(queue.cases) { item in
                    VStack(alignment: .leading, spacing: 5) {
                        Text(item.name).font(.subheadline.weight(.semibold))
                        Text(item.body).textSelection(.enabled)
                        Text(item.reasons.map(communityReportLabel).joined(separator: ", ")).font(.caption).foregroundStyle(.secondary)
                        if !item.recommendation.isEmpty {
                            Text(item.recommendation=="recommend-remove" ? "Reviewer recommends removing" : "Reviewer recommends keeping").font(.caption)
                        }
                        if role=="owner" || item.canRecommend {
                            HStack {
                                Button(role=="owner" ? "Keep" : "Recommend keep") {
                                    caseDecision = CaseDecision(id: item.id, revision: item.revision, action: role=="owner" ? "keep" : "recommend-keep")
                                }
                                Button(role=="owner" ? "Remove" : "Recommend removal") {
                                    caseDecision = CaseDecision(id: item.id, revision: item.revision, action: role=="owner" ? "remove" : "recommend-remove")
                                }
                            }.buttonStyle(.borderless).disabled(action != nil)
                        }
                    }
                }
            } else {
                Button("Refresh reports") { retry += 1 }.disabled(action != nil)
            }
        }
        .confirmationDialog("Confirm review decision", isPresented: Binding(get: { caseDecision != nil },
            set: { if !$0 { caseDecision = nil } }), titleVisibility: .visible, presenting: caseDecision) { decision in
            Button("Confirm", role: decision.action=="remove" ? .destructive : nil) { decideReport(decision) }
            Button("Cancel", role: .cancel) { caseDecision = nil }
        } message: { decision in
            Text(decision.action=="remove" ? "Remove this message from community chat and mentions?" :
                decision.action=="keep" ? "Close the current report and keep the message?" :
                "Send this recommendation to the owner? The message stays until the owner decides.")
        }
    }

    private var mentionList: some View {
        let page = mentionPage.flatMap { candidate in
            candidate.before == mentionsBefore && current &&
            ProcessInfo.processInfo.systemUptime < mentionsUntil ? candidate : nil
        }
        return List {
            Text("Mentions of you from the last 30 days. Some mentions from Elite and Legacy members appear first on each page.")
                .font(.caption).foregroundStyle(.secondary)
            if !mentionsBefore.isEmpty { Button("Recent mentions") { mentionsBefore = "" } }
            if mentionsFailed { Button("Reload mentions") { retry += 1 } }
            else if page == nil { Text("Confirming mentions…").foregroundStyle(.secondary) }
            else if page?.mentions.isEmpty == true { Text("No mentions on this page.").foregroundStyle(.secondary) }
            ForEach(page?.mentions ?? []) { mention in
                VStack(alignment: .leading, spacing: 4) {
                    Text(mention.name).font(.caption.weight(.semibold))
                    if mention.priority { Text("Priority mention").font(.caption2.weight(.medium)) }
                    Text(mention.body).textSelection(.enabled)
                }
                .accessibilityElement(children: .combine)
            }
            if let next = page?.next, !next.isEmpty { Button("Earlier mentions") { mentionsBefore = next } }
        }
    }

    private func rosterView(_ signed: NativeCommunityReview) -> some View {
        List {
            if let roster {
                ForEach(roster) { person in
                    HStack {
                        VStack(alignment: .leading) {
                            Text(person.name)
                            Text("@" + person.username + " · " + (person.state ?? "")).font(.caption).foregroundStyle(.secondary)
                            if signed.mentionsAvailable == true, person.id != signIn.owner, person.state == "joined",
                               person.username.range(of: #"^[A-Za-z0-9_]{3,20}$"#, options: .regularExpression) != nil {
                                Button("Mention @" + person.username) {
                                    guard current, sendID == nil, action == nil else { return }
                                    let prefix = draft.trimmingCharacters(in: .whitespacesAndNewlines)
                                    let next = (prefix.isEmpty ? "" : prefix + " ") + "@" + person.username + " "
                                    guard next.unicodeScalars.count <= 8000 else { return }
                                    draft = next; pane = "Chat"
                                }.buttonStyle(.borderless).disabled(action != nil || sendID != nil)
                            }
                        }
                        Spacer()
                        if signed.canManage, person.role == "member" {
                            Button("Remove") {
                                choose("remove", "Remove " + person.name, peer: person.id)
                            }.buttonStyle(.borderless).disabled(action != nil)
                        }
                    }
                }
            } else { Button("Load members") { retry += 1 } }
        }
    }

    private func invitationView(_ signed: NativeCommunityReview) -> some View {
        VStack {
            HStack {
                TextField("Find accepted contacts", text: $search).lineLimit(1)
                    .onChange(of: search) { _, _ in candidatePage = nil; candidateRows = [] }
                Button("Search") {
                    submitted = search.trimmingCharacters(in: .whitespacesAndNewlines)
                    searchRevision += 1
                }.disabled(search.unicodeScalars.count > 64)
            }.padding(.horizontal, 16)
            List {
                ForEach(candidateRows) { person in
                    Button {
                        choose("invite", "Invite " + person.name, peer: person.id)
                    } label: {
                        VStack(alignment: .leading) {
                            Text(person.name)
                            Text("@" + person.username).font(.caption).foregroundStyle(.secondary)
                        }
                    }.disabled(action != nil)
                }
                if candidatePage != nil, candidateRows.isEmpty { Text("No eligible contacts found.") }
                if let page = candidatePage, let after = page.nextCursor {
                    Button("More contacts") { loadCandidates(after, for: page.query) }.disabled(action != nil)
                }
            }
        }
    }

    private func invitationStatus(_ signed: NativeCommunityReview) -> some View {
        VStack(alignment: .leading, spacing: 12) {
            Text(signed.community.state == "invited" ? "You’ve been invited." : "A current premium membership is required.")
            HStack {
                if signed.canAccept { Button("Accept") { choose("accept", "Accept invitation") } }
                if signed.community.state == "invited" { Button("Decline") { choose("decline", "Decline invitation") } }
            }
        }.padding(.horizontal, 16)
    }

    private func controlBar(_ signed: NativeCommunityReview) -> some View {
        VStack(alignment: .leading, spacing: 6) {
            if let notice { Text(notice).font(.footnote).foregroundStyle(.secondary) }
            HStack {
                Button("Refresh") { notice = nil; retry += 1 }
                Spacer()
                if signed.community.state == "joined" {
                    if signed.canManage {
                        if signed.community.legacyOnly != true { Button("Close community") { choose("close", "Close community") } }
                    } else { Button("Leave") { choose("leave", "Leave community") } }
                }
            }.disabled(action != nil)
        }.padding(.horizontal, 16)
    }

    private func clearPresentation() {
        review = nil; messages = []; latestIDs = []; latestCursor = nil; older = nil; olderUntil = 0
        historyLoaded = false; roster = nil; candidatePage = nil; candidateRows = []; decision = nil
        mentionPage = nil; mentionsUntil = 0; mentionsFailed = false
        reviewQueue = nil; reviewQueueUntil = 0; reportTarget = nil; caseDecision = nil
    }

    private func refreshRoom() async {
        while signIn.owns(session) {
            let began = ProcessInfo.processInfo.systemUptime
            do {
                let value = try await signIn.api.nativeReviewCommunity(room)
                guard signIn.owns(session) else { return }
                if let review, review.community.revision != value.community.revision {
                    decision = nil; roster = nil; candidatePage = nil; candidateRows = []; searchRevision += 1
                }
                let fallback = (value.community.premium || value.community.legacyOnly == true) && value.canParticipate ? 12_000 : 30_000
                reviewUntil = began + Double(value.reviewForMillis ?? fallback) / 1_000
                guard ProcessInfo.processInfo.systemUptime < reviewUntil else {
                    clearPresentation()
                    notice = "Refreshing community access…"
                    try await Task.sleep(for: .seconds(1))
                    continue
                }
                review = value
                if (value.reviewRole ?? "").isEmpty {
                    reviewQueue = nil; reviewQueueUntil = 0; caseDecision = nil
                    if pane == "Reports" { pane = "Chat" }
                }
                if value.reportsAvailable != true { reportTarget = nil }
                if value.mentionsAvailable != true {
                    mentionPage = nil; mentionsUntil = 0; mentionsBefore = ""
                    if pane == "Mentions" { pane = "Chat" }
                }
                if !value.canParticipate {
                    messages = []; latestIDs = []; latestCursor = nil; older = nil; olderUntil = 0
                    historyLoaded = false; roster = nil; candidatePage = nil; candidateRows = []
                } else {
                    let page = try? await signIn.api.nativeCommunityMessages(room, before: "")
                    guard signIn.owns(session) else { return }
                    guard current, review == value else {
                        try await Task.sleep(for: .seconds(1))
                        continue
                    }
                    if let page {
                        let previous = latestIDs
                        latestIDs = Set(page.messages.map(\.id))
                        latestCursor = page.nextCursor
                        let keepEarlier = ProcessInfo.processInfo.systemUptime < olderUntil &&
                            !previous.isDisjoint(with: latestIDs)
                        merge(page.messages + (keepEarlier ? messages.filter { !previous.contains($0.id) } : []))
                        if !keepEarlier { older = page.nextCursor; olderUntil = 0 }
                        historyLoaded = true
                        if let key = sendID?.uuidString.lowercased(),
                           page.messages.contains(where: { $0.senderId == signIn.owner && $0.clientId == key }) {
                            sendID = nil; draft = ""
                        }
                    } else {
                        messages = []; latestIDs = []; latestCursor = nil; older = nil
                        olderUntil = 0; historyLoaded = false
                    }
                }
                let remaining = reviewUntil - ProcessInfo.processInfo.systemUptime
                try await Task.sleep(for: .seconds(min(12, max(1, remaining))))
            } catch is CancellationError {
                return
            } catch {
                if signIn.owns(session) { clearPresentation(); notice = "This community could not be confirmed." }
                return
            }
        }
    }

    private func refreshReviewQueue() async {
        reviewQueue = nil; reviewQueueUntil = 0
        while current, pane=="Reports", let role=review?.reviewRole, !role.isEmpty {
            let began = ProcessInfo.processInfo.systemUptime
            let next = try? await signIn.api.nativeCommunityReviewQueue(room)
            guard current, pane=="Reports", review?.reviewRole==role else { return }
            reviewQueue = next?.role==role ? next : nil
            reviewQueueUntil = reviewQueue == nil ? 0 : began + 25
            do { try await Task.sleep(for: .seconds(12)) } catch { return }
        }
    }

    private func sendReport(_ target: ReportTarget, reason: String) {
        reportTarget = nil
        guard current, review?.reportsAvailable == true, pane == "Chat", action == nil,
              messages.contains(where: { $0.id==target.id && $0.senderId != signIn.owner }) else { return }
        action = Task {
            defer { action = nil }
            do {
                try await signIn.api.reportNativeCommunityMessage(room, message: target.id, reason: reason)
                if current { notice = "Report sent." }
            } catch {
                if current { notice = "Report not confirmed. Refresh before trying again." }
            }
        }
    }

    private func decideReport(_ choice: CaseDecision) {
        caseDecision = nil
        guard action==nil, let queue=currentQueue,
              queue.cases.contains(where: { $0.id==choice.id && $0.revision==choice.revision }) else { return }
        action = Task {
            defer { action = nil }
            do {
                try await signIn.api.decideNativeCommunityReport(room, message: choice.id, action: choice.action, revision: choice.revision)
                guard current else { return }
                if choice.action=="remove" {
                    messages.removeAll { $0.id==choice.id }
                    mentionPage = nil
                }
                notice = "Review saved."
            } catch {
                if current { notice = "Decision not confirmed. Review the current report again." }
            }
            if current { reviewQueue = nil; retry += 1 }
        }
    }

    private func refreshMentions() async {
        mentionPage = nil; mentionsUntil = 0; mentionsFailed = false
        let cursor = mentionsBefore
        while current, pane == "Mentions", mentionsBefore == cursor, review?.mentionsAvailable == true {
            let started = ProcessInfo.processInfo.systemUptime
            let value = try? await signIn.api.nativeCommunityMentions(room, before: cursor)
            guard !Task.isCancelled, current, pane == "Mentions", mentionsBefore == cursor,
                  review?.mentionsAvailable == true else { return }
            mentionPage = value
            mentionsUntil = value.map { started + Double($0.displayForMillis ?? 25_000) / 1000 } ?? 0
            mentionsFailed = value == nil
            if value == nil { return }
            do { try await Task.sleep(for: .seconds(12)) } catch { return }
        }
    }

    private func refreshRoster() async {
        while current && pane == "Members" && review?.canParticipate == true {
            let page = try? await signIn.api.nativeCommunityRoster(room)
            guard current, pane == "Members" else { return }
            roster = page?.members
            do { try await Task.sleep(for: .seconds(12)) } catch { return }
        }
    }

    private func refreshCandidates() async {
        guard current, review?.canManage == true, review?.canParticipate == true else { return }
        let query = submitted
        let page = try? await signIn.api.nativeCommunityCandidates(room, query: query, after: "")
        guard current, pane == "Invite", submitted == query,
              search.trimmingCharacters(in: .whitespacesAndNewlines) == query else { return }
        candidatePage = page; candidateRows = page?.candidates ?? []
        if page == nil { notice = "Invite search couldn’t be confirmed." }
    }

    private func loadCandidates(_ after: String, for query: String) {
        run {
            let page = try await signIn.api.nativeCommunityCandidates(room, query: query, after: after)
            guard current, pane == "Invite", candidatePage?.nextCursor == after,
                  search.trimmingCharacters(in: .whitespacesAndNewlines) == query else { return }
            var found = Set<String>()
            candidateRows = (candidateRows + page.candidates).filter { found.insert($0.id).inserted }
            candidatePage = page
        }
    }

    private func merge(_ rows: [NativeCommunityMessage]) {
        var seen = Set<String>()
        messages = Array(rows.filter { seen.insert($0.id).inserted }.prefix(500))
    }

    private func loadEarlier(_ cursor: String) {
        run {
            let page = try await signIn.api.nativeCommunityMessages(room, before: cursor)
            guard current, older == cursor, review?.canParticipate == true else { return }
            merge(messages + page.messages)
            older = messages.count < 500 ? page.nextCursor : nil
            olderUntil = ProcessInfo.processInfo.systemUptime + 30
        }
    }

    private func send() {
        let value = draft.trimmingCharacters(in: .whitespacesAndNewlines)
        guard current, review?.canParticipate == true, action == nil,
              (1...8000).contains(value.unicodeScalars.count) else { return }
        let operation = sendID ?? UUID()
        sendID = operation
        run(failure: "Send not confirmed. Retry this same message or refresh.") {
            let message = try await signIn.api.nativeCommunitySend(room, body: value, operation: operation)
            guard current, review?.canParticipate == true, sendID == operation else { return }
            merge([message] + messages)
            draft = ""; sendID = nil
        }
    }

    private func choose(_ action: String, _ title: String, peer: String = "") {
        guard current, let review else { return }
        decision = Decision(action: action, title: title, peer: peer, revision: review.community.revision)
    }

    private func perform(_ value: Decision) {
        decision = nil
        guard current, review?.community.revision == value.revision else { return }
        run(failure: "Change not confirmed. Refresh the community before trying again.") {
            try await signIn.api.nativeCommunityAction(room, action: value.action, revision: value.revision, peer: value.peer, operation: value.id)
            guard signIn.owns(session) else { return }
            if ["leave", "decline", "close"].contains(value.action) { returnToList() }
            else { notice = "Community updated."; retry += 1; searchRevision += 1 }
        }
    }

    private func run(failure: String = "Community data could not be confirmed.", _ work: @escaping @MainActor () async throws -> Void) {
        guard current, action == nil else { return }
        notice = nil
        action = Task {
            defer { action = nil }
            do { try await work() }
            catch is CancellationError {}
            catch { if current { notice = failure } }
        }
    }
}

private func communityReportLabel(_ reason: String) -> String {
    switch reason {
    case "spam": "Spam"
    case "harassment": "Harassment"
    case "unsafe": "Unsafe content"
    default: "Other"
    }
}
