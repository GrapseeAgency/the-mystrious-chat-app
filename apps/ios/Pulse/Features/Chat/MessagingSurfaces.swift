import SwiftUI
import CoreLocation

// REM-B P2/P3 - messaging-flow surfaces (web parity, native sheets):
//   • ScheduleSheet         - F-MS-18 delayed send (30 s – 30 d window)
//   • ScheduledManagerSheet - F-MS-18 list + cancel pending rows
//   • ReactionPickerSheet   - F-MS-08 the 7 reaction ids as glyph tiles
//   • WhoReactedSheet       - F-MS-08 long-press chip → who-reacted list
//   • StickerPickerSheet    - F-MS-24 the 5 stamp packs (kind "sticker",
//                             payload value = stamp id)
//   • SlashPaletteView      - F-MS-22 '/'-trigger palette above the composer
// R1-W2B additions:
//   • LocationShareSheet    - F-MD-07 CoreLocation fix → kind "location" pin
//   • QuickPhrasesSheet     - F-MS-29 quick-phrase CRUD (rail manage surface)

/// F-MS-18 - arm a delayed send. The server enforces 30 s minimum and a
/// 30-day horizon; the presets mirror the web schedule sheet.
struct ScheduleSheet: View {
    @Environment(\.dismiss) private var dismiss
    @Environment(\.pulseBotanicalTheme) private var botanicalTheme
    @Environment(\.colorScheme) private var systemScheme

    private var seasonal: Bool { botanicalTheme.seasonalAppearance != nil }
    private var rowBackground: Color? { seasonal ? PulseTheme.emberChrome : nil }
    private var selectedInk: Color { seasonal ? PulseTheme.emberGlowTop : PulseTheme.accent }
    @State private var mode: Mode = .preset
    @State private var presetIndex = 0
    @State private var presetDates = PulseScheduledChip.presetDates()
    @State private var calendar = Calendar.current
    @State private var attemptedDate: Date?
    @StateObject private var operations = PulseRoomOperations()
    @State private var customDate = Date().addingTimeInterval(3_600)
    @State private var customTime = Date().addingTimeInterval(3_600)

    enum Mode: String, CaseIterable { case preset = "Presets", custom = "Custom" }

    static let presets: [(label: String, seconds: Double)] = [
        ("In 1 hour", 3_600),
        ("Tomorrow 9:00", -1),
        ("In 1 week", 7 * 86_400),
    ]

    /// Stable for this presentation, including retries after an uncertain response.
    private var resolvedDate: Date? {
        switch mode {
        case .preset:
            return presetDates[presetIndex]
        case .custom:
            var components = calendar.dateComponents([.year, .month, .day], from: customDate)
            let time = calendar.dateComponents([.hour, .minute], from: customTime)
            components.hour = time.hour
            components.minute = time.minute
            return calendar.date(from: components)
        }
    }

    var body: some View {
        NavigationStack {
            Form {
                Section("Send later") {
                    Picker("Mode", selection: $mode) {
                        ForEach(Mode.allCases, id: \.self) { Text($0.rawValue).tag($0) }
                    }
                    .pickerStyle(.segmented)
                    .listRowBackground(rowBackground)
                    if mode == .preset {
                        ForEach(Array(Self.presets.enumerated()), id: \.offset) { index, preset in
                            Button {
                                presetIndex = index
                            } label: {
                                HStack {
                                    Text(preset.label).foregroundStyle(.primary)
                                    Spacer()
                                    if presetIndex == index {
                                        Image(systemName: "checkmark").foregroundStyle(selectedInk).accessibilityHidden(true)
                                    }
                                }
                            }
                            .accessibilityAddTraits(presetIndex == index ? .isSelected : [])
                            .listRowBackground(rowBackground)
                        }
                    } else {
                        DatePicker("Date", selection: $customDate, displayedComponents: .date)
                            .listRowBackground(rowBackground)
                        DatePicker("Time", selection: $customTime, displayedComponents: .hourAndMinute)
                            .listRowBackground(rowBackground)
                    }
                }
                if let when = resolvedDate {
                    Section {
                        LabeledContent("Will send at", value: PulseFormat.dayLabel(isoOf(when)) + " " + PulseFormat.clockTime(isoOf(when)))
                            .listRowBackground(rowBackground)
                    } footer: {
                        Text("Between 30 seconds and 30 days from now. Cancel any time from the banner.")
                    }
                }
            }
            .scrollContentBackground(seasonal ? .hidden : .automatic)
            .scheduleSeasonalBackdrop(seasonal)
            .disabled(!operations.pending.isEmpty)
            .navigationTitle("Schedule message")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .cancellationAction) {
                    Button("Cancel") { dismiss() }
                }
                ToolbarItem(placement: .topBarTrailing) {
                    Button(operations.pending.isEmpty ? "Schedule" : "Scheduling…") { submit() }
                        .font(.subheadline.weight(.semibold))
                        .disabled(!isInServerWindow || !operations.pending.isEmpty)
                }
            }
        }
        .environment(\.colorScheme, seasonal ? .dark : systemScheme)
        .tint(selectedInk)
        .presentationDetents([.medium])
        .presentationDragIndicator(.visible)
        .onDisappear { operations.stop() }
    }

    private var isInServerWindow: Bool {
        guard let when = resolvedDate else { return false }
        let seconds = when.timeIntervalSinceNow
        return attemptedDate == when || (seconds >= 30 && seconds <= 30 * 24 * 3_600)
    }

    private func isoOf(_ date: Date) -> String {
        Self.isoFormatter.string(from: date)
    }

    /// Server-side parseIsoDate accepts standard ISO-8601; mirrors the
    /// outbox clock's fractional-seconds shape.
    static let isoFormatter: ISO8601DateFormatter = {
        let formatter = ISO8601DateFormatter()
        formatter.formatOptions = [.withInternetDateTime, .withFractionalSeconds]
        return formatter
    }()

    private func submit() {
        guard let when = resolvedDate, isInServerWindow, operations.pending.isEmpty else { return }
        attemptedDate = when
        operations.run(key: "schedule", operation: { await onSchedule(when) }, onSuccess: { dismiss() })
    }

    var onSchedule: (Date) async -> Bool = { _ in false }
}

/// F-MS-18 - the sender's pending scheduled rows with cancel (GET/POST
/// conversations/{id}/scheduled + DELETE /api/scheduled/{id}).
struct ScheduledManagerSheet: View {
    let conversationId: String
    @ObservedObject var session: PulseSession

    @Environment(\.dismiss) private var dismiss
    @Environment(\.pulseBotanicalTheme) private var botanicalTheme
    @Environment(\.colorScheme) private var systemScheme

    private var seasonal: Bool { botanicalTheme.seasonalAppearance != nil }
    private var rowBackground: Color? { seasonal ? PulseTheme.emberChrome : nil }
    private var selectedInk: Color { seasonal ? PulseTheme.emberGlowTop : PulseTheme.accent }
    @State private var items: [WireScheduledItem] = []
    @State private var loading = true
    @State private var busy = false
    @State private var loadError: String?
    @State private var request = UUID()

    var body: some View {
        NavigationStack {
            List {
                if let loadError {
                    Button { Task { await load() } } label: {
                        Label("\(loadError) Retry", systemImage: "arrow.clockwise")
                    }
                    .listRowBackground(rowBackground)
                }
                if loading && items.isEmpty {
                    ProgressView("Loading scheduled messages")
                        .frame(maxWidth: .infinity)
                        .padding(.vertical, 20)
                        .listRowBackground(rowBackground)
                }
                ForEach(items) { item in
                    VStack(alignment: .leading, spacing: 4) {
                        Text(item.content.isEmpty ? "(empty message)" : item.content)
                            .font(.subheadline)
                            .lineLimit(3)
                        HStack(spacing: 6) {
                            if item.cancelledAt != nil {
                                Label(refusalLabel(item.cancelledReason), systemImage: "xmark.octagon.fill")
                                    .font(.caption2.weight(.semibold))
                                    .foregroundStyle(.red)
                            } else {
                                Image(systemName: "clock")
                                    .font(.caption2)
                                    .foregroundStyle(seasonal ? selectedInk : PulseTheme.amber)
                                Text(PulseFormat.dayLabel(item.scheduledAt) + " " + PulseFormat.clockTime(item.scheduledAt))
                                    .font(.caption2)
                                    .foregroundStyle(.secondary)
                            }
                        }
                    }
                    .padding(.vertical, 2)
                    .listRowBackground(rowBackground)
                    .swipeActions(edge: .trailing, allowsFullSwipe: true) {
                        Button(role: .destructive) {
                            cancel(item)
                        } label: {
                            Label("Cancel", systemImage: "trash")
                        }
                    }
                }
            }
            .disabled(busy)
            .listStyle(.insetGrouped)
            .overlay {
                if !loading && items.isEmpty && loadError == nil {
                    ContentUnavailableCompat(title: "Nothing scheduled", systemImage: "hourglass", note: "Arm a delayed send from the composer banner.")
                }
            }
            .scrollContentBackground(seasonal ? .hidden : .automatic)
            .scheduleSeasonalBackdrop(seasonal)
            .navigationTitle("Scheduled messages")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .cancellationAction) {
                    Button("Close") { dismiss() }
                }
            }
            .refreshable { await load() }
            .task(id: session.sessionGeneration) { items = []; busy = false; await load() }
            .onDisappear { request = UUID() }
        }
        .environment(\.colorScheme, seasonal ? .dark : systemScheme)
        .tint(selectedInk)
        .presentationDetents([.medium, .large])
    }

    private func load() async {
        guard !busy else { return }
        let epoch = session.sessionGeneration, api = session.api, store = session.store, ticket = UUID()
        request = ticket; loading = true
        do {
            let rows = try await api.scheduledMessages(conversationId: conversationId) {
                session.ownsSignedRoomRead(api, generation: epoch, store: store) && request == ticket
            }
            guard !Task.isCancelled, session.ownsSignedRoomRead(api, generation: epoch, store: store), request == ticket else { return }
            items = rows; loading = false; loadError = nil
        } catch {
            guard !Task.isCancelled, session.ownsSignedRoomRead(api, generation: epoch, store: store), request == ticket else { return }
            if let failure = error as? PulseAPIClient.Failure, [.auth, .forbidden, .notFound].contains(failure.kind) { items = [] }
            loading = false; loadError = RoomViewModel.describe(error)
        }
    }

    private func refusalLabel(_ reason: String?) -> String {
        switch reason {
        case "blocked": return "Not sent — blocked"
        case "not_member": return "Not sent — no longer a member"
        case "announcement_only": return "Not sent — only admins can post"
        case "conversation_missing": return "Not sent — chat unavailable"
        default: return "Dispatch refused"
        }
    }

    private func cancel(_ item: WireScheduledItem) {
        guard !busy else { return }
        let epoch = session.sessionGeneration, ticket = UUID()
        request = ticket; busy = true; loading = false
        Task {
            defer { if session.sessionGeneration == epoch && request == ticket { busy = false } }
            do {
                guard !Task.isCancelled, session.sessionGeneration == epoch, request == ticket else { return }
                try await session.cancelScheduled(item.id)
                guard !Task.isCancelled, session.sessionGeneration == epoch, request == ticket else { return }
                withAnimation { items.removeAll { $0.id == item.id } }
                PulseHaptics.tap()
            } catch {
                guard !Task.isCancelled, session.sessionGeneration == epoch, request == ticket else { return }
                session.toasts.show(RoomViewModel.describe(error))
            }
        }
    }
}

private extension View {
    /// Apply only to authored schedule surfaces. Date/time pickers retain native behavior.
    func scheduleSeasonalBackdrop(_ enabled: Bool) -> some View {
        background {
            if enabled { PulseSeasonalBackdrop().ignoresSafeArea() }
        }
    }
}

/// F-MS-08 - the reaction picker (R19-b): the 7 REACTION_IDS as designed
/// glyph tiles (SF Symbols on the accent), values are STABLE IDS - the
/// react POST body key keeps its historical name, the value domain is ids.
struct ReactionPickerSheet: View {
    let onPick: (PulseReactionId) -> Void

    @Environment(\.dismiss) private var dismiss
    @Environment(\.pulseBotanicalTheme) private var botanicalTheme

    private var seasonal: Bool { botanicalTheme.seasonalAppearance != nil }
    private var accent: Color { seasonal ? PulseTheme.emberGlowTop : PulseTheme.accent }

    var body: some View {
        VStack(spacing: 12) {
            Capsule()
                .fill(Color.secondary.opacity(0.4))
                .frame(width: 36, height: 4)
                .padding(.top, 8)
            Text("React")
                .font(.caption.weight(.semibold))
                .foregroundStyle(.secondary)
            LazyVGrid(columns: [GridItem(.adaptive(minimum: 44, maximum: 48), spacing: 4)], spacing: 4) {
                ForEach(PulseReactionId.allCases, id: \.self) { reaction in
                    Button {
                        PulseHaptics.tap()
                        onPick(reaction)
                        dismiss()
                    } label: {
                        Image(systemName: reaction.symbolName)
                            .font(.system(size: 17, weight: .medium))
                            .foregroundStyle(accent)
                            .frame(width: 44, height: 44)
                            .background(Circle().fill(accent.opacity(0.14)))
                    }
                    .buttonStyle(PulseButtonStyle())
                    .accessibilityLabel("React with \(reaction.label)")
                }
            }
            .padding(.horizontal, 12)
            .padding(.bottom, 18)
        }
        .frame(maxWidth: .infinity, maxHeight: .infinity)
        .modifier(PulseBotanicalPanelChrome())
        .presentationDetents([.height(200), .medium])
    }
}

/// F-MS-08 - who-reacted drawer: per-member list for one reaction group +
/// the toggle action (web reactionInfo drawer parity). The group key keeps
/// its historical name; the value domain is ids - render + send normalize
/// through the registry (R19-b).
struct WhoReactedSheet: View {
    let message: WireChatMessage
    let emoji: String
    let members: [WireConversationMember]
    let viewerId: String?
    @ObservedObject var session: PulseSession
    let onReact: (Bool) async throws -> Void
    var onClosed: () -> Void = {}
    @State private var updating = false
    @State private var errorText: String?
    @State private var actionTask: Task<Void, Never>?

    @Environment(\.dismiss) private var dismiss
    @Environment(\.pulseBotanicalTheme) private var botanicalTheme

    private var seasonal: Bool { botanicalTheme.seasonalAppearance != nil }
    private var accent: Color { seasonal ? PulseTheme.emberGlowTop : PulseTheme.accent }
    private var onAccent: Color { seasonal ? PulseTheme.emberChrome : PulseTheme.onAccent }

    private var reaction: PulseReactionId { PulseReactionId.normalize(emoji) }

    private var group: WireReactionGroup? {
        PulseReactionId.groups(message.reactions).first { $0.emoji == reaction.rawValue }
    }
    private var iReacted: Bool {
        group?.userIds.contains(viewerId ?? "") == true
    }

    var body: some View {
        VStack(spacing: 10) {
            HStack(spacing: 6) {
                Image(systemName: reaction.symbolName)
                    .font(.system(size: 15, weight: .medium))
                    .foregroundStyle(accent)
                Text(group?.count == 1 ? "1 reaction" : "\(group?.count ?? 0) reactions")
                    .font(.subheadline.weight(.bold))
            }
            .padding(.top, 14)
            List {
                ForEach(group?.userIds ?? [], id: \.self) { userId in
                    let member = members.first { $0.id == userId }
                    HStack(spacing: 12) {
                        RowAvatar(name: member?.name ?? "Unknown", colorName: member?.color, photoPath: member?.avatar, size: 34)
                        Text(member?.name ?? "Unknown")
                            .font(.subheadline.weight(.medium))
                        if userId == viewerId {
                            Text("(you)").font(.caption).foregroundStyle(.secondary)
                        }
                    }
                    .padding(.vertical, 1)
                    .listRowBackground(seasonal ? AnyView(PulseTheme.emberChrome) : nil)
                }
            }
            .listStyle(.plain)
            .scrollContentBackground(seasonal ? .hidden : .automatic)
            if let errorText {
                Text(errorText).font(.caption).foregroundStyle(.red).padding(.horizontal, 14)
            }
            Button {
                guard !updating, let viewerId, session.viewer?.id == viewerId else { return }
                let epoch = session.sessionGeneration, present = !iReacted
                updating = true; errorText = nil
                PulseHaptics.tap()
                actionTask = Task { @MainActor in
                    defer { updating = false }
                    do {
                        guard session.sessionGeneration == epoch else { return }
                        try await onReact(present)
                        guard !Task.isCancelled, session.sessionGeneration == epoch else { return }
                        dismiss()
                    } catch is CancellationError { return } catch {
                        guard !Task.isCancelled, session.sessionGeneration == epoch else { return }
                        errorText = RoomViewModel.describe(error)
                    }
                }
            } label: {
                HStack(spacing: 6) {
                    Image(systemName: reaction.symbolName)
                        .font(.system(size: 14, weight: .medium))
                    Text(updating ? "Updating…" : (iReacted ? "Remove your reaction" : "React with \(reaction.label)"))
                        .font(.subheadline.weight(.bold))
                }
                .frame(maxWidth: .infinity, minHeight: 44)
                .background(RoundedRectangle(cornerRadius: 14).fill(accent))
                .foregroundStyle(onAccent)
            }
            .buttonStyle(PulseButtonStyle())
            .disabled(viewerId == nil || updating)
            .padding(.horizontal, 14)
            .padding(.bottom, 14)
        }
        .scheduleSeasonalBackdrop(seasonal)
        .presentationDetents([.medium, .large])
        .onChange(of: session.sessionGeneration) { _ in actionTask?.cancel(); dismiss() }
        .onDisappear { actionTask?.cancel(); onClosed() }
    }
}

/// F-MS-24 - the stamp picker (R19-b): the web's 5 STAMP_PACKS verbatim
/// (Signal / Celebrate / Create / Nature / Marks). Picking posts kind
/// "sticker" with payload { emoji, pack } - the payload key keeps its
/// historical name, the VALUE is the stamp id. Tiles render the stamp's
/// SF Symbol large on the pack gradient; recents keep their AppStorage
/// key and normalize legacy values through the registry on render.
struct StickerPickerSheet: View {
    let destination: String
    let onPick: (_ emoji: String, _ pack: String) -> Bool

    @Environment(\.dismiss) private var dismiss
    @Environment(\.pulseBotanicalTheme) private var botanicalTheme
    @Environment(\.colorScheme) private var systemScheme

    private var seasonal: Bool { botanicalTheme.seasonalAppearance != nil }
    private var accent: Color { seasonal ? PulseTheme.emberGlowTop : PulseTheme.accent }
    @AppStorage("pulse.sticker-recents.v1") private var recentsRaw = ""
    @State private var packIndex = 0
    @State private var acknowledged = false
    @State private var queueIssue = false

    var body: some View {
        VStack(spacing: 10) {
            Capsule()
                .fill(seasonal ? PulseTheme.hairlineStrong : Color.secondary.opacity(0.4))
                .frame(width: 36, height: 4)
                .padding(.top, 8)
            if !recents.isEmpty {
                VStack(alignment: .leading, spacing: 4) {
                    Text("RECENT")
                        .font(.caption2.weight(.bold))
                        .foregroundStyle(.secondary)
                        .padding(.horizontal, 12)
                    ScrollView(.horizontal, showsIndicators: false) {
                        HStack(spacing: 8) {
                            ForEach(recents, id: \.self) { pick in
                                tile(PulseStampId.normalize(pick.emoji), packName: pick.pack, size: 44)
                            }
                        }
                        .padding(.horizontal, 12)
                    }
                }
            }
            ScrollView(.horizontal, showsIndicators: false) {
                HStack(spacing: 6) {
                    ForEach(Array(PulseRemediationLogic.stampPacks.enumerated()), id: \.offset) { index, pack in
                    Button {
                        PulseHaptics.tap()
                        packIndex = index
                    } label: {
                        Label(pack.name, systemImage: pack.badge)
                            .font(.subheadline.weight(.semibold))
                            .foregroundStyle(index == packIndex ? (seasonal ? PulseTheme.emberChrome : PulseTheme.onAccent) : Color.primary)
                            .padding(.horizontal, 12)
                            .frame(minHeight: 44)
                            .background(
                                Capsule().fill(index == packIndex ? accent : (seasonal ? PulseTheme.emberBubbleIncoming : PulseTheme.glassFill)),
                            )
                            .overlay(Capsule().strokeBorder(PulseTheme.hairlineStrong, lineWidth: 1))
                    }
                    .buttonStyle(PulseButtonStyle())
                    .accessibilityLabel("\(pack.name) pack")
                    .accessibilityAddTraits(index == packIndex ? [.isSelected] : [])
                }
                }
                .padding(.horizontal, 12)
            }
            let active = PulseRemediationLogic.stampPacks[packIndex]
            ScrollView {
                LazyVGrid(columns: [GridItem(.adaptive(minimum: 76, maximum: 128), spacing: 10)], spacing: 10) {
                    ForEach(active.items, id: \.self) { stamp in
                        tile(stamp, packName: active.name, size: 78)
                    }
                }
                .padding(.horizontal, 14)
                .padding(.bottom, 16)
            }
            Text(queueIssue ? "Stamp not queued. Close this picker and check the original chat."
                            : "Send a stamp to \(destination)")
                .font(.footnote)
                .foregroundStyle(.primary)
                .multilineTextAlignment(.center)
                .padding(.horizontal, 12)
                .padding(.bottom, 8)
        }
        .background {
            if seasonal { PulseSeasonalBackdrop().ignoresSafeArea() }
        }
        .environment(\.colorScheme, seasonal ? .dark : systemScheme)
        .presentationDetents([.medium, .large])
    }

    /// Hashable feeds the ForEach(id: \.self) recents row.
    struct RecentPick: Codable, Hashable {
        let emoji: String
        let pack: String
    }

    private var recents: [RecentPick] {
        guard let data = recentsRaw.data(using: .utf8),
              let picks = try? JSONDecoder().decode([RecentPick].self, from: data) else { return [] }
        return Array(picks.prefix(12))
    }

    private func remember(_ stamp: PulseStampId, pack: String) {
        var picks = recents.filter { $0.emoji != stamp.rawValue || $0.pack != pack }
        picks.insert(RecentPick(emoji: stamp.rawValue, pack: pack), at: 0)
        if picks.count > 12 { picks = Array(picks.prefix(12)) }
        recentsRaw = String(data: (try? JSONEncoder().encode(picks)) ?? Data(), encoding: .utf8) ?? ""
    }

    /// One stamp tile - large SF Symbol on the pack gradient
    /// (web StampTile: rounded-2xl gradient card, white glyph).
    private func tile(_ stamp: PulseStampId, packName: String, size: CGFloat) -> some View {
        let pack = PulseRemediationLogic.stampGradientPack(named: packName)
        return Button {
            guard !acknowledged, !queueIssue else { return }
            guard onPick(stamp.rawValue, pack.name) else { queueIssue = true; return }
            acknowledged = true
            remember(stamp, pack: pack.name)
            PulseHaptics.tap()
            dismiss()
        } label: {
            ChatStampArtwork(stamp: stamp, size: size * 0.76)
                .frame(width: size, height: size)
                .background(seasonal ? Color.white.opacity(0.08) : PulseSoftSurface.control,
                            in: RoundedRectangle(cornerRadius: 16, style: .continuous))
                .contentShape(RoundedRectangle(cornerRadius: 16))
        }
        .buttonStyle(PulseButtonStyle())
        .disabled(acknowledged || queueIssue)
        .accessibilityLabel("Send the \(stamp.label) stamp from \(pack.name)")
    }
}

/// F-MS-22 - the '/'-triggered command palette (web slash-palette.tsx
/// PULSE_SLASH_COMMANDS verbatim, fuzzy filter + tap to run - R3-A wires it
/// into the live composer: draft starts with '/' → palette; pick routes the
/// outcome machine). Rendered right above the composer.
struct SlashPaletteView: View {
    let draft: String
    let onPick: (PulseRemediationLogic.SlashCommand) -> Void

    /// Web SlashPalette.matches parity: fuzzyMatch over "cmd args help",
    /// ordered as the command table itself (no re-ranking), every match
    /// rendered inside a bounded scroll (web max-h-64 ≈ 256pt).
    private var candidates: [PulseRemediationLogic.SlashCommand] {
        let token = draft.trimmingCharacters(in: .whitespacesAndNewlines)
        guard token.hasPrefix("/"), token.count >= 2 else { return [] }
        return PulseRemediationLogic.slashCommands.filter { command in
            let haystack = "\(command.cmd) \(command.args) \(command.help)"
            return PulseRemediationLogic.slashFuzzyMatch(haystack: haystack, needle: token)
        }
    }

    var body: some View {
        if !candidates.isEmpty {
            VStack(spacing: 0) {
                ScrollView {
                    VStack(alignment: .leading, spacing: 0) {
                        ForEach(Array(candidates.enumerated()), id: \.element.id) { index, command in
                            Button {
                                PulseHaptics.tap()
                                onPick(command)
                            } label: {
                                HStack(spacing: 10) {
                                    Text(command.cmd)
                                        .font(.system(size: 13.5, weight: .bold, design: .monospaced))
                                        .foregroundStyle(PulseTheme.emerald)
                                    if !command.args.isEmpty {
                                        Text(command.args)
                                            .font(.system(size: 12, weight: .medium, design: .monospaced))
                                            .foregroundStyle(.secondary)
                                    }
                                    Spacer()
                                    Text(command.help)
                                        .font(.caption)
                                        .foregroundStyle(.secondary)
                                        .lineLimit(1)
                                }
                                .padding(.horizontal, 12)
                                .padding(.vertical, 8)
                                .contentShape(Rectangle())
                            }
                            .buttonStyle(.plain)
                            .background(index == 0 ? PulseTheme.emerald500.opacity(0.10) : Color.clear)
                            .accessibilityLabel("\(command.cmd) - \(command.help)")
                        }
                    }
                }
                .frame(maxHeight: 256)
                Text("tap a command to run it · clear the draft to dismiss")
                    .font(.system(size: 9.5, weight: .medium))
                    .foregroundStyle(.secondary)
                    .frame(maxWidth: .infinity, alignment: .leading)
                    .padding(.horizontal, 12)
                    .padding(.vertical, 5)
                    .overlay(alignment: .top) {
                        Rectangle().fill(PulseTheme.hairlineSoft).frame(height: 1)
                    }
            }
            .background(RoundedRectangle(cornerRadius: 14, style: .continuous).fill(.regularMaterial))
            .overlay(RoundedRectangle(cornerRadius: 14, style: .continuous).strokeBorder(PulseTheme.hairlineStrong, lineWidth: 1))
            .shadow(color: .black.opacity(0.10), radius: 12, y: 4)
            .padding(.horizontal, 12)
            .padding(.bottom, 4)
            .accessibilityLabel("Slash commands")
        }
    }
}

// MARK: - R1-W2B F-MD-07 - location share

/// Device-only consent: no coordinate, account preference or backup copy.
enum ChatLocationPrivacy {
    static let changed = Notification.Name("AnuxeveChatLocationConsentChanged")
    private static let key = "chat.location.allowed.v1"
    static var allowed: Bool { PulseKeychain.shared.load(account: key) == Data([1]) }

    @discardableResult
    static func setAllowed(_ value: Bool) -> Bool {
        let saved = PulseKeychain.shared.save(Data([value ? 1 : 0]), account: key)
        NotificationCenter.default.post(name: changed, object: nil)
        return saved && allowed == value
    }
}

/// Main-run-loop Core Location delegate with one fresh, in-memory coarse fix
/// per explicit request. A different request can never consume an old callback.
final class LocationFixModel: NSObject, ObservableObject, CLLocationManagerDelegate {
    enum Status: Equatable {
        case idle, locating, ready, denied, failed
    }

    @Published private(set) var status: Status = .idle
    @Published private(set) var lat: Double?
    @Published private(set) var lng: Double?
    private var manager: CLLocationManager?
    private var fixElapsedTime: TimeInterval = 0
    private var timeout: DispatchWorkItem?

    func requestFix() {
        reset()
        guard ChatLocationPrivacy.allowed else { return }
        let active = CLLocationManager()
        manager = active
        active.delegate = self
        active.desiredAccuracy = kCLLocationAccuracyKilometer
        status = .locating
        switch active.authorizationStatus {
        case .denied, .restricted: finish(.denied)
        case .notDetermined: active.requestWhenInUseAuthorization()
        case .authorizedWhenInUse, .authorizedAlways: fetch(active)
        @unknown default: finish(.denied)
        }
    }

    private func fetch(_ active: CLLocationManager) {
        guard manager === active, timeout == nil, status == .locating else { return }
        guard ChatLocationPrivacy.allowed else { reset(); return }
        let work = DispatchWorkItem { [weak self, weak active] in
            guard let self, let active, self.manager === active else { return }
            self.finish(.failed)
        }
        timeout = work
        DispatchQueue.main.asyncAfter(deadline: .now() + 12, execute: work)
        active.requestLocation()
    }

    func locationManagerDidChangeAuthorization(_ candidate: CLLocationManager) {
        guard manager === candidate, status == .locating else { return }
        switch candidate.authorizationStatus {
        case .denied, .restricted: finish(.denied)
        case .authorizedWhenInUse, .authorizedAlways: fetch(candidate)
        case .notDetermined: break
        @unknown default: finish(.denied)
        }
    }

    func locationManager(_ candidate: CLLocationManager, didUpdateLocations locations: [CLLocation]) {
        guard manager === candidate, status == .locating else { return }
        guard ChatLocationPrivacy.allowed else { reset(); return }
        guard let fix = locations.last, CLLocationCoordinate2DIsValid(fix.coordinate),
              fix.horizontalAccuracy >= 0, abs(fix.timestamp.timeIntervalSinceNow) <= 30 else {
            finish(.failed); return
        }
        // Always round to no finer than two decimal degrees, even if iOS
        // grants full precision. Exact provider coordinates are not retained.
        lat = (fix.coordinate.latitude * 100).rounded() / 100
        lng = (fix.coordinate.longitude * 100).rounded() / 100
        fixElapsedTime = ProcessInfo.processInfo.systemUptime
        finish(.ready)
    }

    func locationManager(_ candidate: CLLocationManager, didFailWithError error: Error) {
        guard manager === candidate, status == .locating else { return }
        finish((error as? CLError)?.code == .denied ? .denied : .failed)
    }

    func reviewedPin() -> (Double, Double)? {
        let age = ProcessInfo.processInfo.systemUptime - fixElapsedTime
        guard ChatLocationPrivacy.allowed, status == .ready, age >= 0 && age <= 60,
              let lat, let lng else { return nil }
        return (lat, lng)
    }

    private func finish(_ state: Status) {
        timeout?.cancel()
        timeout = nil
        manager?.delegate = nil
        manager?.stopUpdatingLocation()
        manager = nil
        status = state
    }

    func reset() {
        finish(.idle)
        lat = nil
        lng = nil
        fixElapsedTime = 0
    }
}

/// F-MD-07 - the location confirm sheet (web location-share.tsx flow:
/// locate → coords + label → REAL kind:'location' message with payload
/// { lat, lng, label } - chat-room.tsx sendLocation L3120-3138).
struct LocationShareSheet: View {
    let destination: String
    let canReview: () -> Bool
    let onConfirm: (Double, Double, String) -> Bool

    @Environment(\.dismiss) private var dismiss
    @Environment(\.pulseBotanicalTheme) private var botanicalTheme
    @Environment(\.colorScheme) private var systemScheme

    private var seasonal: Bool { botanicalTheme.seasonalAppearance != nil }
    private var accent: Color { seasonal ? PulseTheme.emberGlowTop : PulseTheme.accent }
    private var rowFill: Color? { seasonal ? PulseTheme.emberChrome : nil }
    @StateObject private var fix = LocationFixModel()
    @Environment(\.scenePhase) private var locationScene
    @State private var locationAllowed = ChatLocationPrivacy.allowed
    @State private var label = ""

    private static let defaultLabel = "Approximate location"

    var body: some View {
        NavigationStack {
            Form {
                Section("Pin") {
                    if !canReview() {
                        Text("The original chat changed. Close this sheet and review a new pin.")
                            .foregroundStyle(.secondary)
                    } else if !locationAllowed {
                        Text("Location sharing is off. You can turn it on in Anuxeve Settings → Privacy.")
                            .foregroundStyle(.secondary)
                            .listRowBackground(rowFill)
                    } else {
                        switch fix.status {
                        case .idle:
                            Button {
                                requestReviewedFix()
                            } label: {
                                Label("Find approximate location", systemImage: "location.fill")
                            }
                            .listRowBackground(rowFill)
                        case .locating:
                            HStack(spacing: 8) {
                                ProgressView().controlSize(.small)
                                Text("Finding your location…").foregroundStyle(.secondary)
                            }
                            .listRowBackground(rowFill)
                        case .ready:
                            if let lat = fix.lat, let lng = fix.lng {
                                VStack(alignment: .leading, spacing: 4) {
                                    Label(String(format: "%.2f, %.2f", lat, lng), systemImage: "location.fill")
                                        .font(.subheadline.weight(.semibold))
                                        .foregroundStyle(seasonal ? accent : PulseTheme.emerald)
                                    Button("Refresh fix") { requestReviewedFix() }
                                        .font(.caption)
                                }
                                .listRowBackground(rowFill)
                            }
                        case .denied:
                            Label("Location access is off - enable it in Settings to share a pin", systemImage: "location.slash")
                                .font(.footnote)
                                .foregroundStyle(.red)
                                .listRowBackground(rowFill)
                        case .failed:
                            VStack(alignment: .leading, spacing: 4) {
                                Label("Couldn't get a fix - try again", systemImage: "location.slash")
                                    .font(.footnote)
                                    .foregroundStyle(.secondary)
                                Button("Retry") { requestReviewedFix() }
                                    .font(.caption.weight(.semibold))
                            }
                            .listRowBackground(rowFill)
                        }
                    }
                }
                if canReview(), locationAllowed, fix.status == .ready {
                    Section("Label") {
                        TextField("Label", text: Binding(get: { label }, set: { value in
                            if value.utf16.count <= 80 { label = value }
                        }), prompt: Text(Self.defaultLabel))
                            .textInputAutocapitalization(.sentences)
                            .listRowBackground(rowFill)
                    }
                    Section {
                        Button {
                            guard locationScene == .active, canReview(), let (lat, lng) = fix.reviewedPin() else {
                                fix.reset(); return
                            }
                            if onConfirm(lat, lng, resolvedLabel) { fix.reset(); dismiss() }
                        } label: {
                            Text("Send location")
                                .frame(maxWidth: .infinity)
                                .font(.subheadline.weight(.bold))
                        }
                        .disabled(fix.status != .ready)
                        .listRowBackground(rowFill)
                    } footer: {
                        Text("Sends this approximate pin to \(destination) only. Nothing is shared until you send.")
                    }
                }
            }
            .scrollContentBackground(seasonal ? .hidden : .automatic)
            .background {
                if seasonal { PulseSeasonalBackdrop().ignoresSafeArea() }
            }
            .navigationTitle("Share location")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .cancellationAction) {
                    Button("Cancel") { dismiss() }
                }
            }
            .onDisappear { fix.reset() }
            .onChange(of: canReview()) { _, valid in if !valid { fix.reset() } }
            .onChange(of: locationScene) { _, next in
                if next == .background { fix.reset() }
            }
            .onReceive(NotificationCenter.default.publisher(for: ChatLocationPrivacy.changed)) { _ in
                locationAllowed = ChatLocationPrivacy.allowed
                if !locationAllowed { fix.reset() }
            }
        }
        .environment(\.colorScheme, seasonal ? .dark : systemScheme)
        .tint(accent)
        .presentationDetents([.medium, .large])
        .presentationDragIndicator(.visible)
    }

    private func requestReviewedFix() {
        guard canReview(), locationScene == .active, ChatLocationPrivacy.allowed else { fix.reset(); return }
        fix.requestFix()
    }

    private var resolvedLabel: String {
        let clean = label.trimmingCharacters(in: .whitespacesAndNewlines)
        return clean.isEmpty ? Self.defaultLabel : clean
    }
}

// MARK: - R1-W2B F-MS-29 - quick phrases manager

/// F-MS-29 - quick-phrase CRUD (GET/POST/DELETE /api/users/{id}/phrases,
/// phrases/route.ts: 1-120 chars, ≤12 rows, position asc). The composer rail
/// renders the same list; this sheet manages it.
struct QuickPhrasesSheet: View {
    @ObservedObject var session: PulseSession
    /// Fired after every mutation so the composer rail re-fetches.
    var onChanged: () -> Void = {}

    @Environment(\.dismiss) private var dismiss
    @Environment(\.pulseBotanicalTheme) private var botanicalTheme

    private var seasonal: Bool { botanicalTheme.seasonalAppearance != nil }
    private var accent: Color { seasonal ? PulseTheme.emberGlowTop : PulseTheme.accent }
    private var rowBackground: AnyView? { seasonal ? AnyView(PulseTheme.emberChrome) : nil }
    @State private var phrases: [WireQuickPhrase] = []
    @State private var draft = ""
    @State private var busy = false
    @State private var loadError: String?
    @State private var ticket = UUID()
    @State private var loading = true
    @State private var editing: WireQuickPhrase?
    @State private var editText = ""
    @State private var deleting: WireQuickPhrase?
    @State private var mutationTask: Task<Void, Never>?

    private static let maxPhrases = 12
    private static let maxChars = 120

    private var canAdd: Bool {
        !busy && !loading && loadError == nil && !draft.trimmingCharacters(in: .whitespaces).isEmpty && draft.utf16.count <= Self.maxChars && phrases.count < Self.maxPhrases
    }

    var body: some View {
        NavigationStack {
            List {
                Section {
                    ForEach(phrases) { phrase in
                        VStack(alignment: .leading, spacing: 2) {
                            Text(phrase.text)
                                .font(.subheadline)
                        }
                        .listRowBackground(rowBackground)
                        .swipeActions(edge: .trailing, allowsFullSwipe: false) {
                            Button(role: .destructive) { deleting = phrase } label: { Label("Delete", systemImage: "trash") }
                            Button { editing = phrase; editText = phrase.text } label: { Label("Edit", systemImage: "pencil") }
                                .tint(accent)
                        }
                        .contextMenu {
                            Button("Edit phrase") { editing = phrase; editText = phrase.text }
                            Button("Delete phrase", role: .destructive) { deleting = phrase }
                        }
                    }
                    if loading && phrases.isEmpty {
                        ProgressView("Loading quick phrases…").tint(accent).frame(maxWidth: .infinity).padding(.vertical, 16)
                            .listRowBackground(rowBackground)
                    } else if phrases.isEmpty && loadError == nil {
                        Text("No saved phrases yet.").foregroundStyle(PulseTheme.textSecondary)
                            .listRowBackground(rowBackground)
                    }
                } header: {
                    Text("Quick phrases")
                } footer: {
                    Text("One-tap lines above the composer. Up to \(Self.maxPhrases) phrases, \(Self.maxChars) characters each.")
                }
                if let loadError { Section { Button("\(loadError) Retry") { Task { await load() } } } }
                if let phrase = editing {
                    Section("Edit phrase") {
                        TextField("Phrase", text: $editText, axis: .vertical).lineLimit(1...3)
                        Button("Save changes") { edit(phrase) }
                            .disabled(busy || editText.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty ||
                                editText.unicodeScalars.count > Self.maxChars || editText == phrase.text)
                        Button("Cancel", role: .cancel) { editing = nil }
                    }
                }
                Section("Add a phrase") {
                    TextField("Type a phrase…", text: $draft, axis: .vertical)
                        .lineLimit(1...3)
                        .textInputAutocapitalization(.sentences)
                        .listRowBackground(rowBackground)
                    Button {
                        add()
                    } label: {
                        Label("Add phrase", systemImage: "plus.circle.fill")
                    }
                    .disabled(!canAdd)
                    .listRowBackground(rowBackground)
                }
            }
            .confirmationDialog("Delete this phrase?", isPresented: Binding(
                get: { deleting != nil }, set: { if !$0 { deleting = nil } }
            ), presenting: deleting) { phrase in
                Button("Delete phrase", role: .destructive) { delete(phrase) }
                Button("Cancel", role: .cancel) { deleting = nil }
            } message: { phrase in Text(phrase.text) }
            .disabled(busy)
            .listStyle(.insetGrouped)
            .scrollContentBackground(seasonal ? .hidden : .automatic)
            .scheduleSeasonalBackdrop(seasonal)
            .tint(accent)
            .navigationTitle("Quick phrases")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .cancellationAction) {
                    Button("Close") { dismiss() }
                }
            }
            .refreshable { await load() }
            .task(id: "\(session.sessionGeneration):\(session.api.baseURL.absoluteString)") {
                mutationTask?.cancel()
                phrases = []; draft = ""; editing = nil; deleting = nil; busy = false
                await load()
            }
            .onDisappear { ticket = UUID(); mutationTask?.cancel() }
        }
        .presentationDetents([.medium, .large])
    }

    private func current(_ epoch: UUID, _ api: PulseAPIClient, _ request: UUID) -> Bool {
        !Task.isCancelled && session.sessionGeneration == epoch && session.viewer?.id == api.userId &&
            session.api.baseURL == api.baseURL && session.api.authToken == api.authToken &&
            api.authToken?.isEmpty == false && ticket == request
    }

    private func load() async {
        guard !busy else { return }
        let epoch = session.sessionGeneration, api = session.api, request = UUID()
        ticket = request; loading = true
        do {
            let rows = try await api.quickPhrases()
            guard current(epoch, api, request) else { return }
            phrases = rows; loadError = nil; loading = false
        } catch {
            guard current(epoch, api, request) else { return }
            loadError = "Could not refresh quick phrases."; loading = false
        }
    }

    private func mutate(operation: @escaping (PulseAPIClient) async throws -> Void, accepted: @escaping () -> Void = {}) {
        guard !busy else { return }
        let epoch = session.sessionGeneration, api = session.api, request = UUID()
        ticket = request
        guard current(epoch, api, request) else { return }
        busy = true
        mutationTask = Task { @MainActor in
            defer { if ticket == request { busy = false } }
            do {
                try await operation(api)
                guard current(epoch, api, request) else { return }
                accepted()
                PulseHaptics.success()
                onChanged()
            } catch {
                guard current(epoch, api, request) else { return }
                session.toasts.show(RoomViewModel.describe(error))
            }
            if current(epoch, api, request) {
                busy = false
                await load()
            }
        }
    }

    private func add() {
        let text = draft.trimmingCharacters(in: .whitespacesAndNewlines)
        guard canAdd else { return }
        mutate(operation: { api in _ = try await api.createQuickPhrase(text: text) },
            accepted: { if draft.trimmingCharacters(in: .whitespacesAndNewlines) == text { draft = "" } })
    }

    private func edit(_ phrase: WireQuickPhrase) {
        let text = editText.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !text.isEmpty, text.unicodeScalars.count <= Self.maxChars, text != phrase.text else { return }
        mutate(operation: { api in _ = try await api.editQuickPhrase(id: phrase.id, text: text, revision: phrase.phraseRevision) },
            accepted: { editing = nil })
    }

    private func delete(_ phrase: WireQuickPhrase) {
        mutate(operation: { api in try await api.deleteQuickPhrase(phrase.id, revision: phrase.phraseRevision) })
    }
}
