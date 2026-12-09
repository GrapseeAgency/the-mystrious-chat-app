import SwiftUI

/// The dock compose button's real surface - pick a contact for an instant DM
/// or switch to Group mode (name + multi-select). Every list row is a live
/// identity from GET /api/users (web NewChatSheet parity); creation goes
/// through POST /api/conversations (the server folds the creator into the
/// member set, so we send only the picked ids).
struct NewChatSheet: View {
    @ObservedObject var session: PulseSession
    var onCreated: (WireConversationSummary) -> Void

    @Environment(\.dismiss) private var dismiss
    @Environment(\.accessibilityReduceMotion) private var reduceMotion

    private enum Mode: String, CaseIterable { case direct = "Direct", group = "Group" }

    @State private var phase: Phase = .loading
    @State private var users: [WireUser] = []
    @State private var query = ""
    @State private var mode: Mode = .direct
    @State private var picked: Set<String> = []
    @State private var groupName = ""
    @State private var creating = false
    @State private var creationTask: Task<Void, Never>?
    @State private var creationError: String?
    @State private var directoryRetry = 0

    private enum Phase { case loading, ready, failed(String) }

    private var filtered: [WireUser] {
        let q = query.trimmingCharacters(in: .whitespaces)
        guard !q.isEmpty else { return users }
        return users.filter {
            $0.name.lowercased().contains(q.lowercased())
                || ($0.username ?? "").lowercased().contains(q.lowercased())
        }
    }

    @Environment(\.pulseBotanicalTheme) private var botanicalTheme
    private var seasonal: Bool { botanicalTheme.seasonalAppearance != nil }
    private var actionAccent: Color { seasonal ? PulseTheme.readingSeasonAction : PulseTheme.emeraldDeep }
    private var actionInk: Color { seasonal ? PulseTheme.readingSeasonOnAction : .white }

    var body: some View {
        NavigationStack {
            ZStack(alignment: .top) {
                VStack(spacing: 0) {
                    modeSegment
                        .padding(.horizontal, 16)
                        .padding(.top, 4)
                    searchField
                        .padding(.horizontal, 16)
                        .padding(.vertical, 10)

                    switch phase {
                    case .loading:
                        Spacer()
                        ProgressView().controlSize(.large)
                        Spacer()
                    case .failed(let message):
                        Spacer()
                        ContentUnavailableCompat(title: "Can't load contacts", systemImage: "wifi.exclamationmark", note: message)
                        Button("Retry") { directoryRetry += 1 }
                        Spacer()
                    case .ready:
                        if filtered.isEmpty {
                            Spacer()
                            ContentUnavailableCompat(
                                title: query.isEmpty ? "No contacts yet" : "No matches",
                                systemImage: "person.2",
                                note: query.isEmpty
                                    ? "Other Pulse identities appear here the moment they exist - invite someone to get going."
                                    : "Nobody matches \"\(query)\".",
                            )
                            Spacer()
                        } else {
                            roster
                        }
                    }

                    if let creationError {
                        Text(creationError).font(.footnote).foregroundStyle(PulseTheme.titleOnWash)
                            .padding(.horizontal, 16).padding(.vertical, 8)
                    }
                    if creating { ProgressView(mode == .group ? "Creating group…" : "Opening chat…").padding(8) }
                    if mode == .group { groupComposer }
                }
                .disabled(creating)
            }
            .seasonalSubpage(adaptiveInk: true)
            .tint(actionAccent)
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .principal) {
                    Text("New chat").font(.headline)
                }
                ToolbarItem(placement: .topBarTrailing) {
                    Button("Cancel") { creationTask?.cancel(); dismiss() }
                }
            }
        }
        .presentationDetents([.large])
        .presentationDragIndicator(.visible)
        .task(id: directoryRetry) { await load() }
        .onDisappear { creationTask?.cancel() }
        .onChange(of: session.sessionGeneration) { _, _ in creationTask?.cancel(); dismiss() }
    }

    // sections

    private var modeSegment: some View {
        Picker("Mode", selection: $mode) {
            ForEach(Mode.allCases, id: \.self) { Text($0.rawValue).tag($0) }
        }
        .pickerStyle(.segmented)
        .tint(actionAccent)
        .onChange(of: mode) { _, new in
            PulseHaptics.tap()
            if new == .direct { picked.removeAll() }
        }
    }

    private var searchField: some View {
        HStack(spacing: 8) {
            Image(systemName: "magnifyingglass")
                .foregroundStyle(.secondary)
            TextField("Search name or @handle", text: $query)
                .textInputAutocapitalization(.never)
                .autocorrectionDisabled()
            if !query.isEmpty {
                Button {
                    query = ""
                } label: {
                    Image(systemName: "xmark.circle.fill").foregroundStyle(actionAccent)
                        .frame(minWidth: 44, minHeight: 44)
                }
                .accessibilityLabel("Clear contact search")
            }
        }
        .padding(10)
        .background(PulseTheme.readingSeasonMaterial(.ultraThinMaterial), in: RoundedRectangle(cornerRadius: 14, style: .continuous))
        .overlay(
            RoundedRectangle(cornerRadius: 14, style: .continuous)
                .strokeBorder(PulseTheme.hairlinePanel, lineWidth: 1)
        )
    }

    private var roster: some View {
        ScrollView {
            LazyVStack(spacing: 0) {
                ForEach(filtered) { user in
                    row(user)
                }
            }
            .padding(.bottom, mode == .group ? 120 : 24)
        }
    }

    private func row(_ user: WireUser) -> some View {
        let isPicked = picked.contains(user.id)
        let online = session.isOnline(user.id)
        return Button {
            PulseHaptics.tap()
            switch mode {
            case .direct:
                startDirect(user)
            case .group:
                if isPicked { picked.remove(user.id) } else { picked.insert(user.id) }
            }
        } label: {
            HStack(spacing: 12) {
                // Wave 0 fix - resolve through PulseTheme.photoURL like every
                // other surface (relative /uploads paths hang off the gateway;
                // the raw URL(string:) bypass broke those avatars).
                PulseAvatar(
                    name: user.name,
                    color: PulseTheme.color(named: user.color),
                    photoURL: PulseTheme.photoURL(user.avatar),
                    online: online,
                    size: 46, subject: user.id,
                )
                VStack(alignment: .leading, spacing: 2) {
                    Text(user.name)
                        .font(.system(size: 16, weight: .semibold))
                        .foregroundStyle(PulseTheme.titleOnWash)
                        .lineLimit(1)
                    if let handle = user.username {
                        Text("@\(handle)")
                            .font(.system(size: 12.5, weight: .medium, design: .monospaced))
                            .foregroundStyle(.secondary)
                            .lineLimit(1)
                    }
                }
                Spacer()
                if mode == .group {
                    Image(systemName: isPicked ? "checkmark.circle.fill" : "circle")
                        .font(.system(size: 22, weight: .medium))
                        .foregroundStyle(isPicked ? actionAccent : PulseTheme.textTertiary)
                        .animation(reduceMotion ? nil : .pulse(.pulseSnappy, reduceMotion: reduceMotion), value: isPicked)
                } else {
                    Image(systemName: "chevron.right")
                        .font(.system(size: 13, weight: .semibold))
                        .foregroundStyle(.tertiary)
                }
            }
            .padding(.horizontal, 16)
            .padding(.vertical, 9)
            .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
        .accessibilityLabel("\(mode == .group ? "Toggle" : "Chat with") \(user.name)")
    }

    @ViewBuilder
    private var groupComposer: some View {
        VStack(spacing: 10) {
            if !picked.isEmpty {
                chipsRow
            }
            // R14 5-b - the live member caption (web new-chat-sheet.tsx
            // :277-280): "N members selected" once the 3+ gate passes,
            // otherwise the honest "N of 3+ members picked" nudge.
            Text(groupCaption)
                .font(.system(size: 11.5, weight: groupValid ? .medium : .semibold))
                .foregroundStyle(groupValid ? Color.secondary : PulseTheme.emeraldDeep)
                .frame(maxWidth: .infinity, alignment: .leading)
                .padding(.horizontal, 16)
            HStack(spacing: 10) {
                groupNameField
                createButton
            }
            .padding(.horizontal, 16)
            .padding(.bottom, 10)
        }
        .padding(.top, 8)
        .background(composerPanel)
        .animation(reduceMotion ? nil : .pulse(.pulseSnappy, reduceMotion: reduceMotion), value: picked)
    }

    /// R14 5-b - selected + me (web totalMembers = selectedIds.size + 1).
    private var totalMembers: Int { picked.count + 1 }
    /// The web groupValid gate: yourself plus at least 2 people.
    private var groupValid: Bool { totalMembers >= 3 }

    private var groupCaption: String {
        let noun = totalMembers == 1 ? "member" : "members"
        return groupValid
            ? "\(totalMembers) \(noun) selected · include yourself plus at least 2 people"
            : "\(totalMembers) of 3+ members picked · include yourself plus at least 2 people"
    }

    private var chipsRow: some View {
        ScrollView(.horizontal, showsIndicators: false) {
            HStack(spacing: 8) {
                ForEach(users.filter { picked.contains($0.id) }) { user in
                    pickedChip(user)
                }
            }
            .padding(.horizontal, 16)
        }
        .transition(.opacity.combined(with: .move(edge: .bottom)))
    }

    private func pickedChip(_ user: WireUser) -> some View {
        HStack(spacing: 6) {
            Text(user.name)
                .font(.system(size: 12.5, weight: .semibold))
                .lineLimit(1)
            Button {
                picked.remove(user.id)
            } label: {
                Image(systemName: "xmark")
                    .font(.system(size: 10, weight: .bold))
            }
        }
        .padding(.horizontal, 10)
        .padding(.vertical, 6)
        .background(Capsule().fill(actionAccent.opacity(0.14)))
        .foregroundStyle(actionAccent)
    }

    private var groupNameField: some View {
        TextField("Group name", text: $groupName)
            .textFieldStyle(.plain)
            .font(.system(size: 15, weight: .medium))
            .padding(.horizontal, 14)
            .frame(height: 46)
            .background(PulseTheme.readingSeasonMaterial(.ultraThinMaterial), in: RoundedRectangle(cornerRadius: 14, style: .continuous))
            .overlay(
                RoundedRectangle(cornerRadius: 14, style: .continuous)
                    .strokeBorder(PulseTheme.hairlinePanel, lineWidth: 1)
            )
    }

    private var createButton: some View {
        Button {
            createGroup()
        } label: {
            Group {
                if creating {
                    ProgressView().tint(actionInk)
                } else {
                    Text("Create")
                        .font(.system(size: 15, weight: .bold))
                }
            }
            .frame(width: 104, height: 46)
            .background(createButtonFill)
            .foregroundStyle(canCreateGroup ? actionInk : PulseTheme.textSecondary)
        }
        .disabled(!canCreateGroup || creating)
    }

    private var createButtonFill: some View {
        RoundedRectangle(cornerRadius: 14, style: .continuous)
            .fill(
                canCreateGroup
                    ? (seasonal ? AnyShapeStyle(actionAccent) : AnyShapeStyle(PulseTheme.brandGradient))
                    : AnyShapeStyle(PulseTheme.chipFill)
            )
    }

    private var composerPanel: some View {
        Rectangle()
            .fill(PulseTheme.readingSeasonMaterial(.ultraThinMaterial))
            .ignoresSafeArea()
            .overlay(alignment: .top) {
                Rectangle()
                    .fill(PulseTheme.hairlinePanel)
                    .frame(height: 1)
            }
    }

    // actions

    /// R14 5-b - the Create gate now carries the web 3+ member rule
    /// (new-chat-sheet.tsx :119 groupValid) alongside the name requirement.
    private var canCreateGroup: Bool { groupValid && !groupName.trimmingCharacters(in: .whitespaces).isEmpty }

    private func load() async {
        let api = session.api, epoch = session.sessionGeneration
        phase = .loading
        do {
            let page = try await api.users()
            guard !Task.isCancelled, session.sessionGeneration == epoch else { return }
            users = page.filter { $0.id != api.userId }
            phase = .ready
        } catch {
            guard !Task.isCancelled, session.sessionGeneration == epoch else { return }
            phase = .failed(ChatsViewModel.describe(error))
        }
    }

    private func startDirect(_ user: WireUser) {
        create(memberIds: [user.id], isGroup: false, name: nil)
    }

    private func createGroup() {
        guard canCreateGroup else { return }
        create(memberIds: Array(picked), isGroup: true, name: groupName.trimmingCharacters(in: .whitespaces))
    }

    private func create(memberIds: [String], isGroup: Bool, name: String?) {
        guard !creating, let viewer = session.viewer else { return }
        session.noteRoomNavigationIntent()
        let api = session.api, epoch = session.sessionGeneration, navigation = session.roomNavigationGeneration
        creating = true
        creationError = nil
        creationTask = Task { @MainActor in
            defer {
                creating = false
                // A canceled/lost response may still have committed a group.
                if session.sessionGeneration == epoch { session.noteInboxChanged() }
            }
            do {
                let conv = try await PulseConversationNavigation.create(viewerId: viewer.id,
                    memberIds: memberIds, isGroup: isGroup) {
                    try await api.createConversation(memberIds: memberIds, isGroup: isGroup, name: name)
                }
                guard !Task.isCancelled, session.sessionGeneration == epoch,
                      session.roomNavigationGeneration == navigation else { return }
                if isGroup {
                    guard let store = session.store else { throw PulseAPIClient.Failure(kind: .server, message: "Local chat storage isn't ready.") }
                    try store.upsert(conversations: [conv.toDomain()])
                    try await api.acknowledgeGroupCreation(memberIds: memberIds, name: name, receipt: conv)
                    guard !Task.isCancelled, session.sessionGeneration == epoch,
                          session.roomNavigationGeneration == navigation else { return }
                }
                onCreated(conv)
            } catch {
                guard !Task.isCancelled, session.sessionGeneration == epoch,
                      session.roomNavigationGeneration == navigation else { return }
                creationError = isGroup ? "Couldn't confirm group creation. Retry the same name and people to recover the same operation."
                    : ChatsViewModel.describe(error)
            }
        }
    }
}
