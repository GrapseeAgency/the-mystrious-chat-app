import SwiftUI
import UIKit
import PhotosUI
import AVFoundation

/// Profile - PULSE EMBER (EMB-I) mirror of the reference profile screen:
/// the sunset ground with glass chrome, a centered 96pt avatar with the
/// amber presence dot, one row of three stat cards (existing stats +
/// wallet loaders only), and a quiet account card (Saved / Copy ID /
/// Switch identity / Sign out). Everything below the account card is the
/// iOS-native appearance/motion/about surface, restyled onto the same
/// ember card language. All settings persist via PulsePrefs; all data
/// stays real (GET /api/hub/wallet, GET /api/users/{id}/stats). Every
/// action, sheet and endpoint from the previous build is byte-preserved.
struct ProfileView: View {
    @ObservedObject var session: PulseSession
    @ObservedObject var prefs: PulsePrefs
    // R39 - the user ask: Hub and Settings live in the profile corner menu
    // (web ProfileMoreMenu parity); RootView hands the real switches.
    var onOpenHub: () -> Void = {}
    var onOpenSettings: () -> Void = {}

    @State private var identitySheet = false
    // Wave 6 - the full profile editor (F-CP-04/09) via the real PATCH.
    @State private var editProfileOpen = false
    // R7 bonus - the saved-messages library in the profile tab (web hosts it
    // here; iOS only exposed it through the dock-More menu).
    @State private var savedOpen = false
    // R2-B - hub wallet chip state (GET /api/hub/wallet?userId=).
    enum WalletPhase: Equatable { case loading, loaded, failed }
    @State private var walletPhase: WalletPhase = .loading
    @State private var walletCoins: Int = 0
    // R14 5-b - the activity stats row (GET /api/users/{id}/stats - the
    // same endpoint the Settings footprint + user pages call).
    @State private var stats: WireUserStats?
    @State private var statsFailed = false
    // The @handle chip's copy confirmation (web handleCopied).
    @State private var handleCopied = false
    // The account card: copy-ID confirmation + sign-out dialog.
    @State private var idCopied = false
    @State private var signOutArmed = false
    @State private var worldScene="classic"
    // R39 - profile cover picture (web parity): pick, upload, remove.
    @State private var coverItem: PhotosPickerItem?
    @State private var coverOwner: ProfileMutationGate.Owner?
    @State private var coverGate = ProfileMutationGate()
    @State private var coverTask: Task<Void, Never>?
    private var coverBusy: Bool { coverGate.active != nil }

    @MainActor private var currentCoverOwner: ProfileMutationGate.Owner? {
        guard let id = prefs.viewer?.id, session.viewer?.id == id,
              PulseWalletOperations.gatewayKey(session.api.baseURL) == PulseWalletOperations.gatewayKey(PulseEndpoints.gatewayURL) else { return nil }
        return .init(userId: id, session: session.sessionGeneration)
    }

    @MainActor private func acceptsCover(_ ticket: ProfileMutationGate.Ticket) -> Bool {
        !Task.isCancelled && coverGate.accepts(ticket, current: currentCoverOwner)
    }

    var body: some View {
        NavigationStack {
            ZStack(alignment: .top) {
                // PULSE EMBER (EMB-I): sunset ground; the content subtree
                // pins dark so adaptive tokens resolve onto it.
                PulseSeasonalBackdrop()
                    .ignoresSafeArea()

                ScrollView {
                    VStack(spacing: 14) {
                        profileTopChrome
                        coverBanner
                        identityBlock
                        statusBioBlock
                        statsRow
                        if let owner=session.viewer?.id{
                            AnuxeveMembershipPanel(session:session,subject:owner).id(session.sessionGeneration)
                            NativeVoiceBioPanel(session: session, subject: owner)
                            AnuxeveWorldPanel(session:session,subject:owner,onScene:{worldScene=$0}).id(session.sessionGeneration)
                            AnuxeveCirclesPanel(session:session,owner:owner).id(session.sessionGeneration)
                        }
                        if let owner=session.viewer?.id{AnuxeveExpressionPanel(session:session,subject:owner).id(session.sessionGeneration)}
                        AnuxeveSocialPanel(session: session).id(session.sessionGeneration)
                        actionCapsules
                        savedCard
                        accountCard
                        walletCard
                        statusCard
                        appearanceCard
                        motionCard
                        aboutCard
                    }
                    .padding(.horizontal, 16)
                    .padding(.top, 8)
                    .padding(.bottom, 28)
                }
                .environment(\.colorScheme, .dark)
            }
            .toolbar(.hidden, for: .navigationBar)
        }
        .sheet(isPresented: $identitySheet) {
            IdentityPickerSheet(mode: .switcher, session: session, prefs: prefs) {}
        }
        .sheet(isPresented: $editProfileOpen) {
            ProfileEditView(session: session, prefs: prefs)
        }
        .sheet(isPresented: $savedOpen) {
            // R7 bonus - the EXISTING SavedLibraryView route (RootView mounts
            // the same sheet from dock-More). "Open original" hands the room
            // + jump target to the session bridge; the Chats tab consumes it
            // (Published replay) on next activation.
            SavedLibraryView(session: session) { conversation, messageId in
                savedOpen = false
                session.requestOpenRoom(conversation, jumpMessageId: messageId)
            }
        }
        .onAppear {
            // Bind once per mounted profile, before the system picker opens.
            // A callback from an old presentation cannot adopt the new account.
            if coverOwner == nil { coverOwner = currentCoverOwner }
            if let coverOwner { coverGate.bind(coverOwner) }
        }
        .onDisappear {
            coverTask?.cancel()
            coverTask = nil
            coverGate.invalidate()
        }
        .task(id: coverOwner) {
            guard let owner = coverOwner else { return }
            await loadWallet(expectedOwner: owner)
        }
        .task(id: coverOwner) {
            guard let owner = coverOwner else { return }
            await loadStats(expectedOwner: owner)
        }
        // R39 - cover pick flows through the upload pipeline.
        .onChange(of: coverItem) { _, item in
            guard let item else { return }
            coverItem = nil
            guard let ticket = coverGate.begin(current: currentCoverOwner) else { return }
            coverTask = Task { await setCover(item, ticket: ticket) }
        }
    }

    // ── top chrome (EMB-I) ───────────────────────────────────

    /// Glass ellipsis hosting the screen's existing actions (Edit profile,
    /// Saved messages, Switch identity). The reference's back chevron is a
    /// pushed-page affordance; this tab is a root with no back stack, so
    /// only the honest controls render.
    private var profileTopChrome: some View {
        HStack(spacing: 10) {
            Spacer()
            Menu {
                Button {
                    PulseHaptics.tap()
                    onOpenHub()
                } label: {
                    Label("Hub", systemImage: "square.grid.2x2")
                }
                Button {
                    PulseHaptics.tap()
                    onOpenSettings()
                } label: {
                    Label("Settings", systemImage: "gearshape")
                }
                Button {
                    PulseHaptics.tap()
                    editProfileOpen = true
                } label: {
                    Label("Edit profile", systemImage: "pencil")
                }
                Button {
                    PulseHaptics.tap()
                    savedOpen = true
                } label: {
                    Label("Saved messages", systemImage: "bookmark")
                }
                Button {
                    PulseHaptics.tap()
                    identitySheet = true
                } label: {
                    Label("Switch identity", systemImage: "person.2")
                }
            } label: {
                EmberGlassCircleIcon(systemImage: "ellipsis")
            }
            .accessibilityLabel("More options")
        }
    }

    // ── identity (web reference profile: centered column) ────

    /// R39 - the profile cover picture. No cover set: a quiet glass "Add
    /// cover" row keeps the reference look at rest. Cover set: a 2:1 banner
    /// with Change / Remove glass chips (web hero parity).
    @ViewBuilder
    private var coverBanner: some View {
        if let cover = prefs.viewer?.coverImage, !cover.isEmpty {
            ZStack(alignment: .bottomTrailing) {
                // R45 re-audit: the cover rides the authenticated media fetch
                // (own-asset grant server-side).
                PulseMediaImage(url: PulseTheme.photoURL(cover)) { image in
                    Image(uiImage: image).resizable().scaledToFill()
                } placeholder: {
                    Rectangle().fill(PulseTheme.glassFill)
                }
                .frame(height: 116)
                .frame(maxWidth: .infinity)
                .clipShape(RoundedRectangle(cornerRadius: 24, style: .continuous))
                .overlay(
                    RoundedRectangle(cornerRadius: 24, style: .continuous)
                        .strokeBorder(PulseTheme.hairlineSoft, lineWidth: 1)
                )
                .overlay(alignment: .bottom) {
                    LinearGradient(
                        colors: [.clear, .black.opacity(0.28)],
                        startPoint: .top,
                        endPoint: .bottom,
                    )
                    .allowsHitTesting(false)
                }
                HStack(spacing: 8) {
                    PhotosPicker(selection: $coverItem, matching: .images) {
                        HStack(spacing: 5) {
                            if coverBusy {
                                ProgressView().tint(.white)
                            } else {
                                Image(systemName: "photo")
                            }
                            Text("Change").font(.system(size: 11, weight: .semibold))
                        }
                        .foregroundStyle(.white)
                        .padding(.horizontal, 10)
                        .padding(.vertical, 6)
                        .background(Capsule().fill(.black.opacity(0.35)))
                        .overlay(Capsule().strokeBorder(.white.opacity(0.25), lineWidth: 1))
                    }
                    .disabled(coverBusy)
                    Button {
                        PulseHaptics.tap()
                        guard let ticket = coverGate.begin(current: currentCoverOwner) else { return }
                        coverTask = Task { await removeCover(ticket: ticket) }
                    } label: {
                        Image(systemName: "trash")
                            .font(.system(size: 11, weight: .semibold))
                            .foregroundStyle(.white.opacity(0.9))
                            .padding(7)
                            .background(Capsule().fill(.black.opacity(0.35)))
                            .overlay(Capsule().strokeBorder(.white.opacity(0.25), lineWidth: 1))
                    }
                    .disabled(coverBusy)
                }
                .padding(10)
            }
        } else {
            VStack(spacing: 8) {
                AnuxeveProfileScene(theme:worldScene)
                    .frame(height: 116)
                    .clipShape(RoundedRectangle(cornerRadius: 24, style: .continuous))
            PhotosPicker(selection: $coverItem, matching: .images) {
                HStack(spacing: 6) {
                    Image(systemName: "photo")
                        .font(.system(size: 12, weight: .semibold))
                    Text("Add cover picture")
                        .font(.system(size: 12, weight: .medium))
                }
                .foregroundStyle(.white.opacity(0.65))
                .frame(maxWidth: .infinity)
                .padding(.vertical, 9)
                .background(
                    RoundedRectangle(cornerRadius: 16, style: .continuous)
                        .fill(PulseTheme.glassFill),
                )
                .overlay(
                    RoundedRectangle(cornerRadius: 16, style: .continuous)
                        .strokeBorder(PulseTheme.hairlineSoft, lineWidth: 1),
                )
            }
            .disabled(coverBusy)
            }
        }
    }

    /// R39 - PhotosPicker byte flow: 2:1 banner crop -> POST /api/uploads ->
    /// PATCH coverImage -> viewer mirror refresh (web coverMutation parity).
    @MainActor private func setCover(_ item: PhotosPickerItem, ticket: ProfileMutationGate.Ticket) async {
        defer { coverGate.finish(ticket) }
        guard acceptsCover(ticket), let viewer = prefs.viewer else { return }
        let api = session.api
        guard let photo = try? await item.loadTransferable(type: PulsePickedPhoto.self),
              let jpeg = PulseCoverImage.jpegData(from: photo.jpeg) else {
            guard acceptsCover(ticket) else { return }
            session.toasts.show("Couldn't read that image - try another one")
            return
        }
        guard acceptsCover(ticket) else { return }
        do {
            let path = try await api.uploadMedia(dataUrl: PulseAvatarImage.dataUrl(jpeg))
            guard acceptsCover(ticket) else { return }
            // Section 13 item 9 - the durable receipt carries the profile revision.
            let receipt = try await api.updateProfileDurable(
                userId: viewer.id,
                body: ["coverImage": try PulseAvatarImage.managedPath(path)],
            )
            let user = receipt.user
            guard acceptsCover(ticket) else { return }
            guard user.id == viewer.id, let current = prefs.viewer else {
                throw PulseAPIClient.Failure(kind: .server, message: "Profile response did not match this account.")
            }
            prefs.noteProfileRevision(receipt.revision)
            prefs.setViewer(PulseViewer(id: current.id, name: current.name, username: current.username,
                color: current.color, avatar: current.avatar, coverImage: user.coverImage))
            PulseHaptics.success()
            session.toasts.show("Cover picture updated")
        } catch {
            guard acceptsCover(ticket) else { return }
            PulseHaptics.warning()
            session.toasts.show(ChatsViewModel.describe(error))
        }
    }

    /// R39 - cover removal mirrors the web remove mutation (PATCH "").
    @MainActor private func removeCover(ticket: ProfileMutationGate.Ticket) async {
        defer { coverGate.finish(ticket) }
        guard acceptsCover(ticket), let viewer = prefs.viewer else { return }
        let api = session.api
        do {
            // Section 13 item 9 - the durable receipt carries the profile revision.
            let receipt = try await api.updateProfileDurable(userId: viewer.id, body: ["coverImage": ""])
            let user = receipt.user
            guard acceptsCover(ticket) else { return }
            guard user.id == viewer.id, let current = prefs.viewer else {
                throw PulseAPIClient.Failure(kind: .server, message: "Profile response did not match this account.")
            }
            prefs.noteProfileRevision(receipt.revision)
            prefs.setViewer(PulseViewer(id: current.id, name: current.name, username: current.username,
                color: current.color, avatar: current.avatar, coverImage: user.coverImage))
            PulseHaptics.success()
            session.toasts.show("Cover picture removed")
        } catch {
            guard acceptsCover(ticket) else { return }
            PulseHaptics.warning()
            session.toasts.show(ChatsViewModel.describe(error))
        }
    }

    /// Centered 96pt avatar with the amber presence dot, bold name, and
    /// the handle line at 13pt white 55%.
    private var identityBlock: some View {
        VStack(spacing: 8) {
            coverBand
            avatarBadge
            HStack(spacing: 6) {
                Text(prefs.viewer?.name ?? "No identity")
                    .font(.system(size: 20, weight: .bold))
                    .foregroundStyle(.white)
                    .lineLimit(1)
                // Quiet trust mark (web PulseSeal), ember tint.
                Image(systemName: "checkmark.seal.fill")
                    .font(.system(size: 14))
                    .foregroundStyle(PulseTheme.emberGlowTop)
                    .accessibilityLabel("Registered member")
            }
            handleLine
        }
        .frame(maxWidth: .infinity)
        .padding(.top, 4)
    }

    /// R50-b - the profile cover: a real uploaded background photo when set
    /// (mirrors the web hero), absent cleanly when not. Rounded 20pt band,
    /// scaledToFill so any capture crops like the web object-cover.
    @ViewBuilder
    private var coverBand: some View {
        if let cover = prefs.viewer?.coverImage, !cover.isEmpty,
           let url = PulseTheme.photoURL(cover) {
            // R45 re-audit: the cover rides the authenticated media fetch
            // (own-asset grant server-side).
            PulseMediaImage(url: url) { image in
                Image(uiImage: image).resizable().scaledToFill()
            } placeholder: {
                RoundedRectangle(cornerRadius: 20, style: .continuous)
                    .fill(Color.white.opacity(0.06))
            }
            .frame(maxWidth: .infinity)
            .frame(height: 132)
            .clipShape(RoundedRectangle(cornerRadius: 20, style: .continuous))
            .overlay(
                RoundedRectangle(cornerRadius: 20, style: .continuous)
                    .strokeBorder(Color.white.opacity(0.08), lineWidth: 1)
            )
            .accessibilityLabel("Profile cover photo")
        }
    }

    /// 96pt avatar; online renders the #FF9F0A dot ringed in the ground.
    private var avatarBadge: some View {
        PulseAvatar(
            name: prefs.viewer?.name ?? "You",
            color: PulseTheme.color(named: prefs.viewer?.color),
            photoURL: PulseTheme.photoURL(prefs.viewer?.avatar),
            online: session.isOnline(prefs.viewer?.id ?? ""),
            size: 96,
        )
        .overlay(alignment: .bottomTrailing) {
            if session.isOnline(prefs.viewer?.id ?? "") {
                Circle()
                    .fill(PulseTheme.emberOnline)
                    .frame(width: 18, height: 18)
                    .overlay(Circle().strokeBorder(PulseTheme.emberDotRing, lineWidth: 3))
                    .offset(x: 2, y: 2)
                    .accessibilityHidden(true)
            }
        }
        .accessibilityLabel(session.isOnline(prefs.viewer?.id ?? "") ? "Online" : "Offline")
    }

    /// @handle when it exists (tap to copy - the chip behavior moved into
    /// the label itself), otherwise the honest placeholder.
    private var handleLine: some View {
        Button {
            copyHandle()
        } label: {
            HStack(spacing: 5) {
                Image(systemName: handleCopied ? "checkmark" : "at")
                    .font(.system(size: 11, weight: .bold))
                Text(handleCopied ? "Copied" : (prefs.viewer?.username.map { "@\($0)" } ?? "Set your handle"))
                    .font(.system(size: 13, weight: .medium, design: .monospaced))
                    .lineLimit(1)
            }
            .foregroundStyle(Color.white.opacity(0.55))
            .padding(.horizontal, 12)
            .padding(.vertical, 5)
            .background(Capsule().fill(Color.white.opacity(0.06)))
            .overlay(Capsule().strokeBorder(Color.white.opacity(0.10), lineWidth: 1))
        }
        .buttonStyle(.plain)
        .accessibilityLabel(handleCopied ? "Handle copied" : "Copy handle")
    }

    /// Status + bio at 13pt (existing prefs values verbatim).
    private var statusBioBlock: some View {
        VStack(spacing: 6) {
            // R18-b - stored value is an icon ID (unknown -> registry default).
            if let emoji = prefs.viewerStatusEmoji, !emoji.isEmpty {
                HStack(spacing: 6) {
                    Image(systemName: (PulseStatusIconId.normalize(emoji) ?? PulseStatusIconId.fallback).symbolName)
                        .font(.system(size: 13, weight: .semibold))
                        .foregroundStyle(PulseTheme.emberGlowTop)
                        .accessibilityLabel((PulseStatusIconId.normalize(emoji) ?? PulseStatusIconId.fallback).label)
                    if let text = prefs.viewerStatusText, !text.isEmpty {
                        Text(text)
                            .font(.system(size: 13, weight: .medium))
                            .foregroundStyle(Color.white.opacity(0.85))
                            .lineLimit(1)
                    }
                }
            } else if let text = prefs.viewerStatusText, !text.isEmpty {
                Text(text)
                    .font(.system(size: 13, weight: .medium))
                    .foregroundStyle(Color.white.opacity(0.85))
                    .lineLimit(1)
            }
            Text(prefs.viewerAbout?.isEmpty == false ? prefs.viewerAbout! : "No bio yet")
                .font(.system(size: 13))
                .foregroundStyle(prefs.viewerAbout?.isEmpty == false ? Color.white.opacity(0.55) : Color.white.opacity(0.40))
                .multilineTextAlignment(.center)
                .fixedSize(horizontal: false, vertical: true)
        }
        .padding(.horizontal, 12)
    }

    // ── stats (one row of three ember cards) ─────────────────

    /// Messages / Chats / Coins - real data only, the SAME loaders as
    /// before (GET /api/users/{id}/stats + GET /api/hub/wallet); failures
    /// render the honest dash, loads render the quiet interpunct.
    private var statsRow: some View {
        HStack(spacing: 10) {
            statCard(label: "Messages", value: statsValueText)
            statCard(label: "Chats", value: roomsValueText)
            statCard(label: "Coins", value: coinsValueText)
        }
    }

    private func statCard(label: String, value: String) -> some View {
        VStack(alignment: .leading, spacing: 3) {
            Text(label)
                .font(.system(size: 11, weight: .medium))
                .foregroundStyle(Color.white.opacity(0.50))
                .lineLimit(1)
            Text(value)
                .font(.system(size: 16, weight: .bold))
                .monospacedDigit()
                .foregroundStyle(.white)
                .lineLimit(1)
                .minimumScaleFactor(0.7)
        }
        .padding(.horizontal, 14)
        .padding(.vertical, 10)
        .frame(maxWidth: .infinity, minHeight: 64, alignment: .topLeading)
        .background(RoundedRectangle(cornerRadius: 16, style: .continuous).fill(Color.white.opacity(0.05)))
        .accessibilityElement(children: .ignore)
        .accessibilityLabel("\(label): \(value)")
    }

    private var statsValueText: String {
        guard let stats else { return statsFailed ? "-" : "·" }
        return stats.messages?.formatted() ?? "—"
    }

    private var roomsValueText: String {
        guard let stats else { return statsFailed ? "-" : "·" }
        return stats.chats?.formatted() ?? "—"
    }

    private var coinsValueText: String {
        switch walletPhase {
        case .loading: return "·"
        case .failed: return "-"
        case .loaded: return walletCoins.formatted()
        }
    }

    /// Quick actions - one signal, one ghost. Share rides the existing
    /// ShareLink deep-link message; no handle → honest inert ghost.
    private var actionCapsules: some View {
        HStack(spacing: 10) {
            Button {
                editProfileOpen = true
            } label: {
                Label("Edit profile", systemImage: "pencil")
                    .font(.system(size: 13, weight: .bold))
                    .foregroundStyle(.white)
                    .padding(.horizontal, 16)
                    .frame(height: 38)
                    .background(Capsule().fill(PulseTheme.emberSignalGradient))
            }
            .buttonStyle(.plain)
            .accessibilityLabel("Edit profile")

            if let handle = prefs.viewer?.username, !handle.isEmpty {
                ShareLink(item: Self.shareMessage(handle: handle, userId: prefs.viewer?.id)) {
                    Label("Share", systemImage: "square.and.arrow.up")
                        .font(.system(size: 13, weight: .bold))
                        .foregroundStyle(.white)
                        .padding(.horizontal, 16)
                        .frame(height: 38)
                        .background(Capsule().fill(Color.white.opacity(0.08)))
                        .overlay(Capsule().strokeBorder(Color.white.opacity(0.12), lineWidth: 1))
                }
                .accessibilityLabel("Share profile, find me on Pulse at \(handle)")
            } else {
                Label("Claim a @handle to share", systemImage: "square.and.arrow.up")
                    .font(.system(size: 12.5, weight: .medium))
                    .foregroundStyle(Color.white.opacity(0.40))
                    .padding(.horizontal, 16)
                    .frame(height: 38)
                    .background(Capsule().fill(Color.white.opacity(0.08)))
                    .overlay(Capsule().strokeBorder(Color.white.opacity(0.12), lineWidth: 1))
            }
        }
    }

    // ── data loads (unchanged behavior) ──────────────────────

    /// The @handle tap → clipboard + haptic (web copyHandle). No handle →
    /// opens the editor (web opens the handle sheet).
    private func copyHandle() {
        guard let handle = prefs.viewer?.username, !handle.isEmpty else {
            editProfileOpen = true
            return
        }
        UIPasteboard.general.string = "@\(handle)"
        PulseHaptics.success()
        handleCopied = true
        Task {
            try? await Task.sleep(nanoseconds: 1_600_000_000)
            handleCopied = false
        }
    }

    /// Account ID tap → clipboard + haptic (web copyId parity).
    private func copyAccountId() {
        guard let id = prefs.viewer?.id, !id.isEmpty else { return }
        UIPasteboard.general.string = id
        PulseHaptics.success()
        idCopied = true
        Task {
            try? await Task.sleep(nanoseconds: 1_600_000_000)
            idCopied = false
        }
    }

    /// Sign out, mirroring the IdentityPickerSheet forget flow: session
    /// teardown first, then setViewer(nil) which wipes the stored viewer +
    /// identity-bound token; RootView flips to onboarding.
    private func signOut() {
        PulseHaptics.tap()
        session.stop()
        prefs.setViewer(nil)
    }

    @State private var statsReadId = UUID()
    @State private var walletReadId = UUID()

    @MainActor private func loadStats(expectedOwner: ProfileMutationGate.Owner) async {
        guard !Task.isCancelled, currentCoverOwner == expectedOwner else { return }
        let owner = expectedOwner.userId, epoch = expectedOwner.session, api = session.api, ticket = UUID()
        statsReadId = ticket; stats = nil; statsFailed = false
        do {
            let fresh = try await api.userStats(owner)
            guard !Task.isCancelled, statsReadId == ticket, session.sessionGeneration == epoch, session.viewer?.id == owner else { return }
            stats = fresh
        } catch {
            guard !Task.isCancelled, statsReadId == ticket, session.sessionGeneration == epoch, session.viewer?.id == owner else { return }
            statsFailed = true
        }
    }

    @MainActor private func loadWallet(expectedOwner: ProfileMutationGate.Owner) async {
        guard !Task.isCancelled, currentCoverOwner == expectedOwner else { return }
        let owner = expectedOwner.userId, epoch = expectedOwner.session, api = session.api, ticket = UUID()
        walletReadId = ticket; walletPhase = .loading
        do {
            let wallet = try await api.wallet()
            guard !Task.isCancelled, walletReadId == ticket, session.sessionGeneration == epoch, session.viewer?.id == owner else { return }
            guard let coins = wallet.coins else {
                throw PulseAPIClient.Failure(kind: .server, message: "Wallet balance was not confirmed.")
            }
            walletCoins = coins
            walletPhase = .loaded
        } catch {
            guard !Task.isCancelled, walletReadId == ticket, session.sessionGeneration == epoch, session.viewer?.id == owner else { return }
            walletPhase = .failed
        }
    }

    // ── account card ─────────────────────────────────────────

    /// Saved messages in a quiet ember card (web ProfileSection "Saved").
    private var savedCard: some View {
        Button {
            savedOpen = true
        } label: {
            HStack(spacing: 12) {
                emberRowIcon("star.fill")
                Text("Saved messages")
                    .font(.system(size: 14, weight: .medium))
                    .foregroundStyle(.white)
                Spacer()
                Image(systemName: "chevron.right")
                    .font(.system(size: 12, weight: .semibold))
                    .foregroundStyle(Color.white.opacity(0.30))
            }
            .padding(.horizontal, 14)
            .frame(minHeight: 52)
            .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
        .accessibilityLabel("Saved messages")
        .emberCard()
    }

    /// Copy account ID / Switch identity / Sign out - 52pt rows, white 80%
    /// symbols, existing actions byte-preserved.
    private var accountCard: some View {
        VStack(spacing: 0) {
            Button {
                copyAccountId()
            } label: {
                HStack(spacing: 12) {
                    emberRowIcon("touchid")
                    VStack(alignment: .leading, spacing: 1) {
                        Text(idCopied ? "Account ID copied" : "Copy account ID")
                            .font(.system(size: 14, weight: .medium))
                            .foregroundStyle(.white)
                        Text(prefs.viewer?.id ?? "")
                            .font(.system(size: 11, weight: .medium, design: .monospaced))
                            .foregroundStyle(Color.white.opacity(0.40))
                            .lineLimit(1)
                            .truncationMode(.middle)
                    }
                    Spacer()
                    Image(systemName: idCopied ? "checkmark" : "doc.on.doc")
                        .font(.system(size: 13, weight: .semibold))
                        .foregroundStyle(idCopied ? PulseTheme.emberGlowTop : Color.white.opacity(0.30))
                }
                .padding(.horizontal, 14)
                .frame(minHeight: 52)
                .contentShape(Rectangle())
            }
            .buttonStyle(.plain)
            .accessibilityLabel(idCopied ? "Account ID copied" : "Copy account ID")

            cardSeparator

            Button {
                identitySheet = true
            } label: {
                HStack(spacing: 12) {
                    emberRowIcon("person.2")
                    Text("Switch identity")
                        .font(.system(size: 14, weight: .medium))
                        .foregroundStyle(.white)
                    Spacer()
                    Image(systemName: "chevron.right")
                        .font(.system(size: 12, weight: .semibold))
                        .foregroundStyle(Color.white.opacity(0.30))
                }
                .padding(.horizontal, 14)
                .frame(minHeight: 52)
                .contentShape(Rectangle())
            }
            .buttonStyle(.plain)
            .accessibilityLabel("Switch identity")

            cardSeparator

            Button {
                signOutArmed = true
            } label: {
                HStack(spacing: 12) {
                    Image(systemName: "rectangle.portrait.and.arrow.right")
                        .font(.system(size: 20, weight: .medium))
                        .foregroundStyle(PulseTheme.emberRed)
                        .frame(width: 24)
                    VStack(alignment: .leading, spacing: 1) {
                        Text("Sign out")
                            .font(.system(size: 14, weight: .medium))
                            .foregroundStyle(PulseTheme.emberRed)
                        Text("Return to the welcome screen. Nothing is deleted.")
                            .font(.system(size: 11.5))
                            .foregroundStyle(Color.white.opacity(0.40))
                    }
                    Spacer()
                }
                .padding(.horizontal, 14)
                .frame(minHeight: 52)
                .contentShape(Rectangle())
            }
            .buttonStyle(.plain)
            .accessibilityLabel("Sign out")
        }
        .background(RoundedRectangle(cornerRadius: 16, style: .continuous).fill(Color.white.opacity(0.05)))
        .confirmationDialog(
            "Sign out?",
            isPresented: $signOutArmed,
            titleVisibility: .visible,
        ) {
            Button("Sign out", role: .destructive) {
                signOut()
            }
            Button("Cancel", role: .cancel) {}
        } message: {
            Text("You'll return to onboarding and can pick or create another identity.")
        }
    }

    /// Wallet row (unchanged behavior: honest phases, tap-to-retry on fail).
    private var walletCard: some View {
        VStack(alignment: .leading, spacing: 8) {
            emberCardHeader("Wallet")
            Button {
                // A failed fetch is honest - tap retries (web refetch parity).
                guard walletPhase == .failed, let owner = coverOwner, currentCoverOwner == owner else { return }
                walletPhase = .loading
                Task { await loadWallet(expectedOwner: owner) }
            } label: {
                HStack(spacing: 12) {
                    emberRowIcon("bitcoinsign.circle")
                    Text("Coin balance")
                        .font(.system(size: 14, weight: .medium))
                        .foregroundStyle(.white)
                    Spacer()
                    switch walletPhase {
                    case .loading:
                        ProgressView().controlSize(.small).tint(.white)
                    case .failed:
                        Text("-")
                            .font(.system(size: 13, weight: .semibold).monospacedDigit())
                            .foregroundStyle(Color.white.opacity(0.40))
                    case .loaded:
                        Text("\(walletCoins)")
                            .font(.system(size: 14, weight: .bold, design: .monospaced))
                            .foregroundStyle(.white)
                    }
                }
                .contentShape(Rectangle())
            }
            .buttonStyle(.plain)
            .accessibilityLabel(walletPhase == .loaded
                ? "Coin balance \(walletCoins)"
                : "Coin balance loading")
            Text("Earn coins from check-ins and tasks, spend them in the Hub.")
                .font(.system(size: 11.5))
                .foregroundStyle(Color.white.opacity(0.40))
        }
        .padding(14)
        .frame(maxWidth: .infinity, alignment: .leading)
        .emberCard()
    }

    /// F-CP-09 - the viewer's status emoji + text, live from prefs.
    private var statusCard: some View {
        VStack(alignment: .leading, spacing: 8) {
            emberCardHeader("Status")
            // R18-b - stored value is an icon ID (unknown -> registry default).
            if let emoji = prefs.viewerStatusEmoji, !emoji.isEmpty {
                HStack(spacing: 8) {
                    Image(systemName: (PulseStatusIconId.normalize(emoji) ?? PulseStatusIconId.fallback).symbolName)
                        .font(.system(size: 17, weight: .semibold))
                        .foregroundStyle(PulseTheme.emberGlowTop)
                        .accessibilityLabel((PulseStatusIconId.normalize(emoji) ?? PulseStatusIconId.fallback).label)
                    Text(prefs.viewerStatusText ?? "")
                        .font(.system(size: 13))
                        .foregroundStyle(Color.white.opacity(0.55))
                        .lineLimit(1)
                }
            } else if let text = prefs.viewerStatusText, !text.isEmpty {
                Text(text)
                    .font(.system(size: 13))
                    .foregroundStyle(Color.white.opacity(0.55))
            } else {
                Text("No status set")
                    .font(.system(size: 13))
                    .foregroundStyle(Color.white.opacity(0.40))
            }
        }
        .padding(14)
        .frame(maxWidth: .infinity, alignment: .leading)
        .emberCard()
    }

    /// Appearance - mode picker + the ambient FX strip (unchanged behavior;
    /// the previews are the real Metal/Canvas modes).
    private var appearanceCard: some View {
        VStack(alignment: .leading, spacing: 10) {
            emberCardHeader("Appearance")
            Button {
                PulseHaptics.tap()
                onOpenSettings()
            } label: {
                HStack {
                    Label("App theme", systemImage: "paintbrush")
                        .foregroundStyle(PulseTheme.emberGlowTop)
                    Spacer()
                    Text(prefs.uiTheme.appearanceTitle)
                        .foregroundStyle(PulseTheme.emberText)
                    Image(systemName: "chevron.right")
                        .foregroundStyle(PulseTheme.emberDim)
                }
                .font(.subheadline)
                .frame(minHeight: 44)
                .contentShape(Rectangle())
            }
            .buttonStyle(.plain)
            .accessibilityHint("Opens Settings, where you can change the app theme.")
            Picker("Mode", selection: Binding(
                get: { prefs.appearance },
                set: { prefs.setAppearance($0) },
            )) {
                Text("Auto").tag("system")
                Text("Light").tag("light")
                Text("Dark").tag("dark")
            }
            .pickerStyle(.segmented)

            VStack(alignment: .leading, spacing: 10) {
                Text("Ambient field")
                    .font(.system(size: 13.5, weight: .semibold))
                    .foregroundStyle(.white)
                Text("The web's WebGL modes, rebuilt with Metal + Canvas - same palette, same physics.")
                    .font(.system(size: 11.5))
                    .foregroundStyle(Color.white.opacity(0.40))
                    .fixedSize(horizontal: false, vertical: true)
                ScrollView(.horizontal, showsIndicators: false) {
                    HStack(spacing: 10) {
                        ForEach(AmbientMode.allCases) { mode in
                            ambientCard(mode)
                        }
                    }
                    .padding(.vertical, 2)
                }
            }
        }
        .padding(14)
        .frame(maxWidth: .infinity, alignment: .leading)
        .emberCard()
    }

    private func ambientCard(_ mode: AmbientMode) -> some View {
        let selected = prefs.ambientMode == mode
        return Button {
            prefs.setAmbientMode(mode)
        } label: {
            VStack(alignment: .leading, spacing: 6) {
                AmbientFieldView(mode: mode, dark: true, preview: true)
                    .frame(width: 132, height: 74)
                    .clipShape(RoundedRectangle(cornerRadius: 12))
                    .overlay(
                        RoundedRectangle(cornerRadius: 12)
                            .strokeBorder(selected ? PulseTheme.emberGlowTop : Color.white.opacity(0.10), lineWidth: selected ? 2.5 : 1),
                    )
                Text(mode.label)
                    .font(.caption.weight(selected ? .bold : .medium))
                    .foregroundStyle(selected ? PulseTheme.emberGlowTop : Color.white.opacity(0.40))
            }
        }
        .buttonStyle(PulseButtonStyle())
    }

    /// Motion note (unchanged copy - Reduce Motion is honored system-wide).
    private var motionCard: some View {
        VStack(alignment: .leading, spacing: 8) {
            emberCardHeader("Motion")
            Label("Respects system Reduce Motion", systemImage: "figure.mind.and.body")
                .font(.system(size: 12.5))
                .foregroundStyle(Color.white.opacity(0.55))
            Text("Particles, springs and the ambient loop all render a single static frame when Reduce Motion is on.")
                .font(.system(size: 11.5))
                .foregroundStyle(Color.white.opacity(0.40))
                .fixedSize(horizontal: false, vertical: true)
        }
        .padding(14)
        .frame(maxWidth: .infinity, alignment: .leading)
        .emberCard()
    }

    private var aboutCard: some View {
        VStack(alignment: .leading, spacing: 8) {
            emberCardHeader("About")
            aboutLine(label: "Version", value: "1.0.0-native")
            aboutLine(label: "Stack", value: "SwiftUI · GRDB · Socket.IO")
            Text("Rebuilt natively against the same live gateway as the web app - chats, rooms, reactions, typing and presence are real.")
                .font(.system(size: 11.5))
                .foregroundStyle(Color.white.opacity(0.40))
                .fixedSize(horizontal: false, vertical: true)
        }
        .padding(14)
        .frame(maxWidth: .infinity, alignment: .leading)
        .emberCard()
    }

    private func aboutLine(label: String, value: String) -> some View {
        HStack {
            Text(label)
                .font(.system(size: 13, weight: .medium))
                .foregroundStyle(Color.white.opacity(0.80))
            Spacer()
            Text(value)
                .font(.system(size: 13))
                .foregroundStyle(Color.white.opacity(0.55))
        }
    }

    // ── ember card primitives (EMB-I) ────────────────────────

    /// Small uppercase card header (web ProfileSection title).
    private func emberCardHeader(_ title: String) -> some View {
        Text(title.uppercased())
            .font(.system(size: 11.5, weight: .bold))
            .foregroundStyle(Color.white.opacity(0.45))
            .tracking(0.8)
    }

    /// Quiet row glyph - white at 80%, no accent tile (ember language).
    private func emberRowIcon(_ name: String) -> some View {
        Image(systemName: name)
            .font(.system(size: 20, weight: .medium))
            .foregroundStyle(Color.white.opacity(0.80))
            .frame(width: 24)
    }

    private var cardSeparator: some View {
        Rectangle()
            .fill(Color.white.opacity(0.08))
            .frame(height: 1)
            .padding(.leading, 50)
    }

    /// R47 - the shared text: verbatim web copy (profile-tab.tsx:270) plus
    /// the pulse://user/{id} deep link when the viewer id exists (the app
    /// scheme registered in project.yml; PulseDeepLink routes it back in).
    static func shareMessage(handle: String, userId: String?) -> String {
        var text = "Find me on Pulse - @\(handle)"
        if let userId, !userId.isEmpty {
            text += "\n\(PulseDeepLink.scheme)://user/\(userId)"
        }
        return text
    }
}


/// Local-clock cover for Anuxeve. Decorative only: no location permission or
/// server-side timezone disclosure. TimelineView handles resume and day changes.
struct AnuxeveProfileScene: View {
    var theme:String="classic"
    private func color(_ hex: UInt32) -> Color {
        Color(red: Double((hex >> 16) & 255)/255, green: Double((hex >> 8) & 255)/255, blue: Double(hex & 255)/255)
    }
    var body: some View {
        TimelineView(.periodic(from: .now, by: 30)) { timeline in
            let hour = Calendar.autoupdatingCurrent.component(.hour, from: timeline.date)
            let palette: [UInt32] = {
                switch hour {
                case 5..<10: return [0x688A9E, 0xF5C58A, 0x577868, 0x294C49, 0xFFF1BA]
                case 10..<17: return [0x5593BF, 0xC6E2DC, 0x729C89, 0x416C60, 0xFFF8D4]
                case 17..<21: return [0x594E79, 0xED9D68, 0x825965, 0x393D52, 0xFFDDAA]
                default: return [0x101B36, 0x344765, 0x34465A, 0x192C3E, 0xE8ECDC]
                }
            }()
            let night = !(5..<21).contains(hour)
            ZStack {
                LinearGradient(colors: [color(palette[0]), color(palette[1])], startPoint: .top, endPoint: .bottom)
                Canvas { context, size in
                    let w = size.width, h = size.height, scale = min(w/360, h/132)
                    func pt(_ x: CGFloat, _ y: CGFloat) -> CGPoint { CGPoint(x: x*w, y: y*h) }
                    let center: CGPoint = {
                        switch hour {
                        case 5..<10: return pt(0.306,0.447)
                        case 10..<17: return pt(0.5,0.182)
                        case 17..<21: return pt(0.667,0.568)
                        default: return pt(0.675,0.235)
                        }
                    }()
                    func circle(_ center: CGPoint, _ radius: CGFloat) -> Path {
                        Path(ellipseIn: CGRect(x: center.x-radius*scale, y: center.y-radius*scale, width: radius*2*scale, height: radius*2*scale))
                    }
                    let light = color(palette[4])
                    if night {
                        for (x,y) in [(0.067,0.14),(0.15,0.30),(0.24,0.11),(0.35,0.25),(0.43,0.10),(0.52,0.36),(0.77,0.15),(0.87,0.32),(0.94,0.09)] {
                            context.fill(circle(pt(CGFloat(x),CGFloat(y)),1.15), with: .color(light.opacity(0.8)))
                        }
                        var moon = Path()
                        moon.move(to: CGPoint(x:center.x+8*scale,y:center.y-17*scale))
                        moon.addCurve(to: CGPoint(x:center.x+17*scale,y:center.y+11*scale), control1: CGPoint(x:center.x-15*scale,y:center.y-20*scale), control2: CGPoint(x:center.x-23*scale,y:center.y+20*scale))
                        moon.addCurve(to: CGPoint(x:center.x+8*scale,y:center.y-17*scale), control1: CGPoint(x:center.x+scale,y:center.y+10*scale), control2: CGPoint(x:center.x-scale,y:center.y-7*scale))
                        moon.closeSubpath()
                        context.fill(moon, with: .color(light))
                    } else {
                        context.fill(circle(center,29), with: .color(light.opacity(0.14)))
                        context.fill(circle(center,17), with: .color(light))
                        var birds = Path()
                        birds.move(to:pt(0.05,0.26)); birds.addQuadCurve(to:pt(0.106,0.26),control:pt(0.078,0.197)); birds.addQuadCurve(to:pt(0.161,0.26),control:pt(0.133,0.197))
                        birds.move(to:pt(0.222,0.364)); birds.addQuadCurve(to:pt(0.272,0.364),control:pt(0.247,0.31)); birds.addQuadCurve(to:pt(0.322,0.364),control:pt(0.297,0.31))
                        context.stroke(birds, with:.color(color(palette[3]).opacity(0.7)), style:StrokeStyle(lineWidth:1.4*scale,lineCap:.round))
                        var clouds = Path()
                        clouds.move(to:pt(0.76,0.38)); clouds.addLine(to:pt(0.92,0.38))
                        clouds.move(to:pt(0.80,0.42)); clouds.addLine(to:pt(0.96,0.42))
                        context.stroke(clouds,with:.color(.white.opacity(0.26)),style:StrokeStyle(lineWidth:3*scale,lineCap:.round))
                    }
                    var hills = Path()
                    hills.move(to:pt(0,0.795)); hills.addQuadCurve(to:pt(0.283,0.697),control:pt(0.13,0.50)); hills.addQuadCurve(to:pt(0.583,0.659),control:pt(0.43,0.88)); hills.addQuadCurve(to:pt(1,0.674),control:pt(0.78,0.49)); hills.addLine(to:pt(1,1)); hills.addLine(to:pt(0,1)); hills.closeSubpath()
                    context.fill(hills, with:.color(color(palette[2])))
                    var land = Path()
                    land.move(to:pt(0,0.879)); land.addQuadCurve(to:pt(0.347,0.833),control:pt(0.18,0.67)); land.addQuadCurve(to:pt(0.678,0.795),control:pt(0.51,0.98)); land.addQuadCurve(to:pt(1,0.818),control:pt(0.84,0.65)); land.addLine(to:pt(1,1)); land.addLine(to:pt(0,1)); land.closeSubpath()
                    context.fill(land, with:.color(color(palette[3])))
                    if theme=="ocean"{
                        context.fill(Path(CGRect(x:0,y:h*0.63,width:w,height:h*0.37)),with:.color(color(palette[2])))
                        for i in 0..<5{let y=h*(0.68+CGFloat(i)*0.07);var wave=Path();wave.move(to:CGPoint(x:0,y:y));for j in 0..<4{wave.addQuadCurve(to:CGPoint(x:w*CGFloat(j+1)/4,y:y),control:CGPoint(x:w*(CGFloat(j)+0.5)/4,y:y-h*0.04))};context.stroke(wave,with:.color(color(palette[i%2==0 ? 4:3]).opacity(0.65)),lineWidth:2*scale)}
                    }else if theme=="city"{
                        context.fill(Path(CGRect(x:0,y:h*0.8,width:w,height:h*0.2)),with:.color(color(palette[3])))
                        for (i,v) in [32,55,42,72,48,64,35,56,42,68,37,48].enumerated(){let bh=CGFloat(v)*h/132,left=w*(CGFloat(i)+0.08)/12,top=h*0.833-bh;context.fill(Path(CGRect(x:left,y:top,width:w*0.069,height:bh)),with:.color(color(palette[i%2==0 ? 2:3])));for j in 0..<(v/12){context.fill(Path(CGRect(x:left+w*0.018,y:top+h*(0.045+CGFloat(j)*0.09),width:w*0.008,height:h*0.038)),with:.color(light.opacity(0.65)))}}
                    }else if theme=="forest"{
                        for (i,x) in [0.067,0.145,0.258,0.797,0.90,0.97].enumerated(){let x=CGFloat(x),top=0.51+CGFloat(i%3)*0.07;var tree=Path();tree.move(to:pt(x,top));for p in [(x-0.055,0.8),(x-0.023,0.8),(x-0.07,0.96),(x+0.07,0.96),(x+0.023,0.8),(x+0.055,0.8)]{tree.addLine(to:pt(p.0,p.1))};tree.closeSubpath();context.fill(tree,with:.color(color(palette[3])))}
                    }
                }
            }
        }
        .accessibilityHidden(true)
        .allowsHitTesting(false)
    }
}


func connectionSignalName(_ signal: String?) -> String { signal == "flare" ? "Flare" : "Spark" }
func connectionActionMessage(_ error: Error) -> String? {
    guard let failure = error as? PulseAPIClient.Failure,
          let message = failure.message else { return nil }
    switch message {
    case "Your connection limit has been reached. Change it in Settings or remove a connection.": return message
    case "This connection cannot be accepted right now.": return message
    case "This connection request is unavailable.": return message
    default: return nil
    }
}
func connectionPendingName(_ signal: String?) -> String { signal == "flare" ? "Flaring" : "Sparking" }
func connectionAcceptedName(_ signal: String?) -> String { signal == "flare" ? "Linked" : "Ignited" }

private func anuxeveActions(_ state:String, kind: String? = nil, supportsFlare: Bool = false) -> [(String,String)] {
    switch state {
    case "none": return supportsFlare ? [("spark","Spark"), ("flare","Flare")] : [("spark","Spark")]
    case "incoming": return [("accept","Accept \(connectionSignalName(kind))"),("decline","Decline")]
    case "outgoing": return [("cancel","Withdraw \(connectionSignalName(kind))")]
    case "connected": return [("remove","Remove connection")]
    default: return []
    }
}
private func anuxeveStateLabel(_ state:String, kind: String?) -> String {
    switch state {
    case "incoming": return "\(connectionSignalName(kind)) received"
    case "outgoing": return connectionPendingName(kind)
    case "connected": return connectionAcceptedName(kind)
    default: return "Not connected"
    }
}
private struct AnuxeveActions: View {
    let state: String
    let kind: String?
    let busy: Bool
    let run: (String)->Void
    var body: some View {
        VStack(alignment:.leading,spacing:6) {
            Text(anuxeveStateLabel(state, kind: kind)).font(.caption).foregroundStyle(.secondary)
            ForEach(anuxeveActions(state, kind: kind).map { $0.0 },id:\.self) { action in
                Button(anuxeveActions(state, kind: kind).first { $0.0 == action }?.1 ?? action) { run(action) }.buttonStyle(.bordered).disabled(busy)
                    .frame(minHeight:44)
            }
        }
        .frame(maxWidth:.infinity,alignment:.leading)
    }
}

@MainActor
struct AnuxevePeerPanel: View {
    @ObservedObject var session: PulseSession
    let peer: String
    @Environment(\.scenePhase) private var scenePhase
    @Environment(\.pulseBotanicalTheme) private var botanicalTheme
    @State private var pair: AnuxevePair?
    @State private var readError: String?
    @State private var actionError: String?
    @State private var pending: Intent?
    @State private var retry = 0
    @State private var removeRevision: Int?
    @State private var showAutoAccept = false
    private struct Intent: Equatable {
        let action: String
        let revision: Int
    }
    private var accent: Color { botanicalTheme.seasonalAppearance == nil ? PulseTheme.accent : PulseTheme.emberGlowTop }
    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            Label(pair.map { $0.state == "none" ? "Connect" : anuxeveStateLabel($0.state, kind: $0.signalKind) } ?? "Connect",
                  systemImage: pair?.state == "connected" ? "checkmark.circle.fill" : "sparkle")
                .font(.headline)
                .foregroundStyle(PulseTheme.titleOnPanel)
                .accessibilityAddTraits(.isHeader)
            Text(detail).font(.subheadline).foregroundStyle(PulseTheme.textSecondary)
            if let pair {
                let choices = anuxeveActions(pair.state, kind: pair.signalKind, supportsFlare: pair.supportsFlare == true)
                let ordered = choices.filter { $0.0 == pair.preferredSignal } + choices.filter { $0.0 != pair.preferredSignal }
                ForEach(ordered.map { $0.0 }, id: \.self) { action in
                    let label = pending?.action == action ? "Saving…" : choices.first { $0.0 == action }?.1 ?? action
                    if action == "spark" || action == "flare" || action == "accept" {
                        Button(label) { submit(action, pair.revision) }
                            .buttonStyle(.borderedProminent).tint(accent)
                            .disabled(pending != nil || readError != nil)
                            .frame(minHeight: 44)
                    } else {
                        Button(label, role: .destructive) {
                            if action == "remove" { removeRevision = pair.revision }
                            else { submit(action, pair.revision) }
                        }
                        .buttonStyle(.bordered).disabled(pending != nil || readError != nil)
                        .frame(minHeight: 44)
                    }
                }
            }
            if let rule = pair?.autoAcceptRule, pair?.state == "none" || rule.signal != "off" {
                Button(rule.signal == "off" ? "Auto-accept from this person" : "Auto-accept: \(connectionSignalName(rule.signal))") {
                    showAutoAccept = true
                }.disabled(pending != nil || readError != nil).frame(minHeight: 44)
            }
            if let readError {
                Text(readError).font(.caption).foregroundStyle(PulseTheme.textSecondary)
                Button("Retry connection") { retry += 1 }
                    .disabled(pending != nil).frame(minHeight: 44)
            }
            if let actionError { Text(actionError).font(.caption).foregroundStyle(PulseTheme.textSecondary) }
        }
        .frame(maxWidth: .infinity, alignment: .leading)
        .modifier(PulseBotanicalPanelChrome())
        .confirmationDialog("Auto-accept from this person", isPresented: $showAutoAccept, titleVisibility: .visible) {
            if let rule = pair?.autoAcceptRule {
                if pair?.state == "none" {
                    ForEach(["spark", "flare"].filter { $0 != rule.signal }, id: \.self) { signal in
                        Button("Accept next \(connectionSignalName(signal))") { setRule(signal, rule.revision) }
                    }
                }
                if rule.signal != "off" {
                    Button("Turn off auto-accept") { setRule("off", rule.revision) }
                }
            }
            Button("Cancel", role: .cancel) {}
        } message: {
            Text("Choose one future request to accept automatically. This is private and does not send a request. Your limits still apply.")
        }
        .confirmationDialog("Remove connection?", isPresented: Binding(
            get: { removeRevision != nil },
            set: { if !$0 { removeRevision = nil } }
        ), titleVisibility: .visible) {
            if let revision = removeRevision {
                Button("Remove connection", role: .destructive) { submit("remove", revision) }
            }
            Button("Keep connection", role: .cancel) { removeRevision = nil }
        }
        .task(id: "\(session.sessionGeneration):\(peer):\(scenePhase):\(pending != nil):\(retry)") {
            let generation = session.sessionGeneration, client = session.api
            guard scenePhase == .active, pending == nil, owns(client, generation) else { return }
            while owns(client, generation) {
                let tick = session.realtimeRefreshTick
                await refresh(client, generation)
                do { try await session.waitForConnectionRefresh(since: tick) } catch { return }
            }
        }
        .task(id: pending) {
            guard let intent = pending else { return }
            let generation = session.sessionGeneration, client = session.api
            guard owns(client, generation) else { return }
            defer { if owns(client, generation) { pending = nil } }
            do {
                if intent.action.hasPrefix("auto:") {
                    let signal = String(intent.action.dropFirst(5))
                    let rule = try await client.setAnuxeveAutoAcceptRule(peer: peer, signal: signal, revision: intent.revision)
                    guard owns(client, generation) else { return }
                    pair?.autoAcceptRule = rule
                    return
                }
                let receipt = try await client.anuxeveChange(peer, action: intent.action, revision: intent.revision)
                guard owns(client, generation) else { return }
                pair = receipt
            } catch {
                guard owns(client, generation) else { return }
                let observed = try? await client.anuxevePair(peer)
                guard owns(client, generation) else { return }
                if intent.action.hasPrefix("auto:") {
                    if let observed { pair = observed }
                    guard let current = observed?.autoAcceptRule, current.signal == String(intent.action.dropFirst(5)),
                          current.revision >= intent.revision else {
                        actionError = "Auto-accept wasn’t confirmed. Check the current rule before retrying."
                        return
                    }
                    return
                }
                if let observed, observed.confirmsTransition(action: intent.action, prior: intent.revision) {
                    pair = observed
                } else {
                    readError = "Checking connection…"
                    actionError = connectionActionMessage(error) ?? "The change wasn’t confirmed. Review the current connection before trying again."
                }
            }
        }
    }
    private func setRule(_ signal: String, _ revision: Int) {
        guard pending == nil, readError == nil, pair?.autoAcceptRule?.revision == revision,
              signal == "off" || pair?.state == "none" else { return }
        actionError = nil
        pending = Intent(action: "auto:" + signal, revision: revision)
    }
    private var detail: String {
        switch pair?.state {
        case "none": return "Send a connection request. They decide whether to accept."
        case "incoming": return "This person sent you a \(connectionSignalName(pair?.signalKind))."
        case "outgoing": return "Your request is waiting for a response."
        case "connected": return "You’re connected."
        default: return readError == nil ? "Checking connection…" : "No connection actions are available."
        }
    }
    private func owns(_ client: PulseAPIClient, _ generation: UUID) -> Bool {
        !Task.isCancelled && session.sessionGeneration == generation && session.viewer?.id == client.userId
    }
    private func submit(_ action: String, _ revision: Int) {
        guard pending == nil, readError == nil, pair?.revision == revision else { return }
        actionError = nil
        pending = Intent(action: action, revision: revision)
    }
    private func refresh(_ client: PulseAPIClient, _ generation: UUID) async {
        do {
            let value = try await client.anuxevePair(peer)
            guard owns(client, generation), pending == nil else { return }
            pair = value
            readError = value == nil ? "This connection is unavailable." : nil
        } catch {
            guard owns(client, generation), pending == nil else { return }
            readError = "Could not refresh the connection."
        }
    }
}

private struct AnuxeveTreeCanvas: View {
    let treeStyle: String
    let stage: Int, blossoms: Int, birds: Int
    let foliage: Int?
    var body: some View {
        Canvas { context,size in
            let w=size.width,h=size.height,s=min(w/360,h/168)
            func pt(_ x:CGFloat,_ y:CGFloat)->CGPoint {CGPoint(x:x*w/360,y:y*h/168)}
            func oval(_ p:CGPoint,_ rx:CGFloat,_ ry:CGFloat)->Path {
                Path(ellipseIn:CGRect(x:p.x-rx*s,y:p.y-ry*s,width:2*rx*s,height:2*ry*s))
            }
            context.fill(Path(CGRect(origin:.zero,size:size)),with:.color(Color(red:0.094,green:0.173,blue:0.173)))
            context.fill(oval(pt(294,31),14,14),with:.color(Color(red:0.949,green:0.867,blue:0.671)))
            var ground=Path()
            ground.move(to:pt(0,142));ground.addQuadCurve(to:pt(180,143),control:pt(90,128));ground.addQuadCurve(to:pt(360,141),control:pt(270,158));ground.addLine(to:pt(360,168));ground.addLine(to:pt(0,168));ground.closeSubpath()
            context.fill(ground,with:.color(Color(red:0.16,green:0.29,blue:0.24)))
            let style=treeStyle
            var trunk=Path()
            switch style{
            case "willow":
                trunk.move(to:pt(180,148));trunk.addQuadCurve(to:pt(180,38),control:pt(174,105))
                trunk.move(to:pt(180,53));trunk.addQuadCurve(to:pt(90,110),control:pt(113,17))
                trunk.move(to:pt(180,53));trunk.addQuadCurve(to:pt(270,110),control:pt(247,17))
                trunk.move(to:pt(180,74));trunk.addQuadCurve(to:pt(112,119),control:pt(125,48))
                trunk.move(to:pt(180,74));trunk.addQuadCurve(to:pt(248,119),control:pt(235,48))
            case "pine":
                trunk.move(to:pt(180,148));trunk.addLine(to:pt(180,24))
                trunk.move(to:pt(180,63));trunk.addLine(to:pt(150,72))
                trunk.move(to:pt(180,63));trunk.addLine(to:pt(210,72))
                trunk.move(to:pt(180,91));trunk.addLine(to:pt(120,107))
                trunk.move(to:pt(180,91));trunk.addLine(to:pt(240,107))
            default:
                trunk.move(to:pt(180,148));trunk.addQuadCurve(to:pt(180,57),control:pt(174,106))
                trunk.move(to:pt(180,115));trunk.addQuadCurve(to:pt(113,64),control:pt(145,89))
                trunk.move(to:pt(180,107));trunk.addQuadCurve(to:pt(245,68),control:pt(217,84))
                trunk.move(to:pt(180,78));trunk.addLine(to:pt(148,49))
                trunk.move(to:pt(180,78));trunk.addLine(to:pt(212,50))
            }
            context.stroke(trunk,with:.color(Color(red:0.69,green:0.57,blue:0.45)),style:StrokeStyle(lineWidth:CGFloat(7+stage)*s,lineCap:.round))
            let positions:[(CGFloat,CGFloat)]
            switch style{
            case "willow":positions=[(180,34),(143,39),(217,39),(113,53),(247,53),(90,74),(270,74),(84,96),(276,96),(105,112),(255,112),(180,63)]
            case "pine":positions=[(180,24),(180,41),(162,58),(198,58),(145,78),(215,78),(180,72),(127,100),(233,100),(151,112),(209,112),(180,100)]
            default:positions=[(88,87),(113,64),(148,49),(180,34),(212,50),(245,68),(268,91),(151,92),(207,89),(179,72),(112,106),(245,110)]
            }
            let leaves=positions.map{pt($0.0,$0.1)}
            let density = min(100, max(0, foliage ?? 100))
            let clusterCount = ((2 + stage * 2) * density + 50) / 100
            let leafScale = 0.60 + CGFloat(density) * 0.004
            for (i,p) in leaves.prefix(clusterCount).enumerated() {
                if style=="pine"{
                    let r=CGFloat(17+stage)*s*leafScale
                    var triangle=Path();triangle.move(to:CGPoint(x:p.x,y:p.y-r))
                    triangle.addLine(to:CGPoint(x:p.x+r,y:p.y+10*s*leafScale));triangle.addLine(to:CGPoint(x:p.x-r,y:p.y+10*s*leafScale));triangle.closeSubpath()
                    context.fill(triangle,with:.color(i%2==0 ? Color(red:0.40,green:0.59,blue:0.54):Color(red:0.26,green:0.42,blue:0.39)))
                }else{
                    let willow=style=="willow"
                    let tint:Color=willow ? (i%2==0 ? Color(red:0.67,green:0.76,blue:0.54):Color(red:0.47,green:0.59,blue:0.39)) : (i%2==0 ? Color(red:0.53,green:0.67,blue:0.47):Color(red:0.39,green:0.56,blue:0.42))
                    context.fill(oval(p,CGFloat((willow ? 10:18)+stage)*leafScale,CGFloat((willow ? 22:13)+stage)*leafScale),with:.color(tint))
                }
            }
            for p in leaves.prefix(blossoms) {context.fill(oval(CGPoint(x:p.x+4*s,y:p.y-4*s),5,5),with:.color(Color(red:0.945,green:0.76,blue:0.65)))}
            for i in 0..<birds {
                let p=pt(CGFloat(26+i*45),CGFloat(25+(i%3)*10));var bird=Path()
                bird.move(to:p);bird.addQuadCurve(to:CGPoint(x:p.x+10*s,y:p.y),control:CGPoint(x:p.x+5*s,y:p.y-5*s));bird.addQuadCurve(to:CGPoint(x:p.x+20*s,y:p.y),control:CGPoint(x:p.x+15*s,y:p.y-5*s))
                context.stroke(bird,with:.color(.white.opacity(0.85)),style:StrokeStyle(lineWidth:1.5*s,lineCap:.round))
            }
        }.frame(height:168).clipShape(RoundedRectangle(cornerRadius:14)).accessibilityHidden(true)
    }
}

struct AnuxeveSocialPanel: View {
    @ObservedObject var session: PulseSession
    @State private var page: AnuxeveConnections?
    @State private var tree: AnuxeveTree?
    @State private var after=""
    @State private var error:String?
    private struct Intent: Equatable {let peer:String;let action:String;let revision:Int}
    @State private var intent:Intent?
    var body: some View {
        VStack(alignment:.leading,spacing:10) {
            if let tree {
                Text("Your living tree · \((tree.treeStyle ?? "oak").capitalized)").font(.headline)
                AnuxeveTreeCanvas(treeStyle:tree.treeStyle ?? "oak",stage:tree.stage,blossoms:tree.blossoms,birds:tree.birds,foliage:tree.foliage)
                Text("Growth stage \(tree.stage+1) of 6 · \(tree.friends) connections · \(tree.stories) active stories").font(.subheadline)
                Text("\(tree.recentMessages) messages this week. Only visible to you.").font(.caption).foregroundStyle(.secondary)
            }
            if let page {
                Text("Connections").font(.headline)
                if page.connections.isEmpty {Text("Send a Spark from someone's profile.").font(.caption).foregroundStyle(.secondary)}
                ForEach(page.connections) { entry in
                    VStack(alignment:.leading,spacing:6) {
                        Text(entry.name).font(.subheadline.bold())
                        if let username=entry.username {Text("@"+username).font(.caption).foregroundStyle(.secondary)}
                        AnuxeveActions(state:entry.state,kind:entry.signalKind,busy:intent != nil) {
                            intent=Intent(peer:entry.peerId,action:$0,revision:entry.revision)
                        }
                    }.padding(10).frame(maxWidth:.infinity,alignment:.leading)
                        .background(RoundedRectangle(cornerRadius:14).fill(PulseTheme.rowFill))
                }
                HStack {
                    if !after.isEmpty {Button("First page"){after=""}.disabled(intent != nil)}
                    if let next=page.nextCursor {Button("Next page"){after=next}.disabled(intent != nil)}
                }.font(.caption)
            }
            if let error {Text(error).font(.caption).foregroundStyle(.secondary)}
        }
        .frame(maxWidth:.infinity,alignment:.leading)
        .task(id:after) {
            let generation=session.sessionGeneration, client=session.api
            guard client.userId == session.viewer?.id else {return}
            page=nil
            while !Task.isCancelled && session.sessionGeneration == generation {
                if intent == nil {await refresh(client,generation,cursor:after)}
                try? await Task.sleep(nanoseconds:15_000_000_000)
            }
        }
        .task(id:intent) {
            guard let intent else {return}
            let generation=session.sessionGeneration,client=session.api
            guard client.userId == session.viewer?.id else {return}
            do {
                _=try await client.anuxeveChange(intent.peer,action:intent.action,revision:intent.revision)
                guard !Task.isCancelled,session.sessionGeneration == generation else {return}
                await refresh(client,generation,cursor:after)
            } catch {
                guard !Task.isCancelled,session.sessionGeneration == generation else {return}
                await refresh(client,generation,cursor:after)
                guard !Task.isCancelled,session.sessionGeneration == generation else {return}
                self.error="Connection changed or unavailable. Refresh before retrying."
            }
            if !Task.isCancelled && session.sessionGeneration == generation {self.intent=nil}
        }
    }
    @MainActor private func refresh(_ client:PulseAPIClient,_ generation:UUID,cursor:String) async {
        do {
            async let p=client.anuxeveConnections(after:cursor)
            async let t=client.anuxeveTree()
            let (loaded,growth)=try await (p,t)
            guard !Task.isCancelled,session.sessionGeneration == generation,after==cursor else {return}
            page=loaded;tree=growth;error=nil
        } catch {
            guard !Task.isCancelled,session.sessionGeneration == generation,after==cursor else {return}
            page=nil;tree=nil;self.error="Social preview unavailable."
        }
    }
}


@MainActor
struct AnuxeveExpressionPanel:View{
    @ObservedObject var session:PulseSession
    let subject:String
    @State private var receipt:AnuxeveExpressionReceipt?
    @State private var draft:AnuxeveProfileExpression?
    @State private var error:String?
    @State private var actionError:String?
    @State private var retry=0
    @State private var intent:AnuxeveProfileExpression?
    @Environment(\.pulseBotanicalTheme) private var botanicalTheme
    private var own:Bool{session.viewer?.id==subject}
    var body:some View{
        VStack(alignment:.leading,spacing:12){
            if let loaded=receipt{
                let style=draft ?? loaded.style
                HStack{
                    Text("Profile expression").font(.headline)
                    Spacer()
                    if own{Button(draft==nil ? "Customize":"Cancel"){draft=draft==nil ? loaded.style:nil;actionError=nil}.disabled(intent != nil)}
                }
                AnuxeveExpressionArt(style:style,bio:loaded.bio)
                if own && draft != nil{
                    choice("Mood",values:loaded.options?.moods ?? ["none","calm","joyful","reflective","focused","dreamy"],value:style.mood){v in var next=style;next.mood=v;draft=next}
                    choice("Aura",values:loaded.options?.auras ?? ["none","amber","jade","moon","rose"],value:style.aura){v in var next=style;next.aura=v;draft=next}
                    choice("Bio typography",values:loaded.options?.bios ?? ["plain","serif","mono"],value:style.bioStyle){v in var next=style;next.bioStyle=v;draft=next}
                    choice("Visibility",values:["private","connections"],value:style.visibility){v in var next=style;next.visibility=v;draft=next}
                    Text("Private by default. Connections can see your expression only if you choose Connections. Your existing bio has its own visibility rules.").font(.caption).foregroundStyle(.secondary)
                    Button(intent==nil ? "Save expression":"Saving…"){intent=draft}.buttonStyle(.borderedProminent).disabled(intent != nil)
                }
                if let actionError{Text(actionError).font(.caption).foregroundStyle(.red)}
            }else if own,let error{
                Text(error).font(.caption).foregroundStyle(.secondary)
                Button("Retry"){retry+=1}
            }
        }
        .modifier(PulseBotanicalPanelChrome(showsContent: receipt != nil || (own && error != nil)))
        .tint(botanicalTheme.seasonalAppearance == nil ? PulseTheme.accent : PulseTheme.emberGlowTop)
        .task(id:"\(session.sessionGeneration):\(subject):\(retry):\(intent != nil)"){
            let epoch=session.sessionGeneration,api=session.api
            guard intent==nil else{return}
            while !Task.isCancelled && session.sessionGeneration==epoch{
                do{
                    let r=try await api.anuxeveExpression(subject:subject)
                    guard current(epoch,api) else{return}
                    receipt=r;error=nil
                }catch{guard current(epoch,api) else{return};receipt=nil;self.error="Profile expression unavailable."}
                do{try await Task.sleep(nanoseconds:15_000_000_000)}catch{return}
            }
        }
        .task(id:intent){await save()}
    }
    private func current(_ epoch:UUID,_ api:PulseAPIClient)->Bool{
        !Task.isCancelled && session.sessionGeneration==epoch && session.viewer?.id==api.userId
    }
    private func save() async{
        guard let requested=intent,own else{return}
        let epoch=session.sessionGeneration,api=session.api
        actionError=nil
        defer{if current(epoch,api){intent=nil}}
        do{
            let r=try await api.anuxeveExpressionSave(requested)
            guard current(epoch,api) else{return}
            receipt=r;draft=nil;error=nil
        }catch{if current(epoch,api){actionError="Expression not confirmed. Cancel and refresh before retrying."}}
    }
    private func choice(_ label:String,values:[String],value:String,onSelect:@escaping(String)->Void)->some View{
        Picker(label,selection:Binding(get:{value},set:onSelect)){
            ForEach(values,id:\.self){option in Text(option.capitalized).tag(option)}
        }.pickerStyle(.menu).disabled(intent != nil)
    }
}
private struct AnuxeveExpressionArt:View{
    let style:AnuxeveProfileExpression,bio:String
    private var tint:Color{
        switch style.aura{
        case "amber":Color(red:0.84,green:0.68,blue:0.40)
        case "jade":Color(red:0.45,green:0.71,blue:0.63)
        case "moon":Color(red:0.66,green:0.73,blue:0.93)
        case "rose":Color(red:0.85,green:0.64,blue:0.70)
        case "pulse":Color(red:0.59,green:0.45,blue:0.91)
        case "diamond":Color(red:0.52,green:0.86,blue:0.93)
        default:Color(red:0.53,green:0.56,blue:0.61)
        }
    }
    var body:some View{
        VStack(spacing:8){
            Canvas{ctx,size in
                let scale=min(size.width/200,size.height/96)
                let center=CGPoint(x:size.width/2,y:size.height/2)
                func point(_ x:CGFloat,_ y:CGFloat)->CGPoint{CGPoint(x:center.x+(x-100)*scale,y:center.y+(y-48)*scale)}
                func oval(_ rx:CGFloat,_ ry:CGFloat)->Path{Path(ellipseIn:CGRect(x:center.x-rx*scale,y:center.y-ry*scale,width:2*rx*scale,height:2*ry*scale))}
                ctx.stroke(oval(62,34),with:.color(tint.opacity(0.2)),lineWidth:1)
                ctx.stroke(oval(48,30),with:.color(tint.opacity(0.45)),lineWidth:1)
                ctx.stroke(oval(23,23),with:.color(tint),lineWidth:1.6)
                var star=Path()
                star.move(to:point(100,30));star.addQuadCurve(to:point(118,48),control:point(104,45))
                star.addQuadCurve(to:point(100,66),control:point(104,52));star.addQuadCurve(to:point(82,48),control:point(96,52))
                star.addQuadCurve(to:point(100,30),control:point(96,45));star.closeSubpath()
                ctx.fill(star,with:.color(tint))
                let dots:[(CGFloat,CGFloat)]=[(51,25),(148,69),(159,29),(43,64)]
                for (x,y) in dots{let p=point(x,y);ctx.fill(Path(ellipseIn:CGRect(x:p.x-1.7*scale,y:p.y-1.7*scale,width:3.4*scale,height:3.4*scale)),with:.color(tint.opacity(0.65)))}
            }.frame(height:96).accessibilityHidden(true)
            if style.mood != "none"{Text(style.mood.capitalized).font(.subheadline.weight(.semibold)).foregroundStyle(tint)}
            if !bio.trimmingCharacters(in:.whitespacesAndNewlines).isEmpty{
                Text(bio).font(.system(.subheadline,design:style.bioStyle=="serif" ? .serif : style.bioStyle=="mono" ? .monospaced : .default)).foregroundStyle(style.bioStyle=="gradient" ? AnyShapeStyle(LinearGradient(colors:[tint,.white,tint],startPoint:.leading,endPoint:.trailing)) : AnyShapeStyle(Color.primary)).multilineTextAlignment(.center)
            }
        }.frame(maxWidth:.infinity).padding(12)
        .background(RadialGradient(colors:[tint.opacity(0.15),.clear],center:.center,startRadius:0,endRadius:140),in:RoundedRectangle(cornerRadius:14))
    }
}


@MainActor
struct AnuxeveMembershipPanel:View{
 @ObservedObject var session:PulseSession
 let subject:String
 @State private var info:AnuxeveMembership?
 @State private var quota:AnuxeveUploadQuota?
 @State private var error=false
 @State private var retry=0
 var body:some View{
  VStack(alignment:.leading,spacing:10){
   if let value=info{
    let own=value.viewerId==subject
    if own{Text("Membership · "+value.tier.capitalized).font(.headline)}
    if value.badge != "none"{
     Label(value.badge=="premium" ? "Premium Verified" : value.badge=="community" ? "Community Verified":"Standard Verified",
       systemImage:value.badge=="premium" ? "diamond.fill":value.badge=="community" ? "star.fill":"checkmark.seal.fill")
       .foregroundStyle(value.badge=="premium" ? Color.purple:value.badge=="community" ? Color.yellow:Color.blue)
    }
    if own{
     Text("Daily upload allowance").font(.subheadline.weight(.semibold))
     if let q=quota{
      Text(String(format:"%.1f MB uploaded today",Double(q.usedBytes)/1000000)+(q.limitBytes==nil ? " · Basic cap does not apply":" of 100 MB")).font(.caption)
      if let limit=q.limitBytes{ProgressView(value:min(1,Double(q.usedBytes)/Double(limit)))}
      Text("Resets at midnight UTC. Per-file size limits still apply.").font(.caption).foregroundStyle(.secondary)
     }else{Button("Upload allowance unavailable · Refresh"){retry+=1}}
     if ["elite","legacy"].contains(value.tier){AnuxeveAnalyticsPanel(session:session).id(session.sessionGeneration)}
     Text("Verification status").font(.subheadline.weight(.semibold))
     status("Premium subscription or Legacy invitation",value.verification.premium)
     status("Community recognition",value.verification.community)
     status("Identity confirmation",value.verification.standard)
     Text("Collectibles").font(.subheadline.weight(.semibold))
     if value.collectibles.isEmpty{Text("No collectibles earned yet.").font(.caption).foregroundStyle(.secondary)}
     ForEach(value.collectibles){item in Label(item.kind=="connections-100" ? "100 Connections":"Six-month loyalty",systemImage:"sparkle")}
     if let p=value.ownProgress{
      ProgressView("Connections: \(p.connections)/100",value:Double(p.connections),total:100)
      Text("Loyalty milestone: "+String(p.loyaltyTarget.prefix(10))).font(.caption)
      Text(p.communityAccountAge30Days ? "30-day account milestone reached; community approval is separate.":"Community verification requires a separate review.").font(.caption).foregroundStyle(.secondary)
     }
    }
   }else if error && session.viewer?.id==subject{
    Button("Membership unavailable · Retry"){retry+=1}
   }
  }
  .frame(maxWidth:.infinity,alignment:.leading)
  .modifier(PulseBotanicalPanelChrome(showsContent:
    info.map { $0.viewerId == subject || $0.badge != "none" } ?? (error && session.viewer?.id == subject)
  ))
  .task(id:"\(session.sessionGeneration):\(subject):\(retry)"){
   let epoch=session.sessionGeneration,api=session.api
   while !Task.isCancelled && session.sessionGeneration==epoch{
    do{
     let value=try await api.anuxeveMembership(subject:subject)
     guard !Task.isCancelled,session.sessionGeneration==epoch,session.viewer?.id==api.userId else{return}
     info=value;error=false
     if api.userId==subject,value != nil{let q=try? await api.anuxeveUploadQuota();guard !Task.isCancelled,session.sessionGeneration==epoch else{return};quota=q}
    }catch{guard !Task.isCancelled,session.sessionGeneration==epoch else{return};info=nil;self.error=true}
    do{try await Task.sleep(nanoseconds:15_000_000_000)}catch{return}
   }
  }
 }
 private func status(_ title:String,_ active:Bool)->some View{
  HStack{Text(title);Spacer();Text(active ? "Confirmed":"Not verified").foregroundStyle(.secondary)}.font(.caption)
 }
}


enum AnuxeveAmbient{
 nonisolated static func wav(_ track:String, duration:Int=15)->Data{
  let notes:[Double]=track=="dawn" ? [130.8128,164.8138,195.9977,261.6256] : track=="tide" ? [110,146.8324,164.8138,220] : [146.8324,185,220,293.6648]
  let rate=24000,count=rate*duration
  var bytes=Data()
  func ascii(_ s:String){bytes.append(contentsOf:s.utf8)}
  func u16(_ value:UInt16){var v=value.littleEndian;withUnsafeBytes(of:&v){bytes.append(contentsOf:$0)}}
  func u32(_ value:UInt32){var v=value.littleEndian;withUnsafeBytes(of:&v){bytes.append(contentsOf:$0)}}
  ascii("RIFF");u32(UInt32(36+count*2));ascii("WAVEfmt ");u32(16);u16(1);u16(1);u32(UInt32(rate));u32(UInt32(rate*2));u16(2);u16(16);ascii("data");u32(UInt32(count*2))
  for i in 0..<count{
   let t=Double(i)/Double(rate),envelope=min(1,t/1.2)*min(1,(Double(duration)-t)/1.8)
   var signal=0.0
   for (n,f) in notes.enumerated(){
    signal+=sin(2*Double.pi*f*t+0.16*sin(2*Double.pi*(0.12+Double(n)*0.04)*t))*(0.65+0.35*sin(2*Double.pi*(0.10+Double(n)*0.035)*t+Double(n)))
   }
   let value=Int16(clamping:Int((signal/Double(notes.count)*envelope*32767*0.22).rounded()))
   u16(UInt16(bitPattern:value))
  }
  return bytes
 }
}
@MainActor
struct AnuxeveWorldPanel:View{
 @ObservedObject var session:PulseSession
 let subject:String
 var onScene:((String)->Void)?=nil
 @Environment(\.scenePhase) private var scenePhase
 @State private var receipt:AnuxeveWorldReceipt?
 @State private var draft:AnuxeveWorldSettings?
 @State private var intent:AnuxeveWorldSettings?
 @State private var playing:String?
 @State private var player:AVAudioPlayer?
 @State private var error:String?
 @State private var retry=0
 private var own:Bool{session.viewer?.id==subject}
 private var showsContent: Bool {
  guard let receipt else { return own && error != nil }
  return own || error != nil || receipt.growth != nil || receipt.music != "none" || (receipt.scene ?? "classic") != "classic"
 }
 var body:some View{
  VStack(alignment:.leading,spacing:10){
   if let r=receipt{
    if let scene=r.scene,scene != "classic"{AnuxeveProfileScene(theme:scene).frame(height:116).clipShape(RoundedRectangle(cornerRadius:14))}
    if let growth=r.growth {
     Text("Living tree").font(.headline)
     AnuxeveTreeCanvas(treeStyle:growth.treeStyle,stage:growth.stage,blossoms:growth.blossoms,birds:growth.birds,foliage:growth.foliage)
     Text("The tree reflects stories shared with you.").font(.caption).foregroundStyle(.secondary)
    }
    if own || r.music != "none" { Text("Profile music").font(.headline) }
    if r.music != "none"{
     HStack{Text(r.music.capitalized+" · 15 sec");Spacer();Button(playing==r.music ? "Stop":"Play"){playing=playing==r.music ? nil:r.music}.buttonStyle(.bordered)}
     if playing != nil{ProgressView("Playing profile music")}
    }else if own{Text("No music selected.").font(.caption).foregroundStyle(.secondary)}
    if let settings=r.settings,own{
     Button(draft==nil ? "Customize music and tree":"Cancel"){draft=draft==nil ? settings:nil;error=nil}.disabled(intent != nil)
     if let d=draft{
      Picker("Original ambient track",selection:Binding(get:{d.music},set:{var next=d;next.music=$0;draft=next})){
       ForEach(["none","dawn","tide","starlight"],id:\.self){Text($0.capitalized).tag($0)}
      }
      Picker("Music visibility",selection:Binding(get:{d.musicVisibility},set:{var next=d;next.musicVisibility=$0;draft=next})){
       ForEach(["private","connections"],id:\.self){Text($0.capitalized).tag($0)}
      }
      if let scene=d.scene{
       Picker("Time-based scene",selection:Binding(get:{scene.theme},set:{var next=d;next.scene?.theme=$0;draft=next})){
        ForEach(settings.canCustomizeTree ? ["classic","forest","ocean","city"] : Array(Set(["classic",scene.theme])).sorted(),id:\.self){Text($0.capitalized).tag($0)}
       }
       Picker("Scene and tree visibility",selection:Binding(get:{scene.visibility},set:{var next=d;next.scene?.visibility=$0;draft=next})){
        Text("Only me").tag("private");Text("Connections").tag("connections")
       }
      }
      if settings.canCustomizeTree{
       Picker("Living tree",selection:Binding(get:{d.treeOverride ?? "signup"},set:{var next=d;next.treeOverride=$0=="signup" ? nil:$0;draft=next})){
        ForEach(["signup","oak","willow","pine"],id:\.self){Text($0.capitalized).tag($0)}
       }
      }else{Text("Signup tree: "+settings.signupTree.capitalized+". Changing it requires Pro, Elite or Legacy.").font(.caption)}
      Button(intent==nil ? "Save profile world":"Saving…"){playing=nil;intent=d}.buttonStyle(.borderedProminent)
     }
    }
   }else if own,let error{Button("Profile world unavailable · Retry"){retry+=1};Text(error).font(.caption)}
   if receipt != nil,let error{Text(error).font(.caption).foregroundStyle(.red)}
  }
  .frame(maxWidth:.infinity,alignment:.leading)
  .modifier(PulseBotanicalPanelChrome(showsContent: showsContent))
  .disabled(intent != nil)
  .task(id:"\(session.sessionGeneration):\(subject):\(retry):\(intent != nil)"){
   guard intent==nil else{return}
   let epoch=session.sessionGeneration,api=session.api
   while !Task.isCancelled && session.sessionGeneration==epoch{
    do{
     let r=try await api.anuxeveWorld(subject:subject)
     guard owns(epoch,api) else{return}
     receipt=r;onScene?(r?.scene ?? "classic")
     if r?.music != playing{playing=nil}
    }catch{guard owns(epoch,api) else{return};receipt=nil;onScene?("classic");playing=nil;self.error="Profile world unavailable."}
    do{try await Task.sleep(nanoseconds:15_000_000_000)}catch{return}
   }
  }
  .task(id:intent){
   guard let d=intent else{return}
   let epoch=session.sessionGeneration,api=session.api
   defer{if owns(epoch,api){intent=nil}}
   error=nil
   do{let r=try await api.anuxeveWorldSave(d);guard owns(epoch,api) else{return};receipt=r;onScene?(r.scene ?? "classic");draft=nil}
   catch{if owns(epoch,api){self.error="Settings not confirmed. Cancel and refresh before retrying."}}
  }
  .task(id:playing){
   guard let selected=playing,receipt?.music==selected,scenePhase == .active else{player?.stop();player=nil;return}
   let epoch=session.sessionGeneration,api=session.api
   do{
    let data=await Task.detached(priority:.userInitiated){AnuxeveAmbient.wav(selected)}.value
    guard owns(epoch,api),playing==selected,scenePhase == .active else{return}
    let audio=try AVAudioPlayer(data:data)
    audio.volume=0.7
    guard audio.play() else{throw CocoaError(.fileReadUnknown)}
    player=audio
    do{try await Task.sleep(nanoseconds:15_000_000_000)}catch{audio.stop();return}
    audio.stop();if playing==selected{playing=nil;player=nil}
   }catch{if owns(epoch,api){playing=nil;self.error="Could not play the preview."}}
  }
  .onChange(of:scenePhase){_,phase in if phase != .active{playing=nil;player?.stop();player=nil}}
  .onDisappear{playing=nil;player?.stop();player=nil}
 }
 private func owns(_ epoch:UUID,_ api:PulseAPIClient)->Bool{!Task.isCancelled && session.sessionGeneration==epoch && session.viewer?.id==api.userId}
}

@MainActor
struct AnuxeveCirclesPanel:View{
 @ObservedObject var session:PulseSession
 let owner:String
 @State private var data:AnuxeveCircles?
 @State private var mode="peers"
 @State private var selected:[AnuxeveCirclePeer]=[]
 @State private var candidates:[AnuxeveCirclePeer]=[]
 @State private var search="",after="",error=""
 @State private var expanded=false,busy=false
 @State private var request=0
 @Environment(\.pulseBotanicalTheme) private var botanicalTheme
 var body:some View{
  VStack(alignment:.leading,spacing:10){
   Button{expanded.toggle()}label:{HStack{Text("Story audience & close friends").font(.headline);Spacer();Image(systemName:expanded ? "chevron.up":"chevron.down")}}.buttonStyle(.plain).accessibilityValue(expanded ? "Expanded" : "Collapsed")
   if expanded{
    if let data{
     Text("The default applies to new stories. Changes to your close friends list also affect active close-friends stories.").font(.caption).foregroundStyle(.secondary)
     Picker("Story audience",selection:$mode){Text("Connections").tag("peers");Text("Close friends").tag("close");Text("Only me").tag("private")}.pickerStyle(.menu)
     Text("Close friends · \(selected.count)/100").font(.subheadline.weight(.semibold))
     ForEach(selected){p in HStack{Text(p.name);Spacer();Button("Remove"){selected.removeAll{$0.id==p.id}}.font(.caption)}}
     TextField("Search accepted connections",text:$search).textFieldStyle(.roundedBorder)
     Button("Search"){after="";request+=1}
     ForEach(candidates.filter{p in !selected.contains(where:{$0.id==p.id})}){p in HStack{Text(p.name);Spacer();Button("Add"){if selected.count<100{selected.append(p)}}.disabled(selected.count>=100)}}
     if let cursor=data.nextCursor{Button("More connections"){after=cursor;request+=1}}
     Button(busy ? "Saving…" : "Save audience"){save()}.buttonStyle(.borderedProminent).disabled(busy || !error.isEmpty)
     Button("Reload saved settings"){after="";self.data=nil;request+=1}
    }else if error.isEmpty{ProgressView()}
    if !error.isEmpty{Text(error).font(.caption).foregroundStyle(.red);Button("Retry"){request+=1}}
   }
  }
  .modifier(PulseBotanicalPanelChrome())
  .tint(botanicalTheme.seasonalAppearance == nil ? PulseTheme.accent : PulseTheme.emberGlowTop)
  .task(id:"\(expanded)-\(request)-\(session.sessionGeneration)"){
   guard expanded else{return}
   let epoch=session.sessionGeneration,api=session.api
   do{
    let value=try await api.anuxeveCircles(search:search,after:after)
    guard !Task.isCancelled,session.sessionGeneration==epoch,session.viewer?.id==owner else{return}
    guard let value else{error="Story circles unavailable.";return}
    if data==nil{mode=value.mode;selected=value.selected}
    else if data?.revision != value.revision{error="Settings changed elsewhere. Reload saved settings.";return}
    data=value;candidates=value.candidates;error=""
   }catch{if !Task.isCancelled && session.sessionGeneration==epoch{self.error="Could not load story circles."}}
  }
 }
 private func save(){
  guard let data,!busy else{return}
  busy=true
  let epoch=session.sessionGeneration,api=session.api,requestedMode=mode,ids=selected.map{$0.id}
  Task{@MainActor in
   defer{if session.sessionGeneration==epoch{busy=false}}
   do{
    let r=try await api.anuxeveCirclesSave(mode:requestedMode,revision:data.revision,peerIds:ids)
    guard session.sessionGeneration==epoch,session.viewer?.id==owner else{return}
    self.data=r;mode=r.mode;selected=r.selected;candidates=r.candidates;after="";search="";error=""
   }catch{if session.sessionGeneration==epoch{self.error="Save not confirmed. Reload before retrying."}}
  }
 }
}

@MainActor
private struct AnuxeveAnalyticsPanel:View{
 @ObservedObject var session:PulseSession
 @State private var days=7
 @State private var retry=0
 @State private var data:AnuxeveAnalyticsReceipt?
 @State private var failed=false
 var body:some View{
  VStack(alignment:.leading,spacing:8){
   Text("Personal analytics").font(.subheadline.weight(.semibold))
   Picker("Period",selection:$days){Text("7 days").tag(7);Text("30 days").tag(30)}.pickerStyle(.segmented)
   if let r=data,r.days==days,r.ownerId==session.viewer?.id{
    let m=r.metrics
    ForEach(Array([("Messages sent",m.sent),("Messages received",m.received),("Messages with confirmed reads",m.confirmedReads),("Active stories",m.activeStories),("Visible story receipts",m.visibleStoryReceipts),("Current connections",m.connections)].enumerated()),id:\.offset){entry in
     HStack{Text(entry.element.0);Spacer();Text(String(entry.element.1)).monospacedDigit()}.font(.caption)
    }
    Text("Retained messages and current privacy permissions only. Stories and connections reflect current activity.").font(.caption).foregroundStyle(.secondary)
   }else if failed{Button("Analytics unavailable · Retry"){retry+=1}}else{ProgressView()}
  }.task(id:"\(session.sessionGeneration):\(days):\(retry)"){
   let epoch=session.sessionGeneration,api=session.api,period=days
   data=nil;failed=false
   while !Task.isCancelled && epoch==session.sessionGeneration{
    do{
     let r=try await api.anuxeveAnalytics(days:period)
     guard !Task.isCancelled,epoch==session.sessionGeneration,period==days,session.viewer?.id==api.userId else{return}
     data=r
    }catch{guard !Task.isCancelled,epoch==session.sessionGeneration,period==days else{return};data=nil;failed=true;return}
    do{try await Task.sleep(nanoseconds:30_000_000_000)}catch{return}
   }
  }
 }
}
