import SwiftUI
import PhotosUI

// Signed directory and reviewed channel membership. Only a confirmed
// service response can show a channel as subscribed or created.

struct ChannelsView: View {
    @ObservedObject var session: PulseSession
    /// Open a subscribed channel's conversation (chat-list navigation).
    var onOpenConversation: (WireConversationSummary) -> Void

    @Environment(\.dismiss) private var dismiss
    @Environment(\.scenePhase) private var scenePhase
    @Environment(\.pulseBotanicalTheme) private var botanicalTheme

    private var seasonal: Bool { botanicalTheme.seasonalAppearance != nil }
    private var actionInk: Color { seasonal ? PulseTheme.readingSeasonOnAction : .white }
    private var actionFill: AnyShapeStyle {
        seasonal ? AnyShapeStyle(PulseTheme.readingSeasonAction) : AnyShapeStyle(PulseTheme.brandGradient)
    }

    @State private var channels: [WireChannelSummary] = []
    @State private var loading = true
    @State private var cursor: String?
    @State private var nextCursor: String?
    @State private var previous: [String?] = []
    @State private var ownerAPI: PulseAPIClient?
    @State private var busyId: String?
    @State private var mode: Mode = .directory

    // create form
    @State private var name = ""
    @State private var descriptionText = ""
    @State private var nameError: String?
    @State private var photoItem: PhotosPickerItem?
    @State private var photoPath: String?
    // R46 section-5 re-audit: the LOCAL preview bytes for the staged photo.
    // The uploaded path has no referencing row until POST /api/channels
    // creates it, so an authenticated fetch of the path is denied 403 by the
    // media-access gate, and a plain AsyncImage of it only worked through
    // the headerless migration window (the web <img> window - this tile is
    // NOT the web). The tile renders these bytes instead (the story-composer
    // pattern); the path rides only the create call.
    @State private var photoPreview: UIImage?
    @State private var photoBusy = false
    @State private var mounted = false
    @State private var ownerEpoch: UUID?
    @State private var initialLoad: Task<Void, Never>?
    @State private var loadError: String?
    @State private var loadTicket = UUID()
    @State private var actionTicket = UUID()
    @State private var actionTask: Task<Void, Never>?
    @State private var photoTicket = UUID()
    @State private var photoTask: Task<Void, Never>?

    private enum Mode { case directory, create }

    var body: some View {
        NavigationStack {
            ZStack(alignment: .top) {
                ScrollView {
                    LazyVStack(alignment: .leading, spacing: 8) {
                        switch mode {
                        case .directory: directoryContent
                        case .create: createForm
                        }
                        Color.clear.frame(height: 16)
                    }
                    .padding(.horizontal, 12)
                    .padding(.top, 10)
                }
            }
            .seasonalSubpage(adaptiveInk: true)
            .tint(PulseTheme.readingSeasonAction)
            .navigationTitle(mode == .create ? "New channel" : "Channels")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .topBarLeading) {
                    if mode == .create {
                        Button("Back") {
                            PulseHaptics.tap()
                            leaveCreateMode()
                        }
                    }
                }
                ToolbarItem(placement: .topBarTrailing) {
                    if mode == .create {
                        Button("Cancel") {
                            PulseHaptics.tap()
                            leaveCreateMode()
                        }
                    } else {
                        Button {
                            PulseHaptics.tap()
                            withAnimation(.pulse(.pulseSoft, reduceMotion: PulseMotion.reduceMotion)) { mode = .create }
                        } label: {
                            Image(systemName: "plus")
                        }
                        .accessibilityLabel("New channel")
                        .disabled(actionTask != nil)
                    }
                }
            }
        }
        .presentationDetents([.large])
        .presentationDragIndicator(.visible)
        .onAppear {
            mounted = true
            if ownerEpoch != session.sessionGeneration {
                channels = []; cursor = nil; nextCursor = nil; previous = []; name = ""; descriptionText = ""; photoPath = nil; photoPreview = nil; mode = .directory
            }
            ownerEpoch = session.sessionGeneration; ownerAPI = session.api
            initialLoad = Task { await reload() }
        }
        .onDisappear { mounted = false; cancelWork() }
        .onChange(of: session.sessionGeneration) { _, _ in mounted = false; cancelWork(); dismiss() }
        .onChange(of: session.api.baseURL) { _, _ in mounted = false; cancelWork(); dismiss() }
        .onChange(of: scenePhase) { _, phase in
            if phase != .active {
                cancelWork(); channels = []; loading = true
            } else if mounted && mode == .directory {
                initialLoad = Task { await reload() }
            }
        }
        .onChange(of: photoItem) { _, item in
            guard let item else { return }
            photoItem = nil
            guard mode == .create, busyId != "creating" else { return }
            photoTask?.cancel()
            let ticket = UUID()
            photoTicket = ticket
            photoBusy = true
            photoTask = Task { await uploadPhoto(item, ticket: ticket) }
        }
    }

    // directory

    private var resolved: [WireChannelSummary] {
        channels
    }

    // R1-W2G - the directory partition lives in PulseChannelDirectory
    // (Core/Support), pinned by PulseStoryChannelTests.
    private var subscribed: [WireChannelSummary] { PulseChannelDirectory.subscribed(resolved) }
    private var discover: [WireChannelSummary] { PulseChannelDirectory.discover(resolved) }

    @ViewBuilder
    private var directoryContent: some View {
        Text("Broadcast spaces - only admins post")
            .font(.system(size: 12))
            .foregroundStyle(PulseTheme.textSecondary)
            .padding(.bottom, 2)

        if nextCursor != nil || !previous.isEmpty {
            HStack {
                Button("Newer channels") { changePage(older: false) }.disabled(previous.isEmpty || loading || busyId != nil)
                Spacer()
                Button("Older channels") { changePage(older: true) }.disabled(nextCursor == nil || loading || busyId != nil)
            }.font(.footnote)
        }
        if let loadError {
            Text(loadError).font(.footnote).foregroundStyle(PulseTheme.textSecondary)
            Button("Retry loading channels") { beginAction { await reload() } }
                .disabled(actionTask != nil)
        }
        if loading && channels.isEmpty {
            RoundedRectangle(cornerRadius: 18, style: .continuous)
                .fill(PulseTheme.glassFill)
                .frame(height: 120)
                .frame(maxWidth: .infinity)
        } else if resolved.isEmpty && loadError == nil {
            VStack(spacing: 8) {
                Image(systemName: "dot.radiowaves.left.and.right")
                    .font(.system(size: 26, weight: .light))
                    .foregroundStyle(PulseTheme.textTertiary)
                Text(previous.isEmpty && nextCursor == nil ? "No channels yet" : "No channels on this page")
                    .font(.system(size: 14, weight: .semibold))
                    .foregroundStyle(PulseTheme.titleOnPanel)
                Text("Start one from the + button - pick a name, drop a description, and your broadcast space is live.")
                    .font(.system(size: 12))
                    .foregroundStyle(PulseTheme.textSecondary)
                    .multilineTextAlignment(.center)
                    .frame(maxWidth: 280)
            }
            .padding(.vertical, 26)
            .frame(maxWidth: .infinity)
            .background(RoundedRectangle(cornerRadius: 18, style: .continuous).fill(PulseTheme.readingSeasonMaterial(.ultraThinMaterial)))
        } else if !resolved.isEmpty {
            if !subscribed.isEmpty {
                sectionHeader("Subscribed", count: subscribed.count)
                ForEach(subscribed, id: \.id) { channel in
                    channelRow(channel)
                }
            }
            sectionHeader("Discover", count: discover.count)
            if discover.isEmpty {
                Text("No other channels on this page.")
                    .font(.system(size: 12))
                    .foregroundStyle(PulseTheme.textTertiary)
                    .padding(.vertical, 6)
            } else {
                ForEach(discover, id: \.id) { channel in
                    channelRow(channel)
                }
            }
        }
    }

    private func sectionHeader(_ title: String, count: Int) -> some View {
        Text(count > 0 ? "\(title) · \(count)" : title)
            .font(.system(size: 11, weight: .semibold))
            .textCase(.uppercase)
            .foregroundStyle(PulseTheme.textSecondary)
            .padding(.top, 6)
    }

    private func channelRow(_ channel: WireChannelSummary) -> some View {
        let isSubscribed = channel.isSubscribed ?? false
        let busy = busyId == channel.id
        // R1-W2G - blurb fallback chain pinned in PulseChannelDirectory.
        let blurb = PulseChannelDirectory.blurb(channel)
        return HStack(alignment: .top, spacing: 12) {
            ZStack(alignment: .bottomTrailing) {
                if let photo = channel.photo, !photo.isEmpty,
                   let url = PulseTheme.photoURL(photo) {
                    // R45 re-audit: directory photos stay HEADERLESS on
                    // purpose. The Discover section renders channels the
                    // viewer has NOT joined (the web directory serves the
                    // same photos to anonymous sessions), so an
                    // authenticated fetch would 403 non-member tiles. Joined
                    // channels re-prove on every other authenticated surface.
                    AsyncImage(url: url) { image in
                        image.resizable().scaledToFill()
                    } placeholder: {
                        Rectangle().fill(PulseTheme.chipFill)
                    }
                    .frame(width: 46, height: 46)
                    .clipShape(RoundedRectangle(cornerRadius: 12, style: .continuous))
                } else {
                    ZStack {
                        RoundedRectangle(cornerRadius: 12, style: .continuous)
                            .fill(PulseTheme.groupGradient(for: channel.id))
                        Image(systemName: "dot.radiowaves.left.and.right")
                            .font(.system(size: 16, weight: .semibold))
                            .foregroundStyle(.white)
                    }
                    .frame(width: 46, height: 46)
                }
                if channel.unread == true {
                    Circle()
                        .fill(PulseTheme.emerald500)
                        .frame(width: 10, height: 10)
                        .overlay(Circle().strokeBorder(PulseTheme.badgeRing, lineWidth: 2))
                        .offset(x: 3, y: 3)
                }
            }
            VStack(alignment: .leading, spacing: 2) {
                Text(channel.name ?? "Channel")
                    .font(.system(size: 14, weight: .semibold))
                    .foregroundStyle(PulseTheme.titleOnPanel)
                    .lineLimit(1)
                Text(blurb)
                    .font(.system(size: 12))
                    .foregroundStyle(PulseTheme.textSecondary)
                    .lineLimit(1)
                Text(subscriberCount(channel))
                    .font(.system(size: 11))
                    .foregroundStyle(PulseTheme.textTertiary)
            }
            .frame(maxWidth: .infinity, alignment: .leading)
            if isSubscribed {
                Button {
                    PulseHaptics.tap()
                    open(channel)
                } label: {
                    Text("Open")
                        .font(.system(size: 12, weight: .bold))
                        .frame(width: 64).frame(minHeight: 32)
                        .background(Capsule().fill(PulseTheme.glassFill))
                        .overlay(Capsule().strokeBorder(PulseTheme.hairlineStrong, lineWidth: 1))
                        .foregroundStyle(PulseTheme.readingSeasonAction)
                }
                .buttonStyle(PulseButtonStyle())
                .accessibilityLabel("Open \(channel.name ?? "channel")")
            } else {
                Button {
                    beginAction { await subscribe(channel) }
                } label: {
                    if busy {
                        ProgressView().controlSize(.small)
                    } else {
                        Text("Subscribe")
                            .font(.system(size: 12, weight: .bold))
                    }
                }
                .buttonStyle(.bordered)
                .tint(PulseTheme.readingSeasonAction)
                .disabled(busy)
                .accessibilityLabel("Subscribe to \(channel.name ?? "channel")")
            }
        }
        .padding(12)
        .background(RoundedRectangle(cornerRadius: 16, style: .continuous).fill(PulseTheme.readingSeasonMaterial(.ultraThinMaterial)))
        .overlay(RoundedRectangle(cornerRadius: 16, style: .continuous).strokeBorder(PulseTheme.hairlineStrong, lineWidth: 1))
        .contextMenu {
            if isSubscribed {
                Button {
                    open(channel)
                } label: {
                    Label("Open", systemImage: "arrow.right.circle")
                }
                Button(role: .destructive) {
                    beginAction { await leave(channel) }
                } label: {
                    Label("Leave channel", systemImage: "person.badge.minus")
                }
            } else {
                Button {
                    beginAction { await subscribe(channel) }
                } label: {
                    Label("Subscribe", systemImage: "dot.radiowaves.left.and.right")
                }
            }
        }
        .disabled(actionTask != nil)
    }

    // R1-W2G - copy pinned in PulseChannelDirectory.subscriberCount.
    private func subscriberCount(_ channel: WireChannelSummary) -> String {
        PulseChannelDirectory.subscriberCount(channel.memberCount)
    }

    // create mode

    private var createForm: some View {
        VStack(alignment: .leading, spacing: 12) {
            HStack(spacing: 12) {
                photoTile
                VStack(alignment: .leading, spacing: 4) {
                    PhotosPicker(selection: $photoItem, matching: .images) {
                        if photoBusy {
                            ProgressView()
                        } else {
                            Text(photoPath == nil ? "Add photo" : "Change photo")
                                .font(.system(size: 12.5, weight: .semibold))
                                .foregroundStyle(PulseTheme.readingSeasonAction)
                        }
                    }
                    Text("Square works best - cropped to 512.")
                        .font(.system(size: 10.5))
                        .foregroundStyle(PulseTheme.textTertiary)
                }
            }
            Text("The name and description appear in the channel directory. Only subscribers can see posts.")
                .font(.footnote).foregroundStyle(PulseTheme.textSecondary)
            VStack(alignment: .leading, spacing: 4) {
                TextField("Channel name", text: $name)
                    .textFieldStyle(.plain)
                    .font(.system(size: 15, weight: .semibold))
                    .padding(12)
                    .background(RoundedRectangle(cornerRadius: 12).fill(PulseTheme.rowFill))
                    .overlay(RoundedRectangle(cornerRadius: 12).strokeBorder(PulseTheme.hairlineSoft, lineWidth: 1))
                if let nameError {
                    Text(nameError)
                        .font(.system(size: 11.5, weight: .medium))
                        .foregroundStyle(PulseTheme.rose500)
                }
            }
            TextField("Description (optional)", text: $descriptionText, axis: .vertical)
                .lineLimit(2...4)
                .font(.system(size: 13.5))
                .padding(12)
                .background(RoundedRectangle(cornerRadius: 12).fill(PulseTheme.rowFill))
                .overlay(RoundedRectangle(cornerRadius: 12).strokeBorder(PulseTheme.hairlineSoft, lineWidth: 1))
            Text("\(descriptionText.count)/\(PulseChannelDraft.descriptionMax)")
                .font(.system(size: 10.5))
                .foregroundStyle(PulseTheme.textTertiary)
            Button {
                beginAction { await create() }
            } label: {
                Group {
                    if busyId == "creating" {
                        ProgressView().tint(actionInk)
                    } else {
                        Text("Create channel")
                            .font(.system(size: 14, weight: .bold))
                    }
                }
                .frame(maxWidth: .infinity, minHeight: 46)
                .background(RoundedRectangle(cornerRadius: 14).fill(actionFill))
                .foregroundStyle(actionInk)
            }
            .buttonStyle(PulseButtonStyle())
            .disabled(actionTask != nil || photoBusy)
            Text("You become the channel's admin - only admins post, everyone else reads along.")
                .font(.system(size: 11.5))
                .foregroundStyle(PulseTheme.textSecondary)
        }
        .padding(14)
        .background(RoundedRectangle(cornerRadius: 18, style: .continuous).fill(PulseTheme.readingSeasonMaterial(.ultraThinMaterial)))
        .overlay(RoundedRectangle(cornerRadius: 18, style: .continuous).strokeBorder(PulseTheme.hairlineStrong, lineWidth: 1))
        .disabled(busyId == "creating")
    }

    private var photoTile: some View {
        ZStack {
            if let preview = photoPreview {
                // R46: local bytes - never a URL fetch for the unreferenced
                // upload (the gate denies it; the window is not for natives).
                Image(uiImage: preview)
                    .resizable().scaledToFill()
                    .frame(width: 56, height: 56)
                    .clipShape(RoundedRectangle(cornerRadius: 14, style: .continuous))
            } else {
                ZStack {
                    RoundedRectangle(cornerRadius: 14, style: .continuous)
                        .fill(PulseTheme.groupGradient(for: "new-channel"))
                    Image(systemName: "dot.radiowaves.left.and.right")
                        .font(.system(size: 18, weight: .semibold))
                        .foregroundStyle(.white)
                }
                .frame(width: 56, height: 56)
            }
        }
    }

    // actions

    private func owns(_ epoch: UUID) -> Bool {
        mounted && scenePhase == .active && ownerEpoch == epoch && !Task.isCancelled &&
            session.sessionGeneration == epoch && ownerAPI?.baseURL == session.api.baseURL &&
            ownerAPI?.authToken == session.api.authToken && ownerAPI?.authToken?.isEmpty == false &&
            ownerAPI?.userId == session.viewer?.id
    }

    private func beginAction(_ action: @escaping @MainActor () async -> Void) {
        let epoch = session.sessionGeneration
        guard owns(epoch), actionTask == nil else { return }
        let ticket = UUID()
        actionTicket = ticket
        loadTicket = UUID() // an older list response cannot undo this action
        loading = false
        actionTask = Task { @MainActor in
            defer {
                if actionTicket == ticket { actionTask = nil; busyId = nil }
            }
            guard owns(epoch) else { return }
            await action()
        }
    }

    private func cancelWork() {
        actionTicket = UUID(); loadTicket = UUID(); photoTicket = UUID()
        initialLoad?.cancel(); initialLoad = nil
        actionTask?.cancel(); actionTask = nil
        photoTask?.cancel(); photoTask = nil
        busyId = nil; photoBusy = false
    }

    private func leaveCreateMode() {
        let uncertain = busyId == "creating"
        cancelWork()
        withAnimation(.pulse(.pulseSoft, reduceMotion: PulseMotion.reduceMotion)) { mode = .directory }
        if uncertain { session.toasts.show("Creation may still finish. Check Channels before creating again.") }
        beginAction { await reload() }
    }

    private func changePage(older: Bool) {
        guard !loading, busyId == nil, actionTask == nil else { return }
        if older {
            guard let next = nextCursor else { return }
            previous.append(cursor); cursor = next
        } else {
            guard !previous.isEmpty else { return }
            cursor = previous.removeLast()
        }
        channels = []; nextCursor = nil; loadError = nil
        beginAction { await reload() }
    }

    private func reload() async {
        guard let api = ownerAPI, owns(session.sessionGeneration) else { return }
        let epoch = session.sessionGeneration, ticket = UUID(), reviewedCursor = cursor
        loadTicket = ticket; loading = true; loadError = nil
        defer { if owns(epoch), loadTicket == ticket { loading = false } }
        do {
            let fresh = try await api.channelsPage(cursor: reviewedCursor)
            guard owns(epoch), loadTicket == ticket, cursor == reviewedCursor else { return }
            channels = fresh.channels; nextCursor = fresh.nextCursor
        } catch {
            guard owns(epoch), loadTicket == ticket else { return }
            channels = []; nextCursor = nil
            if reviewedCursor != nil, let failure = error as? PulseAPIClient.Failure, failure.status == 400 {
                cursor = nil; previous = []
            }
            loadError = "Couldn't refresh channels. Try again."
        }
    }

    private func subscribe(_ channel: WireChannelSummary) async {
        guard let api = ownerAPI, busyId == nil, owns(session.sessionGeneration),
              channels.contains(channel), channel.isSubscribed != true else { return }
        let epoch = session.sessionGeneration
        busyId = channel.id
        do {
            let result = try await api.subscribeChannel(channel.id, expectedRevision: channel.revision)
            guard owns(epoch) else { return }
            PulseHaptics.success()
            session.toasts.show(result.already == true ? "Already subscribed" : "Subscribed")
            session.noteInboxChanged()
            await reload()
        } catch {
            guard owns(epoch) else { return }
            session.toasts.show(ChatsViewModel.describe(error))
            await reload()
        }
    }

    private func leave(_ channel: WireChannelSummary) async {
        guard let api = ownerAPI, busyId == nil, owns(session.sessionGeneration),
              channels.contains(channel), channel.isSubscribed == true else { return }
        let epoch = session.sessionGeneration
        busyId = channel.id
        do {
            let result = try await api.unsubscribeChannel(channel.id, expectedRevision: channel.revision)
            guard owns(epoch), result.ok == true else { return }
            PulseHaptics.success()
            session.toasts.show("You left \(channel.name ?? "the channel")")
            session.noteInboxChanged()
            await reload()
        } catch {
            guard owns(epoch) else { return }
            session.toasts.show(ChatsViewModel.describe(error))
            await reload()
        }
    }

    private func open(_ channel: WireChannelSummary) {
        guard channel.isSubscribed == true, channels.contains(channel),
              let conversationId = PulseChannelDirectory.roomId(channel) else {
            session.toasts.show("That channel isn't available right now")
            return
        }
        beginAction {
            session.noteRoomNavigationIntent()
            let api = session.api, epoch = session.sessionGeneration, navigation = session.roomNavigationGeneration
            busyId = channel.id
            do {
                let conv = try await PulseConversationNavigation.conversation(id: conversationId, cached: []) {
                    try await api.conversationDetail(id: conversationId, userId: api.userId)
                }
                guard owns(epoch), session.roomNavigationGeneration == navigation else { return }
                onOpenConversation(conv)
                dismiss()
            } catch {
                guard owns(epoch), session.roomNavigationGeneration == navigation else { return }
                session.toasts.show("Couldn't open this channel. The directory is still here so you can retry.")
            }
        }
    }

    private func create() async {
        let trimmedName = name.trimmingCharacters(in: .whitespaces)
        if let error = PulseChannelDraft.nameError(trimmedName) { nameError = error; return }
        guard busyId == nil, !photoBusy, owns(session.sessionGeneration) else { return }
        nameError = nil
        session.noteRoomNavigationIntent()
        let api = session.api, epoch = session.sessionGeneration, navigation = session.roomNavigationGeneration
        let description = PulseChannelDraft.trimmedDescription(descriptionText), photo = photoPath
        busyId = "creating"
        var acknowledged = false
        defer { if session.sessionGeneration == epoch { session.noteInboxChanged() } }
        do {
            let channel = try await api.createChannel(name: trimmedName, description: description, photoPath: photo)
            guard owns(epoch) else { return }
            guard let conversationId = PulseChannelDirectory.roomId(channel) else {
                throw PulseAPIClient.Failure(kind: .validation, message: "Channel response didn't identify its conversation.")
            }
            guard let room = channel.creationConversation, let store = session.store else {
                throw PulseAPIClient.Failure(kind: .server, message: "The channel couldn't be saved locally. Retry the same details.")
            }
            try store.upsert(conversations: [room.toDomain()])
            try await api.acknowledgeChannelCreation(name: trimmedName, description: description, photoPath: photo, receipt: channel)
            guard owns(epoch) else { return }
            acknowledged = true
            channels = [channel]; cursor = nil; nextCursor = nil; previous = []
            name = ""; descriptionText = ""; photoPath = nil; photoPreview = nil
            photoTicket = UUID(); photoTask?.cancel(); photoTask = nil; photoBusy = false
            withAnimation(.pulse(.pulseSoft, reduceMotion: PulseMotion.reduceMotion)) { mode = .directory }
            PulseHaptics.success()
            session.toasts.show("Channel “\(channel.name ?? trimmedName)” created")
            guard session.roomNavigationGeneration == navigation else { return }
            let conv = try await PulseConversationNavigation.conversation(id: conversationId, cached: [room]) {
                try await api.conversationDetail(id: conversationId, userId: api.userId)
            }
            guard owns(epoch), session.roomNavigationGeneration == navigation else { return }
            onOpenConversation(conv)
            dismiss()
        } catch {
            guard owns(epoch), session.roomNavigationGeneration == navigation else { return }
            session.toasts.show(acknowledged ? "Channel created, but opening failed. Use Open in the directory; don't create it again."
                : "Couldn't confirm channel creation. Retry the same details to recover the same operation.")
        }
    }

    private func uploadPhoto(_ item: PhotosPickerItem, ticket: UUID) async {
        let api = session.api, epoch = session.sessionGeneration
        defer { if photoTicket == ticket { photoBusy = false; photoTask = nil } }
        guard owns(epoch), photoTicket == ticket, mode == .create else { return }
        do {
            let photo = try await item.loadTransferable(type: PulsePickedPhoto.self)
            guard owns(epoch), photoTicket == ticket, mode == .create else { return }
            guard let photo, let jpeg = PulseAvatarImage.jpegData(from: photo.jpeg) else {
                session.toasts.show("Couldn't read that image - try another one")
                return
            }
            let path = try await api.uploadMedia(dataUrl: PulseAvatarImage.dataUrl(jpeg))
            guard owns(epoch), photoTicket == ticket, mode == .create else { return }
            photoPath = path
            photoPreview = UIImage(data: jpeg)
        } catch {
            guard owns(epoch), photoTicket == ticket else { return }
            session.toasts.show(ChatsViewModel.describe(error))
        }
    }

}
