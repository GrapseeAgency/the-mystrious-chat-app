import SwiftUI
import UIKit
import Combine
import PhotosUI
import UniformTypeIdentifiers
import CryptoKit
import ImageIO
import AVFoundation

fileprivate struct RoomMaskSealCue: Equatable {
    let sealed: Bool
    let startedAt: ContinuousClock.Instant
    let expiresAt: ContinuousClock.Instant
}

private struct RoomMaskSealArtwork: View {
    let sealed: Bool
    let cue: RoomMaskSealCue?
    @Environment(\.scenePhase) private var phase
    @Environment(\.pulseAnimationIntensity) private var intensity
    @Environment(\.accessibilityReduceMotion) private var reduced
    @State private var suppressed: RoomMaskSealCue?

    private var motion: Bool { phase == .active && intensity != .still && !reduced && !PulseMotion.reduceMotion }

    var body: some View {
        let live = motion && cue != nil && cue != suppressed
        TimelineView(.animation(minimumInterval: 1.0 / 30, paused: !live)) { _ in
            let clock = ContinuousClock()
            let limit = Duration.milliseconds(intensity == .gentle ? 360 : 580)
            let t = live ? cue.map { min(1, max(0, $0.startedAt.duration(to: clock.now) / limit)) } ?? 1 : 1
            let p = 1 - pow(1 - t, 2)
            Canvas { context, size in
                let u = min(size.width / 24, size.height / 22)
                let c = CGPoint(x: size.width / 2, y: size.height / 2)
                let ink = Color(red: 0.72, green: 0.65, blue: 0.92)
                let gap: CGFloat = sealed ? 1 : 3.2
                let slide: CGFloat = intensity == .gentle ? 0 : CGFloat(1 - p) * (sealed ? 2.2 : -2.2)
                let gloss = 1 - abs(2 * p - 1)
                for side in [CGFloat(-1), 1] {
                    func q(_ x: CGFloat, _ y: CGFloat) -> CGPoint {
                        CGPoint(x: c.x + side * (x + gap + slide) * u, y: c.y + (y - 11) * u)
                    }
                    var plate = Path()
                    plate.move(to: q(0, 9))
                    for edge in [q(6.3, 5), q(7.4, 11), q(4.7, 15.6), q(0.8, 13.7)] { plate.addLine(to: edge) }
                    plate.closeSubpath()
                    context.fill(plate, with: .color(ink.opacity(sealed ? 0.29 : 0.15)))
                    context.stroke(plate, with: .color(ink.opacity(0.84)), lineWidth: 0.9)
                    var slot = Path()
                    slot.move(to: q(2.5, 10.6)); slot.addLine(to: q(5.3, 10))
                    context.stroke(slot, with: .color(ink), style: StrokeStyle(lineWidth: 1, lineCap: .round))
                    if gloss > 0 {
                        var highlight = Path()
                        highlight.move(to: q(0, 9)); highlight.addLine(to: q(6.3, 5))
                        context.stroke(highlight, with: .color(.white.opacity(0.66 * gloss)), lineWidth: 1.1)
                    }
                }
            }
        }
        .onChange(of: motion) { _, allowed in if !allowed { suppressed = cue } }
        .onChange(of: intensity) { _, _ in suppressed = cue }
        .onChange(of: cue) { _, current in if !motion { suppressed = current } }
        .onAppear { if !motion { suppressed = cue } }
        .allowsHitTesting(false)
    }
}

/// Chat room - native rebuild of the web conversation surface. Same outcome:
/// emerald gradient bubbles for the viewer, material bubbles for others,
/// reply quotes, grouped reaction chips, voice waveform chips, read state,
/// live typing with drifting dots. Apple mechanics: ScrollViewReader anchor,
/// contextMenu reactions, FocusState composer, socket-driven updates.
/// Wave 8 - the room consumes the server-synced PulsePrefs blob: the
/// wallpaper wash background, the bubble corner token (md/lg/pill) and the
/// row density spacing.
struct ChatRoomView: View {
    let conversation: WireConversationSummary
    @ObservedObject var session: PulseSession
    @ObservedObject var prefs: PulsePrefs
    /// Global-search jump - the room scrolls to + flashes this message after
    /// its initial load (bounded history expansion if it sits out of window).
    var jumpMessageId: String? = nil
    let readVisitID: UUID
    var openMaskControls = false
    var onLeft: () -> Void

    @State private var viewModel: RoomViewModel?
    @Environment(\.accessibilityReduceMotion) private var reduceMotion

    var body: some View {
        Group {
            if let viewModel {
                RoomContent(
                    conversation: conversation,
                    session: session,
                    prefs: prefs,
                    viewModel: viewModel,
                    readVisitID: readVisitID,
                    openMaskControls:openMaskControls,
                    onLeft: onLeft,
                )
            } else {
                ProgressView().frame(maxWidth: .infinity, maxHeight: .infinity)
            }
        }
        .background(PulseReadPresentationAnchor(session: session, owner: readVisitID))
        .navigationTitle(roomTitle)
        .navigationBarTitleDisplayMode(.inline)
        .toolbar(.hidden, for: .navigationBar)
        .onAppear {
            #if DEBUG && targetEnvironment(simulator)
            PulseReferenceFixture.traceRoom(.destinationAppear)
            #endif
            session.showRoomReadVisit(conversationId: conversation.id, entryID: readVisitID)
            if viewModel == nil {
                viewModel = RoomViewModel(conversation: conversation, session: session,
                    initialJumpMessageId: jumpMessageId, readVisitID: readVisitID)
            }
            viewModel?.updateReadBoundary()
            viewModel?.requestRefresh(session: session)
            // 3-d - the group-call engine tracks the OPEN room: this drives
            // the 20s ongoing-call probe + the 'Ongoing group call' banner
            // (web useGroupCallSession options.conversationId parity). Groups
            // only - DMs never host group calls.
            session.groupCallEngine?.setActiveConversation(conversation.isGroup ? conversation.id : nil)
        }
        .onDisappear {
            #if DEBUG && targetEnvironment(simulator)
            PulseReferenceFixture.traceRoom(.destinationDisappear)
            #endif
            // The destination keeps its measured viewport while temporarily
            // covered. Only its owned session visibility is suspended.
            guard session.hideRoomReadVisit(conversationId: conversation.id, entryID: readVisitID) else { return }
            // 3-d - room closed: the probe + banner stand down for THIS room
            // (the engine keeps an in-flight call alive regardless).
            if conversation.isGroup,
               session.groupCallEngine?.activeConversationId == conversation.id {
                session.groupCallEngine?.setActiveConversation(nil)
            }
        }
    }

    private var roomTitle: String {
        conversation.name
            ?? conversation.members.first(where: { $0.id != session.viewer?.id })?.name
            ?? conversation.members.first?.name
            ?? "Conversation"
    }
}

/// R30-c - the unread divider (web chat-room.tsx:4418-4434 parity):
/// emerald hairlines around a tracking-widest UNREAD capsule.
struct UnreadDividerRow: View {
    @Environment(\.pulseBotanicalTheme) private var theme
    private var accent: Color { theme.usesSeasonalChatChrome ? PulseTheme.emberGlowTop : PulseSoftSurface.accent }

    var body: some View {
        HStack(spacing: 8) {
            Rectangle()
                .fill(accent.opacity(0.33))
                .frame(height: 1)
            Text("UNREAD")
                .font(.caption2.weight(.semibold))
                .kerning(1.6)
                .foregroundStyle(accent)
                .padding(.horizontal, 8)
                .padding(.vertical, 2)
                .background(PulseSoftSurface.control, in: RoundedRectangle(cornerRadius: 6))
            Rectangle()
                .fill(accent.opacity(0.33))
                .frame(height: 1)
        }
        .accessibilityElement(children: .ignore)
        .accessibilityLabel("Unread messages")
    }
}

/// A presentation-only stack for consecutive ordinary photos from one sender.
func roomPhotoStacks(
    _ messages: [WireChatMessage], excluded: Set<String>, unreadRow: Int?,
    replyCount: (WireChatMessage) -> Int
) -> [String: [WireChatMessage]] {
    var stacks: [String: [WireChatMessage]] = [:]
    var run: [WireChatMessage] = []
    func flush() {
        if run.count > 1 && !run.contains(where: { excluded.contains($0.id) }) {
            for photo in run { stacks[photo.id] = run }
        }
        run.removeAll(keepingCapacity: true)
    }
    for (index, message) in messages.enumerated() {
        if index == unreadRow { flush() }
        guard message.kind == "image",
              let path = message.imagePath, !path.isEmpty, AnuxeveGIF.uploadPath(path) == nil,
              !message.id.hasPrefix("local_"), message.viewOnce != true, message.deletedAt == nil,
              message.anon != true, message.mask == nil, message.allowsDetachedInteractionBody,
              message.expiresAt == nil, message.replyTo == nil, message.parentId == nil,
              message.pinnedAt == nil, replyCount(message) == 0,
              message.content.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty,
              let date = PulseFormat.date(message.createdAt) else {
            flush()
            continue
        }
        if let previous = run.last, let previousDate = PulseFormat.date(previous.createdAt),
           previous.conversationId != message.conversationId || previous.senderId != message.senderId ||
           previous.topicId != message.topicId ||
           !Calendar.current.isDate(previousDate, inSameDayAs: date) ||
           !(0.0...90.0).contains(date.timeIntervalSince(previousDate)) || run.count == 12 {
            flush()
        }
        run.append(message)
    }
    flush()
    return stacks
}

/// Folding is a property of a complete photo run. A jump or expansion must
/// never leave a smaller, misleading partial album on either side of a photo.
struct RoomPhotoStackPlan {
    var folded: [String: [WireChatMessage]] = [:]
    var openHeads: [String: [WireChatMessage]] = [:]

    init(stacks: [String: [WireChatMessage]], expanded: Set<String>, targets: Set<String>) {
        for (head, photos) in stacks where photos.first?.id == head {
            let ids = Set(photos.map(\.id))
            if !targets.isDisjoint(with: ids) { continue } // keep the active jump independently addressable
            if !expanded.isDisjoint(with: ids) { openHeads[head] = photos }
            else { for id in ids { folded[id] = photos } }
        }
    }
}

private struct RoomPhotoStack: View {
    let photos: [WireChatMessage]
    let mine: Bool
    @ObservedObject var session: PulseSession
    let onExpand: () -> Void
    @State private var drawn: Set<String> = []
    @Environment(\.chatPhotoEnvironment) private var settings
    @Environment(\.pulseBotanicalTheme) private var theme

    var body: some View {
        let reactions = reactionCounts
        Button(action: onExpand) {
            VStack(alignment: .trailing, spacing: 2) {
                GeometryReader { geometry in
                    let w = geometry.size.width
                    ZStack {
                        ForEach(Array(photos.prefix(3).enumerated().reversed()), id: \.element.id) { index, photo in
                            card(photo, index: index, width: w * (photos.count == 2 ? 0.53 : 0.45))
                                .position(x: w * (photos.count == 2 ? (index == 0 ? 0.62 : 0.34)
                                                  : (index == 0 ? 0.50 : index == 1 ? 0.25 : 0.75)),
                                          y: geometry.size.height * (index == 0 ? 0.44 : 0.57))
                        }
                    }
                }
                .aspectRatio(ChatMeasure.album.width / ChatMeasure.album.height, contentMode: .fit)
                .frame(maxWidth: photos.count == 2 ? 212 : ChatMeasure.album.width)
                if !reactions.isEmpty {
                    HStack(spacing: 3) {
                        ForEach(Array(reactions.prefix(3)), id: \.reaction) { item in
                            Label("\(item.count)", systemImage: item.reaction.symbolName)
                                .foregroundStyle(theme.usesSeasonalChatChrome ? PulseTheme.emberGlowTop : PulseSoftSurface.accent)
                                .padding(.horizontal, 6).padding(.vertical, 3)
                                .background(theme.usesSeasonalChatChrome ? PulseTheme.emberChrome : PulseSoftSurface.panel,
                                    in: RoundedRectangle(cornerRadius: 7))
                        }
                        let remaining = reactions.dropFirst(3).reduce(0) { $0 + $1.count }
                        if remaining > 0 { Text("+\(remaining)") }
                    }
                    .font(.caption2)
                }
            }
            .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
        .accessibilityLabel(reactions.isEmpty ? "\(photos.count) shared photos"
            : "\(photos.count) shared photos, \(reactions.reduce(0) { $0 + $1.count }) reactions")
        .accessibilityValue("\(drawn.count) thumbnails loaded")
        .accessibilityHint("Expands the photos in the conversation")
        .accessibilityIdentifier("native-chat-album")
        .frame(maxWidth: .infinity, alignment: mine ? .trailing : .leading)
    }

    private struct ReactionCount {
        let reaction: PulseReactionId
        let count: Int
    }

    private var reactionCounts: [ReactionCount] {
        var counts: [PulseReactionId: Int] = [:]
        for photo in photos {
            for group in PulseReactionId.groups(photo.reactions) {
                counts[PulseReactionId.normalize(group.emoji), default: 0] += group.count
            }
        }
        return PulseReactionId.allCases.compactMap { id in
            counts[id].map { ReactionCount(reaction: id, count: $0) }
        }
    }

    private func card(_ photo: WireChatMessage, index: Int, width: CGFloat) -> some View {
        let restricted = settings.policy == .unmetered
        let height: CGFloat = width * (index == 0 ? 1.36 : 1.26)
        let shape = RoundedRectangle(cornerRadius: 11, style: .continuous)
        return ZStack(alignment: .bottom) {
            shape.fill(theme.usesSeasonalChatChrome ? PulseTheme.emberChrome : PulseSoftSurface.panel)
                .overlay { ChatInk.photo.glyph(18).foregroundStyle(.secondary) }
            if settings.session != nil && (settings.policy == .any || (restricted && settings.path.eligible)) {
                ReviewedChatPhoto(session: session, message: photo,
                    load: ChatPhotoLoad(requireUnmetered: restricted, onFailure: {})) { image in
                    Image(uiImage: image).resizable().scaledToFill()
                        .frame(width: width, height: height).clipped()
                        .onAppear { drawn.insert(photo.id) }
                        .onDisappear { drawn.remove(photo.id) }
                } placeholder: {
                    Color.clear
                }
                .id(restricted ? settings.path.revision : nil)
            }
            if index == 0 {
                Text(photos.count == 2 ? "+1 photo" : "+\(photos.count - 1) photos")
                    .font(.caption2.weight(.semibold)).foregroundStyle(.white)
                    .padding(.horizontal, 7).padding(.vertical, 4)
                    .background(.black.opacity(0.62), in: Capsule())
                    .padding(.bottom, 6)
            }
        }
        .frame(width: width, height: height)
        .clipShape(shape)
        .overlay { shape.strokeBorder(.white.opacity(0.16), lineWidth: 1) }
        .rotationEffect(.degrees(index == 1 ? -8 : index == 2 ? 8 : 0))
        .shadow(color: .black.opacity(0.15), radius: index == 0 ? 3 : 1, y: 2)
        .accessibilityHidden(true)
    }
}

/// One river row - day chip + bubble + context menu + pagination trigger.
/// Extracted from RoomContent so the Swift type-checker sees a bounded
/// expression (Wave 1 row carries media/thread/flash wiring).
private struct RoomMessageRow: View {
    let index: Int
    let previous: WireChatMessage?
    let message: WireChatMessage
    @ObservedObject var session: PulseSession
    let conversation: WireConversationSummary
    @ObservedObject var viewModel: RoomViewModel
    let colorOf: (String) -> Color
    /// Wave 8 - prefs bubble corner token (md/lg/pill).
    let bubbleRadius: PulseBubbleRadius
    /// R30-c - the tap-time unread divider sits right above this row.
    let showUnreadDivider: Bool
    // Geometry is decided before row creation. Row identity remains the
    // server/optimistic ID used by scroll and signed read visibility.
    let cluster: PulseCluster.Flags
    let clusterTighten: CGFloat
    let clusterLead: CGFloat
    let viewportWidth: CGFloat
    let collapseAlbumCount: Int?
    let onCollapseAlbum: () -> Void
    let deliveryCue:RoomMotionCue?
    let onDelete:(WireChatMessage)->Void
    let onOpenImage: (WireChatMessage) -> Void
    let onOpenThread: (WireChatMessage) -> Void
    let onForward: (WireChatMessage) -> Void
    let onInfo: (WireChatMessage) -> Void
    /// Reveal only after the server grants this tap one-time access.
    let onViewOnce: (WireChatMessage) -> Void
    // ── Wave 7 - rich-object cards + message actions ──
    let wave7: Wave7RoomActions
    // R3-A item 7 - roster names drive the @mention chips in bubble bodies.
    let memberNames: [String]
    // R3-A item 4 - tap a reaction chip → who-reacted roster sheet.
    let onWhoReacted: (WireChatMessage, String) -> Void

    var body: some View {
        Group {
            // Anchor at the exact first-unread identity from the entry snapshot;
            // timestamp ties and unseen gaps must not move the divider.
            if showUnreadDivider {
                UnreadDividerRow()
                    .padding(.vertical, 4)
            }
            // Day chip when the calendar day changes between rows.
            if index == 0 || PulseFormat.dayLabel(previous?.createdAt) != PulseFormat.dayLabel(message.createdAt) {
                CapsuleLabel(PulseFormat.dayLabel(message.createdAt))
                    .padding(.vertical, 4)
            }
            if let count = collapseAlbumCount {
                Button(action: onCollapseAlbum) {
                    ChatSheetActionLabel(title: "Collapse \(count) photos", mark: .photo)
                }
                .buttonStyle(.plain)
                .accessibilityHint("Returns these photos to one album")
                .accessibilityIdentifier("native-chat-album-collapse")
                .frame(maxWidth: .infinity, alignment: message.senderId == session.viewer?.id ? .trailing : .leading)
            }
            bubble
            .modifier(RoomDeliveryInk(cue:deliveryCue))
            // Tight internal gap, a breath between authors. Day and unread
            // separators are siblings, so they never absorb this adjustment.
            .padding(.top, cluster.head ? clusterLead : -clusterTighten)
            .contextMenu { contextMenu } preview: {
                // Do not mount another media/voice/interactive message tree in
                // UIKit’s detached preview. Keep identity and contents in the room.
                Label("Message actions", image: ChatInk.message.asset)
                    .font(.subheadline.weight(.medium))
                    .padding(.horizontal, 16).padding(.vertical, 12)
                    .foregroundStyle(menuTheme.usesSeasonalChatChrome ? PulseTheme.emberText : PulseSoftSurface.ink)
                    .background(menuTheme.usesSeasonalChatChrome ? PulseTheme.emberChrome : PulseSoftSurface.panel)
                    .allowsHitTesting(false)
                    .onAppear { session.setTransientReadObscured(contextMenuReadID, true) }
                    .onDisappear { session.setTransientReadObscured(contextMenuReadID, false) }
            }
            .onDisappear { session.setTransientReadObscured(contextMenuReadID, false) }
            .onAppear {
                // Oldest rendered row reaching the viewport = page older
                // history (the VM gates reentrancy/hasMore).
                if index == 0 {
                    viewModel.loadOlder(session: session)
                }
            }
        }
    }

    @State private var contextMenuReadID = UUID()
    @Environment(\.pulseBotanicalTheme) private var menuTheme

    private var bubble: some View {
    BubbleView(
        message: message,
        mine: message.senderId == session.viewer?.id,
        groupChat: conversation.isGroup,
        privateConversationID: conversation.isGroup || conversation.isSelf == true ? nil : conversation.id,
        viewerColor: { colorOf(message.senderId) },
        seen: viewModel.isSeen(message),
        seenLabel: viewModel.readLabel(message),
        flashing: viewModel.flashMessageId == message.id,
        replyCount: message.deletedAt != nil ? (viewModel.signedReplyCounts[message.id] ?? 0) : viewModel.replyCount(for: message),
        bubbleRadius: bubbleRadius,
        warmRoomChrome: true,
        roomMediaWidth: max(96, viewportWidth - (ChatMeasure.gutter * 2 + 52 + 26)),
        onOpenImage: onOpenImage,
        onOpenThread: onOpenThread,
        viewerId: session.viewer?.id,
        voicePlayback: viewModel.voicePlaybackDisplay,
        voiceRate: viewModel.voiceRate,
        onVoicePlayToggle: { viewModel.toggleVoicePlayback(message, session: session) },
        onVoiceRateCycle: { viewModel.cycleVoiceRate() },
        onTranscribe: { viewModel.transcribeVoice(message, session: session) },
        onVoiceSeek: { viewModel.seekVoicePlayback($0, message: message, session: session) },
        voiceLoading: viewModel.voiceLoadingId == message.id,
        onPollVote: { optionId in
            viewModel.updatePoll(message, optionID: optionId, session: session)
        },
        onPollClose: {
            viewModel.updatePoll(message, optionID: nil, session: session)
        },
        onViewOnceOpen: onViewOnce,
        wave7: wave7,
        memberNames: memberNames,
        onReactionChip: onWhoReacted,
        onDoubleTapHeart: {
            // R47 - double-tap bubble fires the heart quick reaction (web
            // chat-room.tsx:7265-7268 onDoubleClick parity). The SAME
            // react path the quick-reactions context menu uses; the
            // hearts burst rides the VM react path. R19-b: the react
            // body carries the stable registry id.
            viewModel.react(message, emoji: PulseReactionId.heart.rawValue, session: session)
        },
        isClusterHead: cluster.head,
        isClusterTail: cluster.tail,
        maskAuthorName: viewModel.ephemeralMaskAuthor(for: message, session: session),
        maskQuoteAuthorName: viewModel.ephemeralMaskQuoteAuthor(in: message, session: session),
        onSwipeReply: {
            // R7 - swipe past 28pt → the SAME reply path the context
            // menu "Reply" uses (web beginReply parity).
            viewModel.beginReply(to: message)
        },
        gifSession: session
    )
    }

    @ViewBuilder
    private var contextMenu: some View {
        if message.deletedAt != nil {
            if message.parentId == nil && (viewModel.signedReplyCounts[message.id] ?? 0) > 0 {
                Button { onOpenThread(message) } label: { Label("View replies", image: ChatInk.thread.asset) }
            } else {
                Text("This message was deleted")
            }
        } else if message.id.hasPrefix("local_") {
            Text("Waiting for message confirmation")
        } else {
            availableActions
        }
    }

    @ViewBuilder
    private var availableActions: some View {
        Menu {
            ForEach(PulseReactionId.allCases, id: \.self) { reaction in
                Button { viewModel.react(message, emoji: reaction.rawValue, session: session) } label: {
                    Label(reaction.label, systemImage: reaction.symbolName)
                }
            }
        } label: { Label("React", image: ChatInk.heart.asset) }
        Button {
            viewModel.beginReply(to: message)
        } label: {
            Label("Reply", image: ChatInk.reply.asset)
        }
        if message.parentId == nil {
            Button {
                onOpenThread(message)
            } label: {
                Label("Reply in thread", image: ChatInk.thread.asset)
            }
        }
        if message.senderId == session.viewer?.id && message.kind == "text" && message.deletedAt == nil {
            Button {
                viewModel.beginEdit(message)
            } label: {
                Label("Edit", image: ChatInk.edit.asset)
            }
        }
        Button {
            guard session.isForeground, session.activeRoomId == conversation.id,
                  let viewer = session.viewer?.id, let store = session.store,
                  let live = try? store.message(id: message.id),
                  live.conversationId == conversation.id, live.allowsDetachedInteractionBody,
                  PulseRemediationLogic.isAlive(live.expiresAt), live.viewOnce != true || live.senderId == viewer,
                  PulseForwardDelivery.matchesReviewedSource(message, live) else { return }
            PulseClipboard.copyText(live.content)
        } label: {
            Label("Copy", image: ChatInk.copy.asset)
        }.disabled(message.deletedAt != nil || !message.allowsDetachedInteractionBody || (message.viewOnce == true && message.senderId != session.viewer?.id))
        // R1-W2B F-MD-06 - on-demand LLM translation (POST /translate);
        // the fresh row's translations render inline in the bubble.
        if message.kind == "text", message.allowsDetachedInteractionBody, message.deletedAt == nil, !message.id.hasPrefix("local_") {
            Button {
                viewModel.translate(message, session: session)
            } label: {
                Label(message.translations?.isEmpty == false ? "Translate again" : "Translate", systemImage: "character.bubble")
            }
        }
        Button {
            viewModel.togglePin(message, session: session)
        } label: {
            Label(message.pinnedAt == nil ? "Pin" : "Unpin", image: ChatInk.pin.asset)
        }
        Button {
            viewModel.saveMessage(message, session: session)
        } label: {
            Label("Save", image: ChatInk.bookmark.asset)
        }.disabled(!message.canUseSavedLibrary)
        Button {
            onForward(message)
        } label: {
            Label("Forward", image: ChatInk.forward.asset)
        }.disabled(!message.mayPrepareForward())
        Button {
            onInfo(message)
        } label: {
            Label("Info", image: ChatInk.info.asset)
        }
        Menu {
            if message.kind == "text" && message.deletedAt == nil {
                Button {
                    wave7.kanbanSourceMessage = message
                    wave7.kanbanOpen = true
                } label: {
                    Label("Add to board", systemImage: "square.stack.3d.up.fill")
                }
            }
            // R3-A item 11 - Chanty-style direct conversion (web chat-room.tsx
            // "Convert to task" :6372-6379: text rows only, not deleted, thread
            // roots only - the message itself becomes the board card via the
            // messageId POST, no form).
            if message.kind == "text" && message.deletedAt == nil && message.parentId == nil
                && !message.id.hasPrefix("local_") {
                Button {
                    viewModel.convertMessageToTask(message, session: session)
                } label: {
                    Label("Convert to task", systemImage: "checklist")
                }
            }
            Button {
                wave7.reminderAnchor = message
                wave7.remindersOpen = true
            } label: {
                Label("Remind me…", image: ChatInk.bell.asset)
            }
        } label: { Label("More tools", image: ChatInk.more.asset) }
        if message.senderId == session.viewer?.id && message.deletedAt == nil {
            Divider()
            Button(role: .destructive) {
                onDelete(message)
            } label: {
                Label("Delete for everyone…", image: ChatInk.trash.asset)
            }
        }
    }
}

private struct RoomContent: View {
    let conversation: WireConversationSummary
    @ObservedObject var session: PulseSession
    @ObservedObject var prefs: PulsePrefs
    @ObservedObject var viewModel: RoomViewModel
    @ObservedObject private var maskStatusAppLock = PulseAppLock.shared
    let readVisitID: UUID
    var openMaskControls = false
    var onLeft: () -> Void
    @State private var maskStudioOpen = false
    @State private var maskStatusRetry = UUID()
    @State private var maskAvatarPreview: String?
    @State private var maskStudioVisit: UUID?

    @Environment(\.accessibilityReduceMotion) private var reduceMotion
    @Environment(\.colorScheme) private var colorScheme
    @Environment(\.pulseBotanicalTheme) private var botanicalTheme
    @Environment(\.dismiss) private var dismissRoom
    @State private var composerFocused = false
    @State private var removeEffectReview: ArmedInteraction?
    @State private var firstTopicVisit: FirstTopicVisit?
    private struct FirstTopicVisit: Equatable {
        let room: String
        let entry: UUID
        let epoch: UUID
    }
    @State private var checkTreatmentOnReturn = false
    @State private var maskConsent: MaskConsentReview?
    private struct MaskConsentReview: Identifiable {
        let id = UUID()
        let scope: ReviewedRoomMediaScope
        let mask: WireNativeMaskSession
        let reveal: Bool
    }
    @StateObject private var deliveryMotion=RoomDeliveryMotionState()
    @StateObject private var ownDeletion=RoomOwnDeletePresentation()
    private var deletePresentationScope:String{
        "\(session.sessionGeneration)|\(conversation.id)|\(viewModel.activeTopicId ?? "")|\(scenePhase)"
    }
    private var motionScope:String? {
        guard session.ready,session.isForeground,session.connected,session.activeRoomId==conversation.id,
              !readSurfaceObscured,!reduceMotion,!prefs.reducedMotion,!viewModel.dmBlocked else{return nil}
        return "\(session.sessionGeneration)|\(conversation.id)|\(viewModel.activeTopicId ?? "")"
    }
    private var motionRows:[RoomMotionCarrier]{
        WireChatMessage.roomMotionCarriers(viewModel.messages,viewer:session.viewer?.id)
    }
    // Section 15 item 7 - main-river prepend preservation (ThreadView's
    // anchored-scroll contract ported to the river): scrollPosition + a
    // scrollTargetLayout give the LazyVStack stable-identity anchoring, and
    // the captured pre-load anchor is restored when a history page lands.
    @State private var riverScrollPosition: String? = nil
    @State private var entryRiverHasRenderedRows = false
    @State private var entryRiverPositioned = false
    @State private var expandedPhotoIds: Set<String> = []
    @State private var riverPrependAnchor: String? = nil
    @State private var riverPrependRevision = 0

    // Wave 1 surfaces - threads, forward, info, pins, lightbox, QuickLook,
    // room search, and the media attach flow (photo picker + document).
    @State private var threadRoot: WireChatMessage?
    @State private var retainedThreadRoot: WireChatMessage?
    @State private var threadReadAuthority = PulseReadAuthority()
    @State private var threadJumpMessageId: String?
    private struct MessageDeleteReview {
        let source: WireChatMessage
        let scope: ReviewedRoomMediaScope
    }
    @State private var deleteReview: MessageDeleteReview?
    @State private var forwardSource: WireChatMessage?
    @State private var infoTarget: WireChatMessage?
    @State private var pinsOpen = false
    @State private var dmBookmarkJump: String?
    @State private var lightbox: MediaLightboxTarget?
    @State private var lightboxMessageId: String?
    @State private var viewOnceTask: Task<Void, Never>?
    @State private var searchOpen = false
    @State private var searchQuery = ""
    @State private var photoItems: [PhotosPickerItem] = []
    @State private var photoPickerReview: ReviewedRoomMediaScope?
    @State private var filePickerReview: (kind: ReviewedRoomMediaKind, scope: ReviewedRoomMediaScope)?
    @State private var cameraPickerReview: ReviewedRoomMediaScope?
    @State private var cameraReviewJPEG: Data?
    @State private var cameraRequest = UUID()
    @State private var showFileImporter = false
    // D30 camera capture - system camera + TCC state; D31 hold-to-record state.
    @State private var showCamera = false
    @State private var cameraDenied = false
    @State private var micDenied = false
    @State private var holdStarted = false
    @State private var holdCancelArmed = false
    // Wave 2 - poll builder sheet.
    @State private var pollBuilderOpen = false
    // ── Wave 7 - collaboration & hub surfaces ──
    @StateObject private var wave7 = Wave7RoomActions()
    @State private var leaderboardOpen = false
    // Wave 6 - DM safety-number sheet (F-CP-07/08) + the @-suggester (F-SM-04).
    @StateObject private var safetyBadges = PulseSafetyBadgeCache.shared
    @State private var safetyOpen = false
    // R2-D ITEM 1 - the DM info surface (web header-menu parity: TTL, screen
    // security, mute, theme + safety-number entries for DIRECT chats).
    @State private var dmInfoOpen = false

    // ── REM-B - group admin / scheduled / reactions / stickers / who-reacted ──
    @State private var groupInfoOpen = false
    @State private var departureEpoch: UUID?
    @State private var scheduleOpen = false
    @State private var scheduledManagerOpen = false
    @State private var reactionTarget: WireChatMessage?
    private struct StickerReview: Identifiable {
        let id = UUID()
        let scope: ReviewedRoomMediaScope
        let anonymous: Bool
    }
    @State private var stickerReview: StickerReview?
    private var stickerOpen: Bool { stickerReview != nil }
    @State private var emojiPickerOpen = false
    private struct EmojiTryout: Identifiable {
        let id = UUID()
        let scope: ReviewedRoomMediaScope
    }
    @State private var emojiTryout: EmojiTryout?
    @State private var composerCaret = PulseComposerCaret()
    @State private var whoReactedOpen = false
    @State private var whoReactedMessage: WireChatMessage?
    @State private var whoReactedEmoji = ""

    /// R3-A item 7 - roster display names for the @mention chips in bubble
    /// bodies (web memberNames stable-list parity).
    private var memberNames: [String] { conversation.members.map(\.name) }

    /// 3-d - the group-call dial title (web `displayName || 'Group call'`
    /// parity, chat-room.tsx :4034): the conversation name, then the partner
    /// name, then any member, then the honest generic.
    private var groupCallTitle: String {
        conversation.name
            ?? conversation.members.first(where: { $0.id != session.viewer?.id })?.name
            ?? conversation.members.first?.name
            ?? "Group call"
    }

    // ── R1-W2B - location share / conv themes / quick phrases ──
    @State private var locationOpen = false
    @State private var locationReview: ReviewedRoomMediaScope?
    @State private var roomThemeReview: RoomThemeReviewPresentation?
    @State private var pendingRoomTheme: ReviewedRoomMediaScope?
    @State private var phrasesOpen = false
    // R5-A Item 1 - composer emoji picker (draft-only; stickers send instantly).

    // R2-B - the veil reads the app scene (the native blur/hidden signal).
    @Environment(\.scenePhase) private var scenePhase

    @State private var paidChatLease: PaidChatLookLease?

    private var paidLookEnabled: Bool {
        scenePhase == .active && departureEpoch == nil && conversation.isSelf != true &&
            viewModel.readSessionGeneration == session.sessionGeneration && session.viewer?.id != nil
    }

    private var currentPaidLook: PaidChatLook? {
        guard paidLookEnabled, let lease = paidChatLease, lease.active,
              lease.accountMatches(session) else { return nil }
        return lease.state.theme == .standard ? nil : lease.state.theme
    }

    private func refreshPaidLook() async {
        let api = session.api, epoch = session.sessionGeneration
        func owns() -> Bool {
            !Task.isCancelled && paidLookEnabled && session.sessionGeneration == epoch &&
                session.viewer?.id == api.userId && session.api.baseURL == api.baseURL &&
                session.api.authToken == api.authToken
        }
        paidChatLease = nil
        while owns() {
            let started = ContinuousClock().now
            let state = try? await api.nativePaidChatTheme()
            guard owns() else { return }
            paidChatLease = state.map { PaidChatLookLease($0, started: started, api: api, epoch: epoch) }
            do { try await Task.sleep(for: .seconds(state?.canCustomize == true ? 15 : 60)) } catch { return }
        }
    }

    private var otherReadSurfaceObscured: Bool {
        let messageSurface = deleteReview != nil || threadRoot != nil || retainedThreadRoot != nil || forwardSource != nil || infoTarget != nil ||
            lightbox != nil || reactionTarget != nil || whoReactedOpen
        let roomSurface = pinsOpen || searchOpen || showFileImporter || showPhotoPicker || showCamera || pollBuilderOpen ||
            safetyOpen || dmInfoOpen || groupInfoOpen || departureEpoch != nil || scheduleOpen || scheduledManagerOpen || roomOutboxOpen || roomQueueReview != nil ||
            stickerOpen || emojiPickerOpen || emojiTryout != nil || locationOpen || phrasesOpen || leaderboardOpen ||
            viewModel.roomPhotoBatchProgress != nil || viewModel.roomPhotoBatch != nil
        let collaboration = wave7.redPacketCreateOpen || wave7.redPacketDetailId != nil || wave7.gameCreateOpen || wave7.tournamentCreateOpen ||
            wave7.kanbanOpen || wave7.whiteboardOpen || wave7.eventsOpen || wave7.remindersOpen
        return messageSurface || roomSurface || collaboration || viewModel.staged != nil ||
            scenePhase != .active || veilEngaged
    }

    private var roomThemeVisible: Bool {
        !otherReadSurfaceObscured && viewOnceTask == nil && !viewModel.isRecording && !maskStudioOpen &&
            maskConsent == nil
    }

    private var roomSoundWord: SoundWordPlaybackScope {
        let signed = PulseProfileSignedScope(session.sessionGeneration, session.api,
                                             viewer: session.viewer?.id, subject: conversation.id)
        return SoundWordPlaybackScope(
            allowsControls: signed != nil && roomThemeVisible && !readSurfaceObscured && !viewModel.dmBlocked,
            stillCurrent: {
                guard let signed, signed == PulseProfileSignedScope(session.sessionGeneration, session.api,
                        viewer: session.viewer?.id, subject: conversation.id) else { return false }
                return roomThemeVisible && !readSurfaceObscured && !viewModel.dmBlocked &&
                    session.ownsSoundWordPresentation(roomId: conversation.id, presentationId: readVisitID)
            })
    }

    /// Attach the same exact foreground reader as SoundWord to live Magic rows, not draft auditions.
    private var roomMagicReader: ThreadMagicReaderScope {
        let reader = roomSoundWord
        return ThreadMagicReaderScope(generation: readVisitID, shown: reader.allowsControls,
                                      stillCurrent: reader.stillCurrent, accountGeneration: session.sessionGeneration)
    }

    private var readSurfaceObscured: Bool {
        otherReadSurfaceObscured || roomThemeReview != nil || pendingRoomTheme != nil
    }

    /// F-CH-04 - broadcast composer lock: broadcastMode on + the viewer is
    /// NOT an admin (server 403s the post; the web hides the composer too).
    private var broadcastLocked: Bool {
        guard conversation.broadcastMode == true else { return false }
        let role = conversation.members.first(where: { $0.id == session.viewer?.id })?.role
        return role != "admin"
    }

    /// F-SM-04 - the @-token active right now (draft tail), if any. The R47
    /// dead-end notice suppresses it too (the composer itself is replaced).
    private var mentionSuggestion: (token: String, atIndex: Int)? {
        (broadcastLocked || viewModel.dmBlocked) ? nil : PulseMentions.activeToken(in: viewModel.draft)
    }

    private var mentionCandidates: [WireConversationMember] {
        guard let suggestion = mentionSuggestion else { return [] }
        let names = conversation.members.map(\.name)
        let allowed = Set(PulseMentions.matches(for: suggestion.token, in: names))
        return conversation.members.filter { allowed.contains($0.name) }
    }

    private func pickMention(_ member: WireConversationMember) {
        guard let suggestion = mentionSuggestion else { return }
        let insertion = PulseMentions.insertion(for: member.name)
        let draft = viewModel.draft
        // The token is anchored at the draft tail - replace from the @ to end.
        let prefix = draft.prefix(suggestion.atIndex)
        PulseHaptics.tap()
        viewModel.draft = prefix + insertion
        composerFocused = true
    }

    /// R3-A item 8 - the four effect names (web EFFECT set verbatim:
    /// confetti/lasers/echo/sparkles) with SF glyphs for the attach-menu
    /// Effects submenu. The pick routes the EXISTING sendWithEffect engine.
    static let expressEffects: [(name: String, icon: String)] = [
        ("confetti", "party.popper"),
        ("lasers", "bolt"),
        ("echo", "dot.radiowaves.left.and.right"),
        ("sparkles", "sparkles"),
        ("explosive", "bolt.circle"),
        ("magic", "wand.and.stars"),
        ("soundword", "waveform"),
    ]

    var body: some View {
        chatBodyStyled14
            .environment(\.paidChatLook, currentPaidLook)
            .task(id: "\(session.sessionGeneration):\(session.api.baseURL):\(paidLookEnabled)") {
                await refreshPaidLook()
            }
            .task(id: paidChatLease?.id) {
                guard let lease = paidChatLease, lease.state.canCustomize else { return }
                do { try await ContinuousClock().sleep(until: lease.deadline) } catch { return }
                if paidChatLease?.id == lease.id { paidChatLease = nil }
            }
            .background(PulseWindowPrivacyShield(policy: { [weak model = viewModel, weak settings = prefs,
                                                          weak liveSession = session, room = conversation.id] in
                guard let model, let settings, let liveSession,
                      model.readSessionGeneration == liveSession.sessionGeneration else { return true }
                return PulseScreenSecurityPolicy.requiresProtection(room: model.freshRoomScreenPrivacy,
                    personal: settings.screenPrivacy[room])
            }))
            .disabled(departureEpoch != nil)
            .opacity(departureEpoch == nil ? 1 : 0)
            .accessibilityHidden(departureEpoch != nil)
    }

    // ChatRoomView.body - R12 type-check decomposition: the original single builder
    // expression exceeded Swift’s type-check budget; VERBATIM tree, split only.
    private var chatBodyStyled_view: some View {
        VStack(spacing: 0) {
            referenceRoomHeader
            chatBodyPart0
            chatBodyPart1
            chatBodyPart2
            chatBodyPart3
            chatBodyPart4
            chatBodyPart5
            chatBodyPart6
            chatBodyPart7
            chatBodyPart8
            chatBodyPart9
            chatBodyPart10
            chatBodyPart11
            chatBodyPart12
            chatBodyPart13
            chatBodyPart14
            chatBodyPart15
            chatBodyPart16
            chatBodyPart17
            chatBodyPart18
            chatBodyPart19
            chatBodyPart20
            chatBodyPart21
        }
        .environment(\.colorScheme, botanicalTheme.usesSeasonalChatChrome ? .dark : colorScheme)
        .fontDesign(.default)
        .tint(botanicalTheme.usesSeasonalChatChrome ? PulseTheme.emberGlowTop : PulseSoftSurface.accent)
    }

    @ViewBuilder
    private var chatBodyPart0: some View {
            // Wave 2 topics - group rooms only (General = whole room, spec §1 row 9).
    }

    private var hasTopicNavigation: Bool {
        !viewModel.topics.isEmpty || viewModel.activeTopicId != nil
    }

    private var eligibleFirstTopicVisit: FirstTopicVisit? {
        guard conversation.isGroup, scenePhase == .active, session.isForeground,
              session.ownsRoomReadVisit(conversationId: conversation.id, entryID: readVisitID) else { return nil }
        return FirstTopicVisit(room: conversation.id, entry: readVisitID, epoch: session.sessionGeneration)
    }

    private var firstTopicForm: Binding<Bool> {
        Binding(
            get: {
                guard let visit = firstTopicVisit else { return false }
                return visit == eligibleFirstTopicVisit
            },
            set: { visible in firstTopicVisit = visible ? eligibleFirstTopicVisit : nil }
        )
    }

    @ViewBuilder
    private var chatBodyPart1: some View {
        if conversation.isGroup {
            if firstTopicForm.wrappedValue {
                roomTopicBar(firstTopicForm: firstTopicForm)
                    .onDisappear { firstTopicVisit = nil }
            } else if hasTopicNavigation {
                roomTopicBar()
            }
        }
    }

    private func roomTopicBar(firstTopicForm: Binding<Bool>? = nil) -> TopicBar {
        TopicBar(
            topics: viewModel.topics,
            activeTopicId: viewModel.activeTopicId,
            onSelect: { viewModel.setActiveTopic($0, session: session) },
            onCreate: { name, emoji in
                if let firstTopicForm, !firstTopicForm.wrappedValue { return }
                viewModel.createTopic(name: name, emoji: emoji, session: session)
            },
            onRetire: { viewModel.retireTopic($0, session: session) },
            firstTopicForm: firstTopicForm
        )
    }

    @ViewBuilder
    private var chatBodyPart2: some View {
            pinnedBanner
    }

    @ViewBuilder
    private var chatBodyPart3: some View {
            // REM-B F-MS-19 - header TTL chip when disappearing is on.
    }

    @ViewBuilder
    private var chatBodyPart4: some View {
            if (conversation.ttlSeconds ?? 0) > 0 {
                HStack(spacing: 6) {
                    Image(systemName: "timer")
                        .font(.caption2.weight(.semibold))
                        .foregroundStyle(PulseTheme.emberGlowTop)
                    Text("Disappearing · \(GroupInfoView.ttlLabel(conversation.ttlSeconds))")
                        .font(.caption2.weight(.semibold))
                        .foregroundStyle(PulseTheme.textSecondary)
                    Spacer()
                }
                .padding(.horizontal, 14)
                .padding(.vertical, 5)
                .background(PulseTheme.emberGlowTop.opacity(0.08))
                .accessibilityLabel("Disappearing messages enabled")
            }
    }

    @ViewBuilder
    private var chatBodyPart5: some View {
            if searchOpen {
                roomSearchPanel
            }
    }

    @ViewBuilder
    private var chatBodyPart6: some View {
            // R38/R42 - the veil covers ONLY the message river (header +
    }

    @ViewBuilder
    private var chatBodyPart7: some View {
            // composer stay untouched, web parity). Stable modifier chain so
    }

    @ViewBuilder
    private var chatBodyPart8: some View {
            // the scroll identity never resets across toggles.
    }

    @ViewBuilder
    private var chatBodyPart9: some View {
            messagesList
                .blur(radius: veilEngaged ? 24 : 0)
                .overlay {
                    if veilEngaged {
                        veilCover
                    }
                }
                .allowsHitTesting(!veilEngaged)
                .accessibilityHidden(veilEngaged)
    }

    @ViewBuilder
    private var chatBodyPart10: some View {
            // R34-b - AI recap card pinned above the composer.
    }

    @ViewBuilder
    private var chatBodyPart11: some View {
            if viewModel.recap != nil {
                recapCard
                    .padding(.horizontal, 12)
                    .padding(.bottom, 4)
                    .transition(.opacity.combined(with: .move(edge: .bottom)))
            }
    }

    @ViewBuilder
    private var chatBodyPart12: some View {
            // F-SM-04 - @-suggester popover (roster, top-5 prefix match).
    }

    @ViewBuilder
    private var chatBodyPart13: some View {
            if !mentionCandidates.isEmpty {
                mentionPopover()
            }
    }

    @ViewBuilder
    private var chatBodyPart14: some View {
            // R3-A item 1 - the live '/' palette (web SlashPalette parity:
    }

    @ViewBuilder
    private var chatBodyPart15: some View {
            // draft starts with '/', pick routes the outcome machine). The
    }

    @ViewBuilder
    private var chatBodyPart16: some View {
            // palette and the @-suggester never compete - a '/' draft carries
    }

    @ViewBuilder
    private var chatBodyPart17: some View {
            // no @-token at the tail.
    }

    @ViewBuilder
    private var chatBodyPart18: some View {
            if slashPaletteVisible {
                SlashPaletteView(draft: viewModel.draft) { command in
                    pickSlashCommand(command)
                }
            }
    }

    @ViewBuilder
    private var chatBodyPart19: some View {
            if !session.connected {
                offlineStrip
            }
    }

    @ViewBuilder
    private var chatBodyPart20: some View {
            if let error = viewModel.errorText {
                errorStrip(error)
            }
    }

    @ViewBuilder
    private var chatBodyPart21: some View {
            composer
    }

    private var chatBodyStyled0: some View {
        chatBodyStyled_view
            .background {
                PersonalRoomWallpaper(room: conversation.id, visit: readVisitID,
                    session: session, prefs: prefs, dark: colorScheme == .dark, underChatChrome: false,
                    rendersNativeBase: true,
                    look: roomThemeVisible ? roomThemeReview?.lookInRoom(conversation.id, readVisitID, session: session) : nil)
                    .ignoresSafeArea()
            }
            .modifier(RoomThemeLookHost(review: $roomThemeReview, session: session, room: conversation.id,
                visit: readVisitID, dark: colorScheme == .dark, underChatChrome: false, visible: roomThemeVisible))
    }

    private var softRoom: Bool { !botanicalTheme.usesSeasonalChatChrome }
    private var roomInk: Color { softRoom ? PulseSoftSurface.ink : PulseTheme.emberText }
    private var roomQuietInk: Color { softRoom ? PulseSoftSurface.quiet : PulseTheme.emberDim }
    private var roomAccent: Color { softRoom ? PulseSoftSurface.accent : PulseTheme.emberGlowTop }
    private var composerPlane: Color { softRoom ? PulseSoftSurface.panel : PulseTheme.emberChrome }

    private var referenceRoomHeader: some View {
        HStack(spacing: 0) {
            Button {
                PulseHaptics.tap()
                dismissRoom()
            } label: {
                ChatInk.back.glyph(18)
                    .frame(width: 44, height: 44).contentShape(Rectangle())
            }
            .buttonStyle(.plain)
            .accessibilityLabel("Back to chats")
            .accessibilityIdentifier("native-chat-back")
            roomIdentity
            if roomThemeReview == nil {
                roomCallButtons
                roomOptions
            }
        }
        .foregroundStyle(roomInk)
        .padding(.trailing, 3)
        .frame(minHeight: 56)
        .background {
            composerPlane.opacity(0.98).ignoresSafeArea(edges: .top)
        }
        .accessibilityElement(children: .contain)
        .accessibilityIdentifier("native-chat-room-header")
    }

    private func headerAction(_ title: String, symbol: ChatInk, action: @escaping () -> Void) -> some View {
        Button(action: action) {
            symbol.glyph(19)
                .frame(width: 44, height: 44).contentShape(Rectangle())
        }
        .buttonStyle(.plain)
        .accessibilityLabel(Text(title))
    }

    private var roomIdentity: some View {
        let peer = dmPartner
        let title = conversation.isSelf == true ? "Saved messages" : conversation.isGroup
            ? (conversation.name ?? "Group") : (peer?.name ?? "Chat")
        return Button {
            PulseHaptics.tap()
            if conversation.isGroup { groupInfoOpen = true }
            else if peer != nil { dmInfoOpen = true }
        } label: {
            HStack(spacing: 7) {
                RowAvatar(name: title, colorName: peer?.color, photoPath: peer?.avatar ?? conversation.photo,
                    size: 34, groupID: conversation.isGroup ? conversation.id : nil, personID: peer?.id)
                    .accessibilityHidden(true)
                VStack(alignment: .leading, spacing: 1) {
                    Text(title).font(.subheadline.weight(.semibold)).lineLimit(1)
                    if conversation.isGroup {
                        let names = conversation.members.map(\.name).joined(separator: ", ")
                        Text(names.isEmpty ? "\(conversation.members.count) members" : names).font(.caption2)
                            .foregroundStyle(.secondary).lineLimit(1)
                    } else if let peer, peer.id != session.viewer?.id {
                        RoomPeerPresenceLabel(session: session, room: conversation.id, peer: peer.id)
                    }
                }
            }
            .foregroundStyle(roomInk)
            .frame(maxWidth: .infinity, minHeight: 44, alignment: .leading)
            .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
        .disabled(roomThemeReview != nil || (!conversation.isGroup && peer == nil))
        .accessibilityIdentifier("native-chat-room-identity")
        .accessibilityElement(children: .combine)
        .accessibilityHint(conversation.isGroup ? "Opens group info" : "Opens chat info")
    }

    @ViewBuilder
    private var roomCallButtons: some View {
        if conversation.isGroup, let engine = session.groupCallEngine {
            headerAction("Start group video call", symbol: .video) {
                PulseHaptics.tap()
                engine.startCall(kind: .video, conversationId: conversation.id, title: groupCallTitle)
            }
            headerAction("Start group voice call", symbol: .call) {
                PulseHaptics.tap()
                engine.startCall(kind: .voice, conversationId: conversation.id, title: groupCallTitle)
            }
        } else if !conversation.isGroup, let engine = session.callEngine, let partner = dmPartner {
            let peer = CallPeer(id: partner.id, name: partner.name, color: partner.color, avatar: partner.avatar)
            headerAction("Start video call", symbol: .video) {
                PulseHaptics.tap()
                engine.startOutgoing(to: peer, conversationId: conversation.id, kind: .video)
            }
            headerAction("Start voice call", symbol: .call) {
                PulseHaptics.tap()
                engine.startOutgoing(to: peer, conversationId: conversation.id)
            }
        }
    }

    private var roomOptions: some View {
        Menu {
            if conversation.isGroup || dmPartner != nil {
                Button(conversation.isGroup ? "Group info" : "Chat info", systemImage: "info.circle") {
                    if conversation.isGroup { groupInfoOpen = true }
                    else { dmInfoOpen = true }
                }
            }
            Button(searchOpen ? "Close search" : "Search messages", systemImage: "magnifyingglass") {
                searchOpen.toggle()
                if !searchOpen { searchQuery = ""; viewModel.cancelRoomSearch() }
            }
            Button("Chat theme", systemImage: "paintpalette") { beginRoomTheme() }
            Button("Outbox for this chat", action: reviewChatQueue)

            Button {
                composerFocused = false
                roomOutboxOpen = true
            } label: {
                Label { Text("Drafts & outbox") } icon: { ChatInk.pending.glyph(16) }
            }
            Button("Recap with AI", systemImage: "sparkles") { viewModel.requestRecap(session: session) }
            let upcoming = viewModel.upcomingReminderCount
            Button(upcoming > 0 ? "Reminders (\(upcoming))" : "Reminders", systemImage: "bell") {
                wave7.reminderAnchor = nil
                wave7.remindersOpen = true
            }
            Button(session.pip.conversationId == conversation.id ? "Close mini chat" : "Pop out mini chat", systemImage: "pip") {
                if session.pip.conversationId == conversation.id { session.pip.close() }
                else { session.pip.open(conversation.id) }
            }
            if conversation.isGroup {
                if !hasTopicNavigation {
                    Button("Create topic", systemImage: "plus.bubble") {
                        firstTopicVisit = eligibleFirstTopicVisit
                    }
                    .disabled(eligibleFirstTopicVisit == nil)
                }
                Button("Leaderboard", systemImage: "trophy") { leaderboardOpen = true }
            }
            if let partner = dmPartner {
                let verified = safetyBadges.isVerified(partner.id, epoch: session.sessionGeneration)
                Button(verified ? "Safety number verified" : "Safety number", systemImage: verified ? "checkmark.shield" : "shield.lefthalf.filled") {
                    safetyOpen = true
                }
            }
            if let rooms = session.voiceRooms {
                VoiceRoomChatEntry(model: rooms, conversationId: conversation.id, optionsOnly: true)
            }
        } label: {
            ChatInk.more.glyph(18)
                .frame(width: 44, height: 44).contentShape(Rectangle())
        }
        .buttonStyle(.plain)
        .accessibilityLabel("Chat options")
        .accessibilityIdentifier("native-chat-room-options")
    }

    private var chatBodyStyled1: some View {
        chatBodyStyled0
        .onChange(of: readSurfaceObscured, initial: true) { _, hidden in viewModel.readSurfaceObscured = hidden }
        .onChange(of:motionScope,initial:true){_,scope in deliveryMotion.observe(motionRows,scope:scope)}
        .onChange(of:motionRows){_,rows in deliveryMotion.observe(rows,scope:motionScope)}
        .onChange(of:viewModel.deliveryReceipt){_,receipt in
            if let receipt{deliveryMotion.acknowledge(receipt,scope:motionScope)}
        }
        .onChange(of:deletePresentationScope){_,_ in ownDeletion.invalidate()}
        .onDisappear{deliveryMotion.observe([],scope:nil);ownDeletion.invalidate()}
        .sheet(isPresented: $safetyOpen) {
            if let partner = dmPartner {
                SafetySheetView(session: session, peer: partner)
            }
        }
        // R2-D ITEM 1 - the DM info sheet (groups keep GroupInfoView below;
        // the onDetailUpdated handoff matches that sheet's veil plumbing).
        .fullScreenCover(isPresented: $dmInfoOpen, onDismiss: {
            let pending = pendingRoomTheme
            pendingRoomTheme = nil
            let bookmarked = dmBookmarkJump
            dmBookmarkJump = nil
            if departureEpoch == session.sessionGeneration { onLeft(); return }
            if let pending { beginRoomTheme(pending) }
            else if let bookmarked { viewModel.jumpTo(bookmarked) }
        }) {
            if let partner = dmPartner {
                RoomInfoSheet(
                    conversation: conversation,
                    partner: partner,
                    session: session,
                    prefs: prefs,
                    roomModel: viewModel,
                    onDetailUpdated: { detail in
                        // R38/R47 - one mutator adopts both flags from the
                        // sheet's fresh detail (dmBlocked is private(set)).
                        viewModel.applyFreshDetail(detail)
                    },
                    onOpenRoomTheme: queueRoomThemeFromInfo,
                    onOpenBookmark: { messageID in
                        dmBookmarkJump = messageID
                        dmInfoOpen = false
                    }
                )
            }
        }
        .task(id: "\(session.sessionGeneration):\(dmPartner?.id ?? "")") {
            // Wave 6 - populate the verified-badge cache for this DM (one
            // quiet GET on room open; the header badge reads the cache).
            guard let partner = dmPartner else { return }
            let api = session.api, epoch = session.sessionGeneration
            if let state = try? await api.safetyState(peerId: partner.id) {
                guard !Task.isCancelled, session.sessionGeneration == epoch else { return }
                safetyBadges.mark(partner.id, verified: state.verified, epoch: epoch)
            }
        }
    }

    private func queueRoomThemeFromInfo() {
        guard dmInfoOpen, departureEpoch == nil, scenePhase == .active, session.isForeground,
              let scope = ReviewedRoomMediaScope(session: session, room: conversation.id, visit: readVisitID,
                                                 requireVisible: false) else { return }
        pendingRoomTheme = scope
        dmInfoOpen = false
    }

    private func beginRoomTheme(_ reviewed: ReviewedRoomMediaScope? = nil) {
        guard roomThemeReview == nil, roomThemeVisible, departureEpoch == nil, session.isForeground,
              session.prefs === prefs, prefs.holdsPersonalAppearance(for: session.api),
              let scope = reviewed ?? ReviewedRoomMediaScope(session: session, room: conversation.id, visit: readVisitID),
              scope.room == conversation.id, scope.visit == readVisitID,
              scope.currentStore(session, requireVisible: true) != nil else { return }
        composerFocused = false
        roomThemeReview = RoomThemeReviewPresentation(scope: scope, prefs: prefs)
        viewModel.readSurfaceObscured = true
        session.setVisibleReadBoundaries(conversationId: conversation.id, messageIds: [])
    }

    private func closeRetiredDm(announce: Bool = false) {
        guard !conversation.isGroup, conversation.isSelf != true, departureEpoch == nil else { return }
        roomThemeReview = nil; pendingRoomTheme = nil
        departureEpoch = session.sessionGeneration
        if announce, scenePhase == .active, session.isForeground,
           session.recognizesRoomMediaVisit(conversationId: conversation.id, entryID: readVisitID) {
            session.toasts.show("Chat deleted for both")
        }
        viewModel.updateReadViewport(visibleIDs: [], tailVisible: false)
        if dmInfoOpen { dmInfoOpen = false } else { onLeft() }
    }

    private var chatBodyStyled2: some View {
        chatBodyStyled1
        .onReceive(session.retiredDmEvents) { room in
            if room == conversation.id { closeRetiredDm(announce: true) }
        }
        .task(id: "retirement:\(session.sessionGeneration):\(session.api.baseURL):\(session.ready):\(session.connected):\(session.isForeground):\(scenePhase)") {
            guard !conversation.isGroup, conversation.isSelf != true,
                  scenePhase == .active, departureEpoch == nil else { return }
            if await session.watchDmRetirement(conversation.id), !Task.isCancelled { closeRetiredDm() }
        }
        .task {
            // R1-W2B F-MS-29 - the quick-phrase rail seeds on room open.
            viewModel.loadQuickPhrases(session: session)
        }
        .task(id: "room-privacy:\(session.sessionGeneration):\(scenePhase):\(session.isForeground)") {
            guard scenePhase == .active, session.isForeground else { return }
            while !Task.isCancelled {
                viewModel.refreshRoomPrivacyLease(session: session)
                do { try await Task.sleep(nanoseconds: 15_000_000_000) } catch { return }
            }
        }
        .task(id: "\(session.sessionGeneration)|\(session.activeRoomId ?? "")|\(scenePhase)|\(session.realtimeRefreshTick)|\(viewModel.threadCountRoots.joined(separator: ","))") {
            guard scenePhase == .active else { return }
            await viewModel.watchThreadCounts(session: session)
        }
        .task(id: "\(session.sessionGeneration):\(session.activeRoomId ?? ""):\(readVisitID):\(scenePhase):\(session.isForeground):\(maskStatusAppLock.needsLock):\(maskStatusRetry)") {
            guard !Task.isCancelled, maskStatusReadCurrent else { return }
            let proofScope = viewModel.openMaskProofScope(session: session)
            defer { viewModel.closeMaskProofScope(proofScope) }
            await viewModel.refreshOwnedMasks(session: session)
            var proofIntervals = 0
            while !Task.isCancelled && maskStatusReadCurrent && (viewModel.maskControlReady || viewModel.maskNeedsRefresh) {
                if proofIntervals == 3 {
                    await viewModel.refreshOwnedMasks(session: session, background: true)
                    proofIntervals = 0
                }
                await viewModel.refreshMaskRevealProofs(session: session)
                do { try await Task.sleep(nanoseconds: 20_000_000_000) } catch { return }
                proofIntervals += 1
            }
        }
        .sheet(item: $maskConsent) { review in
            maskConsentSheet(review)
        }
        .onChange(of: viewModel.jumpThreadRoot) { _, root in
            if let root {
                threadJumpMessageId = viewModel.jumpThreadReplyId
                threadReadAuthority = PulseReadAuthority()
                threadRoot = root
                viewModel.consumeThreadJump()
            }
        }
        .sheet(item: $threadRoot, onDismiss: { threadJumpMessageId = nil }) { root in
            ThreadView(conversation: conversation, root: root, session: session, maskOwner: viewModel,
                namedActionState: { model in
                    guard conversation.isGroup, model.maskTransmissionHeld else { return .ready }
                    return model.maskNeedsRefresh || model.maskBusy ? .maskNeedsReview : .maskActive
                }, initialJumpMessageId: threadJumpMessageId, readAuthority: threadReadAuthority)
                .id(threadReadAuthority.id)
        }
        .sheet(item: $retainedThreadRoot) { root in
            RetainedRepliesSheet(session: session, roomId: conversation.id, rootId: root.id, visit: readVisitID)
        }
    }

    private func reviewMessageDeletion(_ target: WireChatMessage) {
        guard target.senderId == session.viewer?.id, target.deletedAt == nil,
              !target.id.hasPrefix("local_"), target.conversationId == conversation.id,
              let scope = ReviewedRoomMediaScope(session: session, room: conversation.id,
                  visit: readVisitID, topic: viewModel.activeTopicId) else { return }
        deleteReview = MessageDeleteReview(source: target, scope: scope)
    }

    private func confirmMessageDeletion(_ review: MessageDeleteReview) {
        guard scenePhase == .active, review.scope.topic == viewModel.activeTopicId,
              let store = review.scope.currentStore(session, requireVisible: true),
              let live = try? store.message(id: review.source.id), live.senderId == session.viewer?.id,
              live.conversationId == conversation.id, PulseRemediationLogic.isAlive(live.expiresAt),
              PulseForwardDelivery.matchesReviewedSource(review.source, live) else {
            viewModel.messageDeleteReviewChanged()
            return
        }
        let present = ownDeletion.begin(id: live.id, foreground: true)
        viewModel.delete(live, session: session, onFreshDeletion: present)
    }

    private var chatBodyStyled3: some View {
        chatBodyStyled2
        .alert("Delete this message for everyone?", isPresented: Binding(
            get: { deleteReview != nil }, set: { if !$0 { deleteReview = nil } }
        ), presenting: deleteReview) { review in
            Button("Cancel", role: .cancel) {}
            Button("Delete for everyone", role: .destructive) { confirmMessageDeletion(review) }
        } message: { _ in
            Text("It will be removed from this chat for everyone. This cannot be undone.")
        }
        .onChange(of: scenePhase) { _, phase in if phase != .active { deleteReview = nil } }
        .onChange(of: session.sessionGeneration) { _, _ in deleteReview = nil }
        .onChange(of: viewModel.activeTopicId) { _, _ in deleteReview = nil }
        .sheet(item: $forwardSource) { source in
            ForwardSheet(source: source, session: session)
        }
        .sheet(item: $infoTarget) { message in
            MessageInfoSheet(messageID: message.id, viewModel: viewModel, prefs: prefs, viewerId: session.viewer?.id)
        }
        .sheet(isPresented: $pinsOpen) {
            pinsList
        }
    }

    private var chatBodyStyled4: some View {
        chatBodyStyled3
        .sheet(isPresented: $pollBuilderOpen) {
            PollBuilderSheet { question, options in
                viewModel.createPoll(question: question, options: options, session: session)
            }
        }
        // ── REM-B sheet hosts ──
        .fullScreenCover(isPresented: $groupInfoOpen, onDismiss: {
            guard let epoch = departureEpoch else { return }
            guard session.sessionGeneration == epoch else {
                departureEpoch = nil
                return
            }
            // Wait for the sheet to close before retiring its exact route.
            // Retain the read fence through the navigation transition.
            onLeft()
        }) {
            GroupInfoView(
                conversation: conversation,
                session: session,
                prefs: prefs,
                roomModel: viewModel,
                onDetailUpdated: { detail in
                    // R38/R47 - one mutator adopts both flags from the
                    // info-sheet's fresh detail (dmBlocked is private(set)).
                    viewModel.applyFreshDetail(detail)
                },
                onLeft: {
                    departureEpoch = session.sessionGeneration
                    viewModel.updateReadViewport(visibleIDs: [], tailVisible: false)
                    groupInfoOpen = false
                },
            )
            .id("\(session.sessionGeneration.uuidString)|\(conversation.id)")
        }
        .sheet(isPresented: $scheduleOpen) {
            ScheduleSheet { date in
                await viewModel.scheduleDraft(for: date, session: session)
            }
            .id("\(session.sessionGeneration.uuidString)|\(conversation.id)")
        }
    }

    private var chatBodyStyled5: some View {
        chatBodyStyled4
        .sheet(item: $roomQueueReview) { review in
            ChatRoomQueueSheet(session: session, review: review)
        }
        .sheet(isPresented: $roomOutboxOpen) {
            DraftsOutboxManagerView(session: session).id(session.sessionGeneration)
        }
        .sheet(isPresented: $scheduledManagerOpen) {
            ScheduledManagerSheet(conversationId: conversation.id, session: session)
                .onDisappear { viewModel.loadScheduled(session: session) }
        }
        .sheet(item: $reactionTarget) { target in
            // R19-b - the picker emits the STABLE id; the react body key keeps
            // its historical name.
            ReactionPickerSheet { reaction in
                viewModel.react(target, emoji: reaction.rawValue, session: session)
            }
        }
        .sheet(item: $stickerReview) { review in
            StickerPickerSheet(destination: stampDestinationLabel(review)) { emoji, pack in
                guard stickerReview?.id == review.id, canChooseSticker,
                      review.scope.currentStore(session, requireVisible: true) != nil,
                      review.scope.room == conversation.id, review.scope.visit == readVisitID,
                      review.scope.topic == viewModel.activeTopicId, review.scope.reply == viewModel.replyTarget?.id,
                      review.anonymous == viewModel.anonOn else {
                    session.toasts.show("The chat changed. Reopen the stamp picker before sending.")
                    return false
                }
                return viewModel.sendSticker(emoji: emoji, pack: pack, session: session)
            }
        }
        // The app's own emoji artwork: categories in WhatsApp's order, CLDR search, recents.
        // A tap inserts the character at the caret.
        .sheet(item: $emojiTryout) { review in
            NavigationStack {
                ScrollView {
                    ExplosiveEmojiSelection { emoji in
                        guard emojiTryout?.id == review.id, scenePhase == .active,
                              review.scope.currentStore(session, requireVisible: true) != nil,
                              review.scope.topic == viewModel.activeTopicId, !broadcastLocked,
                              !viewModel.maskTransmissionHeld else {
                            emojiTryout = nil
                            session.toasts.show("Return to the original chat to send this emoji.")
                            return
                        }
                        emojiTryout = nil
                        viewModel.sendPaletteItem(emoji, effect: "emoji_pop", session: session)
                    }.padding()
                }
                .navigationTitle("Explosive emoji")
                .navigationBarTitleDisplayMode(.inline)
                .toolbar {
                    ToolbarItem(placement: .cancellationAction) {
                        Button("Close") { emojiTryout = nil }
                    }
                }
            }
        }
        .sheet(isPresented: $emojiPickerOpen) {
            PulseEmojiPickerSheet { char in
                guard session.activeRoomId == conversation.id, viewModel.editingTarget == nil else { return }
                // At the caret, where the field last reported it.
                let end = viewModel.draft.utf16.count
                var utf16 = end
                if composerCaret.offset != NSNotFound { utf16 = min(max(composerCaret.offset, 0), end) }
                let draft = viewModel.draft
                let units = draft.utf16
                if let position = units.index(units.startIndex, offsetBy: utf16, limitedBy: units.endIndex),
                   let at = String.Index(position, within: draft) {
                    viewModel.draft.insert(contentsOf: char, at: at)
                    composerCaret.offset = utf16 + char.utf16.count
                } else {
                    viewModel.draft += char
                    composerCaret.offset = end + char.utf16.count
                }
            }
        }
        // R5-A Item 1 - emoji picker (web chat-room.tsx:5385-5412 parity):
        // tap APPENDS to the draft (web setInput(prev => prev + emoji)) and
        // the focus hand-back on dismiss keeps the keyboard up (web
        // requestAnimationFrame(textareaRef.focus) parity).
    }

    private var chatBodyStyled6: some View {
        chatBodyStyled5
        .sheet(isPresented: $whoReactedOpen) {
            if let target = whoReactedMessage {
                let selectedEmoji = whoReactedEmoji
                WhoReactedSheet(
                    message: target,
                    emoji: selectedEmoji,
                    members: conversation.members,
                    viewerId: session.viewer?.id,
                    session: session,
                    onReact: { present in
                        try await viewModel.setReaction(target, emoji: PulseReactionId.normalize(selectedEmoji).rawValue, present: present, session: session)
                    }
                )
            }
        }
        // ── R1-W2B sheet hosts ──
        .sheet(isPresented: $locationOpen, onDismiss: { locationReview = nil }) {
            if let review = locationReview {
                let title = review.topic.flatMap { id in viewModel.topics.first(where: { $0.id == id })?.name } ??
                    (review.topic == nil ? "the main chat" : "the original topic")
                LocationShareSheet(destination: title, canReview: {
                    locationReview?.id == review.id && viewModel.ownsRoomPin(review, session: session)
                }, onConfirm: { lat, lng, label in
                    locationReview?.id == review.id &&
                        viewModel.sendRoomPin(review, lat: lat, lng: lng, label: label, session: session)
                })
            }
        }
    }

    private var chatBodyStyled7: some View {
        chatBodyStyled6
        .sheet(isPresented: $phrasesOpen) {
            QuickPhrasesSheet(session: session) {
                viewModel.loadQuickPhrases(session: session)
            }
        }
        .onChange(of: viewModel.pendingSlashSheet) { _, name in
            guard let name else { return }
            viewModel.pendingSlashSheet = nil
            switch name {
            case "poll": pollBuilderOpen = true
            case "schedule": scheduleOpen = true
            case "sticker": openStamps()
            case "whiteboard": wave7.whiteboardOpen = true
            case "redpacket": wave7.redPacketCreateOpen = true
            case "kanban": wave7.kanbanOpen = true
            case "events": wave7.eventsOpen = true
            case "game": wave7.gameCreateOpen = true
            case "tournament":
                if conversation.isGroup {
                    wave7.tournamentCreateOpen = true
                } else {
                    wave7.toast("Tournaments are for groups only", isError: true)
                }
            case "stage", "space":
                wave7.toast("Open the stage / space from the mic menu")
            case "location":
                beginLocationReview()
            default: break
            }
        }
        // ── Wave 7 sheet hosts ──
    }

    private var chatBodyStyled8: some View {
        chatBodyStyled7
        .sheet(isPresented: $wave7.redPacketCreateOpen) {
            Wave7RedPacketCreateSheet { total, count, note in
                wave7.createRedPacket(api: session.api, conversationId: conversation.id, total: total, count: count, note: note)
            }
        }
        .sheet(isPresented: $wave7.gameCreateOpen) {
            let roomAPI = session.api
            Wave7GameCreateSheet(
                members: conversation.members
                    .filter { $0.id != session.viewer?.id }
                    .map { (id: $0.id, name: $0.name) },
                onCreate: { opponentId in
                    await wave7.createGame(api: roomAPI, conversationId: conversation.id, opponentId: opponentId)
                },
            )
            .id(session.sessionGeneration)
        }
        .sheet(isPresented: $wave7.tournamentCreateOpen) {
            let roomAPI = session.api
            Wave7TournamentCreateSheet { name in
                await wave7.createTournament(api: roomAPI, conversationId: conversation.id, name: name)
            }
            .id(session.sessionGeneration)
        }
    }

    private var chatBodyStyled9: some View {
        chatBodyStyled8
        .sheet(isPresented: $wave7.kanbanOpen, onDismiss: { wave7.kanbanSourceMessage = nil }) {
            let roomAPI = session.api
            let epoch = session.sessionGeneration
            let room = conversation.id
            let current = {
                !Task.isCancelled && session.sessionGeneration == epoch &&
                    session.viewer?.id == roomAPI.userId && session.api.baseURL == roomAPI.baseURL &&
                    session.api.authToken == roomAPI.authToken && roomAPI.authToken?.isEmpty == false
            }
            Wave7KanbanSheet(
                conversationId: conversation.id,
                viewerId: session.viewer?.id ?? "",
                isAdmin: false,
                prefillTitle: wave7.kanbanSourceMessage == nil ? nil : "Follow up on message",
                loadBoard: {
                    guard current() else { return nil }
                    let page = try? await roomAPI.kanbanBoard(conversationId: room)
                    return current() ? page : nil
                },
                onAddCard: { title, column, assignee in
                    guard current() else { return false }
                    let accepted = await wave7.addCard(api: roomAPI, conversationId: room, title: title, column: column, assigneeId: assignee)
                    return current() && accepted
                },
                onEditCard: { card, title, column, assignee, clear in
                    guard current(), card.conversationId == room else { return false }
                    let accepted = await wave7.editCard(api: roomAPI, card: card, title: title, column: column, assignee: assignee, clearAssignee: clear)
                    return current() && accepted
                },
                onDeleteCard: { card in
                    guard current(), card.conversationId == room else { return false }
                    let accepted = await wave7.deleteCard(api: roomAPI, card: card)
                    return current() && accepted
                },
            )
            .id("\(session.sessionGeneration):\(conversation.id)")
        }
        .sheet(isPresented: $wave7.whiteboardOpen) {
            Wave7WhiteboardSheet(conversationId: conversation.id, session: session)
                .id("\(session.sessionGeneration):\(conversation.id)")
        }
        .sheet(isPresented: $wave7.eventsOpen) {
            let roomAPI = session.api
            let epoch = session.sessionGeneration
            let room = conversation.id
            let current = {
                !Task.isCancelled && session.sessionGeneration == epoch &&
                    session.viewer?.id == roomAPI.userId && session.api.baseURL == roomAPI.baseURL &&
                    session.api.authToken == roomAPI.authToken && roomAPI.authToken?.isEmpty == false
            }
            Wave7EventsSheet(
                conversationId: conversation.id,
                viewerId: session.viewer?.id ?? "",
                isAdmin: false,
                loadEvents: {
                    guard current() else { return nil }
                    let page = try? await roomAPI.events(conversationId: room)
                    return current() ? page : nil
                },
                loadHistory: { cursor in
                    guard current() else { return nil }
                    let page = try? await roomAPI.eventsPage(conversationId: room, limit: 20, cursor: cursor)
                    return current() ? page : nil
                },
                onCreate: { title, iso, desc, loc in
                    guard current() else { return false }
                    let accepted = await wave7.createEvent(api: roomAPI, conversationId: room, title: title, startsAtIso: iso, description: desc, location: loc)
                    return current() && accepted
                },
                onRsvp: { eventId, status in
                    guard current() else { return false }
                    let accepted = await wave7.rsvp(api: roomAPI, eventId: eventId, status: status)
                    return current() && accepted
                },
                onCheckin: { eventId in
                    guard current() else { return false }
                    let accepted = await wave7.checkin(api: roomAPI, eventId: eventId)
                    return current() && accepted
                },
                onDelete: { eventId in
                    guard current() else { return false }
                    let accepted = await wave7.deleteEvent(api: roomAPI, eventId: eventId)
                    return current() && accepted
                },
            )
            .id("\(session.sessionGeneration):\(conversation.id)")
        }
    }

    private var chatBodyStyled10: some View {
        chatBodyStyled9
        .sheet(isPresented: $wave7.remindersOpen) {
            let reminderAPI = session.api
            let epoch = session.sessionGeneration
            let current = {
                !Task.isCancelled && session.sessionGeneration == epoch &&
                    session.viewer?.id == reminderAPI.userId && session.api.baseURL == reminderAPI.baseURL &&
                    session.api.authToken == reminderAPI.authToken && reminderAPI.authToken?.isEmpty == false
            }
            Wave7RemindersSheet(
                loadReminders: {
                    guard current() else { return nil }
                    let loaded = try? await reminderAPI.reminders(dueOnly: false).items
                    return current() ? loaded : nil
                },
                onCreate: { note, iso, anchored in
                    guard current() else { return false }
                    let created = await wave7.createReminder(api: reminderAPI, conversationId: conversation.id, note: note, remindAtIso: iso, anchored: anchored)
                    return current() && created
                },
                onResolve: { id in if current() { wave7.resolveReminder(api: reminderAPI, id: id) } },
                onDelete: { id in if current() { wave7.deleteReminder(api: reminderAPI, id: id) } },
                onJump: { item in
                    guard current() else { return }
                    // R7 - web onReminderJump parity (chat-room.tsx:1093-1103):
                    // close the sheet first; a reminder anchored in THIS room
                    // jumps + flashes, another room navigates there with the
                    // jump target riding the established requestOpenRoom bridge
                    // (saved-library "open original" parity).
                    wave7.remindersOpen = false
                    guard let targetId = item.conversationId?.trimmingCharacters(in: .whitespacesAndNewlines),
                          !targetId.isEmpty else {
                        session.toasts.show("This reminder has no linked chat.")
                        return
                    }
                    let messageId = item.messageId?.trimmingCharacters(in: .whitespacesAndNewlines)
                    if targetId == conversation.id {
                        if let messageId, !messageId.isEmpty { viewModel.jumpTo(messageId) }
                    } else {
                        // No feature-owned fetch/task: the root resolver captures
                        // account/navigation generations and cancels superseded opens.
                        session.requestLinkedRoom(targetId, jumpMessageId: messageId)
                    }
                },
                anchored: wave7.reminderAnchor,
            )
            .id("\(epoch):\(conversation.id)")
        }
        .onChange(of: wave7.remindersOpen) { _, open in
            // R30-b - the header badge re-syncs after create/resolve/delete
            // inside the sheet (its list fetch is the sheet's own).
            if !open { viewModel.loadUpcomingReminderCount(session: session) }
        }
        .sheet(isPresented: $leaderboardOpen) {
            Wave7LeaderboardSheet(
                loadRoom: {
                    let client = session.api, epoch = session.sessionGeneration
                    let page = try? await client.leaderboard(conversationId: conversation.id)
                    guard !Task.isCancelled, session.sessionGeneration == epoch, session.viewer?.id == client.userId,
                          session.api.baseURL == client.baseURL, session.api.authToken == client.authToken else { return nil }
                    return page
                },
            )
        }
    }

    private var chatBodyStyled11: some View {
        chatBodyStyled10
        .sheet(item: Binding(
            get: { wave7.redPacketDetailId.map { Wave7PacketTarget(id: $0) } },
            set: { wave7.redPacketDetailId = $0?.id },
        )) { target in
            Wave7PacketDetailLoader(packetId: target.id, api: session.api)
        }
        .overlay(alignment: .bottom) {
            if let toast = wave7.toast {
                Text(toast)
                    .font(.subheadline)
                    .foregroundStyle(.white)
                    .padding(.horizontal, 16)
                    .padding(.vertical, 10)
                    .background {
                        Capsule().fill(wave7.toastIsError ? Color.red.opacity(0.92) : Color.black.opacity(0.85))
                    }
                    .padding(.bottom, 96)
                    .transition(.opacity)
            }
        }
        .task(id:"mask-tools:\(readVisitID):\(session.activeRoomId ?? ""):\(session.isForeground)") {
            guard openMaskControls,maskStudioVisit != readVisitID,maskStudioCurrent else{return}
            maskStudioVisit=readVisitID
            maskStudioOpen=true;composerFocused=false
            // Use the same room-owned proof task; don't run a competing snapshot.
            requestMaskStatusCheck()
        }
        .onChange(of: session.connected) { _, connected in
            if connected, !viewModel.maskControlReady, viewModel.maskAvailabilityCheck == .unconfirmed {
                requestMaskStatusCheck()
            }
        }
        .onChange(of: scenePhase) { _, phase in if phase != .active { maskStudioOpen = false; maskAvatarPreview = nil } }
        .onChange(of: maskStudioOpen) { _, open in if !open { maskAvatarPreview = nil } }
        .onChange(of: maskCanPreview) { _, ready in if !ready { maskAvatarPreview = nil } }
        .onAppear {
            let cardAPI = session.api, cardEpoch = session.sessionGeneration
            @MainActor func ownsGameCard() -> Bool {
                !Task.isCancelled && session.sessionGeneration == cardEpoch && session.viewer?.id == cardAPI.userId &&
                    session.api.baseURL == cardAPI.baseURL && session.api.authToken == cardAPI.authToken &&
                    cardAPI.authToken?.isEmpty == false
            }
            wave7.onCarrierMessage = { carrier in
                viewModel.injectCarrier(carrier)
            }
            wave7.cardRedPacketLoad = { id in try? await cardAPI.redPacketDetail(id) }
            wave7.cardGameLoad = { id in
                guard ownsGameCard() else { throw CancellationError() }
                let detail = try await cardAPI.gameDetail(id)
                guard ownsGameCard(), detail.match?.conversationId == conversation.id else { throw CancellationError() }
                return detail
            }
            wave7.cardTournamentLoad = { id in try await cardAPI.tournamentDetail(id) }
            wave7.cardGrab = { id in wave7.grabRedPacket(api: cardAPI, packetId: id) }
            wave7.cardMove = { matchId, cell, revision in
                guard ownsGameCard() else { return nil }
                let detail = await wave7.moveGame(api: cardAPI, matchId: matchId, cell: cell, expected: revision)
                return ownsGameCard() && detail?.match?.conversationId == conversation.id ? detail : nil
            }
            wave7.cardJoinGame = { matchId, revision in
                guard ownsGameCard() else { return nil }
                let detail = await wave7.joinGame(api: cardAPI, matchId: matchId, expected: revision)
                return ownsGameCard() && detail?.match?.conversationId == conversation.id ? detail : nil
            }
            // R7 - rematch: card hands the opponent id, the room supplies
            // conversation.id + api (in-flight spinner + toast ride wave7).
            wave7.cardRematch = { opponentId in
                guard ownsGameCard() else { return false }
                return await wave7.rematchGame(api: cardAPI, conversationId: conversation.id, opponentId: opponentId)
            }
            wave7.cardJoinTournament = { tid, revision in
                guard ownsGameCard() else { return false }
                return await wave7.joinTournament(api: cardAPI, tournamentId: tid, expected: revision) && ownsGameCard()
            }
            wave7.cardFinishTournament = { tid, revision in
                guard ownsGameCard() else { return false }
                return await wave7.finishTournament(api: cardAPI, tournamentId: tid, expected: revision) && ownsGameCard()
            }
            wave7.cardOpenDetail = { id in wave7.redPacketDetailId = id }
        }
    }

    private var chatBodyStyled12: some View {
        chatBodyStyled11
        .fullScreenCover(item: $lightbox) { target in
            MediaLightboxView(url: target.url, caption: target.caption, expiresAt: target.expiresAt, singleUse: target.singleUse,
                reviewedPhoto: target.reviewedPhoto, oncePhoto: target.oncePhoto, session: session)
        }
        .onReceive(session.messageVisibilityClock) { now in
            guard lightbox != nil, let id = lightboxMessageId else { return }
            let current = try? session.store?.message(id: id, now: now)
            if current == nil || current?.deletedAt != nil { lightbox = nil; lightboxMessageId = nil }
        }
        .modifier(PulseProfileOutputProtection(stop: viewModel.stopVoicePlayback))
        .onChange(of: scenePhase) { _, phase in
            if phase != .active {
                maskConsent = nil; maskAvatarPreview = nil
                viewModel.retireMaskPresentation()
                viewModel.stopVoicePlayback()
            }
        }
        .onChange(of: session.sessionGeneration) { _, _ in
            maskConsent = nil; maskAvatarPreview = nil
            viewModel.retireMaskPresentation()
        }
        .onChange(of: session.isForeground) { _, foreground in
            if !foreground { maskConsent = nil }
        }
        .onDisappear {
            maskConsent = nil; maskAvatarPreview = nil
            viewModel.retireMaskPresentation()
            // Wave 2 - honest teardown: a recording or playback must never
            // outlive the room (roomVisible off / conversation change).
            viewOnceTask?.cancel()
            viewModel.handleRoomDisappeared()
        }
    }

    private var chatBodyStyled13: some View {
        chatBodyStyled12
        .photosPicker(isPresented: $showPhotoPicker, selection: $photoItems,
            maxSelectionCount: PulseAttachmentDelivery.maximumPhotoBatchCount, selectionBehavior: .ordered, matching: .images)
        .fullScreenCover(isPresented: $showCamera, onDismiss: finishRoomCamera) {
            CameraPicker(onCapture: { image in
                guard let scope = cameraPickerReview, scope.currentStore(session) != nil else { return }
                cameraReviewJPEG = PulseMediaSupport.downscaledJPEGData(from: image, chat: scope.quality)
                if cameraReviewJPEG == nil { session.toasts.show("Couldn’t prepare the camera photo.") }
            }, onCancel: { cameraPickerReview = nil; cameraReviewJPEG = nil })
            .ignoresSafeArea()
        }
        .fileImporter(isPresented: $showFileImporter, allowedContentTypes: filePickerReview?.kind.fileTypes ?? PulseMediaSupport.documentTypes,
                      allowsMultipleSelection: false) { result in
            let review = filePickerReview
            filePickerReview = nil
            guard let review, review.scope.currentStore(session) != nil else { return }
            guard case .success(let urls) = result, let url = urls.first else {
                if case .failure = result { session.toasts.show("The selected file couldn’t be opened.") }
                return
            }
            viewModel.prepareRoomAttachment(review.scope, session: session) {
                switch review.kind {
                case .document: return try await PreparedRoomMedia.document(url)
                case .audio: return try await PreparedRoomMedia.audio(url)
                case .gif: return try await PreparedRoomMedia.gif(url)
                default: throw CocoaError(.userCancelled)
                }
            }
        }
    }

    private var chatBodyStyled14: some View {
        chatBodyStyled13
        .onChange(of: photoItems) { _, selection in
            guard !selection.isEmpty else { return }
            let scope = photoPickerReview
            photoPickerReview = nil
            photoItems = []
            guard let scope else { return }
            if selection.count == 1, let item = selection.first {
                viewModel.prepareRoomAttachment(scope, session: session) {
                    let jpeg = try await PulsePickedChatPhoto.load(item, quality: scope.quality)
                    return PreparedRoomMedia.photo(jpeg)
                }
            } else {
                composerFocused = false
                viewModel.prepareRoomPhotoBatch(selection, scope: scope, session: session)
            }
        }
        .onChange(of: viewModel.activeTopicId) { _, _ in viewModel.cancelRoomPhotoBatch() }
        .onChange(of: session.sessionGeneration) { _, _ in viewModel.cancelRoomPhotoBatch() }
        .onChange(of: session.isForeground) { _, foreground in
            if !foreground { viewModel.cancelRoomPhotoBatch() }
        }
        .onChange(of: session.recordingRecoveryRevision) { _, _ in
            viewModel.rehydrateStagedAttachment(session: session)
        }
        .onChange(of: session.activeRoomId) { _, active in
            if active == conversation.id {
                viewModel.rehydrateStagedAttachment(session: session)
                if !showCamera && cameraReviewJPEG != nil { finishRoomCamera() }
            }
        }
    }


    @State private var showPhotoPicker = false

    /// Wave 6 - the DM partner (safety entry + verified badge are DM-only,
    /// web parity: group rooms carry no safety number).
    private var dmPartner: WireConversationMember? {
        guard !conversation.isGroup else { return nil }
        return conversation.members.first(where: { $0.id != session.viewer?.id })
            ?? conversation.members.first
    }

    // ── F-SM-04 - the @-suggester popover (roster, top-5 prefix match) ──
    private func mentionPopover() -> some View {
        VStack(alignment: .leading, spacing: 0) {
            ForEach(Array(mentionCandidates.enumerated()), id: \.element.id) { index, member in
                Button {
                    pickMention(member)
                } label: {
                    HStack(spacing: 10) {
                        RowAvatar(
                            name: member.name,
                            colorName: member.color,
                            photoPath: member.avatar,
                            size: 26,
                        )
                        Text(member.name)
                            .font(.system(size: 13.5, weight: .medium))
                            .foregroundStyle(PulseTheme.titleOnPanel)
                            .lineLimit(1)
                        if member.id == session.viewer?.id {
                            Text("(you)")
                                .font(.system(size: 10, weight: .medium))
                                .foregroundStyle(PulseTheme.textTertiary)
                        }
                        Spacer()
                    }
                    .padding(.horizontal, 12)
                    .padding(.vertical, 8)
                    .contentShape(Rectangle())
                }
                .buttonStyle(.plain)
                .background(index == 0 ? PulseTheme.emberGlowBottom.opacity(0.10) : Color.clear)
                .accessibilityLabel("Mention \(member.name)")
            }
        }
        .background(RoundedRectangle(cornerRadius: 14, style: .continuous).fill(PulseTheme.seasonalSurfaceMaterial(.regularMaterial)))
        .overlay(RoundedRectangle(cornerRadius: 14, style: .continuous).strokeBorder(PulseTheme.hairlineStrong, lineWidth: 1))
        .shadow(color: .black.opacity(0.10), radius: 12, y: 4)
        .padding(.horizontal, 12)
        .padding(.bottom, 4)
        .accessibilityLabel("Mention suggestions")
    }

    // ── room-scoped signed search and exact result navigation ──
    private var roomSearchPanel: some View {
        let seasonal = PulseTheme.activeUiTheme.seasonalAppearance != nil
        return VStack(spacing: 0) {
            HStack(spacing: 8) {
                Image(systemName: "magnifyingglass")
                    .foregroundStyle(seasonal ? PulseTheme.emberGlowTop : Color.secondary)
                TextField(viewModel.activeTopicId == nil ? "Search this chat" : "Search this topic", text: $searchQuery)
                    .textFieldStyle(.plain)
                    .tint(PulseTheme.emberGlowTop)
                    .autocorrectionDisabled()
                    .submitLabel(.search)
                    .onSubmit { viewModel.searchInRoom(searchQuery, session: session) }
                    .onChange(of: searchQuery) { _, value in
                        viewModel.searchInRoom(value, session: session)
                    }
                if viewModel.searching {
                    ProgressView().controlSize(.small)
                }
            }
            .padding(.horizontal, 14)
            .padding(.vertical, 8)
            .background(PulseTheme.seasonalSurfaceMaterial())
            Divider()
            if !viewModel.searchResults.isEmpty {
                List(viewModel.searchResults, id: \.id) { hit in
                    Button {
                        guard viewModel.openRoomSearchHit(hit, session: session) else { return }
                        searchOpen = false
                        searchQuery = ""
                    } label: {
                        VStack(alignment: .leading, spacing: 2) {
                            Text(hit.searchSenderName)
                                .font(.caption.weight(.semibold))
                                .foregroundStyle(PulseTheme.emberGlowTop)
                            HighlightedSnippet(content: hit.content.flatMap { $0.isEmpty ? nil : $0 } ?? hit.fileName ?? "Attachment", query: searchQuery)
                                .lineLimit(2)
                        }
                    }
                    .listRowBackground(seasonal ? AnyView(PulseTheme.emberChrome.opacity(0.94)) : nil)
                }
                .listStyle(.plain)
                .scrollContentBackground(seasonal ? .hidden : .automatic)
                .frame(maxHeight: 220)
            }
            if let error = viewModel.roomSearchError {
                HStack {
                    Text(error).font(.caption).foregroundStyle(.secondary)
                    Spacer()
                    Button("Retry") { viewModel.retryRoomSearch(searchQuery, session: session) }.disabled(viewModel.searching)
                }.padding(12)
            } else if viewModel.roomSearchNext != nil {
                Button(viewModel.searching ? "Loading…" : "More results") { viewModel.loadMoreRoomSearch(session: session) }
                    .disabled(viewModel.searching).padding(8)
            } else if viewModel.roomSearchConfirmed && !viewModel.searching && viewModel.searchResults.isEmpty {
                Text("No matches found.").font(.caption).foregroundStyle(.secondary).padding(12)
            }
        }
        .onChange(of: viewModel.activeTopicId) { _, _ in viewModel.searchInRoom(searchQuery, session: session) }
        .onReceive(session.inboxSnapshots) { rooms in
            if !rooms.contains(where: { $0.id == conversation.id }) {
                viewModel.cancelRoomSearch(); searchQuery = ""; searchOpen = false
            }
        }
        .onDisappear { viewModel.cancelRoomSearch() }
        .transition(.move(edge: .top).combined(with: .opacity))
    }

    // ── pinned banner (newest pin; tap jumps, pin icon opens the list) ──
    @ViewBuilder
    private var pinnedBanner: some View {
        if let newest = viewModel.pins.last {
            Button {
                viewModel.openReviewedPin(newest, session: session)
                PulseHaptics.tap()
            } label: {
                HStack(spacing: 8) {
                    Image(systemName: "pin.fill")
                        .font(.caption)
                        .foregroundStyle(PulseTheme.amber)
                    Text(newest.interactionPreview ?? (newest.content.isEmpty ? "Pinned message" : newest.content))
                        .font(.caption)
                        .foregroundStyle(.secondary)
                        .lineLimit(1)
                    Spacer()
                    Image(systemName: "chevron.right")
                        .font(.caption2)
                        .foregroundStyle(.tertiary)
                }
                .padding(.horizontal, 14)
                .padding(.vertical, 7)
                .background(PulseTheme.seasonalSurfaceMaterial())
            }
            .buttonStyle(PulseButtonStyle())
            .simultaneousGesture(TapGesture())
            .overlay(alignment: .trailing) {
                Button {
                    pinsOpen = true
                } label: {
                    Image(systemName: "chevron.right")
                        .font(.caption2.weight(.semibold))
                        .foregroundStyle(.secondary)
                        .frame(width: 34, height: 34)
                        .contentShape(Rectangle())
                }
                .buttonStyle(.plain)
                .accessibilityLabel("All pinned messages")
                .padding(.trailing, 6)
            }
        }
    }

    private var pinsList: some View {
        let seasonal = PulseTheme.activeUiTheme.seasonalAppearance != nil
        return NavigationStack {
            List(viewModel.pins, id: \.id) { pin in
                Button {
                    pinsOpen = false
                    viewModel.openReviewedPin(pin, session: session)
                } label: {
                    VStack(alignment: .leading, spacing: 3) {
                        Text(pin.displayAuthorName)
                            .font(.caption.weight(.semibold))
                            .foregroundStyle(PulseTheme.emberGlowTop)
                        Text(WireConversationSummary.preview(of: pin))
                            .font(.subheadline)
                            .foregroundStyle(.primary)
                            .lineLimit(2)
                    }
                }
                .listRowBackground(seasonal ? AnyView(PulseTheme.emberChrome.opacity(0.88)) : nil)
            }
            .listStyle(.plain)
            .scrollContentBackground(seasonal ? .hidden : .automatic)
            .seasonalSubpage()
            .navigationTitle("Pinned messages")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .cancellationAction) {
                    Button("Close") { pinsOpen = false }
                }
            }
            .overlay {
                if viewModel.pins.isEmpty {
                    ContentUnavailableCompat(title: "Nothing pinned", systemImage: "pin", note: "Pin important messages to find them fast")
                }
            }
        }
        .presentationDetents([.medium, .large])
    }

    private var offlineStrip: some View {
        HStack(spacing: 6) {
            Image(systemName: "wifi.slash")
            Text("Offline - messages will queue")
        }
        .font(.caption2.weight(.medium))
        .foregroundStyle(.secondary)
        .frame(maxWidth: .infinity)
        .padding(.vertical, 5)
        .background(PulseTheme.amber.opacity(0.12))
    }

    // ── messages ─────────────────────────────────────────────
    private var historyAccent: Color {
        botanicalTheme.seasonalAppearance != nil ? PulseTheme.emberGlowTop : PulseTheme.accent
    }

    private var historyPageControl: some View {
        Button {
            viewModel.loadOlder(session: session)
        } label: {
            HStack(spacing: 8) {
                if viewModel.loadingOlder {
                    ProgressView().controlSize(.small).tint(historyAccent).accessibilityHidden(true)
                } else {
                    Image(systemName: "chevron.up").accessibilityHidden(true)
                }
                Text(viewModel.loadingOlder ? "Loading earlier messages…" : "Load earlier messages")
            }
            .font(.footnote.weight(.semibold))
            .foregroundStyle(historyAccent)
            .padding(.horizontal, 14)
            .frame(minHeight: 44)
            .background(Capsule().fill(PulseTheme.emberQuietFill(fallback: PulseTheme.rowFill)))
            .overlay(Capsule().strokeBorder(PulseTheme.hairlinePanel, lineWidth: 1).allowsHitTesting(false))
            .contentShape(Capsule())
        }
        .buttonStyle(.plain)
        .disabled(viewModel.loadingOlder)
    }

    // Only the first laid-out, hydrated river can choose an entry position.
    // Empty/loading geometry does not consume it. User or exact-link intent wins.
    private var mayPositionEntryRiver: Bool {
        !entryRiverPositioned && entryRiverHasRenderedRows && viewModel.phase == .loaded &&
            !viewModel.entryHasExactNavigationIntent && !viewModel.messages.isEmpty &&
            viewModel.activeTopicId == nil && departureEpoch == nil && !readSurfaceObscured &&
            scenePhase == .active && session.ready && session.isForeground &&
            session.sessionGeneration == viewModel.readSessionGeneration &&
            session.ownsRoomReadVisit(conversationId: conversation.id, entryID: readVisitID)
    }

    @MainActor private func positionEntryRiver(using proxy: ScrollViewProxy) async {
        guard mayPositionEntryRiver, let store = session.store else { return }
        let epoch = session.sessionGeneration, client = session.api
        let navigation = session.roomNavigationGeneration
        await Task.yield() // Let the first real row preference finish its layout transaction.
        guard !Task.isCancelled, mayPositionEntryRiver, session.roomNavigationGeneration == navigation,
              session.ownsSignedRoomRead(client, generation: epoch, store: store) else { return }
        let unreadID = unreadDividerIndex.flatMap {
            viewModel.messages.indices.contains($0) ? viewModel.messages[$0].id : nil
        }
        entryRiverPositioned = true
        var transaction = Transaction(animation: nil)
        transaction.disablesAnimations = true
        withTransaction(transaction) {
            if let unreadID { proxy.scrollTo(unreadID, anchor: .top) }
            else { proxy.scrollTo("tail", anchor: .bottom) }
        }
    }

    private func trackEntryLayout<Content: View>(of river: Content, height: CGFloat,
                                                   proxy: ScrollViewProxy) -> some View {
        river
        .onPreferenceChange(PulseRoomViewportKey.self) { layout in
            let visibleIDs = PulseReadViewport.visibleIDs(layout.messages, height: height)
            viewModel.updateReadViewport(visibleIDs: visibleIDs,
                tailVisible: PulseReadViewport.tailVisible(layout.tail, height: height))
            if !entryRiverHasRenderedRows && !visibleIDs.isEmpty { entryRiverHasRenderedRows = true }
        }
        .task(id: mayPositionEntryRiver) { await positionEntryRiver(using: proxy) }
        .simultaneousGesture(
            DragGesture(minimumDistance: 8).onChanged { drag in
                if !entryRiverPositioned && abs(drag.translation.height) > abs(drag.translation.width) {
                    entryRiverPositioned = true
                }
            }, including: entryRiverPositioned ? .none : .all)
        .onChange(of: viewModel.activeTopicId) { _, _ in entryRiverPositioned = true }
    }

    private var messagesList: some View {
        // O(n) visual clusters, computed once per river pass without
        // rekeying, merging or reordering transport rows.
        let unreadRow = unreadDividerIndex
        let clusterFlags = PulseSoftTimeline.clusters(viewModel.messages, unreadAt: unreadRow)
        let targets = Set([viewModel.jumpTargetId, viewModel.flashMessageId].compactMap { $0 })
        let allStacks = roomPhotoStacks(viewModel.messages, excluded: [], unreadRow: unreadRow) {
            viewModel.signedReplyCounts[$0.id] ?? viewModel.replyCount(for: $0)
        }
        let albums = RoomPhotoStackPlan(stacks: allStacks, expanded: expandedPhotoIds, targets: targets)
        let photoStacks = albums.folded
        return ScrollViewReader { proxy in
            GeometryReader { viewport in
                let river = ScrollView {
                    // Wave 8 - prefs density: cozy keeps the Wave-0 rhythm,
                    // compact tightens the river (web chat-room density parity).
                    LazyVStack(spacing: prefs.density == .cozy ? 8 : 5) {
                        if viewModel.hasMore {
                            historyPageControl
                        }
                        if viewModel.messages.isEmpty && viewModel.phase == .loading {
                            ProgressView("Loading messages…")
                                .tint(historyAccent)
                                .padding(.top, 40)
                        }
                        ForEach(Array(viewModel.messages.enumerated()), id: \.element.id) { index, message in
                            if let stack = photoStacks[message.id] {
                                if stack.first?.id == message.id {
                                    photoStackRow(stack, at: index, unreadRow: unreadRow, clusterHead: clusterFlags[index].head)
                                }
                            } else {
                                // Type-check split: each row is its own view (Wave 1
                                // row carries media/thread/flash wiring).
                                RoomMessageRow(
                                    index: index,
                                    previous: index == 0 ? nil : viewModel.messages[index - 1],
                                    message: message,
                                    session: session,
                                    conversation: conversation,
                                    viewModel: viewModel,
                                    colorOf: colorOf,
                                    bubbleRadius: prefs.bubbleRadius,
                                    showUnreadDivider: (unreadDividerIndex ?? -1) == index,
                                    // Shorter inner gap, with the viewer's density preference.
                                    cluster: clusterFlags[index],
                                    clusterTighten: prefs.density == .cozy ? 5 : 3,
                                    clusterLead: index == 0 || index == unreadRow ? 0 : (prefs.density == .cozy ? 4 : 3),
                                    viewportWidth: viewport.size.width,
                                    collapseAlbumCount: albums.openHeads[message.id]?.count,
                                    onCollapseAlbum: {
                                        guard let members = albums.openHeads[message.id] else { return }
                                        expandedPhotoIds.subtract(members.map(\.id))
                                    },
                                    deliveryCue:message.allowsOrdinaryRoomMotion ? deliveryMotion.cue(for:message.id,scope:motionScope) : nil,
                                    onDelete: reviewMessageDeletion,
                                    onOpenImage: { openLightbox($0) },
                                    onOpenThread: { target in
                                        if target.deletedAt != nil {
                                            guard (viewModel.signedReplyCounts[target.id] ?? 0) > 0 else { return }
                                            retainedThreadRoot = target
                                        } else {
                                            threadJumpMessageId = nil; threadReadAuthority = PulseReadAuthority(); threadRoot = target
                                        }
                                    },
                                    onForward: { forwardSource = $0 },
                                    onInfo: { infoTarget = $0 },
                                    onViewOnce: { message in
                                        guard viewOnceTask == nil, lightbox == nil else { return }
                                        viewOnceTask = Task {
                                            defer { viewOnceTask = nil }
                                            let visit = readVisitID
                                            let granted = await session.consumeViewOnce(message) {
                                                session.ownsRoomReadVisit(conversationId: conversation.id, entryID: visit) &&
                                                    threadRoot == nil && lightbox == nil
                                            }
                                            guard !Task.isCancelled,
                                                  session.ownsRoomReadVisit(conversationId: conversation.id, entryID: visit) else { return }
                                            if let retained = try? session.store?.message(id: message.id), retained.viewedAt != nil,
                                               retained.imagePath == message.imagePath { viewModel.upsert(retained) }
                                            if let granted, granted.owns(session) {
                                                lightboxMessageId = granted.message.id
                                                lightbox = MediaLightboxTarget(url: nil, caption: "One-time photo",
                                                    expiresAt: granted.message.expiresAt, singleUse: true, oncePhoto: granted)
                                            }
                                        }
                                    },
                                    wave7: wave7,
                                    memberNames: memberNames,
                                    onWhoReacted: { message, emoji in
                                        // R3-A item 4 - chip tap → the who-reacted roster.
                                        whoReactedMessage = message
                                        whoReactedEmoji = emoji
                                        whoReactedOpen = true
                                    },
                                )
                                .environment(\.roomConfirmationScope,motionScope)
                                .environment(\.soundWordPlaybackScope, roomSoundWord)
                                .environment(\.pulseThreadMagicReader, roomMagicReader)
                                .environment(\.roomOwnDeleteCue,ownDeletion.cue)
                                .background(GeometryReader { geometry in
                                    Color.clear.preference(key: PulseRoomViewportKey.self,
                                        value: PulseRoomViewport(messages: [message.id: geometry.frame(in: .named("room-viewport"))]))
                                })
                            }
                        }
                        if viewModel.loadingOlder && !viewModel.messages.isEmpty {
                            ProgressView()
                                .padding(.vertical, 6)
                        }
                        if !viewModel.typers.isEmpty && session.connected && scenePhase == .active && !readSurfaceObscured {
                            HStack(spacing: 6) {
                                TypingDotsView()
                                Text(typersText)
                                    .font(.footnote)
                                    .foregroundStyle(roomAccent)
                            }
                            .frame(maxWidth: .infinity, alignment: .leading)
                            .padding(.horizontal, 16)
                        }
                        Color.clear.frame(height: 4).id("tail")
                            .background(GeometryReader { geometry in
                                Color.clear.preference(key: PulseRoomViewportKey.self,
                                    value: PulseRoomViewport(tail: geometry.frame(in: .named("room-viewport"))))
                            })
                    }
                    // Section 15 item 7: identity anchoring for prepends (the
                    // ThreadView contract) - rows already carry stable ids via
                    // ForEach(id: \.element.id).
                    .scrollTargetLayout()
                    .padding(.horizontal, ChatMeasure.gutter)
                    .padding(.top, 12)
                    .padding(.bottom, 7)
                }
                .scrollPosition(id: $riverScrollPosition)
                .coordinateSpace(name: "room-viewport")
                .accessibilityIdentifier("native-chat-room-river")
                trackEntryLayout(of: river, height: viewport.size.height, proxy: proxy)
                .onDisappear { viewModel.updateReadViewport(visibleIDs: [], tailVisible: false) }
                .defaultScrollAnchor(.bottom)
                .onChange(of: viewModel.messages.last?.id) { _, _ in
                    viewModel.noteRiverChanged()
                }
                .onChange(of: viewModel.messages.count) { _, _ in
                    // R26 - the missed-badge machine + tail-id pill arming run
                    // on every river change; the auto-scroll only fires while
                    // the viewer sits at the bottom (web nearBottomRef parity -
                    // reading history is never yanked to the tail).
                    viewModel.noteRiverChanged()
                    if (entryRiverPositioned || viewModel.entryHasExactNavigationIntent) && viewModel.isTailVisible {
                        withAnimation(reduceMotion || prefs.reducedMotion || prefs.animationIntensity == .still ? nil : .easeOut(duration: 0.22)) {
                            proxy.scrollTo("tail", anchor: .bottom)
                        }
                    }
                }
                .onChange(of: viewModel.jumpRequestRevision) { _, _ in
                    guard let target = viewModel.jumpTargetId else { return }
                    entryRiverPositioned = true
                    expandedPhotoIds.insert(target)
                    proxy.scrollTo(target, anchor: .center)
                }
                // Section 15 item 7: capture the pre-load top row when a history
                // fetch starts (any trigger), then re-anchor to it once the
                // merged page lands - the reader keeps reading the same row.
                .onChange(of: viewModel.loadingOlder) { _, loading in
                    if loading {
                        // Initial hydration can also instantiate the oldest row.
                        // Never restore that provisional top over entry positioning.
                        riverPrependAnchor = entryRiverPositioned || viewModel.entryHasExactNavigationIntent
                            ? viewModel.messages.first?.id : nil
                    } else if let anchor = riverPrependAnchor, anchor != viewModel.messages.first?.id {
                        riverPrependRevision += 1
                    }
                }
                .task(id: riverPrependRevision) {
                    guard let id = riverPrependAnchor, riverPrependRevision > 0 else { return }
                    await Task.yield() // let the merged rows enter the layout
                    guard !Task.isCancelled else { return }
                    proxy.scrollTo(photoStacks[id]?.first?.id ?? id, anchor: .top)
                }
                // R26 - Telegram-style jump-to-latest pill (web chat-room
                // :4527-4568 parity): armed on off-screen arrivals, badge shows
                // the missed count, tap lands on the tail.
                .overlay(alignment: .bottom) {
                    jumpPill(proxy: proxy)
                }
            }
        }
    }

    private func photoStackRow(_ photos: [WireChatMessage], at index: Int, unreadRow: Int?, clusterHead: Bool) -> some View {
        let first = photos[0]
        let mine = first.senderId == session.viewer?.id
        let previous = index == 0 ? nil : viewModel.messages[index - 1]
        return VStack(alignment: mine ? .trailing : .leading, spacing: 4) {
            if unreadRow == index {
                UnreadDividerRow().padding(.vertical, 4)
            }
            if index == 0 || PulseFormat.dayLabel(previous?.createdAt) != PulseFormat.dayLabel(first.createdAt) {
                CapsuleLabel(PulseFormat.dayLabel(first.createdAt))
                    .frame(maxWidth: .infinity)
                    .padding(.vertical, 4)
            }
            if clusterHead {
                Text(PulseFormat.clockTime(first.createdAt))
                    .font(.caption2.monospacedDigit())
                    .foregroundStyle(roomQuietInk)
                    .padding(.leading, conversation.isGroup && !mine ? 34 : 3)
                    .padding(.trailing, 3)
            }
            HStack(alignment: .bottom, spacing: 6) {
                if conversation.isGroup, !mine, let sender = first.sender {
                    // Only ordinary, visible, non-anonymous photos are admitted to this stack.
                    RowAvatar(name: sender.name, colorName: sender.color, photoPath: sender.avatar,
                        size: 28, avatarShape: .circle, personID: sender.id)
                        .accessibilityHidden(true)
                }
                VStack(alignment: mine ? .trailing : .leading, spacing: 3) {
                    if conversation.isGroup, !mine, clusterHead, let sender = first.sender {
                        Text(sender.name).font(.caption.weight(.medium)).foregroundStyle(softRoom ? PulseSoftSurface.quiet : .white.opacity(0.82))
                    }
                    RoomPhotoStack(photos: photos, mine: mine, session: session) {
                        expandedPhotoIds.formUnion(photos.map(\.id))
                    }
                    if mine {
                        // The folded album contains multiple server rows; one
                        // per-message read proof cannot stand for all photos.
                        RoomDeliveryStatus(pending: false, seen: false, label: "", sentLabel: "Photos sent")
                    }
                }
            }
            .background(GeometryReader { geometry in
                let frame = geometry.frame(in: .named("room-viewport"))
                Color.clear.preference(key: PulseRoomViewportKey.self,
                    value: PulseRoomViewport(messages: Dictionary(uniqueKeysWithValues: photos.map { ($0.id, frame) })))
            })
        }
        .onAppear {
            if index == 0 { viewModel.loadOlder(session: session) }
        }
    }

    // ── R2-B - jump pill · unread divider index · recap card · veil ──

    /// The tap-time anchor (frozen in the view model) drives the divider
    /// row index - nil when there is nothing unread or nothing qualifies.
    private var unreadDividerIndex: Int? {
        viewModel.unreadDividerRow(viewerId: session.viewer?.id)
    }

    @ViewBuilder
    private func jumpPill(proxy: ScrollViewProxy) -> some View {
        if viewModel.showJumpPill {
            Button {
                PulseHaptics.tap()
                entryRiverPositioned = true
                withAnimation(.pulse(.pulseSoft, reduceMotion: reduceMotion)) {
                    proxy.scrollTo("tail", anchor: .bottom)
                }
            } label: {
                HStack(spacing: 6) {
                    Text("New messages")
                        .font(.caption.weight(.semibold))
                    Image(systemName: "arrow.down")
                        .font(.system(size: 11, weight: .bold))
                    if viewModel.missedCount > 0 {
                        Text(PulseRoomParityLogic.missedBadgeText(viewModel.missedCount))
                            .font(.system(size: 10, weight: .bold, design: .rounded).monospacedDigit())
                            .padding(.horizontal, 4)
                            .frame(minWidth: 18, minHeight: 18)
                            .background(Circle().fill(.white))
                            .foregroundStyle(PulseTheme.emberGlowTop)
                    }
                }
                .padding(.leading, 12)
                .padding(.trailing, 14)
                .padding(.vertical, 8)
                .foregroundStyle(.white)
                .background(Capsule().fill(PulseTheme.emberGlowTop))
                .shadow(color: PulseTheme.emberGlowTop.opacity(0.35), radius: 8, y: 3)
            }
            .buttonStyle(PulseButtonStyle())
            .frame(maxWidth: .infinity, alignment: .trailing)
            .padding(.horizontal, 12)
            .padding(.bottom, 6)
            .transition(.opacity.combined(with: .scale(scale: 0.9)))
            .accessibilityLabel(viewModel.missedCount > 0
                ? "Jump to newest messages - \(viewModel.missedCount) new"
                : "Jump to newest messages")
        } else {
            Color.clear.frame(height: 0)
            .accessibilityHidden(true)
        }
    }

    /// R34-b - the recap card (web :4835-4905 parity): sparkles chip, the
    /// "Summarizing…" loading state, the bullet summary with a copy button,
    /// and a dismiss control; auto-dismiss is armed by the view model.
    @ViewBuilder
    private var recapCard: some View {
        let tint = PulseTheme.activeUiTheme.seasonalAppearance != nil ? PulseTheme.emberGlowTop : PulseTheme.violet700
        HStack(alignment: .top, spacing: 10) {
            Image(systemName: "sparkles")
                .font(.system(size: 13, weight: .semibold))
                .foregroundStyle(tint)
                .frame(width: 28, height: 28)
                .background(Circle().fill(tint.opacity(0.12)))
            VStack(alignment: .leading, spacing: 4) {
                HStack(spacing: 6) {
                    Text("AI recap")
                        .font(.caption.weight(.bold))
                    Spacer()
                    if case .ready(_, let basedOn)? = viewModel.recap {
                        Text("Based on \(basedOn) messages")
                            .font(.caption2.weight(.medium))
                            .foregroundStyle(.secondary)
                        Button {
                            viewModel.copyRecap()
                        } label: {
                            Image(systemName: "doc.on.doc")
                                .font(.system(size: 11, weight: .semibold))
                        }
                        .buttonStyle(.plain)
                        .tint(PulseTheme.emberGlowTop)
                        .accessibilityLabel("Copy recap")
                    }
                    Button {
                        viewModel.dismissRecap()
                    } label: {
                        Image(systemName: "xmark")
                            .font(.system(size: 11, weight: .semibold))
                            .foregroundStyle(.secondary)
                    }
                    .buttonStyle(.plain)
                    .accessibilityLabel("Dismiss recap")
                }
                switch viewModel.recap {
                case .loading:
                    HStack(spacing: 6) {
                        ProgressView().controlSize(.mini)
                        Text("Reading the room…")
                            .font(.caption.weight(.medium))
                            .foregroundStyle(.secondary)
                    }
                case .ready:
                    Text(viewModel.recapText ?? "-")
                        .font(.caption)
                        .foregroundStyle(.primary)
                        .lineSpacing(3)
                        .textSelection(.enabled)
                        .frame(maxWidth: .infinity, alignment: .leading)
                case nil:
                    EmptyView()
                }
            }
        }
        .padding(12)
        .background(RoundedRectangle(cornerRadius: 18, style: .continuous).fill(PulseTheme.seasonalSurfaceMaterial(.regularMaterial)))
        .overlay(
            RoundedRectangle(cornerRadius: 18, style: .continuous)
                .strokeBorder(PulseTheme.hairlineStrong, lineWidth: 1),
        )
        .accessibilityElement(children: .contain)
        .accessibilityLabel("AI recap")
    }

    /// R38/R42 - the veil engages when EITHER flag is on; on iOS the
    /// "unfocused" state is scenePhase != .active (app switcher, another
    /// app, lock - web blur/hidden parity).
    private var veilEngaged: Bool {
        PulseScreenSecurityPolicy.shouldCover(room: viewModel.freshRoomScreenPrivacy,
            personal: session.prefs?.screenPrivacy[conversation.id], active: scenePhase == .active)
    }

    private var veilCover: some View {
        ZStack {
            Rectangle().fill(PulseTheme.emberChrome)
            VStack(spacing: 10) {
                Image(systemName: "eye.slash")
                    .font(.system(size: 18, weight: .medium))
                    .foregroundStyle(PulseTheme.emberGlowTop)
                    .frame(width: 44, height: 44)
                    .background(Circle().fill(PulseTheme.emberGlowTop.opacity(0.12)))
                Text("Screen security is on")
                    .font(.subheadline.weight(.semibold))
                Text("Messages are hidden while Pulse is not focused")
                    .font(.caption2)
                    .foregroundStyle(.secondary)
                    .multilineTextAlignment(.center)
            }
            .padding(24)
            .background(RoundedRectangle(cornerRadius: 24, style: .continuous).fill(.thinMaterial))
            .padding(28)
        }
        .accessibilityElement(children: .combine)
        .accessibilityLabel("Screen security is on - messages are hidden while Pulse is not focused")
    }

    private func openLightbox(_ message: WireChatMessage, singleUse: Bool = false) {
        guard message.deletedAt == nil, PulseRemediationLogic.isAlive(message.expiresAt),
              singleUse || message.viewOnce != true || message.senderId == session.viewer?.id else { return }
        if !singleUse && message.viewOnce != true && message.kind == "image" &&
            AnuxeveGIF.uploadPath(message.imagePath) == nil {
            guard message.conversationId == conversation.id, !message.id.hasPrefix("local_") else { return }
            lightboxMessageId = message.id
            lightbox = MediaLightboxTarget(url: nil, caption: message.content, expiresAt: message.expiresAt, reviewedPhoto: message)
            return
        }
        guard let url = PulseMediaOpener.url(for: message) else {
            session.toasts.show("Media unavailable")
            return
        }
        lightboxMessageId = message.id
        lightbox = MediaLightboxTarget(url: url, caption: message.content, expiresAt: message.expiresAt, singleUse: singleUse)
    }

    private var typersText: String {
        let names = viewModel.typers.map(\.userName).filter { !$0.isEmpty }
        if names.isEmpty { return "typing…" }
        if names.count == 1 { return "\(names[0]) is typing" }
        return "\(names.count) people are typing"
    }

    private func colorOf(senderId: String) -> Color {
        let member = conversation.members.first { $0.id == senderId }
        return PulseTheme.color(named: member?.color)
    }

    private func errorStrip(_ text: String) -> some View {
        PulseRecoveryNotice(message: text, onAction: { Task { await viewModel.retry(session: session) } })
            .padding(.horizontal, 12).padding(.bottom, 4)
    }

    // ── composer ─────────────────────────────────────────────
    // D31 hold-to-record: the trailing slot (voiceSendSlot) is ALWAYS mounted
    // in the same HStack position - idle mic, recording send-arrow and plain
    // send are the SAME view with a swapped glyph - so a press gesture that
    // starts on the mic survives the recording bar appearing, and release
    // still lands where the finger went down.
    private var composer: some View {
        VStack(spacing: 0) {
            // R5-A Item 6 - the scheduled chip above the composer (web
            // chat-room.tsx:4726-4744): "{next} · {count} pending - tap to
            // manage", tap opens the manager sheet (the dead manager entry
            // point now has a real affordance too).
            if let chipText = viewModel.scheduledChipText {
                Button {
                    PulseHaptics.tap()
                    scheduledManagerOpen = true
                } label: {
                    HStack(spacing: 6) {
                        Image(systemName: "calendar.badge.clock")
                            .font(.system(size: 12, weight: .semibold))
                        Text(chipText)
                            .font(.system(size: 11, weight: .medium))
                            .lineLimit(1)
                            .multilineTextAlignment(.leading)
                        Spacer()
                    }
                    .padding(.horizontal, 14)
                    .padding(.vertical, 7)
                    .background(PulseTheme.amber.opacity(0.10))
                    .contentShape(Rectangle())
                }
                .buttonStyle(.plain)
                .foregroundStyle(PulseTheme.amber)
                .accessibilityLabel("Scheduled sends: \(chipText)")
            }
            if micDenied {
                deniedNotice(
                    "Microphone access is off - voice notes need it. Hold-to-record unlocks once it's on.",
                ) { micDenied = false }
            }
            if cameraDenied {
                deniedNotice("Camera access is off - allow it to take photos for this chat.") { cameraDenied = false }
            }
            // R2-D - the F-MS-20 slow-mode countdown: the chip appears the
            // moment the server's 429 arms the lock, counts the honest wait
            // down live (web chat-room.tsx slow-mode-chip parity) and
            // collapses when the ticker clears the lock.
            if viewModel.isSlowModeLocked {
                slowModeChip
            }
            // R3-A item 5 - the incognito hint (web anon-pill parity,
            // chat-room.tsx:4799-4833): groups only, X disarms the mask.
            if conversation.isGroup && viewModel.anonOn {
                incognitoPill
            }
            // R7 - topic filing pill (web chat-room.tsx:4663-4690): persistent
            // emerald pill above the composer while a topic view is active and
            // the composer is not editing - X stops filing (back to General).
            if conversation.isGroup,
               viewModel.activeTopicId != nil,
               viewModel.editingTarget == nil,
               let filingName = viewModel.topics.first(where: { $0.id == viewModel.activeTopicId })?.name {
                topicFilingPill(name: filingName)
            }
            if broadcastLocked {
                if viewModel.maskNeedsRefresh {
                    Button("Refresh mask state", action: requestMaskStatusCheck)
                        .buttonStyle(.borderless).disabled(viewModel.maskBusy || viewModel.maskAvailabilityCheck == .checking)
                } else if let active = viewModel.activeOwnedMask {
                    Button("End mask without revealing") {
                        reviewMaskChoice(active, reveal: false)
                    }.buttonStyle(.borderless).disabled(viewModel.maskBusy || viewModel.pendingMaskStart != nil)
                }
                // F-CH-04 - the broadcast lock replaces the composer row for
                // non-admins (verbatim web copy; input is gone, not disabled).
                HStack(spacing: 8) {
                    Image(systemName: "lock.fill")
                        .font(.system(size: 13, weight: .semibold))
                        .foregroundStyle(PulseTheme.emberGlowTop)
                    Text("Only admins can post")
                        .font(.system(size: 12, weight: .semibold))
                        .foregroundStyle(PulseTheme.textSecondary)
                }
                .frame(maxWidth: .infinity)
                .padding(.vertical, 12)
                .background(PulseTheme.seasonalSurfaceMaterial(.ultraThinMaterial))
                .accessibilityElement(children: .combine)
            } else if viewModel.dmBlocked {
                dmBlockedNotice
            } else if !veilEngaged && (viewModel.roomPhotoBatchProgress != nil || viewModel.roomPhotoBatch != nil) {
                roomPhotoBatchReview
            } else {
                composerRows
            }
        }
    }

    private var roomPhotoBatchReview: some View {
        VStack(alignment: .leading, spacing: 9) {
            if let progress = viewModel.roomPhotoBatchProgress {
                ProgressView(value: Double(progress.ready), total: Double(progress.total)) {
                    Text("Preparing photos (\(progress.ready) of \(progress.total))").font(.subheadline)
                }.tint(PulseTheme.emberGlowTop)
            }
            if let batch = viewModel.roomPhotoBatch {
                let topic = viewModel.topics.first { $0.id == batch.topicId }?.name
                Text(topic.map { "Send to \($0)" } ?? "Review photos for this chat")
                    .font(.subheadline.weight(.semibold))
                ScrollView(.horizontal, showsIndicators: false) {
                    HStack(spacing: 6) {
                        ForEach(Array(batch.photos.enumerated()), id: \.offset) { index, bytes in
                            if let image = UIImage(data: bytes) {
                                Image(uiImage: image).resizable().scaledToFill()
                                    .frame(width: 54, height: 62).clipShape(RoundedRectangle(cornerRadius: 7))
                                    .accessibilityLabel("Photo \(index + 1)")
                            }
                        }
                    }
                }
                Text("This sends regular photos. Pick one photo to add a caption or send it view-once.")
                    .font(.caption).foregroundStyle(.secondary)
            }
            HStack(spacing: 10) {
                Button("Cancel") { viewModel.cancelRoomPhotoBatch() }
                    .frame(minHeight: 44)
                Spacer()
                if let batch = viewModel.roomPhotoBatch {
                    Button("Send \(batch.photos.count) photos") {
                        guard !broadcastLocked, !veilEngaged else { return }
                        viewModel.sendRoomPhotoBatch(batch.id, session: session)
                    }
                    .buttonStyle(.borderedProminent)
                    .tint(PulseTheme.emberGlowTop)
                    .foregroundStyle(Color.black)
                    .frame(minHeight: 44)
                    .disabled(viewModel.isSlowModeLocked)
                    .accessibilityIdentifier("native-chat-send-photo-batch")
                }
            }
        }
        .padding(.horizontal, 13)
        .padding(.vertical, 8)
        .background(PulseTheme.emberChrome)
        .accessibilityIdentifier("native-chat-photo-batch-review")
    }

    /// R47 - blocked-pair DM dead-end notice (web chat-room.tsx:5035-5044
    /// copy verbatim: rose Ban glyph on the deep-glass strip). The composer
    /// is REPLACED, not disabled; the server's messages-POST 403 stays the
    /// enforcement - this is UX only.
    private var dmBlockedNotice: some View {
        HStack(spacing: 8) {
            Image(systemName: "minus.circle.fill")
                .font(.system(size: 13, weight: .semibold))
                .foregroundStyle(PulseTheme.rose)
            Text("You can no longer message this account")
                .font(.system(size: 12, weight: .semibold))
                .foregroundStyle(PulseTheme.textSecondary)
        }
        .frame(maxWidth: .infinity)
        .padding(.vertical, 12)
        .background(PulseTheme.seasonalSurfaceMaterial(.ultraThinMaterial))
        .accessibilityElement(children: .combine)
    }

    /// R2-D - slow-mode countdown chip (web chat-room.tsx:4758-4770 copy
    /// verbatim, Gauge glyph + mm:ss countdown); role=status/live so the
    /// remaining time is announced as it ticks.
    private var slowModeChip: some View {
        HStack(spacing: 6) {
            Image(systemName: "gauge")
                .font(.system(size: 12, weight: .semibold))
                .foregroundStyle(PulseTheme.emberGlowTop)
            Text("Slow mode - you can send again in \(PulseFormat.countdown(viewModel.slowModeRemainingSeconds))")
                .font(.system(size: 11.5, weight: .medium))
                .foregroundStyle(PulseTheme.textSecondary)
            Spacer(minLength: 0)
        }
        .padding(.horizontal, 14)
        .padding(.vertical, 7)
        .background(
            Capsule()
                .fill(PulseTheme.glassFill)
                .overlay(Capsule().strokeBorder(PulseTheme.hairlineStrong, lineWidth: 1)),
        )
        .padding(.horizontal, 14)
        .padding(.bottom, 6)
        .frame(maxWidth: .infinity)
        .accessibilityElement(children: .combine)
        .accessibilityLabel("Slow mode - you can send again in \(viewModel.slowModeRemainingSeconds) seconds")
    }

    /// R3-A item 5 - the incognito hint pill (web anon-pill :4809-4830 copy
    /// verbatim): emerald wash + mask glyph + "hides your name" line + an X
    /// that disarms. Only mounted while the mask is armed in a GROUP.
    private var incognitoPill: some View {
        HStack(spacing: 6) {
            Image(systemName: "theatermasks.fill")
                .font(.system(size: 12, weight: .semibold))
                .foregroundStyle(PulseTheme.emberGlowTop)
            Text("Incognito on - next message hides your name")
                .font(.system(size: 11.5, weight: .semibold))
                .foregroundStyle(PulseTheme.textSecondary)
            Spacer(minLength: 0)
            Button {
                PulseHaptics.tap()
                viewModel.anonOn = false
            } label: {
                Image(systemName: "xmark.circle.fill")
                    .font(.system(size: 13))
                    .foregroundStyle(PulseTheme.textTertiary)
            }
            .buttonStyle(.plain)
            .accessibilityLabel("Turn off incognito")
        }
        .padding(.horizontal, 12)
        .padding(.vertical, 6)
        .background(
            Capsule()
                .fill(PulseTheme.emberGlowTop.opacity(0.12))
                .overlay(Capsule().strokeBorder(PulseTheme.emberGlowTop.opacity(0.35), lineWidth: 1)),
        )
        .padding(.horizontal, 14)
        .padding(.bottom, 6)
        .frame(maxWidth: .infinity)
    }

    /// R7 - topic filing pill (web chat-room.tsx:4663-4690 copy verbatim:
    /// "Filing to #<name>", MessagesSquare glyph, X → back to General with
    /// haptic). Same glass style as the sibling incognito pill.
    private func topicFilingPill(name: String) -> some View {
        HStack(spacing: 6) {
            Image(systemName: "bubble.left.and.bubble.right.fill")
                .font(.system(size: 11, weight: .semibold))
                .foregroundStyle(PulseTheme.emberGlowTop)
            Text("Filing to #\(name)")
                .font(.system(size: 11.5, weight: .semibold))
                .foregroundStyle(PulseTheme.textSecondary)
                .lineLimit(1)
            Spacer(minLength: 0)
            Button {
                // setActiveTopic already haptics (web pill X parity) - no
                // second tap here.
                viewModel.setActiveTopic(nil, session: session)
            } label: {
                Image(systemName: "xmark.circle.fill")
                    .font(.system(size: 13))
                    .foregroundStyle(PulseTheme.textTertiary)
            }
            .buttonStyle(.plain)
            .accessibilityLabel("Stop filing to this topic - back to General")
        }
        .padding(.horizontal, 12)
        .padding(.vertical, 6)
        .background(
            Capsule()
                .fill(PulseTheme.emberGlowTop.opacity(0.12))
                .overlay(Capsule().strokeBorder(PulseTheme.emberGlowTop.opacity(0.35), lineWidth: 1)),
        )
        .padding(.horizontal, 14)
        .padding(.bottom, 6)
        .frame(maxWidth: .infinity)
    }

    // ── R3-A item 1 - the '/' palette wiring ─────────────────

    /// Web SlashPalette open-gate parity (chat-room.tsx:5200): the draft
    /// starts with '/' while the composer is in normal send mode. The
    /// @-suggester owns the popover slot when its candidates are visible.
    private var slashPaletteVisible: Bool {
        !broadcastLocked
            && !viewModel.dmBlocked
            && viewModel.editingTarget == nil
            && !viewModel.isRecording
            && !viewModel.maskTransmissionHeld
            && viewModel.armedInteraction == nil
            && mentionCandidates.isEmpty
            && viewModel.draft.trimmingCharacters(in: .whitespacesAndNewlines).hasPrefix("/")
    }

    /// Web runPaletteCommand parity (chat-room.tsx:3226-3330): the pick
    /// stages "/cmd + any typed args"; commands that take arguments wait for
    /// the send tap (the send path runs the SAME outcome machine), arg-less
    /// commands fire immediately through interpretSlashDraft so EVERY
    /// outcome (sheets / help / recap / remind / effects / errors) lands.
    private func pickSlashCommand(_ command: PulseRemediationLogic.SlashCommand) {
        if command.cmd.hasPrefix("/effects ") {
            let source = viewModel.draft.trimmingCharacters(in: .whitespacesAndNewlines)
            let parts = source.split(maxSplits: 1, whereSeparator: \.isWhitespace)
            var arguments = parts.count == 2 ? String(parts[1]).trimmingCharacters(in: .whitespacesAndNewlines) : ""
            // A fully typed effect name is a selector, not part of the message.
            if PulseRemediationLogic.isEffectCommand(source),
               case .effect(_, let content) = PulseRemediationLogic.applySlash(source, privateChat: !conversation.isGroup && conversation.isSelf != true) {
                arguments = content
            }
            viewModel.draft = command.cmd + " " + arguments
            composerFocused = true
            return
        }
        let typedArgs = slashArgs(from: viewModel.draft)
        viewModel.draft = typedArgs.isEmpty ? "\(command.cmd) " : "\(command.cmd) \(typedArgs)"
        guard command.args.isEmpty else {
            composerFocused = true
            return
        }
        _ = viewModel.interpretSlashDraft(session: session)
    }

    /// The args after the leading "/token" (web replace(/^\/\S*\s*/, '')
    /// parity) - no closure predicates, plain token walk.
    private func slashArgs(from draft: String) -> String {
        var pieces: [String] = []
        var droppedFirst = false
        for piece in draft.split(separator: " ") {
            if !droppedFirst && piece.hasPrefix("/") {
                droppedFirst = true
                continue
            }
            pieces.append(String(piece))
        }
        return pieces.joined(separator: " ").trimmingCharacters(in: .whitespacesAndNewlines)
    }

    @ViewBuilder
    private var composerTopBars: some View {
        let mask = viewModel.activeOwnedMask
        let allowed = viewModel.maskTransportAvailable && viewModel.maskAudienceEligible && conversation.broadcastMode != true
        let held = viewModel.maskTransmissionHeld
        let resolving = viewModel.maskNeedsRefresh || viewModel.maskBusy
        let cue = viewModel.maskSealCue.flatMap {
            scenePhase == .active && session.isForeground && !resolving &&
                ($0.sealed ? allowed && mask != nil : mask == nil) && $0.expiresAt > ContinuousClock().now ? $0 : nil
        }
        let notice = scenePhase == .active && session.isForeground && !resolving ? viewModel.maskActionNotice?.message : nil
        if let counts = viewModel.roomQueueCounts, counts.total > 0,
           session.sessionGeneration == viewModel.readSessionGeneration, scenePhase == .active,
           session.isForeground, session.ownsRoomReadVisit(conversationId: conversation.id, entryID: readVisitID) {
            Button(action: reviewChatQueue) {
                HStack(spacing: 8) {
                    (counts.rejected > 0 ? ChatInk.failed : ChatInk.pending).glyph(16)
                    Text(counts.label).font(.footnote.weight(.semibold)).fixedSize(horizontal: false, vertical: true)
                    Spacer(minLength: 4)
                    ChatInk.chevronRight.glyph(14)
                }
                .foregroundStyle(roomInk).padding(.horizontal, 12).frame(minHeight: 44)
                .background(softRoom ? PulseSoftSurface.panel : PulseTheme.emberChrome,
                    in: RoundedRectangle(cornerRadius: 14, style: .continuous))
            }
            .buttonStyle(.plain).padding(.horizontal, ChatMeasure.gutter)
            .accessibilityLabel(Text("Outbox for this chat: " + counts.label))
            .accessibilityIdentifier("native-chat-room-queue-summary")
        }
        if maskStudioOpen && maskStudioCurrent { maskStudio }
        if held || cue != nil || notice != nil {
            let status = viewModel.maskBusy ? "Confirming your mask. Your draft is kept." :
                resolving ? "Mask state needs confirmation. Nothing will send under your name." :
                notice ?? mask.map { allowed ? "Sending as \($0.alias) · Plain text only"
                    : "Masked sending is unavailable. End your mask to send under your name." }
                ?? "Mask ended without revealing."
            HStack(spacing: 8) {
                RoomMaskSealArtwork(sealed: mask != nil, cue: cue)
                    .frame(width: 22, height: 20)
                    .accessibilityHidden(true)
                Text(status).font(.caption.weight(.semibold)).foregroundStyle(.secondary)
                    .accessibilityAddTraits(.updatesFrequently)
                if viewModel.maskNeedsRefresh && !viewModel.maskBusy {
                    Button("Refresh", action: requestMaskStatusCheck)
                        .font(.caption).frame(minHeight: 44)
                } else if let mask, !viewModel.maskBusy {
                    Button("End mask…") { reviewMaskChoice(mask, reveal: false) }
                        .font(.caption).frame(minHeight: 44)
                        .accessibilityHint("End without revealing your identity.")
                }
            }
            .padding(.horizontal, 8)
            .frame(maxWidth: .infinity, alignment: .leading)
        }
        // R1-W2B F-MS-29 - the quick-phrase rail sits right above the
        // composer row (web spec row: "rail chips"; tap inserts the line).
        if !viewModel.quickPhrases.isEmpty {
            quickPhraseRail
        }
        if let editing = viewModel.editingTarget {
            editBar(editing)
        }
        if let problem = viewModel.treatmentReadError {
            HStack(alignment: .top) {
                Text(problem).font(.caption)
                Button("Check saved choice") { viewModel.checkInteractionDraft(session: session, reclaim: true) }.font(.caption)
            }.padding(.horizontal, 8)
        }
        if let armed = viewModel.armedInteraction, viewModel.treatmentReady {
            armedInteractionBar(armed)
            let presentation = roomSoundWord
            if armed != .soundword, removeEffectReview == nil, presentation.allowsControls,
               let preview = viewModel.interactiveDraftPreview(armed), preview.text.utf16.count <= 2000 {
                TryDraftInteraction(session: session, treatment: armed, text: preview.text, owns: preview.owns)
                    .id(preview.revision).id(preview.choice)
            }
            if armed == .soundword, removeEffectReview == nil, presentation.allowsControls,
               let preview = viewModel.interactiveDraftPreview(.soundword) {
                SoundWordBubble(content: preview.text, expiresAt: nil, allowWordTones: false,
                                draftPreview: true, ownsPlayback: {
                                    removeEffectReview == nil && presentation.stillCurrent() && preview.owns()
                                })
                    .id(preview.revision).id(preview.choice)
                    .padding(.horizontal, 8)
            }
        }
        if let reply = viewModel.replyTarget {
            replyBar(reply)
        }
        if let staged = viewModel.staged {
            stagedMediaBar(staged)
        }
    }

    private func armedInteractionBar(_ armed: ArmedInteraction) -> some View {
        HStack {
            VStack(alignment: .leading, spacing: 3) {
                Label(armed.title + (viewModel.treatmentNeedsReview ? " · saved draft" : " · next message"), systemImage: armed.symbol)
                    .font(.caption.weight(.semibold))
                Text(viewModel.treatmentNeedsReview ? "Choose how to send your next message." : armed.recipientHint)
                    .font(.caption2).foregroundStyle(.secondary)
                if viewModel.treatmentNeedsReview {
                    Button("Resume \(armed.title)") { viewModel.armInteraction(armed) }.font(.caption).frame(minHeight: 44)
                }
            }
            Spacer(minLength: 4)
            Button(viewModel.treatmentNeedsReview ? "Review plain text" : "Remove") {
                if viewModel.draft.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty && !viewModel.treatmentNeedsReview {
                    viewModel.cancelInteraction()
                } else { removeEffectReview = armed }
            }.font(.caption).frame(minHeight: 44)
        }.padding(.horizontal, 8)
            .alert("Use plain text instead?", isPresented: Binding(
                get: { removeEffectReview != nil }, set: { if !$0 { removeEffectReview = nil } }
            ), presenting: removeEffectReview) { reviewed in
                Button("Use plain text") {
                    removeEffectReview = nil
                    if scenePhase == .active && session.activeRoomId == conversation.id && viewModel.armedInteraction == reviewed {
                        viewModel.cancelInteraction()
                    }
                }
                Button("Keep effect", role: .cancel) { removeEffectReview = nil }
            } message: { reviewed in
                Text("If you send this draft after removing \(reviewed.title), it will arrive as an ordinary message. Nothing sends now.")
            }
            .onChange(of: scenePhase) { _, phase in
                if phase != .active { removeEffectReview = nil }
                if phase == .background {
                    viewModel.requireTreatmentReviewAfterBackground()
                    checkTreatmentOnReturn = true
                } else if phase == .active, checkTreatmentOnReturn {
                    checkTreatmentOnReturn = false
                    viewModel.checkInteractionDraft(session: session)
                }
            }
    }

    @ViewBuilder
    private var composerRows: some View {
            composerTopBars
            HStack(alignment: .bottom, spacing: 5) {
                if viewModel.isRecording {
                    // Recording bar replaces the composer TEXT (spec §1 row 11)
                    // - the trailing slot stays mounted for release-to-send.
                    VoiceRecordingBar(
                        elapsedText: PulseFormat.duration(viewModel.recordingElapsedMs),
                        amplitudes: viewModel.recordingAmplitudes,
                        cancelArmed: holdCancelArmed,
                        sending: viewModel.sendingVoice,
                        holding: holdStarted,
                        still: reduceMotion || prefs.reducedMotion || prefs.animationIntensity == .still,
                        onCancel: {
                            PulseHaptics.tap()
                            viewModel.cancelVoiceRecording()
                        },
                    )
                } else {
                    emberComposerCapsule
                }

                voiceSendSlot
                    // R2-D - mic/send refuses touches while the slow-mode
                    // window runs (web disabled={slowRemaining > 0} parity).
                    .opacity(viewModel.isSlowModeLocked ? 0.45 : 1)
                    .allowsHitTesting(!viewModel.isSlowModeLocked)
            }
            .padding(.horizontal, ChatMeasure.gutter)
            .padding(.top, 5)
            .padding(.bottom, 7)
            .background(alignment: .bottom) {
                LinearGradient(colors: [.clear, composerPlane.opacity(0.99)],
                    startPoint: .top, endPoint: .bottom)
                    .ignoresSafeArea(edges: .bottom)
                    .allowsHitTesting(false)
            }
    }

    /// The sticker-shaped glyph opens the existing feature menu;
    /// Camera and the recorder retain their independent actions.
    private var emberComposerCapsule: some View {
        let shape = RoundedRectangle(cornerRadius: 20, style: .continuous)
        return PulseAdaptiveComposerRow {
            attachMenu
        } editor: {
            PulseComposerInput(text: $viewModel.draft,
                focused: Binding(get: { composerFocused }, set: { composerFocused = $0 }),
                placeholder: viewModel.editingTarget != nil ? "Edit message" : "Type here", session: session,
                textColor: UIColor(roomInk), placeholderColor: UIColor(roomQuietInk),
                accessibilityInputName: viewModel.editingTarget == nil ? "Message" : "Edit message",
                darkSurface: !softRoom || colorScheme == .dark, caret: composerCaret,
                accessibilityID: "native-chat-composer-editor", minimumTouchHeight: ChatMeasure.action)
            .onChange(of: viewModel.draft) { _, _ in viewModel.draftChanged(session: session) }
            .disabled(viewModel.staged != nil)
            // R2-D - the composer is VISIBLY locked while the
            // slow-mode window runs (web send/mic disabled parity).
            .disabled(viewModel.isSlowModeLocked)
            .opacity(viewModel.isSlowModeLocked ? 0.55 : 1)
            .overlay(alignment: .leading) {
                if viewModel.isSlowModeLocked {
                    Image(systemName: "lock.fill")
                        .font(.system(size: 11, weight: .semibold))
                        .foregroundStyle(roomQuietInk)
                        .padding(.leading, 16)
                        .transition(.opacity)
                }
            }
        } trailing: {
            Button {
                requestCamera()
            } label: {
                ChatInk.camera.glyph(20)
                    .foregroundStyle(roomInk)
                    .frame(width: 44, height: 44)
                    .contentShape(Rectangle())
            }
            .buttonStyle(.plain)
            .accessibilityLabel("Camera")
            .accessibilityIdentifier("native-chat-composer-camera")
        }
        .padding(.horizontal, 2)
        .padding(.vertical, 2)
        .frame(minHeight: ChatMeasure.action)
        .background(shape.fill(softRoom ? PulseSoftSurface.panel : PulseTheme.emberChrome))
        .overlay(shape.strokeBorder(PulseSoftSurface.stroke, lineWidth: 1).allowsHitTesting(false))
    }

    /// Plain text, edits and attachments use a real Button: moving a finger
    /// off the control cancels the press; VoiceOver and hardware activation
    /// use the very same action. Only the mic owns a continuous gesture.
    private var voiceSendSlot: some View {
        let slot = currentComposerSlot
        let mic = slot == .record
        let busy: Bool = { if case .working = slot { return true }; return false }()
        let seasonal = botanicalTheme.usesSeasonalChatChrome
        let color = mic ? (seasonal ? PulseTheme.emberGlowTop : PulseSoftSurface.ink)
                        : (seasonal ? PulseTheme.emberChrome : PulseSoftSurface.onAction)
        let fill = mic ? (seasonal ? PulseTheme.emberQuietFill(fallback: .white.opacity(0.13)) : PulseSoftSurface.control)
                       : (seasonal ? PulseTheme.emberGlowBottom : PulseSoftSurface.accent)
        let artwork = ZStack {
            if busy {
                ProgressView().tint(color)
            } else {
                (mic ? ChatInk.voice : viewModel.editingTarget != nil ? ChatInk.sent : ChatInk.send)
                    .glyph(20).foregroundStyle(color)
            }
        }
        .frame(width: 44, height: 44)
        .background(fill, in: RoundedRectangle(cornerRadius: 17, style: .continuous))
        .contentShape(Rectangle())

        return Group {
            if mic || holdStarted {
                // Keep this recognizer mounted when permission resolves and
                // isRecording flips during the original finger-down gesture.
                artwork.gesture(holdGesture)
                    .accessibilityElement(children: .ignore)
                    .accessibilityAddTraits(.isButton)
                    .accessibilityAction {
                        guard !holdStarted, composerActionCurrent, viewModel.canStartVoiceRecording else { return }
                        viewModel.startVoiceRecording(session: session)
                    }
            } else {
                Button(action: sendSlotTap) { artwork }.buttonStyle(.plain)
                    .accessibilityActions {
                        if viewModel.isRecording {
                            Button("Cancel voice note") { viewModel.cancelVoiceRecording() }
                        }
                    }
            }
        }
        .padding(.bottom, 2)
        .accessibilityLabel(Text(slot.label))
        .accessibilityIdentifier("native-chat-composer-voice-send")
        .disabled(!slot.enabled)
    }

    private var currentComposerSlot: PulseComposerSlot {
        .resolve(draft: viewModel.draft, editing: viewModel.editingTarget != nil, staged: viewModel.staged != nil,
                 canRecord: viewModel.canStartVoiceRecording, recording: viewModel.isRecording,
                 savingEdit: viewModel.savingEdit, sendingVoice: viewModel.sendingVoice, preparingAttachment: viewModel.uploading,
                 cooling: viewModel.isSlowModeLocked, effectTitle: viewModel.armedInteraction?.title)
    }

    private var composerActionCurrent: Bool {
        scenePhase == .active && session.isForeground && !viewModel.isSlowModeLocked &&
            !viewModel.uploading && !viewModel.sendingVoice &&
            session.ownsRoomReadVisit(conversationId: conversation.id, entryID: readVisitID)
    }

    /// D31 press-and-hold recorder gesture - minimumDistance 0 so a plain
    /// press counts; translation tracks the slide-to-cancel arm (leftward).
    private var holdGesture: some Gesture {
        DragGesture(minimumDistance: 0)
            .onChanged { value in
                if !holdStarted {
                    guard composerActionCurrent, viewModel.canStartVoiceRecording else { return }
                    holdStarted = true
                    holdCancelArmed = false
                    PulseHaptics.tap()
                    viewModel.startVoiceRecording(session: session)
                    return
                }
                let armed = value.translation.width < -80
                if armed != holdCancelArmed {
                    holdCancelArmed = armed
                    if armed { PulseHaptics.tap() }
                }
            }
            .onEnded { _ in
                guard holdStarted else { return }
                holdStarted = false
                let cancelled = holdCancelArmed
                holdCancelArmed = false
                viewModel.endVoiceHold(cancelled: cancelled || !composerActionCurrent, session: session)
            }
    }

    /// Slot tap - sends while recording (release already processed, e.g. the
    /// TCC prompt case) or the plain send/edit/staged dispatch when text mode.
    private func sendSlotTap() {
        guard !holdStarted, composerActionCurrent, currentComposerSlot.enabled else { return }
        if viewModel.maskTransmissionHeld {
            viewModel.send(session: session, maskPermitted: conversation.broadcastMode != true)
            return
        }
        if viewModel.isRecording {
            viewModel.finishAndSendVoice(session: session)
            return
        }
        guard !viewModel.canStartVoiceRecording else { return }
        PulseHaptics.tap()
        if viewModel.editingTarget != nil {
            viewModel.saveEdit(session: session)
        } else if viewModel.staged != nil {
            viewModel.sendStaged(session: session)
        } else {
            // R3-A item 1 - the send tap is a LIVE slash trigger (web Enter
            // parity: submit runs parseComposerInput first). A leading '/'
            // command is consumed by the outcome machine; plain text falls
            // through to the ordinary send.
            if viewModel.interpretSlashDraft(session: session) { return }
            viewModel.send(session: session, maskPermitted: conversation.broadcastMode != true)
        }
    }

    /// D30/D31 - the honest inline permission explainer (no crash, no dead
    /// end): an explanatory row above the composer with a Settings jump.
    private func deniedNotice(_ message: String, dismiss: @escaping () -> Void) -> some View {
        HStack(spacing: 8) {
            Image(systemName: "lock.fill")
                .font(.system(size: 12, weight: .semibold))
                .foregroundStyle(.orange)
            Text(message)
                .font(.caption)
                .foregroundStyle(.secondary)
                .frame(maxWidth: .infinity, alignment: .leading)
            Button("Settings") {
                if let url = URL(string: UIApplication.openSettingsURLString) {
                    UIApplication.shared.open(url)
                }
            }
            .font(.caption.weight(.semibold))
            Button {
                dismiss()
            } label: {
                Image(systemName: "xmark.circle.fill")
                    .foregroundStyle(.secondary)
            }
        }
        .padding(.horizontal, 14)
        .padding(.vertical, 6)
        .background(PulseTheme.seasonalSurfaceMaterial())
    }

    private func stampDestinationLabel(_ review: StickerReview) -> String {
        let room = conversation.isSelf == true ? "Saved messages" :
            conversation.isGroup ? (conversation.name ?? "Group") : (dmPartner?.name ?? "Chat")
        let topic = review.scope.topic.map { id in viewModel.topics.first { $0.id == id }?.name ?? "Original topic" }
        return [review.anonymous ? "Anonymous" : nil, room, topic, review.scope.reply == nil ? nil : "Reply"]
            .compactMap { $0 }.joined(separator: " · ")
    }

    private var canChooseSticker: Bool {
        scenePhase == .active && departureEpoch == nil && !veilEngaged && !broadcastLocked &&
        !viewModel.dmBlocked && !viewModel.maskTransmissionHeld && viewModel.editingTarget == nil &&
        viewModel.armedInteraction == nil && !viewModel.isSlowModeLocked && !viewModel.isRecording &&
        !viewModel.sendingVoice && viewModel.staged == nil && !viewModel.uploading &&
        (!viewModel.anonOn || conversation.isGroup)
    }

    private func openStamps() {
        guard canChooseSticker,
              let scope = ReviewedRoomMediaScope(session: session, room: conversation.id, visit: readVisitID,
                  topic: viewModel.activeTopicId, reply: viewModel.replyTarget?.id) else {
            session.toasts.show("Stickers aren’t available in this chat state. Your draft is unchanged.")
            return
        }
        stickerReview = StickerReview(scope: scope, anonymous: viewModel.anonOn)
    }

    private func beginLocationReview() {
        locationReview = viewModel.captureRoomPin(session: session)
        locationOpen = locationReview != nil
    }

    private func openRoomFile(_ kind: ReviewedRoomMediaKind) {
        guard let scope = viewModel.captureRoomAttachment(session), !showCamera, !showPhotoPicker, !showFileImporter else { return }
        filePickerReview = (kind, scope)
        showFileImporter = true
    }

    private func requestCamera() {
        guard let scope = viewModel.captureRoomAttachment(session), !showCamera, !showFileImporter, !showPhotoPicker else { return }
        guard CameraPicker.isAvailable else { session.toasts.show("This device has no available camera."); return }
        let ticket = UUID()
        cameraPickerReview = scope; cameraReviewJPEG = nil; cameraRequest = ticket
        CameraPicker.requestAccess { granted in
            Task { @MainActor in
                guard cameraRequest == ticket, cameraPickerReview?.id == scope.id, scope.currentStore(session) != nil else { return }
                if !granted { cameraPickerReview = nil; cameraDenied = true; return }
                for _ in 0..<12 {
                    guard cameraRequest == ticket, cameraPickerReview?.id == scope.id,
                          scope.currentStore(session) != nil, UIApplication.shared.applicationState != .background else { break }
                    if scope.currentStore(session, requireVisible: true) != nil && UIApplication.shared.applicationState == .active {
                        showCamera = true; return
                    }
                    try? await Task.sleep(nanoseconds: 60_000_000)
                }
                if cameraRequest == ticket { cameraPickerReview = nil }
            }
        }
    }

    private func finishRoomCamera() {
        guard let scope = cameraPickerReview else { return }
        guard let jpeg = cameraReviewJPEG else { cameraPickerReview = nil; return }
        guard scope.currentStore(session, requireVisible: true) != nil else { return }
        cameraPickerReview = nil; cameraReviewJPEG = nil
        viewModel.prepareRoomAttachment(scope, session: session) { PreparedRoomMedia.photo(jpeg) }
    }

    @State private var attachmentMenuReadID = UUID()
    @State private var roomOutboxOpen = false
    @State private var roomQueueReview: ChatRoomQueueReview?

    private func reviewChatQueue() {
        guard scenePhase == .active, departureEpoch == nil,
              let scope = ReviewedRoomMediaScope(session: session, room: conversation.id, visit: readVisitID) else { return }
        composerFocused = false
        viewModel.readSurfaceObscured = true
        session.setVisibleReadBoundaries(conversationId: conversation.id, messageIds: [])
        roomQueueReview = ChatRoomQueueReview(scope: scope)
    }

    private var attachMenu: some View {
        PulseAttentionMenu(symbol: "square", title: "Chat features",
            enabled: viewModel.editingTarget == nil, makeMenu: { attachmentActions },
            visibilityChanged: { session.setTransientReadObscured(attachmentMenuReadID, $0) },
            integrated: true, templateAsset: ChatInk.features.asset)
            .frame(width: 44, height: 44)
            .accessibilityIdentifier("native-chat-composer-features")
    }

    private struct MaskChoice: Identifiable {
        let id: String, title: String, symbol: String
        var avatar: String? = nil
        var run: (() -> Void)? = nil
    }

    private var maskStudioCurrent: Bool {
        conversation.isGroup && conversation.id.hasPrefix("g_") && scenePhase == .active && session.isForeground &&
        session.ownsRoomReadVisit(conversationId:conversation.id,entryID:readVisitID) &&
        viewModel.acceptsAttachmentSession(session,conversationId:conversation.id)
    }

    private var maskStatusReadCurrent: Bool { maskStudioCurrent && !maskStatusAppLock.needsLock }

    private func requestMaskStatusCheck() {
        guard maskStatusReadCurrent, !viewModel.maskBusy,
              viewModel.maskAvailabilityCheck != .checking else { return }
        maskStatusRetry = UUID()
    }

    private func maskChoiceCurrent(_ review: MaskConsentReview) -> Bool {
        let mask = review.mask
        guard maskStudioCurrent, review.scope.room == conversation.id, review.scope.visit == readVisitID,
              let store = review.scope.currentStore(session, requireVisible: true),
              session.ownsSignedRoomRead(session.api, generation: review.scope.signed.epoch, store: store),
              viewModel.maskControlReady, !viewModel.maskBusy, viewModel.pendingMaskStart == nil,
              mask.revealedAt == nil else { return false }
        if review.reveal {
            return viewModel.maskTransportAvailable && !viewModel.maskNeedsRefresh && conversation.broadcastMode != true &&
                (viewModel.ownedMasks.contains(mask) || viewModel.maskArchive?.sessions.contains(mask) == true)
        }
        return mask.endedAt == nil && viewModel.activeOwnedMask == mask
    }

    private func reviewMaskChoice(_ mask: WireNativeMaskSession, reveal: Bool) {
        guard maskConsent == nil, maskStudioCurrent,
              let scope = ReviewedRoomMediaScope(session: session, room: conversation.id, visit: readVisitID) else { return }
        let review = MaskConsentReview(scope: scope, mask: mask, reveal: reveal)
        if maskChoiceCurrent(review) {
            composerFocused = false
            maskConsent = review
        }
    }

    private func maskConsentSheet(_ review: MaskConsentReview) -> some View {
        let current = maskChoiceCurrent(review)
        return ScrollView {
            VStack(alignment: .leading, spacing: 16) {
                Text(review.reveal ? "Reveal your identity?" : "End this mask?")
                    .font(.headline).accessibilityAddTraits(.isHeader)
                if !current {
                    Text("This mask or its availability changed. Close and review masks again.")
                } else if review.reveal {
                    Text("Friends still in the group who were there when \(review.mask.alias) sent each message can see your name. You can’t undo this.")
                } else {
                    Text("Earlier masked messages keep their alias. After the change is confirmed, new messages use your name.")
                }
                VStack(alignment: .leading, spacing: 8) {
                    Button(review.reveal ? "Reveal identity" : "End without revealing",
                           role: review.reveal ? .destructive : nil) {
                        guard maskConsent?.id == review.id, maskChoiceCurrent(review) else { return }
                        maskConsent = nil
                        viewModel.changeOwnedMask(session: session, ending: review.mask, reveal: review.reveal)
                    }.buttonStyle(.bordered).frame(minHeight: 44).disabled(!current)
                    Button(review.reveal ? "Cancel" : "Keep mask", role: .cancel) {
                        if maskConsent?.id == review.id { maskConsent = nil }
                    }.buttonStyle(.bordered).frame(minHeight: 44)
                }
            }.padding(24).frame(maxWidth: .infinity, alignment: .leading)
        }.presentationDetents([.medium, .large])
    }

    private var maskCanPreview: Bool {
        maskStudioCurrent && viewModel.maskControlReady && !viewModel.maskBusy && !viewModel.maskNeedsRefresh &&
        viewModel.pendingMaskStart == nil && viewModel.activeOwnedMask == nil && viewModel.maskTransportAvailable &&
        viewModel.maskAudienceEligible && conversation.broadcastMode != true
    }

    private func previewMask(_ avatar: String) {
        guard maskCanPreview else { return }
        composerFocused = false
        maskAvatarPreview = avatar
        maskStudioOpen = true
    }

    // Both presentations use the very same session, recovery state and confirmed audience. Starting,
    // ending without disclosure, and irrevocably revealing an alias remain distinct operations.
    private var maskChoices: [MaskChoice] {
        guard maskStudioCurrent else{return []}
        var choices:[MaskChoice]=[]
        if viewModel.maskControlReady && !viewModel.maskBusy {
            if viewModel.maskTransportAvailable,conversation.broadcastMode != true,let pending=viewModel.pendingMaskStart {
                choices.append(MaskChoice(id:"retry:"+pending.id,title:"Retry \(pending.avatar.capitalized)",symbol:"arrow.clockwise",avatar:pending.avatar,
                    run:{viewModel.changeOwnedMask(session:session,starting:pending.avatar)}))
            } else if let active=viewModel.activeOwnedMask {
                choices.append(MaskChoice(id:"end:"+active.id,title:"End without revealing…",symbol:"pause.circle",
                    run:{reviewMaskChoice(active, reveal: false)}))
            } else if viewModel.maskTransportAvailable,viewModel.maskAudienceEligible,
                    conversation.broadcastMode != true,!viewModel.maskNeedsRefresh {
                for avatar in ["hare","heron","moth","fox"] {
                    choices.append(MaskChoice(id:"preview:"+avatar,title:"Preview \(avatar.capitalized)",symbol:"theatermasks",avatar:avatar,
                        run:{previewMask(avatar)}))
                }
            } else if viewModel.maskTransportAvailable,conversation.broadcastMode != true,!viewModel.maskNeedsRefresh {
                choices.append(MaskChoice(id:"audience",title:"Requires two other members, all accepted friends",symbol:"person.2"))
            }
            let shown=viewModel.maskArchive?.sessions ?? viewModel.ownedMasks
            for mask in shown where viewModel.maskTransportAvailable && !viewModel.maskNeedsRefresh &&
                conversation.broadcastMode != true && mask.revealedAt == nil && viewModel.pendingMaskStart == nil {
                choices.append(MaskChoice(id:"reveal:"+mask.id,title:"Reveal \(mask.alias)…",symbol:"person.crop.circle",
                    run:{reviewMaskChoice(mask, reveal: true)}))
            }
            if viewModel.canLoadOlderMasks && viewModel.pendingMaskStart==nil {
                choices.append(MaskChoice(id:"older",title:"Older masks",symbol:"clock.arrow.circlepath",
                    run:{Task{await viewModel.loadOlderMasks(session:session)}}))
            }
            if viewModel.maskArchive != nil {
                choices.append(MaskChoice(id:"recent",title:"Back to recent masks",symbol:"chevron.backward",
                    run:{viewModel.showRecentMasks()}))
            }
        }
        if !viewModel.maskBusy && viewModel.maskAvailabilityCheck != .checking {
            choices.append(MaskChoice(id:"refresh",title:"Refresh masks",symbol:"arrow.clockwise",
                run:requestMaskStatusCheck))
        }
        return choices
    }

    private var maskStudio: some View {
        VStack(alignment:.leading,spacing:6) {
            HStack {
                Label("Group Mask controls",systemImage:"theatermasks").font(.subheadline.weight(.semibold))
                    .accessibilityAddTraits(.isHeader)
                Spacer()
                Button("Close"){maskStudioOpen=false}.font(.caption).frame(minHeight:44)
            }
            Text("A mask gives your messages a room alias. Ending the mask doesn’t reveal your name.")
                .font(.caption).foregroundStyle(.secondary)
            if viewModel.maskBusy {Text("Confirming your choice…").font(.caption).accessibilityAddTraits(.updatesFrequently)}
            else if viewModel.maskNeedsRefresh { Text("Your last mask change needs confirmation.").font(.caption) }
            else if !viewModel.maskControlReady {
                switch viewModel.maskAvailabilityCheck {
                case .checking: Text("Checking Mask Mode…").font(.caption).accessibilityAddTraits(.updatesFrequently)
                case .verified: Text("Mask Mode isn’t available in this group right now.").font(.caption)
                case .notChecked, .unconfirmed: Text("Mask availability hasn’t been confirmed.").font(.caption)
                }
            }
            ScrollView {
                LazyVStack(alignment:.leading,spacing:2) {
                    if let avatar = maskAvatarPreview, maskCanPreview {
                        maskPreviewCard(avatar)
                    }
                    ForEach(maskChoices.filter { maskAvatarPreview == nil || !$0.id.hasPrefix("preview:") }) { choice in
                        if choice.run != nil {
                            Button {
                                guard maskStudioCurrent,!viewModel.maskBusy,
                                      let action=maskChoices.first(where:{$0.id==choice.id})?.run else{return}
                                action()
                            } label: {
                                HStack(spacing:8) {
                                    if let avatar=choice.avatar {MirrorMaskGlyph(avatar:avatar,size:24).accessibilityHidden(true)}
                                    else {Image(systemName:choice.symbol).frame(width:24).accessibilityHidden(true)}
                                    Text(choice.title).font(.subheadline)
                                }.frame(maxWidth:.infinity,minHeight:44,alignment:.leading).contentShape(Rectangle())
                            }.buttonStyle(.plain)
                        } else {Label(choice.title,systemImage:choice.symbol).font(.caption).foregroundStyle(.secondary)}
                    }
                }
            }.frame(maxHeight:164)
        }.padding(.horizontal,12).padding(.bottom,8)
    }

    private func maskPreviewCard(_ avatar: String) -> some View {
        VStack(alignment: .leading, spacing: 7) {
            HStack(spacing: 10) {
                MirrorMaskGlyph(avatar: avatar, size: 42)
                VStack(alignment: .leading, spacing: 3) {
                    Text("ONLY YOU SEE THIS PREVIEW").font(.caption2.weight(.semibold)).tracking(0.8)
                    Text(avatar.capitalized).font(.headline)
                }.frame(maxWidth: .infinity, alignment: .leading)
            }
            Text("Once confirmed, your new plain messages use this face and a room alias. Nothing has changed yet.")
                .font(.caption)
            ViewThatFits(in: .horizontal) {
                HStack { maskPreviewChoices(avatar) }
                VStack(alignment: .leading) { maskPreviewChoices(avatar) }
            }
        }.padding(10)
            .background(.primary.opacity(0.07), in: RoundedRectangle(cornerRadius: 12))
            .overlay(RoundedRectangle(cornerRadius: 12).strokeBorder(.primary.opacity(0.24)).allowsHitTesting(false))
    }

    @ViewBuilder private func maskPreviewChoices(_ avatar: String) -> some View {
        Button("Wear this mask") {
            guard maskStudioOpen, maskAvatarPreview == avatar, maskCanPreview else { return }
            maskAvatarPreview = nil
            viewModel.changeOwnedMask(session: session, starting: avatar)
        }.buttonStyle(.borderedProminent).frame(minHeight: 44)
        Button("Choose another") { maskAvatarPreview = nil }.frame(minHeight: 44)
    }

    private var attachmentActions: UIMenu {
        let epoch = session.sessionGeneration
        func item(_ title: String, _ symbol: String, _ action: @escaping () -> Void) -> UIAction {
            menuItem(title, UIImage(systemName: symbol), action)
        }
        func nativeItem(_ title: String, _ mark: ChatInk, _ action: @escaping () -> Void) -> UIAction {
            menuItem(title, UIImage(named: mark.asset)?.withRenderingMode(.alwaysTemplate), action)
        }
        func menuItem(_ title: String, _ image: UIImage?, _ action: @escaping () -> Void) -> UIAction {
            UIAction(title: title, image: image) { _ in
                guard session.sessionGeneration == epoch, session.activeRoomId == conversation.id,
                      viewModel.acceptsAttachmentSession(session, conversationId: conversation.id) else { return }
                action()
            }
        }
        var express: [UIMenuElement] = [
            item("Emoji", "smiley") { emojiPickerOpen = true },
            item("Explosive emoji", "sparkles") {
                guard !viewModel.maskTransmissionHeld, !broadcastLocked, scenePhase == .active,
                      let scope = ReviewedRoomMediaScope(session: session, room: conversation.id, visit: readVisitID,
                                                         topic: viewModel.activeTopicId) else { return }
                emojiTryout = EmojiTryout(scope: scope)
            },
            UIMenu(title: "Reaction objects", image: nil, children: PulseReactionObject.allCases.map { reaction in
                UIAction(title: reaction.rawValue, image: reaction.poster?.withRenderingMode(.alwaysOriginal)) { _ in
                    guard session.sessionGeneration == epoch, session.activeRoomId == conversation.id,
                          viewModel.acceptsAttachmentSession(session, conversationId: conversation.id) else { return }
                    viewModel.sendPaletteItem(reaction.rawValue, effect: PulseEmojiBurstStyle.wire, session: session)
                }
            }),
            UIMenu(title: "Effects", image: UIImage(systemName: "sparkles"), children: Self.expressEffects.map { effect in
                item(ArmedInteraction(rawValue: effect.name)?.title ?? effect.name.capitalized, effect.icon) {
                    if let armed = ArmedInteraction(rawValue: effect.name) { viewModel.armInteraction(armed) }
                    else { viewModel.sendEffect(effect: effect.name, session: session) }
                }
            }),
        ]
        if !conversation.isGroup, conversation.isSelf != true {
            express.insert(item("Whisperline", "bubble.left") {
                viewModel.armInteraction(.whisperline)
            }, at: 0)
        }
        if viewModel.maskControlReady {
            var choices:[UIMenuElement]=[item("Open mask controls","theatermasks") {
                guard maskStudioCurrent else{return}
                composerFocused=false;maskStudioOpen=true
            }]
            choices += maskChoices.map { choice in
                if choice.run != nil {
                    return item(choice.title,choice.symbol) {
                        guard maskStudioCurrent,!viewModel.maskBusy,
                              let action=maskChoices.first(where:{$0.id==choice.id})?.run else{return}
                        action()
                    }
                }
                return UIAction(title:choice.title,image:UIImage(systemName:choice.symbol),attributes:[.disabled]){_ in}
            }
            express.insert(UIMenu(title:"Mask Mode",image:UIImage(systemName:"theatermasks"),children:choices),at:0)
        } else if conversation.broadcastMode != true, maskStatusReadCurrent,
                  viewModel.maskAvailabilityCheck == .unconfirmed {
            let visit = readVisitID
            express.insert(item("Check Mask availability", "theatermasks") {
                guard readVisitID == visit, maskStatusReadCurrent, !viewModel.maskBusy,
                      viewModel.maskAvailabilityCheck == .unconfirmed else { return }
                composerFocused = false; maskStudioOpen = true
                requestMaskStatusCheck()
            }, at: 0)
        }
        if conversation.isGroup && !conversation.id.hasPrefix("g_") {
            express.append(item(viewModel.anonOn ? "Incognito on - tap to send under your name" : "Incognito",
                viewModel.anonOn ? "theatermasks.fill" : "theatermasks") {
                PulseHaptics.tap(); viewModel.anonOn.toggle()
            })
        }
        // Keep the first menu short enough to use with a software keyboard.
        // Secondary features keep their original guarded actions and system menu semantics.
        let more = UIMenu(title: "More tools", image: UIImage(systemName: "ellipsis.circle"), children: [
            UIMenu(title: "Files and location", image: UIImage(systemName: "paperclip"), children: [
                nativeItem("Document", .file) { openRoomFile(.document) },
                item("Audio file", "waveform") { openRoomFile(.audio) },
                nativeItem("Location", .location) { beginLocationReview() },
                item("GIF from device", "photo.on.rectangle") { openRoomFile(.gif) },
            ]),
            UIMenu(title: "Scheduled messages", image: UIImage(systemName: "calendar"), children: [
                item("Schedule send", "calendar.badge.clock") { scheduleOpen = true },
                nativeItem("Scheduled sends", .pending) { scheduledManagerOpen = true },
            ]),
            UIMenu(title: "Create together", image: UIImage(systemName: "square.and.pencil"), children: [
                item("New Poll", "chart.bar") { pollBuilderOpen = true },
                item("Whiteboard", "pencil.and.outline") { wave7.whiteboardOpen = true },
                item("Red packet", "gift.fill") { wave7.redPacketCreateOpen = true },
                item("Events", "calendar") { wave7.eventsOpen = true },
                item("Game", "gamecontroller") { wave7.gameCreateOpen = true },
                item("Tournament", "trophy") {
                    if conversation.isGroup { wave7.tournamentCreateOpen = true }
                    else { wave7.toast("Tournaments are for groups only", isError: true) }
                },
                item("Kanban", "square.stack.3d.up.fill") { wave7.kanbanOpen = true },
            ]),
            UIMenu(title: "Express", image: UIImage(systemName: "sparkles"), children: express),
        ])
        return UIMenu(children: [
            nativeItem("Stickers", .features) { openStamps() },
            nativeItem("Photo Library", .photo) {
                if !showFileImporter, !showCamera, let scope = viewModel.captureRoomAttachment(session) {
                    photoPickerReview = scope; showPhotoPicker = true
                }
            },
            nativeItem("Camera", .camera) { requestCamera() },
            more,
        ])
    }

    // ── R1-W2B F-MS-29 - the quick-phrase rail ───────────────
    // One-tap lines above the composer (tap inserts at the caret end); the
    // trailing "⋯" chip opens the manage sheet (add/delete rides the API).

    private var quickPhraseRail: some View {
        ScrollView(.horizontal, showsIndicators: false) {
            HStack(spacing: 8) {
                ForEach(viewModel.quickPhrases) { phrase in
                    Button {
                        insertPhrase(phrase)
                    } label: {
                        Text(phrase.text)
                            .font(.system(size: 12.5, weight: .semibold))
                            .foregroundStyle(PulseTheme.titleOnPanel)
                            .lineLimit(1)
                            .padding(.horizontal, 12)
                            .padding(.vertical, 7)
                            .background(Capsule().fill(Color(.secondarySystemBackground)))
                            .overlay(Capsule().strokeBorder(PulseTheme.hairlineStrong, lineWidth: 1))
                    }
                    .buttonStyle(PulseButtonStyle())
                    .disabled(viewModel.editingTarget != nil)
                    .accessibilityLabel("Insert \(phrase.text)")
                }
                Button {
                    PulseHaptics.tap()
                    phrasesOpen = true
                } label: {
                    Image(systemName: "ellipsis")
                        .font(.system(size: 12.5, weight: .bold))
                        .foregroundStyle(PulseTheme.emberGlowTop)
                        .frame(width: 30, height: 30)
                        .background(Capsule().fill(PulseTheme.emberGlowTop.opacity(0.10)))
                }
                .buttonStyle(PulseButtonStyle())
                .accessibilityLabel("Manage quick phrases")
            }
            .padding(.horizontal, 14)
            .padding(.vertical, 6)
        }
    }

    private func insertPhrase(_ phrase: WireQuickPhrase) {
        PulseHaptics.tap()
        let current = viewModel.draft
        guard !current.isEmpty else {
            viewModel.draft = phrase.text
            return
        }
        let needsSpace = !current.hasSuffix(" ") && !current.hasSuffix("\n")
        viewModel.draft = current + (needsSpace ? " " : "") + phrase.text
    }

    private func editBar(_ editing: WireChatMessage) -> some View {
        HStack(spacing: 8) {
            Image(systemName: "pencil")
                .font(.footnote)
                .foregroundStyle(PulseTheme.amber)
            VStack(alignment: .leading, spacing: 1) {
                Text("Editing message")
                    .font(.caption.weight(.semibold))
                    .foregroundStyle(PulseTheme.amber)
                Text(editing.content)
                    .font(.caption)
                    .foregroundStyle(.secondary)
                    .lineLimit(1)
            }
            Spacer()
            Button {
                viewModel.cancelEdit()
            } label: {
                Image(systemName: "xmark.circle.fill")
                    .foregroundStyle(.secondary)
                    .frame(width: 44, height: 44)
                    .contentShape(Rectangle())
            }
            .accessibilityLabel("Cancel edit")
            .accessibilityIdentifier("native-chat-cancel-edit")
        }
        .padding(.horizontal, 14)
        .padding(.vertical, 6)
        .background(PulseTheme.seasonalSurfaceMaterial())
        .transition(.move(edge: .bottom).combined(with: .opacity))
    }

    private func stagedMediaBar(_ staged: RoomViewModel.StagedMedia) -> some View {
        let seasonal = botanicalTheme.seasonalAppearance != nil
        let accent = seasonal ? PulseTheme.emberGlowTop : Color.accentColor
        return VStack(alignment: .leading, spacing: 8) {
            HStack(spacing: 10) {
                if viewModel.uploading {
                    ProgressView().controlSize(.small)
                        .tint(accent)
                        .accessibilityLabel("Preparing attachment")
                }
                switch staged.kind {
                case .image:
                    Group {
                        if staged.isGIF {
                            Image(systemName:"photo.on.rectangle").foregroundStyle(accent)
                        } else if let data = staged.previewData, let image = UIImage(data: data) {
                            Image(uiImage: image).resizable().scaledToFill()
                        } else {
                            Image(systemName: "photo")
                                .foregroundStyle(accent)
                                .frame(maxWidth: .infinity, maxHeight: .infinity)
                                .background(PulseTheme.rowFill)
                        }
                    }
                    .frame(width: 44, height: 44)
                    .clipShape(RoundedRectangle(cornerRadius: 8))
                    .accessibilityHidden(true)
                case .file, .audio:
                    Image(systemName: staged.kind == .audio ? "waveform.circle.fill" : "paperclip.circle.fill")
                        .font(.system(size: 30))
                        .foregroundStyle(accent)
                        .accessibilityHidden(true)
                }
                VStack(alignment: .leading, spacing: 1) {
                    Text(staged.isGIF ? "GIF" : (staged.kind == .image ? "Photo" : (staged.fileName ?? "Document")))
                        .font(.caption.weight(.semibold))
                        .lineLimit(2)
                    if let topic = staged.destinationTopic {
                        Text(viewModel.topics.first(where: { $0.id == topic })?.name ?? "Original topic")
                            .font(.caption2).foregroundStyle(.secondary).lineLimit(1)
                    } else if viewModel.activeTopicId != nil {
                        Text("Main chat").font(.caption2).foregroundStyle(.secondary)
                    }
                    if staged.destinationReply != nil {
                        Text("Replies to the selected message").font(.caption2).foregroundStyle(.secondary)
                    }
                    if let size = staged.fileSize {
                        Text(PulseMediaSupport.humanized(bytes: size))
                            .font(.caption2)
                            .foregroundStyle(.secondary)
                    }
                }
                Spacer(minLength: 4)
                Button {
                    viewModel.cancelStaged()
                } label: {
                    Image(systemName: "xmark.circle.fill")
                        .foregroundStyle(accent)
                        .frame(minWidth: 44, minHeight: 44)
                        .contentShape(Rectangle())
                }
                .buttonStyle(.plain)
                .accessibilityLabel("Remove attachment")
            }
            if staged.isGIF {
                let encodedGIF = staged.dataUrl
                AnuxeveGIFPreview(key: staged.selectionId) { AnuxeveGIF.parseDataURL(encodedGIF) }
            }
            TextField("Caption (optional)", text: $viewModel.caption, axis: .vertical)
                .lineLimit(1...3)
                .textFieldStyle(.plain)
                .padding(.horizontal, 9)
                .padding(.vertical, 8)
                .background(RoundedRectangle(cornerRadius: 10).fill(PulseTheme.rowFill))
                .overlay(RoundedRectangle(cornerRadius: 10).strokeBorder(PulseTheme.hairlinePanel, lineWidth: 1).allowsHitTesting(false))
                .tint(accent)
                .font(.subheadline)
                // R42 parity - the staged caption rides the same 2000-char
                // message ceiling the server and Android enforce.
                .onChange(of: viewModel.caption) { _, value in
                    if value.count > PulseMediaSupport.maxCaptionLength {
                        viewModel.caption = String(value.prefix(PulseMediaSupport.maxCaptionLength))
                    }
                }
            // Wave 2 view-once - image sends only (server: viewOnce requires
            // imagePath, spec §0).
            // Section-5 REVIEW "View-once guarantees": the copy stays honest -
            // consumption acknowledgement HIDES the media after opening; it
            // cannot stop screenshots, copies, or bytes already disclosed.
            if staged.kind == .image && !staged.isGIF {
                VStack(alignment: .leading, spacing: 2) {
                    Toggle(
                        "View once - hides after opening",
                        isOn: Binding(
                            get: { viewModel.staged?.viewOnce ?? false },
                            set: { viewModel.setStagedViewOnce($0) },
                        ),
                    )
                    .font(.caption)
                    .tint(PulseTheme.emberGlowTop)
                    Text("Can't stop screenshots or copies made before opening")
                        .font(.caption2)
                        .foregroundStyle(.secondary)
                }
            }
        }
        .padding(.horizontal, 14)
        .padding(.vertical, 6)
        .background(PulseTheme.seasonalSurfaceMaterial())
        .transition(.move(edge: .bottom).combined(with: .opacity))
    }

    private func replyBar(_ reply: WireChatMessage) -> some View {
        HStack(spacing: 8) {
            Image(systemName: "arrowshape.turn.up.left.fill")
                .font(.footnote)
                .foregroundStyle(PulseTheme.emberGlowTop)
            VStack(alignment: .leading, spacing: 1) {
                Text(reply.displayAuthorName)
                    .font(.caption.weight(.semibold))
                    .foregroundStyle(PulseTheme.emberGlowTop)
                Text(reply.interactionPreview ?? reply.content)
                    .font(.caption)
                    .foregroundStyle(.secondary)
                    .lineLimit(1)
            }
            Spacer()
            Button {
                viewModel.cancelReply()
            } label: {
                Image(systemName: "xmark.circle.fill")
                    .foregroundStyle(.secondary)
            }
        }
        .padding(.horizontal, 14)
        .padding(.vertical, 6)
        .background(PulseTheme.seasonalSurfaceMaterial())
        .transition(.move(edge: .bottom).combined(with: .opacity))
    }
}

/// Wave 1 message info - seen-by watermarks (conversation members) + the
/// reaction groups with member names. Read-only, native sheet.
/// Exact membership observations distinguish Seen from unconfirmed readers.
/// The sheet observes the live room rather than freezing its opening snapshot.
private struct MessageInfoSheet: View {
    let messageID: String
    @ObservedObject var viewModel: RoomViewModel
    @ObservedObject var prefs: PulsePrefs
    /// Authenticated viewer; incoming-message info excludes the sender, not this reader.
    var viewerId: String? = nil

    @Environment(\.dismiss) private var dismiss
    @Environment(\.pulseBotanicalTheme) private var botanicalTheme
    @Environment(\.colorScheme) private var systemScheme

    private var seasonal: Bool { botanicalTheme.seasonalAppearance != nil }
    private var rowBackground: Color? { seasonal ? PulseTheme.emberChrome : nil }
    private var detailAccent: Color { seasonal ? PulseTheme.emberGlowTop : PulseTheme.accent }

    @EnvironmentObject private var session: PulseSession
    @State private var proofRefresh = PulseCoalescedRefresh()
    @State private var infoVisible = false
    @State private var exactReaders: [String]?
    private var canShowReaders: Bool {
        guard let viewerId, prefs.viewer?.id == viewerId, session.viewer?.id == viewerId else { return false }
        return prefs.readReceipts
    }

    private func refreshProof() {
        guard infoVisible, session.isForeground, session.sessionGeneration == viewModel.readSessionGeneration,
              let message = viewModel.messageInfo(messageID), !message.id.hasPrefix("local_") else { return }
        let epoch = session.sessionGeneration, room = message.conversationId
        proofRefresh.request {
            guard infoVisible, session.isForeground, epoch == session.sessionGeneration else { return }
            let proof = await session.refreshMessageReadState(conversationId: room, messageId: messageID)
            guard !Task.isCancelled, infoVisible, epoch == session.sessionGeneration else { return }
            if let proof, session.acceptsSyncMessage(messageID, startedAt: proof.revision),
               session.store?.messageSnapshotVersion(messageID) == proof.snapshotVersion {
                viewModel.applyMessageReadState(messageID, memberships: proof.memberships, startedAt: proof.revision,
                    snapshotVersion: proof.snapshotVersion)
                if !proof.available { dismiss(); return }
                exactReaders = canShowReaders ? proof.memberships : nil
            } else {
                exactReaders = nil
            }
            // An Info cover owns metadata refresh, not permission to mark Seen.
            await viewModel.loadPrivacyState(session: session)
        }
    }

    private func receipts(for message: WireChatMessage) -> PulseRoomParityLogic.ReceiptSplit {
        PulseRoomParityLogic.receiptSplit(
            members: viewModel.readReceiptMembers.map {
                PulseRoomParityLogic.ReceiptMember(id: $0.id, lastReadAtIso: $0.lastReadAt, readMembershipId: $0.readMembershipId)
            },
            viewerId: viewerId,
            createdAtIso: message.createdAt, readByMembershipIds: exactReaders ?? [],
            senderId: message.senderId,
        )
    }

    var body: some View {
        NavigationStack {
            List {
                if let message = viewModel.messageInfo(messageID) {
                    messageSections(message)
                } else {
                    Text("This message is no longer available in this room.")
                        .foregroundStyle(.secondary)
                        .listRowBackground(rowBackground)
                }
            }
            .scrollContentBackground(seasonal ? .hidden : .automatic)
            .background {
                if seasonal { PulseSeasonalBackdrop().ignoresSafeArea() }
            }
            .navigationTitle("Message info")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .cancellationAction) {
                    Button("Done") { dismiss() }
                }
            }
        }
        .environment(\.colorScheme, seasonal ? .dark : systemScheme)
        .tint(detailAccent)
        .presentationDetents([.medium])
        .task(id: session.sessionGeneration) {
            // Bounded fallback for lost socket/push hints, only while Info is open.
            while !Task.isCancelled {
                refreshProof()
                do { try await Task.sleep(nanoseconds: 5_000_000_000) } catch { break }
            }
        }
        .onChange(of: session.readStateRevisions[viewModel.messageInfo(messageID)?.conversationId ?? ""] ?? 0) { _, _ in
            // Metadata adoption redraws this sheet too. Compare the scoped value
            // rather than rebuilding a CurrentValuePublisher subscription here.
            refreshProof()
        }
        .onChange(of: session.isForeground) { _, foreground in
            if foreground { refreshProof() } else { exactReaders = nil; proofRefresh.cancel() }
        }
        .onChange(of: canShowReaders) { _, enabled in
            exactReaders = nil
            if enabled { refreshProof() }
        }
        .onAppear { infoVisible = true; refreshProof() }
        .onDisappear { infoVisible = false; exactReaders = nil; proofRefresh.cancel() }

        .onChange(of: viewModel.messageInfo(messageID)?.id, initial: true) { _, currentID in
            if currentID == nil { dismiss() }
        }
    }

    @ViewBuilder
    private func messageSections(_ message: WireChatMessage) -> some View {
        Section("Message") {
            Text(message.deletedAt != nil ? "Message deleted" : (message.interactionPreview ?? (message.content.isEmpty ? "Media message" : message.content)))
                .font(.subheadline)
                .listRowBackground(rowBackground)
            LabeledContent(message.id.hasPrefix("local_") ? "Queued" : "Sent", value: PulseFormat.listStamp(message.createdAt))
                .listRowBackground(rowBackground)
            if message.editedAt != nil {
                HStack {
                    Text("Edited")
                        .font(.subheadline)
                    Spacer()
                    Image(systemName: "pencil")
                        .font(.caption)
                        .foregroundStyle(.secondary)
                }
                .listRowBackground(rowBackground)
            }
        }
        if !canShowReaders || (exactReaders == nil && !message.id.hasPrefix("local_") && !message.hasUnrevealedMask) {
            Section("Read receipts") {
                Text(canShowReaders ? "Read receipts are not available right now." : "Read receipts are turned off.")
                    .font(.footnote)
                    .foregroundStyle(.secondary)
                    .listRowBackground(rowBackground)
            }
        } else if message.hasUnrevealedMask {
            Section("Read receipts") {
                Text("Read receipts are hidden until the sender reveals their identity.")
                    .font(.footnote)
                    .foregroundStyle(.secondary)
                    .listRowBackground(rowBackground)
            }
        } else {
            let split = receipts(for: message)
            let seenTitle = "Seen by · \(split.seenBy.count)"
            Section {
                if split.seenBy.isEmpty {
                    Text("No read receipts yet")
                        .font(.footnote)
                        .foregroundStyle(.secondary)
                        .listRowBackground(rowBackground)
                }
                ForEach(split.seenBy, id: \.id) { member in
                    receiptRow(member, seen: true).listRowBackground(rowBackground)
                }
            } header: {
                Text(seenTitle)
            }
            // A missing read receipt is NOT proof of device delivery.
            // Privacy-disabled receipts also belong in this unknown group.
            Section {
                if split.deliveredTo.isEmpty {
                    Text(split.allConfirmed ? "Everyone has seen this message" : "No recipient information")
                        .font(.footnote)
                        .foregroundStyle(.secondary)
                        .listRowBackground(rowBackground)
                }
                ForEach(split.deliveredTo, id: \.id) { member in
                    receiptRow(member, seen: false).listRowBackground(rowBackground)
                }
            } header: {
                Text("No read confirmation · \(split.deliveredTo.count)")
            }
        }
        if let reactions = message.reactions, !reactions.isEmpty {
            Section("Reactions") {
                ForEach(reactions, id: \.emoji) { group in
                    // R19-b - normalized registry symbol + label, the
                    // wire group key is never rendered raw.
                    HStack(spacing: 8) {
                        Image(systemName: PulseReactionId.normalize(group.emoji).symbolName)
                            .font(.system(size: 14, weight: .semibold))
                            .foregroundStyle(detailAccent)
                        Text(PulseReactionId.normalize(group.emoji).label)
                            .font(.subheadline)
                        Text("\(group.count)")
                            .font(.subheadline)
                            .foregroundStyle(.secondary)
                        Spacer()
                    }
                    .listRowBackground(rowBackground)
                }
            }
        }
    }

    /// One receipt row - read watermark stamp + the double-check (seen) or
    /// plain check (delivered) glyph, web seen-by-sheet rhythm.
    private func receiptRow(_ member: PulseRoomParityLogic.ReceiptMember, seen: Bool) -> some View {
        let summary = viewModel.readReceiptMembers.first(where: { $0.id == member.id })
        return HStack(spacing: 10) {
            PulseAvatar(
                name: summary?.name ?? "Member",
                color: PulseTheme.color(named: summary?.color),
                photoPath: summary?.avatar,
                size: 30, subject: summary?.id,
            )
            VStack(alignment: .leading, spacing: 1) {
                Text(summary?.name ?? "Member")
                    .font(.subheadline)
                Text(seen
                    ? "Read confirmed"
                    : "No read confirmation")
                    .font(.caption2)
                    .foregroundStyle(.secondary)
            }
            Spacer()
            Image(systemName: seen ? "checkmark.circle.fill" : "checkmark.circle")
                .foregroundStyle(seen ? detailAccent : Color.secondary)
                .accessibilityHidden(true)
        }
    }
}

/// R47 - conditional double-tap attachment: when `action` is nil NOTHING is
/// attached (call sites keep their exact gesture graph). When present, the
/// COUNT-2 tap is attached BEFORE any single-tap on the same view so the
/// double-tap wins the disambiguation (SwiftUI higher-count-first rule).
private extension View {
    @ViewBuilder
    func heartDoubleTapGesture(_ action: (() -> Void)?) -> some View {
        if action != nil {
            onTapGesture(count: 2) { action?() }
        } else {
            self
        }
    }

    /// R7 - conditional drag attachment: when `active` is false NOTHING is
    /// attached (call sites keep their exact gesture graph) - the swipe-to-
    /// reply twin of heartDoubleTapGesture above.
    @ViewBuilder
    func swipeReplyDrag<G: Gesture>(_ gesture: G, active: Bool) -> some View {
        if active {
            self.gesture(gesture)
        } else {
            self
        }
    }
}

/// One message bubble - the web outcome with an iOS accent: asymmetric
/// corner radius, gradient fill for the viewer, quote block, reaction chips,
/// voice/image/file/system renderings, "Seen" under the viewer's tail.
/// A short status slot never changes size while a local echo becomes a
/// confirmed row, or while a later signed read watermark lands. It sits
/// outside the message bubble and does not own any transport state.
private struct RoomDeliveryStatus: View {
    let pending: Bool
    let seen: Bool
    let label: String
    var sentLabel = "Sent"
    @Environment(\.pulseBotanicalTheme) private var theme
    @Environment(\.accessibilityReduceMotion) private var reduced
    @Environment(\.scenePhase) private var scene
    @Environment(\.pulseAnimationIntensity) private var intensity
    @AppStorage(PulsePrefs.reducedMotionKey) private var appStill = false

    var body: some View {
        let status = PulseSoftTimeline.Delivery(pending: pending, confirmedRead: seen)
        let glyph: ChatInk = switch status { case .queued: .pending; case .sent: .sent; case .read: .read }
        let title: String = switch status { case .queued: "Queued in outbox"; case .sent: sentLabel; case .read: label }
        let seasonal = theme.usesSeasonalChatChrome
        let color: Color = status == .read ? (seasonal ? PulseTheme.emberGlowTop : PulseSoftSurface.accent)
            : (seasonal ? Color.white.opacity(0.84) : PulseSoftSurface.quiet)
        ZStack {
            glyph.glyph(13).foregroundStyle(color).id(glyph).transition(.opacity)
        }
        .animation(reduced || appStill || intensity == .still || scene != .active
            ? nil : .easeOut(duration: 0.16), value: status)
        .frame(width: 20, height: 15, alignment: .trailing)
        .padding(.trailing, 5)
        .accessibilityElement(children: .ignore)
        .accessibilityLabel(Text(title))
        .accessibilityIdentifier("native-chat-delivery-status")
    }
}

struct BubbleView: View {
    @Environment(\.pulseRaisedContrast) private var raisedContrast
    @Environment(\.paidChatLook) private var paidChatLook
    @Environment(\.pulseBotanicalTheme) private var botanicalTheme
    @Environment(\.layoutDirection) private var bubbleDirection
    private var outgoingLook: PaidChatLook? {
        guard mine, !raisedContrast, message.kind == "text", message.deletedAt == nil,
              message.mask == nil, message.anon != true, message.poll == nil, message.viewOnce != true,
              PulseRemediationLogic.effectOfPayload(message.payload) == nil else { return nil }
        return paidChatLook
    }
    private var softBubble: Bool {
        warmRoomChrome && !botanicalTheme.usesSeasonalChatChrome && outgoingLook == nil
    }
    private var timelineInk: Color {
        botanicalTheme.usesSeasonalChatChrome ? .white.opacity(0.84) : PulseSoftSurface.quiet
    }
    private var bubbleTextInk: Color { softBubble ? PulseSoftSurface.ink : (outgoingLook?.ink ?? .white) }
    private var roomActionInk: Color {
        warmRoomChrome && !botanicalTheme.usesSeasonalChatChrome ? PulseSoftSurface.accent : PulseTheme.emberGlowTop
    }
    private func bubbleSecondaryInk(_ opacity: Double) -> Color {
        if softBubble { return raisedContrast ? PulseSoftSurface.ink : PulseSoftSurface.quiet }
        return raisedContrast ? Color.white : Color.white.opacity(opacity)
    }

    let message: WireChatMessage
    let mine: Bool
    let groupChat: Bool
    let privateConversationID: String?
    let viewerColor: () -> Color
    var seen: Bool = false
    var seenLabel: String = "Seen"
    var onLongPressActions: Bool = true
    /// Wave 1 - jump flash ring, live thread-reply chip, media surfaces.
    var flashing: Bool = false
    var replyCount: Int = 0
    /// Wave 8 - prefs bubble corner token (md=10, lg=16, pill=26 native
    /// radii; the tail corner stays 6). Defaults to the web's 'lg'.
    var bubbleRadius: PulseBubbleRadius = .lg
    var warmRoomChrome = false
    var roomMediaWidth: CGFloat = 216
    var threadRootID: String? = nil
    var onOpenImage: ((WireChatMessage) -> Void)? = nil
    var onOpenThread: ((WireChatMessage) -> Void)? = nil
    // Wave 2 - voice playback/transcribe, poll voting/close, view-once reveal.
    var viewerId: String? = nil
    var voicePlayback: VoicePlaybackManager.PlaybackState? = nil
    var voiceRate: Float = 1.0
    var onVoicePlayToggle: (() -> Void)? = nil
    var onVoiceRateCycle: (() -> Void)? = nil
    var onTranscribe: (() -> Void)? = nil
    var onVoiceSeek: ((Double) -> Void)? = nil
    var voiceLoading = false
    var onPollVote: ((String) -> Void)? = nil
    var onPollClose: (() -> Void)? = nil
    var onViewOnceOpen: ((WireChatMessage) -> Void)? = nil
    // ── Wave 7 - rich-object cards (red packet / game / tournament) ──
    var wave7: Wave7RoomActions? = nil
    // R3-A item 7 - roster names drive the @mention chips in body text.
    var memberNames: [String] = []
    // R3-A item 4 - tap a reaction chip → who-reacted roster sheet (web
    // chat-room.tsx ReactionChip tap → reactionInfo parity). nil = decorative.
    var onReactionChip: ((WireChatMessage, String) -> Void)? = nil
    // R47 - double-tap bubble fires the heart quick reaction (web chat-room.tsx:7265-7268
    // onDoubleClick parity). nil = gesture NOT attached (threads stay nil;
    // the hearts burst rides the VM react path, not here).
    var onDoubleTapHeart: (() -> Void)? = nil
    // R7 - web buildItems cluster verdict: sender name renders on HEAD rows
    // only (chat-room.tsx:7289 `!mine && isGroup && head` parity). Default
    // true keeps thread/decorative uses rendering exactly as before.
    var isClusterHead: Bool = true
    var isClusterTail: Bool = true
    var maskAuthorName: String? = nil
    var maskQuoteAuthorName: String? = nil
    // R7 - swipe-bubble-to-reply (web chat-room.tsx:7248-7263): horizontal
    // drag past 28pt toward the reply side → beginReply. nil = gesture NOT
    // attached (threads/decorative uses keep their exact gesture graph).
    var onSwipeReply: (() -> Void)? = nil
    var gifSession: PulseSession? = nil

    // R7 - live horizontal offset of the bubble during the reply swipe
    // (clamped ±64, spring-snapped back on release, web dragConstraints).
    @State private var swipeX: CGFloat = 0

    /// R47 - the double-tap action when the row is interactive (web
    /// `interactive = !deleted && !pending`, chat-room.tsx:7212). nil when
    /// no handler was wired - the gesture modifier is then never attached,
    /// so thread rows and decorative uses keep their exact old behavior.
    @AppStorage(MagicGestureDeviceSettings.swipe) private var magicSwipeEnabled = true
    @Environment(\.roomThemeActionsPaused) private var themeReviewPausesActions
    @State private var stagedLetterKey: String?
    private var letterKey: String { message.conversationId + ":" + message.id + ":" + (message.editedAt ?? "") }
    private var roomLetterStage: Bool { !themeReviewPausesActions && stagedLetterKey == letterKey && message.unavailableInteraction() == nil &&
        WireChatMessage.receiptBoundEffect(message.payload) == "explosive" }
    @Environment(\.pulseAnimationIntensity) private var artIntensity
    @Environment(\.accessibilityReduceMotion) private var artSystemStill
    @AppStorage(PulsePrefs.reducedMotionKey) private var artAppStill = false
    private var reservesArtworkSwipe: Bool {
        (magicSwipeEnabled && message.magicGesturePreview != nil) || roomLetterStage ||
        (!artSystemStill && !artAppStill && artIntensity == .standard && message.mayPresentWhisperline(inPrivateConversation:privateConversationID))
    }

    private var heartDoubleTapAction: (() -> Void)? {
        guard onDoubleTapHeart != nil, !isDeleted, !isPending else { return nil }
        return { onDoubleTapHeart?() }
    }

    private func towardReply(_ translation: CGSize) -> CGFloat {
        guard abs(translation.width) > abs(translation.height) else { return 0 }
        return PulseSoftTimeline.replyDisplacement(translation.width, mine: mine, rightToLeft: bubbleDirection == .rightToLeft)
    }

    private var swipeToward: CGFloat { towardReply(CGSize(width: swipeX, height: 0)) }

    /// A reply drag travels from either message edge toward the conversation.
    /// Vertical drags and drags away from the center cannot trigger the action.
    private var swipeReplyGesture: some Gesture {
        DragGesture(minimumDistance: 14)
            .onChanged { value in
                swipeX = towardReply(value.translation) > 0 ? max(-64, min(64, value.translation.width)) : 0
            }
            .onEnded { value in
                if towardReply(value.translation) > 28 {
                    PulseHaptics.tap()
                    onSwipeReply?()
                }
                withAnimation(reduceMotion || artAppStill || artIntensity == .still ? nil : .easeOut(duration: 0.16)) {
                    swipeX = 0
                }
            }
    }

    @Environment(\.accessibilityReduceMotion) private var reduceMotion

    private var isDeleted: Bool { message.deletedAt != nil }
    private var isSystem: Bool { message.kind == "system" }
    /// Wave 0 outbox - optimistic queued bubble (id "local_<clientId>").
    private var isPending: Bool { message.id.hasPrefix("local_") }

    // Wave 2 view-once - sender always renders normal; a row the viewer has
    // ALREADY opened renders NO image at all (anti-replay hardening, spec §1
    // row 6: no blurred original, no lightbox entry, no preview fetch).
    private var viewOnceGated: Bool {
        message.viewOnce == true && !mine && message.viewedAt == nil && message.imagePath != nil
    }
    private var viewOnceBurned: Bool {
        message.viewOnce == true && !mine && message.viewedAt != nil
    }

    private var bubbleShape: UnevenRoundedRectangle {
        let r = bubbleRadius.cornerRadius
        if warmRoomChrome, PulseSoftTimeline.canJoin(message, parentID: threadRootID) {
            let edge = PulseSoftTimeline.radius(r, mine: mine, head: isClusterHead, tail: isClusterTail)
            return UnevenRoundedRectangle(topLeadingRadius: edge.tl, bottomLeadingRadius: edge.bl,
                bottomTrailingRadius: edge.br, topTrailingRadius: edge.tr, style: .continuous)
        }
        return mine
            ? UnevenRoundedRectangle(topLeadingRadius: r, bottomLeadingRadius: r, bottomTrailingRadius: r, topTrailingRadius: isClusterHead ? 6 : r)
            : UnevenRoundedRectangle(topLeadingRadius: isClusterHead ? 6 : r, bottomLeadingRadius: r, bottomTrailingRadius: r, topTrailingRadius: r)
    }

    // Masked, anonymous or deleted rows keep their dedicated avatar/alias logic.
    // For an ordinary group cluster, the name belongs inside its first bubble and the
    // real participant portrait sits at the baseline of its final bubble (never on every row).
    private var ordinaryGroupRow: Bool {
        warmRoomChrome && groupChat && !mine && (message.kind == "text" ||
            PulseSoftTimeline.isLooseSticker(message, parentID: threadRootID)) && !isDeleted &&
            message.integrationLabel == nil && message.anon != true && message.mask == nil &&
            !message.hasUnrevealedMask && message.sender != nil && !roomLetterStage
    }

    var body: some View {
        VStack(alignment: mine ? .trailing : .leading, spacing: 2) {
            // Block contradictory protected rows before system content, queued media, polls,
            // lightboxes, quotes, or gesture handlers can be mounted for them.
            if !isDeleted, let unavailable = message.queuedInteractionLabel(viewerId: viewerId) ?? message.unavailableInteraction() {
                Text(unavailable).font(.footnote)
            } else if isSystem && !isDeleted {
                CapsuleLabel(message.content)
                    .padding(.vertical, 4)
            } else {
                if warmRoomChrome && isClusterHead && !isDeleted {
                    Text(PulseFormat.clockTime(message.createdAt))
                        .font(.caption2.monospacedDigit())
                        .foregroundStyle(timelineInk)
                        .padding(.leading, ordinaryGroupRow ? 37 : 3)
                        .padding(.trailing, 3)
                        .padding(.bottom, 2)
                }
                if groupChat && !mine && !isDeleted && message.mask != nil, let gifSession {
                    MaskReportControl(session: gifSession, message: message)
                        .id(message.id + ":" + (message.editedAt ?? ""))
                }
                // R7 - sender name renders on HEAD rows of incoming group
                // messages only (web chat-room.tsx:7289 head gate; the little
                // color dot is the row's avatar stand-in - gated with it).
                // EMB-I - sender name 12pt ember glow (#FFB86B).
                if !ordinaryGroupRow && message.integrationLabel == nil && groupChat && !mine, isClusterHead, let sender = message.sender {
                    HStack(spacing: 5) {
                        if let mask = message.mask, !isDeleted {
                            MirrorMaskGlyph(avatar: mask.avatar, size: 22).accessibilityHidden(true)
                        } else if warmRoomChrome && !message.hasUnrevealedMask && message.anon != true && !isDeleted {
                            RowAvatar(name: sender.name, colorName: sender.color, photoPath: sender.avatar,
                                size: 20, personID: sender.id)
                                .accessibilityHidden(true)
                        } else {
                            Circle().fill(PulseTheme.color(named: !message.hasUnrevealedMask ? sender.color : nil))
                                .frame(width: 6, height: 6)
                        }
                        // Section-5 anonymity audit: an anon row whose alias
                        // failed to arrive still renders the masked fallback,
                        // never the raw account name.
                        Text(maskAuthorName ?? (message.hasUnrevealedMask || message.anon == true ? message.displayAuthorName : sender.name))
                            .font(.system(size: 12, weight: .semibold))
                            .foregroundStyle(roomActionInk)
                        if !message.hasUnrevealedMask && message.anon != true && message.deletedAt == nil {
                            PulseVerifiedMark(badge: sender.verificationBadge)
                        }
                    }
                    .padding(.horizontal, 4)
                }

                HStack(alignment: .bottom, spacing: 8) {
                    if mine && !roomLetterStage { Spacer(minLength: warmRoomChrome ? 52 : 44) }
                    if ordinaryGroupRow, let sender = message.sender {
                        if isClusterTail {
                            RowAvatar(name: sender.name, colorName: sender.color, photoPath: sender.avatar,
                                size: 28, avatarShape: .circle, personID: sender.id)
                                .accessibilityHidden(true)
                        } else { Color.clear.frame(width: 28, height: 1).accessibilityHidden(true) }
                    }
                    bubble
                        .onPreferenceChange(ExplosiveStageWidthKey.self) { on in stagedLetterKey = on ? letterKey : nil }
                        .onChange(of: themeReviewPausesActions) { _, paused in if paused { stagedLetterKey = nil } }
                        .modifier(RoomConfirmationInk(confirmed:isDeleted && !mine, tombstone: true))
                        .modifier(RoomOwnDeleteInk(id:message.id,tombstone:isDeleted && mine))
                        .offset(x: reservesArtworkSwipe ? 0 : swipeX)
                        .heartDoubleTapGesture(roomLetterStage ? nil : heartDoubleTapAction)
                        .swipeReplyDrag(swipeReplyGesture, active: onSwipeReply != nil && !reservesArtworkSwipe)
                    if !mine && !roomLetterStage { Spacer(minLength: warmRoomChrome ? 52 : 44) }
                }
                .overlay(alignment: mine ? .trailing : .leading) {
                    // R7 - reply-arrow hint while dragging (web hintOpacity =
                    // clamp((toward-4)/24, 0…1); both sides share one signal,
                    // so dragging "the wrong way" keeps the hint invisible).
                    if swipeX != 0 && !reservesArtworkSwipe {
                        ChatInk.reply.glyph(16)
                            .foregroundStyle(roomActionInk)
                            .padding(7)
                            .background(Circle().fill(roomActionInk.opacity(0.12)))
                            .opacity(min(CGFloat(1), max(CGFloat(0), (swipeToward - 4) / 24)))
                            .allowsHitTesting(false)
                    }
                }

                // Wave 1 - "N replies ↳" chip opens the thread sheet.
                if replyCount != 0 && message.parentId == nil && onOpenThread != nil {
                    Button {
                        onOpenThread?(message)
                    } label: {
                        Label(isDeleted ? "View previous replies" : (replyCount < 0 ? "View replies" : "\(replyCount) \(replyCount == 1 ? "reply" : "replies")"),
                              systemImage: "arrow.turn.down.right")
                            .font(.caption.weight(.semibold))
                            .foregroundStyle(roomActionInk)
                    }
                    .buttonStyle(PulseButtonStyle())
                    .padding(.trailing, 6)
                }

                if warmRoomChrome && mine && !isDeleted
                    && (isPending || (isClusterTail && (PulseSoftTimeline.canJoin(message, parentID: threadRootID)
                        || standaloneSticker || message.allowsOrdinaryRoomMotion))) {
                    RoomDeliveryStatus(pending: isPending, seen: seen, label: seenLabel)
                } else if mine && !isDeleted && !isPending && (!warmRoomChrome || seen) {
                    Group {
                        if seen {
                            Text(seenLabel).foregroundStyle(roomActionInk)
                        } else if onLongPressActions {
                            Text("Sent").foregroundStyle(bubbleSecondaryInk(0.40))
                        }
                    }
                    .font(.caption2.weight(.medium))
                    .padding(.trailing,6)
                    .modifier(RoomConfirmationInk(confirmed:seen))
                }
            }
        }
    }

    private var imageWidth: CGFloat { min(200, roomMediaWidth) }
    private var mapWidth: CGFloat { min(216, roomMediaWidth) }

    private var standaloneSticker: Bool {
        message.kind == "sticker" && !isDeleted && message.replyTo == nil && message.viewOnce != true &&
            !message.hasUnrevealedMask && WireChatMessage.declaredInteraction(kind: message.kind, payload: message.payload) == nil
    }

    private var bubble: some View {
        VStack(alignment: .leading, spacing: 3) {
            if ordinaryGroupRow && isClusterHead, let sender = message.sender {
                HStack(spacing: 3) {
                    Text(sender.name).font(.caption.weight(.semibold)).foregroundStyle(softBubble ? PulseSoftSurface.accent : .white.opacity(0.86))
                    PulseVerifiedMark(badge: sender.verificationBadge)
                }
            }
            if !isDeleted, let reply = message.replyTo {
                replyQuote(reply)
            }

            if isDeleted {
                Label("Message deleted", systemImage: "trash")
                    .font(.footnote)
                    .foregroundStyle(bubbleSecondaryInk(0.50))
            } else {
                if let origin = message.integrationLabel {
                    Text(origin).font(.caption2.weight(.semibold)).foregroundStyle(roomActionInk)
                }
                if let label = PulseAttachmentDelivery.pendingLabel(message) {
                    Label(label, systemImage: "arrow.up.doc").font(.subheadline)
                    if !message.content.isEmpty { Text(message.content) }
                } else { content }
                // Wave 2 link preview - under the text, suppressed on poll
                // rows; nothing renders until the unfurl envelope lands.
                if message.interactionPreview == nil, message.poll == nil, let preview = message.linkPreview {
                    LinkPreviewCard(preview: preview)
                }
                // R1-W2B F-MD-06 - persisted LLM translation under the
                // original (web TranslationLine parity: italic secondary
                // strip with the globe glyph; chat-room.tsx:6913-6955).
                if message.interactionPreview == nil, let translations = message.translations, let first = translations.first {
                    translationStrip(first)
                }
            }

            if !warmRoomChrome || message.pinnedAt != nil {
                HStack(spacing: 5) {
                if !warmRoomChrome {
                    Text(PulseFormat.clockTime(message.createdAt))
                        .font(.system(size: 10))
                        .monospacedDigit()
                        .foregroundStyle(bubbleSecondaryInk(0.40))
                }
                if isPending && !warmRoomChrome {
                    // Queued offline - still in the outbox, clock = not sent yet.
                    Image(systemName: "clock")
                        .font(.system(size: 10, weight: .semibold))
                        .foregroundStyle(bubbleSecondaryInk(0.45))
                }
                if message.pinnedAt != nil {
                    Image(systemName: "pin.fill")
                        .font(.system(size: 10))
                        .foregroundStyle(bubbleSecondaryInk(0.45))
                }
                }
            }
        }
        .foregroundStyle(bubbleTextInk)
        .padding(.horizontal, standaloneSticker ? 1 : 13)
        .padding(.vertical, standaloneSticker ? 1 : (warmRoomChrome ? 9 : 8))
        .background {
            if !standaloneSticker { bubbleShape.fill(bubbleFill) }
        }
        .overlay(reactionChips, alignment: .bottom)
        .padding(.bottom, reactionChipsHeight())
        .overlay(
            // Jump-to-message flash ring (amber pulse, ~1.5s - web parity).
            RoundedRectangle(cornerRadius: bubbleRadius.cornerRadius, style: .continuous)
                .stroke(PulseTheme.amber, lineWidth: 2.5)
                .opacity(flashing ? 1 : 0)
                .animation(reduceMotion || artAppStill || artIntensity == .still ? nil : .easeOut(duration: 0.18), value: flashing)
                .allowsHitTesting(false),
        )
    }

    @ViewBuilder
    private var content: some View {
        // Wave 2 polls - the card replaces the body text entirely.
        if message.poll != nil || message.kind == "poll" {
            pollContent
        } else if message.kind == "redpacket" {
            wave7RedPacket
        } else if message.kind == "game" {
            wave7Game
        } else if message.kind == "tournament" {
            wave7Tournament
        } else {
            switch message.kind {
            case "image":
                imageContent
            case "sticker":
                let stamp = PulseStampId.fromMessage(payload: message.payload, body: message.content)
                ChatStampArtwork(stamp: stamp, size: 96)
                    .shadow(color: .black.opacity(0.22), radius: 2, y: 1)
                    .accessibilityElement(children: .ignore)
                    .accessibilityLabel("\(stamp.label) sticker")
                    .accessibilityIdentifier("native-chat-sticker")
            case "audio", "voice":
                voiceContent
            case "file":
                fileContent
            case "video":
                Label("Video", systemImage: "video.fill")
                    .font(.subheadline)
            case "location":
                locationContent
            default:
                // R3-A items 6/7 - the web BubbleText outcome natively: jumbo
                // solo-emoji rows render oversized plain text; everything else
                // flows through the ported FORMAT_RE formatter + mention chips.
                let effect = WireChatMessage.receiptBoundEffect(message.payload)
                if themeReviewPausesActions, RoomThemeLook.pausesInteraction(message) {
                    Text("Message effect paused").font(.footnote)
                } else if WireChatMessage.hasWhisperlineMarker(kind: message.kind, payload: message.payload) {
                    if !isPending, message.mayPresentWhisperline(inPrivateConversation: privateConversationID) {
                        AnuxeveWhisperlineView(content: message.content, mine: mine, expiresAt: message.expiresAt,
                                               requiresLiveReader: !mine, readerSession: gifSession)
                            .id(message.id + ":" + (message.editedAt ?? ""))
                    } else {
                        Text("Private note unavailable").font(.footnote)
                    }
                } else if effect == "soundword" {
                    SoundWordBubble(content: message.content, expiresAt: message.expiresAt)
                        .id(message.id + ":" + (message.editedAt ?? ""))
                } else if effect == "emoji_pop" {
                    ExplosiveEmojiBubble(emoji: message.content, expiresAt: message.expiresAt).id(message.id + ":" + (message.editedAt ?? ""))
                } else if effect == PulseEmojiBurstStyle.wire {
                    PulseEmojiBurstBubble(content: message.content).id(message.id + ":" + (message.editedAt ?? ""))
                } else if let effect, ["explosive","magic"].contains(effect) {
                    AnuxeveInteractiveMessage(content: message.content, magic: effect == "magic", mine: mine,
                                               expiresAt: message.expiresAt, explosiveRoomReaderSession: gifSession)
                        .id(message.id+":"+(message.editedAt ?? ""))
                } else if PulseRemediationLogic.isJumboEmoji(message.content) {
                    Text(message.content)
                        .font(.system(size: 34))
                        .lineSpacing(2)
                        .textSelection(.enabled)
                        .accessibilityLabel("Emoji message: \(message.content)")
                } else {
                    let formatted = PulseBubbleBody(
                        content: message.content,
                        cacheKey: message.id,
                        memberNames: memberNames,
                        mine: mine,
                        softNative: softBubble,
                    )
                    .font(warmRoomChrome ? .callout : .body)
                    if let look = outgoingLook {
                        formatted.foregroundStyle(look.ink)
                    } else {
                        formatted
                    }
                }
            }
        }
    }

    // ── Wave 7 card contents ──
    @ViewBuilder private var wave7RedPacket: some View {
        if let wave7, let rp = PulseWave7Logic.redPacketPayload(message.payload) {
            Wave7RedPacketCard(
                packetId: rp.packetId,
                total: rp.total ?? 0,
                count: rp.count ?? 0,
                note: rp.note,
                isMine: mine,
                viewerId: viewerId ?? "",
                load: { id in await wave7.cardRedPacketLoad(id) },
                onGrab: { wave7.cardGrab(rp.packetId) },
                onOpenDetail: { wave7.cardOpenDetail(rp.packetId) },
            )
        } else {
            Text(message.content).font(.body)
        }
    }

    @ViewBuilder private var wave7Game: some View {
        if let wave7, let gp = PulseWave7Logic.gamePayload(message.payload) {
            Wave7TicTacToeCard(
                matchId: gp.matchId,
                viewerId: viewerId ?? "",
                load: { id in try await wave7.cardGameLoad(id) },
                onMove: { cell, revision in await wave7.cardMove(gp.matchId, cell, revision) },
                onJoin: { revision in await wave7.cardJoinGame(gp.matchId, revision) },
                // R7 - rematch POSTs /api/games against the finished match's
                // opponent; toast + carrier message ride the wave7 hub.
                wave7: wave7,
            )
            .id("\(viewerId ?? ""):game:\(gp.matchId)")
        } else {
            Text(message.content).font(.body)
        }
    }

    @ViewBuilder private var wave7Tournament: some View {
        if let wave7, let tp = PulseWave7Logic.tournamentPayload(message.payload) {
            Wave7TournamentCard(
                tournamentId: tp.tournamentId,
                name: tp.name ?? "",
                viewerId: viewerId ?? "",
                isAdmin: message.senderId == viewerId,
                load: { id in try await wave7.cardTournamentLoad(id) },
                onJoin: { revision in await wave7.cardJoinTournament(tp.tournamentId, revision) },
                onFinish: { revision in await wave7.cardFinishTournament(tp.tournamentId, revision) },
            )
            .id("\(viewerId ?? ""):season:\(tp.tournamentId)")
        } else {
            Text(message.content).font(.body)
        }
    }

    @ViewBuilder
    private var pollContent: some View {
        if let poll = message.poll {
            PollCard(
                poll: poll,
                mine: mine,
                viewerId: viewerId,
                onVote: onPollVote,
                onClose: onPollClose,
            )
        } else {
            // Poll row whose card payload is missing (degraded cache row).
            Label(message.content.isEmpty ? "Poll" : message.content, systemImage: "chart.bar.fill")
                .font(.subheadline)
        }
    }

    @ViewBuilder
    private var voiceContent: some View {
        if onVoicePlayToggle != nil {
            VoiceBubble(
                message: message,
                mine: mine,
                playback: voicePlayback,
                rate: voiceRate,
                onPlayToggle: onVoicePlayToggle,
                onRateCycle: onVoiceRateCycle,
                onTranscribe: onTranscribe,
                onSeek: onVoiceSeek,
                loading: voiceLoading,
            )
        } else if let gifSession {
            SignedChatVoice(session: gifSession, message: message, mine: mine)
        } else {
            voiceChip
        }
    }

    /// Stored image render - authenticated media fetch against the gateway URL,
    /// clamped bubble size, tap → lightbox, caption rides `content`.
    /// View-once pictures have no preview fetch. Opening requires a grant;
    /// a burned picture only renders the tombstone.
    @ViewBuilder
    private var imageContent: some View {
        if mine && message.viewOnce == true && message.imagePath == "/api/messages/\(message.id)/view-once" {
            Label(message.viewedAt == nil ? "View-once photo sent" : "Photo opened", systemImage: "eye.slash")
                .font(.subheadline)
        } else if viewOnceBurned {
            burnedPlaceholder
        } else if viewOnceGated {
            gatedImage
        } else {
            normalImage
        }
    }

    private var normalImage: some View {
        VStack(alignment: .leading, spacing: 5) {
            if let gif=AnuxeveGIF.uploadPath(message.imagePath), message.viewOnce != true {
                if let gifSession {
                    SignedChatGIF(session: gifSession, message: message, path: gif)
                } else { Text("GIF unavailable").font(.caption) }
            } else if isPending {
                Text("Photo pending").font(.caption)
            } else if message.viewOnce != true, message.imagePath != nil, let gifSession {
                ChatPhotoDownload(key: message.conversationId+"|"+message.id+"|"+(message.imagePath ?? "")) { load in
                ReviewedChatPhoto(session: gifSession, message: message, load: load) { image in
                    if warmRoomChrome {
                        Image(uiImage: image).resizable().scaledToFill()
                            .frame(width: imageWidth, height: imageWidth * 0.70)
                            .clipShape(RoundedRectangle(cornerRadius: 11))
                            .accessibilityElement(children: .ignore)
                            .accessibilityLabel("Open photo")
                            .accessibilityIdentifier("native-chat-photo-" + message.id)
                            .accessibilityAddTraits(.isButton)
                            .accessibilityAction { onOpenImage?(message) }
                    } else {
                        Image(uiImage: image).resizable().scaledToFill()
                    }
                } placeholder: {
                    RoundedRectangle(cornerRadius: warmRoomChrome ? 11 : 20, style: .continuous)
                        .fill(Color.white.opacity(0.08))
                        .frame(width: imageWidth, height: imageWidth * 0.70)
                        .overlay(ProgressView())
                }
                .heartDoubleTapGesture(heartDoubleTapAction)
                .onTapGesture { onOpenImage?(message) }
                }
            } else {
                Label("Photo", systemImage: "photo.fill")
                    .font(.subheadline)
            }
            if !message.content.isEmpty {
                Text(message.content)
                    .font(.subheadline)
                    .textSelection(.enabled)
            }
        }
    }

    private var gatedImage: some View {
        VStack(alignment: .leading, spacing: 5) {
            ZStack {
                // Do not fetch even a blurred preview before consumption.
                RoundedRectangle(cornerRadius: 20)
                    .fill(Color.white.opacity(0.08))
                    .frame(width: imageWidth, height: imageWidth)
                VStack(spacing: 6) {
                    Image(systemName: "eye.slash.fill")
                        .font(.title3)
                    Text("Tap to view once")
                        .font(.footnote.weight(.semibold))
                    Text("it disappears after opening")
                        .font(.caption2)
                        .opacity(0.8)
                }
                .foregroundStyle(.white)
                .padding(12)
                .background(RoundedRectangle(cornerRadius: 10, style: .continuous).fill(Color.black.opacity(0.45)))
            }
            .frame(width: imageWidth, height: imageWidth)
            .contentShape(Rectangle())
            .onTapGesture { onViewOnceOpen?(message) }
            .accessibilityHint("Opens once, then disappears forever")
            if !message.content.isEmpty {
                Text(message.content)
                    .font(.subheadline)
                    .textSelection(.enabled)
            }
        }
    }

    private var burnedPlaceholder: some View {
        RoundedRectangle(cornerRadius: 10, style: .continuous)
            .strokeBorder(Color.secondary, style: StrokeStyle(lineWidth: 1.4, dash: [5, 4]))
            .frame(width: 150, height: 200)
            .overlay(
                VStack(spacing: 6) {
                    Image(systemName: "eye.slash")
                        .font(.title3)
                    Text("Photo opened · gone forever")
                        .font(.caption2.weight(.medium))
                        .multilineTextAlignment(.center)
                }
                .foregroundStyle(.secondary)
                .padding(10)
            )
    }

    /// Document bubble - name + humanized size, tap → download + QuickLook.
    @ViewBuilder
    private var fileContent: some View {
        if let gifSession {
            SignedChatDocumentButton(session: gifSession, message: message) { busy in
                documentLabel(busy: busy)
            }
        } else {
            documentLabel(busy: false)
        }
    }

    private func documentLabel(busy: Bool) -> some View {
        HStack(spacing: 8) {
            Image(systemName: "document.fill").font(.title3)
            VStack(alignment: .leading, spacing: 1) {
                Text(message.fileName ?? "Document").font(.subheadline.weight(.medium)).lineLimit(1)
                if let size = message.fileSize {
                    Text(PulseMediaSupport.humanized(bytes: size)).font(.caption2).opacity(0.75)
                }
            }
            if busy { ProgressView().controlSize(.small) }
            else { Image(systemName: "arrow.down.circle").font(.footnote).opacity(0.8) }
        }
        .frame(minHeight: 44)
        .contentShape(Rectangle())
    }

    private var voiceChip: some View {
        HStack(spacing: 6) {
            Image(systemName: "waveform")
                .foregroundStyle(mine ? Color.white : PulseTheme.emberGlowTop)
            Text("Voice note").font(.caption.weight(.medium))
            let duration = PulseFormat.duration(message.durationMs)
            if !duration.isEmpty {
                Text(duration)
                    .font(.caption2)
                    .foregroundStyle(mine ? Color.white.opacity(0.85) : .secondary)
            }
        }
    }

    // ── R1-W2B F-MD-06 - translation strip ───────────────────

    /// The first persisted translation rendered under the original text -
    /// secondary italic with a globe glyph (web TranslationLine parity).
    private func translationStrip(_ translation: WireTranslation) -> some View {
        HStack(alignment: .top, spacing: 5) {
            Image(systemName: "globe")
                .font(.caption2.weight(.semibold))
                .foregroundStyle(softBubble ? PulseSoftSurface.accent : (mine ? Color.white.opacity(0.85) : PulseTheme.emberGlowTop))
            VStack(alignment: .leading, spacing: 1) {
                Text(translation.text)
                    .font(.footnote.italic())
                    .foregroundStyle(softBubble ? PulseSoftSurface.ink : (mine ? Color.white.opacity(0.88) : Color.primary.opacity(0.7)))
                    .textSelection(.enabled)
                Text(translation.lang.uppercased())
                    .font(.system(size: 9, weight: .bold))
                    .foregroundStyle(softBubble ? PulseSoftSurface.quiet : (mine ? Color.white.opacity(0.6) : PulseTheme.textTertiary))
            }
        }
        .padding(.horizontal, 9)
        .padding(.vertical, 6)
        .frame(maxWidth: .infinity, alignment: .leading)
        .background(RoundedRectangle(cornerRadius: 9).fill(mine ? Color.white.opacity(0.14) : PulseTheme.emberGlowTop.opacity(0.06)))
    }

    // ── R1-W2B F-MD-07 - location card ───────────────────────

    /// kind "location" rows render the stylized map card (web LocationBubble
    /// parity - pure vector art, no tile servers); tapping opens Apple Maps
    /// at the pin (spec F-MD-07 "Map card tap → platform maps").
    @ViewBuilder
    private var locationContent: some View {
        if let loc = PulseRemediationLogic.locationOfPayload(message.payload) {
            Button {
                if let url = PulseRemediationLogic.appleMapsURL(lat: loc.lat, lng: loc.lng, label: loc.label) {
                    UIApplication.shared.open(url)
                }
            } label: {
                VStack(alignment: .leading, spacing: 6) {
                    ZStack {
                        RoundedRectangle(cornerRadius: 12, style: .continuous)
                            .fill(mine ? Color.white.opacity(0.18) : PulseTheme.emberGlowTop.opacity(0.10))
                        // Graticule grid - the pin's spot comes from the real
                        // coordinates (equirectangular projection, web parity).
                        VStack(spacing: 18) {
                            ForEach(0..<4, id: \.self) { _ in
                                Rectangle()
                                    .fill((mine ? Color.white : PulseTheme.emberGlowTop).opacity(0.16))
                                    .frame(height: 1)
                            }
                        }
                        HStack(spacing: 26) {
                            ForEach(0..<5, id: \.self) { _ in
                                Rectangle()
                                    .fill((mine ? Color.white : PulseTheme.emberGlowTop).opacity(0.16))
                                    .frame(width: 1)
                            }
                        }
                        VStack(spacing: 3) {
                            Image(systemName: "mappin.circle.fill")
                                .font(.system(size: 30))
                                .foregroundStyle(mine ? Color.white : PulseTheme.emberGlowTop)
                        }
                    }
                    .frame(width: mapWidth, height: 116)
                    VStack(alignment: .leading, spacing: 1) {
                        Text(loc.label.isEmpty ? "Location" : loc.label)
                            .font(.subheadline.weight(.semibold))
                            .foregroundStyle(softBubble ? PulseSoftSurface.ink : (mine ? Color.white : PulseTheme.titleOnPanel))
                            .lineLimit(1)
                        Text(PulseRemediationLogic.coordinateText(lat: loc.lat, lng: loc.lng))
                            .font(.caption2)
                            .foregroundStyle(softBubble ? PulseSoftSurface.quiet : (mine ? Color.white.opacity(0.8) : PulseTheme.textSecondary))
                    }
                }
            }
            .buttonStyle(.plain)
            .accessibilityLabel("Location pin \(loc.label) - open in Maps")
        } else {
            // Corrupt/legacy payload - degrade to the plain content text.
            Text(message.content)
                .font(.body)
                .textSelection(.enabled)
        }
    }

    private var bubbleFill: some ShapeStyle {
        if let look = outgoingLook { return AnyShapeStyle(look.gradient) }
        if softBubble { return PulseSoftSurface.bubble(mine: mine, highContrast: raisedContrast) }
        if mine {
            return AnyShapeStyle(PulseTheme.emberBubbleOutgoing)
        }
        return AnyShapeStyle(PulseTheme.emberBubbleIncoming)
    }

    @ViewBuilder
    private func replyQuote(_ reply: WireReplySnippet) -> some View {
        TimelineView(.periodic(from: .now, by: 1)) { clock in
            let visible = reply.presentation(at: clock.date)
            VStack(alignment: .leading, spacing: 2) {
                let quoteAuthor = reply.deleted != true && PulseRemediationLogic.isAlive(reply.expiresAt)
                    ? maskQuoteAuthorName ?? visible.senderName : visible.senderName
                Text(quoteAuthor)
                    .font(.caption.weight(.semibold))
                    .foregroundStyle(softBubble ? PulseSoftSurface.accent : ((raisedContrast || mine) ? Color.white : PulseTheme.emberGlowTop))
                Text(visible.content)
                    .font(.caption)
                    .foregroundStyle(bubbleSecondaryInk(0.70))
                    .lineLimit(2)
        }
        .padding(.horizontal, 9)
        .padding(.vertical, 6)
        .frame(maxWidth: .infinity, alignment: .leading)
        .background(RoundedRectangle(cornerRadius: 9).fill(Color.white.opacity(0.08)))
        }
    }

    private var reactions: [WireReactionGroup] { PulseReactionId.groups(message.reactions) }

    private var reactionChips: some View {
        HStack(spacing: 4) {
            ForEach(reactions, id: \.emoji) { group in
                // R3-A item 4 - the chip is a Button whenever the room wires
                // the who-reacted sheet (web ReactionChip long-press → drawer
                // parity, native affordance = tap). Without the callback the
                // chip stays decorative (threads).
                Button {
                    PulseHaptics.tap()
                    onReactionChip?(message, group.emoji)
                } label: {
                    // R19-b - the chip renders the NORMALIZED reaction's SF
                    // Symbol + count: the wire group key is never rendered raw.
                    HStack(spacing: 3) {
                        Image(systemName: PulseReactionId.normalize(group.emoji).symbolName)
                            .font(.system(size: 10, weight: .semibold))
                            .foregroundStyle(PulseTheme.emberGlowTop)
                        if group.count > 1 {
                            Text("\(group.count)")
                                .font(.caption2.weight(.semibold))
                                .foregroundStyle(PulseTheme.emberLabelInk(fallback: Color.white.opacity(0.55)))
                        }
                    }
                    .padding(.horizontal, 7)
                    .padding(.vertical, 2)
                    // EMB-I - glass circle chips: white 10% + white 12% ring.
                    .background(
                        Capsule()
                            .fill(PulseTheme.emberQuietFill(fallback: Color.white.opacity(0.10)))
                            .overlay(Capsule().strokeBorder(PulseTheme.emberQuietRim(fallback: Color.white.opacity(0.12)), lineWidth: 1)),
                    )
                    .contentShape(Capsule())
                }
                .buttonStyle(.plain)
                .accessibilityLabel(
                    onReactionChip == nil
                        ? "\(group.count) reactions with \(PulseReactionId.normalize(group.emoji).label)"
                        : "Who reacted with \(PulseReactionId.normalize(group.emoji).label) - \(group.count) people",
                )
            }
        }
        .offset(y: 12)
    }

    private func reactionChipsHeight() -> CGFloat {
        reactions.isEmpty ? 0 : 14
    }
}

/// R3-A items 6/7 - the web BubbleText outcome natively. Runs come from the
/// tested pure logic (PulseBubbleTextLogic = buildMentionRuns + the ported
/// FORMAT_RE parser + the R4-A splitUrlSegments composition); the renderer:
///   • concatenates consecutive inline runs into ONE SwiftUI Text (perfect
///     flow for the common bold/italic/code/mention cases),
///   • renders ```pre``` blocks and ||spoiler|| runs as detached blocks -
///     spoilers blur + tap-reveal (web SpoilerSpan :6804-6834 parity),
///   • R4-A item 1 - url runs ride AttributedString `.link` so they render
///     as tappable links INSIDE the composed text (web renderPlain anchors,
///     :6873-6896). One attributed Text per inline chunk keeps every
///     per-run attribute (including links) intact - Text-concatenation
///     fragments cannot reliably carry per-run links.
/// Performance: the parsed run list is NSCache'd per message id + roster
/// signature (PulseBubbleTextLogic.cachedRuns) so LazyVStack re-renders
/// never re-scan long bodies.
struct PulseBubbleBody: View {
    let content: String
    let cacheKey: String
    let memberNames: [String]
    let mine: Bool
    var softNative = false

    @State private var revealedSpoilers: Set<Int> = []
    @Environment(\.pulseBotanicalTheme) private var botanicalTheme

    private var inlineAccent: Color {
        if softNative { return PulseSoftSurface.accent }
        return botanicalTheme.seasonalAppearance == nil ? (mine ? .white : PulseTheme.accent) : PulseTheme.emberGlowTop
    }

    var body: some View {
        let runs = PulseBubbleTextLogic.cachedRuns(key: cacheKey, content: content, memberNames: memberNames)
        VStack(alignment: .leading, spacing: 3) {
            ForEach(Array(blocked(runs).enumerated()), id: \.offset) { _, block in
                chunkView(block)
            }
        }
        .textSelection(.enabled)
    }

    /// One rendered chunk: a pure inline run list → one attributed Text;
    /// a pre/spoiler run → its dedicated block view.
    @ViewBuilder
    private func chunkView(_ chunk: [PulseBubbleTextLogic.Run]) -> some View {
        if let first = chunk.first {
            switch first.style {
            case .pre:
                preBlock(first.text)
            case .spoiler:
                spoilerBlock(first.text, id: spoilerId(first.text))
            default:
                inlineText(chunk)
            }
        }
    }

    /// R4-A item 1 - inline chunks assemble as ONE AttributedString so a
    /// `.link` run stays tappable inside the composed Text (the previous
    /// Text(a)+Text(b) fragments could not carry per-run links). Attribute
    /// parity with the R3 styled() modifiers is preserved run-for-run.
    private func inlineText(_ runs: [PulseBubbleTextLogic.Run]) -> Text {
        var attributed = AttributedString()
        for run in runs {
            attributed += styled(run)
        }
        return Text(attributed)
    }

    /// Web run styling parity (BubbleText :6898-6967): bold/italic/underline/
    /// strike, mono code chips, emerald mention chips - plus R4-A url runs
    /// as real anchors (underline, mine = white, else emerald-700/400;
    /// www. opens prefixed https:// exactly like the web href :6879). Run
    /// backgrounds make the chips readable on BOTH bubble fills (web
    /// bg-emerald-500/20).
    private func styled(_ run: PulseBubbleTextLogic.Run) -> AttributedString {
        var piece = AttributedString(run.text)
        switch run.style {
        case .plain:
            break
        case .bold:
            piece.inlinePresentationIntent = .stronglyEmphasized
        case .italic:
            piece.inlinePresentationIntent = .emphasized
        case .underline:
            piece.underlineStyle = .single
        case .strike:
            piece.strikethroughStyle = .single
        case .code:
            piece.font = .system(.callout, design: .monospaced)
            piece.backgroundColor = mine ? Color.white.opacity(0.20) : Color.primary.opacity(0.07)
        case .pre:
            break
        case .spoiler:
            break
        case .mention:
            piece.inlinePresentationIntent = .stronglyEmphasized
            piece.foregroundColor = inlineAccent
            piece.backgroundColor = inlineAccent.opacity(0.17)
        case .url:
            // Web renderPlain :6876-6891 - href https://-prefixes www.,
            // underline, text-white on my bubbles / emerald-700 light and
            // emerald-400 dark otherwise. A token the URL parser cannot
            // promote to a URL degrades to styled text (honest, no crash).
            piece.link = Self.linkURL(for: run.text)
            piece.underlineStyle = .single
            piece.foregroundColor = inlineAccent
        }
        return piece
    }

    /// Web anchor href parity: "www." tokens open as https://www.… (the
    /// regex keeps scheme-less tokens only when they start with www.);
    /// http(s):// tokens open as-is. Returns nil for unsalvageable tokens.
    private static func linkURL(for value: String) -> URL? {
        if value.hasPrefix("www.") {
            return URL(string: "https://" + value)
        }
        return URL(string: value)
    }

    /// ```pre``` - block-level mono card (web :6917-6928).
    private func preBlock(_ text: String) -> some View {
        Text(text)
            .font(.system(.callout, design: .monospaced))
            .frame(maxWidth: .infinity, alignment: .leading)
            .padding(.horizontal, 8)
            .padding(.vertical, 6)
            .background(
                RoundedRectangle(cornerRadius: 8, style: .continuous)
                    .fill(mine ? Color.black.opacity(0.20) : Color.primary.opacity(0.06)),
            )
            .accessibilityLabel("Code block")
    }

    /// ||spoiler|| - blur-reveal (web SpoilerSpan: 5px blur + wash, tap once).
    private func spoilerBlock(_ text: String, id: Int) -> some View {
        let revealed = revealedSpoilers.contains(id)
        return Text(text)
            .padding(.horizontal, 3)
            .padding(.vertical, 1)
            .background(
                RoundedRectangle(cornerRadius: 4, style: .continuous)
                    .fill(revealed ? Color.clear : (mine ? Color.white.opacity(0.25) : Color.secondary.opacity(0.20))),
            )
            .blur(radius: revealed ? 0 : 5)
            .onTapGesture {
                guard !revealed else { return }
                PulseHaptics.tap()
                revealedSpoilers.insert(id)
            }
            .accessibilityLabel(revealed ? text : "Hidden spoiler - tap to reveal")
    }

    /// Spoiler ids must survive re-renders even when the SAME text appears
    /// twice - key on the run text (revealed state is per-row @State anyway).
    private func spoilerId(_ text: String) -> Int {
        PulseTheme.hashString(text)
    }

    /// Groups consecutive runs so pre/spoiler split the flow into blocks and
    /// everything else concatenates inline (web <p> semantics).
    private func blocked(_ runs: [PulseBubbleTextLogic.Run]) -> [[PulseBubbleTextLogic.Run]] {
        var blocks: [[PulseBubbleTextLogic.Run]] = []
        var inline: [PulseBubbleTextLogic.Run] = []
        for run in runs {
            if run.style == .pre || run.style == .spoiler {
                if !inline.isEmpty {
                    blocks.append(inline)
                    inline = []
                }
                blocks.append([run])
            } else {
                inline.append(run)
            }
        }
        if !inline.isEmpty {
            blocks.append(inline)
        }
        return blocks
    }
}

/// Room state holder - transport lives in PulseSession; this owns messages,
/// drafts, replies, receipts and the live signal subscriptions.
@MainActor
final class RoomViewModel: ObservableObject {
    enum Phase: Equatable { case idle, loading, loaded, failed(String) }

    typealias Typer = PulseSession.Typer

    /// Wave 1 attach flow - a staged photo/document awaiting upload + send.
    struct StagedMedia: Equatable {
        enum Kind { case image, file, audio }
        /// R42 - stable identity of this selection across the durable journal
        /// (rehydration after process death + consumption receipts).
        var selectionId: String = UUID().uuidString
        let kind: Kind
        let dataUrl: String
        let fileName: String?
        let fileSize: Int?
        /// Local preview for the staged card (images only).
        let previewURL: URL?
        /// Wave 2 view-once - image sends only (server: viewOnce needs imagePath).
        let viewOnce: Bool
        var durationMs: Double? = nil
        var previewData: Data? = nil
        var destinationTopic: String? = nil
        var destinationReply: String? = nil
        var isGIF:Bool{kind == .image && dataUrl.hasPrefix(AnuxeveGIF.prefix)}
        var isImportedAudio:Bool{kind == .audio && fileName=="Audio attachment"}
    }

    @Published private(set) var messages: [WireChatMessage] = [] {
        didSet {
            if maskTransportAvailable || !maskSourceRows.isEmpty { indexMaskSourceRows() }
            noteRiverChanged()
        }
    }
    @Published private(set) var armedInteraction: ArmedInteraction?
    @Published private(set) var treatmentNeedsReview = false
    @Published private(set) var treatmentReady = false
    @Published private(set) var treatmentReadError: String?
    private var savedTreatment: PulseComposerTreatment?
    private var canSendReviewedDraft: Bool { treatmentReady && !treatmentNeedsReview }

    private func mayPreviewInteraction(_ effect: ArmedInteraction) -> Bool {
        canSendReviewedDraft && armedInteraction == effect && !maskTransmissionHeld && !dmBlocked &&
        (effect != .whisperline || (!isGroupRoom && !isNotebookRoom)) &&
        !isRecording && !anonOn && editingTarget == nil && staged == nil
    }

    fileprivate func interactiveDraftPreview(_ effect: ArmedInteraction) -> (text: String, choice: UUID, revision: PulseDraftReceipt.PreviewID, owns: () -> Bool)? {
        guard mayPreviewInteraction(effect), let session, session.ready,
              let scope = treatmentStore(session, active: true), draftJournalStore == ObjectIdentifier(scope.store),
              let marker = savedTreatment, marker.effect == effect.rawValue,
              let receipt = draftJournal?.captureReceipt() else { return nil }
        let exact = draft.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !exact.isEmpty else { return nil }
        return (exact, marker.id, receipt.previewID, { [weak self, weak session] in
            guard let self, let session, session.ready, self.mayPreviewInteraction(effect),
                  let current = self.treatmentStore(session, active: true),
                  self.draftJournalStore == ObjectIdentifier(current.store) else { return false }
            return self.savedTreatment == marker && self.draftJournal?.matches(receipt) == true &&
                self.draft.trimmingCharacters(in: .whitespacesAndNewlines) == exact
        })
    }

    private func treatmentStore(_ session: PulseSession, active: Bool) -> (owner: String, store: PulseStore)? {
        guard acceptsAttachmentSession(session, conversationId: conversationId),
              draftTreatmentGateway == session.api.baseURL,
              let viewer = session.viewer, let store = session.store, store.composerOwner == viewer.id,
              !active || (session.isForeground && session.activeRoomId == conversationId) else { return nil }
        return (viewer.id, store)
    }

    func requireTreatmentReviewAfterBackground() {
        if savedTreatment != nil { treatmentNeedsReview = true }
    }

    func checkInteractionDraft(session: PulseSession, reclaim: Bool = false) {
        do {
            guard let scope = treatmentStore(session, active: false),
                  draftJournalStore == nil || draftJournalStore == ObjectIdentifier(scope.store) else { throw CocoaError(.userCancelled) }
            if draftJournal == nil || (reclaim && draftJournal?.isCurrentOwner != true) {
                let journal = PulseDraftJournal(store: scope.store, conversationId: conversationId)
                draftJournal = journal
                draftJournalStore = ObjectIdentifier(scope.store)
                if let restored = journal.snapshot, editingTarget == nil {
                    hydratingDraft = true
                    draft = restored
                    hydratingDraft = false
                }
            }
            guard draftJournal?.isCurrentOwner == true else { throw CocoaError(.userCancelled) }
            let refreshed = try scope.store.savedComposerTreatment(owner: scope.owner, room: conversationId)
            let previous = armedInteraction
            savedTreatment = refreshed
            // Even if a second window removed its marker, this screen may still hold the body.
            armedInteraction = refreshed.flatMap { ArmedInteraction(rawValue: $0.effect) }
                ?? (draft.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty ? nil : previous)
            treatmentNeedsReview = armedInteraction != nil
            treatmentReady = true
            treatmentReadError = nil
        } catch {
            treatmentReady = false
            treatmentReadError = "The saved interactive choice couldn’t be checked. Your draft is kept."
        }
    }

    private func localDraftMayBeScheduled(_ session: PulseSession) -> Bool {
        guard let scope = treatmentStore(session, active: false) else { return false }
        do { return try scope.store.savedComposerTreatment(owner: scope.owner, room: conversationId) == nil }
        catch { return false }
    }

    private func replaceTreatment(_ treatment: PulseComposerTreatment?, session: PulseSession) -> Bool {
        guard !scheduling, treatmentReady, draftJournal?.isCurrentOwner == true,
              let scope = treatmentStore(session, active: true) else {
            errorText = "Check the saved draft treatment before sending."
            return false
        }
        do {
            try scope.store.changeComposerTreatment(owner: scope.owner, room: conversationId,
                expected: savedTreatment, replacement: treatment)
            savedTreatment = treatment
            treatmentNeedsReview = false
            treatmentReadError = nil
            errorText = nil
            return true
        } catch {
            treatmentReady = false
            treatmentReadError = "The saved choice changed. Check it again before sending."
            return false
        }
    }

    func armInteraction(_ effect: ArmedInteraction) {
        guard !maskTransmissionHeld, editingTarget == nil, staged == nil, !dmBlocked,
              effect != .whisperline || (!isGroupRoom && !isNotebookRoom) else {
            errorText = "Finish the current chat action before preparing this effect."
            return
        }
        guard !anonOn else { errorText = "Turn off Incognito before choosing interactive text."; return }
        guard let session else { return }
        let choice = savedTreatment.flatMap { $0.effect == effect.rawValue ? $0 : nil }
            ?? PulseComposerTreatment(effect: effect.rawValue, id: UUID())
        if replaceTreatment(choice, session: session) { armedInteraction = effect }
    }

    func cancelInteraction() {
        guard let session else { return }
        if replaceTreatment(nil, session: session) { armedInteraction = nil }
    }

    enum MaskAvailabilityCheck: Equatable { case notChecked, checking, unconfirmed, verified }

    @Published private(set) var ownedMasks: [WireNativeMaskSession] = []
    @Published private(set) var maskAvailabilityCheck: MaskAvailabilityCheck = .notChecked
    @Published private(set) var maskControlReady = false
    @Published private(set) var maskTransportAvailable = false
    @Published private(set) var maskAudienceEligible = false
    @Published private(set) var maskBusy = false
    @Published fileprivate var maskSealCue: RoomMaskSealCue?
    private var maskSealExpiry: Task<Void, Never>?
    fileprivate struct MaskActionNotice {
        let message: String
        let namedSending: Bool
    }
    @Published fileprivate var maskActionNotice: MaskActionNotice?
    private var maskNoticeExpiry: Task<Void, Never>?
    private var maskForegroundEpoch = UUID()

    private func publishMaskNotice(_ message: String, namedSending: Bool = false) {
        maskNoticeExpiry?.cancel()
        maskActionNotice = MaskActionNotice(message: message, namedSending: namedSending)
        maskNoticeExpiry = Task { [weak self] in
            do { try await Task.sleep(for: .seconds(5)) } catch { return }
            if !Task.isCancelled { self?.maskActionNotice = nil }
        }
    }

    func retireMaskPresentation() {
        maskForegroundEpoch = UUID()
        maskReadTicket = UUID()
        maskAvailabilityCheck = .notChecked
        maskSealExpiry?.cancel(); maskSealCue = nil
        maskNoticeExpiry?.cancel(); maskActionNotice = nil
        showRecentMasks()
        if maskBusy || maskControlReady || pendingMaskStart != nil { maskUnconfirmed = true }
    }

    private func publishMaskSeal(sealed: Bool) {
        let clock = ContinuousClock()
        let started = clock.now
        let cue = RoomMaskSealCue(sealed: sealed, startedAt: started, expiresAt: started.advanced(by: .milliseconds(850)))
        maskSealExpiry?.cancel()
        maskSealCue = cue
        maskSealExpiry = Task { [weak self] in
            do { try await clock.sleep(until: cue.expiresAt) } catch { return }
            if !Task.isCancelled, self?.maskSealCue == cue { self?.maskSealCue = nil }
        }
    }
    @Published private var maskUnconfirmed = false
    var maskNeedsRefresh: Bool { maskUnconfirmed || pendingMaskStart != nil }
    @Published private(set) var pendingMaskStart: PulsePendingMaskStart?
    @Published private(set) var maskArchive: WireOwnedMaskPage?
    @Published private var maskRecentBefore: String?
    private var maskArchiveBusy = false
    private var maskArchiveRead = UUID()
    private var maskOlderCursor: String? { maskArchive == nil ? maskRecentBefore : maskArchive?.nextBefore }
    var canLoadOlderMasks: Bool { maskOlderCursor != nil && !maskBusy && !maskUnconfirmed }

    func showRecentMasks() {
        maskArchiveRead = UUID()
        maskArchive = nil
    }

    func loadOlderMasks(session: PulseSession) async {
        guard canLoadOlderMasks, !maskArchiveBusy, let before = maskOlderCursor,
              let owner = session.viewer?.id, maskContextCurrent(session, owner: owner) else { return }
        let ticket = maskReadTicket
        let archiveRead = UUID()
        maskArchiveRead = archiveRead
        maskArchiveBusy = true
        defer { maskArchiveBusy = false }
        do {
            let page = try await session.api.nativeMaskSessions(conversationId: conversationId, before: before)
            guard !Task.isCancelled, ticket == maskReadTicket, archiveRead == maskArchiveRead, !maskBusy,
                  maskContextCurrent(session, owner: owner) else { return }
            maskArchive = page
        } catch {
            guard !Task.isCancelled, ticket == maskReadTicket, archiveRead == maskArchiveRead,
                  maskContextCurrent(session, owner: owner) else { return }
            errorText = "Could not load older masks. Try again."
        }
    }
    private var maskReadTicket = UUID()
    private var maskProofBusy = false
    private var maskProofOffset = 0
    private struct MaskAttribution {
        let name: String
        let deadline: ContinuousClock.Instant
    }
    @Published private var maskAttributions: [WireMaskRevealReference: MaskAttribution] = [:]
    private var maskSourceRows: [String: WireChatMessage] = [:]

    private func indexMaskSourceRows() {
        maskSourceRows = Dictionary(messages.lazy.filter { $0.conversationId == self.conversationId }
            .map { ($0.id, $0) }, uniquingKeysWith: { _, newer in newer })
    }

    private func permitsLoadedMaskSource(id: String, mask: String) -> Bool {
        guard let row = maskSourceRows[id] else { return true }
        return row.permitsMaskName(for: mask)
    }

    private var maskProofScope: UUID?
    private var maskRoomAccess = false
    private var maskRoomAccessRevision = UUID()
    private var maskRoomAccessObservation: AnyCancellable?
    private var maskAttributionExpiry: Task<Void, Never>?

    func openMaskProofScope(session: PulseSession) -> UUID {
        if let previous = maskProofScope { closeMaskProofScope(previous) }
        let scope = UUID()
        maskProofScope = scope
        guard let owner = session.viewer?.id, let store = session.store,
              maskContextCurrent(session, owner: owner) else { return scope }
        let epoch = session.sessionGeneration
        maskRoomAccess = (try? store.permitsMaskAttribution(room: conversationId, viewer: owner)) == true
        maskRoomAccessObservation = store.observeMaskRoomAccess(room: conversationId, viewer: owner)
            .removeDuplicates()
            .receive(on: DispatchQueue.main)
            .sink(receiveCompletion: { [weak self] _ in
                guard let self, self.maskProofScope == scope else { return }
                self.setMaskRoomAccess(false)
            }, receiveValue: { [weak self, weak session, weak store] allowed in
                guard let self, self.maskProofScope == scope else { return }
                guard let session, let store, session.store === store,
                      session.sessionGeneration == epoch, self.maskContextCurrent(session, owner: owner) else {
                    self.setMaskRoomAccess(false)
                    return
                }
                self.setMaskRoomAccess(allowed)
            })
        return scope
    }

    private func setMaskRoomAccess(_ allowed: Bool) {
        guard maskRoomAccess != allowed else { return }
        maskRoomAccess = allowed
        maskRoomAccessRevision = UUID()
        if !allowed { clearMaskAttributions() }
    }

    func closeMaskProofScope(_ scope: UUID) {
        guard maskProofScope == scope else { return }
        maskProofScope = nil
        maskRoomAccessObservation?.cancel()
        maskRoomAccessObservation = nil
        setMaskRoomAccess(false)
        maskSourceRows = [:]
        clearMaskAttributions()
    }

    private func clearMaskAttributions() {
        maskAttributionExpiry?.cancel()
        maskAttributionExpiry = nil
        maskAttributions = [:]
        maskProofOffset = 0
    }

    private func exactMaskName(id: String, mask: String, session: PulseSession) -> String? {
        guard maskTransportAvailable, maskRoomAccess, maskProofScope != nil, session.isForeground, let owner = session.viewer?.id,
              maskContextCurrent(session, owner: owner),
              let proof = maskAttributions[WireMaskRevealReference(messageId: id, sessionId: mask)],
              proof.deadline > ContinuousClock().now else { return nil }
        return proof.name
    }

    func ephemeralMaskAuthor(for message: WireChatMessage, session: PulseSession) -> String? {
        guard message.conversationId == conversationId, let mask = message.mask,
              message.permitsMaskName(for: mask.id) else { return nil }
        return exactMaskName(id: message.id, mask: mask.id, session: session)
    }

    func ephemeralMaskQuoteAuthor(in message: WireChatMessage, session: PulseSession) -> String? {
        guard message.conversationId == conversationId, message.deletedAt == nil, message.viewOnce != true,
              PulseRemediationLogic.isAlive(message.expiresAt), let quote = message.replyTo,
              quote.deleted != true, quote.viewOnce != true, quote.quoteVersion == 1,
              PulseRemediationLogic.isAlive(quote.expiresAt), let mask = quote.maskSessionId,
              permitsLoadedMaskSource(id: quote.id, mask: mask) else { return nil }
        return exactMaskName(id: quote.id, mask: mask, session: session)
    }

    private func scheduleMaskAttributionExpiry(_ scope: UUID) {
        maskAttributionExpiry?.cancel()
        guard let deadline = maskAttributions.values.map(\.deadline).min() else { return }
        maskAttributionExpiry = Task { [weak self] in
            let clock = ContinuousClock()
            do { try await clock.sleep(until: deadline, tolerance: .zero) } catch { return }
            guard let self, !Task.isCancelled, self.maskProofScope == scope else { return }
            self.maskAttributions = self.maskAttributions.filter { $0.value.deadline > clock.now }
            self.scheduleMaskAttributionExpiry(scope)
        }
    }

    var activeOwnedMask: WireNativeMaskSession? {
        ownedMasks.first { $0.endedAt == nil && $0.revealedAt == nil }
    }
    var maskTransmissionHeld: Bool { maskBusy || maskUnconfirmed || pendingMaskStart != nil || activeOwnedMask != nil }

    @Published private(set) var phase: Phase = .idle
    @Published private(set) var errorText: String?
    @Published private(set) var typers: [Typer] = []
    @Published private(set) var partnerLastReadAt: Date?
    @Published private(set) var deliveryReceipt:RoomMotionAck?
    @Published var draft = "" {
        didSet {
            if oldValue != draft && !hydratingDraft {
                draftEditRevision &+= 1
                if let target = editingTarget, let session, session.sessionGeneration == readSessionGeneration,
                   let owner = session.viewer?.id, let store = session.store {
                    do { try store.saveComposerEdit(target,text: draft,owner: owner) }
                    catch { errorText = "Edited text could not be saved: check device storage" }
                } else if editingTarget == nil { journalDraft(draft) }
            }
        }
    }
    private var hydratingDraft = false
    private var draftEditRevision: UInt64 = 0
    private var draftBeforeEdit: String?
    private var replyBeforeEdit: WireChatMessage?
    private var editSaveTask: Task<Void, Never>?
    private var editGeneration = UUID()
    @Published private(set) var savingEdit = false
    @Published var replyTarget: WireChatMessage?

    // Wave 1 - pagination, threads, actions, search, jump, media.
    @Published private var historyWindow = PulseHistoryWindow()
    var hasMore: Bool { historyWindow.hasMore }
    @Published private(set) var loadingOlder = false
    @Published private(set) var replyCounts: [String: Int] = [:]
    @Published private(set) var signedReplyCounts: [String: Int] = [:]
    private var countWatch = UUID()
    private var nextReplyCountExpiry: Date?
    var threadCountRoots: [String] { PulseThreadCountPolling.recentRoots(messages, includeDeleted: true) }
    @Published private(set) var pins: [WireChatMessage] = []
    @Published private(set) var flashMessageId: String?
    @Published private(set) var jumpRequestRevision: UInt64 = 0
    @Published private(set) var jumpTargetId: String?
    @Published private(set) var jumpThreadRoot: WireChatMessage?
    private(set) var jumpThreadReplyId: String?
    func consumeThreadJump() { jumpThreadRoot = nil; jumpThreadReplyId = nil }
    @Published private(set) var searchResults: [WireSearchMessage] = []
    @Published private(set) var searching = false
    @Published private(set) var roomSearchNext: String?
    @Published private(set) var roomSearchError: String?
    @Published private(set) var roomSearchConfirmed = false
    @Published private(set) var roomQueueCounts: RoomQueueCounts?
    @Published var editingTarget: WireChatMessage?
    @Published var staged: StagedMedia?
    @Published var caption = "" {
        didSet {
            // R42 - caption edits persist on top of the staged selection so a
            // process death mid-caption restores the typed text.
            if oldValue != caption, staged != nil { persistStagedEdit() }
        }
    }
    @Published private(set) var uploading = false
    struct RoomPhotoBatchProgress {
        let ready: Int
        let total: Int
    }
    struct RoomPhotoBatchReview {
        let id: UUID
        let topicId: String?
        let photos: [Data]
    }
    @Published private(set) var roomPhotoBatchProgress: RoomPhotoBatchProgress?
    @Published private(set) var roomPhotoBatch: RoomPhotoBatchReview?
    private var roomPhotoBatchScope: ReviewedRoomMediaScope?
    private var roomPhotoBatchTask: Task<Void, Never>?

    // ── REM-B - scheduled / slow-mode / incognito / slash ──
    /// F-MS-18 - the viewer's pending scheduled rows for THIS room (the list
    /// feeds the composer banner chip; the manager sheet lists details).
    /// R5-A Item 6 - the chip now also surfaces the SOONEST non-cancelled
    /// row's relative stamp (web scheduledChip parity), so the full list
    /// replaces the bare count.
    @Published private(set) var scheduledItems: [WireScheduledItem] = []
    /// F-MS-18 - pending-row count for the chip (R5-A: derived from the list).
    var scheduledCount: Int { scheduledItems.filter { $0.cancelledAt == nil }.count }
    private var scheduledRevision = UUID()
    private var scheduling = false
    /// R5-A Item 6 - web scheduledChip parity: "{next} · {count} pending -
    /// tap to manage" where next = the soonest non-cancelled row's stamp
    /// (web formatListStamp(items[0]); the API sorts pending soonest-first).
    var scheduledChipText: String? {
        guard !scheduledItems.isEmpty else { return nil }
        let next = PulseFormat.listStamp(PulseScheduledChip.nextIso(in: scheduledItems))
        if next.isEmpty {
            return scheduledCount == 0 ? "Scheduled messages need attention - tap to manage" : "\(scheduledCount) pending - tap to manage"
        }
        return "\(next) · \(scheduledCount) pending - tap to manage"
    }
    /// F-MS-20 - slow-mode lockout: after a 429 the composer refuses sends
    /// until the server-suggested window elapses (countdown chip in the UI).
    @Published private(set) var slowModeLockUntil: Date?
    @Published private(set) var slowModeRemainingSeconds = 0
    /// F-MS-17 - incognito mask (groups only): sends ride anon:true and the
    /// optimistic bubble shows the deterministic FNV-1a alias.
    @Published var anonOn = false
    /// F-MS-22 - sheet command armed by the slash palette ('/poll' etc.) -
    /// the view consumes it in onChange to present the right surface.
    @Published var pendingSlashSheet: String?
    /// R1-W2B F-MS-29 - the viewer's quick phrases for the composer rail
    /// (server CRUD via /api/users/{id}/phrases; the manage sheet reloads
    /// this through loadQuickPhrases after every mutation).
    @Published private(set) var quickPhrases: [WireQuickPhrase] = []

    // ── R2-B - unread divider · jump-pill missed count · AI recap · veil ──
    /// R30-c - the tap-time unread anchor (web chats-tab.tsx:431-435 freeze):
    /// MY lastReadAt from the route-carried summary when the row showed an
    /// unread badge, else nil - nil means the divider never places.
    private let firstUnreadMessageId: String?
    private var topicUnreadAnchors: [String: String] = [:]
    private var capturedTopicAnchors: Set<String> = []

    private func captureTopicAnchor(_ id: String?) {
        guard let id, !capturedTopicAnchors.contains(id),
              let topic = topics.first(where: { $0.id == id }), topic.unreadCount != nil else { return }
        capturedTopicAnchors.insert(id)
        topicUnreadAnchors[id] = topic.firstUnreadMessageId
    }
    /// Count distinct incoming arrivals, never changes in rendered history length.
    @Published private(set) var missedCount = 0
    private var missedMessages = PulseMissedMessages()
    private var missedScopeRevision: UInt64 = 0
    /// Measured tail visibility owns badge clearing; tapping Jump alone does not.
    @Published var isTailVisible = false {
        didSet { if oldValue != isTailVisible { noteRiverChanged() } }
    }
    @Published var readSurfaceObscured = false { didSet { noteRiverChanged() } }

    @Published private(set) var readReceiptMembers: [WireConversationMember] = []

    func messageInfo(_ id: String, now: Date = Date()) -> WireChatMessage? {
        guard session?.sessionGeneration == readSessionGeneration else { return nil }
        return messages.first { $0.id == id && $0.conversationId == conversationId &&
            PulseRemediationLogic.isAlive($0.expiresAt, now: now) }
    }

    /// Only a bound, revision-accepted canonical response reaches this method.
    /// The retained river is not a database observation; patch it explicitly,
    /// without replacing content, generating arrivals or inventing a local row.
    @discardableResult
    func applyMessageReadState(_ id: String, memberships: [String], startedAt revision: UInt64, snapshotVersion: UInt64? = nil) -> Bool {
        guard let session, session.sessionGeneration == readSessionGeneration,
              snapshotVersion == nil || session.store?.messageSnapshotVersion(id) == snapshotVersion,
              session.acceptsSyncMessage(id, startedAt: revision), !id.hasPrefix("local_"),
              let index = messages.firstIndex(where: { $0.id == id && $0.conversationId == conversationId }),
              (messages[index].readByMembershipIds ?? []) != memberships else { return false }
        messages[index].readByMembershipIds = memberships
        return true
    }

    private var readerMemberships: [String: String] = [:]
    private var visibleReadIDs: Set<String> = []

    func updateReadViewport(visibleIDs: Set<String>, tailVisible: Bool) {
        let changed = visibleReadIDs != visibleIDs
        visibleReadIDs = visibleIDs
        if isTailVisible != tailVisible { isTailVisible = tailVisible }
        else if changed { noteRiverChanged() }
    }

    func updateReadBoundary() {
        guard let session, session.sessionGeneration == readSessionGeneration,
              session.ownsRoomReadVisit(conversationId: conversationId, entryID: readVisitID) else { return }
        let boundaries = readSurfaceObscured ? [] : messages.filter {
            visibleReadIDs.contains($0.id) && !$0.id.hasPrefix("local_") && $0.deletedAt == nil &&
                PulseRemediationLogic.isAlive($0.expiresAt)
        }.map(\.id)
        session.setVisibleReadBoundaries(conversationId: conversationId, messageIds: boundaries)
    }

    /// Web showJump - armed when a new tail lands while scrolled away,
    /// cleared at the bottom (never by the scroll position alone).
    @Published private(set) var showJumpPill = false
    /// R34-b - live recap card content; nil = no card. Loading while the
    /// LLM summarizes, then the returned summary; auto-dismisses after 15 s.
    enum RecapPhase: Equatable { case loading; case ready(text: String, basedOn: Int) }
    @Published private(set) var recap: RecapPhase?
    private var recapDismissTask: Task<Void, Never>?
    /// R38 - the room-wide screen-security switch (server conversation flag;
    /// nil = unknown / older relay → keep the inactive veil).
    @Published var roomScreenPrivacy: Bool?
    private var roomScreenPrivacyExpiry: TimeInterval = 0
    var freshRoomScreenPrivacy: Bool? {
        ProcessInfo.processInfo.systemUptime < roomScreenPrivacyExpiry ? roomScreenPrivacy : nil
    }
    func refreshRoomPrivacyLease(session: PulseSession) {
        if freshRoomScreenPrivacy == nil && roomScreenPrivacy != nil { roomScreenPrivacy = nil }
        scheduleReceiptMembersRefresh(session: session)
    }
    /// R47 - DM blocked-pair dead-end (wire detail `dmBlocked`, a UserBlock
    /// in EITHER direction; server 403 stays the enforcement - client is UX
    /// only). False until the room-open detail GET says otherwise.
    @Published private(set) var dmBlocked = false

    // Wave 2 - voice recording, playback, polls, transcription, topics.
    @Published private(set) var isRecording = false
    @Published private(set) var recordingElapsedMs: Double = 0
    @Published private(set) var sendingVoice = false
    /// D31 - live mic levels (0…1) sampled every 100 ms while held; the
    /// composer renders the last VoiceMath.liveWaveformBars as bars.
    @Published private(set) var recordingAmplitudes: [Double] = []
    @Published private(set) var transcriptionBusy: Set<String> = []
    @Published private(set) var topics: [WireTopic] = []
    /// nil = General = the WHOLE room unfiltered (spec §1 row 9).
    @Published var activeTopicId: String?
    @Published private(set) var voiceRate: Float

    /// W7 - carrier rows (game / tournament / red packet) land instantly from
    /// the flow that created them; the next window refresh reconciles.
    func injectCarrier(_ m: WireChatMessage) {
        guard m.conversationId == conversationId, !messages.contains(where: { $0.id == m.id }) else { return }
        messages.append(m)
    }

    private let conversationId: String
    fileprivate let readSessionGeneration: UUID
    private let readVisitID: UUID
    var mediaVisitID: UUID { readVisitID }
    private let isGroupRoom: Bool
    private let isNotebookRoom: Bool
    private weak var session: PulseSession?
    private var cancellables: Set<AnyCancellable> = []
    private var typingStopTask: Task<Void, Never>?
    private var lastTypingSentAt: TimeInterval?
    private var incomingEffectHistory = PulseIncomingAlertHistory()
    private var draftSaveTask: Task<Void, Never>?
    private var draftJournal: PulseDraftJournal?
    private var draftJournalStore: ObjectIdentifier?
    private var flashClearTask: Task<Void, Never>?
    private var initialJumpMessageId: String?
    @Published private(set) var entryHasExactNavigationIntent = false
    /// Member read watermarks (id → lastReadAt) - group-aware "Seen".
    private var memberWatermarks: [String: Date] = [:]
    // Wave 2 voice plumbing - recorder + single active player + timers.
    private var voiceRecorder: VoiceRecorder?
    // R42 - the durable recording journal row id for the current take.
    private var voiceJournalId: String?
    private var voicePermissionTask: Task<Void, Never>?
    private var voicePermissionGeneration = UUID()
    private var recordingStartedAt: Date?
    private var recordingTicker: AnyCancellable?
    /// D31 - the session that armed the hold; the auto-send-at-cap tick needs
    /// it when the finger is still down and cannot deliver it.
    private weak var voiceSession: PulseSession?
    private var topicTicker: AnyCancellable?
    private var voicePlaybackObservation: AnyCancellable?
    private var voiceLoadingObservation: AnyCancellable?
    private let playback = PrivateChatVoicePlayback()
    @Published private(set) var voiceLoadingId: String?
    @Published private(set) var voicePlaybackDisplay: VoicePlaybackManager.PlaybackState?
    private let initialSignedRoomScope: PulseProfileSignedScope?
    private let draftTreatmentGateway: URL

    var canSend: Bool {
        if staged != nil { return true }
        return !draft.trimmingCharacters(in: .whitespaces).isEmpty && !isSlowModeLocked
    }

    /// F-MS-20 - the composer is locked while the slow-mode window runs.
    var isSlowModeLocked: Bool {
        (slowModeLockUntil ?? .distantPast) > Date()
    }

    /// F-MS-18 - scheduled-row refresh (open + after arming/cancelling).
    func loadScheduled(session: PulseSession) {
        guard !scheduling else { return }
        let epoch = session.sessionGeneration, client = session.api, store = session.store, ticket = UUID()
        scheduledRevision = ticket
        Task { [weak self] in
            guard let self else { return }
            do {
                let rows = try await client.scheduledMessages(conversationId: conversationId) {
                    session.ownsSignedRoomRead(client, generation: epoch, store: store) && self.scheduledRevision == ticket
                }
                guard !Task.isCancelled, session.ownsSignedRoomRead(client, generation: epoch, store: store), self.scheduledRevision == ticket else { return }
                self.scheduledItems = rows
            } catch {
                guard !Task.isCancelled, session.ownsSignedRoomRead(client, generation: epoch, store: store), self.scheduledRevision == ticket else { return }
                if let failure = error as? PulseAPIClient.Failure, [.auth, .forbidden, .notFound].contains(failure.kind) { self.scheduledItems = [] }
                // A failed refresh is not an empty queue; the manager provides retry.
            }
        }
    }

    /// R30-b - header-badge count: the viewer's UNFIRED reminders (web
    /// upcomingReminderCount chat-room.tsx:2311-2313 `firedAt === null`
    /// parity - the GET is viewer-scoped, so this spans all rooms).
    @Published private(set) var upcomingReminderCount = 0

    /// R30-b - lightweight upcoming fetch on room open + after the reminders
    /// sheet closes (the sheet loads its own list; the badge needs the count
    /// only - loadPins pattern). A failed fetch keeps the last honest count.
    func loadUpcomingReminderCount(session: PulseSession) {
        Task { [weak self] in
            guard let self else { return }
            let page = try? await session.api.reminders(dueOnly: false)
            self.upcomingReminderCount = PulseRoomParityLogic.upcomingReminderCount(page?.items ?? [])
        }
    }

    private var slowModeTicker: AnyCancellable?

    private func armSlowModeLock(seconds: Int) {
        slowModeLockUntil = Date().addingTimeInterval(Double(seconds))
        slowModeRemainingSeconds = seconds
        slowModeTicker?.cancel()
        slowModeTicker = Timer.publish(every: 1, on: .main, in: .common)
            .autoconnect()
            .receive(on: DispatchQueue.main)
            .sink { [weak self] _ in
                guard let self else { return }
                let remaining = Int((self.slowModeLockUntil ?? .distantPast).timeIntervalSinceNow)
                if remaining <= 0 {
                    self.slowModeLockUntil = nil
                    self.slowModeRemainingSeconds = 0
                    self.slowModeTicker?.cancel()
                    self.slowModeTicker = nil
                } else {
                    self.slowModeRemainingSeconds = remaining
                }
            }
    }

    /// Mic replaces the send arrow exactly when the web mic shows:
    /// empty draft, nothing staged, not editing, not already recording.
    var canStartVoiceRecording: Bool {
        draft.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty
            && editingTarget == nil
            && staged == nil
            && !isRecording
            && !anonOn && !dmBlocked && !maskTransmissionHeld
            && canSendReviewedDraft
            && armedInteraction == nil
    }

    init(conversation: WireConversationSummary, session: PulseSession, initialJumpMessageId: String? = nil, beginAutomaticWork: Bool = true, readVisitID: UUID = UUID()) {
        self.readVisitID = readVisitID
        self.conversationId = conversation.id
        self.readSessionGeneration = session.sessionGeneration
        self.draftTreatmentGateway = session.api.baseURL
        self.initialSignedRoomScope = PulseProfileSignedScope(session.sessionGeneration, session.api, viewer: session.viewer?.id, subject: conversation.id)
        self.draftJournal = session.store.map { PulseDraftJournal(store: $0, conversationId: conversation.id) }
        self.draftJournalStore = session.store.map { ObjectIdentifier($0) }
        self.session = session
        self.isGroupRoom = conversation.isGroup
        self.isNotebookRoom = conversation.isSelf == true
        self.initialJumpMessageId = initialJumpMessageId
        self.entryHasExactNavigationIntent = initialJumpMessageId?.isEmpty == false
        self.voiceRate = VoicePlaybackManager.storedRate()
        self.readReceiptMembers = conversation.members
        // R2-B R30-c - freeze the unread anchor from the list summary the
        // route carried (web freezes the same values at tap time).
        let viewerId = session.viewer?.id
        if conversation.isGroup && conversation.id.hasPrefix("g_"), let owner = viewerId {
            do {
                guard let store = session.store else { throw CocoaError(.fileReadNoSuchFile) }
                let pending = try store.pendingMaskStart(owner: owner, room: conversation.id)
                pendingMaskStart = pending
                let lastKnownActive = try store.hasKnownOwnMaskHold(owner: owner, room: conversation.id)
                maskUnconfirmed = pending != nil || lastKnownActive
            } catch {
                // A missing/corrupt journal isn't permission to send named text.
                maskUnconfirmed = true
            }
        }
        self.firstUnreadMessageId = conversation.firstUnreadMessageId
        self.roomScreenPrivacy = conversation.screenPrivacy
        voicePlaybackObservation = playback.$state.sink { [weak self] state in self?.voicePlaybackDisplay = state }
        voiceLoadingObservation = playback.$loadingId.sink { [weak self] id in self?.voiceLoadingId = id }
        for member in conversation.members where member.id != viewerId {
            readerMemberships[member.id] = member.readMembershipId
            if let stamp = member.lastReadAt, let at = PulseFormat.date(stamp), at.timeIntervalSince1970 > 0 {
                memberWatermarks[member.id] = at
            }
        }
        partnerLastReadAt = memberWatermarks.values.max()
        checkInteractionDraft(session: session)
        if beginAutomaticWork {
            observe(session: session)
            seedLocalState(conversation: conversation, session: session)
            let revision = draftEditRevision
            Task { [weak self] in
                guard let self else { return }
                if let text = try? await session.refreshComposerDraft(room: conversation.id),
                   session.sessionGeneration == self.readSessionGeneration, self.draftEditRevision == revision,
                   self.editingTarget == nil, self.draftJournal?.isCurrentOwner == true {
                    self.hydratingDraft = true; self.draft = text; self.hydratingDraft = false
                }
            }
            loadPins(session: session)
            startTopicTicker()
            loadTopics(session: session)
            // R42 - unsent-selection rehydration: a selection staged by a
            // previous process (photo, document or recovered recording)
            // restores with its caption instead of dying with that process.
            rehydrateStagedAttachment(session: session)
            // REM-B F-MS-18 - pending scheduled count for the composer banner.
            loadScheduled(session: session)
            // R30-b - upcoming reminders for the header badge (one quiet GET).
            loadUpcomingReminderCount(session: session)
            requestRefresh(session: session)
        }
    }

    /// Wave 2 - a recording/playback must never outlive the room. Called
    /// from ChatRoomView.onDisappear (roomVisible off); a conversation
    /// change builds a NEW view model, so its deinit covers that path.
    func handleRoomDisappeared() {
        quickPhraseTask?.cancel()
        quickPhraseReads.stop()
        privacyReads.stop()
        receiptMembersRefresh.cancel()
        cancelPhotoImport()
        cancelRoomPhotoBatch()
        journalDraft(draftBeforeEdit ?? draft)
        draftSaveTask?.cancel()
        typingStopTask?.cancel()
        typingStopTask = nil
        lastTypingSentAt = nil
        if let session, session.sessionGeneration == readSessionGeneration {
            session.emitTyping(conversationId: conversationId, recipients: [], isTyping: false)
        }
        refreshTask?.cancel()
        refreshGeneration = UUID()
        cancelHistory()
        riverReloadTask?.cancel()
        cancelVoiceRecording()
        playback.stop()
    }

    deinit {
        // Plain-class teardown only (no actor-isolated state touched).
        quickPhraseTask?.cancel()
        voiceRecorder?.cancel()
        voicePermissionTask?.cancel()
        photoImportTask?.cancel()
    }

    /// Wave 0 offline rehydration - runs BEFORE the network fetch:
    ///   • messages rehydrate from the GRDB cache (relaunch works offline)
    ///   • the composer seeds from the local draft, falling back to myDraft
    private func seedLocalState(conversation: WireConversationSummary, session: PulseSession) {
        hydratingDraft = true
        defer { hydratingDraft = false }
        if let store = session.store {
            let cached = (try? store.messages(conversationId: conversationId)) ?? []
            if !cached.isEmpty {
                messages = riverRows(from: cached)
                let cursor = PulseHistoryCursor.oldest(cached)
                historyWindow.record(cursor: cursor, hasMore: cursor != nil) // cache alone cannot prove exhaustion
                phase = .loaded
            }
            draft = draftJournal?.snapshot ?? store.draftSnapshot(conversationId: conversationId) ?? (conversation.myDraft ?? "")
        } else {
            draft = conversation.myDraft ?? ""
        }
    }

    func observe(session: PulseSession) {
        self.session = session
        cancellables.removeAll()
        let readRoom = conversationId
        session.$scheduledRecoveryRevision.dropFirst().sink { [weak self] _ in
            guard let self, session.sessionGeneration == self.readSessionGeneration else { return }
            self.loadScheduled(session: session)
        }.store(in: &cancellables)
        session.$readStateRevisions
            .map { $0[readRoom] ?? 0 }
            .removeDuplicates()
            .dropFirst()
            .receive(on: DispatchQueue.main)
            .sink { [weak self] _ in
                guard let self, self.readSessionGeneration == session.sessionGeneration else { return }
                self.loadTopics(session: session)
                self.scheduleReceiptMembersRefresh(session: session)
            }
            .store(in: &cancellables)
        if let store = session.store {
            let epoch = session.sessionGeneration
            store.observeRoomQueueCounts(conversationId)
                .removeDuplicates().receive(on: DispatchQueue.main)
                .sink(receiveCompletion: { [weak self] completion in
                    if case .failure = completion, epoch == session.sessionGeneration { self?.roomQueueCounts = nil }
                }, receiveValue: { [weak self] counts in
                    guard epoch == session.sessionGeneration, store === session.store else { return }
                    self?.roomQueueCounts = counts
                }).store(in: &cancellables)
            store.observeThreadReplyCounts(conversationId: conversationId)
                .receive(on: DispatchQueue.main)
                .removeDuplicates()
                .sink(receiveCompletion: { [weak self] completion in
                    guard let self, epoch == session.sessionGeneration else { return }
                    if case .failure = completion { self.errorText = self.errorText ?? "Couldn't update cached reply counts." }
                }, receiveValue: { [weak self] snapshot in
                    guard let self, epoch == session.sessionGeneration else { return }
                    if let deadline = snapshot.nextExpiry, deadline <= Date() {
                        self.seedReplyCounts(store: store) // delivery to the main queue may cross an expiry
                    } else {
                        self.replyCounts = snapshot.counts
                        self.nextReplyCountExpiry = snapshot.nextExpiry
                    }
                })
                .store(in: &cancellables)
        }
        session.signals
            .receive(on: DispatchQueue.main)
            .sink { [weak self] signal in
                guard let self, session.sessionGeneration == self.readSessionGeneration else { return }
                // The session commits before fanout. Read the latest stored
                // row rather than writing an older queued UI callback back.
                @MainActor func committed(_ raw: [String: Any], room: String) -> WireChatMessage? {
                    guard let incoming = PulseSession.decodeMessage(from: raw), incoming.conversationId == room,
                          let current = try? session.store?.message(id: incoming.id, now: .distantPast),
                          current.conversationId == room else { return nil }
                    return current
                }
                switch signal {
                case .messageNew(let convId, let raw):
                    guard convId == self.conversationId,
                          let message = committed(raw, room: convId) else { return }
                    if message.parentId != nil {
                        // Counts come from storage, so duplicate relay deliveries
                        // and later deletion/expiry cannot inflate the reply chip.
                        if message.senderId == session.viewer?.id { return }
                    }
                    upsert(message, countsAsArrival: true)
                    // REM-B F-MS-23 - effect-flagged rows burst full-screen.
                    if message.incomingPreview(viewerId: session.viewer?.id, roomId: convId) != nil,
                       incomingEffectHistory.admit(roomId: convId, messageId: message.id) {
                        if !readSurfaceObscured {
                            fireIncomingEffectIfAny(message, viewerId: session.viewer?.id, session: session)
                        }
                    }
                    if !message.isOutgoingFor(session.viewer?.id) {
                        Task { await session.markReadIfVisible(conversationId: self.conversationId) }
                    }
                case .messageDeleted(let convId, let raw):
                    guard convId == self.conversationId else { return }
                    if let message = committed(raw, room: convId), message.deletedAt != nil {
                        let tombstone = message
                        pins.removeAll { $0.id == message.id }
                        searchResults.removeAll { $0.id == message.id }
                        playback.revoke(messageId: message.id)
                        upsert(tombstone)
                    }
                case .messageReact(let convId, let raw):
                    guard convId == self.conversationId,
                          let message = committed(raw, room: convId) else { return }
                    upsert(message)
                case .conversationUpdated(let convId, _):
                    guard convId == self.conversationId else { return }
                    privacyReads.invalidateReads()
                    roomScreenPrivacyExpiry = 0
                    roomScreenPrivacy = nil
                    scheduleReceiptMembersRefresh(session: session)
                case .messageRead(let convId, let userId, let lastReadAt, let ids, _, let all):
                    guard convId == self.conversationId else { return }
                    loadTopics(session: session)
                    scheduleReceiptMembersRefresh(session: session)
                    for id in ids {
                        if let message = try? session.store?.message(id: id) { upsert(message) }
                    }
                    if all { Task { await self.refresh(session: session) } }
                    // Missing or reordered receipts cannot invent/regress Seen.
                    guard memberWatermarks[userId] != nil,
                          let at = lastReadAt.flatMap({ PulseFormat.date($0) }), at.timeIntervalSince1970 > 0 else { return }
                    applyKnownReadStamp(userId: userId, at: at)
                case .messageEnvelope(_, let convId, let raw):
                    // Wave 2 - message:viewed / poll:voted / link:preview carry
                    // the AUTHORITATIVE row (spec §0): upsert whole → the
                    // burn stamp, live tally and preview card paint instantly.
                    guard convId == self.conversationId,
                          let message = committed(raw, room: convId) else { return }
                    upsert(message)
                default:
                    break
                }
            }
            .store(in: &cancellables)

        session.$connected.combineLatest(session.$isForeground)
            .removeDuplicates { $0.0 == $1.0 && $0.1 == $1.1 }
            .receive(on: DispatchQueue.main)
            .sink { [weak self] connected, foreground in
                guard let self, session.sessionGeneration == self.readSessionGeneration else { return }
                if !connected || !foreground { self.typers = [] }
                if foreground && session.activeRoomId == self.conversationId {
                    self.requestRefresh(session: session)
                    self.scheduleReceiptMembersRefresh(session: session)
                } else {
                    self.refreshTask?.cancel()
                    self.receiptMembersRefresh.cancel()
                }
            }
            .store(in: &cancellables)

        // Wave 2 - realtimeRefreshTick bumps on every background mutation
        // (viewed/poll/link envelopes, outbox deliveries). Recompute the
        // active topic view so incoming topic-tagged rows land instantly
        // (the native improvement over web's 3.5 s cache poll, spec §1 row 9).
        session.$realtimeRefreshTick
            .receive(on: DispatchQueue.main)
            .sink { [weak self] _ in
                guard let self, session.sessionGeneration == self.readSessionGeneration else { return }
                refilterInPlace()
                captureTopicAnchor(activeTopicId)
                setActiveTopic(TopicHeal.healed(activeTopicId, topics: topics), session: session, feedback: false)
                if session.usesGoRealtime && session.isForeground && session.activeRoomId == self.conversationId {
                    loadTopics(session: session)
                }
            }
            .store(in: &cancellables)

        // Wave 0 - the outbox engine swaps the queued placeholder for the real
        // row (web sendMessage.onSuccess dedupe parity), drops it on 4xx.
        session.outboxEvents
            .receive(on: DispatchQueue.main)
            .sink { [weak self] event in
                self?.handleOutboxEvent(event)
            }
            .store(in: &cancellables)

        session.messageVisibilityClock
            .sink { [weak self] now in
                guard let self, session.sessionGeneration == self.readSessionGeneration else { return }
                self.refilterInPlace()
                let projectedTopics = self.topics.map { $0.removingExpiredUnread(at: now) }
                if projectedTopics != self.topics { self.topics = projectedTopics }
                if let deadline = self.nextReplyCountExpiry, deadline <= now, let store = session.store {
                    self.seedReplyCounts(store: store)
                }
            }
            .store(in: &cancellables)

        // Standard and Mirror consume the same signed, expiring typer projection.
        let typingRoom = conversationId
        session.$typers
            .map { $0[typingRoom] ?? [] }
            .removeDuplicates()
            .receive(on: DispatchQueue.main)
            .sink { [weak self, weak session] _ in
                guard let self, let session, session.sessionGeneration == self.readSessionGeneration else { return }
                self.typers = session.typers(in: typingRoom, excluding: session.viewer?.id)
            }
            .store(in: &cancellables)
    }

    private var refreshTask: Task<Void, Never>?
    private var refreshGeneration = UUID()
    private var historyTask: Task<Void, Never>?
    private var riverReloadTask: Task<Void, Never>?
    private var historyGeneration = UUID()
    private var historyCursor: PulseHistoryCursor? { historyWindow.cursor }

    private func cancelHistory() {
        historyWindow.invalidateSeed()
        historyGeneration = UUID()
        historyTask?.cancel()
        historyTask = nil
        loadingOlder = false
    }

    func requestRefresh(session: PulseSession) {
        refreshTask?.cancel()
        refreshTask = Task { [weak self] in
            guard let self else { return }
            await self.refresh(session: session)
        }
    }

    func refresh(session: PulseSession) async {
        guard session.ready, session.isForeground else { return }
        let boundaryTicket = historyWindow.revision
        let historyTopic = activeTopicId
        let arrivalScope = missedScopeRevision
        let epoch = session.sessionGeneration
        let ticket = UUID()
        refreshGeneration = ticket
        let client = session.api
        let store = session.store
        if messages.isEmpty, let store {
            messages = riverRows(from: (try? store.messages(conversationId: conversationId)) ?? [])
        }
        if let store { seedReplyCounts(store: store) }
        let catchUpBoundary = PulseMissedMessages.latestBoundary(messages)
        let cachedRows = (try? store?.messages(conversationId: conversationId)) ?? messages
        let from = PulseHistoryCursor.reconciliationStart(cached: cachedRows, displayed: messages)
        phase = messages.isEmpty ? .loading : phase
        var cursor: String?
        var seenCursors = Set<String>()
        do {
            repeat {
                try Task.checkCancellation()
                guard session.ownsSignedRoomRead(client, generation: epoch, store: store), refreshGeneration == ticket,
                      session.isForeground else { return }
                // Revisit the cached range to heal edits/deletions as well as
                // drain arbitrarily many new pages after a disconnection.
                let watermark = session.messageRevision
                let snapshotRequest = store?.beginMessageSnapshot()
                let page = try await client.messages(conversationId: conversationId,
                    syncFrom: cursor == nil ? from : nil, syncCursor: cursor)
                try Task.checkCancellation()
                guard session.ownsSignedRoomRead(client, generation: epoch, store: store), refreshGeneration == ticket, session.isForeground else { return }
                if from != nil && page.syncVersion != 1 {
                    throw PulseAPIClient.Failure(kind: .server, message: "Gateway needs the paged message-sync update")
                }
                let next: String?
                if from != nil && page.hasMore {
                    guard let value = page.nextSyncCursor, !value.isEmpty, seenCursors.insert(value).inserted else {
                        throw PulseAPIClient.Failure(kind: .validation, message: "Message sync returned a missing or repeated cursor")
                    }
                    next = value
                } else {
                    next = nil
                }
                let eligible = page.messages.filter { session.acceptsSyncMessage($0.id, startedAt: watermark) }
                let fresh = try store?.mergeMessages(eligible, snapshotRequest: snapshotRequest) ?? eligible
                if from != nil, let catchUpBoundary, arrivalScope == missedScopeRevision, historyTopic == activeTopicId {
                    missedMessages.receive(fresh, roomId: conversationId, viewerId: session.viewer?.id,
                        topicId: activeTopicId, after: catchUpBoundary)
                }
                messages = PulseTimelineMerge.merge(messages, incoming: fresh, topicId: activeTopicId)
                noteRiverChanged()
                if from == nil {
                    // A general refresh is not a topic history seed; a newer page or
                    // topic change owns its cursor even if this request started first.
                    if historyTopic == nil && activeTopicId == nil {
                        historyWindow.seed(cursor: PulseHistoryCursor.oldest(page.messages),
                            hasMore: page.hasMore, ifUnchanged: boundaryTicket)
                    }
                    break
                }
                guard let next else { break }
                cursor = next
            } while true
            phase = .loaded
            errorText = nil
            await session.markReadIfVisible(conversationId: conversationId)
            resolveInitialJump()
        } catch is CancellationError {
            // Navigation/background cancellation is not a failed room.
        } catch {
            guard session.ownsSignedRoomRead(client, generation: epoch, store: store), refreshGeneration == ticket, session.isForeground else { return }
            phase = .failed(RoomViewModel.describe(error))
            errorText = RoomViewModel.describe(error)
        }
    }

    /// The main river EXCLUDES thread replies (web parity) - they live in
    /// ThreadView and surface as "N replies" chips on the parent bubble.
    /// Wave 2 topics: activeTopicId == nil → General = the WHOLE room;
    /// otherwise only rows filed under that topic (spec §1 row 9).
    /// REM-B F-MS-19 - rows whose TTL already elapsed never render.
    private func riverRows(from rows: [WireChatMessage]) -> [WireChatMessage] {
        rows.filter { row in
            guard row.parentId == nil else { return false }
            guard PulseRemediationLogic.isAlive(row.expiresAt) else { return false }
            if let active = activeTopicId {
                return row.topicId == active
            }
            return true
        }
    }

    /// Live topic-view hygiene - drops rows that stopped matching the active
    /// filter (e.g. an envelope re-mapped a row's topic). No-op on General.
    private func refilterInPlace() {
        let current = Dictionary(messages.map { ($0.id, $0) }, uniquingKeysWith: { _, last in last })
        let nextPins = pins.map { current[$0.id] ?? $0 }.filter {
            $0.pinnedAt != nil && PulseRemediationLogic.isVisiblePreview($0)
        }
        if nextPins != pins { pins = nextPins }
        pruneRoomSearch()
        let expired = messages.filter { !PulseRemediationLogic.isAlive($0.expiresAt) }
        if !expired.isEmpty {
            let alive = messages.filter { PulseRemediationLogic.isAlive($0.expiresAt) }
            messages = alive
        }
        guard let active = activeTopicId else { return }
        let filtered = messages.filter { $0.topicId == active }
        if filtered.count != messages.count {
            messages = filtered
        }
    }

    private func seedReplyCounts(store: PulseStore) {
        if let snapshot = try? store.threadReplyCountSnapshot(conversationId: conversationId) {
            replyCounts = snapshot.counts
            nextReplyCountExpiry = snapshot.nextExpiry
        }
    }

    /// Wave 1 pagination - older history page (`before` cursor), 40 rows,
    /// merged id-dedupe ascending. The view triggers from the oldest row.
    func loadOlder(session: PulseSession) {
        guard session.ready, hasMore, !loadingOlder,
              let initial = historyCursor ?? PulseHistoryCursor.oldest(messages) else { return }
        historyWindow.invalidateSeed()
        let epoch = session.sessionGeneration, ticket = historyGeneration
        let client = session.api, store = session.store
        let topic = activeTopicId
        loadingOlder = true
        historyTask = Task { [weak self] in
            guard let self else { return }
            defer { if self.historyGeneration == ticket { self.loadingOlder = false } }
            var cursor = initial
            do {
                // Skip pages containing only hidden replies. A manual header
                // remains available if a long sparse range needs another batch.
                for _ in 0..<5 {
                    try Task.checkCancellation()
                    guard session.ownsSignedRoomRead(client, generation: epoch, store: store) else { return }
                    let watermark = session.messageRevision
                    let snapshotRequest = store?.beginMessageSnapshot()
                    let page = try await client.messages(conversationId: self.conversationId,
                        limit: 40, before: cursor.createdAt, query: nil, topicId: topic, beforeId: cursor.id)
                    try Task.checkCancellation()
                    guard session.ownsSignedRoomRead(client, generation: epoch, store: store), self.historyGeneration == ticket,
                          self.activeTopicId == topic else { return }
                    guard let next = PulseHistoryCursor.oldest(page.messages) else {
                        guard !page.hasMore else {
                            throw PulseAPIClient.Failure(kind: .validation, message: "Earlier messages did not confirm a continuation.")
                        }
                        self.historyWindow.record(cursor: self.historyCursor, hasMore: false)
                        return
                    }
                    guard next.precedes(cursor) else {
                        self.errorText = "History returned a repeated page. Try loading earlier messages again."
                        return
                    }
                    let eligible = page.messages.filter { session.acceptsSyncMessage($0.id, startedAt: watermark) }
                    let fresh = try store?.mergeMessages(eligible, snapshotRequest: snapshotRequest) ?? eligible
                    let previousIDs = Set(self.messages.map(\.id))
                    self.messages = PulseTimelineMerge.merge(self.messages, incoming: fresh, topicId: topic)
                    self.historyWindow.record(cursor: next, hasMore: page.hasMore)
                    cursor = next
                    if !page.hasMore || self.messages.contains(where: { !previousIDs.contains($0.id) }) { return }
                }
            } catch is CancellationError {
                // Cancellation is not a history error.
            } catch {
                guard self.historyGeneration == ticket, session.ownsSignedRoomRead(client, generation: epoch, store: store) else { return }
                self.errorText = "Couldn't load earlier messages. Your current history is kept."
            }
        }
    }

    // ── jump + flash (search hits, quote taps, pinned banner) ──

    func replyCount(for message: WireChatMessage) -> Int {
        // Negative is a local existence hint, not an authoritative number.
        signedReplyCounts[message.id] ?? ((replyCounts[message.id] ?? 0) > 0 ? -1 : 0)
    }

    func watchThreadCounts(session: PulseSession) async {
        let watch = UUID(), roots = threadCountRoots
        countWatch = watch; signedReplyCounts = [:]
        defer { if countWatch == watch { signedReplyCounts = [:] } }
        await PulseThreadCountPolling.run(room: conversationId, roots: roots, session: session,
            current: { self.countWatch == watch && session.ownsRoomReadVisit(conversationId: self.conversationId, entryID: self.readVisitID) },
            publish: { self.signedReplyCounts = $0 })
    }

    func openReviewedPin(_ reviewed: WireChatMessage, session: PulseSession) {
        guard session.isForeground, let pin = reviewed.pinnedAt, reviewed.conversationId == conversationId,
              PulseRemediationLogic.isVisiblePreview(reviewed),
              let scope = ReviewedRoomMediaScope(session: session, room: conversationId, visit: readVisitID,
                                                topic: activeTopicId, requireVisible: false),
              let store = scope.currentStore(session),
              let original = try? store.message(id: reviewed.id), original.pinnedAt == pin else {
            session.toasts.show("Review the current pin before opening it.")
            return
        }
        entryHasExactNavigationIntent = true
        cancelHistory()
        jumpThreadRoot = nil; jumpThreadReplyId = nil
        let client = session.api, ticket = historyGeneration
        historyTask = Task { [weak self] in
            guard let self else { return }
            @MainActor func current() -> Bool {
                !Task.isCancelled && session.isForeground && self.historyGeneration == ticket &&
                    self.activeTopicId == scope.topic && scope.currentStore(session, requireVisible: true) === store &&
                    (try? store.isDmRetired(scope.room)) == false
            }
            @MainActor func matches(_ row: WireChatMessage) -> Bool {
                row.id == reviewed.id && row.conversationId == scope.room && row.topicId == reviewed.topicId &&
                    row.parentId == reviewed.parentId && row.pinnedAt == pin && PulseRemediationLogic.isVisiblePreview(row)
            }
            do {
                let revision = session.messageRevision, snapshot = store.beginMessageSnapshot()
                let window = try await client.messageWindow(conversationId: scope.room, anchorId: reviewed.id)
                guard current() else { return }
                guard window.threadId == reviewed.parentId, let target = window.messages.first(where: { matches($0) }) else {
                    session.toasts.show("The pin changed. Refresh the pinned messages.")
                    return
                }
                if let parentId = window.threadId {
                    let thread = try await session.validatedThreadWindow(rootId: parentId, roomId: scope.room, anchorId: reviewed.id)
                    guard current() else { return }
                    guard let root = thread.parent, root.topicId == reviewed.topicId,
                          PulseRemediationLogic.threadRootAvailable(root, roomId: scope.room, rootId: parentId),
                          thread.messages.contains(where: { matches($0) }) else {
                        session.toasts.show("This pinned reply is no longer available.")
                        return
                    }
                    self.jumpThreadReplyId = reviewed.id
                    self.jumpThreadRoot = root
                    return
                }
                if session.acceptsSyncMessage(target.id, startedAt: revision) {
                    _ = try store.mergeMessages([target], snapshotRequest: snapshot)
                }
                guard current() else { return }
                guard let confirmed = try store.message(id: reviewed.id), matches(confirmed) else {
                    session.toasts.show("The pin changed. Refresh the pinned messages.")
                    return
                }
                // General already includes this row. From a different topic,
                // deliberately switch to the confirmed target's exact topic.
                let destination = scope.topic == nil ? nil : confirmed.topicId
                if destination != self.activeTopicId {
                    self.riverReloadTask?.cancel()
                    self.activeTopicId = destination
                    self.historyWindow.record(cursor: nil, hasMore: false)
                    self.captureTopicAnchor(destination)
                    self.resetMissedScope()
                    let cached = (try? store.messages(conversationId: scope.room)) ?? []
                    self.messages = PulseTimelineMerge.merge([], incoming: cached, topicId: destination)
                    self.riverReloadTask = Task { [weak self] in
                        guard let self else { return }
                        await self.reloadRiver(session: session)
                    }
                }
                self.messages = PulseTimelineMerge.merge(self.messages, incoming: [confirmed], topicId: destination)
                self.scrollAndFlash(confirmed.id)
            } catch {
                if current() { session.toasts.show("Couldn’t open this pin. Refresh and try again.") }
            }
        }
    }

    func jumpTo(_ messageId: String) {
        guard let session, !messageId.isEmpty else { return }
        entryHasExactNavigationIntent = true
        cancelHistory() // Even an in-window jump supersedes an older history request.
        jumpThreadRoot = nil
        let ticket = historyGeneration, epoch = session.sessionGeneration
        historyTask = Task {
            if activeTopicId != nil {
                riverReloadTask?.cancel()
                activeTopicId = nil
                resetMissedScope()
                historyWindow.record(cursor: nil, hasMore: false)
                await reloadRiver(session: session)
            }
            guard !Task.isCancelled, historyGeneration == ticket, session.sessionGeneration == epoch else { return }
            if let target = (try? session.store?.message(id: messageId)) ?? messages.first(where: { $0.id == messageId }) {
                await resolveJump(target, session: session)
            } else {
                await expandForJump(messageId, session: session)
            }
        }
    }

    private func resolveJump(_ target: WireChatMessage, session: PulseSession) async {
        guard target.conversationId == conversationId, target.deletedAt == nil,
              PulseRemediationLogic.isAlive(target.expiresAt) else {
            session.toasts.show("This message is no longer available")
            return
        }
        guard let rootId = target.parentId else {
            messages = PulseTimelineMerge.merge(messages, incoming: [target], topicId: nil)
            scrollAndFlash(target.id)
            return
        }
        let ticket = historyGeneration, epoch = session.sessionGeneration
        do {
            let window = try await session.validatedThreadWindow(rootId: rootId, roomId: conversationId, anchorId: target.id)
            guard let parent = window.parent else { throw CancellationError() }
            let page = WireThreadPage(parent: parent, replies: window.messages)
            guard !Task.isCancelled, ticket == historyGeneration, epoch == session.sessionGeneration else { return }
            let rows = [page.parent] + page.replies
            let fresh = try session.store?.currentMessageSnapshot(rows) ?? rows
            let root = fresh.first(where: { $0.id == rootId }) ?? (try? session.store?.message(id: rootId))
            guard let root, root.conversationId == conversationId, root.parentId == nil,
                  root.deletedAt == nil, PulseRemediationLogic.isAlive(root.expiresAt) else {
                session.toasts.show("This thread is no longer available")
                return
            }
            let currentReply = fresh.first(where: { $0.id == target.id }) ?? (try? session.store?.message(id: target.id))
            guard page.replies.contains(where: { $0.id == target.id }), let currentReply,
                  PulseThreadNavigation.target(in: [currentReply], roomId: conversationId, rootId: rootId, targetId: target.id) != nil else {
                session.toasts.show("This reply is no longer available")
                return
            }
            jumpThreadReplyId = target.id
            jumpThreadRoot = root
        } catch {
            guard !Task.isCancelled, ticket == historyGeneration, epoch == session.sessionGeneration else { return }
            if PulseThreadNavigation.mayUseOfflineCache(after: error), !session.threadAccessDenied(rootId: rootId),
               let saved = try? session.store?.cachedThreadTarget(roomId: conversationId, rootId: rootId, targetId: target.id) {
                jumpThreadReplyId = saved.reply.id
                jumpThreadRoot = saved.parent
                return
            }
            session.toasts.show("Couldn't open this message's thread. Try again.")
        }
    }

    private func resolveInitialJump() {
        guard let target = initialJumpMessageId else { return }
        initialJumpMessageId = nil
        jumpTo(target)
    }

    /// Exact server lookup: message age does not determine whether navigation succeeds.
    private func expandForJump(_ messageId: String, session: PulseSession) async {
        guard !Task.isCancelled, session.ready else { return }
        let epoch = session.sessionGeneration, ticket = historyGeneration
        let client = session.api, store = session.store
        let watermark = session.messageRevision
        let snapshotRequest = store?.beginMessageSnapshot()
        loadingOlder = true
        defer { if historyGeneration == ticket { loadingOlder = false } }
        do {
            let page = try await client.messageWindow(conversationId: conversationId, anchorId: messageId)
            try Task.checkCancellation()
            guard session.ownsSignedRoomRead(client, generation: epoch, store: store), historyGeneration == ticket else { return }
            let rows = (page.parent.map { [$0] } ?? []) + page.messages
            let eligible = rows.filter { session.acceptsSyncMessage($0.id, startedAt: watermark) }
            let fresh = try store?.mergeMessages(eligible, snapshotRequest: snapshotRequest) ?? eligible
            messages = PulseTimelineMerge.merge(messages, incoming: fresh, topicId: nil)
            // Do not mistake an isolated jump window for consumed intervening pages.
            if let target = fresh.first(where: { $0.id == messageId }) ?? (try? store?.message(id: messageId)) {
                await resolveJump(target, session: session)
            } else { session.toasts.show("This message is no longer available") }
        } catch {
            guard !Task.isCancelled, session.ownsSignedRoomRead(client, generation: epoch, store: store), historyGeneration == ticket else { return }
            session.toasts.show("Couldn't open that message. Try again.")
        }
    }

    private func scrollAndFlash(_ messageId: String) {
        jumpTargetId = messageId
        jumpRequestRevision &+= 1
        flashMessageId = messageId
        flashClearTask?.cancel()
        flashClearTask = Task { [weak self] in
            try? await Task.sleep(nanoseconds: 1_600_000_000)
            guard let self, !Task.isCancelled else { return }
            self.flashMessageId = nil
            self.jumpTargetId = nil
        }
    }

    // ── jump-pill arrivals (separate from server unread totals) ──

    func noteRiverChanged() {
        updateReadBoundary()
        guard let session, session.sessionGeneration == readSessionGeneration else { return }
        // An append can arrive before geometry updates. The old tail flag alone
        // must not clear an arrival whose new row has never entered the viewport.
        let latest = messages.last { !$0.id.hasPrefix("local_") && $0.deletedAt == nil && PulseRemediationLogic.isAlive($0.expiresAt) }
        let readingTail = isTailVisible && !readSurfaceObscured && session.isForeground &&
            session.activeRoomId == conversationId && latest.map { visibleReadIDs.contains($0.id) } == true
        missedMessages.reconcile(messages, roomId: conversationId, viewerId: session.viewer?.id,
            topicId: activeTopicId, readingTail: readingTail)
        let count = missedMessages.count
        if count > missedCount { PulseHaptics.tap() }
        if missedCount != count { missedCount = count }
        if showJumpPill != (count > 0) { showJumpPill = count > 0 }
    }

    private func resetMissedScope() {
        missedScopeRevision &+= 1
        missedMessages.reset()
        missedCount = 0
        showJumpPill = false
        noteRiverChanged() // seed already-visible IDs before a suspended topic reload
    }

    /// R30-c - the index the unread divider row sits BEFORE (web
    /// buildItems parity). Nil = anchor absent or nothing qualifies.
    func unreadDividerRow(viewerId: String?) -> Int? {
        let anchor = activeTopicId.flatMap { topicUnreadAnchors[$0] } ?? (activeTopicId == nil ? firstUnreadMessageId : nil)
        guard let anchor else { return nil }
        return messages.firstIndex { $0.id == anchor }
    }

    // ── R2-B R34-b - AI recap ──

    /// Web requestRecap parity: the ≥5-live-messages gate toasts locally,
    /// then POST /api/ai/recap fills the card; failures surface verbatim.
    func requestRecap(session: PulseSession) {
        if case .loading = recap { return }
        let liveCount = messages.filter { $0.deletedAt == nil }.count
        guard PulseRoomParityLogic.recapGatePassed(liveCount: liveCount) else {
            session.toasts.show("Recap needs at least 5 messages in this chat")
            return
        }
        recap = .loading
        Task { [weak self] in
            guard let self else { return }
            do {
                let result = try await session.api.aiRecap(conversationId: self.conversationId)
                self.recap = .ready(text: result.recap, basedOn: result.basedOn ?? 0)
                PulseHaptics.tap()
                self.scheduleRecapDismiss()
            } catch {
                self.recap = nil
                session.toasts.show(RoomViewModel.describe(error))
            }
        }
    }

    /// Auto-dismiss after 15 s so the card never outstays its welcome.
    private func scheduleRecapDismiss() {
        recapDismissTask?.cancel()
        recapDismissTask = Task { [weak self] in
            try? await Task.sleep(nanoseconds: 15_000_000_000)
            guard let self, !Task.isCancelled else { return }
            withAnimation { self.recap = nil }
        }
    }

    func dismissRecap() {
        recapDismissTask?.cancel()
        recapDismissTask = nil
        withAnimation { recap = nil }
    }

    func copyRecap() {
        if case .ready(let text, _)? = recap {
            PulseClipboard.copyText(text)
            PulseHaptics.tap()
            session?.toasts.show("Recap copied")
        }
    }

    /// The returned summary once the card holds a result (nil while loading).
    var recapText: String? {
        if case .ready(let text, _)? = recap { return text }
        return nil
    }

    // ── R2-B R38/R42 - screen security (veil) ──

    /// R38/R47 - view surfaces hand back a fresh detail after a successful
    /// PATCH (privacy sheet, DM-block toggle): the river re-veils without a
    /// refetch. Same adoption rules as loadPrivacyState.
    func applyFreshDetail(_ detail: WireConversationSummary) {
        guard detail.id == conversationId else { return }
        privacyReads.invalidateReads()
        adoptReadMembers(detail)
        roomScreenPrivacyExpiry = ProcessInfo.processInfo.systemUptime + 24
        roomScreenPrivacy = detail.screenPrivacy
        dmBlocked = !detail.isGroup && detail.dmBlockedNow
    }

    private func adoptReadMembers(_ detail: WireConversationSummary) {
        readReceiptMembers = detail.members
        readerMemberships = detail.members.reduce(into: [:]) { result, member in result[member.id] = member.readMembershipId }
        let previous = memberWatermarks
        memberWatermarks = detail.members.reduce(into: [String: Date]()) { stamps, member in
            guard member.id != session?.viewer?.id, let stamp = member.lastReadAt,
                  let at = PulseFormat.date(stamp), at.timeIntervalSince1970 > 0 else { return }
            // Room-info responses can predate a live Seen event. Preserve its
            // newer positive watermark, but do not retain hidden/absent readers:
            // the guards above deliberately remove revoked/missing timestamps.
            stamps[member.id] = max(previous[member.id] ?? .distantPast, at)
        }
        partnerLastReadAt = memberWatermarks.values.max()
    }

    private let privacyReads = PulseRoomOperations()
    struct PrivacyReadTicket {
        let snapshot: PulseRoomOperations.ReadTicket
    }
    func beginPrivacyRead() -> PrivacyReadTicket? {
        privacyReads.beginRead().map { PrivacyReadTicket(snapshot: $0) }
    }
    @discardableResult
    func applyPrivacyRead(_ ticket: PrivacyReadTicket, detail: WireConversationSummary) -> Bool {
        guard detail.id == conversationId, privacyReads.accepts(ticket.snapshot) else { return false }
        // Ordinary read traffic does not retire membership/privacy authority.
        // Positive live stamps merge monotonically; canonical hidden/removed
        // readers must still disappear even while other readers are active.
        adoptReadMembers(detail)
        roomScreenPrivacyExpiry = ProcessInfo.processInfo.systemUptime + 24
        roomScreenPrivacy = detail.screenPrivacy
        dmBlocked = !detail.isGroup && detail.dmBlockedNow
        return true
    }

    func applyKnownReadStamp(userId: String, at: Date) {
        guard memberWatermarks[userId] != nil, at.timeIntervalSince1970 > 0 else { return }
        memberWatermarks[userId] = max(memberWatermarks[userId] ?? .distantPast, at)
        partnerLastReadAt = max(partnerLastReadAt ?? .distantPast, at)
    }

    private let receiptMembersRefresh = PulseCoalescedRefresh()
    private func scheduleReceiptMembersRefresh(session: PulseSession) {
        guard session.isForeground, session.sessionGeneration == readSessionGeneration,
              session.ownsRoomReadVisit(conversationId: conversationId, entryID: readVisitID) else { return }
        receiptMembersRefresh.request { [weak self] in
            guard let self, session.isForeground, session.sessionGeneration == self.readSessionGeneration,
                  session.ownsRoomReadVisit(conversationId: self.conversationId, entryID: self.readVisitID) else { return }
            // nil means either never-read or privacy-hidden. Only canonical
            // membership metadata can distinguish them; a relay date cannot.
            await self.loadPrivacyState(session: session)
        }
    }

    /// One quiet detail GET on room open (web detail-query parity): refresh
    /// the room-wide flag + adopt the server's per-viewer flag into the
    /// prefs map. Local state stays authoritative until this lands.
    func loadPrivacyState(session: PulseSession) async {
        let viewerId = session.viewer?.id ?? ""
        let epoch = session.sessionGeneration
        guard !viewerId.isEmpty, epoch == readSessionGeneration, let ticket = beginPrivacyRead() else { return }
        let privacyRead = session.prefs?.screenPrivacyRead(conversationId: conversationId)
        let client = session.api, store = session.store
        do {
            let detail = try await client.conversationDetail(id: conversationId, userId: viewerId)
            guard !Task.isCancelled, session.ownsSignedRoomRead(client, generation: epoch, store: store),
                  applyPrivacyRead(ticket, detail: detail) else { return }
            if let mine = detail.myScreenPrivacy, let privacyRead {
                session.prefs?.adoptServerScreenPrivacy(privacyRead, on: mine)
            }
        } catch let failure as PulseAPIClient.Failure {
            guard !Task.isCancelled, session.ownsSignedRoomRead(client, generation: epoch, store: store),
                  [403, 404, 410].contains(failure.status ?? 0) else { return }
            if privacyReads.accepts(ticket.snapshot) {
                roomScreenPrivacyExpiry = 0
                roomScreenPrivacy = nil
            }
            _ = applyReadMembersRefusal(ticket)
        } catch { /* Offline is not evidence that cached readers were revoked. */ }
    }

    @discardableResult
    func applyReadMembersRefusal(_ ticket: PrivacyReadTicket) -> Bool {
        guard privacyReads.accepts(ticket.snapshot) else { return false }
        readReceiptMembers = []
        readerMemberships = [:]
        memberWatermarks = [:]
        partnerLastReadAt = nil
        return true
    }

    // ── signed room search: a result page is not a timeline mutation ──
    private var searchTask: Task<Void, Never>?
    private var activeSearchQuery = Data()
    private var roomSearchScope: ReviewedRoomMediaScope?
    private var searchTicket = UUID()
    private var consumedSearchCursors = Set<String>()
    private var searchResultRevisions: [String: UInt64] = [:]

    func cancelRoomSearch() {
        searchTask?.cancel(); searchTask = nil; searchTicket = UUID()
        activeSearchQuery = Data(); roomSearchScope = nil
        searchResults = []; consumedSearchCursors = []; searchResultRevisions = [:]
        roomSearchNext = nil; roomSearchError = nil; searching = false; roomSearchConfirmed = false
    }

    private func pruneRoomSearch() {
        guard !searchResults.isEmpty, let session else { return }
        guard let scope = roomSearchScope, scope.currentStore(session, requireVisible: true) != nil,
              scope.topic == activeTopicId else { cancelRoomSearch(); return }
        let visible = searchResults.filter { hit in
            guard let revision = searchResultRevisions[hit.id] else { return false }
            return session.acceptsPrivateSearchHit(hit, startedAt: revision)
        }
        if visible != searchResults { searchResults = visible }
    }

    func searchInRoom(_ query: String, session: PulseSession) {
        cancelRoomSearch()
        let trimmed = query.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !trimmed.isEmpty else { return }
        guard trimmed.utf16.count <= 64 else { roomSearchError = "Use 64 characters or fewer."; return }
        guard let scope = ReviewedRoomMediaScope(session: session, room: conversationId, visit: readVisitID, topic: activeTopicId) else {
            roomSearchError = "Reopen search from this chat."
            return
        }
        activeSearchQuery = Data(trimmed.utf8); roomSearchScope = scope
        requestRoomSearch(trimmed, scope: scope, cursor: nil, session: session)
    }

    func retryRoomSearch(_ query: String, session: PulseSession) {
        if roomSearchNext != nil { loadMoreRoomSearch(session: session) }
        else { searchInRoom(query, session: session) }
    }

    func loadMoreRoomSearch(session: PulseSession) {
        guard !searching, let cursor = roomSearchNext, let scope = roomSearchScope,
              let query = String(data: activeSearchQuery, encoding: .utf8) else { return }
        requestRoomSearch(query, scope: scope, cursor: cursor, session: session)
    }

    private func requestRoomSearch(_ query: String, scope: ReviewedRoomMediaScope, cursor: String?, session: PulseSession) {
        guard let store = scope.currentStore(session, requireVisible: true), scope.topic == activeTopicId else { return }
        let ticket = UUID(), client = session.api
        searchTicket = ticket; searching = true; roomSearchError = nil
        searchTask = Task { [weak self] in
            guard let self else { return }
            defer { if self.searchTicket == ticket { self.searching = false; self.searchTask = nil } }
            @MainActor func current() -> Bool {
                !Task.isCancelled && self.searchTicket == ticket && self.activeSearchQuery == Data(query.utf8) &&
                    self.activeTopicId == scope.topic && scope.currentStore(session, requireVisible: true) === store
            }
            do {
                if cursor == nil { try await Task.sleep(nanoseconds: 260_000_000) }
                guard current() else { return }
                let watermark = session.messageRevision
                let page = try await client.searchMessages(query, cursor: cursor, room: scope.room, topic: scope.topic)
                guard current() else { return }
                let hits = page.messages ?? []
                let prior = Set(self.searchResultRevisions.keys)
                let last = self.searchResults.last.flatMap { hit in hit.createdAt.map { PulseHistoryCursor(createdAt: $0, id: hit.id) } }
                let first = hits.first.flatMap { hit in hit.createdAt.map { PulseHistoryCursor(createdAt: $0, id: hit.id) } }
                guard !hits.contains(where: { prior.contains($0.id) }),
                      page.nextCursor.map({ !self.consumedSearchCursors.contains($0) }) ?? true,
                      last == nil || first == nil || first!.precedes(last!) else {
                    self.roomSearchError = "Search returned a repeated page."
                    return
                }
                if let cursor { self.consumedSearchCursors.insert(cursor) }
                for hit in hits { self.searchResultRevisions[hit.id] = watermark }
                self.searchResults.append(contentsOf: hits.filter {
                    session.acceptsPrivateSearchHit($0, startedAt: watermark)
                })
                self.roomSearchNext = page.nextCursor
                self.roomSearchConfirmed = true
            } catch {
                if current() { self.roomSearchError = "Couldn’t confirm this search." }
            }
        }
    }

    @discardableResult
    func openRoomSearchHit(_ hit: WireSearchMessage, session: PulseSession) -> Bool {
        guard let scope = roomSearchScope, let store = scope.currentStore(session, requireVisible: true),
              scope.topic == activeTopicId, searchResults.contains(hit), hit.conversationId == scope.room,
              (try? store.isDmRetired(scope.room)) == false,
              hit.isVisibleSearchHit(), let revision = searchResultRevisions[hit.id],
              session.acceptsPrivateSearchHit(hit, startedAt: revision) else { return false }
        cancelRoomSearch(); cancelHistory()
        jumpThreadRoot = nil; jumpThreadReplyId = nil
        let ticket = historyGeneration, client = session.api
        historyTask = Task { [weak self] in
            guard let self else { return }
            @MainActor func current() -> Bool {
                !Task.isCancelled && self.historyGeneration == ticket && self.activeTopicId == scope.topic &&
                    scope.currentStore(session, requireVisible: true) === store
            }
            @MainActor func matches(_ target: WireChatMessage) -> Bool {
                target.id == hit.id && target.conversationId == scope.room && target.topicId == hit.topicId &&
                    target.parentId == hit.parentId && PulseRemediationLogic.isVisiblePreview(target) &&
                    target.interactionPreview == nil
            }
            do {
                let watermark = session.messageRevision, snapshot = store.beginMessageSnapshot()
                let page = try await client.messageWindow(conversationId: scope.room, anchorId: hit.id)
                guard current() else { return }
                guard page.threadId == hit.parentId, let raw = page.messages.first(where: { matches($0) }) else {
                    session.toasts.show("This message is no longer available.")
                    return
                }
                if let parent = page.threadId {
                    let thread = try await session.validatedThreadWindow(rootId: parent, roomId: scope.room, anchorId: hit.id)
                    guard current() else { return }
                    guard let root = thread.parent, root.topicId == hit.topicId,
                          thread.messages.contains(where: { matches($0) }),
                          PulseRemediationLogic.threadRootAvailable(root, roomId: scope.room, rootId: parent) else {
                        session.toasts.show("This reply is no longer available.")
                        return
                    }
                    self.jumpThreadReplyId = hit.id; self.jumpThreadRoot = root
                } else {
                    if session.acceptsSyncMessage(raw.id, startedAt: watermark) {
                        _ = try store.mergeMessages([raw], snapshotRequest: snapshot)
                    }
                    guard current() else { return }
                    guard let live = try store.message(id: hit.id), matches(live) else {
                        session.toasts.show("This message is no longer available.")
                        return
                    }
                    self.messages = PulseTimelineMerge.merge(self.messages, incoming: [live], topicId: scope.topic)
                    self.scrollAndFlash(live.id)
                }
            } catch {
                if current() { session.toasts.show("Couldn’t open this search result.") }
            }
        }
        return true
    }

    func retry(session: PulseSession) async {
        errorText = nil
        await refresh(session: session)
    }

    func upsert(_ message: WireChatMessage, countsAsArrival: Bool = false) {
        let cached = try? session?.store?.message(id: message.id, now: .distantPast)
        let canonical = PulseMessageMerge.merge(cached, incoming: message)
        if countsAsArrival, let session, session.sessionGeneration == readSessionGeneration {
            missedMessages.receive([canonical], roomId: conversationId, viewerId: session.viewer?.id, topicId: activeTopicId)
        }
        let river = PulseTimelineMerge.merge(messages, incoming: [canonical], topicId: activeTopicId)
        func project(_ rows: [WireChatMessage]) -> [WireChatMessage] {
            let local = PulseQuotePrivacy.project(rows, known: [canonical])
            return (try? session?.store?.projectCachedQuotes(local)) ?? local
        }
        messages = project(river)
        pins = project(pins)
        pruneRoomSearch()
    }

    func draftChanged(session: PulseSession) {
        guard editingTarget == nil else { return }
        // Wave 0 - 600ms debounced draft persistence (web pulse-drafts parity).
        scheduleDraftSave(session: session)

        guard session.sessionGeneration == readSessionGeneration , !maskTransmissionHeld else { return }
        let text = draft.trimmingCharacters(in: .whitespacesAndNewlines)
        typingStopTask?.cancel()
        if text.isEmpty {
            typingStopTask = nil
            if lastTypingSentAt != nil {
                session.emitTyping(conversationId: conversationId, recipients: [], isTyping: false)
            }
            lastTypingSentAt = nil
            return
        }
        let now = ProcessInfo.processInfo.systemUptime
        if lastTypingSentAt.map({ now - $0 >= 1.5 }) ?? true {
            session.emitTyping(conversationId: conversationId, recipients: [], isTyping: true)
            lastTypingSentAt = now
        }
        let epoch = session.sessionGeneration
        typingStopTask = Task { [weak self, weak session] in
            try? await Task.sleep(nanoseconds: 1_200_000_000)
            guard let self, let session, !Task.isCancelled, session.sessionGeneration == epoch else { return }
            self.typingStopTask = nil
            self.lastTypingSentAt = nil
            session.emitTyping(conversationId: self.conversationId, recipients: [], isTyping: false)
        }
    }

    private func journalDraft(_ text: String) {
        guard let draftJournal else { return }
        let revision = DispatchTime.now().uptimeNanoseconds
        // This finite write intentionally survives view disposal. The actor owns
        // the original store and never dereferences a replacement session.
        let write = draftJournal.submit(text, revision: revision)
        Task { [weak self] in
            do { try await write.value }
            catch { self?.errorText = "Draft save needs attention. " + error.localizedDescription }
        }
    }

    private func scheduleDraftSave(session: PulseSession) {
        draftSaveTask?.cancel()
        let epoch = session.sessionGeneration
        draftSaveTask = Task {
            do { try await Task.sleep(nanoseconds: 600_000_000) } catch { return }
            guard !Task.isCancelled, session.sessionGeneration == epoch else { return }
            session.requestComposerSync()
        }
    }

    private func maskContextCurrent(_ session: PulseSession, owner: String) -> Bool {
        acceptsAttachmentSession(session, conversationId: conversationId) && session.viewer?.id == owner &&
            session.activeRoomId == conversationId
    }

    func refreshOwnedMasks(session: PulseSession, background: Bool = false) async {
        guard isGroupRoom, conversationId.hasPrefix("g_"), session.isForeground, !maskBusy, (!background || !maskArchiveBusy),
              let owner = session.viewer?.id, let store = session.store,
              maskContextCurrent(session, owner: owner) else { return }
        let ticket = UUID()
        maskReadTicket = ticket
        let api = session.api
        let epoch = session.sessionGeneration
        let snapshot = store.beginOwnMaskSnapshot()
        if !maskControlReady { maskAvailabilityCheck = .checking }
        defer {
            if !Task.isCancelled, maskReadTicket == ticket, maskAvailabilityCheck == .checking,
               maskContextCurrent(session, owner: owner), session.ownsSignedRoomRead(api, generation: epoch, store: store) {
                maskAvailabilityCheck = .unconfirmed
            }
        }
        do {
            pendingMaskStart = try store.pendingMaskStart(owner: owner, room: conversationId)
            let lastKnownActive = try store.hasKnownOwnMaskHold(owner: owner, room: conversationId)
            if pendingMaskStart != nil || (lastKnownActive && activeOwnedMask == nil) { maskUnconfirmed = true }
            let pending = pendingMaskStart
            let result = try await api.nativeMaskSessions(conversationId: conversationId, pendingStart: pending?.id)
            guard !Task.isCancelled, maskReadTicket == ticket,
                  session.ownsSignedRoomRead(api, generation: epoch, store: store),
                  maskContextCurrent(session, owner: owner), !maskBusy else { return }
            // A second room presentation may have started a Mask since this read.
            // A disabled legacy response is not proof of retirement.
            guard try store.pendingMaskStart(owner: owner, room: conversationId) == pending else {
                maskUnconfirmed = true
                return
            }
            let retired = result.authoritativeActiveSnapshot && !result.transportAvailable &&
                result.retiredStartClientId == pending?.id ? pending : nil
            if result.authoritativeActiveSnapshot {
                try store.applyOwnMaskSnapshot(result, owner: owner, room: conversationId, request: snapshot, completing: retired)
            } else {
                // A legacy disabled response may provide an explicit active
                // row, but an empty result cannot clear a prior known hold.
                if result.sessions.contains(where: { $0.endedAt == nil && $0.revealedAt == nil }) {
                    try store.applyOwnMaskSnapshot(result, owner: owner, room: conversationId, request: snapshot)
                }
            }
            if retired != nil { pendingMaskStart = nil }
            if !background || ownedMasks != result.sessions || maskRecentBefore != result.nextBefore {
                showRecentMasks()
            }
            ownedMasks = result.sessions
            if activeOwnedMask != nil && maskActionNotice?.namedSending == true {
                maskNoticeExpiry?.cancel(); maskActionNotice = nil
            }
            maskRecentBefore = result.nextBefore
            maskTransportAvailable = result.transportAvailable
            maskAudienceEligible = result.audienceEligible
            if !maskTransportAvailable { clearMaskAttributions() }
            maskControlReady = result.transportAvailable || !result.sessions.isEmpty || pendingMaskStart != nil
            // A read can race an uncertain start. Only its idempotent ACK
            // followed by a fresh read may settle the queued start intent.
            let unresolvedCachedHold = !result.authoritativeActiveSnapshot && activeOwnedMask == nil &&
                (try? store.hasKnownOwnMaskHold(owner: owner, room: conversationId)) != false
            maskUnconfirmed = pendingMaskStart != nil || unresolvedCachedHold
            maskAvailabilityCheck = .verified
        } catch {
            // A failed read cannot turn a known active Mask into a named draft.
            guard !Task.isCancelled, maskReadTicket == ticket, maskContextCurrent(session, owner: owner),
                  session.ownsSignedRoomRead(api, generation: epoch, store: store) else { return }
            maskAudienceEligible = false
            maskAvailabilityCheck = .unconfirmed
            if maskControlReady || pendingMaskStart != nil ||
                (try? store.hasKnownOwnMaskHold(owner: owner, room: conversationId)) != false { maskUnconfirmed = true }
        }
    }

    func refreshMaskRevealProofs(session: PulseSession) async {
        guard maskTransportAvailable, maskRoomAccess, !maskProofBusy, session.isForeground, let scope = maskProofScope,
              let owner = session.viewer?.id, let store = session.store,
              maskContextCurrent(session, owner: owner) else { return }
        let epoch = session.sessionGeneration
        let api = session.api
        let accessRevision = maskRoomAccessRevision
        indexMaskSourceRows()
        var candidates: [WireMaskRevealReference] = []
        var seen = Set<String>()
        let live = messages.reversed().filter {
            $0.conversationId == conversationId && $0.deletedAt == nil && $0.viewOnce != true &&
                PulseRemediationLogic.isAlive($0.expiresAt)
        }
        var priority = visibleReadIDs
        for row in live {
            if let mask = row.mask, row.permitsMaskName(for: mask.id), seen.insert(row.id).inserted {
                candidates.append(WireMaskRevealReference(messageId: row.id, sessionId: mask.id))
            }
        }
        for row in live {
            if let quote = row.replyTo, let maskId = quote.maskSessionId, quote.deleted != true,
               quote.viewOnce != true, quote.quoteVersion == 1, !quote.id.hasPrefix("local_"),
               PulseRemediationLogic.isAlive(quote.expiresAt), permitsLoadedMaskSource(id: quote.id, mask: maskId) {
                if visibleReadIDs.contains(row.id) { priority.insert(quote.id) }
                if seen.insert(quote.id).inserted {
                    candidates.append(WireMaskRevealReference(messageId: quote.id, sessionId: maskId))
                }
            }
        }
        guard !candidates.isEmpty else { clearMaskAttributions(); return }
        let visible = Array(candidates.filter { priority.contains($0.messageId) }.prefix(64))
        let visibleRefs = Set(visible)
        let remaining = candidates.filter { !visibleRefs.contains($0) }
        let start = remaining.isEmpty ? 0 : maskProofOffset % remaining.count
        let count = min(64 - visible.count, remaining.count)
        let batch = visible + (0..<count).map { remaining[(start + $0) % remaining.count] }
        let clock = ContinuousClock()
        let deadline = clock.now.advanced(by: .seconds(24))
        maskProofBusy = true
        defer { maskProofBusy = false }
        do {
            let result = try await api.nativeMaskRevealProofs(conversationId: conversationId, references: batch)
            try Task.checkCancellation()
            guard session.sessionGeneration == epoch, session.store === store, session.isForeground,
                  session.api.baseURL == api.baseURL, maskProofScope == scope, maskRoomAccess,
                  maskRoomAccessRevision == accessRevision, maskContextCurrent(session, owner: owner) else { return }
            guard maskTransportAvailable, deadline > clock.now,
                  try store.permitsMaskAttribution(room: conversationId, viewer: owner) else {
                clearMaskAttributions()
                return
            }
            let available = Set(candidates.filter { permitsLoadedMaskSource(id: $0.messageId, mask: $0.sessionId) })
            let expected = Set(batch)
            var names = maskAttributions.filter { available.contains($0.key) && $0.value.deadline > clock.now }
            for reference in batch { names.removeValue(forKey: reference) }
            for proof in result {
                let reference = WireMaskRevealReference(messageId: proof.messageId, sessionId: proof.sessionId)
                if expected.contains(reference), available.contains(reference) {
                    names[reference] = MaskAttribution(name: proof.authorName, deadline: deadline)
                }
            }
            maskAttributions = names
            scheduleMaskAttributionExpiry(scope)
            maskProofOffset = remaining.isEmpty ? 0 : (start + count) % remaining.count
        } catch {
            guard !Task.isCancelled, maskProofScope == scope, session.sessionGeneration == epoch,
                  session.store === store, session.api.baseURL == api.baseURL,
                  maskContextCurrent(session, owner: owner) else { return }
            clearMaskAttributions()
        }
    }

    func changeOwnedMask(session: PulseSession, starting avatar: String? = nil,
                         ending mask: WireNativeMaskSession? = nil, reveal: Bool = false) {
        guard maskControlReady, !maskBusy, session.isForeground, let owner = session.viewer?.id, let store = session.store,
              maskContextCurrent(session, owner: owner) else { return }
        if let avatar {
            guard armedInteraction == nil && !treatmentNeedsReview else {
                errorText = "Send or remove the prepared effect before wearing a group mask."
                return
            }
            guard maskTransportAvailable, mask == nil,
                  (pendingMaskStart != nil || (maskAudienceEligible && activeOwnedMask == nil && !maskUnconfirmed)),
                  ["hare", "heron", "moth", "fox"].contains(avatar) else { return }
            if let pendingMaskStart, pendingMaskStart.avatar != avatar {
                errorText = "Refresh masks before changing an unconfirmed selection."
                return
            }
            let attempt = pendingMaskStart ?? PulsePendingMaskStart(avatar: avatar, id: UUID().uuidString)
            do {
                try store.stagePendingMaskStart(attempt, owner: owner, room: conversationId)
                pendingMaskStart = attempt
            } catch {
                maskUnconfirmed = true
                errorText = "Could not confirm the saved mask change. Refresh before sending."
                return
            }
        } else {
            guard !reveal || (maskTransportAvailable && !maskUnconfirmed), let mask, mask.revealedAt == nil,
                  reveal || mask.endedAt == nil,
                  ownedMasks.contains(mask) || maskArchive?.sessions.contains(mask) == true,
                  pendingMaskStart == nil else { return }
        }
        let api = session.api, epoch = session.sessionGeneration
        let attempt = pendingMaskStart
        let activeBefore = activeOwnedMask?.id
        let foregroundEpoch = maskForegroundEpoch
        maskSealExpiry?.cancel()
        maskSealCue = nil
        maskNoticeExpiry?.cancel()
        maskActionNotice = nil
        maskReadTicket = UUID()
        maskBusy = true
        typingStopTask?.cancel(); typingStopTask = nil; lastTypingSentAt = nil
        session.emitTyping(conversationId: conversationId, recipients: [], isTyping: false)
        Task { [weak self, weak session] in
            guard let self, let session else { return }
            @MainActor func ownsReview() -> Bool {
                !Task.isCancelled && session.isForeground && self.maskForegroundEpoch == foregroundEpoch &&
                    session.ownsSignedRoomRead(api, generation: epoch, store: store) &&
                    self.maskContextCurrent(session, owner: owner)
            }
            defer {
                self.maskBusy = false
                if self.maskForegroundEpoch != foregroundEpoch && session.isForeground &&
                    session.sessionGeneration == epoch && self.maskContextCurrent(session, owner: owner) {
                    Task { await self.refreshOwnedMasks(session: session) }
                }
            }
            guard ownsReview() else { return }
            do {
                let receipt: WireNativeMaskSession
                if let attempt {
                    receipt = try await api.startNativeMask(conversationId: self.conversationId, avatar: attempt.avatar, clientId: attempt.id)
                } else if let mask {
                    receipt = try await api.endNativeMask(conversationId: self.conversationId, id: mask.id, reveal: reveal)
                } else { return }
                guard ownsReview() else { return }
                // Fetch full authoritative list; a replay may carry an ended
                // mask, or another device may already have changed selection.
                let snapshot = store.beginOwnMaskSnapshot()
                let list = try await api.nativeMaskSessions(conversationId: self.conversationId)
                guard ownsReview() else { return }
                // Commit the signed current hold and completed start together,
                // before exposing either a masked or named composer state.
                try store.applyOwnMaskSnapshot(list, owner: owner, room: self.conversationId, request: snapshot, completing: attempt)
                self.ownedMasks = list.sessions
                self.maskTransportAvailable = list.transportAvailable
                self.maskAudienceEligible = list.audienceEligible
                if !self.maskTransportAvailable { self.clearMaskAttributions() }
                self.maskControlReady = list.transportAvailable || !list.sessions.isEmpty
                self.maskRecentBefore = list.nextBefore
                self.showRecentMasks()
                self.maskUnconfirmed = false
                self.pendingMaskStart = nil
                self.anonOn = false
                if self.savedTreatment == nil && !self.treatmentNeedsReview { self.armedInteraction = nil }
                let activeAfter = self.activeOwnedMask?.id
                let sealed = attempt != nil && receipt.endedAt == nil && receipt.revealedAt == nil &&
                    list.transportAvailable && list.audienceEligible && activeAfter == receipt.id && activeBefore != activeAfter
                let retired = !reveal && mask != nil && activeBefore == receipt.id && activeAfter == nil &&
                    receipt.endedAt != nil && receipt.revealedAt == nil
                if sealed || retired { self.publishMaskSeal(sealed: sealed) }
                if sealed { self.publishMaskNotice("Mask on. Use plain group text.") }
                if retired { self.publishMaskNotice("Mask ended without revealing. New messages use your name.", namedSending: true) }
                else if !reveal, mask != nil { self.publishMaskNotice("That mask ended without revealing.") }
                if reveal {
                    self.publishMaskNotice(activeAfter == nil ? "Reveal confirmed." : "Reveal confirmed for that mask.")
                    await self.refreshMaskRevealProofs(session: session)
                }
            } catch {
                guard ownsReview() else { return }
                self.maskUnconfirmed = true
                if let attempt, let failure = error as? PulseAPIClient.Failure,
                   (failure.code == "mask_audience" && (failure.status == 403 || failure.status == 409)) ||
                    (failure.code == "mask_start_conflict" && failure.status == 409) {
                    do {
                        // A refused start is not a snapshot of the current identity.
                        // A different device might already have an active Mask.
                        let snapshot = store.beginOwnMaskSnapshot()
                        let page = try await api.nativeMaskSessions(conversationId: self.conversationId)
                        guard ownsReview(), page.authoritativeActiveSnapshot else { throw CocoaError(.userCancelled) }
                        try store.applyOwnMaskSnapshot(page, owner: owner, room: self.conversationId,
                                                       request: snapshot, completing: attempt)
                        self.pendingMaskStart = nil
                        self.ownedMasks = page.sessions
                        self.maskTransportAvailable = page.transportAvailable
                        self.maskAudienceEligible = page.audienceEligible
                        self.maskRecentBefore = page.nextBefore
                        self.maskControlReady = page.transportAvailable || !page.sessions.isEmpty
                        self.showRecentMasks()
                        if !page.transportAvailable { self.clearMaskAttributions() }
                        self.maskUnconfirmed = false
                    } catch {
                        guard ownsReview() else { return }
                        self.errorText = "Mask status is still unconfirmed. Your draft is kept. Refresh before sending."
                        return
                    }
                    self.errorText = failure.message ?? "Mask selection refused. Refresh before choosing a mask."
                } else {
                    self.errorText = "Mask change unconfirmed. Refresh masks or retry the same choice. Your draft is kept."
                }
            }
        }
    }

    func send(session: PulseSession, maskPermitted: Bool) {
        guard canSendReviewedDraft, let draftJournal, draftJournal.isCurrentOwner,
              let scope = treatmentStore(session, active: true), draftJournalStore == ObjectIdentifier(scope.store) else {
            if draftJournal?.isCurrentOwner != true { checkInteractionDraft(session: session) }
            errorText = "Review the saved draft treatment before sending. Nothing was queued."
            return
        }
        if PulseRemediationLogic.isEffectCommand(draft) {
            errorText = "Finish the current action or remove its effect before preparing a command. Nothing was sent."
            return
        }
        if maskTransmissionHeld {
            guard maskTransportAvailable, maskAudienceEligible, maskPermitted else {
                errorText = "Masked sending is unavailable in this group. Your draft is kept."
                return
            }
            guard armedInteraction == nil, !maskBusy, !maskUnconfirmed, let active = activeOwnedMask,
                  let viewer = session.viewer, maskContextCurrent(session, owner: viewer.id), let store = session.store,
                  replyTarget == nil, activeTopicId == nil, staged == nil, editingTarget == nil, !isRecording else {
                errorText = "Confirm your mask and use plain group text without a quote or topic. Your draft is kept."
                return
            }
            do {
                let message = try PulseTextDelivery.enqueueMasked(store: store, viewer: viewer, conversationId: conversationId,
                    content: draft, mask: active, draftJournal: draftJournal)
                upsert(message)
                errorText = nil
                draft = ""
                scheduleDraftSave(session: session)
                session.outbox?.reloadPending()
                session.flushOutbox()
            } catch { errorText = "Masked message was not queued. Your draft is kept." }
            return
        }
        guard staged == nil, editingTarget == nil else { return }
        if let armedInteraction {
            let text = draft.trimmingCharacters(in: .whitespacesAndNewlines)
            guard !text.isEmpty else { errorText = "Enter the message first."; return }
            sendWithEffect(effect: armedInteraction.rawValue, content: text, session: session)
            return
        }
        guard let viewer = session.viewer, let store = session.store, session.ready else {
            errorText = "The account store is not ready. Your draft is kept."
            return
        }
        do {
            let message = try PulseTextDelivery.enqueue(store: store, viewer: viewer, conversationId: conversationId,
                content: draft, replyTo: replyTarget, topicId: activeTopicId, anon: isGroupRoom && anonOn, draftJournal: draftJournal)
            upsert(message)
            errorText = nil
            // Durable intent owns the quote/mask; a late ACK must not mutate
            // a newer draft or an independently rearmed mask.
            draft = ""
            replyTarget = nil
            if isGroupRoom { anonOn = false }
            typingStopTask?.cancel(); typingStopTask = nil; lastTypingSentAt = nil
            scheduleDraftSave(session: session)
            session.emitTyping(conversationId: conversationId, recipients: [], isTyping: false)
            session.outbox?.reloadPending()
            session.flushOutbox()
        } catch {
            checkInteractionDraft(session: session)
            errorText = "Message was not queued. Your draft is kept. " + Self.describe(error)
        }
    }

    // ── REM-B F-MS-22 - slash commands ─────────────────────

    /// Interprets a leading '/' command from the draft. Returns TRUE when the
    /// draft was consumed (sheet opened / error shown / effect sent) - FALSE
    /// when the plain send path should proceed (text transform applied).
    func interpretSlashDraft(session: PulseSession) -> Bool {
        guard canSendReviewedDraft, !maskTransmissionHeld, armedInteraction == nil else { return false }
        let text = draft.trimmingCharacters(in: .whitespacesAndNewlines)
        guard text.hasPrefix("/") else { return false }
        switch PulseRemediationLogic.applySlash(text, privateChat: !isGroupRoom && !isNotebookRoom && !dmBlocked) {
        case .send(let content):
            if content != text { draft = content }
            return false
        case .error(let message):
            errorText = message
            return true
        case .help:
            session.toasts.show("Try /me /shrug /roll /poll /schedule /sticker /effects confetti - type '/' for the full list")
            return true
        case .sheet(let name):
            pendingSlashSheet = name
            draft = ""
            return true
        case .topic(let name):
            createTopic(name: name, emoji: PulseTopicIconId.chat.rawValue, session: session)
            draft = ""
            return true
        case .remind:
            session.toasts.show("Reminders ride \"Remind me…\" on any message")
            return true
        case .recap:
            // R34-b - /recap rides the same requestRecap as the header entry.
            draft = ""
            requestRecap(session: session)
            return true
        case .effect(let name, let content):
            if let interactive = ArmedInteraction(rawValue: name) {
                armInteraction(interactive)
                if armedInteraction == interactive && !treatmentNeedsReview {
                    draft = content
                    scheduleDraftSave(session: session)
                }
                return true // One explicit Send after review, not now.
            }
            // R3-A item 8 - the web send path can never fire an effect with
            // an empty body (its send button is disabled on empty input), so
            // the machine mirrors that honestly instead of POSTing "".
            guard !content.isEmpty else {
                session.toasts.show("Type the message first - the effect rides your send")
                return true
            }
            sendWithEffect(effect: name, content: content, session: session)
            return true
        }
    }

    /// R3-A item 8 - attach-menu Effects entry: the CURRENT draft rides the
    /// EXISTING sendWithEffect engine (optimistic temp → payload {effect} →
    /// particle burst). An empty draft surfaces the honest toast instead of
    /// a silent no-op; reply/edit/staged state blocks like the plain send.
    func sendEffect(effect: String, session: PulseSession) {
        guard canSendReviewedDraft, armedInteraction == nil else {
            errorText = "Send the prepared message or remove its effect first. The draft is unchanged."
            return
        }
        let body = draft.trimmingCharacters(in: .whitespacesAndNewlines)
        if effect == "whisperline" {
            guard !isGroupRoom, !isNotebookRoom, !dmBlocked else { return }
        }
        guard effect != PulseEmojiBurstStyle.wire else { return }
        guard !body.isEmpty else {
            session.toasts.show("Type the message first - the effect rides your send")
            return
        }
        guard editingTarget == nil, staged == nil else { return }
        sendWithEffect(effect: effect, content: body, session: session)
    }

    func sendPaletteItem(_ body: String, effect: String, session: PulseSession) {
        guard effect == "emoji_pop" || effect == PulseEmojiBurstStyle.wire else { return }
        guard !maskTransmissionHeld else { errorText = "End the mask before sending anything other than plain group text."; return }
        guard session.ready, !dmBlocked, !(isGroupRoom && anonOn),
              editingTarget == nil, staged == nil,
              let viewer = session.viewer, let store = session.store else {
            session.toasts.show("Reaction unavailable in this chat state. Your draft is unchanged.")
            return
        }
        do {
            let message = try PulseTextDelivery.enqueue(store: store, viewer: viewer, conversationId: conversationId,
                content: body, effect: effect, topicId: activeTopicId)
            upsert(message)
            session.outbox?.reloadPending()
            session.flushOutbox()
        } catch {
            session.toasts.show("Reaction was not queued. Your draft is unchanged.")
        }
    }

    // ── R3-A item 11 - Chanty-style message → task conversion ──

    /// Re-entry guard while a conversion POST is in flight (the context menu
    /// has no spinner; a second tap inside the window is ignored).
    private var convertingTaskIds: Set<String> = []

    /// Web convertToTask parity (chat-room.tsx:2100-2122): the message itself
    /// becomes a board card via POST /api/conversations/{id}/kanban with
    /// { userId, messageId } - the server derives the title (first 80 chars)
    /// and keeps sourceMessageId provenance. Honest toast on BOTH outcomes;
    /// the success burst mirrors web fireParticles({kind:'burst',count:40}).
    func convertMessageToTask(_ message: WireChatMessage, session: PulseSession) {
        PulseHaptics.tap()
        guard session.ready, let owner = session.viewer?.id, message.conversationId == conversationId,
              !convertingTaskIds.contains(message.id) else { return }
        let api = session.api, epoch = session.sessionGeneration
        convertingTaskIds.insert(message.id)
        Task { [weak self] in
            guard let self else { return }
            defer { self.convertingTaskIds.remove(message.id) }
            do {
                try Task.checkCancellation()
                guard session.sessionGeneration == epoch, session.viewer?.id == owner else { return }
                let card = try await api.createKanbanCard(
                    conversationId: conversationId,
                    title: nil,
                    column: nil,
                    assigneeId: nil,
                    messageId: message.id,
                )
                try Task.checkCancellation()
                guard session.sessionGeneration == epoch, session.viewer?.id == owner else { return }
                session.toasts.show("Task \"\(card.title ?? "")\" created from message")
                session.particles.fire(kind: .burst, count: 40)
            } catch is CancellationError { }
            catch {
                if session.sessionGeneration == epoch, session.viewer?.id == owner { session.toasts.show(Self.describe(error)) }
            }
        }
    }

    /// F-MS-22/23 - effect-flagged send: payload { effect } rides kind text;
    /// the sender's client fires the burst locally (web fireParticles parity).
    private func sendWithEffect(effect: String, content: String, session: PulseSession) {
        guard !maskTransmissionHeld else { errorText = "End the mask before sending anything other than plain group text."; return }
        guard effect != "whisperline" || (!isGroupRoom && !isNotebookRoom && !dmBlocked) else { return }
        guard canSendReviewedDraft else { errorText = "Review the saved draft treatment first. Nothing was queued."; return }
        let treatment = savedTreatment
        if ArmedInteraction(rawValue: effect) != nil {
            guard treatment?.effect == effect else {
                checkInteractionDraft(session: session)
                errorText = "Confirm the saved treatment before sending. Your draft is kept."
                return
            }
            guard !dmBlocked, session.sessionGeneration == readSessionGeneration,
                  session.activeRoomId == conversationId,
                  effect != "whisperline" || session.isForeground else {
                errorText = "This conversation is unavailable. Your draft is kept."
                return
            }
        }
        guard let viewer = session.viewer, let store = session.store, session.ready,
              let draftJournal, draftJournal.isCurrentOwner, draftJournalStore == ObjectIdentifier(store),
              editingTarget == nil, staged == nil else {
            errorText = "Message was not queued. Your draft is kept until the account store is ready."
            return
        }
        do {
            let message = try PulseTextDelivery.enqueue(store: store, viewer: viewer, conversationId: conversationId,
                content: content, effect: effect, replyTo: replyTarget, topicId: activeTopicId, anon: isGroupRoom && anonOn,
                draftJournal: draftJournal, reviewedTreatmentID: treatment?.id)
            upsert(message)
            draft = ""; replyTarget = nil
            savedTreatment = nil; armedInteraction = nil; treatmentNeedsReview = false
            if isGroupRoom { anonOn = false }
            typingStopTask?.cancel(); typingStopTask = nil; lastTypingSentAt = nil
            scheduleDraftSave(session: session)
            session.emitTyping(conversationId: conversationId, recipients: [], isTyping: false)
            session.outbox?.reloadPending()
            session.flushOutbox()
        } catch {
            checkInteractionDraft(session: session)
            errorText = "Message was not queued. Your draft is kept. " + Self.describe(error)
        }
    }

    // ── REM-B F-MS-24 - stickers ───────────────────────────

    /// kind "sticker" + payload { emoji, pack } (web sticker-picker parity;
    /// the bubble renders the emoji big). Uses the shared durable dispatcher.
    func sendSticker(emoji: String, pack: String, session: PulseSession) -> Bool {
        enqueueRich(kind: "sticker", content: emoji, payload: ["emoji": emoji, "pack": pack], session: session, exactReply: true)
    }

    @discardableResult
    private func enqueueRich(kind: String, content: String, payload: [String: Any], session: PulseSession, exactReply: Bool = false) -> Bool {
        guard !maskTransmissionHeld else { errorText = "End the mask before sending anything other than plain group text."; return false }
        guard let viewer = session.viewer, let store = session.store, session.ready else {
            session.toasts.show("Local storage is not ready. Nothing was queued.")
            return false
        }
        do {
            let message = try PulseTextDelivery.enqueueRich(store: store, viewer: viewer, conversationId: conversationId,
                kind: kind, content: content, payload: payload, replyTo: replyTarget, topicId: activeTopicId, anon: isGroupRoom && anonOn,
                exactReply: exactReply)
            upsert(message)
            replyTarget = nil
            if isGroupRoom { anonOn = false }
            session.outbox?.reloadPending()
            session.flushOutbox()
            return true
        } catch { session.toasts.show("Message was not queued. " + Self.describe(error)); return false }
    }

    // ── R1-W2B F-MD-06 - translate ───────────────────────

    /// POST /api/messages/{id}/translate (text rows only) - the fresh row
    /// carries message.translations; the bubble renders the strip inline.
    /// Peers receive the same row via the translation:added relay envelope.
    func translate(_ message: WireChatMessage, session: PulseSession) {
        guard message.allowsDetachedInteractionBody else { return }
        PulseHaptics.tap()
        guard message.kind == "text", message.deletedAt == nil,
              !message.id.hasPrefix("local_"),
              !transcriptionBusy.contains(message.id) else { return }
        transcriptionBusy.insert(message.id)
        Task { [weak self] in
            defer { self?.transcriptionBusy.remove(message.id) }
            guard let self else { return }
            do {
                let fresh = try await session.api.translateMessage(id: message.id)
                try? session.store?.upsert(messages: [fresh])
                self.upsert(fresh)
            } catch {
                session.toasts.show(Self.describe(error))
            }
        }
    }

    // ── R1-W2B F-MD-07 - location send ───────────────────

    func captureRoomPin(session: PulseSession) -> ReviewedRoomMediaScope? {
        guard ChatLocationPrivacy.allowed else {
            errorText = "Enable location sharing in Privacy before sharing a pin."; return nil
        }
        guard editingTarget == nil, !anonOn, !maskTransmissionHeld, !dmBlocked,
              let scope = ReviewedRoomMediaScope(session: session, room: conversationId, visit: readVisitID,
                                                topic: activeTopicId, reply: replyTarget?.id) else {
            errorText = "Reopen the original named chat and wait for any unsent reply target."; return nil
        }
        return scope
    }

    func ownsRoomPin(_ review: ReviewedRoomMediaScope, session: PulseSession) -> Bool {
        review.room == conversationId && review.currentStore(session, requireVisible: true) != nil &&
            ChatLocationPrivacy.allowed && editingTarget == nil && !anonOn && !maskTransmissionHeld && !dmBlocked
    }

    func sendRoomPin(_ review: ReviewedRoomMediaScope, lat: Double, lng: Double, label: String, session: PulseSession) -> Bool {
        guard ownsRoomPin(review, session: session), let viewer = session.viewer,
              let store = review.currentStore(session, requireVisible: true) else { return false }
        do {
            let message = try PulseTextDelivery.enqueueReviewedRoomPin(store: store, viewer: viewer, review: review,
                latitude: lat, longitude: lng, label: label)
            upsert(message)
            session.outbox?.reloadPending()
            session.flushOutbox()
            return true
        } catch {
            session.toasts.show((error as? PulseAPIClient.Failure)?.message ?? "Location was not queued. Your pin is kept for review.")
            return false
        }
    }

    // ── R1-W2B F-MS-29 - quick phrases ───────────────────

    private let quickPhraseReads = PulseRoomOperations()
    private var quickPhraseTask: Task<Void, Never>?

    func loadQuickPhrases(session: PulseSession) {
        quickPhraseTask?.cancel()
        let epoch = session.sessionGeneration
        guard session.viewer != nil, epoch == readSessionGeneration else {
            quickPhraseReads.stop()
            quickPhrases = []
            return
        }
        guard let ticket = quickPhraseReads.beginRead() else { return }
        let client = session.api
        quickPhraseTask = Task { [weak self] in
            do {
                let rows = try await client.quickPhrases()
                guard let self, !Task.isCancelled, session.sessionGeneration == epoch,
                      session.viewer?.id == client.userId, session.api.baseURL == client.baseURL,
                      session.api.authToken == client.authToken, self.quickPhraseReads.accepts(ticket) else { return }
                self.quickPhrases = rows
            } catch {
                // Failed/cancelled refresh is not an empty private phrase list.
                // The manager sheet provides explicit retry/error feedback.
            }
        }
    }

    // ── REM-B F-MS-18 - schedule the composer draft ────────

    func scheduleDraft(for date: Date, session: PulseSession) async -> Bool {
        guard session.sessionGeneration == readSessionGeneration, !Task.isCancelled else { return false }
        guard !scheduling else { session.toasts.show("Scheduling is still in progress"); return false }
        guard canSendReviewedDraft, armedInteraction == nil, localDraftMayBeScheduled(session) else {
            session.toasts.show("Send or remove the prepared treatment before scheduling plain text.")
            return false
        }
        guard !anonOn, replyTarget == nil, activeTopicId == nil, editingTarget == nil else {
            session.toasts.show("Scheduling supports plain named messages only. Turn off anonymous mode and clear the reply or topic first.")
            return false
        }
        let body = draft.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !body.isEmpty else {
            session.toasts.show("Type the message first - scheduling sends the draft")
            return false
        }
        let iso = ScheduleSheet.isoFormatter.string(from: date)
        let revision = draftEditRevision
        let draftReceipt = draftJournal?.captureReceipt()
        let client = session.api
        let epoch = session.sessionGeneration
        scheduling = true; scheduledRevision = UUID()
        defer { if session.sessionGeneration == epoch { scheduling = false } }
        var accepted = false
        do {
            let item = try await session.scheduleMessage(conversationId: conversationId, content: body, scheduledAtIso: iso)
            guard !Task.isCancelled, session.sessionGeneration == epoch else { return false }
            if draftEditRevision == revision, let draftReceipt, draftJournal?.matches(draftReceipt) == true,
               localDraftMayBeScheduled(session) {
                draft = ""
                scheduleDraftSave(session: session)
            }
            scheduledItems.removeAll { $0.id == item.id }
            scheduledItems.append(item)
            accepted = true
            try await session.acknowledgeScheduledCreation(item)
            guard !Task.isCancelled, session.sessionGeneration == epoch else { return false }
            PulseHaptics.success()
            session.toasts.show("Scheduled - \(PulseFormat.dayLabel(iso)) \(PulseFormat.clockTime(iso))")
            return true
        } catch {
            guard !Task.isCancelled, session.sessionGeneration == epoch else { return false }
            session.toasts.show(accepted
                ? "Scheduled, but local confirmation could not be saved. Check Scheduled messages before retrying."
                : Self.describe(error))
            return accepted
        }
    }

    /// Wave 2 - fire-and-forget unfurl after OWN link-bearing send (spec §1
    /// row 8). A response from a retired session or older than a relay must
    /// not overwrite the current message cache.
    private func triggerUnfurl(for message: WireChatMessage, viewerId: String, session: PulseSession) {
        guard message.allowsDetachedInteractionBody else { return }
        let api = session.api
        let epoch = session.sessionGeneration
        let revision = session.messageRevision
        Task { [weak self] in
            guard let row = try? await api.unfurl(messageId: message.id, userId: viewerId),
                  !Task.isCancelled, session.sessionGeneration == epoch,
                  session.acceptsSyncMessage(message.id, startedAt: revision) else { return }
            if let retained = try? session.recordMessageMutation(row) { self?.upsert(retained) }
        }
    }

    /// Only the acknowledged operation is retired. Identical sends are distinct.
    private func swapTemp(_ tempId: String, for message: WireChatMessage, session: PulseSession) {
        let clientId = String(tempId.dropFirst("local_".count))
        do {
            let retained = try session.store?.resolveDelivery(clientId: clientId, message: message) ?? message
            messages.removeAll { $0.id == tempId }
            upsert(retained)
        }
        catch { self.errorText = "Delivered, but local storage could not be updated. Pending data was retained." }
    }

    private func handleOutboxEvent(_ event: PulseOutboxEvent) {
        switch event {
        case .delivered(let message, let conversationId, let clientId):
            guard conversationId == self.conversationId, let session,
                  session.sessionGeneration == readSessionGeneration,
                  message.conversationId == conversationId, session.viewer?.id == message.senderId else { return }
            let tempId=PulseOutboxEngine.tempMessageId(clientId:clientId)
            let original=messages.first{$0.id==tempId && $0.senderId==message.senderId && $0.topicId==message.topicId}
            if message.allowsOrdinaryRoomMotion, message.topicId==activeTopicId, let original, let localAt=PulseFormat.date(original.createdAt){
                deliveryReceipt=RoomMotionAck(id:message.id,localAt:localAt)
            }
            upsert(message)
            messages.removeAll { $0.id == tempId }
            if message.parentId == nil {
                loadTopics(session: session)
                if let viewer = session.viewer, UnfurlTrigger.matches(message.content) {
                    triggerUnfurl(for: message, viewerId: viewer.id, session: session)
                }
            }
            if original != nil, !readSurfaceObscured, session.isForeground, session.activeRoomId==conversationId,
               let effect = PulseRemediationLogic.effectOfPayload(message.payload),
               let name = PulseRemediationLogic.particleKind(forEffect: effect) {
                let kind = Self.particleKind(named: name)
                session.particles.fire(kind: kind, count: Self.particleCount(for: kind), center: CGPoint(x: 0.5, y: 0.85))
            }
        case .dropped(let clientId, let conversationId):
            guard conversationId == self.conversationId else { return }
            messages.removeAll { $0.id == PulseOutboxEngine.tempMessageId(clientId: clientId) }
        }
    }

    func setReaction(_ message: WireChatMessage, emoji: String, present: Bool, session: PulseSession) async throws {
        guard !maskTransmissionHeld else {
            throw PulseAPIClient.Failure(kind: .validation, message: "End your mask before reacting.")
        }
        guard session.sessionGeneration == readSessionGeneration, message.conversationId == conversationId else {
            throw CancellationError()
        }
        let epoch = session.sessionGeneration
        try await session.setReaction(message, emoji: emoji, present: present)
        guard !Task.isCancelled, session.sessionGeneration == epoch else { throw CancellationError() }
        // Re-read after the await; a socket event may have advanced the stored row.
        if let retained = try session.store?.message(id: message.id) { upsert(retained) }
        if present && emoji == PulseReactionId.heart.rawValue { session.particles.fire(kind: .hearts, count: 24) }
    }

    func react(_ message: WireChatMessage, emoji: String, session: PulseSession) {
        guard session.sessionGeneration == readSessionGeneration, let owner = session.viewer?.id else { return }
        let epoch = session.sessionGeneration
        let reaction = PulseReactionId.normalize(emoji)
        let present = !(message.reactions ?? []).contains { PulseReactionId.normalize($0.emoji) == reaction && $0.userIds.contains(owner) }
        PulseHaptics.tap()
        Task { [weak self] in
            guard let self, session.sessionGeneration == epoch else { return }
            do {
                try await setReaction(message, emoji: reaction.rawValue, present: present, session: session)
            } catch is CancellationError { return } catch {
                guard !Task.isCancelled, session.sessionGeneration == epoch else { return }
                errorText = Self.describe(error)
            }
        }
    }

    func beginReply(to message: WireChatMessage) {
        var preview = message
        if preview.viewOnce == true { preview.content = "View-once message" }
        replyTarget = preview
    }

    func cancelReply() {
        replyTarget = nil
    }

    func readLabel(_ message: WireChatMessage) -> String {
        let count = PulseRoomParityLogic.peerReadCount(watermarks: memberWatermarks,
            viewerId: session?.viewer?.id, createdAtIso: message.createdAt, memberships: readerMemberships, readByMembershipIds: message.readByMembershipIds ?? [])
        return isGroupRoom ? "Read by \(count)" : "Seen"
    }

    func isSeen(_ message: WireChatMessage) -> Bool {
        guard session?.mayShareOutgoingReadReceipt == true,
              !message.hasUnrevealedMask, !message.id.hasPrefix("local_"), message.senderId == session?.viewer?.id,
              let last = messages.last(where: { $0.senderId == session?.viewer?.id && !$0.id.hasPrefix("local_") }) else { return false }
        guard last.id == message.id else { return false }
        return PulseRoomParityLogic.peerReadCount(watermarks: memberWatermarks,
            viewerId: session?.viewer?.id, createdAtIso: message.createdAt, memberships: readerMemberships, readByMembershipIds: message.readByMembershipIds ?? []) > 0
    }

    // ── Wave 1 message actions ─────────────────────────────

    private var pinsGeneration = UUID()
    func loadPins(session: PulseSession) {
        guard let viewer = session.viewer else { return }
        let ticket = UUID(), epoch = session.sessionGeneration, watermark = session.messageRevision
        let client = session.api, store = session.store
        let snapshotRequest = store?.beginMessageSnapshot()
        pinsGeneration = ticket
        Task { [weak self] in
            guard let self else { return }
            do {
                let fresh = try await client.pinnedMessages(conversationId: self.conversationId, userId: viewer.id)
                guard !Task.isCancelled, pinsGeneration == ticket,
                      session.ownsSignedRoomRead(client, generation: epoch, store: store) else { return }
                let changed = session.changedMessageIDs(since: watermark)
                if let store, let snapshotRequest {
                    let accepted = try store.applyPinSnapshot(conversationId: conversationId, messages: fresh,
                        excluding: changed, snapshotRequest: snapshotRequest)
                    let byId = Dictionary(accepted.touched.map { ($0.id, $0) }, uniquingKeysWith: { _, last in last })
                    messages = messages.map { byId[$0.id] ?? $0 }
                    pins = accepted.pins
                } else {
                    pins = fresh.filter { !changed.contains($0.id) && PulseRemediationLogic.isVisiblePreview($0) }
                }
            } catch {
                guard !Task.isCancelled, pinsGeneration == ticket,
                      session.ownsSignedRoomRead(client, generation: epoch, store: store) else { return }
                session.toasts.show("Couldn't refresh pinned messages")
            }
        }
    }

    func beginEdit(_ message: WireChatMessage) {
        editSaveTask?.cancel()
        editGeneration = UUID()
        savingEdit = false
        if editingTarget == nil {
            draftBeforeEdit = draft
            replyBeforeEdit = replyTarget
        }
        guard let session, session.sessionGeneration == readSessionGeneration, let owner = session.viewer?.id else { return }
        let recovered = try? session.store?.recoveredComposerEdit(owner: owner,id: message.id,room:message.conversationId)
        editingTarget = message
        replyTarget = nil
        draft = recovered ?? message.content
    }

    func cancelEdit() {
        editSaveTask?.cancel()
        editGeneration = UUID()
        savingEdit = false
        editingTarget = nil
        draft = draftBeforeEdit ?? ""
        replyTarget = replyBeforeEdit
        draftBeforeEdit = nil
        replyBeforeEdit = nil
    }

    func saveEdit(session: PulseSession) {
        guard let target = editingTarget, let viewer = session.viewer, !savingEdit else { return }
        let body = draft.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !body.isEmpty else { return }
        let revision = draftEditRevision, ticket = editGeneration
        let epoch = session.sessionGeneration
        savingEdit = true
        editSaveTask = Task { [weak self] in
            guard let self else { return }
            defer { if self.editGeneration == ticket { self.savingEdit = false } }
            do {
                guard session.sessionGeneration == epoch, self.editGeneration == ticket,
                      self.draftEditRevision == revision, session.viewer?.id == viewer.id else { return }
                let fresh = try await session.mutateMessage(target, action: .edit(body))
                try Task.checkCancellation()
                guard session.sessionGeneration == epoch, self.editGeneration == ticket else { return }
                self.upsert(fresh)
                if self.draftEditRevision == revision && self.draftJournal?.isCurrentOwner == true {
                    self.cancelEdit() // restore the unsent composer, not an empty string
                    self.scheduleDraftSave(session: session)
                }
            } catch is CancellationError {
            } catch {
                guard self.editGeneration == ticket, session.sessionGeneration == epoch else { return }
                // Keep the edited text and target available for retry.
                self.errorText = Self.describe(error)
            }
        }
    }

    func messageDeleteReviewChanged() {
        errorText = "The message or chat changed. Nothing was deleted."
    }

    func delete(_ message: WireChatMessage, session: PulseSession, onFreshDeletion: @escaping ()->Void) {
        let epoch = session.sessionGeneration
        Task { [weak self] in
            guard let self else { return }
            do {
                try Task.checkCancellation()
                guard session.sessionGeneration == epoch else { return }
                var fresh=false
                let tombstone = try await session.mutateMessage(message, action: .delete,onFreshDeletion:{fresh=true})
                try Task.checkCancellation()
                guard session.sessionGeneration == epoch else { return }
                guard tombstone.conversationId == message.conversationId else {
                    throw PulseAPIClient.Failure(kind: .validation, message: "Deletion returned another conversation.")
                }
                self.upsert(tombstone)
                if fresh,session.isForeground,self.activeTopicId==message.topicId,session.activeRoomId==message.conversationId {
                    onFreshDeletion()
                }
                PulseHaptics.tap()
            } catch is CancellationError {
            } catch {
                guard session.sessionGeneration == epoch else { return }
                self.errorText = Self.describe(error)
            }
        }
    }

    func togglePin(_ message: WireChatMessage, session: PulseSession) {
        guard !maskTransmissionHeld else { errorText = "End your mask before changing pins."; return }
        guard session.viewer != nil else { return }
        let epoch = session.sessionGeneration
        PulseHaptics.tap()
        Task { [weak self] in
            guard let self else { return }
            do {
                try Task.checkCancellation()
                guard session.sessionGeneration == epoch else { return }
                let fresh = try await session.mutateMessage(message, action: message.pinnedAt == nil ? .pin : .unpin)
                try Task.checkCancellation()
                guard session.sessionGeneration == epoch else { return }
                self.upsert(fresh)
                self.loadPins(session: session)
                session.toasts.show(fresh.pinnedAt == nil ? "Unpinned" : "Pinned")
            } catch is CancellationError {
            } catch {
                guard session.sessionGeneration == epoch else { return }
                self.errorText = Self.describe(error)
            }
        }
    }

    func saveMessage(_ message: WireChatMessage, session: PulseSession) {
        let epoch = session.sessionGeneration
        PulseHaptics.tap()
        Task { [weak self] in
            guard let self else { return }
            do {
                try Task.checkCancellation()
                guard session.sessionGeneration == epoch else { return }
                try await session.setMessageSaved(message, saved: true)
                guard session.sessionGeneration == epoch else { return }
                session.toasts.show("Saved to your library")
            } catch is CancellationError {
            } catch {
                guard session.sessionGeneration == epoch else { return }
                self.errorText = Self.describe(error)
            }
        }
    }

    // ── Wave 1 media staging + upload (spec §1.1) ────────

    private var photoImportTask: Task<Void, Never>?
    private var photoImportGeneration = UUID()
    private var stagedMediaScope: ReviewedRoomMediaScope?
    private var voiceMediaScope: ReviewedRoomMediaScope?
    private var voiceJournalStore: PulseStore?

    func acceptsAttachmentSession(_ candidate: PulseSession, conversationId: String) -> Bool {
        session === candidate && candidate.sessionGeneration == readSessionGeneration &&
            candidate.viewer != nil && self.conversationId == conversationId
    }

    private func cancelPhotoImport() {
        photoImportGeneration = UUID()
        photoImportTask?.cancel(); photoImportTask = nil
        uploading = false
    }

    func captureRoomAttachment(_ candidate: PulseSession) -> ReviewedRoomMediaScope? {
        rehydrateStagedAttachment(session: candidate)
        guard acceptsAttachmentSession(candidate, conversationId: conversationId), staged == nil, !uploading,
              roomPhotoBatchScope == nil,
              !isRecording, !maskTransmissionHeld, !dmBlocked, editingTarget == nil else {
            errorText = "Finish the current action before choosing an attachment."
            return nil
        }
        guard !anonOn else { errorText = "Turn off Incognito before choosing an attachment."; return nil }
        guard replyTarget?.id.hasPrefix("local_") != true else {
            errorText = "Wait for the original message before attaching a reply."; return nil
        }
        return ReviewedRoomMediaScope(session: candidate, room: conversationId, visit: readVisitID,
                                      topic: activeTopicId, reply: replyTarget?.id)
    }

    func prepareRoomAttachment(_ scope: ReviewedRoomMediaScope, session: PulseSession,
                               importMedia: @escaping () async throws -> PreparedRoomMedia) {
        guard scope.room == conversationId, scope.currentStore(session) != nil, staged == nil, !uploading,
              !isRecording, !anonOn, !maskTransmissionHeld, !dmBlocked, editingTarget == nil else { return }
        cancelPhotoImport()
        let ticket = photoImportGeneration
        uploading = true
        photoImportTask = Task { [weak self] in
            guard let self else { return }
            defer { if photoImportGeneration == ticket { uploading = false; photoImportTask = nil } }
            do {
                let prepared = try await importMedia()
                try Task.checkCancellation()
                guard photoImportGeneration == ticket, let store = scope.currentStore(session),
                      staged == nil, !isRecording, !anonOn, !maskTransmissionHeld, !dmBlocked, editingTarget == nil else { return }
                let saved = try scope.stage(prepared, in: store)
                installRoomAttachment(saved, scope: scope, jpeg: prepared.photoPreview)
            } catch {
                if !Task.isCancelled, photoImportGeneration == ticket, scope.currentStore(session) != nil {
                    errorText = (error as? PulseAPIClient.Failure)?.message ?? "The attachment couldn’t be prepared. Nothing was sent."
                }
            }
        }
    }

    private func validPhotoBatch(_ scope: ReviewedRoomMediaScope, session: PulseSession) -> Bool {
        scope.room == conversationId && session.isForeground && scope.currentStore(session) != nil &&
            staged == nil && !uploading && !isRecording && !anonOn && !maskTransmissionHeld && !dmBlocked &&
            editingTarget == nil && scope.topic == activeTopicId && scope.reply == nil && replyTarget == nil
    }

    func prepareRoomPhotoBatch(_ items: [PhotosPickerItem], scope: ReviewedRoomMediaScope, session: PulseSession) {
        guard (2...PulseAttachmentDelivery.maximumPhotoBatchCount).contains(items.count),
              roomPhotoBatchScope == nil, validPhotoBatch(scope, session: session) else {
            errorText = scope.reply != nil
                ? "Choose one photo for a reply, or close the reply before choosing several."
                : "The original chat isn't ready for these photos. Nothing was sent."
            return
        }
        roomPhotoBatchScope = scope
        roomPhotoBatchProgress = RoomPhotoBatchProgress(ready: 0, total: items.count)
        roomPhotoBatchTask = Task { [weak self] in
            guard let self else { return }
            defer {
                if roomPhotoBatchScope?.id == scope.id {
                    roomPhotoBatchTask = nil
                    roomPhotoBatchProgress = nil
                    if roomPhotoBatch == nil { roomPhotoBatchScope = nil }
                }
            }
            var photos: [Data] = []
            do {
                for item in items {
                    let jpeg = try await PulsePickedChatPhoto.load(item, quality: scope.quality)
                    try Task.checkCancellation()
                    guard roomPhotoBatchScope?.id == scope.id, validPhotoBatch(scope, session: session) else { return }
                    photos.append(jpeg)
                    roomPhotoBatchProgress = RoomPhotoBatchProgress(ready: photos.count, total: items.count)
                }
                roomPhotoBatch = RoomPhotoBatchReview(id: scope.id, topicId: scope.topic, photos: photos)
            } catch {
                guard !Task.isCancelled, roomPhotoBatchScope?.id == scope.id,
                      validPhotoBatch(scope, session: session) else { return }
                errorText = "One of the selected photos couldn't be prepared. Nothing was sent."
            }
        }
    }

    func cancelRoomPhotoBatch() {
        roomPhotoBatchTask?.cancel()
        roomPhotoBatchTask = nil
        roomPhotoBatchProgress = nil
        roomPhotoBatch = nil
        roomPhotoBatchScope = nil
    }

    func sendRoomPhotoBatch(_ reviewed: UUID, session: PulseSession) {
        guard let batch = roomPhotoBatch, batch.id == reviewed, let scope = roomPhotoBatchScope,
              scope.id == reviewed, validPhotoBatch(scope, session: session), !isSlowModeLocked,
              let store = scope.currentStore(session, requireVisible: true), let viewer = session.viewer else {
            errorText = "Return to the original chat to confirm these photos. Nothing was queued."
            return
        }
        do {
            let messages = try PulseAttachmentDelivery.enqueueReviewedPhotos(store: store, viewer: viewer,
                conversationId: scope.room, topicId: scope.topic, jpegPhotos: batch.photos)
            cancelRoomPhotoBatch()
            for message in messages { upsert(message) }
            session.outbox?.reloadPending()
            session.flushOutbox()
        } catch {
            errorText = Self.describe(error)
        }
    }

    private func installRoomAttachment(_ saved: PulseStore.StagedAttachmentRow, scope: ReviewedRoomMediaScope, jpeg: Data? = nil) {
        let kind: StagedMedia.Kind
        switch saved.kind { case "image": kind = .image; case "file": kind = .file; case "audio": kind = .audio; default: return }
        stagedMediaScope = scope
        staged = StagedMedia(selectionId: saved.selectionId, kind: kind, dataUrl: saved.dataUrl, fileName: saved.fileName,
            fileSize: saved.fileSize, previewURL: nil, viewOnce: saved.viewOnce && !saved.dataUrl.hasPrefix(AnuxeveGIF.prefix),
            durationMs: saved.durationMs, previewData: jpeg, destinationTopic: saved.topicId, destinationReply: saved.replyToId)
        caption = saved.caption
    }

    /// A recovered attachment stays with its stored route. It does not replace
    /// the text composer’s reply target or consume a newer text draft.
    func rehydrateStagedAttachment(session: PulseSession) {
        if let old = stagedMediaScope, old.currentStore(session) == nil {
            stagedMediaScope = nil; staged = nil; caption = ""
        }
        guard staged == nil, let scope = ReviewedRoomMediaScope(session: session, room: conversationId,
                     visit: readVisitID, requireVisible: false), let store = scope.currentStore(session),
              let saved = try? store.loadStagedAttachment(conversationId: conversationId), saved.parentId == nil else { return }
        installRoomAttachment(saved, scope: scope)
    }

    /// R42 - caption + view-once edits persist (debounced) so a process death
    /// mid-caption restores the typed text, not the last full re-pick.
    private var stagedEditTask: Task<Void, Never>?
    func persistStagedEdit() {
        guard let media = staged, let session, let scope = stagedMediaScope, let store = scope.currentStore(session) else { return }
        let selectionId = media.selectionId
        let text = caption
        let once = media.viewOnce
        stagedEditTask?.cancel()
        stagedEditTask = Task { [weak self] in
            try? await Task.sleep(nanoseconds: 600_000_000)
            guard !Task.isCancelled, self?.staged?.selectionId == selectionId, scope.currentStore(session) === store else { return }
            try? store.editStagedAttachment(selectionId: selectionId, caption: PulseMediaSupport.limitedCaption(text), viewOnce: once)
        }
    }

    /// Wave 2 view-once - flips the staged card's burn flag (image sends).
    func setStagedViewOnce(_ on: Bool) {
        guard let current = staged, current.kind == .image, !current.isGIF,
              let session, let store = stagedMediaScope?.currentStore(session, requireVisible: true) else { return }
        do {
            try store.editStagedAttachment(selectionId: current.selectionId,
                caption: PulseMediaSupport.limitedCaption(caption), viewOnce: on)
        } catch { errorText = "The one-time choice wasn’t saved. Your photo is kept."; return }
        staged = StagedMedia(
            selectionId: current.selectionId,
            kind: current.kind,
            dataUrl: current.dataUrl,
            fileName: current.fileName,
            fileSize: current.fileSize,
            previewURL: current.previewURL,
            viewOnce: on,
            durationMs: current.durationMs,
            previewData: current.previewData,
            destinationTopic: current.destinationTopic,
            destinationReply: current.destinationReply
        )
    }

    func cancelStaged() {
        cancelPhotoImport()
        stagedEditTask?.cancel()
        guard let media = staged else { return }
        guard let session, let scope = stagedMediaScope, let store = scope.currentStore(session, requireVisible: true) else {
            if let session = self.session { rehydrateStagedAttachment(session: session) }
            errorText = "Review the restored attachment before discarding."; return
        }
        do {
            try store.discardStagedAttachment(conversationId: scope.room, selectionId: media.selectionId)
            staged = nil; stagedMediaScope = nil; caption = ""; uploading = false
        } catch { errorText = "This attachment could not be discarded. The saved copy is kept." }
    }

    func sendStaged(session: PulseSession) {
        guard let media = staged, !uploading, let scope = stagedMediaScope,
              let viewer = session.viewer, let store = scope.currentStore(session, requireVisible: true),
              !anonOn, !maskTransmissionHeld, !dmBlocked else {
            rehydrateStagedAttachment(session: session)
            errorText = "Return to the original named chat before sending. Your attachment is kept."; return
        }
        do {
            guard let saved = try store.loadStagedAttachment(conversationId: scope.room),
                  saved.selectionId == media.selectionId, saved.dataUrl == media.dataUrl, !saved.anon else {
                errorText = "Reload the original saved attachment before sending."; return
            }
            let text = PulseMediaSupport.limitedCaption(caption)
            try store.editStagedAttachment(selectionId: saved.selectionId, caption: text, viewOnce: media.viewOnce)
            let message = try PulseAttachmentDelivery.enqueue(store: store, viewer: viewer, conversationId: scope.room,
                content: text, dataUrl: saved.dataUrl,
                envelope: PulseOutboxForward(kind: saved.kind, durationMs: saved.durationMs, fileName: saved.fileName,
                    fileSize: saved.fileSize, replyToId: saved.replyToId, topicId: saved.topicId, viewOnce: media.viewOnce),
                stagedSelectionId: saved.selectionId, exactStagedAttachment: true)
            upsert(message)
            stagedEditTask?.cancel()
            staged = nil; stagedMediaScope = nil; caption = ""
            session.outbox?.reloadPending()
            session.flushOutbox()
        } catch { errorText = Self.describe(error) }
    }

    // ── Wave 2 voice notes (spec §1 rows 1/11/12/15) ─────

    /// D31 hold-to-record - called the moment the mic slot receives a press.
    /// Mic TCC first; if the prompt swallows the finger lift the recording
    /// simply continues with the explicit bar (cancel X + slot tap to send).
    func startVoiceRecording(session: PulseSession) {
        guard canStartVoiceRecording, !isSlowModeLocked, voiceRecorder == nil, voicePermissionTask == nil,
              let roomScope = captureRoomAttachment(session) else { return }
        voiceMediaScope = roomScope
        voiceSession = session
        let generation = UUID(); voicePermissionGeneration = generation
        let account = session.sessionGeneration
        voicePermissionTask = Task { [weak self] in
            guard let self else { return }
            defer { if voicePermissionGeneration == generation { voicePermissionTask = nil } }
            let granted = await VoiceRecorder.requestPermission()
            guard !Task.isCancelled, generation == voicePermissionGeneration,
                  account == session.sessionGeneration, roomScope.currentStore(session, requireVisible: true) != nil else { return }
            guard session.isForeground else { voiceSession = nil; return }
            guard granted else {
                voiceSession = nil
                session.toasts.show("Microphone access is off - enable it in Settings to record voice notes")
                return
            }
            guard canStartVoiceRecording, !isSlowModeLocked, !isRecording, voiceRecorder == nil, staged == nil else {
                voiceMediaScope = nil; voiceSession = nil
                return
            }
            guard let store = roomScope.currentStore(session, requireVisible: true) else { return }
            let recorder = VoiceRecorder()
            do {
                try recorder.start { file in
                    let journalId = file.deletingPathExtension().lastPathComponent
                    try store.recordingJournalStart(id: journalId, conversationId: roomScope.room, filePath: file.path,
                        reviewedGateway: roomScope.signed.gateway, topicId: roomScope.topic, replyToId: roomScope.reply)
                    self.voiceJournalId = journalId
                    self.voiceJournalStore = store
                }
            } catch {
                retireVoiceJournal(discard: true)
                voiceRecorder = nil; voiceMediaScope = nil; voiceSession = nil
                if (error as NSError).domain == "PulseAudio" { errorText = "Leave your call or live room before recording." }
                else { errorText = "Couldn’t start a private recording. Nothing was sent." }
                return
            }
            voiceRecorder = recorder
            recordingStartedAt = Date(); recordingElapsedMs = 0; recordingAmplitudes = []
            isRecording = true
            startRecordingTicker()
        }
    }

    /// D31 - hold finished: slide-away cancels (discard), plain release sends.
    func endVoiceHold(cancelled: Bool, session: PulseSession) {
        if cancelled {
            cancelVoiceRecording()
        } else {
            finishAndSendVoice(session: session)
        }
    }

    func cancelVoiceRecording() {
        voicePermissionGeneration = UUID()
        voicePermissionTask?.cancel(); voicePermissionTask = nil
        voiceSession = nil
        voiceMediaScope = nil
        guard isRecording else { return }
        voiceRecorder?.cancel()
        teardownRecording()
        // R42 - the user's discard is a durable receipt: a later sweep must
        // never resurrect this take after process death.
        retireVoiceJournal(discard: true)
    }

    /// R42 - retire the journal row for the current take: a discard marks it
    /// cancelled (the sweep completes the delete); a consume deletes it after
    /// the take was durably staged/enqueued.
    private func retireVoiceJournal(discard: Bool) {
        let id = voiceJournalId, store = voiceJournalStore
        voiceJournalId = nil; voiceJournalStore = nil
        guard let id, let store else { return }
        if discard { try? store.recordingJournalCancelled(id: id) }
        else { try? store.recordingJournalConsumed(id: id) }
    }

    /// Stop and stage the recording, then durably enqueue its bytes and metadata.
    /// A failed upload must not delete the only copy of the user's recording.
    func finishAndSendVoice(session: PulseSession, autoSend: Bool = true) {
        guard isRecording, !sendingVoice, let startedAt = recordingStartedAt else { return }
        guard let scope = voiceMediaScope, let originalStore = scope.currentStore(session, requireVisible: true),
              !anonOn, !maskTransmissionHeld, !dmBlocked else { cancelVoiceRecording(); return }
        voiceMediaScope = nil
        let elapsedMs = Date().timeIntervalSince(startedAt) * 1000
        let durationMs = min(VoiceMath.maximumSendMs, VoiceMath.roundedDurationMs(fromElapsedMs: elapsedMs))
        voiceRecorder?.stop()
        let fileURL = voiceRecorder?.fileURL
        teardownRecording()
        guard !VoiceMath.isTooShort(elapsedMs), let fileURL else {
            if let fileURL { try? FileManager.default.removeItem(at: fileURL) }
            retireVoiceJournal(discard: true)
            session.toasts.show("Too short - voice note discarded")
            return
        }
        do {
            let size = try fileURL.resourceValues(forKeys: [.fileSizeKey]).fileSize ?? 0
            guard (1...3_374_900).contains(size) else { throw CocoaError(.fileReadTooLarge) }
            let data = try Data(contentsOf: fileURL)
            guard data.count == size else { throw CocoaError(.fileReadCorruptFile) }
            // R42 - the container is finalized: this take is recoverable in
            // full after an abrupt process death until it is durably staged.
            guard let journalId = voiceJournalId, voiceJournalStore === originalStore else { throw CocoaError(.userCancelled) }
            try originalStore.recordingJournalStopped(id: journalId)
            // The reviewed route and the finalized bytes survive a process
            // death before the enqueue below runs.
            let prepared = PreparedRoomMedia(kind: "audio", dataUrl: PulseMediaSupport.dataUrl(mime: "audio/mp4", data: data),
                byteCount: data.count, name: "Voice note.m4a", durationMs: durationMs)
            let saved = try scope.stage(prepared, in: originalStore, selectionId: journalId)
            installRoomAttachment(saved, scope: scope)
            retireVoiceJournal(discard: false)
            // Only the temporary recorder file is removed; the staged bytes remain
            // on storage failure, or move atomically into the durable outbox.
            try? FileManager.default.removeItem(at: fileURL)
            if autoSend { sendStaged(session: session) }
        } catch { errorText = "Could not save the recording. Its original private file is kept." }
    }

    private func teardownRecording() {
        stopRecordingTicker()
        voiceRecorder = nil
        recordingStartedAt = nil
        isRecording = false
        recordingElapsedMs = 0
        recordingAmplitudes = []
        voiceSession = nil
    }

    /// 100 ms sweep - wall-clock elapsed + LIVE metering (averagePower →
    /// normalized 0…1 into the ring buffer for the waveform bars). At the
    /// wire cap, stop into the saved review rather than sending on a timer.
    private func startRecordingTicker() {
        stopRecordingTicker()
        recordingTicker = Timer.publish(every: 0.1, on: .main, in: .common)
            .autoconnect()
            .receive(on: DispatchQueue.main)
            .sink { [weak self] _ in
                guard let self, let startedAt = self.recordingStartedAt else { return }
                let elapsed = Date().timeIntervalSince(startedAt) * 1000
                self.recordingElapsedMs = elapsed
                if let power = self.voiceRecorder?.averagePower() {
                    // −50dB…0dB → 0…1 (anything below −50dB reads as silence).
                    let normalized = Double(max(0, min(1, (power + 50) / 50)))
                    self.recordingAmplitudes.append(normalized)
                    if self.recordingAmplitudes.count > VoiceMath.liveWaveformBars {
                        self.recordingAmplitudes.removeFirst(self.recordingAmplitudes.count - VoiceMath.liveWaveformBars)
                    }
                }
                if elapsed >= VoiceMath.maximumSendMs - 10_000, let session = self.voiceSession {
                    self.finishAndSendVoice(session: session, autoSend: false)
                }
            }
    }

    private func stopRecordingTicker() {
        recordingTicker?.cancel()
        recordingTicker = nil
    }

    // ── Wave 2 voice playback (spec §1 rows 12/13) ───────

    func seekVoicePlayback(_ position: Double, message: WireChatMessage, session: PulseSession) {
        playback.seek(position, message: message, session: session)
    }

    func toggleVoicePlayback(_ message: WireChatMessage, session: PulseSession) {
        guard let scope = initialSignedRoomScope, let source = PrivateChatVoicePlayback.source(message, session),
              source.scope == scope else { playback.stop(); return }
        playback.toggle(message, session: session, presented: source, rate: voiceRate)
    }

    func stopVoicePlayback() { playback.stop() }

    /// Speed chip 1x → 1.5x → 2x → 1x - global pref (UserDefaults
    /// "pulse.voiceRate"), applied live to the active player.
    func cycleVoiceRate() {
        let next = VoicePlaybackManager.nextRate(after: voiceRate)
        voiceRate = next
        UserDefaults.standard.set(next, forKey: VoicePlaybackManager.rateKey)
        playback.setRate(next)
    }

    /// POST /transcribe (kind "audio" rows only) - patches the store row AND
    /// the river row; 502 surfaces the service wording, everything else the
    /// honest fallback (spec §1 row 15).
    func transcribeVoice(_ message: WireChatMessage, session: PulseSession) {
        guard message.transcript == nil,
              !message.id.hasPrefix("local_"),
              !transcriptionBusy.contains(message.id),
              let viewer = session.viewer else { return }
        transcriptionBusy.insert(message.id)
        Task { [weak self] in
            defer { self?.transcriptionBusy.remove(message.id) }
            guard let self else { return }
            do {
                let result = try await session.api.transcribe(messageId: message.id, requesterId: viewer.id)
                try? session.store?.updateTranscription(
                    messageId: message.id,
                    transcript: result.transcript,
                    transcribedAt: result.transcribedAt ?? PulseOutboxClock.now(),
                )
                self.upsert(message.withTranscript(result.transcript, transcribedAt: result.transcribedAt))
            } catch {
                session.toasts.show(Self.transcribeErrorWording(error))
            }
        }
    }

    static func transcribeErrorWording(_ error: Error) -> String {
        if let failure = error as? PulseAPIClient.Failure {
            if failure.status == 502 {
                return "Transcription service is down - try again later"
            }
            if let message = failure.message, !message.isEmpty {
                return message
            }
        }
        return "Transcription unavailable"
    }

    // ── Wave 2 view-once (spec §1 rows 5/6/7) ────────────

    // ── Wave 2 polls (spec §1 rows 2/3/4) ────────────────

    func createPoll(question: String, options: [String], session: PulseSession) -> Bool {
        let question = question.trimmingCharacters(in: .whitespacesAndNewlines)
        let choices = options.map { $0.trimmingCharacters(in: .whitespacesAndNewlines) }
        return enqueueRich(kind: "poll", content: question, payload: ["question": question, "options": choices], session: session)
    }

    func updatePoll(_ reviewed: WireChatMessage, optionID: String?, session: PulseSession) {
        guard !maskTransmissionHeld else { errorText = "End your mask before updating a poll."; return }
        guard reviewed.conversationId == conversationId, let presentation = initialSignedRoomScope else { return }
        let epoch = session.sessionGeneration
        Task { [weak self] in
            guard let self, !Task.isCancelled, session.sessionGeneration == epoch,
                  session.ownsRoomReadVisit(conversationId: conversationId, entryID: readVisitID) else { return }
            do {
                let message = try await session.updatePoll(reviewed, optionId: optionID, presentation: presentation)
                guard !Task.isCancelled, session.sessionGeneration == epoch,
                      session.ownsRoomReadVisit(conversationId: conversationId, entryID: readVisitID) else { return }
                withAnimation { self.upsert(message) }
                if optionID == nil { session.toasts.show("Voting closed. Results are final.") }
            } catch is CancellationError { return } catch {
                guard !Task.isCancelled, session.sessionGeneration == epoch,
                      session.ownsRoomReadVisit(conversationId: conversationId, entryID: readVisitID) else { return }
                errorText = Self.describe(error)
            }
        }
    }

    // ── Wave 2 topics (spec §1 rows 9/10) ────────────────

    /// Open + after own sends + the 15 s ticker - api.topics → store upsert →
    /// read back (the cached rail renders even when the next fetch fails).
    private var topicsReadRevision = UUID()
    func loadTopics(session: PulseSession) {
        guard isGroupRoom, !topicMutationRunning, let viewer = session.viewer else { return }
        let epoch = session.sessionGeneration
        let client = session.api, store = session.store
        let revision = UUID()
        topicsReadRevision = revision
        Task { [weak self] in
            guard let self else { return }
            do {
                let fresh = try await client.topics(conversationId: conversationId, userId: viewer.id)
                guard !Task.isCancelled, session.ownsSignedRoomRead(client, generation: epoch, store: store), topicsReadRevision == revision else { return }
                if let store {
                    guard try !store.isDmRetired(conversationId) else { return }
                    try store.upsert(topics: fresh, conversationId: conversationId)
                } else {
                    topics = fresh
                }
            } catch {
                // Offline - the cached rail below still renders.
            }
            guard !Task.isCancelled, session.ownsSignedRoomRead(client, generation: epoch, store: store), topicsReadRevision == revision else { return }
            if let store {
                topics = (try? store.topics(conversationId: conversationId)) ?? topics
            }
            setActiveTopic(TopicHeal.healed(activeTopicId, topics: topics), session: session, feedback: false)
        }
    }

    /// General (nil) = whole room; a topic refetches the river with topicId=
    /// and merges through the store (spec §1 row 9).
    func setActiveTopic(_ id: String?, session: PulseSession, feedback: Bool = true) {
        guard activeTopicId != id else { return }
        cancelHistory()
        historyWindow.record(cursor: nil, hasMore: false)
        activeTopicId = id
        captureTopicAnchor(id)
        resetMissedScope()
        // Do not leave another topic visible while the new request is suspended.
        let cached = (try? session.store?.messages(conversationId: conversationId)) ?? []
        messages = PulseTimelineMerge.merge(messages, incoming: cached, topicId: id)
        if feedback { PulseHaptics.tap() }
        riverReloadTask?.cancel()
        riverReloadTask = Task { [weak self] in
            guard let self else { return }
            await self.reloadRiver(session: session)
        }
    }

    private func reloadRiver(session: PulseSession) async {
        guard !Task.isCancelled, session.ready else { return }
        let boundaryTicket = historyWindow.revision
        let epoch = session.sessionGeneration
        let client = session.api, store = session.store
        let topic = activeTopicId
        let watermark = session.messageRevision
        let snapshotRequest = session.store?.beginMessageSnapshot()
        do {
            let page = try await client.messages(conversationId: conversationId, topicId: topic)
            try Task.checkCancellation()
            guard session.ownsSignedRoomRead(client, generation: epoch, store: store), activeTopicId == topic else { return }
            let eligible = page.messages.filter { session.acceptsSyncMessage($0.id, startedAt: watermark) }
            let fresh = try store?.mergeMessages(eligible, snapshotRequest: snapshotRequest) ?? eligible
            let cached = (try? store?.messages(conversationId: conversationId)) ?? messages
            let retained = PulseTimelineMerge.merge(messages, incoming: cached, topicId: topic)
            messages = PulseTimelineMerge.merge(retained, incoming: fresh, topicId: topic)
            historyWindow.seed(cursor: PulseHistoryCursor.oldest(page.messages),
                hasMore: page.hasMore, ifUnchanged: boundaryTicket)
            phase = .loaded
        } catch {
            guard !Task.isCancelled, session.ownsSignedRoomRead(client, generation: epoch, store: store),
                  activeTopicId == topic else { return }
            // Offline - retain cached/pending rows in the captured topic.
            let cached = (try? store?.messages(conversationId: conversationId)) ?? messages
            messages = PulseTimelineMerge.merge(messages, incoming: cached, topicId: topic)
            let cursor = PulseHistoryCursor.oldest(cached.filter { topic == nil || $0.topicId == topic })
            historyWindow.seed(cursor: cursor, hasMore: cursor != nil, ifUnchanged: boundaryTicket)
        }
    }

    private var topicMutationRunning = false

    func createTopic(name: String, emoji: String, session: PulseSession) {
        mutateTopicRail(session: session) { client, owner, epoch, store in
            let topic = try await client.createTopic(conversationId: self.conversationId,
                userId: owner, name: name, emoji: emoji)
            guard session.ownsSignedRoomRead(client, generation: epoch, store: store) else { return }
            self.setActiveTopic(topic.id, session: session)
            session.toasts.show("Filing to \(topic.name)")
        }
    }

    func retireTopic(_ topic: WireTopic, session: PulseSession) {
        guard topics.contains(where: { $0.id == topic.id && $0.canRetire == true }) else { return }
        mutateTopicRail(session: session) { client, owner, epoch, store in
            try await client.retireTopic(conversationId: self.conversationId, topicId: topic.id, userId: owner)
            guard session.ownsSignedRoomRead(client, generation: epoch, store: store) else { return }
            try store?.removeTopicFromRail(topic.id, conversationId: self.conversationId)
            self.topics.removeAll { $0.id == topic.id }
            if self.activeTopicId == topic.id { self.setActiveTopic(nil, session: session, feedback: false) }
            session.toasts.show("Topic removed. Its messages are in General.")
        }
    }

    private func mutateTopicRail(session: PulseSession,
        action: @escaping @MainActor (PulseAPIClient, String, UUID, PulseStore?) async throws -> Void) {
        guard isGroupRoom, !topicMutationRunning, session.isForeground, let owner = session.viewer?.id else { return }
        let client = session.api, epoch = session.sessionGeneration, store = session.store
        guard session.ownsSignedRoomRead(client, generation: epoch, store: store) else { return }
        topicMutationRunning = true
        topicsReadRevision = UUID()
        Task { [weak self] in
            guard let self else { return }
            defer {
                self.topicMutationRunning = false
                if session.ownsSignedRoomRead(client, generation: epoch, store: store) { self.loadTopics(session: session) }
            }
            do {
                // Refresh once if confirmation is lost. Never resend a write.
                try await action(client, owner, epoch, store)
            } catch {
                guard session.ownsSignedRoomRead(client, generation: epoch, store: store) else { return }
                session.toasts.show(Self.describe(error))
            }
        }
    }

    /// Every 15 s while the room owns the screen (spec §1 row 9 - counts
    /// refresh on open + after own send + poll).
    private func startTopicTicker() {
        topicTicker?.cancel()
        topicTicker = Timer.publish(every: 15, on: .main, in: .common)
            .autoconnect()
            .receive(on: DispatchQueue.main)
            .sink { [weak self] _ in
                guard let self, let session = self.session, session.roomVisible else { return }
                self.loadTopics(session: session)
            }
    }

    static func describe(_ error: Error) -> String {
        if let failure = error as? PulseAPIClient.Failure, let message = failure.message, !message.isEmpty {
            return message
        }
        return "The gateway is unreachable."
    }

    /// F-MS-23 - web EFFECT_PARTICLES name → native bus kind.
    /// R14 5-b - lasers/echo map to their OWN distinct canvases (rotating
    /// beams / expanding rings), no longer the generic burst.
    private static func particleKind(named name: String) -> ParticleBus.Kind {
        switch name {
        case "confetti": return .confetti
        case "stars": return .stars
        case "lasers": return .lasers
        case "echo": return .echo
        default: return .burst
        }
    }

    /// R14 5-b - the effect's native particle count: the lasers/echo
    /// canvases draw beams/rings (3-4 of them on the web), not bursts.
    private static func particleCount(for kind: ParticleBus.Kind) -> Int {
        switch kind {
        case .lasers: return 4
        case .echo: return 3
        default: return 90
        }
    }

    /// F-MS-23 - incoming effect-flagged rows fire the burst for rows OTHERS
    /// sent (own sends fire on the success path). messageNew + envelopes.
    private func fireIncomingEffectIfAny(_ message: WireChatMessage, viewerId: String?, session: PulseSession) {
        guard message.senderId != viewerId,
              let effect = PulseRemediationLogic.effectOfPayload(message.payload),
              let kindName = PulseRemediationLogic.particleKind(forEffect: effect) else { return }
        let kind = Self.particleKind(named: kindName)
        session.particles.fire(kind: kind, count: Self.particleCount(for: kind), center: CGPoint(x: 0.5, y: 0.85))
    }
}

// ─────────────────────────────────────────────────────────────
// R1-W2B F-FX-05 - per-conversation theme sheet (web conv-theme-picker.tsx
// parity). Wallpaper swatches reuse the exact global token set + the same
// wash previews; optional accent tint chips layer over the wallpaper;
// "Reset to default" removes the override entirely. Writes go through the
// signed single-room update; the account settings snapshot carries the
// resulting personal choice to the room and the owner's other devices.
// ─────────────────────────────────────────────────────────────
/// In-memory paint only; a nil value here previews following Appearance, not absence of a preview.
struct RoomThemeLook: Equatable {
    let value: WireConvTheme?
    let fraction: Double

    /// Rendering stays in the real bubble, but mounting one of these controls under
    /// the comparison would otherwise leave a prior gesture/sensor/replay running.
    static func pausesInteraction(_ message: WireChatMessage) -> Bool {
        if WireChatMessage.hasWhisperlineMarker(kind: message.kind, payload: message.payload) { return true }
        guard let effect = WireChatMessage.receiptBoundEffect(message.payload) else { return false }
        switch effect {
        case "magic", "explosive", "soundword", "emoji_pop", PulseEmojiBurstStyle.wire: return true
        default: return false
        }
    }
}

private struct RoomThemeActionsPausedKey: EnvironmentKey { static let defaultValue = false }

extension EnvironmentValues {
    var roomThemeActionsPaused: Bool {
        get { self[RoomThemeActionsPausedKey.self] }
        set { self[RoomThemeActionsPausedKey.self] = newValue }
    }
}

@MainActor
struct RoomThemeReviewPresentation {
    let scope: ReviewedRoomMediaScope
    let preferences: ObjectIdentifier
    var look: RoomThemeLook? = nil

    init(scope: ReviewedRoomMediaScope, prefs: PulsePrefs) {
        self.scope = scope
        self.preferences = ObjectIdentifier(prefs)
    }

    func isCurrent(_ room: String, _ visit: UUID, session: PulseSession) -> Bool {
        guard let prefs = session.prefs, ObjectIdentifier(prefs) == preferences else { return false }
        return scope.room == room && scope.visit == visit && session.activeRoomId == room &&
            scope.currentStore(session, requireVisible: true) != nil &&
            prefs.holdsPersonalAppearance(for: session.api)
    }

    func lookInRoom(_ room: String, _ visit: UUID, session: PulseSession) -> RoomThemeLook? {
        isCurrent(room, visit, session: session) ? look : nil
    }
}

/// Keep the original conversation and the same editor mounted. The viewer can compare
/// paint without action or read access to the underlying viewport or sending a new message.
@MainActor
struct RoomThemeLookHost: ViewModifier {
    @Binding var review: RoomThemeReviewPresentation?
    @ObservedObject var session: PulseSession
    let room: String
    let visit: UUID
    let dark: Bool
    let underChatChrome: Bool
    let visible: Bool
    @Environment(\.scenePhase) private var phase

    private var isCurrent: Bool {
        visible && phase == .active && review?.isCurrent(room, visit, session: session) == true
    }

    func body(content: Content) -> some View {
        content
            .environment(\.roomThemeActionsPaused, review != nil)
            .allowsHitTesting(review == nil)
            .accessibilityHidden(review != nil)
            .overlay(alignment: .top) {
                if let opened = review, isCurrent, let prefs = session.prefs {
                    let id = opened.scope.id
                    ConvThemeSheet(conversationId: room, session: session, prefs: prefs,
                        presentationCurrent: { isCurrent && review?.scope.id == id && session.prefs === prefs },
                        previewDark: dark, previewUnderChatChrome: underChatChrome,
                        closeEditor: { if review?.scope.id == id { review = nil } },
                        paintInRoom: { look in
                            guard var current = review, current.scope.id == id, isCurrent,
                                  session.prefs === prefs, current.look != look else { return }
                            current.look = look
                            review = current
                        })
                        .id(id)
                }
            }
            .onChange(of: isCurrent) { _, live in if !live { review = nil } }
            .onDisappear { review = nil }
    }
}

/// The signed chat controls the *backdrop only*. Its owner's override never changes another
/// member's view, a paid sent bubble, the header, the interaction targets or the message payload.
@MainActor
struct PersonalRoomWallpaper: View {
    let room:String
    let visit:UUID
    @ObservedObject var session:PulseSession
    @ObservedObject var prefs:PulsePrefs
    let dark:Bool
    let underChatChrome:Bool
    var rendersNativeBase = false
    var look: RoomThemeLook? = nil
    @Environment(\.pulseRaisedContrast) private var raised
    @Environment(\.pulseBotanicalTheme) private var season
    @Environment(\.scenePhase) private var phase
    @Environment(\.layoutDirection) private var layoutDirection
    private struct Authority:Equatable {
        let account:PulseProfileSignedScope
        let visit:UUID
        let store:ObjectIdentifier
    }
    private struct Clock:Equatable {
        let authority:Authority?
        let connected:Bool
        let revision:Int64?
    }
    private struct Seen {
        let authority:Authority
        let result:PulseRoomThemeState
    }
    @State private var seen:Seen?
    @State private var unavailable:Authority?

    private var authority:Authority? {
        guard phase == .active,session.ready,session.isForeground,session.prefs === prefs,
              prefs.holdsPersonalAppearance(for:session.api),let store=session.store,
              session.recognizesRoomMediaVisit(conversationId:room,entryID:visit),
              let owner=PulseProfileSignedScope(session.sessionGeneration,session.api,viewer:session.viewer?.id,subject:room)
        else{return nil}
        return Authority(account:owner,visit:visit,store:ObjectIdentifier(store))
    }
    private var clock:Clock { Clock(authority:authority,connected:session.connected,revision:prefs.settingsRevision) }

    private var paint:(PulseWallpaper,String?) {
        guard let key=authority,unavailable != key else{return (.none,nil)}
        let choice:WireConvTheme?
        if let seen,seen.authority==key,seen.result.settingsRevision >= (prefs.settingsRevision ?? -1) {
            // A confirmed nil is a reset; do not resurrect a previous room override.
            choice=seen.result.theme
        } else {choice=prefs.convThemes[room]}
        let paper=(choice?.wallpaper).flatMap(PulseWallpaper.init(rawValue:)) ?? prefs.wallpaper
        return (paper,choice?.tint)
    }
    static func tintColor(named tint:String)->Color {
        switch tint {
        case "emerald":return Color(red:16.0/255,green:185.0/255,blue:129.0/255)
        case "rose":return Color(red:0.96,green:0.25,blue:0.37)
        case "amber":return Color(red:0.96,green:0.62,blue:0.04)
        case "violet":return Color(red:0.55,green:0.36,blue:0.97)
        case "teal":return Color(red:0.08,green:0.72,blue:0.65)
        default:return .clear
        }
    }
    private var settledPaint: some View {
        let (paper, tint) = paint
        return layer(paper, tint)
    }

    private func layer(_ paper: PulseWallpaper, _ tint: String?) -> some View {
        ZStack {
            if rendersNativeBase {
                PulseChatCanvas(paper == .none && tint == nil ? .room : .authoredRoom)
                    .environment(\.colorScheme, season.usesSeasonalChatChrome || dark ? .dark : .light)
            }
            PersonalRoomWashLayer(paper: paper, tint: tint, dark: dark, hasArt: season.seasonalAppearance != nil,
                                  underChatChrome: underChatChrome, raised: raised)
        }
    }

    @ViewBuilder private var comparedPaint: some View {
        if let look, let key = authority, unavailable != key {
            let candidatePaper = (look.value?.wallpaper).flatMap(PulseWallpaper.init(rawValue:)) ?? prefs.wallpaper
            let candidateTint = look.value?.tint
            if look.fraction <= 0 {
                settledPaint
            } else if look.fraction >= 1 {
                layer(candidatePaper, candidateTint)
            } else {
                // Complementary masks put one—and only one—wash on the existing canvas.
                // The end stops are identical to the committed rendering, including reset.
                GeometryReader { geometry in
                    let width = geometry.size.width * CGFloat(look.fraction)
                    ZStack {
                        settledPaint.mask(alignment: .trailing) {
                            Rectangle().frame(width: geometry.size.width - width)
                        }
                        layer(candidatePaper, candidateTint).mask(alignment: .leading) {
                            Rectangle().frame(width: width)
                        }
                        Rectangle().fill(Color.white.opacity(0.54)).frame(width: 1)
                            .position(x: layoutDirection == .leftToRight ? width : geometry.size.width - width,
                                      y: geometry.size.height / 2)
                    }
                }
                .transaction { $0.animation = nil }
            }
        } else {
            settledPaint
        }
    }

    var body:some View {
        comparedPaint
        .allowsHitTesting(false).accessibilityHidden(true)
        .task(id:clock) {
            let original=clock
            guard let key=original.authority else{seen=nil;unavailable=nil;return}
            do {
                // The settings snapshot is capped. Read just this room and never enqueue a write
                // or a new snapshot revision merely because the reader visited it.
                let result=try await session.api.roomTheme(room)
                guard !Task.isCancelled,clock==original else{return}
                seen=Seen(authority:key,result:result);unavailable=nil
            } catch let failure as PulseAPIClient.Failure {
                guard !Task.isCancelled,clock==original else{return}
                if [.auth,.forbidden,.notFound,.validation].contains(failure.kind) {seen=nil;unavailable=key}
                // Offline or transient: only the same owner's confirmed local preference can remain.
            } catch {
                guard !Task.isCancelled,clock==original else{return}
                seen=nil;unavailable=key
            }
        }
    }
}

/// One paint implementation for the signed room, the editor swatches, and the room comparison.
private struct PersonalRoomWashLayer:View {
    let paper:PulseWallpaper
    let tint:String?
    let dark:Bool
    let hasArt:Bool
    let underChatChrome:Bool
    let raised:Bool

    var body:some View {
        ZStack {
            if let wash=paper.wash(dark:dark) {
                wash.opacity(raised ? 0.17 : hasArt ? 0.38 : underChatChrome ? 0.62 : 1)
            }
            if !raised {
                ChatPaper(paper: paper, tint: tint).opacity(hasArt ? 0.45 : 1)
            }
            if let tint {
                LinearGradient(colors:[PersonalRoomWallpaper.tintColor(named: tint).opacity(raised ? 0.075 : 0.16),.clear],
                               startPoint:.top,endPoint:.center)
            }
        }
        .allowsHitTesting(false).accessibilityHidden(true)
    }
}

@MainActor
struct ConvThemeSheet: View {
    let conversationId: String
    @ObservedObject var session: PulseSession
    @ObservedObject var prefs: PulsePrefs
    var presentationCurrent:()->Bool = { true }
    var previewDark:Bool? = nil
    var previewUnderChatChrome = false
    var closeEditor: (() -> Void)? = nil
    var paintInRoom: ((RoomThemeLook?) -> Void)? = nil
    @ScaledMetric(relativeTo:.footnote) private var swatchWidth:CGFloat = 72
    @Environment(\.pulseRaisedContrast) private var previewRaised
    @Environment(\.scenePhase) private var themePhase
    @Environment(\.colorScheme) private var themeScheme
    @Environment(\.pulseBotanicalTheme) private var themeIdentity
    @Environment(\.accessibilityReduceMotion) private var systemReduceMotion
    @State private var lookingInRoom = false
    @State private var fraction = 1.0
    @State private var reviewed: PulseRoomThemeState?
    @State private var reviewedScope: ThemeScope?
    @State private var hasUnconfirmed = false
    @State private var requestId = UUID()
    @State private var job: Task<Void, Never>?
    @State private var busy = true
    @State private var issue: String?
    @State private var draft: ThemeDraft?
    private struct ThemeDraft {
        let value: WireConvTheme?
        let basis: PulseRoomThemeState
    }
    private var draftIsStale: Bool {
        guard let draft else { return false }
        guard let reviewed else { return true }
        return draft.basis.revision != reviewed.revision || draft.basis.roomId != reviewed.roomId ||
               draft.basis.ownerId != reviewed.ownerId || draft.basis.theme != reviewed.theme
    }

    @Environment(\.dismiss) private var dismiss

    private var override: WireConvTheme? {
        if let draft { return draft.value }
        if let reviewed { return reviewed.theme }
        return nil
    }

    /// The EFFECTIVE wallpaper (override ?? global) - the selected swatch
    /// matches what the room actually renders (web parity).
    private var effectiveWallpaper: PulseWallpaper {
        if let raw = override?.wallpaper, let token = PulseWallpaper(rawValue: raw) {
            return token
        }
        return prefs.wallpaper
    }

    private var stillComparison: Bool { systemReduceMotion || prefs.reducedMotion }

    private var roomLook: RoomThemeLook? {
        guard lookingInRoom, let draft, !draftIsStale, themePhase == .active, session.isForeground,
              presentationCurrent() else { return nil }
        return RoomThemeLook(value: draft.value, fraction: fraction)
    }

    var body: some View {
        // A real container keeps the editor's task/draft lifetime stable while choosing or looking.
        VStack(spacing: 0) {
            if lookingInRoom, let draft { roomComparison(draft) }
            else { editor }
        }
        .task(id: "\(session.sessionGeneration)-\(conversationId)-\(session.isForeground)-\(themePhase)") {
            guard themePhase == .active,session.isForeground,presentationCurrent() else {
                requestId=UUID();job?.cancel();job=nil;reviewed=nil;reviewedScope=nil;busy=false
                return
            }
            refresh()
        }
        .onChange(of: roomLook, initial: true) { _, look in paintInRoom?(look) }
        .onChange(of: stillComparison) { _, still in
            if still { fraction = fraction < 0.5 ? 0 : 1 }
        }
        .onChange(of: session.sessionGeneration) { _, _ in draft = nil; lookingInRoom = false }
        .onChange(of: session.api.baseURL) { _, _ in draft = nil; lookingInRoom = false }
        .onDisappear {
            paintInRoom?(nil)
            requestId = UUID(); job?.cancel(); job = nil; reviewed = nil; reviewedScope = nil
        }
    }

    private var editor: some View {
        NavigationStack {
            ScrollView {
                VStack(alignment: .leading, spacing: 18) {
                    if busy { ProgressView("Confirming chat theme…").font(.footnote) }
                    if hasUnconfirmed {
                        Text("An earlier change is still unconfirmed.").font(.footnote)
                        Button("Confirm earlier change") {
                            if let reviewed { run(.retry(reviewed)) }
                        }
                        .disabled(busy || reviewed == nil)
                    }
                    if let issue {
                        Label(issue,systemImage:"exclamationmark.circle").font(.footnote)
                            .foregroundStyle(PulseSeasonControl.color(.danger,for:themeIdentity) ?? PulseTheme.amber600)
                        Button("Refresh current choice", action: refresh).disabled(busy)
                    }
                    VStack(alignment: .leading, spacing: 8) {
                        VStack(alignment: .leading, spacing: 6) {
                            Text("Theme preview").font(.caption.weight(.semibold))
                            Text(effectiveWallpaper.rawValue.capitalized +
                                 (override?.tint.map { " · " + $0.capitalized } ?? ""))
                                .font(.headline)
                            Text("Only you see this theme.").font(.caption)
                        }
                        .padding(8)
                        .background(.ultraThinMaterial, in: RoundedRectangle(cornerRadius: 10))
                        .frame(maxWidth: .infinity, alignment: .leading)
                        .padding(14)
                        .background {
                            ZStack {
                                if previewUnderChatChrome { MirrorArt.bg }
                                else { PulseUiTheme.tokens(for: themeIdentity, dark: true).pageBg.color }
                                PersonalRoomWashLayer(paper: effectiveWallpaper,
                                    tint: override?.tint,
                                    dark: previewDark ?? (themeScheme == .dark),
                                    hasArt: themeIdentity.seasonalAppearance != nil,
                                    underChatChrome: previewUnderChatChrome, raised: previewRaised)
                            }.clipShape(RoundedRectangle(cornerRadius: 16))
                        }
                        illustratedPaperChoices
                        Text("WALLPAPER")
                            .font(.caption2.weight(.bold))
                            .foregroundStyle(.secondary)
                        LazyVGrid(columns: [GridItem(.adaptive(minimum:swatchWidth),spacing:8)], spacing:8) {
                            ForEach(PulseWallpaper.allCases, id: \.self) { token in
                                swatch(token)
                            }
                        }
                        Text(reviewed == nil ? "Current chat theme unavailable" : (override == nil
                            ? "Following Appearance default · \(prefs.wallpaper.rawValue)"
                            : "Custom for this chat only"))
                            .font(.caption2)
                            .foregroundStyle(.secondary)
                    }

                    VStack(alignment: .leading, spacing: 8) {
                        Text("ACCENT TINT")
                            .font(.caption2.weight(.bold))
                            .foregroundStyle(.secondary)
                        LazyVGrid(columns:[GridItem(.adaptive(minimum:swatchWidth),spacing:8)],spacing:8) {
                            tintChip(nil)
                            ForEach(PulsePrefs.convTints, id: \.self) { tint in
                                tintChip(tint)
                            }
                        }
                        Text("Layers a soft glow over the wallpaper - also visible on None.")
                            .font(.caption2)
                            .foregroundStyle(.secondary)
                    }

                    if let draft {
                        if draftIsStale {
                            Text("The saved theme changed. Compare it with your preview before saving.")
                                .font(.footnote)
                            if let reviewed {
                                Text(savedAppearanceName(reviewed.theme))
                                    .font(.subheadline.weight(.semibold))
                            } else {
                                Text("The current saved theme still needs confirmation.").font(.footnote)
                            }
                            Button("Review against latest") {
                                if let reviewed { preview(draft.value, against: reviewed) }
                            }.buttonStyle(.bordered).disabled(!canChange)
                        } else {
                            if paintInRoom != nil {
                                Button("Compare in this chat", systemImage: "rectangle.split.2x1") {
                                    fraction = 1
                                    lookingInRoom = true
                                }.buttonStyle(.borderedProminent).disabled(!canChange)
                            } else {
                                Button("Save for this chat") { apply(draft.value) }
                                    .buttonStyle(.borderedProminent).disabled(!canChange)
                            }
                        }
                        Button("Discard preview") { self.draft = nil }.disabled(busy)
                    }
                    if override != nil {
                        Button {
                            PulseHaptics.tap()
                            preview(nil)
                        } label: {
                            Label("Reset to default", systemImage: "arrow.counterclockwise")
                                .font(.subheadline.weight(.semibold))
                                .foregroundStyle(.red)
                                .frame(maxWidth: .infinity, minHeight: 44)
                                .background(RoundedRectangle(cornerRadius: 14).fill(Color.red.opacity(0.08)))
                        }
                        .buttonStyle(PulseButtonStyle())
                        .disabled(!canChange || draftIsStale)
                    }
                }
                .padding(16)
            }
            .seasonalSubpage()
            .navigationTitle("Chat theme")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .cancellationAction) {
                    Button(hasUnconfirmed ? "Close" : draft == nil ? "Done" : "Cancel") { close() }
                }
            }
        }
        .presentationDetents([.medium, .large])
        .presentationDragIndicator(.visible)
    }

    private func roomComparison(_ draft: ThemeDraft) -> some View {
        VStack(alignment: .leading, spacing: 6) {
            HStack {
                Text("Preview in this chat").font(.headline)
                Spacer(minLength: 8)
                Button("Edit", systemImage: "paintpalette") { lookingInRoom = false }
                    .frame(minHeight: 44)
                    .accessibilityLabel("Return to theme options")
            }
            if let issue {
                Text(issue).font(.footnote)
            } else if draftIsStale {
                Text("The saved theme changed. Return to options to review it.").font(.footnote)
            } else if busy {
                ProgressView("Confirming this theme…").font(.footnote)
            } else if hasUnconfirmed {
                Text("Save was requested. Return to options to confirm the result.").font(.footnote)
            } else {
                Text("Only you see this. Show the full preview to save it.").font(.caption)
            }
            if !draftIsStale {
                HStack(spacing: 12) {
                    Button("Saved") { fraction = 0 }.frame(minHeight: 44)
                    if !stillComparison {
                        Slider(value: $fraction, in: 0...1)
                            .accessibilityLabel("Compare saved theme and preview")
                            .accessibilityValue("\(Int((fraction * 100).rounded())) percent preview")
                    } else {
                        Spacer(minLength: 8)
                    }
                    Button("Preview") { fraction = 1 }.frame(minHeight: 44)
                }
                .buttonStyle(.bordered)
            }
            ViewThatFits(in: .horizontal) {
                HStack(spacing: 10) { roomComparisonActions(draft) }
                VStack(alignment: .leading, spacing: 4) { roomComparisonActions(draft) }
            }
        }
        .padding(.horizontal, 14).padding(.vertical, 6)
        .frame(maxWidth: .infinity, alignment: .leading)
        .background(PulseUiTheme.tokens(for: themeIdentity, dark: previewDark ?? (themeScheme == .dark)).pageBg.color)
    }

    @ViewBuilder private func roomComparisonActions(_ draft: ThemeDraft) -> some View {
        if hasUnconfirmed {
            Button("Close") { close() }.buttonStyle(.bordered)
        } else {
            Button("Discard preview") { self.draft = nil; close() }
                .buttonStyle(.bordered).disabled(busy)
        }
        Button("Save preview") { apply(draft.value) }
            .buttonStyle(.borderedProminent).disabled(!canChange || draftIsStale || fraction != 1)
    }

    private func close() {
        lookingInRoom = false
        paintInRoom?(nil)
        if let closeEditor { closeEditor() } else { dismiss() }
    }

    private struct ThemeScope: Equatable {
        let apiOrigin: URL
        let owner: String
        let token: String?
        let epoch: UUID
    }
    private var canChange: Bool { themePhase == .active && session.isForeground && presentationCurrent() &&
        !busy && !hasUnconfirmed && reviewed != nil }

    private func refresh() { run(.read) }

    private func savedAppearanceName(_ saved: WireConvTheme?) -> String {
        guard let saved else { return "Saved: Appearance default · " + prefs.wallpaper.rawValue.capitalized }
        let paper = (saved.wallpaper ?? prefs.wallpaper.rawValue).capitalized
        return "Saved: " + paper + " · " + (saved.tint.map { $0.capitalized } ?? "No tint")
    }

    private func preview(_ value: WireConvTheme?, against basis: PulseRoomThemeState? = nil) {
        guard canChange, let reviewed else { return }
        if draftIsStale && basis == nil { return }
        draft = value == reviewed.theme ? nil : ThemeDraft(value: value, basis: basis ?? reviewed)
    }

    private func apply(_ value: WireConvTheme?) {
        guard canChange, !draftIsStale, let reviewed, value != reviewed.theme else { return }
        run(.write(value, reviewed))
    }

    private enum Operation { case read, write(WireConvTheme?, PulseRoomThemeState), retry(PulseRoomThemeState) }

    private func run(_ operation: Operation) {
        job?.cancel()
        let api = session.api, epoch = session.sessionGeneration, store = session.store
        let scope = ThemeScope(apiOrigin: api.baseURL, owner: api.userId, token: api.authToken, epoch: epoch)
        let ticket = UUID()
        requestId = ticket
        if case .read = operation { reviewed = nil; reviewedScope = nil }
        busy = true; issue = nil
        job = Task { @MainActor in
            @MainActor func owns() -> Bool {
                !Task.isCancelled && requestId == ticket && themePhase == .active && session.isForeground &&
                presentationCurrent() && session.ownsSignedRoomRead(api, generation: epoch, store: store)
            }
            defer { if requestId == ticket { job = nil; busy = false } }
            guard owns() else { return }
            var submittedIntent: PulseRoomThemeIntent?
            do {
                let state: PulseRoomThemeState
                switch operation {
                case .read:
                    state = try await api.roomTheme(conversationId)
                    guard owns() else { return }
                    hasUnconfirmed = try prefs.pendingRoomTheme(conversationId, api: api) != nil
                case let .write(value, basis):
                    guard reviewedScope == scope, basis.ownerId == api.userId, basis.roomId == conversationId else {
                        issue = "Reopen the chat theme in its original session."; reviewed = nil; return
                    }
                    if try prefs.pendingRoomTheme(conversationId, api: api) != nil {
                        hasUnconfirmed = true; issue = "Confirm the earlier change before choosing another."; return
                    }
                    let intent = PulseRoomThemeIntent(clientId: UUID().uuidString, expectedRevision: basis.revision,
                        reviewed: basis.theme, desired: value)
                    try prefs.storeRoomThemeIntent(intent, room: conversationId, api: api)
                    submittedIntent = intent
                    hasUnconfirmed = true
                    let result = try await api.setRoomTheme(conversationId, intent: intent)
                    guard owns() else { return }
                    state = result.0
                    try prefs.finishRoomThemeIntent(intent, room: conversationId, api: api)
                    hasUnconfirmed = try prefs.pendingRoomTheme(conversationId, api: api) != nil
                    if result.superseded { issue = "A newer chat theme is already active." }
                case let .retry(basis):
                    guard reviewedScope == scope, basis.ownerId == api.userId, basis.roomId == conversationId else {
                        issue = "Reopen the chat theme in its original session."; reviewed = nil; return
                    }
                    guard let intent = try prefs.pendingRoomTheme(conversationId, api: api) else {
                        hasUnconfirmed = false; return
                    }
                    submittedIntent = intent
                    let result = try await api.setRoomTheme(conversationId, intent: intent)
                    guard owns() else { return }
                    state = result.0
                    try prefs.finishRoomThemeIntent(intent, room: conversationId, api: api)
                    hasUnconfirmed = try prefs.pendingRoomTheme(conversationId, api: api) != nil
                    if result.superseded { issue = "A newer chat theme is already active." }
                }
                try prefs.adoptConfirmedRoomTheme(state, api: api)
                reviewed = state; reviewedScope = scope
                if let draft, draft.value == state.theme {
                    self.draft = nil
                    if lookingInRoom, issue == nil, case .write = operation { close() }
                    else { lookingInRoom = false }
                }
            } catch {
                guard owns() else { return }
                issue = ChatsViewModel.describe(error)
                if let failure = error as? PulseAPIClient.Failure, [400, 409].contains(failure.status ?? 0) {
                    switch operation {
                    case .read: break
                    case .write, .retry:
                        if let submittedIntent { try? prefs.finishRoomThemeIntent(submittedIntent, room: conversationId, api: api) }
                        hasUnconfirmed = (try? prefs.pendingRoomTheme(conversationId, api: api)) != nil
                        reviewed = nil; reviewedScope = nil
                    }
                }
            }
        }
    }

    private var illustratedPaperChoices: some View {
        VStack(alignment: .leading, spacing: 8) {
            Text("ILLUSTRATED THEMES").font(.caption2.weight(.bold)).foregroundStyle(.secondary)
            LazyVGrid(columns: [GridItem(.adaptive(minimum: max(84, swatchWidth)), spacing: 8)], spacing: 8) {
                ForEach(IllustratedPaper.allCases, id: \.self) { scene in
                    illustratedChoice(scene)
                }
            }
            Text(previewRaised ? "High contrast hides illustrations." :
                 "Each pairs a wallpaper and tint. Change either to make it yours.")
                .font(.caption2).foregroundStyle(.secondary)
        }
    }

    private func illustratedChoice(_ scene: IllustratedPaper) -> some View {
        let choice = WireConvTheme(wallpaper: scene.wallpaper.rawValue, tint: scene.tint)
        let chosen = reviewed != nil && override == choice
        let accent = PulseTheme.accent(for: themeIdentity)
        let pair = scene.wallpaper.rawValue.capitalized + " · " + scene.tint.capitalized
        return Button {
            PulseHaptics.tap()
            preview(choice)
        } label: {
            VStack(spacing: 4) {
                ZStack {
                    if previewUnderChatChrome { MirrorArt.bg }
                    else { PulseUiTheme.tokens(for: themeIdentity, dark: true).pageBg.color }
                    PersonalRoomWashLayer(paper: scene.wallpaper, tint: scene.tint,
                                          dark: previewDark ?? (themeScheme == .dark),
                                          hasArt: themeIdentity.seasonalAppearance != nil,
                                          underChatChrome: previewUnderChatChrome, raised: previewRaised)
                }
                .frame(height: 94)
                .clipShape(RoundedRectangle(cornerRadius: 12, style: .continuous))
                .overlay(RoundedRectangle(cornerRadius: 12, style: .continuous)
                    .strokeBorder(chosen ? accent : PulseTheme.hairlineStrong, lineWidth: chosen || previewRaised ? 2 : 1))
                .overlay { if chosen { selectionMark } }
                Text(scene.rawValue).font(.caption.weight(chosen ? .semibold : .regular))
                    .foregroundStyle(chosen ? accent : PulseTheme.textSecondary)
                Text(pair).font(.caption2).foregroundStyle(.secondary)
            }
            .multilineTextAlignment(.center)
            .frame(maxWidth: .infinity, minHeight: 44)
            .contentShape(Rectangle())
        }
        .buttonStyle(PulseButtonStyle())
        .accessibilityLabel(scene.rawValue + ", " + pair)
        .accessibilityAddTraits(chosen ? .isSelected : [])
        .disabled(!canChange || draftIsStale)
    }

    private func swatch(_ token: PulseWallpaper) -> some View {
        let selected = reviewed != nil && effectiveWallpaper == token
        let isOverride = override?.wallpaper == token.rawValue
        let dark = previewDark ?? (themeScheme == .dark)
        let chosenTint = override?.tint
        let accent = PulseTheme.accent(for:themeIdentity)
        return Button {
            PulseHaptics.tap()
            preview(WireConvTheme(wallpaper: token.rawValue, tint: override?.tint))
        } label: {
            VStack(spacing:5) {
                ZStack {
                    if previewUnderChatChrome { MirrorArt.bg }
                    else { PulseUiTheme.tokens(for:themeIdentity,dark:true).pageBg.color }
                    PersonalRoomWashLayer(paper:token,tint:chosenTint,dark:dark,
                                          hasArt:themeIdentity.seasonalAppearance != nil,
                                          underChatChrome:previewUnderChatChrome,raised:previewRaised)
                }
                .frame(height:54)
                .clipShape(RoundedRectangle(cornerRadius:12,style:.continuous))
                .overlay(RoundedRectangle(cornerRadius:12,style:.continuous)
                    .strokeBorder(selected ? accent : PulseTheme.hairlineStrong, lineWidth:selected || previewRaised ? 2 : 1))
                .overlay(alignment:.topTrailing) { if selected { selectionMark.padding(4) } }
                Text(token.rawValue.capitalized).font(.caption.weight(selected ? .semibold : .regular))
                    .multilineTextAlignment(.center).foregroundStyle(selected ? accent : PulseTheme.textSecondary)
            }
            .frame(maxWidth:.infinity,minHeight:44)
            .contentShape(Rectangle())
        }
        .buttonStyle(PulseButtonStyle())
        .accessibilityLabel("\(token.rawValue.capitalized) wallpaper")
        .accessibilityValue(reviewed == nil ? "Current choice unavailable" : selected ? (isOverride ? "Selected for this chat" : "Using appearance default") : "Not selected")
        .accessibilityAddTraits(selected ? .isSelected : [])
        .disabled(!canChange || draftIsStale)
    }

    private var selectionMark:some View {
        Image(systemName:"checkmark").font(.caption2.bold()).foregroundStyle(.white)
            .frame(minWidth:19,minHeight:19).background(Circle().fill(Color.black.opacity(0.84)))
            .accessibilityHidden(true)
    }

    private func tintChip(_ tint:String?) -> some View {
        let selected = reviewed != nil && override?.tint == tint
        let label = tint?.capitalized ?? "No tint"
        return Button {
            guard tint != nil || override?.tint != nil else { return }
            PulseHaptics.tap()
            // Preserve tapping the active tint to clear it. Clearing never selects a different wallpaper.
            preview(WireConvTheme(wallpaper:effectiveWallpaper.rawValue,tint:selected ? nil : tint))
        } label: {
            VStack(spacing:4) {
                ZStack {
                    Circle().fill(tint.map { PersonalRoomWallpaper.tintColor(named:$0) } ?? Color(.secondarySystemBackground))
                    Circle().strokeBorder(selected ? Color.primary : PulseTheme.hairlineStrong,lineWidth:selected || previewRaised ? 2 : 1)
                    if selected { selectionMark }
                    else if tint == nil { Image(systemName:"minus").foregroundStyle(.primary).accessibilityHidden(true) }
                }.frame(width:32,height:32)
                Text(label).font(.caption.weight(selected ? .semibold : .regular)).foregroundStyle(.primary)
                    .multilineTextAlignment(.center)
            }
            .frame(maxWidth:.infinity,minHeight:48).contentShape(Rectangle())
        }
        .buttonStyle(PulseButtonStyle())
        .accessibilityLabel(tint == nil ? label : "\(label) tint")
        .accessibilityValue(reviewed == nil ? "Current choice unavailable" : selected ? "Selected" : "Not selected")
        .accessibilityAddTraits(selected ? .isSelected : [])
        .disabled(!canChange || draftIsStale)
    }

}

// ─────────────────────────────────────────────────────────────
// Wave 8 - native wallpaper washes (web WALLPAPERS preview parity,
// settings-screen.tsx + chat-room.tsx wallpaperGlows). Each token is one
// soft diagonal gradient with light/dark variants; 'none' renders nothing
// so the plain page look stays.
// ─────────────────────────────────────────────────────────────
extension PulseWallpaper {
    func wash(dark: Bool) -> LinearGradient? {
        switch self {
        case .none:
            return nil
        case .aurora:
            return LinearGradient(
                colors: dark
                    ? [Color(hex: "064E3B"), Color(hex: "042F2E"), Color(hex: "047857")]   // emerald-900 → teal-950 → emerald-700
                    : [Color(hex: "A7F3D0"), Color(hex: "99F6E4"), Color(hex: "34D399")],  // emerald-200 → teal-200 → emerald-400
                startPoint: .topLeading, endPoint: .bottomTrailing,
            )
        case .dusk:
            return LinearGradient(
                colors: dark
                    ? [Color(hex: "451A03"), Color(hex: "4C0519"), Color(hex: "27272A")]   // amber-950 → rose-950 → zinc-800
                    : [Color(hex: "FDE68A"), Color(hex: "FDA4AF"), Color(hex: "A1A1AA")],  // amber-200 → rose-300 → zinc-400
                startPoint: .topLeading, endPoint: .bottomTrailing,
            )
        case .forest:
            return LinearGradient(
                colors: dark
                    ? [Color(hex: "052E16"), Color(hex: "064E3B"), Color(hex: "15803D")]   // green-950 → emerald-900 → green-700
                    : [Color(hex: "D9F99D"), Color(hex: "6EE7B7"), Color(hex: "22C55E")],  // lime-200 → emerald-300 → green-500
                startPoint: .topLeading, endPoint: .bottomTrailing,
            )
        case .mono:
            return LinearGradient(
                colors: dark
                    ? [Color(hex: "3F3F46"), Color(hex: "18181B")]                          // zinc-700 → zinc-900
                    : [Color(hex: "E4E4E7"), Color(hex: "A1A1AA")],                         // zinc-200 → zinc-400
                startPoint: .topLeading, endPoint: .bottomTrailing,
            )
        }
    }
}


/// Sculptural reaction. The message ID only controls local playback.
struct PulseEmojiBurstBubble: View {
    let content: String
    @Environment(\.accessibilityReduceMotion) private var systemMotionReduced
    @Environment(\.pulseAnimationIntensity) private var reactionIntensity
    @Environment(\.scenePhase) private var reactionPhase
    @AppStorage(PulsePrefs.reducedMotionKey) private var appMotionReduced = false
    @State private var playID: UUID?
    @State private var playSource: String?
    @State private var started = false
    @ObservedObject private var reactionSeat = ChatArtworkPlaybackSeat.shared
    private var ownsPlayback: Bool {
        if let playID { return reactionSeat.current == playID && playSource == content }
        return false
    }

    private var reduced: Bool { systemMotionReduced || appMotionReduced || reactionIntensity == .still }

    var body: some View {
        Group {
            if let reaction = PulseReactionObject(rawValue: content) {
                VStack(spacing: 4) {
                if reduced || reactionPhase != .active {
                    poster(reaction).frame(width: 120, height: 120)
                        .accessibilityLabel(reaction.rawValue + " reaction")
                } else {
                    Button {
                        if !ownsPlayback {
                            playSource = content
                            playID = reactionSeat.acquire()
                        } else { resetPlayback() }
                    } label: {
                        ZStack {
                            if let request = playID, ownsPlayback, reactionIntensity == .gentle {
                                ReactionStillExposure {
                                    poster(reaction)
                                } onFinished: {
                                    if playID == request, reactionSeat.current == request { resetPlayback() }
                                }
                                .id(request).allowsHitTesting(false).accessibilityHidden(true)
                            } else {
                                if !started || !ownsPlayback { poster(reaction) }
                                if let request = playID, ownsPlayback {
                                    PulseBurstArtwork(reaction: reaction, onStarted: {
                                        if playID == request, reactionSeat.current == request { started = true }
                                    }, onFinished: {
                                        if playID == request { resetPlayback() }
                                    })
                                    .id(request).allowsHitTesting(false).accessibilityHidden(true)
                                }
                            }
                        }.frame(width: 120, height: 120)
                    }
                    .buttonStyle(.plain)
                    .accessibilityLabel((ownsPlayback ? "Stop " : "Play ") + reaction.rawValue + " reaction")
                }
                Text(reaction.rawValue.uppercased())
                    .font(.caption2.weight(.semibold)).tracking(1.6)
                    .accessibilityHidden(true)
                }
            } else {
                Text("Reaction object")
            }
        }
        .onChange(of: reduced) { _, _ in resetPlayback() }
        .onChange(of: content) { _, _ in resetPlayback() }
        .onChange(of: reactionSeat.current) { _, _ in if let playID, playID != reactionSeat.current { resetPlayback() } }
        .onChange(of: reactionIntensity) { _, _ in resetPlayback() }
        .onChange(of: reactionPhase) { _, phase in if phase != .active { resetPlayback() } }
        .onDisappear { resetPlayback() }
    }

    private func resetPlayback() {
        reactionSeat.release(playID)
        playID = nil; playSource = nil; started = false
    }

    @ViewBuilder private func poster(_ reaction: PulseReactionObject) -> some View {
        if let image = reaction.poster { Image(uiImage: image).resizable().scaledToFit() }
        else { Text(reaction.rawValue).font(.caption) }
    }
}

/// The exact mounted signed reader can revoke Magic independently of scenePhase.
/// Only message rows opt in; touch-only draft previews have no reader binding.
struct ThreadMagicReaderScope {
    struct Identity: Hashable {
        let visit: UUID
        let account: UUID?
    }

    let generation: UUID
    let shown: Bool
    let stillCurrent: @MainActor () -> Bool
    var accountGeneration: UUID? = nil
    var identity: Identity { Identity(visit: generation, account: accountGeneration) }
}

private struct ThreadMagicReaderKey: EnvironmentKey {
    static let defaultValue: ThreadMagicReaderScope? = nil
}

extension EnvironmentValues {
    var pulseThreadMagicReader: ThreadMagicReaderScope? {
        get { self[ThreadMagicReaderKey.self] }
        set { self[ThreadMagicReaderKey.self] = newValue }
    }
}

/// The covered view receives only the original art. A visual cover is not encryption;
/// the canonical carrier and the separate detached-preview policy decide where it may appear.
@MainActor
struct AnuxeveInteractiveMessage: View {
    let content: String
    let magic: Bool
    let mine: Bool
    var expiresAt: String? = nil
    var touchOnly = false
    var explosiveRoomReaderSession: PulseSession? = nil
    @AppStorage(MagicGestureDeviceSettings.swipe) private var showSwipe = true
    @Environment(\.scenePhase) private var revealPhase
    @Environment(\.pulsePreciseMagicThread) private var preciseThread
    @Environment(\.pulseThreadMagicReader) private var threadReader
    @Environment(\.accessibilityReduceMotion) private var systemReduced
    @Environment(\.pulseAnimationIntensity) private var intensity
    @AppStorage(PulsePrefs.reducedMotionKey) private var appReduced = false
    @AppStorage(MagicGestureDeviceSettings.shake) private var showShake = true
    @AppStorage(MagicGestureDeviceSettings.blow) private var showBlow = true
    @AppStorage(MagicGestureDeviceSettings.sensitivity) private var sensitivityRaw="standard"
    private var sensitivity:MagicGestureSensitivity{MagicGestureSensitivity(rawValue:sensitivityRaw) ?? .standard}
    @State private var revealSource: String?
    @State private var revealReader: ThreadMagicReaderScope.Identity?
    @State private var revealed = false
    @State private var openingRequest: UUID?
    private var opening: Bool { openingRequest != nil }
    @State private var aperture: Double = 0
    @State private var swipeTravel: Double = 0
    @State private var touch: MagicVeilContact?
    @State private var touchOpacity: Double = 1
    @State private var contactReturn: UUID?
    @State private var shake: Double?
    @State private var breath: Double?
    @State private var expired = false
    @State private var ignoreTapUntil: TimeInterval = 0
    @State private var threadDragHeld = false
    private var inTime: Bool { !expired && PulseRemediationLogic.isAlive(expiresAt) }
    private var readerShown: Bool { revealPhase == .active && threadReader?.shown != false }
    private var readerCurrent: Bool { readerShown && threadReader?.stillCurrent() != false }
    private var mayUseThreadInput: (@MainActor () -> Bool)? {
        guard threadReader != nil else { return nil }
        return { readerCurrent && inTime }
    }
    private func reportInput(_ amount: Double?, isBlow: Bool) {
        guard threadReader == nil || (readerCurrent && inTime) else { return }
        if isBlow { breath = amount } else { shake = amount }
    }
    private var trackingAperture: Double {
        reduced ? 0 : max(swipeTravel, max(shake ?? 0, breath ?? 0)) * (intensity == .gentle ? 0.18 : 0.72)
    }
    private var coverHint: String {
        if opening { return "Opening…" }
        if swipeTravel >= 1 { return "Release to reveal" }
        if let shake { return shake >= 0.5 ? "A shake registered. Move back to open." : "Listening for a shake." }
        if breath != nil { return "Listening for a short breath." }
        return showSwipe ? "Swipe across or tap to read" : "Tap to read"
    }
    private var shownAperture: Double { opening ? aperture : trackingAperture }
    private func trackSwipe(_ fraction: Double) {
        // SwiftUI's button and simultaneous drag can both finish on a release.
        // An abandoned swipe must not fall through to the tap alternative.
        guard threadReader == nil || readerCurrent else { return }
        if fraction > 0 || swipeTravel > 0 { ignoreTapUntil = ProcessInfo.processInfo.systemUptime + 0.20 }
        swipeTravel = fraction
    }
    private var reduced: Bool { systemReduced || appReduced || intensity == .still }

    private func trackThreadDrag(_ pressed: Bool) {
        guard threadReader == nil || readerCurrent else { return }
        if pressed || threadDragHeld { ignoreTapUntil = ProcessInfo.processInfo.systemUptime + 0.20 }
        threadDragHeld = pressed
    }

    private func trackContact(_ next: MagicVeilContact?) {
        if let next {
            if !reduced && readerCurrent && inTime {
                contactReturn = nil; touchOpacity = 1; touch = next
            }
        } else if touch != nil && contactReturn == nil { contactReturn = UUID() }
    }

    private func clearContact() { contactReturn = nil; touch = nil; touchOpacity = 1 }

    private func reveal() {
        guard readerCurrent, inTime, !opening, !revealed else { return }
        revealSource = content
        revealReader = threadReader?.identity
        aperture = trackingAperture
        if reduced { revealed = true } else { openingRequest = UUID() }
    }

    private func resetReveal() {
        revealSource = nil
        revealReader = nil
        revealed = false
        openingRequest = nil
        aperture = 0; swipeTravel = 0; shake = nil; breath = nil; ignoreTapUntil = 0
        threadDragHeld = false
        clearContact()
    }

    var body: some View {
        if magic {
            protectedMagicContent
        } else {
            AnuxeveExplosiveReveal(content: content, mine: mine, expiresAt: expiresAt,
                                   requiresLiveRoomReader: !mine, roomReaderSession: explosiveRoomReaderSession)
                .id(content) // An edit replaces the previous letter order and gesture state.
        }
    }

    private var protectedMagicContent: some View {
        timedMagicContent
            .onChange(of: reduced) { _, value in
                if value { clearContact() }
                if value, opening, revealSource == content, revealReader == threadReader?.identity,
                   readerCurrent, inTime { revealed = true; openingRequest = nil }
            }
            .onChange(of: readerShown) { _, active in if !active { resetReveal() } }
            .onChange(of: readerCurrent) { _, active in if !active { resetReveal() } }
            .onChange(of: threadReader?.identity) { _, _ in resetReveal() }
            .onChange(of: revealPhase) { _, phase in if phase != .active { resetReveal() } }
            .onChange(of: content) { _, _ in resetReveal() }
            .onDisappear { resetReveal() }
    }

    private var timedMagicContent: some View {
        magicContent
            .task(id: contactReturn) {
                guard let request = contactReturn, !reduced else { return }
                let duration = intensity == .gentle ? 0.14 : 0.265
                withAnimation(.timingCurve(0.16, 0.72, 0.29, 1, duration: duration)) { touchOpacity = 0 }
                do { try await Task.sleep(for: .seconds(duration)) } catch { return }
                if contactReturn == request { clearContact() }
            }
            .task(id: openingRequest) {
                guard let request = openingRequest, let source = revealSource, source == content,
                      revealReader == threadReader?.identity, readerCurrent else { return }
                let duration = intensity == .gentle ? 0.16 : 0.235
                withAnimation(.timingCurve(0.2, 0.72, 0.22, 1, duration: duration)) { aperture = 1 }
                do { try await Task.sleep(for: .seconds(duration)) } catch { return }
                guard !Task.isCancelled, openingRequest == request, revealSource == source, source == content,
                      revealReader == threadReader?.identity, readerCurrent, inTime else { return }
                revealed = true; openingRequest = nil
            }
            .task(id: expiresAt) {
                expired = false
                guard let deadline = PulseRemediationLogic.expiryEpoch(expiresAt) else { return }
                while !Task.isCancelled {
                    let left = deadline - Date().timeIntervalSince1970
                    if left <= 0 { expired = true; resetReveal(); return }
                    do { try await Task.sleep(for: .seconds(min(60, left))) } catch { return }
                }
            }
    }

    private var magicContent: some View {
        VStack(alignment: .leading, spacing: 8) {
            if !inTime {
                Text("Magic message expired").font(.footnote)
            } else if threadReader != nil && !readerCurrent {
                // Unmount the armed child controls on a lost exact lease even if the local room
                // is still marked shown. Their existing onDisappear cancels motion/microphone input.
                Text("Magic message covered").font(.footnote)
            } else if !revealed || revealSource != content || revealReader != threadReader?.identity || !readerCurrent {
                magicCoverButton
                if !opening && !touchOnly { magicSensorControls }
            } else {
                Text(content).textSelection(.enabled)
                Button(action: resetReveal) {
                    Text("Cover again").font(.caption).frame(minHeight: 44).contentShape(Rectangle())
                }.buttonStyle(.plain)
            }
        }
    }

    private var threadDragAction: ((Bool) -> Void)? {
        guard preciseThread else { return nil }
        return { trackThreadDrag($0) }
    }

    private var magicCoverButton: some View {
        Button {
            if !threadDragHeld, swipeTravel == 0, ProcessInfo.processInfo.systemUptime >= ignoreTapUntil { reveal() }
        } label: {
            VStack(alignment: .leading, spacing: 5) {
                Text("Magic Gesture").font(.subheadline.weight(.semibold))
                Text(coverHint).font(.caption)
            }
            .frame(maxWidth: .infinity, minHeight: 40, alignment: .leading)
            .padding(.horizontal, 14).padding(.vertical, 12)
            .background {
                MagicVellum(contact: touch, remainder: touchOpacity, aperture: shownAperture)
                    .allowsHitTesting(false).accessibilityHidden(true)
            }
            .overlay(RoundedRectangle(cornerRadius: 12).strokeBorder(.primary.opacity(0.28)).allowsHitTesting(false))
            .contentShape(Rectangle())
        }.buttonStyle(.plain)
        .accessibilityLabel("Reveal Magic message")
        .accessibilityValue(opening ? "Opening" : swipeTravel >= 1 ? "Release to reveal" : "Covered")
        .accessibilityHint("Tap to read the message.")
        .magicRevealSwipe(enabled: showSwipe && readerShown && !opening, sensitivity: sensitivity,
                         progress: trackSwipe, contact: trackContact,
                         threadDrag: threadDragAction, reveal: reveal)
        .disabled(!readerShown || opening)
    }

    private var magicSensorControls: some View {
        Group {
            if showShake {
                AnuxeveShakeReveal(sensitivity: sensitivity, reveal: reveal, reportProgress: { reportInput($0, isBlow: false) },
                                  readerAllowsInput: mayUseThreadInput)
            }
            if showBlow {
                AnuxeveBlowReveal(reveal: reveal, reportProgress: { reportInput($0, isBlow: true) },
                                 readerAllowsInput: mayUseThreadInput)
            }
        }
        .id(content)
        .id(threadReader?.identity)
    }
}


/// The real covered surface is generated from local touch position and pace, not from text.
private struct MagicVellum: View, Animatable {
    @Environment(\.pulseRaisedContrast) private var raised
    @Environment(\.colorSchemeContrast) private var systemContrast
    let contact: MagicVeilContact?
    var remainder: Double
    var aperture: Double
    var animatableData: AnimatablePair<Double, Double> {
        get { AnimatablePair(remainder, aperture) }
        set { remainder = newValue.first; aperture = newValue.second }
    }

    var body: some View {
        Canvas { context, size in
            Self.draw(context, size: size, stronger: raised || systemContrast == .increased,
                      contact: contact, remainder: remainder, aperture: aperture)
        }.clipShape(RoundedRectangle(cornerRadius: 12))
    }

    nonisolated private static func draw(_ context: GraphicsContext, size: CGSize, stronger: Bool,
                                        contact: MagicVeilContact?, remainder: Double, aperture: Double) {
        guard size.width > 0, size.height > 0 else { return }
        let depth: Double = min(1, max(0, aperture))
        let level: Double = contact == nil ? depth : max(remainder * 0.76, depth)
        let normalized = contact?.position ?? CGPoint(x: 0.71, y: 0.51)
        let focal = CGPoint(x: size.width * normalized.x, y: size.height * normalized.y)
        let pace: CGFloat = contact?.pace ?? 0
        let spread: CGFloat = 0.23 + 0.34 * CGFloat(depth) + 0.14 * pace
        let radius: CGFloat = size.height * spread + 1
        let paper = Path(roundedRect: CGRect(origin: .zero, size: size), cornerRadius: 12)
        context.fill(paper, with: .color(Color.primary.opacity(0.045)))
        if !stronger { drawFibers(context, size: size, focal: focal, radius: radius, level: CGFloat(level)) }
        guard level > 0.008 else { return }
        drawContact(context, size: size, stronger: stronger, focal: focal, radius: radius,
                    direction: contact?.direction ?? 1, level: level)
    }

    nonisolated private static func drawFibers(_ context: GraphicsContext, size: CGSize, focal: CGPoint,
                                               radius: CGFloat, level: CGFloat) {
        for i in 0..<30 {
            let xFraction: CGFloat = 0.035 + CGFloat((i * 23 + 17) % 91) / 100
            let yFraction: CGFloat = 0.095 + CGFloat((i * 37 + 9) % 79) / 100
            let point = CGPoint(x: size.width * xFraction, y: size.height * yFraction)
            let distance = hypot(point.x - focal.x, point.y - focal.y)
            let pressure: CGFloat = min(1, max(0, 1 - distance / (radius * 1.6))) * level
            let bendDirection: CGFloat = point.y < focal.y ? -0.11 : 0.11
            let bend = size.height * bendDirection * pressure
            let reach = size.width * (0.045 + 0.055 * CGFloat((i * 3) % 7) / 7)
            let end = CGPoint(x: min(size.width * 0.96, point.x + reach), y: point.y + bend * 0.58)
            guard end.x > point.x else { continue }
            var fiber = Path()
            fiber.move(to: point)
            fiber.addQuadCurve(to: end, control: CGPoint(x: point.x + reach * 0.51, y: point.y + bend))
            let ink = Color.primary.opacity(0.047 + 0.081 * Double(pressure))
            context.stroke(fiber, with: .color(ink), lineWidth: 0.66)
        }
    }

    nonisolated private static func drawContact(_ context: GraphicsContext, size: CGSize, stronger: Bool,
                                                focal: CGPoint, radius: CGFloat, direction: CGFloat, level: Double) {
        let edge: CGFloat = min(size.width * 0.5, radius * 0.30)
        let center = CGPoint(x: min(size.width - edge, max(edge, focal.x)), y: focal.y)
        let ink: Color = stronger ? .primary : Color(red: 0.718, green: 0.478, blue: 0.373)
        let well = Path(ellipseIn: CGRect(x: center.x - radius, y: center.y - radius,
                                         width: radius * 2, height: radius * 2))
        let glowStrength: Double = stronger ? 0.21 : 0.43
        let glow = Gradient(colors: [ink.opacity(glowStrength * level * 0.46), .clear])
        context.fill(well, with: .radialGradient(glow, center: center, startRadius: 0, endRadius: radius))

        let startX = min(size.width, max(0, center.x - radius * 0.72 * direction))
        let endX = min(size.width, max(0, center.x + radius * 0.63 * direction))
        let end = CGPoint(x: endX, y: center.y - radius * 0.10)
        let control1 = CGPoint(x: center.x - direction, y: center.y - radius * 0.46)
        let control2 = CGPoint(x: center.x + radius * 0.28 * direction, y: center.y + radius * 0.33)
        var ridge = Path()
        ridge.move(to: CGPoint(x: startX, y: center.y))
        ridge.addCurve(to: end, control1: control1, control2: control2)
        let ridgeInk = ink.opacity(level * (stronger ? 0.87 : 0.53))
        let ridgeStyle = StrokeStyle(lineWidth: stronger ? 1.5 : 0.85, lineCap: .round)
        context.stroke(ridge, with: .color(ridgeInk), style: ridgeStyle)
    }
}

/// A room-scoped server projection. Hidden, failed and legacy responses
/// never fall back to an inferred last-seen or a permanent "online" label.
struct RoomPeerPresenceLabel: View {
    @ObservedObject var session: PulseSession
    let room: String
    let peer: String
    var maximumLines = 1
    @Environment(\.pulseRaisedContrast) private var stronger
    @Environment(\.scenePhase) private var phase
    @State private var text: String?

    var body: some View {
        Group {
            if phase == .active, let text {
                Text(text).font(.caption2).foregroundStyle(stronger ? PulseContrast.ink(PulseTheme.textSecondary) : PulseTheme.textSecondary)
                    .lineLimit(maximumLines).fixedSize(horizontal: false, vertical: true)
            }
        }
        .task(id: "\(session.sessionGeneration)|\(room)|\(peer)|\(phase)") {
            text = nil
            guard phase == .active, let owner=session.viewer?.id, peer != owner else { return }
            let epoch = session.sessionGeneration, api = session.api, store = session.store
            while !Task.isCancelled && session.ownsSignedRoomRead(api, generation: epoch, store: store) {
                let result = try? await api.anuxeveRoomPresence(room: room)
                guard !Task.isCancelled else { return }
                guard session.ownsSignedRoomRead(api, generation: epoch, store: store) else {
                    text = nil
                    return
                }
                text = result.flatMap { $0.peerId == peer ? $0.label : nil }
                do{try await Task.sleep(nanoseconds:10_000_000_000)}catch{return}
            }
            if !Task.isCancelled { text = nil }
        }
    }
}


enum PulseDMIdentity{
    static func firstName(_ raw:String,fallback:String)->String{
        raw.split(whereSeparator:{$0.isWhitespace}).first.map(String.init) ?? fallback
    }
}


/// The reviewed read-only channel does not modify the thread cache or expose
/// any normal thread actions. Protected objects never fall back to old media.
private struct RetainedRepliesSheet: View {
    @ObservedObject var session: PulseSession
    let roomId: String
    let rootId: String
    let visit: UUID
    @Environment(\.dismiss) private var dismiss
    @Environment(\.scenePhase) private var scenePhase
    @State private var snapshot: WireThreadPage?
    @State private var unavailable = false
    @State private var retry = 0
    @State private var selectedPhoto: WireChatMessage?
    @State private var selectedAttachment: WireChatMessage?

    var body: some View {
        NavigationStack {
            VStack(alignment: .leading, spacing: 16) {
                Text("The original message was deleted. This thread is read-only.")
                    .foregroundStyle(.secondary)
                if let selectedAttachment, scenePhase == .active, session.isForeground {
                    RetainedReplyAttachmentView(session: session, message: selectedAttachment, visit: visit)
                        .id(selectedAttachment.id)
                    Button("Back to replies") { self.selectedAttachment = nil }
                } else if let selectedPhoto, scenePhase == .active, session.isForeground {
                    RetainedReplyPhotoView(session: session, message: selectedPhoto, visit: visit)
                        .id(selectedPhoto.id)
                    Button("Back to replies") { self.selectedPhoto = nil }
                } else if scenePhase == .active, session.isForeground, let snapshot {
                    TimelineView(.periodic(from: .now, by: 1)) { time in
                        let rows = PulseRemediationLogic.isAlive(snapshot.parent.expiresAt, now: time.date)
                            ? snapshot.replies.filter { $0.deletedAt == nil && PulseRemediationLogic.isAlive($0.expiresAt, now: time.date) }
                            : []
                        if rows.isEmpty {
                            Text("No replies are available.")
                        } else {
                            ScrollView {
                                LazyVStack(alignment: .leading, spacing: 12) {
                                    ForEach(rows) { row in
                                        let plain = row.kind == "text" && row.payload == nil && row.viewOnce != true &&
                                            row.imagePath == nil && row.audioPath == nil && row.filePath == nil
                                        if row.kind == "image", row.imagePath != nil, row.viewOnce != true {
                                            Button("View protected photo") { selectedPhoto = row }
                                        } else if row.viewOnce != true,
                                                  (row.kind == "audio" && row.audioPath != nil ||
                                                   row.kind == "file" && row.filePath != nil &&
                                                    ["txt", "csv", "pdf"].contains((row.fileName ?? "").split(separator: ".").last.map { $0.lowercased() } ?? "")) {
                                            Button(row.kind == "audio" ? "Play voice message" : "Preview document") {
                                                selectedAttachment = row
                                            }
                                        } else {
                                            Text(verbatim: plain ? row.content : "Message content is unavailable in this view.")
                                                .frame(maxWidth: .infinity, alignment: .leading)
                                        }
                                    }
                                }
                            }
                        }
                    }
                } else if unavailable {
                    Text("Replies are unavailable right now.")
                    Button("Retry") { retry += 1 }
                } else {
                    ProgressView("Checking replies…")
                }
                Spacer(minLength: 0)
            }
            .padding()
            .navigationTitle("Previous replies")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar { ToolbarItem(placement: .cancellationAction) { Button("Done") { dismiss() } } }
        }
        .task(id: "\(session.sessionGeneration)|\(scenePhase)|\(session.isForeground)|\(retry)") {
            snapshot = nil
            unavailable = false
            guard scenePhase == .active, session.isForeground, let store = session.store,
                  let viewer = session.viewer else { return }
            let generation = session.sessionGeneration, client = session.api
            @MainActor func current() -> Bool {
                !Task.isCancelled && scenePhase == .active && session.isForeground &&
                    session.ownsSignedRoomRead(client, generation: generation, store: store) &&
                    session.ownsRoomReadVisit(conversationId: roomId, entryID: visit) &&
                    (try? store.isDmRetired(roomId)) == false
            }
            while current() {
                do {
                    let page = try await client.thread(rootId: rootId, userId: viewer.id, retainedOnly: true)
                    guard current() else { return }
                    guard page.parent.conversationId == roomId, page.parent.id == rootId,
                          page.parent.retainedThread == true else { unavailable = true; return }
                    snapshot = page
                    try await Task.sleep(nanoseconds: 8_000_000_000)
                    guard current() else { return }
                    snapshot = nil
                } catch {
                    guard current() else { return }
                    snapshot = nil
                    unavailable = true
                    return
                }
            }
        }
        .onChange(of: scenePhase) { _, phase in if phase != .active { snapshot = nil; selectedPhoto = nil; selectedAttachment = nil } }
        .onChange(of: session.sessionGeneration) { _, _ in snapshot = nil; dismiss() }
        .onDisappear { snapshot = nil }
    }
}


/// Photo bytes are held only inside this viewer and require a current digest
/// receipt for the same reply, retained root, room and signed account.
private struct RetainedReplyPhotoView: View {
    @ObservedObject var session: PulseSession
    let message: WireChatMessage
    let visit: UUID
    @Environment(\.scenePhase) private var scenePhase
    @State private var image: (String, UIImage)?
    @State private var displayUntil: TimeInterval = 0
    @State private var unavailable = false

    var body: some View {
        let key = "\(scenePhase)|\(session.sessionGeneration)|\(visit)|\(message.conversationId)|\(message.id)|\(message.parentId ?? "")"
        Group {
            if let image, image.0 == key, scenePhase == .active, session.isForeground,
               session.ownsRoomReadVisit(conversationId: message.conversationId, entryID: visit),
               ProcessInfo.processInfo.systemUptime < displayUntil {
                Image(uiImage: image.1).resizable().scaledToFit()
                    .accessibilityLabel("Photo from a previous reply")
            } else if unavailable {
                Text("Photo unavailable. Check your connection and room access.")
            } else {
                ProgressView("Checking photo…")
            }
        }
        .privacySensitive()
        .task(id: key) {
            image = nil; displayUntil = 0; unavailable = false
            guard let store = session.store, message.parentId != nil else { return }
            let epoch = session.sessionGeneration, client = session.api
            @MainActor func current() -> Bool {
                !Task.isCancelled && scenePhase == .active && session.isForeground &&
                    session.ownsSignedRoomRead(client, generation: epoch, store: store) &&
                    session.ownsRoomReadVisit(conversationId: message.conversationId, entryID: visit) &&
                    (try? store.isDmRetired(message.conversationId)) == false
            }
            guard current() else { return }
            defer { if image?.0 == key { image = nil; displayUntil = 0 } }
            do {
                let bytes = try await client.downloadReviewedRoomPhoto(message, unmetered: true, retained: true)
                guard current(), let source = CGImageSourceCreateWithData(bytes as CFData, nil),
                      let meta = CGImageSourceCopyPropertiesAtIndex(source, 0, nil) as? [CFString: Any],
                      let w = meta[kCGImagePropertyPixelWidth] as? Int, let h = meta[kCGImagePropertyPixelHeight] as? Int,
                      (1...8192).contains(w), (1...8192).contains(h), w * h <= 32_000_000,
                      let thumb = CGImageSourceCreateThumbnailAtIndex(source, 0, [
                          kCGImageSourceCreateThumbnailFromImageAlways: true,
                          kCGImageSourceCreateThumbnailWithTransform: true,
                          kCGImageSourceThumbnailMaxPixelSize: 2048
                      ] as CFDictionary) else { unavailable = true; return }
                let digest = SHA256.hash(data: bytes).map { String(format: "%02x", $0) }.joined()
                let decoded = UIImage(cgImage: thumb)
                while current() {
                    let requestedAt = ProcessInfo.processInfo.systemUptime
                    let deadline = try await client.confirmReviewedRoomPhoto(message, length: bytes.count, digest: digest, retained: true)
                    guard current() else { return }
                    let now = ProcessInfo.processInfo.systemUptime
                    let expiry = [deadline, message.expiresAt.flatMap(PulseFormat.date)].compactMap { $0 }.min()
                    let until = min(requestedAt + 5, now + min(5, expiry?.timeIntervalSinceNow ?? 5))
                    guard until > now else { unavailable = true; return }
                    displayUntil = until
                    image = (key, decoded)
                    try await Task.sleep(nanoseconds: UInt64((until - now) * 1_000_000_000))
                    image = nil
                }
            } catch {
                if current() { unavailable = true }
            }
        }
        .onDisappear { image = nil; displayUntil = 0 }
    }
}


/// The voice player and plain-text preview are foreground-only. Neither uses
/// a file provider, share sheet, cached download, or a generic upload URL.
private struct RetainedReplyAttachmentView: View {
    @ObservedObject var session: PulseSession
    let message: WireChatMessage
    let visit: UUID
    @Environment(\.scenePhase) private var scenePhase
    @State private var text: String?
    @State private var textUntil: TimeInterval = 0
    @State private var pdf: PulseAPIClient.RetainedReplyAttachmentData?
    @State private var status: String?
    @State private var player: AVAudioPlayer?
    @State private var interrupted = false
    @State private var playAgain = false
    @State private var presentationTicket = UUID()

    var body: some View {
        let voice = message.kind == "audio"
        let key = "\(scenePhase)|\(session.sessionGeneration)|\(visit)|\(message.conversationId)|\(message.id)|\(playAgain)"
        let visible = scenePhase == .active && session.isForeground &&
            session.ownsRoomReadVisit(conversationId: message.conversationId, entryID: visit)
        Group {
            if !visible {
                Text("Attachment hidden.")
            } else if voice && playAgain {
                Button("Play voice message") { playAgain = false }
            } else if let pdf {
                RetainedReplyPDFPreview(session: session, message: message, visit: visit, document: pdf)
            } else if let text, ProcessInfo.processInfo.systemUptime < textUntil {
                ScrollView { Text(verbatim: text).frame(maxWidth: .infinity, alignment: .leading) }
            } else if let status {
                Text(status)
            } else {
                ProgressView("Checking attachment…")
            }
        }
        .privacySensitive()
        .modifier(PulseProfileOutputProtection {
            if message.kind == "audio" {
                player?.stop()
                interrupted = true
                status = "Playback stopped."
            }
        })
        .onChange(of: scenePhase) { _, phase in
            if phase != .active {
                player?.stop()
                if voice { playAgain = true }
            }
        }
        .task(id: key) {
            let ticket = UUID()
            presentationTicket = ticket
            text = nil; textUntil = 0; pdf = nil; status = nil; interrupted = false
            guard (!voice || !playAgain), let store = session.store else { return }
            let epoch = session.sessionGeneration, client = session.api
            @MainActor func current() -> Bool {
                !Task.isCancelled && presentationTicket == ticket && !interrupted && scenePhase == .active && session.isForeground &&
                    session.ownsSignedRoomRead(client, generation: epoch, store: store) &&
                    session.ownsRoomReadVisit(conversationId: message.conversationId, entryID: visit) &&
                    (try? store.isDmRetired(message.conversationId)) == false
            }
            guard current() else { return }
            let output = voice ? PulseProfilePlaybackLease.begin(onLoss: {
                guard presentationTicket == ticket else { return }
                player?.stop()
                interrupted = true
                status = "Playback stopped."
            }) : nil
            if voice && output == nil { status = "Audio is in use."; return }
            defer {
                if presentationTicket == ticket {
                    player?.stop(); player = nil; text = nil; textUntil = 0
                }
                output?.finish()
            }
            do {
                let data = try await client.retainedReplyAttachment(message)
                guard current() else { return }
                if data.mime == "application/pdf" {
                    pdf = data
                } else if voice {
                    let audio = try AVAudioPlayer(data: data.bytes)
                    guard audio.duration.isFinite, (0.01...600).contains(audio.duration) else {
                        status = "Voice message unavailable."; return
                    }
                    player = audio
                    defer { audio.stop() }
                    while current(), output?.active == true {
                        let requestedAt = ProcessInfo.processInfo.systemUptime
                        let expiry = try await client.renewRetainedReplyAttachment(message, content: data)
                        guard current(), output?.active == true else { return }
                        let until = retainedAttachmentDeadline(requestedAt: requestedAt, server: expiry, message: message)
                        guard until > ProcessInfo.processInfo.systemUptime, audio.play() else {
                            status = "Voice message unavailable."; return
                        }
                        status = "Playing voice message…"
                        while current(), audio.isPlaying, ProcessInfo.processInfo.systemUptime < until {
                            try await Task.sleep(for: .milliseconds(60))
                        }
                        let finished = current() && !audio.isPlaying
                        audio.pause()
                        if finished { status = "Playback finished."; return }
                    }
                } else {
                    guard let document = String(data: data.bytes, encoding: .utf8) else {
                        status = "This document cannot be previewed."; return
                    }
                    while current() {
                        let requestedAt = ProcessInfo.processInfo.systemUptime
                        let expiry = try await client.renewRetainedReplyAttachment(message, content: data)
                        guard current() else { return }
                        let until = retainedAttachmentDeadline(requestedAt: requestedAt, server: expiry, message: message)
                        let remaining = until - ProcessInfo.processInfo.systemUptime
                        guard remaining > 0 else { status = "Document unavailable."; return }
                        textUntil = until
                        text = document.isEmpty ? "(Empty document)" : document
                        try await Task.sleep(for: .seconds(remaining))
                        text = nil
                    }
                }
            } catch {
                if current() { status = "Attachment access could not be confirmed." }
            }
        }
        .onDisappear {
            presentationTicket = UUID()
            player?.stop(); player = nil; text = nil; textUntil = 0; pdf = nil
        }
    }
}


/// Raster only: no embedded actions, export, external viewer or file cache.
private struct RetainedReplyPDFPreview: View {
    @ObservedObject var session: PulseSession
    let message: WireChatMessage
    let visit: UUID
    let document: PulseAPIClient.RetainedReplyAttachmentData
    @Environment(\.scenePhase) private var scenePhase
    @State private var page = 1
    @State private var pages = 0
    @State private var raster: UIImage?
    @State private var rasterUntil: TimeInterval = 0
    @State private var unavailable = false
    @State private var presentationTicket = UUID()

    var body: some View {
        VStack(spacing: 12) {
            if unavailable {
                Text("PDF preview unavailable or access could not be confirmed.")
            } else if let raster, scenePhase == .active, session.isForeground,
                      ProcessInfo.processInfo.systemUptime < rasterUntil {
                Image(uiImage: raster).resizable().scaledToFit()
                    .accessibilityLabel("PDF page \(page) of \(pages)")
            } else {
                ProgressView("Checking PDF…")
            }
            if pages > 0 && !unavailable {
                HStack {
                    Button("Previous") { raster = nil; page -= 1 }.disabled(raster == nil || page <= 1)
                    Button("Next") { raster = nil; page += 1 }.disabled(raster == nil || page >= pages)
                }
            }
        }
        .privacySensitive()
        .task(id: "\(page)|\(session.sessionGeneration)|\(scenePhase)") {
            raster = nil; unavailable = false
            let ticket = UUID()
            presentationTicket = ticket
            guard let store = session.store else { return }
            let epoch = session.sessionGeneration, client = session.api, selected = page
            @MainActor func current() -> Bool {
                !Task.isCancelled && presentationTicket == ticket && selected == page &&
                    scenePhase == .active && session.isForeground &&
                    session.ownsSignedRoomRead(client, generation: epoch, store: store) &&
                    session.ownsRoomReadVisit(conversationId: message.conversationId, entryID: visit) &&
                    (try? store.isDmRetired(message.conversationId)) == false
            }
            guard current() else { return }
            defer { if presentationTicket == ticket { raster = nil } }
            do {
                _ = try await client.renewRetainedReplyAttachment(message, content: document)
                guard current() else { return }
                let input = document.bytes
                let task = Task.detached(priority: .userInitiated) {
                    try drawRetainedReplyPDF(input, page: selected)
                }
                let rendered = try await withTaskCancellationHandler {
                    try await task.value
                } onCancel: {
                    task.cancel()
                }
                guard current(), let image = UIImage(data: rendered.raster) else { return }
                while current() {
                    let requestedAt = ProcessInfo.processInfo.systemUptime
                    let expiry = try await client.renewRetainedReplyAttachment(message, content: document)
                    guard current() else { return }
                    let until = retainedAttachmentDeadline(requestedAt: requestedAt, server: expiry, message: message)
                    let remaining = until - ProcessInfo.processInfo.systemUptime
                    guard remaining > 0 else { throw CocoaError(.fileReadNoPermission) }
                    pages = rendered.pages
                    rasterUntil = until
                    raster = image
                    try await Task.sleep(for: .seconds(remaining))
                    raster = nil
                }
            } catch {
                if current() { unavailable = true }
            }
        }
        .onDisappear { presentationTicket = UUID(); raster = nil }
    }
}

private func retainedAttachmentDeadline(requestedAt: TimeInterval, server: Date?, message: WireChatMessage) -> TimeInterval {
    let now = ProcessInfo.processInfo.systemUptime
    let wall = [server, message.expiresAt.flatMap(PulseFormat.date)].compactMap { $0 }.min()
    return min(requestedAt + 5, now + max(0, min(5, wall?.timeIntervalSinceNow ?? 5)))
}


nonisolated private func drawRetainedReplyPDF(_ input: Data, page index: Int) throws -> (pages: Int, raster: Data) {
    let invalid = CocoaError(.fileReadCorruptFile)
    try Task.checkCancellation()
    guard (5...4_194_304).contains(input.count), input.starts(with: "%PDF-".utf8),
          let provider = CGDataProvider(data: input as CFData), let pdf = CGPDFDocument(provider),
          !pdf.isEncrypted, (1...100).contains(pdf.numberOfPages), (1...pdf.numberOfPages).contains(index),
          let page = pdf.page(at: index) else { throw invalid }
    let crop = page.getBoxRect(.cropBox)
    guard crop.width.isFinite, crop.height.isFinite, crop.minX.isFinite, crop.minY.isFinite,
          (1...20_000).contains(crop.width), (1...20_000).contains(crop.height) else { throw invalid }
    let rotated = page.rotationAngle % 180 != 0
    let w = rotated ? crop.height : crop.width
    let h = rotated ? crop.width : crop.height
    let scale = min(2, 1440 / max(w, h))
    let width = max(1, min(1440, Int(w * scale)))
    let height = max(1, min(1440, Int(h * scale)))
    let space = CGColorSpaceCreateDeviceRGB()
    guard let canvas = CGContext(data: nil, width: width, height: height, bitsPerComponent: 8, bytesPerRow: 0,
                                 space: space, bitmapInfo: CGImageAlphaInfo.noneSkipLast.rawValue) else { throw invalid }
    let rect = CGRect(x: 0, y: 0, width: CGFloat(width), height: CGFloat(height))
    canvas.setFillColor(red: 1, green: 1, blue: 1, alpha: 1)
    canvas.fill(rect)
    canvas.clip(to: rect)
    canvas.concatenate(page.getDrawingTransform(.cropBox, rect: rect, rotate: 0, preserveAspectRatio: true))
    canvas.drawPDFPage(page)
    try Task.checkCancellation()
    let bytes = NSMutableData()
    guard let image = canvas.makeImage(),
          let destination = CGImageDestinationCreateWithData(bytes as CFMutableData, UTType.jpeg.identifier as CFString, 1, nil) else { throw invalid }
    CGImageDestinationAddImage(destination, image, [kCGImageDestinationLossyCompressionQuality: 0.85] as CFDictionary)
    guard CGImageDestinationFinalize(destination), (1...1_500_000).contains(bytes.length) else { throw invalid }
    return (pdf.numberOfPages, bytes as Data)
}


/// Uses the actual receiving controls on a checked draft, without inventing a
/// message, recording a receipt or attaching any microphone/motion listeners.
@MainActor
struct TryDraftInteraction: View {
    @ObservedObject var session: PulseSession
    let treatment: ArmedInteraction
    let text: String
    let owns: () -> Bool
    @Environment(\.scenePhase) private var phase
    @State private var open = false

    private var current: Bool {
        phase == .active && session.isForeground && session.ready && owns()
    }

    var body: some View {
        Button {
            if current { open = true }
        } label: {
            Label("Try " + treatment.title, systemImage: treatment.symbol)
                .font(.subheadline.weight(.medium)).frame(minHeight: 44)
        }
        .buttonStyle(.borderless)
        .sheet(isPresented: $open) {
            NavigationStack {
                ScrollView {
                    VStack(alignment: .leading, spacing: 16) {
                        Text("Draft preview · not sent").font(.footnote).foregroundStyle(.secondary)
                        if current {
                            switch treatment {
                            case .explosive:
                                AnuxeveExplosiveReveal(content: text, mine: false, expiresAt: nil)
                            case .magic:
                                Text("Touch only here. No microphone or motion input.")
                                    .font(.footnote).foregroundStyle(.secondary)
                                AnuxeveInteractiveMessage(content: text, magic: true, mine: false, touchOnly: true)
                            case .whisperline:
                                AnuxeveWhisperlineView(content: text, mine: false, expiresAt: nil)
                            case .soundword:
                                EmptyView() // SoundWord keeps the inline audition instead.
                            }
                        }
                    }
                    .frame(maxWidth: .infinity, alignment: .leading)
                    .padding().privacySensitive()
                }
                .navigationTitle(treatment.title)
                .navigationBarTitleDisplayMode(.inline)
                .toolbar {
                    ToolbarItem(placement: .confirmationAction) {
                        Button("Back to draft") { open = false }
                    }
                }
            }
            .presentationDetents([.large])
        }
        .onChange(of: current) { _, valid in if !valid { open = false } }
    }
}

/// The chooser never sends through a tap on the animated artwork. The surrounding
/// room or thread keeps the signed destination and rechecks it at the explicit Send.
struct ExplosiveEmojiSelection: View {
    var onSend: (String) -> Void
    @Environment(\.scenePhase) private var phase
    @State private var choice: String?

    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            Text("Choose an emoji to try it before sending.").font(.footnote).foregroundStyle(.secondary)
            LazyVGrid(columns: [GridItem(.adaptive(minimum: 48), spacing: 8)], spacing: 8) {
                ForEach(PulseEmojiBurstStyle.popEmoji, id: \.self) { emoji in
                    Button { choice = emoji } label: {
                        Text(emoji).font(.title2).frame(maxWidth: .infinity, minHeight: 48)
                            .background(.thinMaterial, in: RoundedRectangle(cornerRadius: 10))
                            .overlay { if choice == emoji { RoundedRectangle(cornerRadius: 10).stroke(Color.accentColor, lineWidth: 2) } }
                    }
                    .buttonStyle(.borderless)
                    .accessibilityLabel("Try explosive " + emoji)
                    .accessibilityAddTraits(choice == emoji ? .isSelected : [])
                }
            }
            if phase == .active, let emoji = choice {
                ExplosiveEmojiBubble(emoji: emoji, expiresAt: nil).id(emoji)
                ViewThatFits(in: .horizontal) {
                    HStack { actions(emoji) }
                    VStack(alignment: .leading) { actions(emoji) }
                }
            }
        }
        .onChange(of: phase) { _, value in if value != .active { choice = nil } }
    }

    @ViewBuilder private func actions(_ emoji: String) -> some View {
        Button {
            guard phase == .active, choice == emoji else { return }
            choice = nil
            onSend(emoji)
        } label: { Text("Send " + emoji).frame(minHeight: 44) }
            .buttonStyle(.borderless)
        Button { choice = nil } label: { Text("Cancel").frame(minHeight: 44) }
            .buttonStyle(.borderless)
    }
}
