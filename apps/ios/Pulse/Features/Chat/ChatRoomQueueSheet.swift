import SwiftUI
import Combine

struct ChatRoomQueueReview: Identifiable {
    let id = UUID()
    let scope: ReviewedRoomMediaScope
}

/// Only the room's type/time/state stamps appear by default; neither a message
/// body nor a raw server rejection belongs in the composer or in this list.
struct ChatRoomQueueSheet: View {
    @ObservedObject var session: PulseSession
    let review: ChatRoomQueueReview
    @Environment(\.scenePhase) private var scene
    @Environment(\.dismiss) private var dismiss
    @State private var stamps: [RoomQueueStamp]?
    @State private var observation: AnyCancellable?
    @State private var watch = UUID()
    @State private var failed = false
    @State private var limit = 40
    @State private var original: OutboxRow?
    @State private var notice: String?
    @State private var manageAllChats = false

    private var current: PulseStore? {
        guard scene == .active, session.isForeground else { return nil }
        return review.scope.currentStore(session, requireVisible: true)
    }

    var body: some View {
        NavigationStack {
            ScrollView {
                LazyVStack(alignment: .leading, spacing: 10) {
                    if current != nil {
                        if let notice { Text(notice).font(.footnote.weight(.semibold)) }
                        if failed {
                            Text("Couldn’t check this chat’s saved sends.").font(.body)
                            Button("Check again", action: subscribe).frame(minHeight: 44)
                        } else if let stamps {
                            if stamps.isEmpty {
                                Label("No sends waiting in this chat", systemImage: "tray").font(.headline)
                                Text("Messages kept on this device for this chat appear here.").font(.subheadline).foregroundStyle(.secondary)
                            } else {
                                ForEach(stamps) { row in stampRow(row) }
                                if stamps.count == limit {
                                    if limit < 200 {
                                        Button("Show more") { limit = min(200, limit + 40); subscribe() }.frame(minHeight: 44)
                                    } else {
                                        Text("Showing the first 200 saved sends.").font(.footnote).foregroundStyle(.secondary)
                                    }
                                }
                            }
                        } else { ProgressView("Checking saved sends…") }
                        Divider().padding(.vertical, 4)
                        Button("Manage drafts and outbox for all chats") {
                            guard current != nil else { return }
                            original = nil; manageAllChats = true
                        }.frame(minHeight: 44)
                    }
                }.padding()
            }
            .navigationTitle("Outbox for this chat").navigationBarTitleDisplayMode(.inline)
            .toolbar { ToolbarItem(placement: .topBarTrailing) { Button("Done") { dismiss() } } }
        }
        .presentationDetents([.medium, .large]).presentationDragIndicator(.visible)
        .onAppear(perform: subscribe)
        .onDisappear(perform: clear)
        .onChange(of: scene) { _, phase in
            if phase == .active { subscribe() } else { clear(); dismiss() }
        }
        .onChange(of: session.sessionGeneration) { _, _ in clear(); dismiss() }
        .onChange(of: session.activeRoomId) { _, _ in if current == nil { clear(); dismiss() } }
        .sheet(isPresented: $manageAllChats) {
            if current != nil { DraftsOutboxManagerView(session: session).id(session.sessionGeneration) }
        }
    }

    private func stampRow(_ stamp: RoomQueueStamp) -> some View {
        VStack(alignment: .leading, spacing: 6) {
            HStack(spacing: 8) {
                (stamp.rejected ? ChatInk.failed : ChatInk.pending).glyph(16)
                Text(stamp.title).font(.headline)
                Spacer(minLength: 4)
                if let time = PulseFormat.date(stamp.createdAt) {
                    Text(time.formatted(date: .abbreviated, time: .shortened)).font(.caption).foregroundStyle(.secondary)
                }
            }
            Text(stamp.rejected ? "Not sent · saved on this device" : "Waiting to send")
                .font(.subheadline).foregroundStyle(.secondary)
            if let reviewed = original, matches(stamp, reviewed) {
                // Opt-in preview of the original ordinary text. No protected
                // envelope, filename, mask, reply, or raw error is displayed here.
                Text(verbatim: reviewed.content).font(.body).privacySensitive().fixedSize(horizontal: false, vertical: true)
                Button("Queue original message again") {
                    guard let store = current, original == reviewed,
                          let fresh = try? store.rejectedOutboxRow(stamp.clientId, room: review.scope.room),
                          fresh == reviewed, matches(stamp, fresh) else {
                        original = nil; notice = "That saved send changed. Review it again."; return
                    }
                    original = nil
                    let accepted = session.retryOutbox(clientId: fresh.clientId, conversationId: review.scope.room, expected: fresh)
                    notice = accepted ? "Original message queued for retry." : "Couldn’t requeue that message. Check its current state."
                }.frame(minHeight: 44)
                Button("Keep without retrying") { original = nil }.frame(minHeight: 44)
            } else if stamp.plainReview {
                Button("Review original message") {
                    guard let store = current, let fresh = try? store.rejectedOutboxRow(stamp.clientId, room: review.scope.room),
                          matches(stamp,fresh) else { notice = "That saved send changed. Check its current state."; return }
                    original = fresh; notice = nil
                }.frame(minHeight: 44)
            }
        }.padding(12).frame(maxWidth: .infinity, alignment: .leading)
            .background(.secondary.opacity(0.09), in: RoundedRectangle(cornerRadius: 16, style: .continuous))
    }

    private func matches(_ stamp: RoomQueueStamp, _ row: OutboxRow) -> Bool {
        stamp.rejected && stamp.plainReview && row.failureReason != nil && row.kind == "text" &&
            RoomQueueStamp.plainEnvelope(row.payloadJson) && row.clientId == stamp.clientId && row.id == stamp.id &&
            row.createdAt == stamp.createdAt && row.conversationId == review.scope.room
    }

    private func clear() {
        watch = UUID(); observation?.cancel(); observation = nil
        stamps = nil; original = nil; notice = nil; failed = false; manageAllChats = false
    }

    private func subscribe() {
        clear()
        guard let store = current else { return }
        let ticket = watch
        observation = store.observeRoomQueuePage(review.scope.room, limit: limit)
            .removeDuplicates().receive(on: DispatchQueue.main)
            .sink(receiveCompletion: { completion in
                guard ticket == watch, current === store else { return }
                if case .failure = completion { failed = true; stamps = nil; original = nil }
            }, receiveValue: { rows in
                guard ticket == watch, current === store else { return }
                stamps = rows
                if let reviewed = original, !rows.contains(where: { matches($0, reviewed) }) { original = nil }
            })
    }
}
