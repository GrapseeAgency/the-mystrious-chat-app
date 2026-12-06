import SwiftUI
import PhotosUI

/// REM-B P1 - group admin surface (web group-info-sheet.tsx +
/// room-info-page.tsx + room-member-add.tsx parity, native sheet):
///   • member roster with role chips (F-GR-02)
///   • add members via the full roster picker (F-GR-03, admin-only)
///   • promote / demote / kick with role-gated confirms (F-GR-04)
///   • rename (+ broadcast toggle) - admin-only PATCH (F-GR-01)
///   • invite create / regenerate + copy pulse://invite/<code> (F-GR-05)
///   • disappearing-TTL admin picker (F-MS-19: off · 24h · 7d · 30d)
///   • slow-mode admin picker (R44 presets 0/5/10/30/60/300)
///   • leave group with the server's last-admin succession toast
/// All writes hit the REAL routes; failures surface verbatim.
struct GroupInfoView: View {
    let conversation: WireConversationSummary
    @ObservedObject var session: PulseSession
    /// R2-B - the room reads prefs (my veil flag) live; also lets the info
    /// sheet push fresh detail (veil flag, photo) back into the room.
    @ObservedObject var prefs: PulsePrefs
    var onDetailUpdated: ((WireConversationSummary) -> Void)? = nil
    var onLeft: () -> Void

    @Environment(\.dismiss) private var dismiss
    @Environment(\.pulseBotanicalTheme) private var botanicalTheme

    private var controlAccent: Color {
        botanicalTheme.seasonalAppearance == nil ? PulseTheme.accent : PulseTheme.emberGlowTop
    }

    enum Phase: Equatable { case loading, loaded, failed(String) }
    @State private var phase: Phase = .loading
    @State private var detail: WireConversationSummary?
    @State private var mutationGate = PulseMutationGate()
    @State private var mutationTask: Task<Void, Never>?
    private var busy: Bool { mutationGate.isBusy }

    // modals
    @State private var renameOpen = false
    @State private var addMembersOpen = false
    @State private var leaveOpen = false
    @State private var confirmAction: MemberAction?
    @State private var ttlOpen = false
    @State private var ttlReview: WireConversationSummary?
    @State private var slowModeReview: (Int, PulseProfileSignedScope)?
    @State private var slowModeOpen = false
    @State private var broadcastOpen = false
    @State private var reviewedGroupName: String?
    @State private var reviewedAnnouncement: Bool?
    @State private var metadataScope: PulseProfileSignedScope?
    @State private var inviteCode: String?
    @State private var pendingInviteRevocation: String?
    @State private var inviteBusy = false
    @State private var surfaceEpoch: UUID?
    @State private var loadTicket = UUID()
    @State private var loadTask: Task<Void, Never>?
    @State private var inviteTask: Task<Void, Never>?
    @State private var inviteTicket = UUID()
    // R2-B - group photo edit (web R33-b "Edit photo" overlay parity)
    @State private var photoItem: PhotosPickerItem?
    @State private var showGroupPhotoPicker = false
    @State private var photoReview: GroupPhotoReview?
    private struct GroupPhotoReview {
        let scope: PulseProfileSignedScope
        let previous: String?
    }
    @State private var photoBusy = false
    // R2-D ITEM 9 - member-list search (web room-info-page.tsx:320-331:
    // surfaced only past 8 members, name/@handle substring, clearable).
    @State private var memberQuery = ""

    struct MemberAction: Identifiable {
        var id: String { memberId }
        let memberId: String
        let memberName: String
        let previousRole: String?
        let scope: PulseProfileSignedScope?
        let kind: Kind
        enum Kind { case promote, demote, kick }
    }

    private var viewerId: String { session.viewer?.id ?? "" }
    private var viewerRole: String? {
        (detail ?? conversation).members.first(where: { $0.id == viewerId })?.role
    }
    private var isAdmin: Bool { viewerRole == "admin" }

    /// R2-D ITEM 9 - the filtered member list (web room-info-page.tsx
    /// :320-331 verbatim): short rooms stay unfiltered; past 8 members a
    /// non-empty query keeps name OR @handle case-insensitive matches.
    private func visibleMembers(_ detail: WireConversationSummary) -> [WireConversationMember] {
        let query = memberQuery.trimmingCharacters(in: .whitespaces).lowercased()
        guard detail.members.count > 8, !query.isEmpty else { return detail.members }
        return detail.members.filter { member in
            member.name.lowercased().contains(query)
                || (member.username ?? "").lowercased().contains(query)
        }
    }

    var body: some View {
        NavigationStack {
            Group {
                switch phase {
                case .loading:
                    ProgressView("Loading group info…").tint(controlAccent).frame(maxWidth: .infinity, maxHeight: .infinity)
                case .failed(let message):
                    VStack(spacing: 10) {
                        Image(systemName: "wifi.exclamationmark")
                            .font(.system(size: 26, weight: .light))
                            .foregroundStyle(.secondary)
                        Text(message).font(.footnote).foregroundStyle(.secondary)
                        Button("Retry") { reloadDetail() }
                            .font(.footnote.weight(.semibold))
                    }
                    .frame(maxWidth: .infinity, maxHeight: .infinity)
                case .loaded:
                    if let detail {
                        content(detail)
                    }
                }
            }
            .seasonalSubpage()
            .tint(controlAccent)
            .navigationTitle("Group info")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .cancellationAction) {
                    Button("Close") { dismiss() }
                }
            }
        }
        .photosPicker(isPresented: $showGroupPhotoPicker, selection: $photoItem, matching: .images)
        .presentationDetents([.large])
        .presentationDragIndicator(.visible)
        .onAppear {
            surfaceEpoch = session.sessionGeneration
            reloadDetail()
        }
        .onDisappear { retireSurfaceWork() }
        .onChange(of: session.sessionGeneration) { _, _ in retireSurfaceWork(); dismiss() }
    }

    // data

    private func reloadDetail() {
        let epoch = session.sessionGeneration
        guard surfaceEpoch == epoch else { return }
        loadTask?.cancel(); loadTicket = UUID()
        loadTask = Task { @MainActor in
            guard !Task.isCancelled, surfaceEpoch == epoch, session.sessionGeneration == epoch else { return }
            await load()
        }
    }

    private func load() async {
        let epoch = session.sessionGeneration, api = session.api, owner = viewerId, ticket = UUID()
        guard surfaceEpoch == epoch, !Task.isCancelled else { return }
        let privacyRead = prefs.screenPrivacyRead(conversationId: conversation.id)
        loadTicket = ticket
        phase = detail == nil ? .loading : phase
        do {
            let fresh = try await api.conversationDetail(id: conversation.id, userId: owner)
            guard surfaceEpoch == epoch, session.sessionGeneration == epoch, loadTicket == ticket, !Task.isCancelled else { return }
            try acceptDetail(fresh)
            if let privacyRead, let mine = fresh.myScreenPrivacy { prefs.adoptServerScreenPrivacy(privacyRead, on: mine) }
            phase = .loaded
        } catch {
            guard surfaceEpoch == epoch, session.sessionGeneration == epoch, loadTicket == ticket, !Task.isCancelled else { return }
            if detail == nil { phase = .failed(RoomViewModel.describe(error)) }
        }
    }

    // content

    private func content(_ detail: WireConversationSummary) -> some View {
        return groupContentStyled3(detail).disabled(busy || inviteBusy)
    }

    // GroupInfoView.content - R12 type-check decomposition: the original
    // single builder expression exceeded Swift’s type-check budget; the
    // view tree is VERBATIM, split only (funcs thread the detail param -
    // it shadows the optional stored `detail` property).
    private func groupContentStyled_view(_ detail: WireConversationSummary) -> some View {
        List {
            groupContentPart0(detail)
            groupContentPart1(detail)
            groupContentPart2(detail)
            groupContentPart3(detail)
            groupContentPart4(detail)
            groupContentPart5(detail)
            groupContentPart6(detail)
            groupContentPart7(detail)
            groupContentPart8(detail)
            groupContentPart9(detail)
            groupContentPart10(detail)
            groupContentPart11(detail)
            groupContentPart12(detail)
            groupContentPart13(detail)
            groupContentPart14(detail)
            groupContentPart15(detail)
            groupContentPart16(detail)
            groupContentPart17(detail)
            groupContentPart18(detail)
            groupContentPart19(detail)
            groupContentPart20(detail)
            groupContentPart21(detail)
            groupContentPart22(detail)
            groupContentPart23(detail)
        }
    }

    @ViewBuilder
    private func groupContentPart0(_ detail: WireConversationSummary) -> some View {
            Section {
                HStack(spacing: 12) {
                    RowAvatar(
                        name: detail.name ?? "Group",
                        colorName: "violet",
                        photoPath: detail.photo,
                        size: 56,
                        groupID: detail.id,
                    )
                    .overlay(alignment: .bottomTrailing) {
                        // R33-b - "Edit photo" overlay for admins of ANY group
                        // (channels and plain groups alike; the PATCH route has
                        // always accepted photo for every group) - opens the
                        // real upload chain (pick → /api/uploads → PATCH photo).
                        if isAdmin {
                            Button {
                                beginGroupPhotoSelection(detail)
                            } label: {
                                Image(systemName: photoBusy ? "hourglass" : "pencil")
                                    .font(.system(size: 10, weight: .bold))
                                    .foregroundStyle(.white)
                                    .frame(width: 22, height: 22)
                                    .background(Circle().fill(PulseTheme.emerald))
                                    .overlay(Circle().strokeBorder(Color.white, lineWidth: 1.5))
                            }
                            .disabled(photoBusy)
                            .accessibilityLabel(detail.photo == nil ? "Add group photo" : "Edit group photo")
                        }
                    }
                    VStack(alignment: .leading, spacing: 3) {
                        Text(detail.name ?? "Group")
                            .font(.headline)
                            .lineLimit(1)
                        Text("\(detail.members.count) members")
                            .font(.caption)
                            .foregroundStyle(.secondary)
                        if detail.broadcastMode == true {
                            Label("Announcement mode", systemImage: "megaphone.fill")
                                .font(.caption2.weight(.semibold))
                                .foregroundStyle(PulseTheme.amber)
                        }
                    }
                }
                .padding(.vertical, 2)
            }

    }

    @ViewBuilder
    private func groupContentPart1(_ detail: WireConversationSummary) -> some View {
            // admin group settings
    }

    @ViewBuilder
    private func groupContentPart2(_ detail: WireConversationSummary) -> some View {
            if isAdmin {
                Section("Group settings") {
                    Button {
                        reviewedGroupName = detail.name
                        metadataScope = groupMetadataScope
                        renameDraft = detail.name ?? ""
                        renameOpen = true
                    } label: {
                        Label("Rename group", systemImage: "pencil")
                    }
                    Button {
                        reviewedAnnouncement = detail.broadcastMode
                        metadataScope = groupMetadataScope
                        broadcastOpen = true
                    } label: {
                        Label(
                            detail.broadcastMode == true ? "Turn off announcement mode" : "Turn on announcement mode",
                            systemImage: "megaphone",
                        )
                    }
                    Button {
                        guard let previous = detail.slowModeSeconds, let scope = groupMetadataScope else { return }
                        slowModeReview = (previous, scope)
                        slowModeOpen = true
                    } label: {
                        HStack {
                            Label("Slow mode", systemImage: "tortoise")
                            Spacer()
                            Text(Self.slowModeLabel(detail.slowModeSeconds ?? 0))
                                .font(.caption)
                                .foregroundStyle(.secondary)
                        }
                    }
                    .disabled(detail.slowModeSeconds == nil || busy)
                }
            }
            // The server allows any current participant to set this group timer.
            Section {
                Button {
                    ttlReview = detail
                    ttlOpen = true
                } label: {
                    HStack {
                        Label("Disappearing messages", systemImage: "timer")
                        Spacer()
                        Text(detail.ttlSeconds == nil ? "Not loaded" : Self.ttlLabel(detail.ttlSeconds))
                            .font(.caption)
                            .foregroundStyle(.secondary)
                    }
                }
                .disabled(detail.ttlSeconds == nil || detail.ttlRevision == nil || busy)
            }

    }

    @ViewBuilder
    private func groupContentPart3(_ detail: WireConversationSummary) -> some View {
            // R38/R42 - screen security (comfort setting, deliberately
    }

    @ViewBuilder
    private func groupContentPart4(_ detail: WireConversationSummary) -> some View {
            // NOT admin-gated - web parity): the personal veil frosts MY
    }

    @ViewBuilder
    private func groupContentPart5(_ detail: WireConversationSummary) -> some View {
            // view; the room-wide switch frosts every member's view. Both
    }

    @ViewBuilder
    private func groupContentPart6(_ detail: WireConversationSummary) -> some View {
            // flags OR together inside the room.
    }

    @ViewBuilder
    private func groupContentPart7(_ detail: WireConversationSummary) -> some View {
            Section {
                Toggle(isOn: Binding(
                    get: { prefs.screenPrivacy[conversation.id] ?? true },
                    set: { setMyScreenPrivacy($0) },
                )) {
                    VStack(alignment: .leading, spacing: 2) {
                        Label("Screen security", systemImage: "eye.slash")
                            .font(.subheadline.weight(.medium))
                        Text("Hide this chat when the app is inactive or detects recording or mirroring")
                            .font(.caption)
                            .foregroundStyle(.secondary)
                    }
                }
                .accessibilityLabel("Screen security for you")
                ScreenPrivacySyncNotice(prefs: prefs, room: conversation.id)
                Toggle(isOn: Binding(
                    get: { detail.screenPrivacy ?? false },
                    set: { next in
                        if let reviewed = detail.screenPrivacy { setRoomScreenPrivacy(next, reviewed: reviewed) }
                    },
                )) {
                    VStack(alignment: .leading, spacing: 2) {
                        Label("Screen security for everyone", systemImage: "shield.lefthalf.filled")
                            .font(.subheadline.weight(.medium))
                        Text("Applies to every member of this chat")
                            .font(.caption)
                            .foregroundStyle(.secondary)
                    }
                }
                .disabled(detail.screenPrivacy == nil || busy)
                .accessibilityLabel("Screen security for everyone")
            }

    }

    @ViewBuilder
    private func groupContentPart8(_ detail: WireConversationSummary) -> some View {
            // invite (admin; web room-info-page parity)
    }

    @ViewBuilder
    private func groupContentPart9(_ detail: WireConversationSummary) -> some View {
            if isAdmin {
                Section("Invite link") {
                    if let code = inviteCode {
                        LabeledContent("Code", value: code)
                        Button {
                            PulseClipboard.copyGroupInvite(code)
                            session.toasts.show("Invite link copied")
                            PulseHaptics.tap()
                        } label: {
                            Label("Copy invite link", systemImage: "doc.on.doc")
                        }
                        .disabled(inviteBusy)
                        Button {
                            rotateInvite(regenerate: true)
                        } label: {
                            if inviteBusy {
                                ProgressView("Updating invite link…").tint(controlAccent).controlSize(.small)
                            } else {
                                Label("Regenerate link", systemImage: "arrow.triangle.2.circlepath")
                            }
                        }
                        .disabled(inviteBusy)
                        if conversation.id.hasPrefix("g_") {
                            Button("Disable link", role: .destructive) { pendingInviteRevocation = code }
                                .disabled(inviteBusy)
                        }
                    } else {
                        Button {
                            rotateInvite(regenerate: false)
                        } label: {
                            if inviteBusy {
                                ProgressView("Creating invite link…").tint(controlAccent).controlSize(.small)
                            } else {
                                Label("Get invite link", systemImage: "link.badge.plus")
                            }
                        }
                        .disabled(inviteBusy)
                    }
                    if conversation.id.hasPrefix("g_") {
                        Text("New links last 30 days and work for accepted connections of a group admin.")
                            .font(.footnote).foregroundStyle(.secondary)
                    }
                }
                .confirmationDialog("Disable this group link?", isPresented: Binding(
                    get: { pendingInviteRevocation != nil },
                    set: { if !$0 { pendingInviteRevocation = nil } }
                ), titleVisibility: .visible) {
                    Button("Disable link", role: .destructive) {
                        guard let code = pendingInviteRevocation else { return }
                        pendingInviteRevocation = nil
                        revokeInvite(code)
                    }
                    Button("Cancel", role: .cancel) { pendingInviteRevocation = nil }
                } message: {
                    Text("Anyone with this link will no longer be able to use it. Current members stay in the group.")
                }
            }

    }

    @ViewBuilder
    private func groupContentPart10(_ detail: WireConversationSummary) -> some View {
            // members
    }

    @ViewBuilder
    private func groupContentPart11(_ detail: WireConversationSummary) -> some View {
            Section {
                // R2-D ITEM 9 - the search pill (web shows it past 8 members:
                // room-info-page.tsx:1425-1459, "Search members" placeholder).
                if detail.members.count > 8 {
                    HStack(spacing: 8) {
                        Image(systemName: "magnifyingglass")
                            .font(.system(size: 13))
                            .foregroundStyle(.secondary)
                        TextField("Search members", text: $memberQuery)
                            .font(.system(size: 13))
                            .autocorrectionDisabled()
                            .textInputAutocapitalization(.never)
                            .accessibilityLabel("Search members")
                        if !memberQuery.isEmpty {
                            Button {
                                memberQuery = ""
                            } label: {
                                Image(systemName: "xmark.circle.fill")
                                    .font(.system(size: 14))
                                    .foregroundStyle(.secondary)
                            }
                            .buttonStyle(.plain)
                            .accessibilityLabel("Clear member search")
                        }
                    }
                    .padding(.vertical, 2)
                }
                ForEach(visibleMembers(detail), id: \.id) { member in
                    memberRow(member, detail: detail)
                }
                // R2-D ITEM 9 - the honest empty state (web :1604-1609 copy).
                if detail.members.count > 8, visibleMembers(detail).isEmpty {
                    HStack(spacing: 6) {
                        Image(systemName: "magnifyingglass")
                            .font(.caption)
                        Text("No members match \u{201C}\(memberQuery.trimmingCharacters(in: .whitespaces))\u{201D}")
                            .font(.caption)
                    }
                    .foregroundStyle(.secondary)
                    .padding(.vertical, 4)
                }
            } header: {
                Text("Members")
            } footer: {
                if isAdmin {
                    Text("Tap a member for admin actions - promote, demote or remove.")
                }
            }

    }

    @ViewBuilder
    private func groupContentPart12(_ detail: WireConversationSummary) -> some View {
            if isAdmin {
                Section {
                    Button {
                        addMembersOpen = true
                    } label: {
                        Label("Add members", systemImage: "person.badge.plus")
                    }
                }
            }

    }

    @ViewBuilder
    private func groupContentPart13(_ detail: WireConversationSummary) -> some View {
            // R39 - Automations (keyword-triggered auto-replies). One
    }

    @ViewBuilder
    private func groupContentPart14(_ detail: WireConversationSummary) -> some View {
            // section (rows + optimistic switch + honest delete + create
    }

    @ViewBuilder
    private func groupContentPart15(_ detail: WireConversationSummary) -> some View {
            // sheet live in RoomIntegrationsSurfaces.swift). Admins manage;
    }

    @ViewBuilder
    private func groupContentPart16(_ detail: WireConversationSummary) -> some View {
            // members read rows or the honest manage caption (web parity).
    }

    @ViewBuilder
    private func groupContentPart17(_ detail: WireConversationSummary) -> some View {
            AutomationsSection(
                conversationId: conversation.id,
                viewerId: viewerId,
                isAdmin: isAdmin,
                session: session,
            )

    }

    @ViewBuilder
    private func groupContentPart18(_ detail: WireConversationSummary) -> some View {
            // R2-B - Webhooks (Discord-style incoming integrations, web
    }

    @ViewBuilder
    private func groupContentPart19(_ detail: WireConversationSummary) -> some View {
            // group-info-sheet parity): everyone copies ingest URLs, admins
    }

    @ViewBuilder
    private func groupContentPart20(_ detail: WireConversationSummary) -> some View {
            // create/delete.
    }

    @ViewBuilder
    private func groupContentPart21(_ detail: WireConversationSummary) -> some View {
            WebhooksSection(
                conversationId: conversation.id,
                viewerId: viewerId,
                isAdmin: isAdmin,
                session: session,
            )

    }

    @ViewBuilder
    private func groupContentPart22(_ detail: WireConversationSummary) -> some View {
            // leave
    }

    @ViewBuilder
    private func groupContentPart23(_ detail: WireConversationSummary) -> some View {
            Section {
                Button(role: .destructive) {
                    leaveOpen = true
                } label: {
                    Label("Leave group", systemImage: "rectangle.portrait.and.arrow.right")
                }
            } footer: {
                Text("If you are the last admin, the longest-standing member is promoted automatically.")
            }
    }

    private func groupContentStyled0(_ detail: WireConversationSummary) -> some View {
        groupContentStyled_view(detail)
        .listStyle(.insetGrouped)
        .scrollDismissesKeyboard(.immediately)
        .onChange(of: photoItem) { _, item in
            // R33-b - the picked photo flows through the avatar square
            // pipeline → /api/uploads → PATCH conversation photo.
            guard let item else { return }
            photoItem = nil
            let review = photoReview
            photoReview = nil
            uploadPhoto(item, review: review)
        }
    }

    private func groupContentStyled1(_ detail: WireConversationSummary) -> some View {
        groupContentStyled0(detail)
        .alert("Rename group", isPresented: $renameOpen) {
            TextField("Group name", text: $renameDraft)
            Button("Save") { rename() }
            Button("Cancel", role: .cancel) {}
        } message: {
            Text("1–48 characters.")
        }
        .confirmationDialog(
            "Announcement mode",
            isPresented: $broadcastOpen,
            titleVisibility: .visible,
        ) {
            Button(detail.broadcastMode == true ? "Turn off" : "Turn on") { toggleBroadcast() }
            Button("Cancel", role: .cancel) {}
        } message: {
            Text("Only admins can post while announcement mode is on.")
        }
        .confirmationDialog(
            "Disappearing messages",
            isPresented: $ttlOpen,
            titleVisibility: .visible,
        ) {
            if let reviewed = ttlReview, let active = reviewed.ttlSeconds {
                ForEach(Self.ttlPresets, id: \.seconds) { preset in
                    Button(preset.seconds == active ? preset.label + " (current)" : preset.label) {
                        if preset.seconds != active { setTtl(preset.seconds, reviewed: reviewed) }
                    }
                }
            }
            Button("Cancel", role: .cancel) {}
        } message: {
            Text("New messages in this group disappear after the selected time.")
        }
    }

    private func groupContentStyled2(_ detail: WireConversationSummary) -> some View {
        groupContentStyled1(detail)
        .confirmationDialog(
            "Slow mode",
            isPresented: $slowModeOpen,
            titleVisibility: .visible,
        ) {
            if let (previous, scope) = slowModeReview {
                ForEach(Self.slowModePresets, id: \.seconds) { preset in
                    Button(preset.seconds == previous ? preset.label + " (current)" : preset.label) {
                        setSlowMode(preset.seconds, reviewed: previous, scope: scope)
                    }
                }
            }
            Button("Cancel", role: .cancel) {}
        } message: {
            Text("Limits how often members can send (admins are exempt).")
        }
        .confirmationDialog(
            confirmAction?.kind.dialogTitle(confirmAction?.memberName ?? "") ?? "",
            isPresented: Binding(
                get: { confirmAction != nil },
                set: { if !$0 { confirmAction = nil } },
            ),
            titleVisibility: .visible,
        ) {
            switch confirmAction?.kind {
            case .promote:
                Button("Promote to admin") { runMemberAction() }
            case .demote:
                Button("Demote to member", role: .destructive) { runMemberAction() }
            case .kick:
                Button("Remove \(confirmAction?.memberName ?? "")", role: .destructive) { runMemberAction() }
            default:
                EmptyView()
            }
            Button("Cancel", role: .cancel) { confirmAction = nil }
        } message: {
            Text(conversation.id.hasPrefix("g_") && confirmAction?.kind == .kick
                ? "They will lose access to this group and cannot rejoin with a link."
                : (confirmAction?.kind.dialogMessage ?? ""))
        }
        .alert("Leave \"\(detail.name ?? "group")\"?", isPresented: $leaveOpen) {
            Button("Leave group", role: .destructive) { leave() }
            Button("Cancel", role: .cancel) {}
        } message: {
            Text("You will stop receiving messages from this group. Chat history stays for the others.")
        }
    }

    private func groupContentStyled3(_ detail: WireConversationSummary) -> some View {
        groupContentStyled2(detail)
        .sheet(isPresented: $addMembersOpen) {
            GroupMemberAddSheet(
                conversationId: conversation.id,
                existing: detail.members.map(\.id),
                session: session,
            ) { added in
                guard surfaceEpoch == session.sessionGeneration else { return }
                session.toasts.show(added == 0 ? "Selected people are already members" : "Added \(added) member\(added == 1 ? "" : "s")")
                session.noteInboxChanged()
                reloadDetail()
            }
        }
    }


    private func memberRow(_ member: WireConversationMember, detail: WireConversationSummary) -> some View {
        let seasonal = prefs.uiTheme.seasonalAppearance != nil
        let adminFill = seasonal ? PulseTheme.emberGlowTop : PulseTheme.emerald
        let adminInk = seasonal ? PulseTheme.emberGlowTop : PulseTheme.emeraldDeep
        return Button {
            guard isAdmin, member.id != viewerId else { return }
            PulseHaptics.tap()
            if member.role == "admin" {
                reviewMember(member, kind: .demote)
            } else {
                reviewMember(member, kind: .promote)
            }
        } label: {
            HStack(spacing: 12) {
                RowAvatar(
                    name: member.name,
                    colorName: member.color,
                    photoPath: member.avatar,
                    size: 40,
                )
                VStack(alignment: .leading, spacing: 2) {
                    HStack(spacing: 5) {
                        Text(member.name)
                            .font(.system(size: 14.5, weight: .semibold))
                            .foregroundStyle(PulseTheme.titleOnPanel)
                            .lineLimit(1)
                        PulseVerifiedMark(badge: member.verificationBadge)
                    }
                    if member.id == viewerId {
                        Text("You")
                            .font(.caption2)
                            .foregroundStyle(.secondary)
                    }
                }
                Spacer()
                // role chip (F-GR-02)
                Text(member.role == "admin" ? "Admin" : "Member")
                    .font(.caption2.weight(.bold))
                    .padding(.horizontal, 8)
                    .padding(.vertical, 3)
                    .background(Capsule().fill(member.role == "admin" ? adminFill.opacity(0.15) : Color.secondary.opacity(0.10)))
                    .foregroundStyle(member.role == "admin" ? adminInk : PulseTheme.textSecondary)
                // kick affordance - admins can remove NON-admin members
                // (kicking admins is rejected server-side; web hides it too)
                if isAdmin, member.role != "admin", member.id != viewerId {
                    Button {
                        reviewMember(member, kind: .kick)
                    } label: {
                        Image(systemName: "minus.circle.fill")
                            .font(.system(size: 20))
                            .foregroundStyle(Color.red.opacity(0.75))
                    }
                    .buttonStyle(.plain)
                    .accessibilityLabel("Remove \(member.name)")
                }
            }
            .padding(.vertical, 2)
            .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
        .disabled(busy)
        .accessibilityElement(children: .combine)
    }

    // actions

    @State private var renameDraft = ""

    private func requireSurface(_ epoch: UUID) throws {
        try Task.checkCancellation()
        guard surfaceEpoch == epoch, session.sessionGeneration == epoch else { throw CancellationError() }
    }

    private func acceptDetail(_ fresh: WireConversationSummary, notice: String? = nil) throws {
        guard fresh.id == conversation.id else {
            throw PulseAPIClient.Failure(kind: .server, message: "The response didn't match this group. Refresh group info.")
        }
        let epoch = session.sessionGeneration
        detail = fresh
        inviteCode = fresh.inviteCode
        if let notice { session.toasts.show(notice) }
        guard surfaceEpoch == epoch, session.sessionGeneration == epoch else { return }
        onDetailUpdated?(fresh)
    }

    private func mutate<Value: Sendable>(photo: Bool = false, optimistic: () -> Void = {},
        request: @escaping @MainActor (PulseAPIClient, String) async throws -> Value,
        apply: @escaping @MainActor (Value) throws -> Void) {
        let epoch = session.sessionGeneration, api = session.api, owner = viewerId, store = session.store
        func signed() -> Bool { session.ownsSignedRoomRead(api, generation: epoch, store: store) }
        guard signed(), surfaceEpoch == epoch, !inviteBusy, !Task.isCancelled,
              let ticket = mutationGate.begin(owner: epoch, resource: conversation.id) else { return }
        loadTicket = UUID()
        photoBusy = photo
        optimistic()
        mutationTask = Task { @MainActor in
            defer {
                if mutationGate.finish(ticket) { photoBusy = false; mutationTask = nil }
                // Even cancellation/lost transport can follow a committed change.
                if signed() { session.noteInboxChanged() }
            }
            do {
                try requireSurface(epoch)
                guard signed(), mutationGate.isCurrent(ticket, owner: session.sessionGeneration, resource: conversation.id) else { return }
                let result = try await request(api, owner)
                try requireSurface(epoch)
                guard signed(), mutationGate.isCurrent(ticket, owner: session.sessionGeneration, resource: conversation.id) else { return }
                loadTicket = UUID()
                try apply(result)
            } catch {
                guard signed(), surfaceEpoch == epoch, session.sessionGeneration == epoch, !Task.isCancelled,
                      mutationGate.isCurrent(ticket, owner: epoch, resource: conversation.id) else { return }
                session.toasts.show(RoomViewModel.describe(error))
                if (error as? PulseAPIClient.Failure)?.kind != .validation {
                    // Permission may have changed, or the reply may have been lost
                    // after commit. Do not leave stale controls as the only truth.
                    detail = nil; phase = .loading
                    reloadDetail()
                }
            }
        }
    }

    private var groupMetadataScope: PulseProfileSignedScope? {
        guard PulseWalletOperations.gatewayKey(session.api.baseURL) == PulseWalletOperations.gatewayKey(PulseEndpoints.gatewayURL) else { return nil }
        return PulseProfileSignedScope(session.sessionGeneration, session.api, viewer: session.viewer?.id, subject: conversation.id)
    }

    private func rename() {
        let name = renameDraft.trimmingCharacters(in: .whitespacesAndNewlines)
        let native = conversation.id.hasPrefix("g_"), previous = reviewedGroupName, original = metadataScope
        guard (1...(native ? 60 : 48)).contains(native ? name.unicodeScalars.count : name.utf16.count) else {
            session.toasts.show("Choose a group name within the allowed length.")
            return
        }
        mutate(request: { api, owner in
            if native {
                guard let previous, original != nil, original == groupMetadataScope else { throw CancellationError() }
                return try await api.reviewedGroupRename(room: conversation.id, previous: previous, name: name)
            }
            return try await api.patchConversation(conversation.id, requesterId: owner, name: name)
        }, apply: { fresh in
            if native, original != groupMetadataScope { throw CancellationError() }
            try acceptDetail(fresh, notice: "Group renamed")
        })
    }

    private func toggleBroadcast() {
        let native = conversation.id.hasPrefix("g_"), previous = reviewedAnnouncement, original = metadataScope
        let next = !(previous ?? (detail?.broadcastMode == true))
        mutate(request: { api, owner in
            if native {
                guard let previous, original != nil, original == groupMetadataScope else { throw CancellationError() }
                return try await api.reviewedGroupAnnouncement(room: conversation.id, previous: previous, on: next)
            }
            return try await api.patchConversation(conversation.id, requesterId: owner, broadcast: next)
        }, apply: { fresh in
            if native, original != groupMetadataScope { throw CancellationError() }
            try acceptDetail(fresh, notice: fresh.broadcastMode == true ? "Announcement mode on. Only admins can post." : "Announcement mode off.")
        })
    }

    private func leave() {
        let members = detail?.members ?? [], room = conversation.id
        let original = PulseProfileSignedScope(session.sessionGeneration, session.api, viewer: session.viewer?.id, subject: room)
        func ownsDeparture() -> Bool {
            original != nil && PulseProfileSignedScope(session.sessionGeneration, session.api, viewer: session.viewer?.id, subject: room) == original &&
                PulseWalletOperations.gatewayKey(session.api.baseURL) == PulseWalletOperations.gatewayKey(PulseEndpoints.gatewayURL)
        }
        guard ownsDeparture() else { return }
        mutate(request: { api, owner in
            guard ownsDeparture() else { throw CancellationError() }
            return try await api.leaveGroup(room, requesterId: owner)
        }, apply: { result in
            guard ownsDeparture() else { throw CancellationError() }
            guard result.ok == true else { throw PulseAPIClient.Failure(kind: .server, message: "Leaving was not confirmed. Refresh Chats before retrying.") }
            let promoted = result.promotedUserId.flatMap { id in members.first(where: { $0.id == id })?.name }
            session.toasts.show(promoted.map { "You left the group - \($0) is now an admin" } ?? "You left the group")
            onLeft()
        })
    }

    private func reviewMember(_ member: WireConversationMember, kind: MemberAction.Kind) {
        let room = conversation.id
        if room.hasPrefix("g_"), !["admin", "member"].contains(member.role ?? "") { return }
        let original = PulseProfileSignedScope(session.sessionGeneration, session.api, viewer: session.viewer?.id, subject: room)
        if room.hasPrefix("g_") && original == nil { return }
        confirmAction = .init(memberId: member.id, memberName: member.name, previousRole: member.role, scope: original, kind: kind)
    }

    private func runMemberAction() {
        guard let action = confirmAction else { return }
        confirmAction = nil
        if conversation.id.hasPrefix("g_") {
            let room = conversation.id
            guard let role = action.previousRole, let scope = action.scope else { return }
            func ownsReview() -> Bool {
                PulseProfileSignedScope(session.sessionGeneration, session.api, viewer: session.viewer?.id, subject: room) == scope &&
                    PulseWalletOperations.gatewayKey(session.api.baseURL) == PulseWalletOperations.gatewayKey(PulseEndpoints.gatewayURL)
            }
            guard ownsReview() else { return }
            let next: String? = action.kind == .kick ? nil : (action.kind == .promote ? "admin" : "member")
            mutate(request: { api, _ in
                guard ownsReview() else { throw CancellationError() }
                return try await api.reviewedGroupMemberChange(room: room, member: action.memberId, previous: role, next: next)
            }, apply: { result in
                guard ownsReview() else { throw CancellationError() }
                if let next, let result {
                    try acceptDetail(result, notice: "\(action.memberName) is now \(next == "admin" ? "an admin" : "a member")")
                } else {
                    session.toasts.show("\(action.memberName) removed from the group")
                    detail = nil; phase = .loading
                    reloadDetail()
                }
            })
            return
        }
        switch action.kind {
        case .promote, .demote:
            let role = action.kind == .promote ? "admin" : "member"
            mutate(request: { api, owner in
                try await api.setMemberRole(conversation.id, requesterId: owner, userId: action.memberId, role: role)
            }, apply: { fresh in
                try acceptDetail(fresh, notice: "\(action.memberName) is now \(role == "admin" ? "an admin" : "a member")")
            })
        case .kick:
            mutate(request: { api, owner in
                try await api.kickMember(conversation.id, requesterId: owner, userId: action.memberId)
            }, apply: { _ in
                // The removal is confirmed; a later roster fetch is a separate operation.
                session.toasts.show("\(action.memberName) removed from the group")
                detail = nil; phase = .loading
                reloadDetail()
            })
        }
    }

    private func retireSurfaceWork() {
        surfaceEpoch = nil; loadTicket = UUID(); inviteTicket = UUID()
        loadTask?.cancel(); loadTask = nil
        inviteTask?.cancel(); inviteTask = nil; inviteBusy = false
        mutationGate.cancel(); mutationTask?.cancel(); mutationTask = nil; photoBusy = false
        photoReview = nil; photoItem = nil; showGroupPhotoPicker = false
        pendingInviteRevocation = nil
    }

    private func revokeInvite(_ code: String) {
        let room = conversation.id
        guard isAdmin, inviteCode == code else { return }
        let original = PulseProfileSignedScope(session.sessionGeneration, session.api, viewer: session.viewer?.id, subject: room)
        guard original != nil else { return }
        mutate(request: { api, owner in
            guard PulseProfileSignedScope(session.sessionGeneration, api, viewer: owner, subject: room) == original else {
                throw CancellationError()
            }
            try await api.revokeReviewedGroupInvite(room, code: code)
            return true
        }, apply: { _ in
            guard PulseProfileSignedScope(session.sessionGeneration, session.api, viewer: session.viewer?.id, subject: room) == original else {
                throw CancellationError()
            }
            inviteCode = nil
            session.toasts.show("Invite link disabled.")
            reloadDetail()
        })
    }

    private func rotateInvite(regenerate: Bool) {
        let epoch = session.sessionGeneration, api = session.api, owner = viewerId, ticket = UUID()
        guard surfaceEpoch == epoch, !inviteBusy, !busy, isAdmin else { return }
        let reviewedCode = inviteCode
        let scope = PulseProfileSignedScope(epoch, api, viewer: owner, subject: conversation.id)
        guard scope != nil else { return }
        func ownsLink() -> Bool {
            PulseProfileSignedScope(session.sessionGeneration, session.api, viewer: session.viewer?.id, subject: conversation.id) == scope &&
                PulseWalletOperations.gatewayKey(session.api.baseURL) == PulseWalletOperations.gatewayKey(PulseEndpoints.gatewayURL)
        }
        inviteTicket = ticket
        inviteBusy = true // claim before launching; two taps cannot enqueue two rotations
        loadTicket = UUID()
        inviteTask = Task { @MainActor in
            defer { if inviteTicket == ticket { inviteBusy = false; inviteTask = nil } }
            do {
                guard surfaceEpoch == epoch, session.sessionGeneration == epoch, inviteTicket == ticket, !Task.isCancelled else { return }
                guard ownsLink() else { return }
                let next = try await api.inviteCreate(conversation.id, requesterId: owner, regenerate: regenerate, reviewedCode: reviewedCode)
                guard surfaceEpoch == epoch, session.sessionGeneration == epoch, inviteTicket == ticket, !Task.isCancelled, ownsLink() else { return }
                loadTicket = UUID() // a pre-rotation detail load cannot restore the retired code
                inviteCode = next
                PulseHaptics.success()
                session.toasts.show(regenerate ? "Invite link regenerated" : "Invite link created")
            } catch {
                guard surfaceEpoch == epoch, session.sessionGeneration == epoch, inviteTicket == ticket, !Task.isCancelled else { return }
                loadTicket = UUID()
                inviteCode = nil // an unconfirmed rotation may already have retired the displayed code
                session.toasts.show("Couldn't confirm the invite link. Get the current link again before sharing it.")
            }
        }
    }

    private func setTtl(_ seconds: Int, reviewed: WireConversationSummary) {
        ttlReview = nil
        mutate(request: { api, owner in
            try await api.setDisappearingTtl(conversation.id, userId: owner, ttlSeconds: seconds, reviewed: reviewed)
        }, apply: { fresh in
            guard let applied = fresh.ttlSeconds else {
                throw PulseAPIClient.Failure(kind: .server, message: "Disappearing-message setting couldn't be confirmed")
            }
            try acceptDetail(fresh, notice: applied == 0 ? "Disappearing messages off" : "New messages disappear after \(Self.ttlLabel(applied).lowercased())")
        })
    }

    private func setSlowMode(_ seconds: Int, reviewed: Int, scope: PulseProfileSignedScope) {
        slowModeReview = nil
        guard groupMetadataScope == scope else { return }
        mutate(request: { api, owner in
            try await api.setSlowMode(conversation.id, userId: owner, seconds: seconds, reviewedSeconds: reviewed)
        }, apply: { applied in
            detail?.slowModeSeconds = applied
            if let detail { onDetailUpdated?(detail) }
        })
    }

    /// Preserve the existing immediate device-local comfort preference; only
    /// the matching server acknowledgement may adopt its mirror afterward.
    private func setMyScreenPrivacy(_ on: Bool) {
        guard surfaceEpoch == session.sessionGeneration, prefs.viewer?.id == viewerId else { return }
        prefs.setScreenPrivacy(conversationId: conversation.id, on: on)
    }

    private func setRoomScreenPrivacy(_ on: Bool, reviewed: Bool) {
        mutate(request: { api, _ in
            try await api.setReviewedRoomScreenPrivacy(conversation.id, expected: reviewed, on: on)
        }, apply: { fresh in try acceptDetail(fresh) })
    }

    private func beginGroupPhotoSelection(_ detail: WireConversationSummary) {
        guard isAdmin, !photoBusy, surfaceEpoch == session.sessionGeneration, detail.id == conversation.id,
              let scope = PulseProfileSignedScope(session.sessionGeneration, session.api, viewer: session.viewer?.id, subject: detail.id),
              PulseWalletOperations.gatewayKey(session.api.baseURL) == PulseWalletOperations.gatewayKey(PulseEndpoints.gatewayURL) else { return }
        photoReview = GroupPhotoReview(scope: scope, previous: detail.photo)
        showGroupPhotoPicker = true
    }

    private func uploadPhoto(_ item: PhotosPickerItem, review: GroupPhotoReview?) {
        guard let review else { return }
        let epoch = session.sessionGeneration, room = conversation.id
        func ownsReview() -> Bool {
            PulseProfileSignedScope(session.sessionGeneration, session.api, viewer: session.viewer?.id, subject: room) == review.scope &&
                PulseWalletOperations.gatewayKey(session.api.baseURL) == PulseWalletOperations.gatewayKey(PulseEndpoints.gatewayURL)
        }
        guard ownsReview() else { return }
        mutate(photo: true, request: { api, owner in
            let photo = try await item.loadTransferable(type: PulsePickedPhoto.self)
            try requireSurface(epoch)
            guard ownsReview() else { throw CancellationError() }
            guard let photo, let jpeg = PulseAvatarImage.jpegData(from: photo.jpeg) else {
                throw PulseAPIClient.Failure(kind: .validation, message: "Couldn't read that image - try another one")
            }
            if room.hasPrefix("g_") {
                let selected = try await api.uploadReviewedGroupPhoto(jpeg)
                try requireSurface(epoch)
                guard ownsReview() else { throw CancellationError() }
                return try await api.setReviewedGroupPhoto(room: room, previous: review.previous, selected: selected)
            }
            let selected = try await api.uploadMedia(dataUrl: PulseAvatarImage.dataUrl(jpeg))
            try requireSurface(epoch)
            guard ownsReview() else { throw CancellationError() }
            return try await api.patchConversation(room, requesterId: owner, photo: try PulseAvatarImage.managedPath(selected))
        }, apply: { fresh in
            guard ownsReview() else { throw CancellationError() }
            try acceptDetail(fresh, notice: "Photo updated")
        })
    }

    // preset ladders (backend-verbatim)

    struct Preset {
        let seconds: Int
        let label: String
    }

    /// PATCH disappearing route TTL_PRESETS: off · 24h · 7d · 30d.
    static let ttlPresets: [Preset] = [
        .init(seconds: 0, label: "Off"),
        .init(seconds: 86_400, label: "24 hours"),
        .init(seconds: 604_800, label: "7 days"),
        .init(seconds: 2_592_000, label: "30 days"),
    ]

    /// PATCH slow-mode route SLOW_MODE_PRESETS: 0/5/10/30/60/300.
    static let slowModePresets: [Preset] = [
        .init(seconds: 0, label: "Off"),
        .init(seconds: 5, label: "5 seconds"),
        .init(seconds: 10, label: "10 seconds"),
        .init(seconds: 30, label: "30 seconds"),
        .init(seconds: 60, label: "1 minute"),
        .init(seconds: 300, label: "5 minutes"),
    ]

    static func ttlLabel(_ seconds: Int?) -> String {
        guard let seconds, seconds > 0 else { return "Off" }
        switch seconds {
        case 86_400: return "24 hours"
        case 604_800: return "7 days"
        case 2_592_000: return "30 days"
        default: return "\(seconds)s"
        }
    }

    static func slowModeLabel(_ seconds: Int?) -> String {
        guard let seconds, seconds > 0 else { return "Off" }
        switch seconds {
        case 60: return "1 minute"
        case 300: return "5 minutes"
        default: return "\(seconds)s"
        }
    }
}

extension GroupInfoView.MemberAction.Kind {
    var dialogTitle: (String) -> String {
        switch self {
        case .promote: return { "Promote \($0) to admin?" }
        case .demote: return { "Demote \($0)?" }
        case .kick: return { _ in "Remove member?" }
        }
    }
    var dialogMessage: String {
        switch self {
        case .promote: return "Admins can rename the group, add and remove members, and toggle announcement mode."
        case .demote: return "They will keep their chat history but lose admin powers."
        case .kick: return "They will leave the group immediately. Their chat history stays."
        }
    }
}

// roster picker (web room-member-add.tsx parity)

/// Admin-only "add members" - full identity roster minus existing members,
/// multi-select, POST /members { userIds } in one shot.
struct GroupMemberAddSheet: View {
    let conversationId: String
    let existing: [String]
    @ObservedObject var session: PulseSession
    var onAdded: (Int) -> Void

    @Environment(\.dismiss) private var dismiss
    @Environment(\.pulseBotanicalTheme) private var botanicalTheme
    @Environment(\.colorScheme) private var systemScheme
    private var seasonal: Bool { botanicalTheme.seasonalAppearance != nil }
    private var accent: Color { seasonal ? PulseTheme.emberGlowTop : PulseTheme.accent }
    @State private var users: [WireUser] = []
    @State private var picked: Set<String> = []
    @State private var query = ""
    @State private var phase: Phase = .loading
    @State private var mutationGate = PulseMutationGate()
    @State private var mutationTask: Task<Void, Never>?
    @State private var loadTask: Task<Void, Never>?
    @State private var surfaceEpoch: UUID?
    @State private var loadTicket = UUID()
    private var adding: Bool { mutationGate.isBusy }
    private var canAdd: Bool {
        if case .ready = phase { return !picked.isEmpty && !adding }
        return false
    }

    enum Phase { case loading, ready, failed(String) }

    private var candidates: [WireUser] {
        let existingSet = Set(existing)
        let needle = query.trimmingCharacters(in: .whitespaces).lowercased()
        return users
            .filter { !existingSet.contains($0.id) }
            .filter { needle.isEmpty || $0.name.lowercased().contains(needle) || ($0.username ?? "").lowercased().contains(needle) }
    }

    var body: some View {
        NavigationStack {
            Group {
                switch phase {
                case .loading:
                    ProgressView("Loading contacts").frame(maxWidth: .infinity, maxHeight: .infinity)
                case .failed(let message):
                    VStack {
                        ContentUnavailableCompat(title: "Can't load contacts", systemImage: "wifi.exclamationmark", note: message)
                        Button("Retry") { retryLoad() }.buttonStyle(.borderedProminent)
                    }
                case .ready:
                    if candidates.isEmpty {
                        if query.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty {
                            ContentUnavailableCompat(title: "No one to add", systemImage: "person.2", note: "Everyone on this Pulse is already in the group.")
                        } else {
                            ContentUnavailableCompat(title: "No matching contacts", systemImage: "magnifyingglass", note: "Try another name or handle.")
                        }
                    } else {
                        List(candidates) { user in
                            let isSelected = picked.contains(user.id)
                            Button {
                                if picked.contains(user.id) {
                                    picked.remove(user.id)
                                } else {
                                    picked.insert(user.id)
                                }
                                PulseHaptics.tap()
                            } label: {
                                HStack(spacing: 12) {
                                    RowAvatar(name: user.name, colorName: user.color, photoPath: user.avatar, size: 38)
                                    VStack(alignment: .leading, spacing: 1) {
                                        Text(user.name).font(.subheadline.weight(.semibold))
                                        if let handle = user.username {
                                            Text("@\(handle)").font(.caption2).foregroundStyle(.secondary)
                                        }
                                    }
                                    Spacer()
                                    Image(systemName: isSelected ? "checkmark.circle.fill" : "circle")
                                        .font(.system(size: 20))
                                        .foregroundStyle(isSelected ? accent : Color.secondary)
                                        .accessibilityHidden(true)
                                }
                            }
                            .buttonStyle(.plain)
                            .accessibilityAddTraits(isSelected ? .isSelected : [])
                            .listRowBackground(seasonal
                                ? (isSelected ? accent.opacity(0.11) : PulseTheme.emberChrome)
                                : nil)
                        }
                        .listStyle(.plain)
                        .scrollContentBackground(seasonal ? .hidden : .automatic)
                    }
                }
            }
            .background {
                if seasonal { PulseSeasonalBackdrop().ignoresSafeArea() }
            }
            .disabled(adding)
            .navigationTitle("Add members")
            .navigationBarTitleDisplayMode(.inline)
            .searchable(text: $query, prompt: "Search name or @handle")
            .toolbar {
                ToolbarItem(placement: .cancellationAction) {
                    Button("Cancel") { dismiss() }
                }
                ToolbarItem(placement: .topBarTrailing) {
                    Button {
                        add()
                    } label: {
                        if adding {
                            ProgressView().controlSize(.small)
                        } else {
                            Text(picked.isEmpty ? "Add" : "Add (\(picked.count))")
                                .font(.subheadline.weight(.semibold))
                        }
                    }
                    .disabled(!canAdd)
                }
            }
        }
        .environment(\.colorScheme, seasonal ? .dark : systemScheme)
        .tint(accent)
        .presentationDetents([.medium, .large])
        .task {
            guard !Task.isCancelled else { return }
            surfaceEpoch = session.sessionGeneration
            await load()
        }
        .onDisappear { retireWork() }
        .onChange(of: session.sessionGeneration) { _, _ in
            retireWork(); users = []; picked = []; phase = .loading
            dismiss()
        }
    }

    private func retireWork() {
        surfaceEpoch = nil; loadTicket = UUID()
        loadTask?.cancel(); loadTask = nil
        mutationGate.cancel(); mutationTask?.cancel(); mutationTask = nil
    }

    private func retryLoad() {
        let epoch = session.sessionGeneration
        guard surfaceEpoch == epoch, !adding else { return }
        loadTask?.cancel()
        loadTask = Task { @MainActor in
            guard !Task.isCancelled, surfaceEpoch == epoch, session.sessionGeneration == epoch else { return }
            await load()
        }
    }

    private func load() async {
        let epoch = session.sessionGeneration, api = session.api, owner = session.viewer?.id ?? "", store = session.store
        guard session.ownsSignedRoomRead(api, generation: epoch, store: store), surfaceEpoch == epoch, !adding, !Task.isCancelled else { return }
        let ticket = UUID(); loadTicket = ticket
        phase = .loading
        do {
            let all = try await api.users()
            guard !Task.isCancelled, surfaceEpoch == epoch, session.ownsSignedRoomRead(api, generation: epoch, store: store), loadTicket == ticket else { return }
            users = all.filter { $0.id != owner && !existing.contains($0.id) }
            picked.formIntersection(Set(users.map(\.id)))
            phase = .ready
        } catch {
            guard !Task.isCancelled, surfaceEpoch == epoch, session.ownsSignedRoomRead(api, generation: epoch, store: store), loadTicket == ticket else { return }
            phase = .failed(RoomViewModel.describe(error))
        }
    }

    private func add() {
        let epoch = session.sessionGeneration, api = session.api, owner = session.viewer?.id ?? ""
        let ids = picked.sorted()
        let original = PulseProfileSignedScope(epoch, api, viewer: owner, subject: conversationId)
        func ownsSelection() -> Bool {
            original != nil && PulseProfileSignedScope(session.sessionGeneration, session.api, viewer: session.viewer?.id, subject: conversationId) == original &&
                PulseWalletOperations.gatewayKey(session.api.baseURL) == PulseWalletOperations.gatewayKey(PulseEndpoints.gatewayURL)
        }
        guard ownsSelection(), surfaceEpoch == epoch, !owner.isEmpty, canAdd,
              let ticket = mutationGate.begin(owner: epoch, resource: conversationId) else { return }
        loadTicket = UUID()
        mutationTask = Task { @MainActor in
            defer {
                if mutationGate.finish(ticket) { mutationTask = nil }
                if session.sessionGeneration == epoch { session.noteInboxChanged() }
            }
            do {
                guard !Task.isCancelled, surfaceEpoch == epoch, session.sessionGeneration == epoch,
                      mutationGate.isCurrent(ticket, owner: epoch, resource: conversationId) else { return }
                guard ownsSelection() else { return }
                let added = try await api.addMembers(conversationId, requesterId: owner, userIds: ids)
                guard ownsSelection(), !Task.isCancelled, surfaceEpoch == epoch, session.sessionGeneration == epoch,
                      mutationGate.isCurrent(ticket, owner: epoch, resource: conversationId) else { return }
                onAdded(added.count)
                if surfaceEpoch == epoch, session.sessionGeneration == epoch { dismiss() }
            } catch {
                guard !Task.isCancelled, surfaceEpoch == epoch, session.sessionGeneration == epoch,
                      mutationGate.isCurrent(ticket, owner: epoch, resource: conversationId) else { return }
                session.toasts.show(RoomViewModel.describe(error))
            }
        }
    }
}


/// The Mirror sheet uses the same reviewed upload and comparison receipt as
/// full group settings, without silently overwriting a newer admin choice.
@MainActor
struct MirrorNativeGroupPhotoEditor: View {
    @ObservedObject var session: PulseSession
    let room: String
    let title: String
    let currentPhoto: String?
    let canEdit: Bool
    let onChanged: () -> Void

    @Environment(\.scenePhase) private var phase
    @State private var showingPicker = false
    @State private var item: PhotosPickerItem?
    @State private var review: Review?
    @State private var acknowledged: Acknowledged?
    @State private var task: Task<Void, Never>?
    @State private var request: UUID?
    @State private var note: String?

    private struct Review {
        let scope: PulseProfileSignedScope
        let previous: String?
    }
    private struct Acknowledged {
        let oldPhoto: String?
        let newPhoto: String
    }
    private var displayedPhoto: String? {
        if let acknowledged, currentPhoto == acknowledged.oldPhoto { return acknowledged.newPhoto }
        return currentPhoto
    }
    private var scope: PulseProfileSignedScope? {
        guard session.ready,
              PulseWalletOperations.gatewayKey(session.api.baseURL) == PulseWalletOperations.gatewayKey(PulseEndpoints.gatewayURL) else { return nil }
        return PulseProfileSignedScope(session.sessionGeneration, session.api, viewer: session.viewer?.id, subject: room)
    }

    var body: some View {
        HStack(spacing: 12) {
            RowAvatar(name: title, photoPath: displayedPhoto, size: 50, groupID: room, avatarShape: .squircle)
                .accessibilityHidden(true)
            if canEdit {
                VStack(alignment: .leading, spacing: 4) {
                    Button {
                        guard let scope, session.isForeground, phase == .active, request == nil else { return }
                        review = Review(scope: scope, previous: displayedPhoto)
                        note = nil
                        showingPicker = true
                    } label: {
                        Label(displayedPhoto == nil ? "Add group photo" : "Change group photo", systemImage: "photo")
                    }
                    .disabled(scope == nil || request != nil)
                    if request != nil { ProgressView().controlSize(.small).accessibilityLabel("Updating group photo") }
                    if let note { Text(note).font(.caption).foregroundStyle(.secondary) }
                }
            }
            Spacer(minLength: 0)
        }
        .photosPicker(isPresented: $showingPicker, selection: $item, matching: .images)
        .onChange(of: item) { _, picked in
            guard let picked, let reviewed = review else { return }
            item = nil; review = nil
            begin(picked, reviewed)
        }
        .onChange(of: scope) { _, _ in acknowledged = nil; note = nil; retire() }
        .onChange(of: canEdit) { _, admin in if !admin { retire() } }
        .onChange(of: phase) { _, phase in if phase == .background { retire() } }
        .onDisappear { retire() }
    }

    private func begin(_ item: PhotosPickerItem, _ reviewed: Review) {
        guard canEdit, request == nil, scope == reviewed.scope else { return }
        let ticket = UUID(), client = session.api
        request = ticket
        task = Task { @MainActor in
            func owns() -> Bool {
                !Task.isCancelled && request == ticket && canEdit && scope == reviewed.scope && phase != .background
            }
            defer {
                if request == ticket { request = nil; task = nil }
            }
            do {
                guard let raw = try await item.loadTransferable(type: PulsePickedPhoto.self),
                      let jpeg = PulseAvatarImage.jpegData(from: raw.jpeg) else {
                    if owns() { note = "Could not read that photo." }
                    return
                }
                guard owns() else { return }
                let selected = try await client.uploadReviewedGroupPhoto(jpeg)
                guard owns() else { return }
                let result = try await client.setReviewedGroupPhoto(room: room, previous: reviewed.previous, selected: selected)
                guard owns(), result.photo == selected else { return }
                acknowledged = Acknowledged(oldPhoto: reviewed.previous, newPhoto: selected)
                note = "Group photo updated."
                session.noteInboxChanged()
                onChanged()
            } catch {
                guard owns() else { return }
                // The response could have been lost; refresh, never resend.
                note = RoomViewModel.describe(error)
                session.noteInboxChanged()
                onChanged()
            }
        }
    }

    private func retire() {
        request = nil
        task?.cancel(); task = nil
        review = nil; item = nil; showingPicker = false
    }
}


/// The Mirror room sheet keeps join credentials in this admin-only
/// presentation, never in its inbox model or cross-device clipboard.
@MainActor
struct MirrorNativeGroupInviteEditor: View {
    @ObservedObject var session: PulseSession
    let room: String

    @Environment(\.scenePhase) private var phase
    @State private var loaded = false
    @State private var code: String?
    @State private var note: String?
    @State private var confirming: LinkAction?
    @State private var token: UUID?
    @State private var actionTask: Task<Void, Never>?
    @State private var refresh = UUID()

    private enum LinkAction {
        case create, replace(String), revoke(String)
    }
    private struct ReadKey: Equatable {
        let scope: PulseProfileSignedScope?
        let active: Bool
        let refresh: UUID
    }
    private var key: ReadKey {
        let api = session.api
        let signed = session.ready && PulseWalletOperations.gatewayKey(api.baseURL) == PulseWalletOperations.gatewayKey(PulseEndpoints.gatewayURL)
        return ReadKey(scope: signed ? PulseProfileSignedScope(session.sessionGeneration, api, viewer: session.viewer?.id, subject: room) : nil,
                       active: phase == .active && session.isForeground, refresh: refresh)
    }

    var body: some View {
        let attempt = key
        VStack(alignment: .leading, spacing: 8) {
            Text("Invite link").font(.subheadline.weight(.semibold))
            if !loaded {
                if let note {
                    Text(note).font(.footnote).foregroundStyle(.secondary)
                    Button("Reload link") { refresh = UUID() }
                } else {
                    ProgressView().controlSize(.small).accessibilityLabel("Checking the group link")
                }
            } else if let code {
                Button("Copy link") {
                    guard attempt == key, attempt.active, attempt.scope != nil else { return }
                    PulseClipboard.copyGroupInvite(code)
                    note = "Invite link copied."
                }.disabled(token != nil)
                HStack {
                    Button("Replace link") { confirming = .replace(code) }
                    Button("Disable link", role: .destructive) { confirming = .revoke(code) }
                }.disabled(token != nil)
                if let note { Text(note).font(.footnote).foregroundStyle(.secondary) }
            } else {
                Button("Create invite link") { perform(.create) }.disabled(token != nil)
                Text("New links last 30 days and work for accepted connections of a group admin.")
                    .font(.footnote).foregroundStyle(.secondary)
            }
        }
        .task(id: attempt) {
            code = nil; loaded = false; note = nil
            guard attempt.active, attempt.scope != nil else { return }
            let api = session.api
            do {
                let detail = try await api.conversationDetail(id: room, userId: api.userId, rejectsRedirects: true)
                guard !Task.isCancelled, attempt == key else { return }
                guard detail.members.contains(where: { $0.id == api.userId && $0.role == "admin" }) else {
                    note = "Only current group admins can manage this link."
                    return
                }
                code = detail.inviteCode
                loaded = true
            } catch {
                if !Task.isCancelled, attempt == key { note = "Could not check the current group link." }
            }
        }
        .onChange(of: attempt.scope) { _, _ in cancel() }
        .onChange(of: attempt.active) { _, active in if !active { cancel() } }
        .onDisappear { cancel() }
        .confirmationDialog("Change the current link?", isPresented: Binding(
            get: { confirming != nil }, set: { if !$0 { confirming = nil } }
        ), titleVisibility: .visible) {
            if let action = confirming {
                switch action {
                case .replace:
                    Button("Replace link", role: .destructive) { confirming = nil; perform(action) }
                case .revoke:
                    Button("Disable link", role: .destructive) { confirming = nil; perform(action) }
                case .create: EmptyView()
                }
            }
            Button("Cancel", role: .cancel) { confirming = nil }
        } message: {
            Text("The old link will stop working. Current members stay in the group.")
        }
    }

    private func perform(_ action: LinkAction) {
        let original = key
        guard loaded, original.active, original.scope != nil, token == nil else { return }
        let api = session.api, request = UUID()
        token = request
        actionTask = Task { @MainActor in
            defer { if token == request { token = nil; actionTask = nil } }
            do {
                let next: String?
                switch action {
                case .create:
                    next = try await api.inviteCreate(room, requesterId: api.userId, regenerate: false)
                case .replace(let previous):
                    next = try await api.inviteCreate(room, requesterId: api.userId, regenerate: true, reviewedCode: previous)
                case .revoke(let previous):
                    try await api.revokeReviewedGroupInvite(room, code: previous)
                    next = nil
                }
                guard !Task.isCancelled, token == request, original == key else { return }
                code = next
                note = next == nil ? "Invite link disabled." : "Invite link ready."
            } catch {
                guard !Task.isCancelled, token == request, original == key else { return }
                code = nil; loaded = false
                note = "The link change was not confirmed. Reload the current link before trying again."
            }
        }
    }

    private func cancel() {
        token = nil
        actionTask?.cancel(); actionTask = nil
        confirming = nil; code = nil; loaded = false
    }
}


/// Role changes from the Mirror roster use the same exact review as full
/// group settings. One roster row cannot dispatch another member's action.
@MainActor
struct MirrorNativeMemberActions: View {
    @ObservedObject var session: PulseSession
    let room: String
    let member: WireConversationMember
    let onChanged: () -> Void

    @Environment(\.scenePhase) private var phase
    @State private var review: Review?
    @State private var task: Task<Void, Never>?
    @State private var ticket: UUID?
    @State private var unavailable = false

    private struct Review {
        let scope: PulseProfileSignedScope
        let memberId: String
        let role: String
        let next: String?
    }
    private var scope: PulseProfileSignedScope? {
        guard session.ready,
              PulseWalletOperations.gatewayKey(session.api.baseURL) == PulseWalletOperations.gatewayKey(PulseEndpoints.gatewayURL) else { return nil }
        return PulseProfileSignedScope(session.sessionGeneration, session.api, viewer: session.viewer?.id, subject: room)
    }

    var body: some View {
        Menu {
            if member.role == "member" {
                Button("Promote to admin") { prepare("admin") }
                Button("Remove member", role: .destructive) { prepare(nil) }
            } else if member.role == "admin" {
                Button("Demote to member") { prepare("member") }
            }
        } label: {
            if ticket != nil { ProgressView().controlSize(.small) }
            else { Image(systemName: "ellipsis.circle").accessibilityLabel("Manage \(member.name)") }
        }
        .disabled(ticket != nil || scope == nil || unavailable)
        .confirmationDialog("Change \(member.name)’s membership?", isPresented: Binding(
            get: { review != nil }, set: { if !$0 { review = nil } }
        ), titleVisibility: .visible) {
            if let review {
                let label = review.next == nil ? "Remove member" : (review.next == "admin" ? "Promote to admin" : "Demote to member")
                Button(label, role: review.next == "admin" ? nil : .destructive) { run(review) }
            }
            Button("Cancel", role: .cancel) { review = nil }
        } message: {
            if review?.next == nil { Text("They will lose access and cannot rejoin with a link.") }
            else if review?.next == "admin" { Text("They will be able to manage this group.") }
            else { Text("They will stay in the group but no longer be an admin.") }
        }
        .onChange(of: scope) { _, _ in retire(); unavailable = false }
        .onChange(of: phase) { _, next in if next == .background { retire() } }
        .onChange(of: member.role) { _, _ in review = nil; unavailable = false }
        .onDisappear { retire() }
    }

    private func prepare(_ next: String?) {
        guard let scope, let role = member.role, phase == .active, session.isForeground,
              session.viewer?.id != member.id, ["admin", "member"].contains(role), ticket == nil else { return }
        review = Review(scope: scope, memberId: member.id, role: role, next: next)
    }

    private func run(_ reviewed: Review) {
        review = nil
        guard scope == reviewed.scope, reviewed.memberId == member.id, reviewed.role == member.role,
              phase == .active, session.isForeground, ticket == nil else { return }
        let original = UUID(), client = session.api
        ticket = original
        task = Task { @MainActor in
            defer { if ticket == original { task = nil; ticket = nil } }
            func owns() -> Bool {
                !Task.isCancelled && ticket == original && scope == reviewed.scope &&
                    reviewed.memberId == member.id && phase != .background
            }
            do {
                guard owns() else { return }
                _ = try await client.reviewedGroupMemberChange(room: room, member: reviewed.memberId,
                    previous: reviewed.role, next: reviewed.next)
                guard owns() else { return }
                unavailable = true // wait for a fresh roster, never reuse the old reviewed role
                session.toasts.show(reviewed.next == nil ? "Removed from the group." : "Group role updated.")
                session.noteInboxChanged()
                onChanged()
            } catch {
                guard owns() else { return }
                session.toasts.show(RoomViewModel.describe(error))
                session.noteInboxChanged()
                onChanged()
            }
        }
    }

    private func retire() { ticket = nil; review = nil; task?.cancel(); task = nil }
}


@MainActor
struct MirrorNativeGroupMembershipEditor: View {
    @ObservedObject var session: PulseSession
    let room: String
    let members: [WireConversationMember]
    let canAdd: Bool
    let onChanged: () -> Void
    let onLeft: () -> Void

    @Environment(\.scenePhase) private var phase
    @State private var add = false
    @State private var leaveReview: PulseProfileSignedScope?
    @State private var leaving = false
    @State private var task: Task<Void, Never>?
    private var scope: PulseProfileSignedScope? {
        guard session.ready,
              PulseWalletOperations.gatewayKey(session.api.baseURL) == PulseWalletOperations.gatewayKey(PulseEndpoints.gatewayURL) else { return nil }
        return PulseProfileSignedScope(session.sessionGeneration, session.api, viewer: session.viewer?.id, subject: room)
    }

    var body: some View {
        HStack {
            if canAdd { Button("Add members") { if scope != nil { add = true } }.disabled(leaving) }
            Button("Leave group", role: .destructive) {
                if phase == .active, session.isForeground { leaveReview = scope }
            }.disabled(leaving || scope == nil)
            if leaving { ProgressView().controlSize(.small).accessibilityLabel("Leaving group") }
        }
        .sheet(isPresented: $add) {
            GroupMemberAddSheet(conversationId: room, existing: members.map(\.id), session: session) { count in
                session.toasts.show(count == 0 ? "Selected people are already members." : "Added \(count) member\(count == 1 ? "" : "s").")
                onChanged()
            }
        }
        .confirmationDialog("Leave this group?", isPresented: Binding(
            get: { leaveReview != nil }, set: { if !$0 { leaveReview = nil } }
        ), titleVisibility: .visible) {
            if let leaveReview {
                Button("Leave group", role: .destructive) { leave(leaveReview) }
            }
            Button("Cancel", role: .cancel) { leaveReview = nil }
        } message: {
            Text("You’ll stop receiving group messages. Chat history stays for the other members, and an invite link won’t restore your membership.")
        }
        .onChange(of: scope) { _, _ in retire() }
        .onChange(of: phase) { _, state in if state == .background { retire() } }
        .onDisappear { retire() }
    }

    private func leave(_ original: PulseProfileSignedScope) {
        leaveReview = nil
        guard scope == original, !leaving, phase == .active, session.isForeground else { return }
        let client = session.api
        leaving = true
        task = Task { @MainActor in
            defer {
                if !Task.isCancelled, scope == original { leaving = false; task = nil }
            }
            do {
                let receipt = try await client.leaveGroup(room, requesterId: client.userId)
                guard !Task.isCancelled, scope == original, receipt.ok == true else { return }
                session.noteInboxChanged()
                session.toasts.show("You left the group.")
                onLeft()
            } catch {
                guard !Task.isCancelled, scope == original else { return }
                session.toasts.show(RoomViewModel.describe(error))
                session.noteInboxChanged()
                onChanged()
            }
        }
    }

    private func retire() {
        add = false; leaveReview = nil; leaving = false
        task?.cancel(); task = nil
    }
}

/// Admin-only group metadata in the Mirror room sheet. A confirmation
/// retains the exact previous setting and the signed scope that showed it.
@MainActor
struct MirrorNativeGroupMetadataEditor: View {
    @ObservedObject var session: PulseSession
    let room: String
    let onChanged: () -> Void
    @Environment(\.scenePhase) private var phase
    @State private var detail: WireConversationSummary?
    @State private var note: String?
    @State private var nameDraft = ""
    @State private var renameOpen = false
    @State private var modeOpen = false
    @State private var review: Review?
    @State private var job: Task<Void, Never>?
    @State private var request: UUID?
    @State private var reload = UUID()

    private struct Review {
        let scope: PulseProfileSignedScope
        let name: String
        let broadcast: Bool
    }
    private struct Key: Equatable {
        let scope: PulseProfileSignedScope?
        let refresh: UUID
        let active: Bool
    }
    private var key: Key {
        let api = session.api
        let signed = session.ready && PulseWalletOperations.gatewayKey(api.baseURL) == PulseWalletOperations.gatewayKey(PulseEndpoints.gatewayURL)
        return Key(scope: signed ? PulseProfileSignedScope(session.sessionGeneration, api, viewer: session.viewer?.id, subject: room) : nil,
                   refresh: reload, active: phase == .active && session.isForeground)
    }

    var body: some View {
        let attempt = key
        VStack(alignment: .leading, spacing: 8) {
            if let detail, let name = detail.name, let mode = detail.broadcastMode, let scope = attempt.scope {
                Text(name).font(.subheadline.weight(.semibold))
                HStack {
                    Button("Rename") {
                        guard attempt == key, attempt.active else { return }
                        review = Review(scope: scope, name: name, broadcast: mode)
                        nameDraft = name; renameOpen = true
                    }
                    Button(mode ? "Turn off announcements" : "Turn on announcements") {
                        guard attempt == key, attempt.active else { return }
                        review = Review(scope: scope, name: name, broadcast: mode)
                        modeOpen = true
                    }
                }.disabled(request != nil)
            } else if note != nil {
                Button("Reload group settings") { reload = UUID() }
            } else {
                ProgressView().controlSize(.small).accessibilityLabel("Loading group settings")
            }
            if let note { Text(note).font(.footnote).foregroundStyle(.secondary) }
        }
        .task(id: attempt) {
            detail = nil; note = nil
            guard attempt.active, attempt.scope != nil else { return }
            let client = session.api
            do {
                let fresh = try await client.conversationDetail(id: room, userId: client.userId, rejectsRedirects: true)
                guard !Task.isCancelled, attempt == key else { return }
                if fresh.members.contains(where: { $0.id == client.userId && $0.role == "admin" }),
                   let name = fresh.name, !name.isEmpty, fresh.broadcastMode != nil {
                    detail = fresh
                } else { note = "Group settings could not be reviewed." }
            } catch {
                if !Task.isCancelled, attempt == key { note = "Could not check the current group settings." }
            }
        }
        .alert("Rename group", isPresented: $renameOpen) {
            TextField("Group name", text: $nameDraft)
            Button("Save") { save(name: nameDraft) }
            Button("Cancel", role: .cancel) { review = nil }
        }
        .confirmationDialog("Change announcement mode?", isPresented: $modeOpen, titleVisibility: .visible) {
            Button(review?.broadcast == true ? "Turn off" : "Turn on") { save(name: nil) }
            Button("Cancel", role: .cancel) { review = nil }
        } message: {
            Text(review?.broadcast == true ? "All current members can post again." : "Only group admins will be able to post.")
        }
        .onChange(of: attempt.scope) { _, _ in retire() }
        .onChange(of: attempt.active) { _, active in if !active { retire() } }
        .onDisappear { retire() }
    }

    private func save(name: String?) {
        let attempt = key
        guard let review, attempt.scope == review.scope, attempt.active, request == nil else { return }
        self.review = nil
        let client = session.api, ticket = UUID()
        request = ticket
        job = Task { @MainActor in
            defer { if request == ticket { request = nil; job = nil } }
            do {
                let fresh: WireConversationSummary
                if let name { fresh = try await client.reviewedGroupRename(room: room, previous: review.name, name: name) }
                else { fresh = try await client.reviewedGroupAnnouncement(room: room, previous: review.broadcast, on: !review.broadcast) }
                guard !Task.isCancelled, attempt == key, request == ticket else { return }
                detail = fresh; note = name == nil ? "Announcement mode updated." : "Group renamed."
                session.noteInboxChanged()
                onChanged()
            } catch {
                guard !Task.isCancelled, attempt == key, request == ticket else { return }
                detail = nil
                note = "The change wasn't confirmed. Reload the current settings before trying again."
                session.noteInboxChanged()
                onChanged()
            }
        }
    }

    private func retire() {
        request = nil; job?.cancel(); job = nil
        review = nil; detail = nil; renameOpen = false; modeOpen = false
    }
}
