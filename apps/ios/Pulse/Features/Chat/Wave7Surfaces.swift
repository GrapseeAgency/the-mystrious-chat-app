import SwiftUI

// Wave 7 - collaboration & hub room surfaces (F-RO-02…09):
// red packet card + create/detail sheets, tic-tac-toe card,
// tournament card, kanban board, whiteboard canvas, events,
// reminders and the leaderboard. Poll transports mirror the web
// exactly: kanban 1.5 s while open, game card 1.5 s while active,
// whiteboard 900 ms since-delta, red packet bubble 20 s.
// Server error copy surfaces verbatim through Wave7RoomActions.

// MARK: - Room actions hub (sheet flags + API calls)

@MainActor
final class Wave7RoomActions: ObservableObject {
    @Published var redPacketCreateOpen = false
    @Published var gameCreateOpen = false
    @Published var tournamentCreateOpen = false
    @Published var kanbanOpen = false
    @Published var whiteboardOpen = false
    @Published var eventsOpen = false
    @Published var remindersOpen = false
    @Published var leaderboardOpen = false
    @Published var redPacketDetailId: String?
    @Published var toast: String?
    @Published var toastIsError = false

    /// Message→kanban conversion source (web parity: message→card, title cap 80).
    var kanbanSourceMessage: WireChatMessage?
    /// Message-anchored reminder source (web parity: per-message "Remind me").
    var reminderAnchor: WireChatMessage?

    /// Carrier messages created by game/tournament/red-packet flows must appear
    /// in the stream - the room VM injects this sink.
    var onCarrierMessage: ((WireChatMessage) -> Void)?

    // Card-side fetchers/actors, wired once by the room (captures session.api).
    var cardRedPacketLoad: (String) async -> WireRedPacketDetail? = { _ in nil }
    var cardGameLoad: (String) async throws -> WireGameDetail? = { _ in nil }
    var cardTournamentLoad: (String) async throws -> WireTournamentSummary? = { _ in nil }
    var cardGrab: (String) -> Void = { _ in }
    var cardMove: (String, Int, Int?) async -> WireGameDetail? = { _, _, _ in nil }
    var cardJoinGame: (String, Int?) async -> WireGameDetail? = { _, _ in nil }
    var cardJoinTournament: (String, Int?) async -> Bool = { _, _ in false }
    var cardFinishTournament: (String, Int?) async -> Bool = { _, _ in false }
    var cardOpenDetail: (String) -> Void = { _ in }
    // R7 - rematch (web game-tictactoe-card.tsx:213-236): the card hands the
    // opponent id; the room wires conversation.id + api. rematchInFlight
    // disables the card button while the POST /api/games round-trip runs.
    var cardRematch: (String) async -> Bool = { _ in false }
    @Published var rematchInFlight = false

    func toast(_ text: String, isError: Bool = false) {
        toast = text
        toastIsError = isError
        Task { @MainActor in
            try? await Task.sleep(nanoseconds: 2_600_000_000)
            if self.toast == text { self.toast = nil }
        }
    }

    @Published private(set) var pendingMutations: Set<String> = []
    private func finishReminder(api: PulseAPIClient, id: String) {
        let owner = PulseReminderDelivery.ownerKey(api)
        PulseReminderDelivery.finish(ownerId: owner, reminderId: id) {
            PulseReminderNotifications.cancel(reminderId: id, ownerId: owner)
        }
    }

    /// Take the per-resource gate synchronously, before spawning a task. Local
    /// consequences and success copy follow the server verdict, never the tap.
    @discardableResult
    func confirmedMutation(key: String, success: String,
                           operation: @escaping () async throws -> Void,
                           onSuccess: @escaping () -> Void = {}) -> Task<Void, Never>? {
        guard pendingMutations.insert(key).inserted else { return nil }
        return Task { @MainActor in
            defer { pendingMutations.remove(key) }
            do {
                try await operation()
                try Task.checkCancellation()
                onSuccess()
                toast(success)
            } catch is CancellationError {
                // An uncertain outcome is not a success. Refresh reconciles it.
            } catch { toast(describe(error), isError: true) }
        }
    }

    private func describe(_ error: Error) -> String {
        (error as? PulseAPIClient.Failure)?.message ?? error.localizedDescription
    }

    // MARK: red packet

    func createRedPacket(api: PulseAPIClient, conversationId: String, total: Int, count: Int, note: String?) {
        Task { @MainActor in
            do {
                let result = try await api.createRedPacket(conversationId: conversationId, total: total, count: count, note: note)
                if let message = result.message { onCarrierMessage?(message) }
                redPacketCreateOpen = false
                toast("Red packet sent - \(total) PC in \(count) grabs")
            } catch {
                toast(describe(error), isError: true)
            }
        }
    }

    func grabRedPacket(api: PulseAPIClient, packetId: String) {
        let key = "packet:\(packetId)"
        guard pendingMutations.insert(key).inserted else { return }
        Task { @MainActor in
            defer { pendingMutations.remove(key) }
            do {
                try Task.checkCancellation()
                let result = try await api.grabRedPacket(packetId)
                try Task.checkCancellation()
                toast(result.alreadyGrabbed == true ? "Already received \(result.amount) PC" : "You grabbed \(result.amount) PC")
            } catch is CancellationError { }
            catch { toast(describe(error), isError: true) }
        }
    }

    // MARK: games / tournaments

    func createGame(api: PulseAPIClient, conversationId: String, opponentId: String?) async -> Bool {
        do {
            try Task.checkCancellation()
            let result = try await api.createGame(conversationId: conversationId, opponentId: opponentId)
            try Task.checkCancellation()
            guard let message = result.message, let deliver = onCarrierMessage else {
                throw PulseAPIClient.Failure(kind: .server, message: "Room is no longer ready; retry the same instructions.")
            }
            deliver(message)
            try await api.acknowledgeGameCreation(conversationId: conversationId, opponentId: opponentId, receipt: result)
            try Task.checkCancellation()
            gameCreateOpen = false
            toast(result.replayed == true ? "Recovered the previous challenge" : "Tic-tac-toe challenge sent")
            return true
        } catch {
            if !Task.isCancelled { toast("\(describe(error)) Check the chat before retrying.", isError: true) }
            return false
        }
    }

    func moveGame(api: PulseAPIClient, matchId: String, cell: Int, expected: Int?) async -> WireGameDetail? {
        do {
            try Task.checkCancellation()
            let result = try await api.gameMove(matchId, cell: cell, expected: expected)
            try Task.checkCancellation()
            return result
        } catch {
            if !Task.isCancelled { toast(describe(error), isError: true) }
            return nil
        }
    }
    func joinGame(api: PulseAPIClient, matchId: String, expected: Int?) async -> WireGameDetail? {
        do {
            try Task.checkCancellation()
            let result = try await api.joinGame(matchId, expected: expected)
            try Task.checkCancellation()
            return result
        } catch {
            if !Task.isCancelled { toast(describe(error), isError: true) }
            return nil
        }
    }
    func rematchGame(api: PulseAPIClient, conversationId: String, opponentId: String) async -> Bool {
        guard !rematchInFlight else { return false }
        rematchInFlight = true
        defer { rematchInFlight = false }
        do {
            try Task.checkCancellation()
            let result = try await api.createGame(conversationId: conversationId, opponentId: opponentId)
            try Task.checkCancellation()
            guard let message = result.message, let deliver = onCarrierMessage else {
                throw PulseAPIClient.Failure(kind: .server, message: "Room is no longer ready; retry the same instructions.")
            }
            deliver(message)
            try await api.acknowledgeGameCreation(conversationId: conversationId, opponentId: opponentId, receipt: result)
            try Task.checkCancellation()
            toast(result.replayed == true ? "Recovered the previous rematch" : "Rematch sent - new challenge in the chat.")
            return true
        } catch {
            if !Task.isCancelled { toast("\(describe(error)) Check the chat before retrying.", isError: true) }
            return false
        }
    }

    func createTournament(api: PulseAPIClient, conversationId: String, name: String) async -> Bool {
        do {
            try Task.checkCancellation()
            let result = try await api.createTournament(conversationId: conversationId, name: name)
            try Task.checkCancellation()
            guard let message = result.message, let deliver = onCarrierMessage else {
                throw PulseAPIClient.Failure(kind: .server, message: "Room is no longer ready; retry the same instructions.")
            }
            deliver(message)
            try await api.acknowledgeTournamentCreation(conversationId: conversationId, name: name, receipt: result)
            try Task.checkCancellation()
            tournamentCreateOpen = false
            toast(result.replayed == true ? "Recovered the previous tournament" : "Tournament \"\(name)\" started")
            return true
        } catch {
            if !Task.isCancelled { toast("\(describe(error)) Check the chat before retrying.", isError: true) }
            return false
        }
    }

    func joinTournament(api: PulseAPIClient, tournamentId: String, expected: Int?) async -> Bool {
        await roomMutation(success: "You are in - play tic-tac-toe matches to score points", operation: { _ = try await api.joinTournament(tournamentId, expected: expected) })
    }
    func finishTournament(api: PulseAPIClient, tournamentId: String, expected: Int?) async -> Bool {
        await roomMutation(success: "Tournament finished", operation: { _ = try await api.finishTournament(tournamentId, expected: expected) })
    }

    // MARK: kanban

    private func roomMutation(success: String? = nil, operation: () async throws -> Void,
                              onSuccess: () -> Void = {}) async -> Bool {
        do {
            try Task.checkCancellation()
            try await operation()
            try Task.checkCancellation()
            onSuccess()
            if let success { toast(success) }
            return true
        } catch is CancellationError { return false }
        catch {
            if !Task.isCancelled { toast(describe(error), isError: true) }
            return false
        }
    }

    func addCard(api: PulseAPIClient, conversationId: String, title: String, column: String, assigneeId: String?) async -> Bool {
        let messageId = kanbanSourceMessage?.id
        return await roomMutation(success: "Task added to the board", operation: {
            _ = try await api.createKanbanCard(conversationId: conversationId, title: title, column: column, assigneeId: assigneeId, messageId: messageId)
        }, onSuccess: {
            if self.kanbanSourceMessage?.id == messageId { self.kanbanSourceMessage = nil }
        })
    }
    func editCard(api: PulseAPIClient, card: WireKanbanCard, title: String?, column: String?,
                  assignee: String?, clearAssignee: Bool) async -> Bool {
        await roomMutation(operation: {
            _ = try await api.updateKanbanCard(card.id, title: title, column: column, assigneeId: assignee,
                clearAssignee: clearAssignee, position: nil, review: card)
        })
    }
    func deleteCard(api: PulseAPIClient, card: WireKanbanCard) async -> Bool {
        await roomMutation(success: "Task deleted.", operation: { try await api.deleteKanbanCard(card.id, review: card) })
    }

    // MARK: whiteboard

    /// R1-W2G D44 - the sheet needs the sync VERDICT: a pending stroke
    /// leaves the durable draft only when the server confirms the POST
    /// (web whiteboard-sheet.tsx:497-500 truth). The verbatim error toast
    /// still surfaces from here on failure.
    func postStrokes(api: PulseAPIClient, conversationId: String, strokes: [WireWhiteboardStrokePost]) async -> Bool {
        do {
            _ = try await api.postWhiteboardStrokes(conversationId: conversationId, strokes: strokes)
            return true
        } catch {
            toast(describe(error), isError: true)
            return false
        }
    }

    func undoStroke(api: PulseAPIClient, conversationId: String) {
        Task { @MainActor in
            do { _ = try await api.undoWhiteboardStroke(conversationId: conversationId) }
            catch { toast(describe(error), isError: true) }
        }
    }

    func clearBoard(api: PulseAPIClient, conversationId: String) async -> Bool {
        do {
            _ = try await api.clearWhiteboard(conversationId: conversationId)
            toast("Board cleared")
            return true
        } catch {
            toast(describe(error), isError: true)
            return false
        }
    }

    // MARK: events

    func createEvent(api: PulseAPIClient, conversationId: String, title: String, startsAtIso: String, description: String?, location: String?) async -> Bool {
        await roomMutation(success: "Event scheduled - see you there", operation: {
            _ = try await api.createEvent(conversationId: conversationId, title: title, startsAtIso: startsAtIso, description: description, location: location)
        })
    }
    func rsvp(api: PulseAPIClient, eventId: String, status: String) async -> Bool {
        await roomMutation(operation: { _ = try await api.rsvpEvent(eventId, status: status) })
    }
    func checkin(api: PulseAPIClient, eventId: String) async -> Bool {
        var message = "Checked in - see you there"
        return await roomMutation(operation: {
            let result = try await api.checkinEvent(eventId)
            if result.alreadyCheckedIn == true { message = "Already checked in." }
            else if result.xpAwarded == true { message += " · +15 XP" }
        }, onSuccess: { self.toast(message) })
    }
    func deleteEvent(api: PulseAPIClient, eventId: String) async -> Bool {
        await roomMutation(success: "Event deleted.", operation: { try await api.deleteEvent(eventId) })
    }

    // MARK: reminders

    @Published private(set) var reminderCreating = false

    func createReminder(api: PulseAPIClient, conversationId: String, note: String, remindAtIso: String, anchored: WireChatMessage?) async -> Bool {
        guard !reminderCreating else { return false }
        reminderCreating = true
        defer { reminderCreating = false }
            do {
                let item = try await api.createReminder(
                    conversationId: conversationId,
                    messageId: anchored?.id,
                    note: note,
                    remindAtIso: remindAtIso,
                )
                try Task.checkCancellation()
                // Tier 1 - schedule the local fire (offline-capable); the
                // conversationId rides the userInfo so the tap opens the room.
                if item.firedAt == nil, item.conversationId?.isEmpty == false, let iso = item.remindAt {
                    let ms = Self.epochMs(from: iso)
                    if let ms {
                        PulseReminderNotifications.requestAuthorization()
                        PulseReminderNotifications.schedule(reminderId: item.id, note: item.note ?? note, remindAtEpochMs: ms, conversationId: conversationId, ownerId: PulseReminderDelivery.ownerKey(api), messageId: item.messageId)
                    }
                }
                toast("Reminder set")
                return true
            } catch is CancellationError { return false }
            catch {
                toast(describe(error), isError: true)
                return false
            }
    }

    func resolveReminder(api: PulseAPIClient, id: String) {
        confirmedMutation(key: "reminder:\(id)", success: "Reminder marked done", operation: {
            let result = try await api.resolveReminder(id)
            guard result.ok == true else { throw URLError(.badServerResponse) }
        }, onSuccess: { self.finishReminder(api: api, id: id) })
    }

    func deleteReminder(api: PulseAPIClient, id: String) {
        confirmedMutation(key: "reminder:\(id)", success: "Reminder canceled", operation: {
            do { try await api.deleteReminder(id) }
            catch let error as PulseAPIClient.Failure where error.kind == .notFound && !id.hasPrefix("rem_") {
                // A lost successful DELETE response is safe to reconcile as absent.
            }
        }, onSuccess: { self.finishReminder(api: api, id: id) })
    }

    nonisolated static func epochMs(from iso: String) -> Int64? {
        let formats = ["yyyy-MM-dd'T'HH:mm:ss.SSSZ", "yyyy-MM-dd'T'HH:mm:ssZ", "yyyy-MM-dd'T'HH:mm:ss.SSSXXXXX", "yyyy-MM-dd'T'HH:mm:ssXXXXX"]
        for f in formats {
            let df = DateFormatter()
            df.dateFormat = f
            df.locale = Locale(identifier: "en_US_POSIX")
            if let d = df.date(from: iso) {
                return Int64(d.timeIntervalSince1970 * 1000)
            }
        }
        return nil
    }
}

// MARK: - Red packet (F-RO-02)

struct Wave7RedPacketCard: View {
    let packetId: String
    let total: Int
    let count: Int
    let note: String?
    let isMine: Bool
    let viewerId: String
    let load: (String) async -> WireRedPacketDetail?
    let onGrab: () -> Void
    let onOpenDetail: () -> Void

    @State private var detail: WireRedPacketDetail?

    var body: some View {
        HStack(spacing: 10) {
            Image(systemName: "gift.fill")
                .font(.system(size: 22))
                .foregroundStyle(.white)
            VStack(alignment: .leading, spacing: 2) {
                Text(note?.isEmpty == false ? note! : "Red packet")
                    .font(.subheadline.weight(.semibold))
                    .foregroundStyle(.white)
                    .lineLimit(1)
                Text(metaText)
                    .font(.caption)
                    .foregroundStyle(.white.opacity(0.8))
            }
            Spacer(minLength: 4)
            if canGrab {
                Button(action: onGrab) {
                    Text("Open")
                        .font(.caption.weight(.semibold))
                        .padding(.horizontal, 12)
                        .padding(.vertical, 6)
                        .background(Color.white, in: Capsule())
                        .foregroundStyle(Color(red: 0.55, green: 0.18, blue: 0.16))
                }
            }
        }
        .padding(12)
        .background(
            LinearGradient(colors: [Color(red: 0.71, green: 0.27, blue: 0.23), Color(red: 0.55, green: 0.18, blue: 0.16)], startPoint: .leading, endPoint: .trailing),
            in: RoundedRectangle(cornerRadius: 16),
        )
        .contentShape(Rectangle())
        .onTapGesture { if detail != nil { onOpenDetail() } }
        .task(id: packetId) {
            // 20 s poll - web redpacket-bubble.tsx:79.
            while !Task.isCancelled {
                detail = await load(packetId)
                try? await Task.sleep(nanoseconds: 20_000_000_000)
            }
        }
    }

    private var myGrab: Int? { detail?.myGrab }
    private var status: String? { detail?.packet?.status }

    private var canGrab: Bool {
        !isMine && status == nil && myGrab == nil && detail != nil
    }

    private var metaText: String {
        if let myGrab, myGrab > 0 { return "You grabbed \(myGrab) PC" }
        if isMine { return "\(detail?.packet?.grabbed ?? 0)/\(count) claimed · \(total) PC" }
        if status == "expired" { return "Expired - unclaimed PC refunded" }
        if status == "exhausted" { return "Fully grabbed" }
        return "\(total) PC · \(count) grabs"
    }
}

struct Wave7RedPacketDetailBody: View {
    let detail: WireRedPacketDetail

    var body: some View {
        VStack(alignment: .leading, spacing: 6) {
            Text(statusText)
                .font(.caption)
                .foregroundStyle(.secondary)
            Text("From \(detail.senderName ?? "Unknown") · \(detail.packet?.total ?? 0) PC in \(detail.packet?.count ?? 0) grabs")
                .font(.subheadline.weight(.semibold))
            if let myGrab = detail.myGrab, myGrab > 0 {
                Text("You grabbed \(myGrab) PC")
                    .font(.subheadline.weight(.semibold))
                    .foregroundStyle(PulseTheme.color(named: "emerald"))
            }
            if (detail.grabs ?? []).isEmpty {
                Text("No grabs yet.")
                    .font(.subheadline)
                    .foregroundStyle(.secondary)
            }
            ForEach((detail.grabs ?? []).enumerated().map { $1 }, id: \.userId) { grab in
                HStack {
                    Text(grab.name?.prefix(1).uppercased() ?? "?")
                        .font(.caption.weight(.bold))
                        .foregroundStyle(PulseTheme.color(named: "emerald"))
                        .frame(width: 24, height: 24)
                        .background(PulseTheme.color(named: "emerald").opacity(0.15), in: Circle())
                    Text(grab.name ?? "Player")
                        .font(.subheadline)
                        .lineLimit(1)
                    Spacer()
                    Text("\(grab.amount ?? 0) PC")
                        .font(.caption.weight(.semibold))
                        .foregroundStyle(PulseTheme.color(named: "emerald"))
                }
            }
        }
        .padding(.horizontal, 18)
        .padding(.bottom, 18)
    }

    private var statusText: String {
        switch detail.packet?.status {
        case "expired": return "Expired - unclaimed PC refunded to the sender"
        case "exhausted": return "Fully grabbed"
        default: return "\(detail.packet?.grabbed ?? 0)/\(detail.packet?.count ?? 0) claimed"
        }
    }
}

struct Wave7RedPacketCreateSheet: View {
    let onSend: (Int, Int, String?) -> Void
    @Environment(\.dismiss) private var dismiss
    @State private var total = "50"
    @State private var count = "5"
    @State private var note = ""
    @State private var error: String?

    var body: some View {
        NavigationStack {
            Form {
                Section {
                    TextField("Total PC (1–10000)", text: $total)
                        .keyboardType(.numberPad)
                    TextField("Grabs (1–50)", text: $count)
                        .keyboardType(.numberPad)
                    TextField("Note (optional, ≤60)", text: $note)
                } footer: {
                    Text("Whole PC only - every grab wins at least 1.")
                }
                if let error {
                    Text(error).font(.footnote).foregroundStyle(.red)
                }
                Button("Send red packet") {
                    let t = Int(total) ?? 0
                    let c = Int(count) ?? 0
                    if t < 1 || t > 10_000 {
                        error = "total must be an integer between 1 and 10000 PC."
                    } else if c < 1 || c > 50 {
                        error = "count must be an integer between 1 and 50."
                    } else if c > t {
                        error = "count must be ≤ total so every grab wins at least 1 PC."
                    } else {
                        onSend(t, c, note.isEmpty ? nil : note)
                    }
                }
            }
            .modifier(Wave7SeasonalToolChrome())
            .navigationTitle("Red packet")
            .navigationBarTitleDisplayMode(.inline)
        }
    }
}

// MARK: - Tic-tac-toe (F-RO-07)

@MainActor
struct Wave7TicTacToeCard: View {
    let matchId: String
    let viewerId: String
    let load: (String) async throws -> WireGameDetail?
    let onMove: (Int, Int?) async -> WireGameDetail?
    let onJoin: (Int?) async -> WireGameDetail?
    // R7 - rematch (web game-tictactoe-card.tsx:452-476): the hub carries the
    // in-flight spinner/toast and the cardRematch sink the room wires.
    var wave7: Wave7RoomActions? = nil

    @State private var detail: WireGameDetail?
    @Environment(\.scenePhase) private var scenePhase
    @Environment(\.pulseBotanicalTheme) private var botanicalTheme

    private var seasonal: Bool { botanicalTheme.seasonalAppearance != nil }
    private var gameAccent: Color { seasonal ? PulseTheme.emberGlowTop : PulseTheme.emerald }

    @State private var loadFailed = false
    @StateObject private var operations = PulseRoomOperations()

    private func refresh() async {
        guard scenePhase == .active, let ticket = operations.beginRead() else { return }
        do {
            let result = try await load(matchId)
            guard !Task.isCancelled, operations.accepts(ticket) else { return }
            if let result { detail = result; loadFailed = false } else { loadFailed = true }
        } catch {
            guard !Task.isCancelled, operations.accepts(ticket) else { return }
            loadFailed = true
            if (error as? PulseAPIClient.Failure)?.invalidatesPrivateGameSnapshot == true { detail = nil }
        }
    }
    private func mutate(_ operation: @escaping () async -> WireGameDetail?) {
        var response: WireGameDetail?
        operations.run(key: "match", operation: { response = await operation(); return response != nil }, onSuccess: {
            detail = response; loadFailed = false
        })
    }

    var body: some View {
        VStack(spacing: 8) {
            Text(headline)
                .font(.subheadline.weight(.semibold))
            if loadFailed && detail != nil { Text("Connection interrupted. Last confirmed board shown.").font(.caption).foregroundStyle(.secondary) }
            if !operations.pending.isEmpty && !finished { ProgressView("Confirming…").font(.caption) }
            board
            HStack {
                Text("X \(detail?.playerX?.name ?? "Player")")
                    .font(.caption.weight(.semibold))
                    .foregroundStyle(PulseTheme.color(named: "emerald"))
                Spacer()
                Text("vs").font(.caption2).foregroundStyle(.secondary)
                Spacer()
                Text("O \(detail?.playerO?.name ?? "waiting…")")
                    .font(.caption.weight(.semibold))
                    .foregroundStyle(Color.orange)
            }
            if openSeat {
                let reviewed = match
                Button("Take the O seat") {
                    guard match == reviewed else { return }
                    mutate { await onJoin(reviewed.revision) }
                }
                    .buttonStyle(.bordered)
                    .disabled(!operations.pending.isEmpty || loadFailed)
            }
            // R7 - finished match with the viewer as a player → rematch offer
            // (web game-tictactoe-card.tsx:452-476). Disabled while the POST
            // round-trip runs; the new challenge arrives via the message stream.
            if finished, mySide != nil, let opponentId = rematchOpponentId {
                Button {
                    operations.run(key: "match", operation: { await wave7?.cardRematch(opponentId) ?? false })
                } label: {
                    HStack(spacing: 6) {
                        if !operations.pending.isEmpty {
                            ProgressView().controlSize(.small)
                        } else {
                            Image(systemName: "arrow.triangle.2.circlepath")
                        }
                        Text("Rematch")
                    }
                    .font(.subheadline.weight(.bold))
                    .foregroundStyle(gameAccent)
                    .frame(maxWidth: .infinity, minHeight: 44)
                    .background(Capsule().fill(gameAccent.opacity(0.12)))
                    .overlay(Capsule().strokeBorder(gameAccent.opacity(0.36)))
                }
                .buttonStyle(PulseButtonStyle())
                .disabled(!operations.pending.isEmpty)
            }
        }
        .padding(12)
        .background(PulseTheme.seasonalSurfaceMaterial(.thinMaterial), in: RoundedRectangle(cornerRadius: 16))
        .overlay(RoundedRectangle(cornerRadius: 16).strokeBorder(PulseTheme.hairlinePanel, lineWidth: 1).allowsHitTesting(false))
        .tint(gameAccent)
        .onDisappear { operations.stop() }
        .task(id: operations.settledRevision) {
            if operations.settledRevision > 0 { await refresh() }
        }
        .task(id: "\(matchId):\(scenePhase)") {
            guard scenePhase == .active else { return }
            while !Task.isCancelled {
                await refresh()
                if !loadFailed, let status = detail?.match?.status, status != "active" { return }
                do { try await Task.sleep(nanoseconds: 1_500_000_000) } catch { return }
            }
        }
    }

    private var match: WireGameMatch {
        detail?.match ?? WireGameMatch(
            id: matchId, conversationId: nil, game: nil, playerXId: nil, playerOId: nil,
            board: nil, turn: nil, status: nil, winnerId: nil, winLine: nil,
            moveCount: nil, createdAt: nil, updatedAt: nil,
        )
    }

    private var mySide: Character? { PulseWave7Logic.sideOf(match, viewerId) }
    private var myTurn: Bool { !loadFailed && operations.pending.isEmpty && match.playerOId != nil && PulseWave7Logic.isMyTurn(match, viewerId) }
    private var openSeat: Bool {
        match.status == "active" && match.playerOId == nil && mySide == nil
    }

    // R7 - web isFinished parity (`status !== 'active'`, match present): the
    // empty fallback match has a nil status → NOT finished (no premature pill).
    private var finished: Bool {
        match.status != nil && match.status != "active"
    }

    /// R7 - the other seat's player (web :215 `mySide === 'X' ? playerOId : playerXId`).
    private var rematchOpponentId: String? {
        guard mySide != nil else { return nil }
        return mySide == "X" ? match.playerOId : match.playerXId
    }

    private var headline: String {
        if detail == nil { return loadFailed ? "Game unavailable - retrying…" : "Loading game…" }
        switch match.status {
        case "x_won": return "X wins - \(detail?.playerX?.name ?? "X")"
        case "o_won": return "O wins - \(detail?.playerO?.name ?? "O")"
        case "draw": return "Draw"
        case "abandoned": return "Match ended"
        default:
            if match.playerOId == nil && mySide == nil { return "Open challenge - tap a seat to join" }
            if match.playerOId == nil { return "Tic-tac-toe - open challenge" }
            return myTurn ? "Your turn (\(mySide.map(String.init) ?? ""))" : "Turn: \(match.turn ?? "X")"
        }
    }

    private var board: some View {
        VStack(spacing: 0) {
            ForEach(0..<3, id: \.self) { row in
                HStack(spacing: 0) {
                    ForEach(0..<3, id: \.self) { col in
                        let idx = row * 3 + col
                        let reviewed = match
                        let mark = PulseWave7Logic.cellAt(reviewed.board, idx)
                        Button {
                            guard match == reviewed, myTurn, mark == " ", reviewed.status == "active" else { return }
                            mutate { await onMove(idx, reviewed.revision) }
                        } label: {
                            Text(mark == "X" ? "X" : mark == "O" ? "O" : " ")
                                .font(.system(size: 28, weight: .bold))
                                .foregroundStyle(mark == "X" ? PulseTheme.color(named: "emerald") : Color.orange)
                                .frame(width: 56, height: 56)
                                .contentShape(Rectangle())
                        }
                        .buttonStyle(.plain)
                        .disabled(!myTurn || mark != " " || match.status != "active")
                        .accessibilityLabel("Row \(row + 1), column \(col + 1): \(mark == " " ? "empty" : String(mark))")
                    }
                }
            }
        }
        .overlay(strike)
        .background(Color.primary.opacity(0.03))
        .clipShape(RoundedRectangle(cornerRadius: 10))
    }

    private var strike: some View {
        GeometryReader { geo in
            if let (_, line) = PulseWave7Logic.detectWinLine(match.board) {
                let (a, c) = (line[0], line[2])
                let cell = geo.size.width / 3
                Path { p in
                    p.move(to: CGPoint(x: CGFloat(a % 3) * cell + cell / 2, y: CGFloat(a / 3) * cell + cell / 2))
                    p.addLine(to: CGPoint(x: CGFloat(c % 3) * cell + cell / 2, y: CGFloat(c / 3) * cell + cell / 2))
                }
                .stroke(PulseTheme.color(named: "emerald"), style: StrokeStyle(lineWidth: 5, lineCap: .round))
            }
        }
        .allowsHitTesting(false)
    }
}

@MainActor
struct Wave7GameCreateSheet: View {
    let members: [(id: String, name: String)]
    let onCreate: (String?) async -> Bool
    @StateObject private var operations = PulseRoomOperations()

    var body: some View {
        NavigationStack {
            List {
                Button {
                    operations.run(key: "create", operation: { await onCreate(nil) })
                } label: {
                    Label("Open challenge", systemImage: "bolt")
                }
                if !members.isEmpty {
                    Section("Or invite someone") {
                        ForEach(members, id: \.id) { member in
                            Button {
                                operations.run(key: "create", operation: { await onCreate(member.id) })
                            } label: {
                                Text(member.name)
                            }
                        }
                    }
                }
            }
            .disabled(!operations.pending.isEmpty)
            .overlay { if !operations.pending.isEmpty { ProgressView("Sending challenge…") } }
            .modifier(Wave7SeasonalToolChrome())
            .navigationTitle("Tic-tac-toe")
            .navigationBarTitleDisplayMode(.inline)
        }
        .onDisappear { operations.stop() }
    }
}

// MARK: - Tournament (F-RO-08)

@MainActor
struct Wave7TournamentCard: View {
    let tournamentId: String
    let name: String
    let viewerId: String
    let isAdmin: Bool
    let load: (String) async throws -> WireTournamentSummary?
    let onJoin: (Int?) async -> Bool
    let onFinish: (Int?) async -> Bool

    @State private var tournament: WireTournamentSummary?
    @Environment(\.scenePhase) private var scenePhase
    @Environment(\.pulseBotanicalTheme) private var botanicalTheme

    private var tournamentAccent: Color {
        botanicalTheme.seasonalAppearance == nil ? PulseTheme.accent : PulseTheme.emberGlowTop
    }
    @State private var loadFailed = false
    @State private var allStandings = false
    @State private var finishReview: WireTournamentSummary?
    @State private var confirmFinish = false
    @StateObject private var operations = PulseRoomOperations()
    private func refresh() async {
        guard scenePhase == .active, let ticket = operations.beginRead() else { return }
        do {
            let result = try await load(tournamentId)
            guard !Task.isCancelled, operations.accepts(ticket) else { return }
            if let result { tournament = result; loadFailed = false } else { loadFailed = true }
        } catch {
            guard !Task.isCancelled, operations.accepts(ticket) else { return }
            loadFailed = true
            if (error as? PulseAPIClient.Failure)?.invalidatesPrivateGameSnapshot == true { tournament = nil }
        }
    }

    var body: some View {
        VStack(alignment: .leading, spacing: 6) {
            HStack {
                Image(systemName: "trophy.fill")
                    .font(.subheadline)
                    .foregroundStyle(PulseTheme.amber)
                Text(name.isEmpty ? "Tournament" : name)
                    .font(.subheadline.weight(.semibold))
                    .lineLimit(1)
                Spacer()
                Text(tournament == nil ? (loadFailed ? "unavailable" : "loading…") : (running ? "\(tournament?.playerCount ?? tournament?.entries?.count ?? 0) players" : "finished"))
                    .font(.caption2)
                    .foregroundStyle(.secondary)
            }
            let entries = tournament?.entries ?? []
            ForEach(Array(entries.prefix(allStandings ? entries.count : 3).enumerated()), id: \.offset) { i, entry in
                HStack {
                    Text("\(i + 1).")
                        .font(.caption.weight(.bold))
                        .foregroundStyle(PulseTheme.color(named: "emerald"))
                    Text(entry.name ?? "Player")
                        .font(.caption)
                        .lineLimit(1)
                    Spacer()
                    Text("\(entry.points ?? 0)p · \(entry.wins ?? 0)W \(entry.losses ?? 0)L \(entry.draws ?? 0)D")
                        .font(.caption2)
                        .foregroundStyle(.secondary)
                }
            }
            if entries.count > 3 {
                Button(allStandings ? "Show top three" : "Show all standings") { allStandings.toggle() }.font(.caption)
            }
            if loadFailed { Text("Could not refresh standings. Retrying…").font(.caption).foregroundStyle(.secondary) }
            let reviewed = tournament
            HStack(spacing: 8) {
                if running && !joined {
                    Button("Join") {
                        guard tournament == reviewed else { return }
                        operations.run(key: "season", operation: { await onJoin(reviewed?.revision) })
                    }
                        .buttonStyle(.borderedProminent)
                }
                if running && (reviewed?.canFinish ?? isAdmin) {
                    Button("Finish season") {
                        guard tournament == reviewed else { return }
                        finishReview = reviewed; confirmFinish = true
                    }
                        .buttonStyle(.bordered)
                }
            }
            .disabled(!operations.pending.isEmpty || loadFailed)
        }
        .padding(12)
        .background(PulseTheme.seasonalSurfaceMaterial(.thinMaterial), in: RoundedRectangle(cornerRadius: 16))
        .overlay(RoundedRectangle(cornerRadius: 16).strokeBorder(PulseTheme.hairlinePanel, lineWidth: 1).allowsHitTesting(false))
        .tint(tournamentAccent)
        .confirmationDialog("Finish this season?", isPresented: $confirmFinish, titleVisibility: .visible, presenting: finishReview) { reviewed in
            Button("Finish season", role: .destructive) {
                guard tournament == reviewed else { return }
                operations.run(key: "season", operation: { await onFinish(reviewed.revision) })
            }
            Button("Cancel", role: .cancel) { finishReview = nil }
        } message: { _ in Text("Standings will stop changing. The final results stay in this room.") }
        .onDisappear { operations.stop(); confirmFinish = false; finishReview = nil }
        .task(id: operations.settledRevision) {
            if operations.settledRevision > 0 { await refresh() }
        }
        .task(id: "\(tournamentId):\(scenePhase)") {
            guard scenePhase == .active else { return }
            while !Task.isCancelled {
                await refresh()
                if !loadFailed && tournament?.status == "finished" { return }
                do { try await Task.sleep(nanoseconds: 5_000_000_000) } catch { return }
            }
        }
    }

    private var running: Bool { tournament?.status == "running" }
    private var joined: Bool {
        tournament?.joined ?? (tournament?.entries ?? []).contains { $0.userId == viewerId }
    }
}

@MainActor
struct Wave7TournamentCreateSheet: View {
    let onCreate: (String) async -> Bool
    @StateObject private var operations = PulseRoomOperations()
    @State private var name = ""
    @State private var error: String?

    var body: some View {
        NavigationStack {
            Form {
                Section {
                    TextField("Season name (1–40)", text: $name)
                } footer: {
                    Text("In this room, each confirmed win earns one standings point. A season ends when its creator or an admin closes it.")
                }
                if let error {
                    Text(error).font(.footnote).foregroundStyle(.red)
                }
                Button("Start season") {
                    let trimmed = name.trimmingCharacters(in: .whitespacesAndNewlines)
                    if trimmed.isEmpty || trimmed.utf16.count > 40 {
                        error = "name must be between 1 and 40 characters."
                    } else {
                        error = nil
                        operations.run(key: "create", operation: { await onCreate(trimmed) })
                    }
                }
            }
            .disabled(!operations.pending.isEmpty)
            .overlay { if !operations.pending.isEmpty { ProgressView("Starting season…") } }
            .modifier(Wave7SeasonalToolChrome())
            .navigationTitle("New tournament")
            .navigationBarTitleDisplayMode(.inline)
        }
        .onDisappear { operations.stop() }
    }
}

// MARK: - Kanban (F-RO-04)

private struct Wave7SeasonalToolChrome: ViewModifier {
    @Environment(\.pulseBotanicalTheme) private var botanicalTheme

    @ViewBuilder func body(content: Content) -> some View {
        if botanicalTheme.seasonalAppearance != nil {
            content.scrollContentBackground(.hidden)
                .seasonalSubpage()
                .tint(PulseTheme.emberGlowTop)
        } else {
            content
        }
    }
}

@MainActor
struct Wave7KanbanSheet: View {
    let conversationId: String
    let viewerId: String
    let isAdmin: Bool
    let prefillTitle: String?
    let loadBoard: () async -> WireKanbanPage?
    let onAddCard: (String, String, String?) async -> Bool
    let onEditCard: (WireKanbanCard, String?, String?, String?, Bool) async -> Bool
    let onDeleteCard: (WireKanbanCard) async -> Bool
    @Environment(\.dismiss) private var dismiss

    @StateObject private var operations = PulseRoomOperations()
    @State private var cards: [WireKanbanCard] = []
    @State private var addColumn: String?
    @State private var addTitle = ""
    @State private var ticking = true

    @State private var roster: [WireKanbanAssignee] = []
    @State private var canEdit = false
    @State private var canModerate = false
    @State private var editing: WireKanbanCard?
    @State private var deleting: WireKanbanCard?
    @State private var editTitle = ""
    @State private var editAssignee: String?
    @State private var loaded = false
    @State private var loadFailed = false
    private func refresh() async {
        guard let ticket = operations.beginRead() else { return }
        let page = await loadBoard()
        guard operations.accepts(ticket) else { return }
        if let page {
            cards = page.cards; roster = page.assignees ?? []; canEdit = page.canEdit != false
            canModerate = page.canModerate ?? isAdmin
            loaded = true; loadFailed = false
        } else {
            cards = []; roster = []; canEdit = false; canModerate = false; loaded = false; loadFailed = true
        }
    }

    var body: some View {
        NavigationStack {
            Form {
                if loadFailed {
                    Section { Text("Could not load the current task board. Retrying.").foregroundStyle(.secondary) }
                } else if !loaded {
                    Section { ProgressView("Loading…") }
                }
                if let card = editing {
                    Section("Edit task") {
                        TextField("Title", text: $editTitle)
                        if !roster.isEmpty {
                            Picker("Assigned to", selection: $editAssignee) {
                                Text("Unassigned").tag(nil as String?)
                                ForEach(roster) { person in Text(person.name).tag(Optional(person.id)) }
                            }
                        }
                        Button("Save task") {
                            let next = editTitle.trimmingCharacters(in: .whitespacesAndNewlines)
                            let assignment = editAssignee
                            let cleared = assignment == nil && card.assigneeId != nil
                            operations.run(key: card.id, operation: {
                                await onEditCard(card, next == card.title ? nil : next, nil,
                                    assignment == card.assigneeId ? nil : assignment, cleared)
                            }, onSuccess: { editing = nil })
                        }
                        .disabled(!canEdit || editTitle.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty ||
                            editTitle.unicodeScalars.count > 120 || operations.pending.contains(card.id))
                        Button("Cancel", role: .cancel) { editing = nil }
                    }
                }
                ForEach(PulseWave7Logic.kanbanColumns, id: \.self) { col in
                    Section {
                        ForEach(cards.filter { $0.column == col }.sorted { ($0.position ?? 0) < ($1.position ?? 0) }, id: \.id) { card in
                            cardRow(card, col: col)
                        }
                        if addColumn == col {
                            TextField("Task title", text: $addTitle).disabled(!canEdit || operations.pending.contains("create"))
                            Button("Add card") {
                                let trimmed = addTitle.trimmingCharacters(in: .whitespaces)
                                if !trimmed.isEmpty {
                                    operations.run(key: "create", operation: { await onAddCard(trimmed, col, nil) }, onSuccess: {
                                        addTitle = ""; addColumn = nil
                                    })
                                }
                            }
                            .disabled(!canEdit || operations.pending.contains("create"))
                        }
                    } header: {
                        HStack {
                            Text(headerLabel(col) + " · \(cards.filter { $0.column == col }.count)")
                            Spacer()
                            Button(addColumn == col ? "Cancel" : "+ Add") {
                                addColumn = addColumn == col ? nil : col
                                addTitle = prefillTitle ?? ""
                            }
                            .font(.caption)
                            .disabled(!canEdit || operations.pending.contains("create"))
                        }
                    }
                }
            }
            .confirmationDialog("Delete this task?", isPresented: Binding(
                get: { deleting != nil }, set: { if !$0 { deleting = nil } }
            ), presenting: deleting) { card in
                Button("Delete task", role: .destructive) {
                    guard canEdit else { return }
                    operations.run(key: card.id, operation: { await onDeleteCard(card) })
                }
                Button("Cancel", role: .cancel) { deleting = nil }
            } message: { card in Text(card.title ?? "This task") }
            .modifier(Wave7SeasonalToolChrome())
            .navigationTitle("Kanban")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .topBarTrailing) {
                    Button(ticking ? "Pause" : "Live") { ticking.toggle() }
                }
            }
            .onDisappear { operations.stop() }
            .task(id: operations.settledRevision) {
                if operations.settledRevision > 0 { await refresh() }
            }
            .task(id: ticking) {
                // 1.5 s poll while open (web kanban-sheet.tsx:65), paused by the toggle.
                while ticking && !Task.isCancelled {
                    await refresh()
                    do { try await Task.sleep(nanoseconds: 1_500_000_000) } catch { return }
                }
            }
        }
    }

    private func headerLabel(_ col: String) -> String {
        switch col {
        case "todo": return "To do"
        case "doing": return "Doing"
        default: return "Done"
        }
    }

    private func cardRow(_ card: WireKanbanCard, col: String) -> some View {
        HStack {
            VStack(alignment: .leading, spacing: 2) {
                Text(card.title ?? "")
                    .font(.subheadline)
                    .lineLimit(2)
                if card.sourceRevoked == true {
                    Text("Linked message unavailable").font(.caption2).foregroundStyle(.secondary)
                }
                let who = [card.assigneeName.map { "→ \($0)" }, card.createdByName.map { "by \($0)" }]
                    .compactMap { $0 }.joined(separator: " · ")
                if !who.isEmpty {
                    Text(who).font(.caption2).foregroundStyle(.secondary).lineLimit(1)
                }
            }
            Spacer()
            if canEdit {
                Menu("Task actions") {
                    Button("Edit task") { editing = card; editTitle = card.title ?? ""; editAssignee = card.assigneeId }
                    if col != "todo" {
                        let previous = col == "done" ? "doing" : "todo"
                        Button("Move to \(headerLabel(previous))") {
                            operations.run(key: card.id, operation: { await onEditCard(card, nil, previous, nil, false) })
                        }
                    }
                    if col != "done" {
                        let next = col == "todo" ? "doing" : "done"
                        Button("Move to \(headerLabel(next))") {
                            operations.run(key: card.id, operation: { await onEditCard(card, nil, next, nil, false) })
                        }
                    }
                    if card.createdById == viewerId || canModerate {
                        Button("Delete task", role: .destructive) { deleting = card }
                    }
                }
            }
        }
        .disabled(operations.pending.contains(card.id))
    }
}

// MARK: - Whiteboard (F-RO-03)

struct Wave7WhiteboardSheet: View {
    @StateObject private var board: PulseWhiteboardSession
    @State private var color = "#22c55e"
    @State private var width: Double = 3
    @Environment(\.scenePhase) private var scenePhase
    @State private var clearReview: PulseWhiteboardSession.ClearReview?
    private var confirmClear: Bool { clearReview != nil }
    private let colors = ["#22c55e", "#0ea5e9", "#f59e0b", "#ef4444", "#a855f7", "#e2e8f0"]

    init(conversationId: String, session: PulseSession) {
        _board = StateObject(wrappedValue: PulseWhiteboardSession.signed(room: conversationId, session: session))
    }

    var body: some View {
        NavigationStack {
            VStack(spacing: 8) {
                HStack {
                    Text("Whiteboard").font(.headline)
                    Spacer()
                    Button("Undo") { board.undoMine() }
                        .disabled(!board.ready || board.busy || !board.canDraw || !board.pending.isEmpty)
                    Button(confirmClear ? "Tap again to clear" : "Clear") {
                        guard let review = clearReview else { clearReview = board.clearReview; return }
                        clearReview = nil
                        board.clearBoard(review)
                    }
                    .foregroundStyle(confirmClear ? Color.red : Color.accentColor)
                    .disabled(!board.ready || board.busy || !board.canClear)
                }
                .padding(.horizontal, 14)
                VStack(spacing: 6) {
                    LazyVGrid(columns: [GridItem(.adaptive(minimum: 44), spacing: 4)], spacing: 4) {
                        ForEach(colors, id: \.self) { ink in
                            Button { color = ink } label: {
                                Circle().fill(Color(hex: ink)).frame(width: 26, height: 26)
                                    .padding(5)
                                    .overlay(Circle().strokeBorder(Color.accentColor, lineWidth: color == ink ? 2 : 0))
                                    .frame(minWidth: 44, minHeight: 44)
                            }
                            .buttonStyle(.plain)
                            .accessibilityLabel("Ink \(ink)")
                            .accessibilityAddTraits(color == ink ? .isSelected : [])
                        }
                    }
                    Slider(value: $width, in: 0.5...40)
                        .accessibilityLabel("Stroke width")
                }
                .padding(.horizontal, 14)
                Wave7WhiteboardCanvas(remote: board.remote,
                    local: board.ready ? board.pending.map { ($0.color, $0.width, $0.points) } : [], color: color, width: width,
                    onFinish: { board.draw(color: color, width: width, points: $0) })
                    .id("\(board.ready)-\(board.busy)-\(color)-\(width)")
                    .allowsHitTesting(board.ready && !board.busy && board.canDraw)
                    .aspectRatio(1, contentMode: .fit).padding(.horizontal, 14)
                if let error = board.error {
                    Text(error).font(.caption).foregroundStyle(.red).padding(.horizontal, 14)
                }
                if !board.ready { ProgressView("Loading board…") }
                Text("\(board.pending.count) saved locally, awaiting sync. Clear removes drawings for everyone.")
                    .font(.caption2).foregroundStyle(.secondary)
                Spacer()
            }
            .modifier(Wave7SeasonalToolChrome())
            .task(id: scenePhase) {
                if scenePhase == .active { await board.run() } else { board.stop(); clearReview = nil }
            }
            .onDisappear { board.stop() }
            .task(id: confirmClear) {
                guard confirmClear else { return }
                do { try await Task.sleep(nanoseconds: 2_600_000_000) } catch { return }
                clearReview = nil
            }
        }
    }
}

private struct Wave7WhiteboardCanvas: View {
    let remote: [WireWhiteboardStroke]
    let local: [(String, Double, [[Double]])]
    let color: String
    let width: Double
    let onFinish: ([[Double]]) -> Void

    @State private var current: [[Double]] = []
    @GestureState private var drag: DragGesture.Value?

    var body: some View {
        GeometryReader { geo in
            ZStack {
                canvas(size: geo.size)
                Path { p in
                    guard let drag else { return }
                    guard let first = current.first else { return }
                    p.move(to: CGPoint(x: first[0] * geo.size.width, y: first[1] * geo.size.height))
                    p.addLine(to: CGPoint(x: drag.location.x / geo.size.width * geo.size.width, y: drag.location.y))
                    for pt in current.dropFirst() {
                        p.addLine(to: CGPoint(x: pt[0] * geo.size.width, y: pt[1] * geo.size.height))
                    }
                    p.addLine(to: drag.location)
                }
                .stroke(Color(hex: color), style: StrokeStyle(lineWidth: width, lineCap: .round, lineJoin: .round))
            }
            .contentShape(Rectangle())
            .onChange(of: drag == nil) { ended in
                if ended {
                    DispatchQueue.main.async { if drag == nil { current = [] } }
                }
            }
            .gesture(
                DragGesture(minimumDistance: 0)
                    .updating($drag) { value, state, _ in state = value }
                    .onChanged { value in
                        let x = Double(value.location.x / geo.size.width)
                        let y = Double(value.location.y / geo.size.height)
                        let clamped = [min(max(x, 0), 1), min(max(y, 0), 1)]
                        if current.count >= 1000 { current = PulseWhiteboardSession.normalizedPoints(current) }
                        current.append(clamped)
                    }
                    .onEnded { _ in
                        onFinish(current)
                        current = []
                    },
            )
        }
    }

    private func canvas(size: CGSize) -> some View {
        Canvas { context, _ in
            func draw(_ pts: [[Double]], _ c: String, _ w: Double) {
                let pts = PulseWhiteboardSession.normalizedPoints(pts)
                guard pts.count >= 2 else { return }
                var path = Path()
                path.move(to: CGPoint(x: pts[0][0] * size.width, y: pts[0][1] * size.height))
                for pt in pts.dropFirst() {
                    path.addLine(to: CGPoint(x: pt[0] * size.width, y: pt[1] * size.height))
                }
                context.stroke(path, with: .color(Color(hex: c)), style: StrokeStyle(lineWidth: w, lineCap: .round, lineJoin: .round))
            }
            for s in remote {
                draw(s.points ?? [], s.color ?? "#000000", s.width ?? 3)
            }
            for (c, w, pts) in local {
                draw(pts, c, w)
            }
        }
    }
}

extension Color {
    init(hex: String) {
        let clean = hex.trimmingCharacters(in: CharacterSet(charactersIn: "#"))
        var rgb: UInt64 = 0
        Scanner(string: clean).scanHexInt64(&rgb)
        let r = Double((rgb >> 16) & 0xFF) / 255
        let g = Double((rgb >> 8) & 0xFF) / 255
        let b = Double(rgb & 0xFF) / 255
        self.init(red: r, green: g, blue: b)
    }
}

// MARK: - Events (F-RO-05)

@MainActor
struct Wave7EventsSheet: View {
    let conversationId: String
    let viewerId: String
    let isAdmin: Bool
    let loadEvents: () async -> WireEventsPage?
    let loadHistory: (String?) async -> WireEventsPage?
    let onCreate: (String, String, String?, String?) async -> Bool
    let onRsvp: (String, String) async -> Bool
    let onCheckin: (String) async -> Bool
    let onDelete: (String) async -> Bool
    @Environment(\.dismiss) private var dismiss
    @Environment(\.pulseBotanicalTheme) private var botanicalTheme

    private var rsvpAccent: Color {
        botanicalTheme.seasonalAppearance == nil ? PulseTheme.accent : PulseTheme.emberGlowTop
    }

    @StateObject private var operations = PulseRoomOperations()
    @State private var events: [WireGroupEvent] = []
    @State private var creating = false
    @State private var title = ""
    @State private var dateText = ""
    @State private var location = ""
    @State private var error: String?

    @State private var loaded = false
    @State private var loadFailed = false
    @State private var historyPath: [String?]?
    @State private var nextHistory: String?
    @State private var canManage = false
    @State private var toDelete: WireGroupEvent?

    private func changeHistory(_ path: [String?]?) {
        historyPath = path; events = []; loaded = false; loadFailed = false
        nextHistory = nil; canManage = false; toDelete = nil
    }

    private func refresh() async {
        guard let ticket = operations.beginRead() else { return }
        let path = historyPath
        let page: WireEventsPage?
        if let path { page = await loadHistory(path.last ?? nil) }
        else { page = await loadEvents() }
        guard !Task.isCancelled, operations.accepts(ticket), path == historyPath else { return }
        if let page {
            events = page.events; loaded = true; loadFailed = false
            nextHistory = page.nextCursor; canManage = page.canManageEvents ?? isAdmin
        } else {
            events = []; loaded = false; loadFailed = true; nextHistory = nil; canManage = false; toDelete = nil
        }
    }

    var body: some View {
        NavigationStack {
            Form {
                if loadFailed {
                    Section { Text("Could not open this group’s events. Retrying.").foregroundStyle(.secondary) }
                } else if !loaded {
                    Section { ProgressView("Loading…") }
                }
                Section {
                    Button(creating ? "Close" : "+ New event") { creating.toggle() }
                        .disabled(operations.pending.contains("create"))
                    if creating {
                        TextField("Event title", text: $title).disabled(operations.pending.contains("create"))
                        TextField("Date (YYYY-MM-DD HH:mm)", text: $dateText).disabled(operations.pending.contains("create"))
                        TextField("Location (optional)", text: $location).disabled(operations.pending.contains("create"))
                        if let error {
                            Text(error).font(.footnote).foregroundStyle(.red)
                        }
                        Button("Schedule event") {
                            let trimmed = title.trimmingCharacters(in: .whitespaces)
                            guard !trimmed.isEmpty else {
                                error = "title must be 1-120 characters."
                                return
                            }
                            guard let iso = Self.parseDate(dateText) else {
                                error = "startsAt must be a parseable ISO date string."
                                return
                            }
                            error = nil
                            let sentLocation = location.isEmpty ? nil : location
                            operations.run(key: "create", operation: { await onCreate(trimmed, iso, nil, sentLocation) }, onSuccess: {
                                title = ""; dateText = ""; location = ""; creating = false
                            })
                        }
                        .disabled(operations.pending.contains("create"))
                    }
                }
                Section {
                    Button(historyPath == nil ? "Event history" : "Back to calendar") {
                        changeHistory(historyPath == nil ? [nil] : nil)
                    }
                    if let path = historyPath, path.count > 1 {
                        Button("Newer") { changeHistory(Array(path.dropLast())) }
                    }
                    if let path = historyPath, let next = nextHistory {
                        Button("Older") { changeHistory(path + [next]) }
                    }
                }
                .disabled(!operations.pending.isEmpty)
                if loaded && events.isEmpty {
                    Section { Text("No events on this page.").foregroundStyle(.secondary) }
                }
                ForEach(events, id: \.id) { event in
                    Section {
                        HStack {
                            Text(event.title ?? "")
                                .font(.subheadline.weight(.semibold))
                            Spacer()
                            if event.createdById == viewerId || canManage {
                                Button { toDelete = event } label: { Image(systemName: "xmark").foregroundStyle(.red) }
                                    .accessibilityLabel("Delete event")
                                    .buttonStyle(.borderless)
                            }
                        }
                        if let location = event.location, !location.isEmpty {
                            Label(location, systemImage: "mappin").font(.caption).foregroundStyle(.secondary)
                        }
                        Text(Self.formatTime(event.startsAt)).font(.caption).foregroundStyle(.secondary)
                        HStack(spacing: 6) {
                            ForEach(PulseWave7Logic.rsvpStatuses, id: \.self) { status in
                                let selected = event.myStatus == status
                                Button {
                                    operations.run(key: event.id, operation: { await onRsvp(event.id, status) })
                                } label: {
                                    Text("\(Self.statusLabel(status)) \(Self.count(event, status))")
                                        .font(.caption)
                                        .padding(.horizontal, 8)
                                        .frame(minHeight: 44)
                                        .background(
                                            selected ? rsvpAccent.opacity(0.18) : PulseTheme.chipFill,
                                            in: Capsule(),
                                        )
                                        .foregroundStyle(selected ? rsvpAccent : PulseTheme.textSecondary)
                                }
                                .buttonStyle(.plain)
                                .accessibilityAddTraits(selected ? .isSelected : [])
                            }
                        }
                        let checkedIn = event.rsvps?.contains(where: { $0.userId == viewerId && $0.checkedInAt != nil }) == true
                        if checkedIn {
                            Label("Checked in", systemImage: "checkmark.circle")
                        } else if let my = event.myStatus, my != "no", inWindow(event) {
                            Button(event.id.hasPrefix("ge_") ? "Check in" : "Check in · +15 XP") {
                                operations.run(key: event.id, operation: { await onCheckin(event.id) })
                            }
                            .buttonStyle(.borderedProminent)
                        }
                    }
                    .disabled(operations.pending.contains(event.id))
                }
            }
            .confirmationDialog("Delete this event?", isPresented: Binding(
                get: { toDelete != nil }, set: { if !$0 { toDelete = nil } }
            ), presenting: toDelete) { event in
                Button("Delete event", role: .destructive) {
                    guard events.contains(where: { $0.id == event.id }) else { return }
                    operations.run(key: event.id, operation: { await onDelete(event.id) })
                }
                Button("Cancel", role: .cancel) { toDelete = nil }
            } message: { event in
                Text(event.title ?? "This event")
            }
            .modifier(Wave7SeasonalToolChrome())
            .navigationTitle("Events")
            .navigationBarTitleDisplayMode(.inline)
            .onDisappear { operations.stop() }
            .task(id: operations.settledRevision) {
                if operations.settledRevision > 0 { await refresh() }
            }
            .task(id: historyPath) {
                while !Task.isCancelled {
                    await refresh()
                    do { try await Task.sleep(nanoseconds: 4_000_000_000) } catch { return }
                }
            }
        }
    }

    private func inWindow(_ event: WireGroupEvent) -> Bool {
        guard let iso = event.startsAt, let ms = Wave7RoomActions.epochMs(from: iso) else { return false }
        return PulseWave7Logic.checkinWindowOpen(startsAtEpochMs: ms, nowEpochMs: Int64(Date().timeIntervalSince1970) * 1000)
    }

    nonisolated static func statusLabel(_ s: String) -> String {
        switch s {
        case "going": return "Going"
        case "maybe": return "Maybe"
        default: return "Can't"
        }
    }

    nonisolated static func count(_ event: WireGroupEvent, _ status: String) -> Int {
        switch status {
        case "going": return event.counts?.going ?? 0
        case "maybe": return event.counts?.maybe ?? 0
        default: return event.counts?.no ?? 0
        }
    }

    /// "YYYY-MM-DD HH:mm" (local) or ISO → UTC ISO-8601 wire form.
    nonisolated static func parseDate(_ text: String) -> String? {
        PulseWave7Logic.parseEventStart(text)
    }

    nonisolated static func formatTime(_ iso: String?) -> String {
        guard let iso, let ms = Wave7RoomActions.epochMs(from: iso) else { return "time TBD" }
        let d = Date(timeIntervalSince1970: TimeInterval(ms) / 1000)
        let f = DateFormatter()
        f.dateFormat = "EEE, MMM d · HH:mm"
        return f.string(from: d)
    }
}

// MARK: - Reminders (F-RO-06)

struct Wave7RemindersSheet: View {
    let loadReminders: () async -> [WireReminderItem]?
    let onCreate: (String, String, WireChatMessage?) async -> Bool
    let onResolve: (String) -> Void
    let onDelete: (String) -> Void
    // R7 - web reminders-sheet.tsx:337-343 parity: rows anchored to a message
    // offer a jump ("View", the web's action label) - same room jumps +
    // flashes; other rooms navigate there.
    let onJump: (WireReminderItem) -> Void
    let anchored: WireChatMessage?
    @Environment(\.dismiss) private var dismiss
    @Environment(\.pulseBotanicalTheme) private var botanicalTheme
    @Environment(\.colorScheme) private var systemScheme

    private var seasonal: Bool { botanicalTheme.seasonalAppearance != nil }
    private var rowFill: Color? { seasonal ? PulseTheme.emberChrome : nil }
    private var accent: Color { seasonal ? PulseTheme.emberGlowTop : PulseTheme.color(named: "emerald") }
    private var dueInk: Color { seasonal ? PulseTheme.amber : PulseTheme.color(named: "emerald") }

    @State private var items: [WireReminderItem] = []
    @State private var note = ""
    @State private var whenText = ""
    @State private var creating = false
    @State private var loaded = false
    @State private var loadFailed = false
    @State private var error: String?

    var body: some View {
        NavigationStack {
            Form {
                Section {
                    TextField(anchored != nil ? "Note (anchored to a message)" : "Note", text: $note)
                        .listRowBackground(rowFill)
                    TextField("When - \"in 30m\", \"tomorrow\", \"2026-01-20 09:00\"", text: $whenText)
                        .listRowBackground(rowFill)
                    if let error {
                        Text(error).font(.footnote).foregroundStyle(.red).listRowBackground(rowFill)
                    }
                    Button(creating ? "Setting reminder…" : "Set reminder") {
                        let nowMs = Int64(Date().timeIntervalSince1970) * 1000
                        let parsed = PulseWave7Logic.parseReminderTime(whenText, nowEpochMs: nowMs)
                        var resolvedIso: String?
                        if let parsed {
                            resolvedIso = Self.iso(fromMs: parsed)
                        }
                        if resolvedIso == nil {
                            resolvedIso = Self.parseIsoLoose(whenText)
                        }
                        let finalNote = note.trimmingCharacters(in: .whitespacesAndNewlines)
                        if resolvedIso == nil {
                            error = "No sane time found - try \"in 30m\", \"tomorrow\" or an exact date."
                        } else if finalNote.isEmpty {
                            error = "Note can't be empty."
                        } else {
                            error = nil
                            let submittedNote = note
                            let submittedWhen = whenText
                            let submittedAnchor = anchored
                            let iso = resolvedIso ?? ""
                            creating = true
                            Task { @MainActor in
                                defer { creating = false }
                                if await onCreate(finalNote, iso, submittedAnchor) {
                                    if note == submittedNote && whenText == submittedWhen {
                                        note = ""; whenText = ""
                                    }
                                } else {
                                    error = "Could not set the reminder. Your input has been kept."
                                }
                            }
                        }
                    }
                    .disabled(creating)
                    .listRowBackground(rowFill)
                } footer: {
                    Text("Local alerts require notification permission. Server changes are confirmed when online.")
                }
                if loadFailed {
                    Section { Text("Could not refresh reminders. Showing the last available list.").foregroundStyle(.red).listRowBackground(rowFill) }
                } else if !loaded {
                    Section { ProgressView("Loading reminders…").listRowBackground(rowFill) }
                } else if items.isEmpty {
                    Section { Text("No reminders yet.").foregroundStyle(.secondary).listRowBackground(rowFill) }
                }
                ForEach(items, id: \.id) { item in
                    Section {
                        HStack {
                            VStack(alignment: .leading, spacing: 2) {
                                Text(item.note?.isEmpty == false ? item.note! : "Reminder")
                                    .font(.subheadline)
                                    .lineLimit(1)
                                Text(subtitle(item))
                                    .font(.caption)
                                    .foregroundStyle(isDue(item) ? dueInk : Color.secondary)
                            }
                            Spacer()
                            if item.messageId != nil, item.firedAt == nil {
                                // R7 - "View" = the web's jump action label
                                // (due-toast :231); fired rows stay inert
                                // exactly like web `disabled={fired}`.
                                Button { onJump(item) } label: { Text("View").foregroundStyle(accent) }
                                    .buttonStyle(.borderless)
                            }
                            if item.firedAt == nil {
                                Button { onResolve(item.id) } label: { Image(systemName: "checkmark").foregroundStyle(accent) }
                                    .buttonStyle(.borderless)
                                    .accessibilityLabel("Mark reminder handled")
                            }
                            Button(role: .destructive) { onDelete(item.id) } label: { Image(systemName: "xmark").foregroundStyle(.red) }
                                .buttonStyle(.borderless)
                                .accessibilityLabel("Delete reminder")
                        }
                        .listRowBackground(rowFill)
                    }
                }
            }
            .scrollContentBackground(seasonal ? .hidden : .automatic)
            .background {
                if seasonal { PulseSeasonalBackdrop().ignoresSafeArea() }
            }
            .navigationTitle("Reminders")
            .navigationBarTitleDisplayMode(.inline)
            .task {
                while !Task.isCancelled {
                    let list = await loadReminders()
                    guard !Task.isCancelled else { break }
                    if let list { items = list; loaded = true; loadFailed = false }
                    else { loadFailed = true }
                    do { try await Task.sleep(nanoseconds: 5_000_000_000) } catch { break }
                }
            }
        }
        .environment(\.colorScheme, seasonal ? .dark : systemScheme)
        .tint(accent)
    }

    private func isDue(_ item: WireReminderItem) -> Bool {
        guard item.firedAt == nil, let iso = item.remindAt, let ms = Wave7RoomActions.epochMs(from: iso) else { return false }
        return ms <= Int64(Date().timeIntervalSince1970) * 1000
    }

    private func subtitle(_ item: WireReminderItem) -> String {
        let time = Wave7EventsSheet.formatTime(item.remindAt)
        let due = isDue(item) ? "DUE NOW - " : ""
        let room: String
        if let name = item.conversation?.name, !name.isEmpty {
            room = " · \(name)"
        } else {
            room = ""
        }
        return due + time + room
    }

    static func iso(fromMs ms: Int64) -> String {
        ISO8601DateFormatter().string(from: Date(timeIntervalSince1970: TimeInterval(ms) / 1000))
    }

    /// Loose absolute parse for the sheet ("2026-01-20 09:00" / "2026-01-20" / ISO).
    static func parseIsoLoose(_ text: String) -> String? {
        PulseWave7Logic.parseEventStart(text)
    }

}

// MARK: - Leaderboard (F-RO-09)

struct Wave7LeaderboardSheet: View {
    let loadRoom: () async -> WireLeaderboardPage?
    let loadGlobal: () async -> WireLeaderboardPage?
    @Environment(\.dismiss) private var dismiss

    @Environment(\.pulseBotanicalTheme) private var botanicalTheme
    @State private var scopeGlobal = false
    @State private var resultScope: Bool?
    @State private var loading = true
    @State private var loadFailed = false
    @State private var reload = 0
    @State private var rows: [WireLeaderboardRow] = []

    private var rankAccent: Color {
        botanicalTheme.seasonalAppearance == nil ? PulseTheme.accent : PulseTheme.emberGlowTop
    }

    var body: some View {
        NavigationStack {
            List {
                Section {
                    Button(scopeGlobal ? "This room" : "Global") { scopeGlobal.toggle() }
                }
                if loading || resultScope != scopeGlobal {
                    Section { ProgressView("Loading standings…").tint(rankAccent) }
                } else if loadFailed {
                    Section {
                        Text("Could not load standings.").foregroundStyle(PulseTheme.textSecondary)
                        Button("Retry") { loading = true; reload += 1 }
                    }
                } else if rows.isEmpty {
                    Section { Text("No standings yet.").foregroundStyle(PulseTheme.textSecondary) }
                }
                ForEach(Array(((loading || resultScope != scopeGlobal) ? [] : rows).enumerated()), id: \.offset) { i, row in
                    HStack {
                        Text("#\(i + 1)")
                            .font(.subheadline.weight(.bold))
                            .foregroundStyle(rankAccent)
                            .frame(width: 40, alignment: .leading)
                        Text(row.name ?? "")
                            .lineLimit(1)
                        Spacer()
                        Text("\(row.tournamentPoints ?? 0)p · \(row.gameWins ?? 0)W · \(row.xp ?? 0) XP")
                            .font(.caption)
                            .foregroundStyle(.secondary)
                    }
                }
            }
            .modifier(Wave7SeasonalToolChrome())
            .navigationTitle("Leaderboard")
            .navigationBarTitleDisplayMode(.inline)
            .task(id: "\(scopeGlobal):\(reload)") {
                let requestedScope = scopeGlobal
                loading = true
                let page = await (requestedScope ? loadGlobal() : loadRoom())
                guard !Task.isCancelled, requestedScope == scopeGlobal else { return }
                rows = page?.rows ?? []
                loadFailed = page == nil
                resultScope = requestedScope
                loading = false
            }
        }
    }
}
