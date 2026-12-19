import SwiftUI
import UIKit
import PhotosUI
import AVFoundation
import CryptoKit

/// Native owner profile with signed identity, account shortcuts, and personal art.
struct ProfileView: View {
    @Environment(\.pulseBotanicalTheme) private var theme
    @Environment(\.colorScheme) private var scheme
    @Environment(\.pulseRaisedContrast) private var raised
    @Environment(\.colorSchemeContrast) private var systemContrast
    @Environment(\.dynamicTypeSize) private var textSize
    private var soft: Bool { theme == .glass }
    private var stronger: Bool { raised || systemContrast == .increased }
    private var profileInk: Color { soft ? PulseSoftSurface.ink : PulseTheme.textPrimary }
    private var profileQuiet: Color { soft ? PulseSoftSurface.quiet : PulseTheme.textSecondary }
    private var profileAccent: Color {
        if soft { return PulseSoftSurface.accent }
        return theme.seasonalAppearance != nil ? PulseTheme.readingSeasonAction : Color.primary
    }
    private var profileOnAction: Color {
        if soft { return PulseSoftSurface.onAction }
        if theme.seasonalAppearance != nil { return PulseTheme.readingSeasonOnAction }
        return scheme == .dark ? .black : .white
    }
    private var profileSurface: Color { soft ? PulseSoftSurface.panel : PulseTheme.readingSeasonField }
    private var profileControlFill: Color { soft ? PulseSoftSurface.control : PulseTheme.glassFill }
    private var profileFailure: Color { soft ? PulseSoftSurface.failure : (scheme == .dark ? PulseTheme.emberRed : Color(red: 0.62, green: 0.12, blue: 0.20)) }
    private var profileRim: Color { stronger ? (soft ? PulseSoftSurface.strongStroke : profileQuiet) : (soft ? PulseSoftSurface.stroke : PulseTheme.hairlineSoft) }

    private var profileStackLayout: AnyLayout {
        textSize >= .xxLarge ? AnyLayout(VStackLayout(alignment: .leading, spacing: 5))
            : AnyLayout(HStackLayout(alignment: .center, spacing: 8))
    }
    @ObservedObject var session: PulseSession
    @ObservedObject var prefs: PulsePrefs
    // R39 - the user ask: Hub and Settings live in the profile corner menu
    // (web ProfileMoreMenu parity); RootView hands the real switches.
    var onOpenHub: () -> Void = {}
    var onOpenSettings: () -> Void = {}
    var showStoryAudienceEditor = true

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
    @StateObject private var profileHeaderAudio = ProfileHeaderAudio()
    @State private var worldScene="classic"
    @State private var worldAtmosphere="natural"
    @State private var coverStyle: AnuxeveProfileExpression?
    @State private var verifiedProfile: WireVerificationBadge?
    private var coverHeight: CGFloat {
        switch coverStyle?.layout { case "immersive": 186; case "dynamic": 148; default: 116 }
    }
    // R39 - profile cover picture (web parity): pick, upload, remove.
    @State private var coverItem: PhotosPickerItem?
    @State private var coverPickerOpen = false
    @State private var coverPickerReview: CoverRemovalReview?
    @State private var coverOwner: ProfileMutationGate.Owner?
    @State private var coverGate = ProfileMutationGate()
    @State private var coverTask: Task<Void, Never>?
    @State private var coverRemoval:CoverRemovalReview?
    @State private var confirmCoverRemoval=false
    private struct CoverRemovalReview{
        let owner:ProfileMutationGate.Owner
        let path:String
    }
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
                Group {
                    if soft { PulseChatCanvas(.shell) }
                    else if theme.seasonalAppearance != nil { PulseSeasonalBackdrop(dark: scheme == .dark) }
                    else { PulseTheme.pageWash }
                }
                .ignoresSafeArea()

                ScrollView {
                    VStack(spacing: 16) {
                        profileTopChrome
                        identityBlock
                        statusBioBlock
                        actionCapsules
                        savedCard
                        statsRow
                        coverBanner
                        if let owner=session.viewer?.id{
                            AnuxeveMembershipPanel(session:session,subject:owner).id(session.sessionGeneration)
                            AnuxeveTrophyShelf(session: session, subject: owner).id(session.sessionGeneration)
                            NativeVoiceBioPanel(session: session, subject: owner)
                            AnuxeveWorldPanel(session:session,subject:owner,onScene:{worldScene=$0},onAtmosphere:{worldAtmosphere=$0},headerAudio:profileHeaderAudio).id(session.sessionGeneration)
                            NativeProfileSoundtrackPanel(session:session,subject:owner,headerAudio:profileHeaderAudio).id(session.sessionGeneration)
                            if showStoryAudienceEditor {
                                AnuxeveCirclesPanel(session:session,owner:owner).id(session.sessionGeneration)
                            }
                        }
                        if let owner=session.viewer?.id{NativeActivityPresencePanel(session:session,subject:owner).id(session.sessionGeneration)}
                        if let owner=session.viewer?.id{AnuxeveExpressionPanel(session:session,subject:owner,onStyle:{coverStyle=$0}).id(session.sessionGeneration)}
                        AnuxeveSocialPanel(session: session).id(session.sessionGeneration)
                        accountCard
                        walletCard
                        statusCard
                        appearanceCard
                        motionCard
                        aboutCard
                    }
                    .frame(maxWidth: 560)
                    .padding(.horizontal, 18)
                    .padding(.top, 12)
                    .padding(.bottom, 28)
                    .frame(maxWidth: .infinity)
                }
                .foregroundStyle(profileInk)
                .tint(profileAccent)
            }
            .toolbar(.hidden, for: .navigationBar)
        }
        .fullProfileNativeAccess(session: session, subject: session.viewer?.id, entry: .owner) {
            currentCoverOwner != nil && showStoryAudienceEditor && !identitySheet && !editProfileOpen &&
                !savedOpen && !signOutArmed && !coverPickerOpen && !confirmCoverRemoval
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
        .alert("Remove your cover photo?",isPresented:$confirmCoverRemoval,presenting:coverRemoval){review in
            Button("Remove cover",role:.destructive){
                coverRemoval=nil
                guard currentCoverOwner==review.owner,prefs.viewer?.coverImage==review.path,
                      let ticket=coverGate.begin(current:currentCoverOwner) else{return}
                coverTask=Task{await removeCover(ticket:ticket,reviewedPath:review.path)}
            }
            Button("Keep photo",role:.cancel){coverRemoval=nil}
        }message:{_ in
            Text("Your profile will show its standard cover instead.")
        }
        .onDisappear {
            coverPickerReview = nil; coverPickerOpen = false
            coverRemoval=nil;confirmCoverRemoval=false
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
        .photosPicker(isPresented: $coverPickerOpen, selection: $coverItem, matching: .images)
        .onChange(of: coverItem) { _, item in
            guard let item else { return }
            coverItem = nil
            let review = coverPickerReview
            coverPickerReview = nil
            guard let review, currentCoverOwner == review.owner,
                  let ticket = coverGate.begin(current: currentCoverOwner) else { return }
            coverTask = Task { await setCover(item, ticket: ticket, reviewedPath: review.path) }
        }
    }

    // ── top chrome (EMB-I) ───────────────────────────────────

    /// Glass ellipsis hosting the screen's existing actions (Edit profile,
    /// Saved messages, Switch identity). The reference's back chevron is a
    /// pushed-page affordance; this tab is a root with no back stack, so
    /// only the honest controls render.
    private var profileTopChrome: some View {
        HStack(spacing: 8) {
            Text("Profile")
                .font(.largeTitle.weight(.semibold))
                .foregroundStyle(profileInk)
                .accessibilityAddTraits(.isHeader)
                .frame(maxWidth: .infinity, alignment: .leading)
            Button {
                PulseHaptics.tap()
                onOpenSettings()
            } label: {
                profileControl(.settings)
            }
            .buttonStyle(.plain)
            .accessibilityLabel("Settings")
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
                profileControl(.more)
            }
            .accessibilityLabel("More options")
        }
    }

    private func profileControl(_ glyph: ChatInk) -> some View {
        glyph.glyph(19)
            .foregroundStyle(profileAccent)
            .frame(width: 44, height: 44)
            .background(profileControlFill, in: Circle())
            .overlay {
                if stronger {
                    Circle().strokeBorder(profileRim)
                        .allowsHitTesting(false)
                }
            }
            .contentShape(Circle())
    }

    // ── identity (web reference profile: centered column) ────

    /// Personal art appears once below the identity and shortcuts.
    @ViewBuilder
    private var coverBanner: some View {
        if let viewer = prefs.viewer, viewer.id == session.viewer?.id,
           let cover = viewer.coverImage, !cover.isEmpty {
            ProtectedProfileCover(session: session, subject: viewer.id, path: cover)
                .frame(height: coverHeight)
                .frame(maxWidth: .infinity)
                .modifier(ProfileCoverDepth(layout: coverStyle?.layout, mood: coverStyle?.mood))
                .clipShape(RoundedRectangle(cornerRadius: 20))
                .accessibilityLabel("Profile cover photo")
            profileStackLayout {
                Button(action: beginChoosingCover) {
                    profileActionLabel(coverBusy ? "Changing cover…" : "Change cover", icon: "photo", primary: false)
                }
                .buttonStyle(.plain)
                .disabled(coverBusy)
                Button(role: .destructive) {
                    PulseHaptics.tap()
                    guard let owner = currentCoverOwner, let path = prefs.viewer?.coverImage, !path.isEmpty else { return }
                    coverRemoval = CoverRemovalReview(owner: owner, path: path)
                    confirmCoverRemoval = true
                } label: {
                    Image(systemName: "trash")
                        .font(.body.weight(.medium))
                        .foregroundStyle(profileFailure)
                        .frame(width: 44, height: 44)
                        .background(profileControlFill, in: Circle())
                        .contentShape(Circle())
                }
                .buttonStyle(.plain)
                .accessibilityLabel("Remove cover photo")
                .disabled(coverBusy)
            }
        } else {
            VStack(spacing: 8) {
                AnuxeveProfileScene(theme: worldScene, interactive: coverStyle?.layout == "immersive", atmosphere: worldAtmosphere)
                    .frame(height: coverHeight)
                    .modifier(ProfileCoverDepth(layout: coverStyle?.layout, mood: coverStyle?.mood))
                    .environment(\.colorScheme, .dark)
                    .clipShape(RoundedRectangle(cornerRadius: 20))
                Button(action: beginChoosingCover) {
                    HStack(spacing: 8) {
                        ChatInk.photo.glyph(18)
                        Text(coverBusy ? "Adding cover…" : "Add cover picture").font(.subheadline.weight(.medium))
                        Spacer(minLength: 6)
                        ChatInk.chevronRight.glyph(14)
                    }
                    .foregroundStyle(profileQuiet)
                    .padding(.horizontal, 14)
                    .frame(maxWidth: .infinity, minHeight: 48, alignment: .leading)
                    .background(profileSurface,
                                in: RoundedRectangle(cornerRadius: 16))
                    .contentShape(Rectangle())
                }
                .buttonStyle(.plain)
                .disabled(coverBusy)
            }
        }
    }

    @MainActor private func beginChoosingCover() {
        guard !coverBusy, let owner = currentCoverOwner, let viewer = prefs.viewer else { return }
        coverPickerReview = CoverRemovalReview(owner: owner, path: viewer.coverImage ?? "")
        coverPickerOpen = true
    }

    /// R39 - PhotosPicker byte flow: 2:1 banner crop -> POST /api/uploads ->
    /// PATCH coverImage -> viewer mirror refresh (web coverMutation parity).
    @MainActor private func setCover(_ item: PhotosPickerItem, ticket: ProfileMutationGate.Ticket, reviewedPath: String) async {
        defer { coverGate.finish(ticket) }
        guard acceptsCover(ticket), let viewer = prefs.viewer else { return }
        let api = session.api, store = session.store, epoch = session.sessionGeneration
        guard let photo = try? await item.loadTransferable(type: PulsePickedPhoto.self),
              let jpeg = PulseCoverImage.jpegData(from: photo.jpeg) else {
            guard acceptsCover(ticket) else { return }
            session.toasts.show("Couldn't read that image - try another one")
            return
        }
        guard acceptsCover(ticket), session.ownsSignedRoomRead(api, generation: epoch, store: store) else { return }
        do {
            let path = try await api.uploadMedia(dataUrl: PulseAvatarImage.dataUrl(jpeg),
                clientKey: UUID().uuidString, requireReceipt: true)
            guard acceptsCover(ticket) else { return }
            // Section 13 item 9 - the durable receipt carries the profile revision.
            let managed=try PulseAvatarImage.managedPath(path)
            let receipt = try await api.updateProfileDurable(
                userId: viewer.id,
                body: ["coverImage": managed], reviewed: ["coverImage": reviewedPath],
                current: { acceptsCover(ticket) && session.ownsSignedRoomRead(api, generation: epoch, store: store) }
            )
            let user = receipt.user
            guard acceptsCover(ticket), session.ownsSignedRoomRead(api, generation: epoch, store: store) else { return }
            guard user.id==viewer.id,let current=prefs.viewer,let returned=user.coverImage,
                  (try? PulseAvatarImage.managedPath(returned))==managed else {
                throw PulseAPIClient.Failure(kind:.server,message:"Couldn’t confirm the cover photo. Refresh before retrying.")
            }
            if let current = prefs.profileRevision, let revision = receipt.revision, revision < current { return }
            prefs.noteProfileRevision(receipt.revision)
            prefs.setViewer(PulseViewer(id: current.id, name: current.name, username: current.username,
                color: current.color, avatar: current.avatar, coverImage: user.coverImage))
            PulseHaptics.success()
            session.toasts.show("Cover picture updated")
        } catch {
            guard acceptsCover(ticket) else { return }
            PulseHaptics.warning()
            session.toasts.show(ChatsViewModel.describe(error))
            if (error as? PulseAPIClient.Failure)?.code == "profile_review_changed" {
                await refreshConflictingCover(api: api, store: store, epoch: epoch, ticket: ticket)
            }
        }
    }

    /// R39 - cover removal mirrors the web remove mutation (PATCH "").
    @MainActor private func removeCover(ticket: ProfileMutationGate.Ticket, reviewedPath:String) async {
        defer { coverGate.finish(ticket) }
        guard acceptsCover(ticket),let viewer=prefs.viewer,viewer.coverImage==reviewedPath else{return}
        let api = session.api, store = session.store, epoch = session.sessionGeneration
        do {
            let receipt = try await api.updateProfileDurable(userId: viewer.id, body: ["coverImage": ""],
                reviewed: ["coverImage": reviewedPath],
                current: { acceptsCover(ticket) && session.ownsSignedRoomRead(api, generation: epoch, store: store) })
            let user = receipt.user
            guard acceptsCover(ticket), session.ownsSignedRoomRead(api, generation: epoch, store: store) else { return }
            guard user.id==viewer.id,let current=prefs.viewer,(user.coverImage?.isEmpty ?? true) else {
                throw PulseAPIClient.Failure(kind:.server,message:"Couldn’t confirm cover removal. Refresh before retrying.")
            }
            if let current = prefs.profileRevision, let revision = receipt.revision, revision < current { return }
            prefs.noteProfileRevision(receipt.revision)
            prefs.setViewer(PulseViewer(id: current.id, name: current.name, username: current.username,
                color: current.color, avatar: current.avatar, coverImage: user.coverImage))
            PulseHaptics.success()
            session.toasts.show("Cover picture removed")
        } catch {
            guard acceptsCover(ticket) else { return }
            PulseHaptics.warning()
            session.toasts.show(ChatsViewModel.describe(error))
            if (error as? PulseAPIClient.Failure)?.code == "profile_review_changed" {
                await refreshConflictingCover(api: api, store: store, epoch: epoch, ticket: ticket)
            }
        }
    }

    /// Review the latest cover after a conflict. Never resubmit the old edit.
    @MainActor private func refreshConflictingCover(api: PulseAPIClient, store: PulseStore?, epoch: UUID,
                                                    ticket: ProfileMutationGate.Ticket) async {
        guard let latest = try? await api.confirmedProfile(ticket.owner.userId), latest.hasSignedScope,
              let revision = latest.revision, (prefs.profileRevision ?? -1) <= revision,
              acceptsCover(ticket), session.ownsSignedRoomRead(api, generation: epoch, store: store),
              let current = prefs.viewer else { return }
        prefs.noteProfileRevision(revision)
        prefs.setViewer(PulseViewer(id: current.id, name: current.name, username: current.username,
            color: current.color, avatar: current.avatar, coverImage: latest.user.coverImage))
    }

    /// Centered 96pt avatar with the amber presence dot, bold name, and
    /// the handle line at 13pt white 55%.
    private var identityBlock: some View {
        VStack(spacing: 8) {
            avatarBadge.overlay { ProfileVerificationRim(badge: verifiedProfile) }
            HStack(spacing: 6) {
                Text(prefs.viewer?.name ?? "No identity")
                    .font(.title2.weight(.semibold))
                    .foregroundStyle(profileInk)
                    .multilineTextAlignment(.center)
                    .fixedSize(horizontal: false, vertical: true)
                    .accessibilityAddTraits(.isHeader)
                ProfileVerifiedNameMark(badge: verifiedProfile)
            }
            handleLine
            if let owner = session.viewer?.id {
                ProfileHeaderAudioBar(audio: profileHeaderAudio, scope:
                    PulseProfileSignedScope(session.sessionGeneration, session.api, viewer: owner, subject: owner))
            }
        }
        .modifier(ProfileVerificationFeed(session: session, subject: session.viewer?.id, update: { verifiedProfile = $0 }))
        .frame(maxWidth: .infinity)
        .padding(.top, 4)
    }

    /// 96pt avatar; online renders the #FF9F0A dot ringed in the ground.
    private var avatarBadge: some View {
        CurrentOwnerPresence(session:session,prefs:prefs){presence in
            PulseAvatar(
                name: prefs.viewer?.name ?? "You",
                color: PulseTheme.color(named: prefs.viewer?.color),
                photoPath: prefs.viewer?.avatar,
                online: presence.online,
                size: 96, subject: prefs.viewer?.id,
            )
            .overlay { ProfileAvatarAura(style: coverStyle) }
            .overlay(alignment: .bottomTrailing) {
                if presence.showsDot {
                    Circle()
                        .fill(presence.online ? PulseTheme.emberOnline : PulseTheme.presenceOffline)
                        .frame(width: 18, height: 18)
                        .overlay(Circle().strokeBorder(soft ? PulseSoftSurface.floor : PulseTheme.readingSeasonField, lineWidth: 3))
                        .offset(x: 2, y: 2)
                        .accessibilityHidden(true)
                }
            }
            .accessibilityLabel(presence.label)
        }
    }

    /// @handle when it exists (tap to copy - the chip behavior moved into
    /// the label itself), otherwise the honest placeholder.
    private var handleLine: some View {
        Button(action: copyHandle) {
            let handle = prefs.viewer?.username ?? ""
            PremiumProfileHandle(text: handleCopied ? "Copied" : (handle.isEmpty ? "Set your handle" : "@" + handle),
                enabled: coverStyle?.nameMotion == true && !handle.isEmpty && !handleCopied,
                tint: profileQuiet)
                .font(.subheadline.weight(.medium))
                .fixedSize(horizontal: false, vertical: true)
                .foregroundStyle(profileQuiet)
                .padding(.horizontal, 12)
                .frame(minWidth: 44, minHeight: 44)
                .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
        .accessibilityLabel(handleCopied ? "Handle copied" : (prefs.viewer?.username?.isEmpty != false ? "Set your handle" : "Copy handle"))
    }

    /// Status + bio at 13pt (existing prefs values verbatim).
    private var statusBioBlock: some View {
        VStack(spacing: 6) {
            if !(prefs.viewerStatusEmoji ?? "").isEmpty || !(prefs.viewerStatusText ?? "").isEmpty {
                Group {
                    // R18-b - stored value is an icon ID (unknown -> registry default).
                    if let emoji = prefs.viewerStatusEmoji, !emoji.isEmpty {
                        HStack(spacing: 6) {
                            Image(systemName: (PulseStatusIconId.normalize(emoji) ?? PulseStatusIconId.fallback).symbolName)
                                .font(.system(size: 13, weight: .semibold))
                                .foregroundStyle(profileAccent)
                                .accessibilityLabel((PulseStatusIconId.normalize(emoji) ?? PulseStatusIconId.fallback).label)
                            if let text = prefs.viewerStatusText, !text.isEmpty {
                                Text(text)
                                    .font(.subheadline.weight(.medium))
                                    .foregroundStyle(profileQuiet)
                                    .fixedSize(horizontal: false, vertical: true)
                            }
                        }
                    } else if let text = prefs.viewerStatusText, !text.isEmpty {
                        Text(text)
                            .font(.subheadline.weight(.medium))
                            .foregroundStyle(profileQuiet)
                            .fixedSize(horizontal: false, vertical: true)
                    }
                }
                .modifier(ProfileStatusMotion(effect: coverStyle?.statusMotion, tint: profileAccent,
                                              glyph: prefs.viewerStatusEmoji, text: prefs.viewerStatusText))
                .id(session.sessionGeneration)
            }
            let bio = prefs.viewerAbout?.trimmingCharacters(in: .whitespacesAndNewlines) ?? ""
            ProfileBioText(text: bio.isEmpty ? "No bio yet" : bio,
                style: bio.isEmpty ? nil : coverStyle?.bioStyle,
                accent: profileAccent, foreground: profileQuiet,
                typeface: bio.isEmpty ? nil : coverStyle?.bioFont,
                useGradient: bio.isEmpty ? nil : coverStyle?.bioGradient, animate: bio.isEmpty ? nil : coverStyle?.bioAnimated)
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
        Group {
            if textSize >= .xxxLarge {
                VStack(alignment: .leading, spacing: 10) { profileStats }
            } else {
                HStack(alignment: .top, spacing: 12) { profileStats }
            }
        }
        .padding(14)
        .frame(maxWidth: .infinity, alignment: .leading)
        .background(profileSurface, in: RoundedRectangle(cornerRadius: 18))
        .overlay {
            if stronger {
                RoundedRectangle(cornerRadius: 18)
                    .strokeBorder(profileRim)
                    .allowsHitTesting(false)
            }
        }
    }

    @ViewBuilder private var profileStats: some View {
        statCard(label: "Messages", value: statsValueText)
        statCard(label: "Chats", value: roomsValueText)
        statCard(label: "Coins", value: coinsValueText)
    }

    private func statCard(label: String, value: String) -> some View {
        VStack(alignment: .leading, spacing: 3) {
            Text(label)
                .font(.footnote)
                .foregroundStyle(profileQuiet)
                .fixedSize(horizontal: false, vertical: true)
            Text(value)
                .font(.body.weight(.semibold))
                .monospacedDigit()
                .foregroundStyle(profileInk)
        }
        .frame(maxWidth: .infinity, alignment: .leading)
        .accessibilityElement(children: .ignore)
        .accessibilityLabel(label)
        .accessibilityValue(value == "·" ? "Loading" : (value == "—" || value == "-" ? "Unavailable" : value))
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

    /// Share only appears when the account already has a handle.
    private var actionCapsules: some View {
        ViewThatFits(in:.horizontal){
            HStack(spacing: 10) { profileActions }.fixedSize(horizontal: true, vertical: false)
            VStack(alignment: .leading, spacing: 8) { profileActions }
        }
    }

    @ViewBuilder private var profileActions: some View {
        Button {
            editProfileOpen = true
        } label: {
            profileActionLabel("Edit profile", icon: "pencil", primary: true)
        }
        .buttonStyle(.plain)

        if let handle = prefs.viewer?.username, !handle.isEmpty {
            ShareLink(item: Self.shareMessage(handle: handle, userId: prefs.viewer?.id)) {
                profileActionLabel("Share profile", icon: "square.and.arrow.up", primary: false)
            }
            .buttonStyle(.plain)
            .accessibilityLabel("Share profile, find me on Pulse at \(handle)")
        }
    }

    private func profileActionLabel(_ title: String, icon: String, primary: Bool) -> some View {
        let shape = RoundedRectangle(cornerRadius: 14)
        return Label(title, systemImage: icon)
            .font(.subheadline.weight(.semibold))
            .foregroundStyle(primary ? profileOnAction : profileInk)
            .padding(.horizontal, 14)
            .padding(.vertical, 6)
            .frame(minHeight: 44)
            .background {
                shape.fill(primary ? profileAccent : profileControlFill)
            }
            .contentShape(shape)
    }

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

    private func signOut() {
        PulseHaptics.tap()
        Task { await session.signOutCurrent(using: prefs) }
    }

    @State private var statsReadId = UUID()
    @State private var walletReadId = UUID()

    @MainActor private func loadStats(expectedOwner: ProfileMutationGate.Owner) async {
        guard !Task.isCancelled, currentCoverOwner == expectedOwner else { return }
        let owner = expectedOwner.userId, epoch = expectedOwner.session, api = session.api, ticket = UUID()
        let accountStore = session.store
        statsReadId = ticket; stats = nil; statsFailed = false
        do {
            let fresh = try await api.userStats(owner)
            guard !Task.isCancelled, statsReadId == ticket, currentCoverOwner == expectedOwner,
                  session.ownsSignedRoomRead(api, generation: epoch, store: accountStore) else { return }
            stats = fresh
        } catch {
            guard !Task.isCancelled, statsReadId == ticket, currentCoverOwner == expectedOwner,
                  session.ownsSignedRoomRead(api, generation: epoch, store: accountStore) else { return }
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
                ChatInk.bookmark.glyph(20).foregroundStyle(profileAccent)
                Text("Saved messages")
                    .font(.body.weight(.medium))
                    .foregroundStyle(profileInk)
                Spacer()
                ChatInk.chevronRight.glyph(14).foregroundStyle(profileQuiet)
            }
            .padding(.horizontal, 14)
            .frame(minHeight: 52)
            .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
        .accessibilityLabel("Saved messages")
        .background(profileSurface, in: RoundedRectangle(cornerRadius: 18))
        .overlay {
            if stronger {
                RoundedRectangle(cornerRadius: 18)
                    .strokeBorder(profileRim)
                    .allowsHitTesting(false)
            }
        }
    }

    /// Account actions keep independent VoiceOver labels and a full-width tap target.
    private var accountCard: some View {
        VStack(spacing: 0) {
            Button {
                copyAccountId()
            } label: {
                HStack(spacing: 12) {
                    emberRowIcon("touchid")
                    VStack(alignment: .leading, spacing: 1) {
                        Text(idCopied ? "Account ID copied" : "Copy account ID")
                            .font(.subheadline.weight(.medium))
                            .foregroundStyle(profileInk)
                        Text(prefs.viewer?.id ?? "")
                            .font(.footnote.monospaced())
                            .foregroundStyle(profileQuiet)
                            .lineLimit(textSize >= .xxxLarge ? nil : 1)
                            .truncationMode(.middle)
                    }
                    Spacer()
                    Image(systemName: idCopied ? "checkmark" : "doc.on.doc")
                        .font(.system(size: 13, weight: .semibold))
                        .foregroundStyle(idCopied ? profileAccent : profileQuiet)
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
                        .font(.subheadline.weight(.medium))
                        .foregroundStyle(profileInk)
                    Spacer()
                    Image(systemName: "chevron.right")
                        .font(.system(size: 12, weight: .semibold))
                        .foregroundStyle(profileQuiet)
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
                        .foregroundStyle(profileFailure)
                        .frame(width: 24)
                    VStack(alignment: .leading, spacing: 1) {
                        Text("Sign out")
                            .font(.subheadline.weight(.medium))
                            .foregroundStyle(profileFailure)
                        Text("Return to the welcome screen. Nothing is deleted.")
                            .font(.footnote)
                            .foregroundStyle(profileQuiet)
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
        .background(profileCardMaterial)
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
                HStack(alignment: .top, spacing: 10) {
                    emberRowIcon("bitcoinsign.circle")
                    profileStackLayout {
                        Text("Coin balance").font(.subheadline.weight(.medium)).foregroundStyle(profileInk)
                            .frame(maxWidth: .infinity, alignment: .leading)
                        switch walletPhase {
                        case .loading:
                            ProgressView().controlSize(.small).tint(profileAccent)
                        case .failed:
                            Text("Retry").font(.footnote.weight(.semibold)).foregroundStyle(profileAccent)
                        case .loaded:
                            Text(walletCoins.formatted()).font(.subheadline.monospacedDigit().weight(.semibold))
                                .foregroundStyle(profileInk)
                        }
                    }
                }
                .frame(minHeight: 44)
                .contentShape(Rectangle())
            }
            .buttonStyle(.plain)
            .disabled(walletPhase != .failed)
            .accessibilityLabel(walletPhase == .loaded ? "Coin balance \(walletCoins.formatted())"
                : walletPhase == .failed ? "Coin balance unavailable. Retry" : "Loading coin balance")
            Text("Earn coins from check-ins and tasks, spend them in the Hub.")
                .font(.footnote)
                .foregroundStyle(profileQuiet)
        }
        .padding(14)
        .frame(maxWidth: .infinity, alignment: .leading)
        .background(profileCardMaterial)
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
                        .foregroundStyle(profileAccent)
                        .accessibilityLabel((PulseStatusIconId.normalize(emoji) ?? PulseStatusIconId.fallback).label)
                    Text(prefs.viewerStatusText ?? "")
                        .font(.subheadline)
                        .foregroundStyle(profileQuiet)
                        .fixedSize(horizontal: false, vertical: true)
                }
            } else if let text = prefs.viewerStatusText, !text.isEmpty {
                Text(text)
                    .font(.subheadline)
                    .foregroundStyle(profileQuiet)
            } else {
                Text("No status set")
                    .font(.subheadline)
                    .foregroundStyle(profileQuiet)
            }
        }
        .padding(14)
        .frame(maxWidth: .infinity, alignment: .leading)
        .background(profileCardMaterial)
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
                HStack(spacing: 8) {
                    profileStackLayout {
                        Label("App theme", systemImage: "paintbrush")
                            .foregroundStyle(profileAccent)
                            .frame(maxWidth: .infinity, alignment: .leading)
                        Text(prefs.uiTheme.appearanceTitle).foregroundStyle(profileQuiet)
                    }
                    ChatInk.chevronRight.glyph(14).foregroundStyle(profileQuiet)
                }
                .font(.subheadline)
                .frame(minHeight: 44)
                .contentShape(Rectangle())
            }
            .buttonStyle(.plain)
            .accessibilityHint("Opens Settings, where you can change the app theme.")
            if textSize >= .xxxLarge {
                colorModePicker.pickerStyle(.menu).frame(minHeight: 44)
            } else {
                colorModePicker.pickerStyle(.segmented)
            }

            VStack(alignment: .leading, spacing: 10) {
                Text("Ambient field")
                    .font(.system(size: 13.5, weight: .semibold))
                    .foregroundStyle(profileInk)
                Text("The web's WebGL modes, rebuilt with Metal + Canvas - same palette, same physics.")
                    .font(.footnote)
                    .foregroundStyle(profileQuiet)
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
        .background(profileCardMaterial)
    }

    private var colorModePicker: some View {
        Picker("Color mode", selection: Binding(get: { prefs.appearance }, set: { prefs.setAppearance($0) })) {
            Text("System").tag("system")
            Text("Light").tag("light")
            Text("Dark").tag("dark")
        }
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
                            .strokeBorder(selected ? profileAccent : profileRim, lineWidth: selected ? 2.5 : 1),
                    )
                Text(mode.label)
                    .font(.caption.weight(selected ? .bold : .medium))
                    .foregroundStyle(selected ? profileAccent : profileQuiet)
            }
        }
        .buttonStyle(PulseButtonStyle())
        .accessibilityAddTraits(selected ? [.isSelected] : [])
    }

    /// Motion note (unchanged copy - Reduce Motion is honored system-wide).
    private var motionCard: some View {
        VStack(alignment: .leading, spacing: 8) {
            emberCardHeader("Motion")
            Label("Respects system Reduce Motion", systemImage: "figure.mind.and.body")
                .font(.system(size: 12.5))
                .foregroundStyle(profileQuiet)
            Text("Particles, springs and the ambient loop all render a single static frame when Reduce Motion is on.")
                .font(.footnote)
                .foregroundStyle(profileQuiet)
                .fixedSize(horizontal: false, vertical: true)
        }
        .padding(14)
        .frame(maxWidth: .infinity, alignment: .leading)
        .background(profileCardMaterial)
    }

    private var aboutCard: some View {
        VStack(alignment: .leading, spacing: 8) {
            emberCardHeader("About")
            aboutLine(label: "Version", value: "1.0.0-native")
            aboutLine(label: "Stack", value: "SwiftUI · GRDB · Socket.IO")
            Text("Rebuilt natively against the same live gateway as the web app - chats, rooms, reactions, typing and presence are real.")
                .font(.footnote)
                .foregroundStyle(profileQuiet)
                .fixedSize(horizontal: false, vertical: true)
        }
        .padding(14)
        .frame(maxWidth: .infinity, alignment: .leading)
        .background(profileCardMaterial)
    }

    private func aboutLine(label: String, value: String) -> some View {
        profileStackLayout {
            Text(label).font(.subheadline.weight(.medium)).foregroundStyle(profileInk)
                .frame(maxWidth: .infinity, alignment: .leading)
            Text(value).font(.subheadline).foregroundStyle(profileQuiet)
        }
    }

    // ── ember card primitives (EMB-I) ────────────────────────

    /// Small uppercase card header (web ProfileSection title).
    private func emberCardHeader(_ title: String) -> some View {
        Text(title).font(.headline).foregroundStyle(profileInk).accessibilityAddTraits(.isHeader)
    }

    /// Quiet row glyph - white at 80%, no accent tile (ember language).
    private func emberRowIcon(_ name: String) -> some View {
        Image(systemName: name)
            .font(.system(size: 20, weight: .medium))
            .foregroundStyle(profileQuiet)
            .frame(width: 24)
    }

    private var profileCardMaterial: some View {
        let shape = RoundedRectangle(cornerRadius: 18, style: .continuous)
        return shape.fill(profileSurface).overlay {
            if stronger { shape.strokeBorder(profileRim, lineWidth: 1.5).allowsHitTesting(false) }
        }
    }

    private var cardSeparator: some View {
        Rectangle()
            .fill(profileRim)
            .frame(height: 1)
            .padding(.leading, 50)
    }

    /// R47 - the shared text: verbatim web copy (profile-tab.tsx:270) plus
    /// the pulse://user/{id} deep link when the viewer id exists (the app
    /// scheme registered in project.yml; PulseDeepLink routes it back in).
    static func shareMessage(handle: String, userId: String?) -> String {
        let trimmed=handle.trimmingCharacters(in:.whitespacesAndNewlines)
        let clean=trimmed.hasPrefix("@") ? String(trimmed.dropFirst()) : trimmed
        guard !clean.isEmpty else{return ""}
        var text = "Find me on Pulse - @\(clean)"
        if let userId, userId.range(of:"^[a-zA-Z0-9_-]{1,128}$",options:.regularExpression) != nil {
            text += "\n\(PulseDeepLink.scheme)://user/\(userId)"
        }
        return text
    }
}


/// Local-clock cover for Anuxeve. Decorative only: no location permission or
/// server-side timezone disclosure. TimelineView handles resume and day changes.
struct AnuxeveProfileScene: View {
    var theme:String="classic"
    var allowsMotion = true
    var interactive = false
    var atmosphere = "natural"
    @State private var pan: CGFloat = 0
    @GestureState private var drag: CGFloat = 0
    @Environment(\.accessibilityReduceMotion) private var reduceMotion
    @Environment(\.scenePhase) private var scenePhase
    @Environment(\.pulseAnimationIntensity) private var intensity
    @State private var skyClock = SkyClock()
    @State private var clockRevision = 0
    @State private var sceneVisible = false
    @State private var sceneWidth: CGFloat = 0
    @State private var motion = ProfileSkyMotion()
    @Environment(\.pulseRaisedContrast) private var raisedContrast
    @Environment(\.colorSchemeContrast) private var systemContrast
    @Environment(\.accessibilityReduceTransparency) private var reduceTransparency

    private enum DayPhase: Equatable {
        case morning, daylight, dusk, night

        static func at(_ date: Date) -> Self {
            switch Calendar.autoupdatingCurrent.component(.hour, from: date) {
            case 5..<10: return .morning
            case 10..<17: return .daylight
            case 17..<21: return .dusk
            default: return .night
            }
        }

        var label: String {
            switch self {
            case .morning: "Morning"
            case .daylight: "Daylight"
            case .dusk: "Dusk"
            case .night: "Night"
            }
        }

        static func nextBoundary(after date: Date) -> Date? {
            let calendar = Calendar.autoupdatingCurrent
            return [5, 10, 17, 21].compactMap { hour in
                calendar.nextDate(after: date, matching: DateComponents(hour: hour, minute: 0, second: 0),
                    matchingPolicy: .nextTime, repeatedTimePolicy: .first, direction: .forward)
            }.min()
        }
    }

    private struct SceneClockKey: Hashable { let active: Bool; let revision: Int }
    private struct MotionKey: Equatable { let active: Bool, skipOpening: Bool, gentle: Bool }


    /// A single civil read and monotonic anchor. Only the visible renderer samples it.
    private struct SkyClock {
        let civil: Date
        let stamp: ContinuousClock.Instant
        let anchor: Double

        init(_ now: Date = Date()) {
            civil = now
            stamp = ContinuousClock().now
            let local = Calendar.autoupdatingCurrent.dateComponents([.hour, .minute, .second, .nanosecond], from: now)
            let hour = Double(local.hour ?? 0) * 60
            let minute = Double(local.minute ?? 0)
            let seconds = Double(local.second ?? 0) / 60
            let fraction = Double(local.nanosecond ?? 0) / 60_000_000_000
            anchor = hour + minute + seconds + fraction
        }

        func minute(running: Bool, visible: Bool) -> Double {
            let d = stamp.duration(to: ContinuousClock().now).components
            let age = Double(d.seconds) + Double(d.attoseconds) / 1e18
            // If drawing resumes before the clock task, show the current sky immediately.
            if visible && age > 65 { return SkyClock().anchor }
            let elapsed = running ? min(65, max(0, age)) : 0
            return (anchor + elapsed / 60).truncatingRemainder(dividingBy: 1440)
        }
    }

    private struct SkyKey { let minute: Double; let pigments: [UInt32] }

    // Zenith, high sky, horizon, far ridge, foreground, light, ice-cloud tint.
    // The first/last entries are identical, so midnight is not a palette boundary.
    private static let skyKeys = [
        SkyKey(minute: 0, pigments: [0x0C1730, 0x182A48, 0x2B3D60, 0x2C4156, 0x182A3F, 0xE9ECDB, 0x839BBC]),
        SkyKey(minute: 248, pigments: [0x101D37, 0x26354F, 0x4C405F, 0x34445A, 0x1C2D40, 0xECE9D7, 0x8A92B5]),
        SkyKey(minute: 300, pigments: [0x263A55, 0x526184, 0xB4726C, 0x47586A, 0x283B4A, 0xFBD7A1, 0xC4A3A1]),
        SkyKey(minute: 380, pigments: [0x476D90, 0x94A4BA, 0xF3BE87, 0x5F786F, 0x334F4C, 0xFFF0B4, 0xFCE2C1]),
        SkyKey(minute: 520, pigments: [0x487FAF, 0x8CB5CF, 0xE5D9BF, 0x709B89, 0x466B60, 0xFFF8D9, 0xEDF2E3]),
        SkyKey(minute: 600, pigments: [0x377BAC, 0x7BB0D1, 0xC9E1DE, 0x749E8C, 0x426F61, 0xFFF9DE, 0xE7F1EE]),
        SkyKey(minute: 800, pigments: [0x397CAA, 0x82B4D0, 0xD9E5DD, 0x769E88, 0x426B5D, 0xFFF8DC, 0xEEF4E8]),
        SkyKey(minute: 960, pigments: [0x4D7DA4, 0x9CB2C2, 0xE9D1AD, 0x7F9A83, 0x486D60, 0xFFF1BB, 0xF6E9CD]),
        SkyKey(minute: 1020, pigments: [0x5D749A, 0xA6A9B5, 0xF1AD75, 0x83917E, 0x456057, 0xFFE0A2, 0xF9D6B8]),
        SkyKey(minute: 1110, pigments: [0x505B83, 0xAEA0AB, 0xE99670, 0x776C70, 0x404A52, 0xFFCB91, 0xF7BFAC]),
        SkyKey(minute: 1170, pigments: [0x2C355B, 0x5E5474, 0xAF686E, 0x624953, 0x303748, 0xFDB482, 0xDC9FA7]),
        SkyKey(minute: 1200, pigments: [0x192747, 0x394161, 0x604B6A, 0x474853, 0x252E43, 0xF1D5AF, 0xA4A8C4]),
        SkyKey(minute: 1260, pigments: [0x15213E, 0x303A58, 0x4E4B6D, 0x404456, 0x212D43, 0xEFE3CE, 0x9CA9C6]),
        SkyKey(minute: 1330, pigments: [0x111D38, 0x293A5B, 0x404A70, 0x3A4660, 0x203149, 0xEDEADB, 0x91A2C4]),
        SkyKey(minute: 1440, pigments: [0x0C1730, 0x182A48, 0x2B3D60, 0x2C4156, 0x182A3F, 0xE9ECDB, 0x839BBC]),
    ]

    private static let skyStars: [(CGFloat, CGFloat)] = [
        (0.067, 0.14), (0.15, 0.30), (0.24, 0.11), (0.35, 0.25), (0.43, 0.10),
        (0.52, 0.36), (0.68, 0.19), (0.77, 0.15), (0.87, 0.32), (0.94, 0.09),
    ]

    private func skyCurve(_ a: Double, _ b: Double, _ t: Double) -> Double {
        let f = min(1, max(0, (t - a) / (b - a)))
        return f * f * (3 - 2 * f)
    }

    private func skyWindow(_ t: Double, _ inStart: Double, _ inEnd: Double, _ outStart: Double, _ outEnd: Double) -> Double {
        skyCurve(inStart, inEnd, t) * (1 - skyCurve(outStart, outEnd, t))
    }

    private func skyPalette(_ minute: Double) -> [Color] {
        let end = max(1, Self.skyKeys.firstIndex { minute < $0.minute } ?? 1)
        let a = Self.skyKeys[end - 1], b = Self.skyKeys[end]
        let mix = skyCurve(a.minute, b.minute, minute)
        func linear(_ v: Double) -> Double {
            v <= 0.04045 ? v / 12.92 : pow((v + 0.055) / 1.055, 2.4)
        }
        func channel(_ x: UInt32, _ y: UInt32, _ shift: UInt32) -> Double {
            let a = linear(Double((x >> shift) & 255) / 255)
            let b = linear(Double((y >> shift) & 255) / 255)
            let light = a + mix * (b - a)
            return light <= 0.0031308 ? 12.92 * light : 1.055 * pow(light, 1 / 2.4) - 0.055
        }
        return zip(a.pigments, b.pigments).map { pair in
            let (x, y) = pair
            return Color(.sRGB, red: channel(x, y, 16), green: channel(x, y, 8), blue: channel(x, y, 0))
        }
    }

    private struct SkyLight {
        let sunX: Double, sunY: Double, sun: Double, moonX: Double, moonY: Double, moon: Double
        let stars: Double, swallows: Double, hazeX: Double, haze: Double, cloud: Double
    }

    private func skyLight(_ minute: Double) -> SkyLight {
        func age(_ start: Double) -> Double { (minute - start + 1440).truncatingRemainder(dividingBy: 1440) }
        let solarAge = age(300), lunarAge = age(1135)
        // Advance the illustrated sunset only after 16:00; dawn follows the original arc.
        let solarTrack = solarAge + 90 * skyCurve(660, 870, solarAge)
        let solar = min(1, max(0, solarTrack / 960))
        // An early crescent clears the scenery by 20:00 and rejoins the original
        // overnight arc before dawn. Neither disc is visible when its arc resets.
        let moonHandoff = skyCurve(100, 440, lunarAge)
        let lunar = min(1, max(0, (lunarAge - 125 * moonHandoff) / 480))
        let moonRise = lunar + 0.17 * sin(Double.pi * lunar) * (1 - moonHandoff)
        let moonAcross = 0.10 + 0.72 * lunar + 0.08 * moonHandoff * (1 - lunar)
        let sunHeight = sin(Double.pi * solar), moonHeight = sin(Double.pi * moonRise)
        let sun = skyWindow(solarTrack, 0, 56, 908, 960)
        let moon = skyWindow(lunarAge, 0, 67, 543, 605)
        let stars = skyWindow(age(1150), 0, 95, 513, 590)
        let swallows = skyWindow(solarAge, 4, 49, 258, 336)
        let dawn = skyWindow(age(255), 0, 102, 166, 271)
        let dusk = skyWindow(age(990), 0, 123, 208, 338)
        // The twilight light is independent of the invisible discs' reset positions.
        let east = 0.15 + 0.18 * skyCurve(22, 270, age(255))
        let west = 0.64 + 0.19 * skyCurve(38, 337, age(990))
        let hazeX = dawn + dusk > 0 ? (dawn * east + dusk * west) / (dawn + dusk) : 0.5
        let dayVeil = skyWindow(age(270), 0, 176, 885, 1087)
        return SkyLight(sunX: 0.12 + 0.76 * solar, sunY: 0.815 - 0.65 * sunHeight, sun: sun,
                        moonX: moonAcross, moonY: 0.695 - 0.49 * moonHeight, moon: moon,
                        stars: stars, swallows: swallows, hazeX: hazeX, haze: 0.27 * max(dawn, dusk),
                        cloud: 0.29 + 0.29 * dayVeil)
    }

    // Original Blender masks per layer; civil-time colors stay in this renderer.
    private func skyRidge(_ context: GraphicsContext, size: CGSize, mask: String, exposed: String,
                          base: Color, light: Color, lightGain: Double) {
        let box = CGRect(origin: .zero, size: size)
        var terrain = context.resolve(Image(mask).renderingMode(.template))
        terrain.shading = .color(base)
        context.draw(terrain, in: box)
        var relief = context.resolve(Image(exposed).renderingMode(.template))
        relief.shading = .color(light)
        var grade = context
        grade.opacity = lightGain
        grade.draw(relief, in: box)
    }

    // As on Android, SrcAtop keeps cloud coverage untouched, including clear
    // space and the existing feathered edge. The civil lights grade only cirrus.
    private struct CirrusLight {
        let warmX: Double, warmRadius: Double, warm: Double, ember: Double, moon: Double
    }

    private func cirrusLight(_ light: SkyLight) -> CirrusLight {
        let lowSun = skyCurve(0.35, 0.77, light.sunY)
        let warmSun = light.sun * (0.055 + 0.225 * lowSun)
        let warmHaze = light.haze * 0.30
        let total = warmSun + warmHaze
        let center = total > 0 ? (light.sunX * warmSun + light.hazeX * warmHaze) / total : 0.5
        let cool = light.moon * 0.13 * (1 - skyCurve(0.03, 0.22, warmSun))
        return CirrusLight(warmX: center, warmRadius: 0.34 + 0.10 * lowSun, warm: min(0.34, total),
                           ember: 0.12 + 0.62 * lowSun, moon: cool)
    }

    private func cirrusReflection(_ context: GraphicsContext, bounds: CGRect, center: CGFloat, span: CGFloat,
                                  color: Color, gain: Double) {
        guard gain > 0.001 else { return }
        let edge = color.opacity(0)
        let stops = Gradient(stops: [
            .init(color: edge, location: 0), .init(color: color.opacity(gain * 0.36), location: 0.25),
            .init(color: color.opacity(gain), location: 0.5),
            .init(color: color.opacity(gain * 0.36), location: 0.75), .init(color: edge, location: 1),
        ])
        context.fill(Path(bounds), with: .linearGradient(stops,
            startPoint: CGPoint(x: center - span, y: bounds.minY),
            endPoint: CGPoint(x: center + span, y: bounds.minY)))
    }

    private func skyGlow(_ context: GraphicsContext, center: CGPoint, radius: CGFloat, ink: Color, gain: Double) {
        guard gain > 0.001, radius > 0 else { return }
        let bounds = CGRect(x: center.x-radius, y: center.y-radius, width: 2*radius, height: 2*radius)
        let gradient = Gradient(stops: [
            .init(color: ink.opacity(gain), location: 0), .init(color: ink.opacity(gain * 0.54), location: 0.30),
            .init(color: ink.opacity(gain * 0.14), location: 0.64), .init(color: ink.opacity(0), location: 1),
        ])
        context.fill(Path(ellipseIn: bounds), with: .radialGradient(gradient, center: center, startRadius: 0, endRadius: radius))
    }

    private func skySwallows(_ context: GraphicsContext, size: CGSize, opacity: Double, clock: Double,
                              moving: Bool, scale: CGFloat, ink: Color, strong: Bool) {
        guard opacity > 0.001 else { return }
        for index in 0..<3 {
            let i = Double(index)
            let elapsed = (clock + 5.6 - i * 1.57).truncatingRemainder(dividingBy: 34)
            let progress = moving ? (elapsed + 34).truncatingRemainder(dividingBy: 34) / 34 : 0.30 - i * 0.066
            let x = size.width * CGFloat(-0.135 + 1.27 * progress)
            let rise = 0.142 * sin(Double.pi * progress)
            let bob = moving ? 0.008 * sin(clock * 0.90 + i * 0.68) : 0
            let y = size.height * CGFloat(0.418 - rise + i * 0.037 + bob)
            let glide = 0.27 + 0.73 * skyCurve(-0.45, 0.71, sin(clock * 0.81 + i * 1.17))
            let wing = moving ? glide * sin(clock * (5.1 + 0.40 * i) + 0.92 * i) : 0.18 - 0.11 * i
            let feather = CGFloat(wing * 2.6), span = scale * CGFloat(1 - i * 0.16)
            let bank = moving ? 0.075 * sin(clock * 0.76 + i) : 0
            let roll = CGFloat(0.11 * (progress - 0.40) + bank)
            func mark(_ dx: CGFloat, _ dy: CGFloat) -> CGPoint {
                CGPoint(x: x + (dx - dy * roll) * span, y: y + (dy + dx * roll) * span)
            }
            var bird = Path()
            bird.move(to: mark(8, -0.45))
            bird.addQuadCurve(to: mark(1.1, -1.35), control: mark(4, -2.2))
            bird.addQuadCurve(to: mark(-7.8, -6.1 + feather), control: mark(-2.1, -5.1 + feather))
            bird.addQuadCurve(to: mark(-2.9, -0.45), control: mark(-3.4, -2.7 + feather * 0.45))
            bird.addLine(to: mark(-9.7, 2.9))
            bird.addLine(to: mark(-5.6, 2))
            bird.addLine(to: mark(-8.6, 5.2))
            bird.addQuadCurve(to: mark(-0.8, 1.8), control: mark(-3.9, 3.7))
            bird.addQuadCurve(to: mark(5.8, 5.6 - feather), control: mark(2.7, 4.9 - feather))
            bird.addQuadCurve(to: mark(3.4, 0.65), control: mark(4.5, 2.1 - feather * 0.44))
            bird.addQuadCurve(to: mark(8, -0.45), control: mark(6, 0.06))
            bird.closeSubpath()
            context.fill(bird, with: .color(ink.opacity(opacity * (strong ? 0.96 : 0.78 - i * 0.115))))
        }
    }

    private var panning: Bool {
        interactive && allowsMotion && sceneMotion && theme != "classic"
    }

    private var sceneMotion: Bool {
        sceneVisible && intensity != .still && !reduceMotion && !PulseMotion.reduceMotion && scenePhase == .active
    }

    private func color(_ hex: UInt32) -> Color {
        Color(red: Double((hex >> 16) & 255)/255, green: Double((hex >> 8) & 255)/255, blue: Double(hex & 255)/255)
    }
    // The palette colors are authored sRGB values, not UIKit system/dynamic colors.
    private func solarGrade(_ pigment: Color, toward target: UInt32, fraction: Double) -> Color {
        var r: CGFloat = 0, g: CGFloat = 0, b: CGFloat = 0, a: CGFloat = 0
        guard UIColor(pigment).getRed(&r, green: &g, blue: &b, alpha: &a) else { return pigment }
        func mix(_ value: CGFloat, _ shift: Int) -> Double {
            let destination = Double((target >> shift) & 255) / 255
            return Double(value) + (destination - Double(value)) * fraction
        }
        return Color(red: mix(r, 16), green: mix(g, 8), blue: mix(b, 0))
    }


    private func sceneTimeline(animated: Bool, visible: Bool, softLight: Bool) -> some View {
        let canPan = panning
        let panoramaOverscan: CGFloat = canPan ? 1.10 : 1
        let settled = pan
        let moving = drag
        return TimelineView(.animation(minimumInterval: 1.0 / 24, paused: !animated)) { _ in
            let frameTime = ContinuousClock().now
            let motionSample = motion.sample(moving: animated, at: frameTime)
            let carriedPhase = motion.carriedPhase(at: frameTime)
            let minute = skyClock.minute(running: animated, visible: visible)
            let palette = skyPalette(minute)
            let light = skyLight(minute)
            Canvas { context, size in
                drawScene(context, size: size, palette: palette, light: light,
                          motionSample: motionSample, carriedPhase: carriedPhase,
                          canPan: canPan, panoramaOverscan: panoramaOverscan,
                          settled: settled, moving: moving, animated: animated, softLight: softLight)
            }
        }
        .scaleEffect(x: panoramaOverscan, y: 1)
        .clipped()
    }

    private func drawScene(_ context: GraphicsContext, size: CGSize, palette: [Color], light: SkyLight,
                           motionSample: (phase: Double, opening: CGFloat), carriedPhase: Double,
                           canPan: Bool, panoramaOverscan: CGFloat, settled: CGFloat, moving: CGFloat,
                           animated: Bool, softLight: Bool) {
        let phase = motionSample.phase
        let w = size.width, h = size.height
        guard w > 1, h > 1 else { return }
        let scale: CGFloat = min(w / 360, h / 132)
        let fraction: CGFloat = min(0.04, max(-0.04, settled + moving / max(1, w) * 0.22))
        let travel: CGFloat = canPan ? w * fraction : 0
        func pt(_ x: CGFloat, _ y: CGFloat) -> CGPoint { CGPoint(x: x*w, y: y*h) }
        let frame = Path(CGRect(origin: .zero, size: size))
        let gradient = Gradient(stops: [
            .init(color: palette[0], location: 0), .init(color: palette[1], location: 0.49),
            .init(color: palette[2], location: 0.86), .init(color: palette[2], location: 1),
        ])
        context.fill(frame, with: .linearGradient(gradient, startPoint: pt(0, 0), endPoint: pt(0, 1)))
        if atmosphere != "natural" {
            let tint: Color = atmosphere == "mist" ? color(0xFFB9D5E3).opacity(0.33)
                : atmosphere == "honey" ? color(0xFFEFB66B).opacity(0.25)
                : color(0xFF645A9E).opacity(0.36)
            context.fill(frame, with: .linearGradient(Gradient(colors: [tint, .clear]),
                startPoint: pt(0, 0), endPoint: pt(0, 1)))
        }

        // Fixed optical order: atmosphere/haze, stars and discs, ice cloud,
        // birds, then the existing landscape and its foreground planes.
        var sky = context
        sky.translateBy(x: travel * 0.16, y: 0)
        var cloud = context
        cloud.translateBy(x: travel * 0.38, y: 0)
        var birds = context
        birds.translateBy(x: travel * 0.48, y: 0)
        var middle = context
        middle.translateBy(x: travel * 0.62, y: 0)
        var foreground = context
        foreground.translateBy(x: travel, y: 0)
        let sun = pt(CGFloat(light.sunX), CGFloat(light.sunY))
        let moon = pt(CGFloat(light.moonX), CGFloat(light.moonY))
        let moonInk = color(0xE5EDF0)
        let horizonWarmth = skyCurve(0.39, 0.83, light.sunY)
        if softLight {
            skyGlow(sky, center: pt(CGFloat(light.hazeX), 0.68), radius: max(w * 0.57, h * 1.18),
                    ink: palette[2], gain: light.haze)
            if light.sun > 0.001 {
                let scatter = solarGrade(palette[5], toward: 0xF8A16B, fraction: horizonWarmth * 0.52)
                let radius: CGFloat = CGFloat(49 + 19 * horizonWarmth) * scale
                let openingScale: CGFloat = 1 - 0.055 * motionSample.opening
                let gain: Double = light.sun * (0.21 + 0.14 * horizonWarmth)
                skyGlow(sky, center: sun, radius: radius * openingScale, ink: scatter, gain: gain)
            }
            skyGlow(sky, center: moon, radius: 44 * scale, ink: moonInk, gain: light.moon * 0.17)
        }
        if light.stars > 0.001 {
            for (index, star) in Self.skyStars.enumerated() {
                let i = Double(index)
                let firstWave: Double = phase * (0.38 + i * 0.031) + i * 2.39996
                let secondWave: Double = phase * 0.21 + i * 1.08
                let flicker: Double = animated && softLight ? 0.075 * sin(firstWave) + 0.03 * sin(secondWave) : 0
                let point = pt(star.0, star.1)
                let distance = Double(hypot(point.x - moon.x, point.y - moon.y))
                let clear = 1 - light.moon * (1 - skyCurve(Double(12 * scale), Double(26 * scale), distance))
                let visible = light.stars * clear * (softLight ? 0.60 + flicker - Double(index % 3) * 0.049 : 0.93)
                let r = (index % 3 == 0 ? 1.16 : 0.77) * scale
                if visible > 0.001 {
                    sky.fill(Path(ellipseIn: CGRect(x: point.x-r, y: point.y-r, width: 2*r, height: 2*r)),
                             with: .color(moonInk.opacity(visible)))
                }
            }
        }
        if light.sun > 0.001 {
            let rx = scale * CGFloat(8 + 1.65 * horizonWarmth)
            let ry = rx * CGFloat(1 - 0.15 * horizonWarmth)
            let disc = Path(ellipseIn: CGRect(x: sun.x-rx, y: sun.y-ry, width: 2*rx, height: 2*ry))
            if softLight {
                let tint = palette[5]
                let core = solarGrade(tint, toward: 0xFFF8DB, fraction: 0.29 - 0.15 * horizonWarmth)
                let rim = solarGrade(tint, toward: 0xF09B64, fraction: 0.20 + 0.27 * horizonWarmth)
                let rolloff = Gradient(stops: [
                    .init(color: core, location: 0),
                    .init(color: tint, location: 0.64),
                    .init(color: rim, location: 0.87),
                    .init(color: rim.opacity(0.18), location: 1),
                ])
                var solarLayer = sky
                solarLayer.opacity = light.sun
                solarLayer.fill(disc, with: .radialGradient(rolloff, center: sun, startRadius: 0, endRadius: rx))
            } else {
                sky.fill(disc, with: .color(palette[5].opacity(light.sun)))
            }
        }
        if light.moon > 0.001 {
            // Same authored NASA LRO / LOLA Blender plate as Android; a fixed artistic phase.
            // Invert only the panorama's horizontal overscan, keeping the disk's center and arc.
            let side = max(1, 31 * scale)
            let width = side / panoramaOverscan
            var lunarLayer = sky
            lunarLayer.opacity = light.moon
            let image = lunarLayer.resolve(Image("ProfileMoonLunar").renderingMode(.original))
            lunarLayer.draw(image, in: CGRect(x: moon.x-width/2, y: moon.y-side/2, width: width, height: side))
        }
        if softLight {
            let width = max(w * 1.055, h * 2.90), height = width * 0.25
            // Constant wind time across phases; illumination follows civil time.
            cloud.opacity = light.cloud * (1 - 0.21 * Double(motionSample.opening))
            var image = cloud.resolve(Image("ProfileCirrus").renderingMode(.template))
            image.shading = .color(palette[6])
            if theme == "classic" {
                // Opening still eases opacity; position is carried
                // visible time and a fixed altitude. Side strips tile.
                let y = h * 0.37 - height * 0.46
                let fraction = carriedPhase.truncatingRemainder(dividingBy: 420) / 420
                let origin = (w - width) * 0.5 + width * CGFloat(fraction)
                func paintCloud(_ destination: GraphicsContext) {
                    for index in -1...1 {
                        let x = origin + CGFloat(index) * width
                        if x < w && x + width > 0 {
                            destination.draw(image, in: CGRect(x: x, y: y, width: width, height: height))
                        }
                    }
                }
                let reflection = cirrusLight(light)
                let top = max(0, y), bottom = min(h, y + height)
                if bottom <= top || (reflection.warm <= 0.001 && reflection.moon <= 0.001) {
                    paintCloud(cloud)
                } else {
                    let bounds = CGRect(x: 0, y: top, width: w, height: bottom - top)
                    let opacity = cloud.opacity
                    var isolated = cloud
                    isolated.opacity = 1
                    isolated.clip(to: Path(bounds))
                    isolated.drawLayer { air in
                        air.opacity = opacity
                        paintCloud(air)
                        air.opacity = 1
                        air.blendMode = .sourceAtop
                        let warmth = solarGrade(palette[5], toward: 0xFFAC69, fraction: reflection.ember)
                        cirrusReflection(air, bounds: bounds, center: w * CGFloat(reflection.warmX),
                                          span: w * CGFloat(reflection.warmRadius), color: warmth,
                                          gain: reflection.warm)
                        cirrusReflection(air, bounds: bounds, center: w * CGFloat(light.moonX),
                                          span: w * 0.27, color: Color(red: 198.0/255, green: 217.0/255, blue: 242.0/255),
                                          gain: reflection.moon)
                    }
                }
            } else {
                let air = animated ? CGFloat(0.012 * sin(phase * 0.054) + 0.004 * sin(phase * 0.104)) : 0
                let x = (w-width)*0.5 + w * (air - 0.013 * motionSample.opening)
                let y = h * (0.37 - 0.009 * motionSample.opening) - height * 0.46
                cloud.draw(image, in: CGRect(x: x, y: y, width: width, height: height))
            }
        }
        skySwallows(birds, size: size, opacity: light.swallows, clock: phase, moving: animated,
                     scale: scale, ink: palette[4], strong: !softLight)
        if theme == "classic" && softLight {
            skyRidge(middle, size: size, mask: "ProfileRidgeFar", exposed: "ProfileRidgeFarLight",
                     base: palette[3], light: palette[2], lightGain: 0.3132)
            skyRidge(foreground, size: size, mask: "ProfileRidgeNear", exposed: "ProfileRidgeNearLight",
                     base: palette[4], light: palette[3], lightGain: 0.416)
        } else {
            var hills = Path()
            hills.move(to:pt(0,0.795)); hills.addQuadCurve(to:pt(0.283,0.697),control:pt(0.13,0.50)); hills.addQuadCurve(to:pt(0.583,0.659),control:pt(0.43,0.88)); hills.addQuadCurve(to:pt(1,0.674),control:pt(0.78,0.49)); hills.addLine(to:pt(1,1)); hills.addLine(to:pt(0,1)); hills.closeSubpath()
            middle.fill(hills, with:.color(palette[3]))
            var land = Path()
            land.move(to:pt(0,0.879)); land.addQuadCurve(to:pt(0.347,0.833),control:pt(0.18,0.67)); land.addQuadCurve(to:pt(0.678,0.795),control:pt(0.51,0.98)); land.addQuadCurve(to:pt(1,0.818),control:pt(0.84,0.65)); land.addLine(to:pt(1,1)); land.addLine(to:pt(0,1)); land.closeSubpath()
            foreground.fill(land, with:.color(palette[4]))
        }
        drawThemeDetails(foreground, size: size, scale: scale, palette: palette)
    }

    private func drawThemeDetails(_ foreground: GraphicsContext, size: CGSize, scale: CGFloat, palette: [Color]) {
        let w = size.width, h = size.height
        switch theme {
        case "ocean":
            foreground.fill(Path(CGRect(x: 0, y: h * 0.63, width: w, height: h * 0.37)), with: .color(palette[3]))
            for i in 0..<5 {
                let y: CGFloat = h * (0.68 + CGFloat(i) * 0.07)
                var wave = Path()
                wave.move(to: CGPoint(x: 0, y: y))
                for j in 0..<4 {
                    let endX: CGFloat = w * CGFloat(j + 1) / 4
                    let controlX: CGFloat = w * (CGFloat(j) + 0.5) / 4
                    wave.addQuadCurve(to: CGPoint(x: endX, y: y), control: CGPoint(x: controlX, y: y - h * 0.04))
                }
                foreground.stroke(wave, with: .color(palette[i % 2 == 0 ? 5 : 4].opacity(0.65)), lineWidth: 2 * scale)
            }
        case "city":
            foreground.fill(Path(CGRect(x: 0, y: h * 0.8, width: w, height: h * 0.2)), with: .color(palette[4]))
            let heights = [32, 55, 42, 72, 48, 64, 35, 56, 42, 68, 37, 48]
            for (i, v) in heights.enumerated() {
                let bh: CGFloat = CGFloat(v) * h / 132
                let left: CGFloat = w * (CGFloat(i) + 0.08) / 12
                let top: CGFloat = h * 0.833 - bh
                let building = CGRect(x: left, y: top, width: w * 0.069, height: bh)
                foreground.fill(Path(building), with: .color(palette[i % 2 == 0 ? 3 : 4]))
                for j in 0..<(v / 12) {
                    let rowOffset: CGFloat = h * (0.045 + CGFloat(j) * 0.09)
                    let window = CGRect(x: left + w * 0.018, y: top + rowOffset, width: w * 0.008, height: h * 0.038)
                    foreground.fill(Path(window), with: .color(palette[5].opacity(0.65)))
                }
            }
        case "forest":
            let columns: [CGFloat] = [0.067, 0.145, 0.258, 0.797, 0.90, 0.97]
            for (i, x) in columns.enumerated() {
                let top: CGFloat = 0.51 + CGFloat(i % 3) * 0.07
                var tree = Path()
                tree.move(to: CGPoint(x: x * w, y: top * h))
                let points: [(CGFloat, CGFloat)] = [(x - 0.055, 0.8), (x - 0.023, 0.8), (x - 0.07, 0.96),
                                                    (x + 0.07, 0.96), (x + 0.023, 0.8), (x + 0.055, 0.8)]
                for (px, py) in points {
                    tree.addLine(to: CGPoint(x: px * w, y: py * h))
                }
                tree.closeSubpath()
                foreground.fill(tree, with: .color(palette[4]))
            }
        default: break
        }
    }

    var body: some View {
        let dayPart = DayPhase.at(skyClock.civil)
        let clockKey = SceneClockKey(active: scenePhase == .active && sceneVisible, revision: clockRevision)
        let animated = allowsMotion && sceneMotion
        let softLight = !raisedContrast && systemContrast != .increased && !reduceTransparency
        let playback = MotionKey(active: animated,
                                 skipOpening: !allowsMotion || reduceMotion || PulseMotion.reduceMotion || intensity == .still || !softLight,
                                 gentle: intensity == .gentle)
        sceneTimeline(animated: animated, visible: clockKey.active, softLight: softLight)
        .onGeometryChange(for: Bool.self) { proxy in
            guard proxy.size.height > 1, proxy.size.width > 1 else { return false }
            guard let viewport = proxy.bounds(of: .scrollView) else { return true }
            let visible = proxy.frame(in: .scrollView).intersection(CGRect(origin: .zero, size: viewport.size))
            return !visible.isNull && visible.height > 1 && visible.width > 1
        } action: { visible in
            sceneVisible = visible
        }
        .onGeometryChange(for: CGFloat.self) { $0.size.width } action: { sceneWidth = $0 }
        .onChange(of: playback, initial: true) { _, next in
            motion.update(active: next.active, skipOpening: next.skipOpening, gentle: next.gentle, at: ContinuousClock().now)
        }
        .onDisappear {
            sceneVisible = false
            motion.update(active: false, skipOpening: false, gentle: playback.gentle, at: ContinuousClock().now)
        }
        .task(id: clockKey) {
            guard clockKey.active else { return }
            while !Task.isCancelled {
                let now = Date()
                skyClock = SkyClock(now)
                let seconds = DayPhase.nextBoundary(after: now)?.timeIntervalSince(now) ?? 60
                let minute = Calendar.autoupdatingCurrent.dateInterval(of: .minute, for: now)?.end.timeIntervalSince(now) ?? 60
                do { try await Task.sleep(nanoseconds: UInt64(max(0.001, min(seconds, minute)) * 1_000_000_000)) }
                catch { return }
            }
        }
        .onReceive(NotificationCenter.default.publisher(for: .NSSystemTimeZoneDidChange)) { _ in
            skyClock = SkyClock(); clockRevision += 1
        }
        .onReceive(NotificationCenter.default.publisher(for: UIApplication.significantTimeChangeNotification)) { _ in
            skyClock = SkyClock(); clockRevision += 1
        }
        .contentShape(Rectangle())
        .simultaneousGesture(DragGesture(minimumDistance: 12)
            .updating($drag) { value, state, _ in
                if panning && abs(value.translation.width) > abs(value.translation.height) * 1.3 {
                    state = value.translation.width
                }
            }
            .onEnded { value in
                if panning && abs(value.translation.width) > abs(value.translation.height) * 1.3 {
                    pan = min(0.04, max(-0.04, pan + value.translation.width / max(1, sceneWidth) * 0.22))
                }
            })
        .accessibilityElement(children: .ignore)
        .accessibilityLabel(panning ? "Interactive profile scene" : "Profile scene")
        .accessibilityValue(dayPart.label)
        .accessibilityActions {
            if panning {
                Button("Look left") { pan = min(0.04, pan + 0.02) }
                Button("Look right") { pan = max(-0.04, pan - 0.02) }
                Button("Center scene") { pan = 0 }
            }
        }
        .allowsHitTesting(panning)
        .onChange(of: theme) { _, _ in pan = 0 }
        .onChange(of: panning) { _, enabled in if !enabled { pan = 0 } }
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
    case "outgoing": return "\(connectionSignalName(kind)) sent"
    case "connected": return "\(connectionAcceptedName(kind)) · Connected"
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
            HStack(spacing: 6) {
                ConnectionSignalMark(signal: kind, state: state, tint: .secondary)
                    .frame(width: 16, height: 16)
                Text(anuxeveStateLabel(state, kind: kind)).font(.caption.weight(.medium)).foregroundStyle(.secondary)
            }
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
    @State private var reviewedRulePair: AnuxevePair?
    @State private var foregroundStamp = UUID()
    @State private var connectionRecoveryRevision=UUID()
    @State private var receiptCue: String?
    @State private var confirmed: Confirmation?
    private struct Confirmation {
        let revision: Int
        let message: String
    }
    private struct Intent: Equatable {
        let action: String
        let revision: Int
        var pairRevision: Int? = nil
    }
    private var accent: Color { botanicalTheme.seasonalAppearance == nil ? PulseTheme.accent : PulseTheme.emberGlowTop }
    var body: some View {
        let api=session.api,epoch=session.sessionGeneration,stamp=foregroundStamp
        VStack(alignment: .leading, spacing: 8) {
            ConnectionRecoveryPanel(api:api,peer:peer,visible:owns(api,epoch,stamp)&&pending==nil,
                revision:connectionRecoveryRevision,owns:{owns(api,epoch,stamp)},onReload:{retry+=1})
                .id("\(epoch):\(api.baseURL.absoluteString):\(peer)")
            HStack(spacing: 8) {
                ConnectionSignalMark(signal: pair?.signalKind, state: pair?.state, tint: accent,
                    receiptCue: readError == nil && receiptCue == pair?.operation?.operationId ? receiptCue : nil)
                    .frame(width: 22, height: 22)
                    .id("\(epoch):\(api.baseURL.absoluteString):\(peer)")
                Text(pair.map { $0.state == "none" ? "Connect" : anuxeveStateLabel($0.state, kind: $0.signalKind) } ?? "Connect")
                    .font(.headline)
                    .foregroundStyle(PulseTheme.titleOnPanel)
                    .accessibilityAddTraits(.isHeader)
            }
            Text(detail).font(.subheadline).foregroundStyle(PulseTheme.textSecondary)
            if let confirmed, confirmed.revision == pair?.revision, readError == nil {
                Label(confirmed.message, systemImage: "checkmark.circle")
                    .font(.subheadline).foregroundStyle(accent)
            }
            if let pair {
                let choices = anuxeveActions(pair.state, kind: pair.signalKind, supportsFlare: pair.supportsFlare == true)
                let ordered = choices.filter { $0.0 == pair.preferredSignal } + choices.filter { $0.0 != pair.preferredSignal }
                ForEach(ordered.map { $0.0 }, id: \.self) { action in
                    let label = pending?.action == action ? "Saving…" : choices.first { $0.0 == action }?.1 ?? action
                    if action == "spark" || action == "flare" || action == "accept" {
                        Button { submit(action, pair.revision) } label: {
                            HStack(spacing: 7) {
                                ConnectionSignalMark(signal: action == "accept" ? pair.signalKind : action, state: nil, tint: .white)
                                    .frame(width: 17, height: 17)
                                Text(label).fontWeight(.semibold)
                            }
                        }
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
            if let reviewed = pair, let rule = reviewed.autoAcceptRule, reviewed.state == "none" || rule.signal != "off" {
                Button(rule.signal == "off" ? "Auto-accept from this person" : "Auto-accept: \(connectionSignalName(rule.signal))") {
                    guard scenePhase == .active else { return }
                    reviewedRulePair = reviewed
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
            if let reviewed = reviewedRulePair, let rule = reviewed.autoAcceptRule {
                if reviewed.state == "none" {
                    ForEach(["spark", "flare"].filter { $0 != rule.signal }, id: \.self) { signal in
                        Button("Accept next \(connectionSignalName(signal))") { setRule(signal, reviewed) }
                    }
                }
                if rule.signal != "off" {
                    Button("Turn off auto-accept") { setRule("off", reviewed) }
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
        .onChange(of: scenePhase) { _, phase in
            if phase != .active { clearReviewedConnection() }
        }
        .onChange(of: session.sessionGeneration) { _, _ in clearReviewedConnection() }
        .onDisappear { clearReviewedConnection() }
        .task(id: "\(session.sessionGeneration):\(peer):\(scenePhase):\(pending != nil):\(retry):\(foregroundStamp)") {
            let generation = session.sessionGeneration, client = session.api, stamp = foregroundStamp
            guard scenePhase == .active, pending == nil, owns(client, generation, stamp) else { return }
            while owns(client, generation, stamp) {
                let tick = session.realtimeRefreshTick
                await refresh(client, generation, stamp)
                do { try await session.waitForConnectionRefresh(since: tick) } catch { return }
            }
        }
        .task(id: pending) {
            guard let intent = pending else { return }
            let generation = session.sessionGeneration, client = session.api, stamp = foregroundStamp
            guard owns(client, generation, stamp) else { return }
            defer{if owns(client,generation,stamp){pending=nil;connectionRecoveryRevision=UUID()}}
            do {
                if intent.action.hasPrefix("auto:") {
                    let signal = String(intent.action.dropFirst(5))
                    guard pair?.revision == intent.pairRevision, pair?.autoAcceptRule?.revision == intent.revision,
                          signal == "off" || pair?.state == "none" else { return }
                    let rule=try await client.setAnuxeveAutoAcceptRule(peer:peer,signal:signal,revision:intent.revision,
                        modern:pair?.autoAcceptRule?.operationVersion==1){owns(client,generation,stamp)}
                    guard owns(client, generation, stamp) else { return }
                    pair?.autoAcceptRule = rule
                    return
                }
                guard let shown=pair,shown.revision==intent.revision else{return}
                let receipt=try await client.anuxeveReviewedChange(peer,action:intent.action,revision:intent.revision,
                    modern:shown.connectionOperationVersion==1) { owns(client,generation,stamp) }
                guard owns(client, generation, stamp) else { return }
                session.retireProfileAudience()
                pair = receipt
                if shown.connectionOperationVersion == 1, ["outgoing", "connected"].contains(receipt.state) {
                    receiptCue = receipt.operation?.operationId
                }
                let signal = connectionSignalName(shown.signalKind)
                switch intent.action {
                case "cancel": confirmed = Confirmation(revision: receipt.revision, message: "\(signal) withdrawn.")
                case "decline": confirmed = Confirmation(revision: receipt.revision, message: "\(signal) declined.")
                case "remove": confirmed = Confirmation(revision: receipt.revision, message: "Connection removed.")
                default: break
                }
            } catch {
                guard owns(client, generation, stamp) else { return }
                let observed = try? await client.anuxevePair(peer)
                guard owns(client, generation, stamp) else { return }
                if intent.action.hasPrefix("auto:") {
                    if let observed { pair = observed }
                    actionError="Auto-accept wasn’t confirmed. Review the current rule before retrying."
                    return
                }
                if let observed{pair=observed}else{readError="Checking connection…"}
                actionError=connectionActionMessage(error) ?? "The change wasn’t confirmed. Review the current connection before trying again."
            }
        }
    }
    private func clearReviewedConnection() {
        foregroundStamp = UUID()
        showAutoAccept = false; reviewedRulePair = nil; pending = nil; removeRevision = nil
        pair = nil; readError = nil; actionError = nil; receiptCue = nil; confirmed = nil
    }
    private func setRule(_ signal: String, _ reviewed: AnuxevePair) {
        guard scenePhase == .active, pending == nil, readError == nil else { return }
        guard let rule = reviewed.autoAcceptRule, pair?.revision == reviewed.revision,
              pair?.autoAcceptRule?.revision == rule.revision, pair?.autoAcceptRule?.signal == rule.signal,
              signal == "off" || pair?.state == "none" else {
            actionError = "Connection changed. Reopen auto-accept to review the current rule."
            return
        }
        reviewedRulePair = nil
        actionError = nil
        pending = Intent(action: "auto:" + signal, revision: rule.revision, pairRevision: reviewed.revision)
    }
    private var detail: String {
        switch pair?.state {
        case "none": return "Send a connection request. They decide whether to accept."
        case "incoming": return "This person sent you a \(connectionSignalName(pair?.signalKind))."
        case "outgoing": return "\(connectionPendingName(pair?.signalKind)) · Waiting for a response."
        case "connected": return "You’re connected."
        default: return readError == nil ? "Checking connection…" : "No connection actions are available."
        }
    }
    private func owns(_ client: PulseAPIClient, _ generation: UUID, _ stamp: UUID) -> Bool {
        !Task.isCancelled && scenePhase == .active && foregroundStamp == stamp &&
            session.sessionGeneration == generation && session.viewer?.id == client.userId && session.api.baseURL == client.baseURL && client.authToken?.isEmpty == false && session.api.authToken == client.authToken
    }
    private func submit(_ action: String, _ revision: Int) {
        guard scenePhase == .active, pending == nil, readError == nil, pair?.revision == revision else { return }
        actionError = nil
        receiptCue = nil; confirmed = nil
        pending = Intent(action: action, revision: revision)
    }
    private func refresh(_ client: PulseAPIClient, _ generation: UUID, _ stamp: UUID) async {
        do {
            let value = try await client.anuxevePair(peer)
            guard owns(client, generation, stamp), pending == nil else { return }
            if confirmed?.revision != value?.revision { confirmed = nil }
            if receiptCue != value?.operation?.operationId { receiptCue = nil }
            pair = value
            readError = value == nil ? "This connection is unavailable." : nil
        } catch {
            guard owns(client, generation, stamp), pending == nil else { return }
            receiptCue = nil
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
    @State private var socialRead = UUID()
    @State private var after=""
    @State private var error:String?
    private struct Intent: Equatable {let peer:String;let action:String;let revision:Int;let modern:Bool}
    @State private var intent:Intent?
    @Environment(\.scenePhase) private var lifecycle
    @State private var connectionRecoveryRevision=UUID()
    @State private var connectionRefresh=UUID()
    var body: some View {
        let api=session.api,epoch=session.sessionGeneration
        VStack(alignment:.leading,spacing:10) {
            ConnectionRecoveryPanel(api:api,peer:nil,visible:lifecycle == .active&&session.viewer?.id==api.userId&&intent==nil,
                revision:connectionRecoveryRevision,owns:{
                    lifecycle == .active && session.sessionGeneration==epoch && session.viewer?.id==api.userId &&
                        session.api.baseURL==api.baseURL && session.api.authToken==api.authToken
                },onReload:{connectionRefresh=UUID()})
                .id("\(epoch):\(api.baseURL.absoluteString)")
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
                            intent=Intent(peer:entry.peerId,action:$0,revision:entry.revision,modern:page.connectionOperationVersion==1)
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
        .task(id:"\(after):\(connectionRefresh):\(session.sessionGeneration)") {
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
                _=try await client.anuxeveReviewedChange(intent.peer,action:intent.action,revision:intent.revision,modern:intent.modern) {
                    !Task.isCancelled && lifecycle == .active && session.sessionGeneration==generation && session.viewer?.id==client.userId &&
                       session.api.baseURL==client.baseURL && session.api.authToken==client.authToken
                }
                guard !Task.isCancelled,session.sessionGeneration == generation else {return}
                session.retireProfileAudience()
                await refresh(client,generation,cursor:after)
            } catch {
                guard !Task.isCancelled,session.sessionGeneration == generation else {return}
                await refresh(client,generation,cursor:after)
                guard !Task.isCancelled,session.sessionGeneration == generation else {return}
                self.error="Connection changed or unavailable. Refresh before retrying."
            }
            if !Task.isCancelled && session.sessionGeneration == generation {self.intent=nil;connectionRecoveryRevision=UUID()}
        }
    }
    @MainActor private func refresh(_ client:PulseAPIClient,_ generation:UUID,cursor:String) async {
        guard lifecycle == .active, session.api.userId == client.userId, session.viewer?.id == client.userId else { return }
        let receipt = UUID(); socialRead = receipt
        func current() -> Bool {
            !Task.isCancelled && lifecycle == .active && socialRead == receipt && after == cursor &&
                session.sessionGeneration == generation && session.viewer?.id == client.userId &&
                session.api.baseURL == client.baseURL && session.api.authToken == client.authToken
        }
        // Same two reads as before. Neither a failed nor a slow legacy tree can discard a valid connection page.
        async let growth = client.anuxeveTree()
        do {
            let loaded = try await client.anuxeveConnections(after: cursor)
            guard current() else { return }
            page = loaded; error = nil
        } catch {
            guard current() else { return }
            page = nil; self.error = "Social preview unavailable."
        }
        do {
            let value = try await growth
            guard current() else { return }
            tree = value
        } catch {
            guard current() else { return }
            tree = nil; self.error = "Social preview unavailable."
        }
    }
}


@MainActor
struct AnuxeveExpressionPanel:View{
    @ObservedObject var session:PulseSession
    let subject:String
    var onStyle: ((AnuxeveProfileExpression?) -> Void)? = nil
    @Environment(\.scenePhase) private var scenePhase
    @State private var receipt:AnuxeveExpressionReceipt?
    @State private var receiptClient: PulseAPIClient?
    @State private var receiptEpoch: UUID?
    @State private var draft:AnuxeveProfileExpression?
    @State private var error:String?
    @State private var actionError:String?
    @State private var retry=0
    @State private var intent:AnuxeveProfileExpression?
    @State private var foregroundEpoch=0
    @State private var visitorReceipt=UUID()
    @Environment(\.pulseBotanicalTheme) private var botanicalTheme
    private var own:Bool{session.viewer?.id==subject}
    private var currentReceipt: AnuxeveExpressionReceipt? {
        guard let api = receiptClient, let epoch = receiptEpoch, current(epoch, api), scenePhase == .active,
              receipt?.subjectId == subject else { return nil }
        return receipt
    }

    private func retireReceipt() {
        receipt = nil; receiptClient = nil; receiptEpoch = nil
        onStyle?(nil)
    }
    var body:some View{
        VStack(alignment:.leading,spacing:12){
            if let loaded=currentReceipt{
                let style=draft.map{loaded.allowedDraft($0)} ?? loaded.style
                let stale=draft.map{$0.revision != loaded.style.revision} ?? false
                let accessChanged=draft.map{$0.aura != style.aura || $0.bioStyle != style.bioStyle ||
                    $0.layout != style.layout || $0.nameMotion != style.nameMotion || $0.bioFont != style.bioFont ||
                    $0.bioGradient != style.bioGradient || $0.bioAnimated != style.bioAnimated || $0.statusMotion != style.statusMotion} ?? false
                HStack{
                    Text("Profile expression").font(.headline)
                    Spacer()
                    if own{Button(draft==nil ? "Customize":"Cancel"){draft=draft==nil ? loaded.style:nil;actionError=nil}.disabled(intent != nil)}
                }
                AnuxeveExpressionArt(style:style,bio:loaded.bio)
                if own && draft != nil{
                    choice("Mood",values:loaded.options?.moods ?? ["none","calm","joyful","reflective","focused","dreamy"],value:style.mood){v in var next=style;next.mood=v;draft=next}
                    choice("Aura",values:loaded.options?.auras ?? ["none","amber","jade","moon","rose"],value:style.aura){v in var next=style;next.aura=v;draft=next}
                    if let font=style.bioFont, let fonts=loaded.options?.confirmedBioFonts, !fonts.isEmpty {
                        choice("Bio font",values:fonts,value:font){v in var next=style;next.bioFont=v;draft=next}
                    }
                    let bios=loaded.options?.bios ?? ["plain","serif","mono"]
                    let treatmentReady=loaded.options?.bioTreatment==true && style.bioGradient != nil && style.bioAnimated != nil
                    if style.bioFont==nil || style.bioFont=="legacy" {
                        let legacyBios=treatmentReady ? bios.filter{$0 != "gradient"} : bios
                        let legacyStyle=treatmentReady && style.bioStyle=="gradient" ? "plain" : style.bioStyle
                        choice("Bio typography",values:legacyBios,value:legacyStyle){v in
                            guard v != legacyStyle else{return}
                            var next=style;next.bioStyle=v;draft=next
                        }
                    } else if !treatmentReady && bios.contains("gradient") {
                        let activeEffect = style.bioStyle=="gradient" ? "gradient" : "solid"
                        choice("Bio effect",values:["solid","gradient"],value:activeEffect){v in
                            guard v != activeEffect else{return}
                            var next=style;next.bioStyle=v=="gradient" ? "gradient" : "plain";draft=next
                        }
                    }
                    if treatmentReady {
                        Toggle("Gradient bio text",isOn:Binding(get:{style.bioGradient==true},set:{enabled in
                            var next=style;next.bioGradient=enabled;draft=next
                        })).disabled(intent != nil)
                        if loaded.options?.bioAnimation==true {
                            Toggle("Animate bio text",isOn:Binding(get:{style.bioAnimated==true},set:{enabled in
                                var next=style;next.bioAnimated=enabled;draft=next
                            })).disabled(intent != nil)
                        }
                    }
                    if let layouts=loaded.options?.layouts, !layouts.isEmpty {
                        choice("Layout",values:layouts,value:style.layout ?? "classic"){v in
                            var next=style;next.layout=v;draft=next
                        }
                    }
                    if let motions=loaded.options?.confirmedStatusMotions, !motions.isEmpty {
                        choice("Status animation",values:motions,value:style.statusMotion ?? "still"){value in
                            var next=style;next.statusMotion=value;draft=next
                        }
                        Text("Plays once on your profile when you have a custom status. Sharing follows profile expression visibility.")
                            .font(.caption).foregroundStyle(.secondary)
                    }
                    if loaded.options?.nameMotion==true{
                        Toggle("Animate profile handle",isOn:Binding(get:{style.nameMotion==true},set:{enabled in
                            var next=style;next.nameMotion=enabled;draft=next
                        })).disabled(intent != nil)
                    }
                    if loaded.options?.avatarExpression == true {
                        Toggle("Show the mood you choose on your avatar", isOn: Binding(
                            get: { style.avatarExpression == true }, set: { enabled in
                                var next = style
                                next.avatarExpression = enabled
                                draft = next
                            }
                        )).disabled(intent != nil)
                        Text("Uses only your chosen mood and profile expression visibility. No face analysis or microphone input.")
                            .font(.caption).foregroundStyle(.secondary)
                    }
                    choice("Visibility",values:["private","connections"],value:style.visibility){v in var next=style;next.visibility=v;draft=next}
                    Text("Private by default. Connections can see your expression only if you choose Connections. Your existing bio has its own visibility rules.").font(.caption).foregroundStyle(.secondary)
                    if stale{
                        Text("Expression changed elsewhere. Cancel and reopen this editor before saving.").font(.caption)
                    }else if accessChanged{
                        Text("Access changed. Only options still available will be saved.").font(.caption)
                    }
                    Button(intent==nil ? "Save expression":"Saving…"){
                        if !stale{
                            var next=style
                            if next.statusMotion==loaded.style.statusMotion{next.statusMotion=nil}
                            if next.bioFont==loaded.style.bioFont{next.bioFont=nil}
                            let legacyGradientChanges=(next.bioStyle=="gradient") != (loaded.style.bioStyle=="gradient")
                            if next.bioGradient==loaded.style.bioGradient && !legacyGradientChanges{next.bioGradient=nil}
                            if next.bioAnimated==loaded.style.bioAnimated && (!legacyGradientChanges || loaded.options?.bioAnimation != true){
                                next.bioAnimated=nil
                            }
                            intent=next
                        }
                    }
                        .buttonStyle(.borderedProminent).disabled(intent != nil || stale)
                }
                if let actionError{Text(actionError).font(.caption).foregroundStyle(.red)}
            }else if own,let error{
                Text(error).font(.caption).foregroundStyle(.secondary)
                Button("Retry"){retry+=1}
            }
        }
        .modifier(PulseBotanicalPanelChrome(showsContent: currentReceipt != nil || (own && error != nil)))
        .tint(botanicalTheme.seasonalAppearance == nil ? PulseTheme.accent : PulseTheme.emberGlowTop)
        .onChange(of: currentReceipt?.style, initial: true) { _, style in onStyle?(style) }
        .onChange(of: session.sessionGeneration) { _, _ in
            foregroundEpoch += 1; retireReceipt(); draft = nil; intent = nil; error = nil;actionError=nil
        }
        .onChange(of: session.api.baseURL) { _, _ in
            foregroundEpoch += 1; retireReceipt(); draft = nil; intent = nil; error = nil;actionError=nil
        }
        .onChange(of: subject) { _, _ in
            foregroundEpoch += 1; retireReceipt(); draft = nil; intent = nil; error = nil;actionError=nil
        }
        .onChange(of: scenePhase) { _, phase in
            if phase != .active {
                foregroundEpoch+=1; retireReceipt(); error=nil;actionError=nil
            }
        }
        .onDisappear { onStyle?(nil) }
        .task(id:visitorReceipt){
            guard !own, receipt != nil else{return}
            let version=visitorReceipt
            do{try await Task.sleep(for:.seconds(25))}catch{return}
            if !Task.isCancelled && visitorReceipt==version{retireReceipt()}
        }
        .task(id:"\(session.sessionGeneration):\(session.api.baseURL.absoluteString):\(subject):\(retry):\(intent != nil):\(scenePhase)"){
            let epoch=session.sessionGeneration,api=session.api,phase=foregroundEpoch
            guard intent==nil, scenePhase == .active else{return}
            while current(epoch,api) && foregroundEpoch==phase && scenePhase == .active{
                let tick=session.realtimeRefreshTick
                do{
                    let r=try await api.anuxeveExpression(subject:subject)
                    guard current(epoch,api),foregroundEpoch==phase,scenePhase == .active,intent==nil else{return}
                    receiptClient=api;receiptEpoch=epoch;receipt=r;error=nil
                    if !own && r != nil{visitorReceipt=UUID()}
                }catch{
                    guard current(epoch,api),foregroundEpoch==phase,scenePhase == .active,intent==nil else{return}
                    retireReceipt();self.error="Profile expression unavailable."
                }
                do{try await session.waitForConnectionRefresh(since:tick)}catch{return}
            }
        }
        .task(id:intent){await save()}
    }
    private func current(_ epoch:UUID,_ api:PulseAPIClient)->Bool{
        !Task.isCancelled && session.sessionGeneration==epoch && session.viewer?.id==api.userId &&
            session.api.baseURL == api.baseURL && session.api.authToken == api.authToken && api.authToken?.isEmpty == false
    }
    private func save() async{
        guard let requested=intent, own else { return }
        guard let api = receiptClient, let epoch = receiptEpoch, current(epoch, api),
              let reviewed=currentReceipt, reviewed.style.revision==requested.revision,scenePhase == .active
        else { intent=nil; draft=nil; return }
        let phase=foregroundEpoch
        actionError=nil
        defer{if current(epoch,api){intent=nil}}
        guard scenePhase == .active else{return}
        do{
            let r=try await api.anuxeveExpressionSave(requested,reviewedOperation:reviewed.saveOperationVersion==1){
                current(epoch,api)&&foregroundEpoch==phase&&scenePhase == .active&&intent==requested
            }
            guard current(epoch,api),foregroundEpoch==phase,scenePhase == .active else{return}
            receipt=r;draft=nil;error=nil
        }catch{
            if current(epoch,api),foregroundEpoch==phase,scenePhase == .active{
                retireReceipt()
                actionError="Save not confirmed. Review the latest expression before saving again."
            }
        }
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
            ZStack {
                Canvas { context, size in
                    let radius = min(size.height * 0.42, size.width * 0.39)
                    let c = CGPoint(x: size.width / 2, y: size.height / 2)
                    for scale in [CGFloat(1), 0.84] {
                        let rx = radius * 1.64 * scale, ry = radius * 0.66 * scale
                        context.stroke(Path(ellipseIn: CGRect(x: c.x - rx, y: c.y - ry, width: 2 * rx, height: 2 * ry)),
                                       with: .color(tint.opacity(scale == 1 ? 0.19 : 0.34)), lineWidth: 1)
                    }
                }.accessibilityHidden(true)
                ProfileAvatarAura(style: style, preview: true).frame(width: 66, height: 66)
            }.frame(height: 96)
            if style.mood != "none"{Text(style.mood.capitalized).font(.subheadline.weight(.semibold)).foregroundStyle(tint)}
            if !bio.trimmingCharacters(in:.whitespacesAndNewlines).isEmpty{
                ProfileBioText(text: bio, style: style.bioStyle, accent: tint, foreground: .primary, size: .subheadline, typeface: style.bioFont, useGradient: style.bioGradient, animate: style.bioAnimated)
                    .multilineTextAlignment(.center)
            }
        }.frame(maxWidth:.infinity).padding(12)
        .background(RadialGradient(colors:[tint.opacity(0.15),.clear],center:.center,startRadius:0,endRadius:140),in:RoundedRectangle(cornerRadius:14))
    }
}


@MainActor
struct AnuxeveMembershipPanel:View{
 private struct ReadKey: Equatable {
  let scope: PulseProfileSignedScope?
  let retry: Int
  let phase: ScenePhase
 }
 private var scope: PulseProfileSignedScope? {
  guard session.viewer?.id==subject else{return nil}
  return PulseProfileSignedScope(session.sessionGeneration,session.api,viewer:session.viewer?.id,subject:subject)
 }
 @State private var reviewedScope:PulseProfileSignedScope?
 @ObservedObject var session:PulseSession
 let subject:String
 @Environment(\.scenePhase) private var phase
 @State private var info:AnuxeveMembership?
 @State private var quota:AnuxeveUploadQuota?
 @State private var error=false
 @State private var retry=0
 var body:some View{
  VStack(alignment:.leading,spacing:10){
   if phase == .active,let reviewedScope,reviewedScope==scope,let value=info,value.viewerId==session.viewer?.id,value.viewerId==subject{
    let own=value.viewerId==subject
    if own{Text("Membership · "+value.tier.capitalized).font(.headline)}
    if value.badge != "none"{
     Label(value.badge=="premium" ? "Premium Verified" : value.badge=="community" ? "Community Verified":"Standard Verified",
       systemImage:value.badge=="premium" ? "diamond.fill":value.badge=="community" ? "star.fill":"checkmark.seal.fill")
       .foregroundStyle(value.badge=="premium" ? Color.purple:value.badge=="community" ? Color.yellow:Color.blue)
    }
    if own{
     if let benefits=value.ownBenefits{
      if let since=benefits.paidSince.flatMap(PulseFormat.date){
       Text("Premium since " + since.formatted(date:.abbreviated,time:.omitted)).font(.footnote)
      }
      Text("Edit or delete eligible messages within " + (benefits.editDeleteSeconds==86400 ? "24 hours." : "15 minutes."))
       .font(.caption).foregroundStyle(.secondary)
      Text("Pin up to \(benefits.pinnedChats) chats and \(benefits.pinnedMessages) messages per chat.")
       .font(.caption).foregroundStyle(.secondary)
      if let allowance=benefits.premiumCommunityAllowance{
       Text("Premium communities: \(allowance.owned) of \(allowance.limit) active.").font(.footnote)
       Text(value.tier=="basic" ? "An active premium membership is required to create another." :
        (allowance.canCreate ? "\(allowance.limit - allowance.owned) creation slots left." : "All creation slots are in use."))
        .font(.caption).foregroundStyle(.secondary)
      }
      if let points=benefits.communityParticipation{
       Text("Community points: \(points.total) · \(points.today) earned today").font(.footnote)
       Text("\(points.multiplier)× participation credit. Once daily per community; not wallet coins.")
        .font(.caption).foregroundStyle(.secondary)
      }
     }
     Text("Daily upload allowance").font(.subheadline.weight(.semibold))
     if let q=quota{
      Text(String(format:"%.1f MB uploaded today",Double(q.usedBytes)/1000000)+(q.limitBytes==nil ? " · Basic cap does not apply":" of 100 MB")).font(.caption)
      if let limit=q.limitBytes{ProgressView(value:min(1,Double(q.usedBytes)/Double(limit)))}
      Text("Resets at midnight UTC. Per-file size limits still apply.").font(.caption).foregroundStyle(.secondary)
     }else{Button("Upload allowance unavailable · Refresh"){retry+=1}}
     if ["elite","legacy"].contains(value.tier){AnuxeveAnalyticsPanel(session:session,scope:reviewedScope,tier:value.tier).id(value.tier)}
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
   }else if phase == .active && session.viewer?.id==subject{
    if error{Button("Membership unavailable · Retry"){retry+=1}}
    else{ProgressView("Loading membership…")}
   }
  }
  .frame(maxWidth:.infinity,alignment:.leading)
  .modifier(PulseBotanicalPanelChrome(showsContent:phase == .active && session.viewer?.id==subject))
  .task(id:ReadKey(scope:scope,retry:retry,phase:phase)){
   guard !Task.isCancelled else{return}
   reviewedScope=nil;info=nil;quota=nil;error=false
   guard let activeScope=scope,phase == .active else{return}
   let api=session.api
   while owns(activeScope){
    do{
     let value=try await api.anuxeveMembership(subject:subject)
     guard owns(activeScope) else{return}
     let allowance:AnuxeveUploadQuota?
     if value != nil{allowance=try? await api.anuxeveUploadQuota()}else{allowance=nil}
     guard owns(activeScope) else{return}
     reviewedScope=activeScope;info=value
     if let allowance,allowance.ownerId==subject,allowance.tier==value?.tier,
        let resets=PulseFormat.date(allowance.resetsAt),resets>Date(){
      quota=allowance
     }else{quota=nil}
     error=value==nil
    }catch{
     guard owns(activeScope) else{return}
     info=nil;quota=nil;self.error=true
    }
    do{try await Task.sleep(nanoseconds:15_000_000_000)}catch{return}
   }
  }
 }
 private func owns(_ activeScope:PulseProfileSignedScope)->Bool{
  !Task.isCancelled && phase == .active && scope==activeScope
 }
 private func status(_ title:String,_ active:Bool)->some View{
  HStack{Text(title);Spacer();Text(active ? "Confirmed":"Not verified").foregroundStyle(.secondary)}.font(.caption)
 }
}


enum AnuxeveAmbient{
 nonisolated static func localTrack(_ selected:String, adaptive:Bool)->String{
  guard adaptive else{return selected}
  switch Calendar.current.component(.hour,from:Date()){
  case 5...9:return "dawn"
  case 10...16:return "tide"
  case 17...20:return selected
  default:return "starlight"
  }
 }
 nonisolated static func wav(_ track:String, atmosphere:String="natural", duration:Int=15)throws ->Data{
  // This comes only from the owner's authorized scene choice, not an inferred mood.
  let colour:(Double,Double,Double)
  switch atmosphere{
  case "mist": colour=(0.72,0.02,0.11)
  case "honey": colour=(1.12,0.17,0.19)
  case "moonlit": colour=(0.82,0.07,0.12)
  default: colour=(1.0,0.0,0.16)
  }
  let (pace,overtones,depth)=colour
  let notes:[Double]
  switch track{
  case "dawn":notes=[130.8128,164.8138,195.9977,261.6256]
  case "tide":notes=[110,146.8324,164.8138,220]
  case "rainlight":notes=[174.6141,261.6256,293.6648,349.2282]
  case "emberwood":notes=[98,146.8324,196,246.9417]
  default:notes=[146.8324,185,220,293.6648]
  }
  let storyPace = track=="rainlight" ? 1.30 : 0.65
  let originalStoryTrack = track=="rainlight" || track=="emberwood"
  let rate=24000,count=rate*duration
  var bytes=Data()
  func ascii(_ s:String){bytes.append(contentsOf:s.utf8)}
  func u16(_ value:UInt16){var v=value.littleEndian;withUnsafeBytes(of:&v){bytes.append(contentsOf:$0)}}
  func u32(_ value:UInt32){var v=value.littleEndian;withUnsafeBytes(of:&v){bytes.append(contentsOf:$0)}}
  ascii("RIFF");u32(UInt32(36+count*2));ascii("WAVEfmt ");u32(16);u16(1);u16(1);u32(UInt32(rate));u32(UInt32(rate*2));u16(2);u16(16);ascii("data");u32(UInt32(count*2))
  for i in 0..<count{
   if i % 2_048 == 0 { try Task.checkCancellation() }
   let t=Double(i)/Double(rate),envelope=min(1,t/1.2)*min(1,(Double(duration)-t)/1.8)
   var signal=0.0
   for (n,f) in notes.enumerated(){
    let phase=2*Double.pi*f*t+depth*sin(2*Double.pi*(0.12+Double(n)*0.04)*t*pace)
    let voice=(sin(phase)+overtones*sin(2*phase))/(1+overtones)
    if originalStoryTrack{
     let base=2*Double.pi*f*t
     let tone=track=="emberwood" ? (sin(base)+0.10*sin(2*base))/1.10 : sin(base)
     signal+=tone*(0.5+0.5*sin(2*Double.pi*(0.18+Double(n)*0.07)*t*storyPace))
    }else{
     signal+=voice*(0.65+0.35*sin(2*Double.pi*(0.10+Double(n)*0.035)*t*pace+Double(n)))
    }
   }
   let gain=originalStoryTrack ? min(1,t/0.6,(Double(duration)-t)/0.8)*0.16 : envelope*0.22
   let value=Int16(clamping:Int((signal/Double(notes.count)*gain*32767).rounded()))
   u16(UInt16(bitPattern:value))
  }
  return bytes
 }
}
@MainActor
struct AnuxeveWorldPanel:View{
 private struct SaveIntent: Equatable {
  let id = UUID()
  let scope: PulseProfileSignedScope
  let settings: AnuxeveWorldSettings
 }
 private struct ReadKey: Equatable {
  let scope: PulseProfileSignedScope?
  let retry: Int
  let saving: Bool
  let phase: ScenePhase
 }
 @ObservedObject var session:PulseSession
 let subject:String
 var onScene:((String)->Void)?=nil
 var onAtmosphere:((String)->Void)?=nil
 var headerAudio:ProfileHeaderAudio?=nil
 @Environment(\.scenePhase) private var scenePhase
 @State private var receipt:AnuxeveWorldReceipt?
 @State private var draft:AnuxeveWorldSettings?
 @State private var intent:SaveIntent?
 @State private var reviewedScope:PulseProfileSignedScope?
 @State private var playing:String?
 @State private var audition:AnuxeveWorldSettings?
 @State private var player:AVAudioPlayer?
 @State private var audioLease:PulseProfilePlaybackLease?
 @State private var playbackProgress:Double?
 @State private var audibleTrack:String?
 @State private var storedAutoplay=false
 @State private var loadedAutoplayKey:String?
 @State private var autoStarted=false
 @State private var softPlayback=false
 @State private var loopSelected=false
 private static let manualAmbientRepeats=7
 @State private var error:String?
 @State private var playbackError:String?
 @State private var saveNotice:String?
 @State private var retry=0
 @State private var visitorWorldReview = UUID()
 @State private var playbackRequest = UUID()
 private var own:Bool{session.viewer?.id==subject}
 private var presentationScope:PulseProfileSignedScope?{
  PulseProfileSignedScope(session.sessionGeneration,session.api,viewer:session.viewer?.id,subject:subject)
 }
 private var hasCurrentReview:Bool{
  reviewedScope != nil && reviewedScope == presentationScope && scenePhase == .active
 }
 private var autoplayKey:String? {
  guard let scope=presentationScope else{return nil}
  let key="\(scope.owner.utf8.count):\(scope.owner)\(scope.gateway.absoluteString)"
  let digest=SHA256.hash(data:Data(key.utf8)).map{String(format:"%02x",$0)}.joined()
  return "anuxeve.profile-audio.autoplay.v2."+digest
 }
 private var autoplay:Bool {
  autoplayKey != nil && loadedAutoplayKey==autoplayKey && storedAutoplay
 }
 private var showsContent: Bool {
  guard hasCurrentReview, let receipt else { return own && error != nil }
  return own || error != nil || receipt.growth != nil || receipt.music != "none" || (receipt.scene ?? "classic") != "classic"
 }
 var body:some View{
  VStack(alignment:.leading,spacing:10){
   if hasCurrentReview, let r=receipt{
    if let scene=r.scene, scene != "classic" || (!own && r.growth != nil) {
     AnuxeveProfileScene(theme:scene, allowsMotion:onScene == nil, atmosphere:r.sceneAtmosphere ?? "natural").frame(height:116).clipShape(RoundedRectangle(cornerRadius:14))
    }
    if let growth=r.growth {
     Text("Living tree").font(.headline)
     AnuxeveTreeCanvas(treeStyle:growth.treeStyle,stage:growth.stage,blossoms:growth.blossoms,birds:growth.birds,foliage:growth.foliage)
     Text("The tree reflects stories shared with you.").font(.caption).foregroundStyle(.secondary)
    }
    if own || r.music != "none" { Text("Profile music").font(.headline) }
    if r.music != "none"{
     let preparing=audition==nil && playing==r.music && audibleTrack==nil
     let playingTrack=audition==nil && playing==r.music && !preparing
     ViewThatFits(in:.horizontal){
      HStack{
       Text(r.music.capitalized+" · 15 sec");Spacer()
       ambientPlaybackButton(r.music,preparing:preparing,playingTrack:playingTrack)
      }.fixedSize(horizontal:true,vertical:false)
      VStack(alignment:.leading,spacing:6){
       Text(r.music.capitalized+" · 15 sec")
       ambientPlaybackButton(r.music,preparing:preparing,playingTrack:playingTrack)
      }
     }.frame(maxWidth:.infinity,alignment:.leading)
     Toggle(isOn: Binding(get: { loopSelected }, set: { value in
      guard hasCurrentReview, playing == nil, intent == nil else { return }
      loopSelected=value;autoStarted=true
     })) {
      Text(loopSelected ? "Loop · up to 2 minutes" : "Play once · 15 seconds")
       .font(.caption).foregroundStyle(.secondary)
     }
     .accessibilityLabel("Loop profile music when I press Play")
     .disabled(playing != nil || intent != nil)
     if preparing && !softPlayback {
      Text("Preparing profile music…").font(.caption).foregroundStyle(.secondary)
     }
     if r.adaptiveMusic == true{
      Text("Track changes with the time on this device.").font(.caption).foregroundStyle(.secondary)
     }
     if let atmosphere=r.sceneAtmosphere,atmosphere != "natural"{
      Text("Sound shaped by "+atmosphere.capitalized+" atmosphere.").font(.caption).foregroundStyle(.secondary)
     }
     if headerAudio == nil, let progress=playbackProgress, let audibleTrack {
      ProgressView("Now playing · "+audibleTrack.capitalized,value:progress).font(.caption)
     }
     if let playbackError { Text(playbackError).font(.caption).foregroundStyle(.red) }
     if !own {
      Toggle("Start profile music automatically on this server",isOn:Binding(get:{autoplay},set:{enabled in
       guard hasCurrentReview,let key=autoplayKey,loadedAutoplayKey==key else{return}
       storedAutoplay=enabled
       UserDefaults.standard.set(enabled,forKey:key)
       if !enabled && softPlayback{stopAmbient()}
      })).font(.caption).disabled(autoplayKey==nil||loadedAutoplayKey != autoplayKey)
     }
    }else if own{Text("No music selected.").font(.caption).foregroundStyle(.secondary)}
    if let settings=r.settings,own{
     Button(draft==nil ? "Customize music and tree":"Cancel"){draft=draft==nil ? settings:nil;error=nil;saveNotice=nil}.disabled(intent != nil)
     if let d=draft{
      Picker("Original ambient track",selection:Binding(get:{d.music},set:{var next=d;next.music=$0;draft=next})){
       ForEach(["none","dawn","tide","starlight"],id:\.self){Text($0.capitalized).tag($0)}
      }
      if d.music != "none" {
       Button(audition == nil ? "Hear draft · 15 seconds" : "Stop draft preview") {
        guard hasCurrentReview, draft==d else { return }
        if audition != nil { stopAmbient();return }
        guard playing==nil, d.forSave(against:settings)==d else{return}
        playbackError=nil;softPlayback=false;playbackRequest=UUID();audition=d;playing=d.music
       }.disabled(audition==nil && (playing != nil || d.forSave(against:settings) != d))
       Text("Only you can hear this. Nothing changes until you save.").font(.caption).foregroundStyle(.secondary)
       if audition != nil {
        if let playbackProgress{ProgressView(value:playbackProgress).accessibilityLabel("Draft preview progress")}
        else{Text("Preparing draft…").font(.caption).foregroundStyle(.secondary)}
       }
       if r.music=="none", let playbackError { Text(playbackError).font(.caption).foregroundStyle(.red) }
      }
      if settings.adaptiveMusic != nil{
       Toggle("Adapt music to local time",isOn:Binding(get:{d.adaptiveMusic == true},set:{enabled in
        var next=d;next.adaptiveMusic=enabled;draft=next
       })).disabled(d.music == "none")
       Text("Each listener’s device chooses the track. Their time is not shared.").font(.caption).foregroundStyle(.secondary)
      }
      Picker("Music visibility",selection:Binding(get:{d.musicVisibility},set:{var next=d;next.musicVisibility=$0;draft=next})){
       ForEach(["private","connections"],id:\.self){Text($0.capitalized).tag($0)}
      }
      if let scene=d.scene{
       if settings.canCustomizeTree{
        Picker("Time-based scene",selection:Binding(get:{scene.theme},set:{var next=d;next.scene?.theme=$0;draft=next})){
         ForEach(["classic","forest","ocean","city"],id:\.self){Text($0.capitalized).tag($0)}
        }
       }else{
        Text(settings.scene.map{$0.theme != "classic"} == true
         ? "Classic is active. Your custom scene is saved but inactive."
         : "Classic is active. Custom scenes require Pro, Elite or Legacy.").font(.caption)
       }
       if let saved=settings.scene?.atmosphere {
        let atmosphere=scene.atmosphere ?? saved
        Picker("Scene atmosphere",selection:Binding(get:{atmosphere},set:{var next=d;next.scene?.atmosphere=$0;draft=next})){
         ForEach(["natural","mist","honey","moonlit"],id:\.self){Text($0.capitalized).tag($0)}
        }
        Text("This is the atmosphere you choose, never an inferred mood.").font(.caption).foregroundStyle(.secondary)
       }
       if settings.hasInactiveAtmosphere == true{Text("Your custom atmosphere is saved but inactive.").font(.caption)}
       Picker("Scene and tree visibility",selection:Binding(get:{scene.visibility},set:{var next=d;next.scene?.visibility=$0;draft=next})){
        Text("Only me").tag("private");Text("Connections").tag("connections")
       }
      }
      if settings.canCustomizeTree{
       Picker("Living tree",selection:Binding(get:{d.treeOverride ?? "signup"},set:{var next=d;next.treeOverride=$0=="signup" ? nil:$0;draft=next})){
        ForEach(["signup","oak","willow","pine"],id:\.self){Text($0.capitalized).tag($0)}
       }
      }else{
       Text("Signup tree: "+settings.signupTree.capitalized+". "+(settings.treeOverride == nil
        ? "Changing it requires Pro, Elite or Legacy." : "Your custom tree is saved but inactive.")).font(.caption)
      }
      let save=d.forSave(against:settings)
      if save==nil{
       Text("Settings changed elsewhere. Close and reopen this editor before saving.").font(.caption)
      }else if (d.canCustomizeTree && !settings.canCustomizeTree) || (d.scene?.atmosphere != nil && settings.scene?.atmosphere == nil){
       Text("Access changed. Saving applies only the options still available.").font(.caption)
      }
      Button(intent==nil ? "Save profile world":"Saving…"){
       guard let save, let scope=presentationScope, reviewedScope==scope, scenePhase == .active else{return}
       stopAmbient();saveNotice=nil;intent=SaveIntent(scope:scope,settings:save)
      }.buttonStyle(.borderedProminent).disabled(save==nil)
     }
    }
   }else if own,let error{Button("Profile world unavailable · Retry"){retry+=1};Text(error).font(.caption)}
   if receipt != nil,let error{Text(error).font(.caption).foregroundStyle(.red)}
   if own,let saveNotice{Text(saveNotice).font(.caption).foregroundStyle(.secondary)}
  }
  .frame(maxWidth:.infinity,alignment:.leading)
  .modifier(PulseBotanicalPanelChrome(showsContent: showsContent))
  .disabled(intent != nil)
  .task(id:ReadKey(scope:presentationScope,retry:retry,saving:intent != nil,phase:scenePhase)){
   guard !Task.isCancelled,intent==nil,scenePhase == .active, let scope=presentationScope else{return}
   let epoch=session.sessionGeneration,api=session.api
   while owns(epoch,api),presentationScope==scope{
    let tick=session.realtimeRefreshTick
    do{
     let r=try await api.anuxeveWorld(subject:subject)
     guard owns(epoch,api),presentationScope==scope,scenePhase == .active,intent==nil else{return}
     if let local=audition {
      if draft != local || (r?.settings).flatMap({local.forSave(against:$0)}) != local { stopAmbient() }
     }else if r?.music != playing || r?.adaptiveMusic != receipt?.adaptiveMusic ||
        r?.musicReview != receipt?.musicReview ||
        (r?.sceneAtmosphere ?? "natural") != (receipt?.sceneAtmosphere ?? "natural"){stopAmbient()}
     reviewedScope=scope;receipt=r;error=nil;onScene?(r?.scene ?? "classic");onAtmosphere?(r?.sceneAtmosphere ?? "natural")
     if !own && r != nil { visitorWorldReview = UUID() }
    }catch{
     guard owns(epoch,api),presentationScope==scope,scenePhase == .active,intent==nil else{return}
     resetPresentation();self.error="Profile world unavailable."
    }
    do{try await session.waitForConnectionRefresh(since:tick)}catch{return}
   }
  }
  .task(id:visitorWorldReview){
   guard !own,hasCurrentReview,receipt != nil,let scope=presentationScope else{return}
   let reviewed=visitorWorldReview
   do{try await Task.sleep(for:.seconds(25))}catch{return}
   if !Task.isCancelled && presentationScope==scope && visitorWorldReview==reviewed{resetPresentation()}
  }
  .task(id:intent?.id){
   guard let d=intent else{return}
   defer{if intent?.id==d.id{intent=nil}}
   let epoch=session.sessionGeneration,api=session.api
   guard owns(epoch,api),presentationScope==d.scope,hasCurrentReview,
         receipt?.settings?.revision==d.settings.revision else{return}
   error=nil
   do{
    let r=try await api.anuxeveWorldSave(d.settings,reviewedOperation:receipt?.saveOperationVersion==1){
     owns(epoch,api) && presentationScope==d.scope && scenePhase == .active && intent?.id==d.id
    }
    guard owns(epoch,api),presentationScope==d.scope,scenePhase == .active,intent?.id==d.id else{return}
    draft=nil;receipt=r;onScene?(r.scene ?? "classic");onAtmosphere?(r.sceneAtmosphere ?? "natural")
   }
   catch{if owns(epoch,api),presentationScope==d.scope,scenePhase == .active,intent?.id==d.id{
    reviewedScope=nil;receipt=nil;onScene?("classic");onAtmosphere?("natural")
    saveNotice="Save not confirmed. Review the latest settings before saving again."
   }}
  }
  .task(id:autoplayKey){
   let key=autoplayKey
   storedAutoplay=key.map{UserDefaults.standard.bool(forKey:$0)} ?? false
   loadedAutoplayKey=key
  }
  .task(id:"\(session.sessionGeneration):\(subject):\(autoplay):\(scenePhase):\(receipt?.music ?? "")"){
   guard hasCurrentReview,!own,autoplay,!autoStarted,playing==nil,scenePhase == .active,
         let track=receipt?.music,track != "none" else{return}
   let audio=AVAudioSession.sharedInstance()
   guard !audio.isOtherAudioPlaying,!audio.secondaryAudioShouldBeSilencedHint else{return}
   autoStarted=true;softPlayback=true;playbackRequest=UUID();playing=track
  }
  .onChange(of:draft){_, next in if let audition, next != audition { stopAmbient() } }
  .task(id:AmbientPlaybackKey(request:playbackRequest,track:playing)){
   guard !Task.isCancelled else{return}
   let request=playbackRequest
   playbackProgress=nil;audibleTrack=nil
   let preview=audition
   let ownsDraft: @MainActor () -> Bool = {
    guard let preview, let current=receipt?.settings else{return false}
    return own&&audition==preview&&draft==preview&&preview.forSave(against:current)==preview&&intent==nil
   }
   guard hasCurrentReview, let scope=presentationScope, let selected=playing,scenePhase == .active,
         (preview == nil ? receipt?.music==selected : ownsDraft() && preview?.music==selected)
         else{player?.stop();player=nil;return}
   let epoch=session.sessionGeneration,api=session.api
   let soft=softPlayback
   let repeats=(preview==nil && !soft && loopSelected) ? Self.manualAmbientRepeats : 0
   let audioSession=AVAudioSession.sharedInstance()
   if soft && (audioSession.isOtherAudioPlaying || audioSession.secondaryAudioShouldBeSilencedHint) { playing=nil;return }
   guard let lease=PulseProfilePlaybackLease.begin(onLoss:stopAmbient) else{playing=nil;audition=nil;if !soft{playbackError="Audio is in use."};return}
   audioLease=lease
   defer{
    headerAudio?.clear(id:lease.id)
    if audioLease === lease{stopAmbient()}
    else{lease.finish()}
   }
   do{
    let atmosphere=(preview == nil ? receipt?.sceneAtmosphere : preview?.scene?.atmosphere) ?? "natural"
    let adaptive=(preview == nil ? receipt?.adaptiveMusic : preview?.adaptiveMusic) == true
    let musicReview=receipt?.musicReview
    let track=AnuxeveAmbient.localTrack(selected,adaptive:adaptive)
    let render=Task.detached(priority:.userInitiated){try AnuxeveAmbient.wav(track,atmosphere:atmosphere)}
    let data=try await withTaskCancellationHandler {
     try await render.value
    } onCancel: {
     render.cancel()
    }
    let reviewed: @MainActor () -> Bool = {
     owns(epoch,api) && presentationScope==scope && hasCurrentReview && audioLease === lease && lease.active &&
     playbackRequest==request && playing==selected && (preview != nil ? ownsDraft() :
      (audition==nil && receipt?.music==selected && receipt?.musicReview==musicReview && (receipt?.adaptiveMusic == true)==adaptive &&
       (receipt?.sceneAtmosphere ?? "natural")==atmosphere && softPlayback==soft && (!soft || autoplay)))
    }
    guard reviewed() else{return}
    let renew: @MainActor () async throws -> ContinuousClock.Instant = {
     try await api.renewAmbientProfileMusic(subject:subject,music:selected,adaptive:adaptive,atmosphere:atmosphere,musicReview:musicReview)
    }
    let access: RenewableProfileAudioAccess?
    if preview == nil {
     do {
      let firstDeadline=try await renew()
      guard reviewed() else{return}
      access=RenewableProfileAudioAccess(deadline:firstDeadline,owns:reviewed,renew:renew)
     }catch{
      if reviewed() && !soft{self.playbackError="Couldn’t confirm access to profile music."}
      return
     }
    }else{access=nil}
    defer{access?.finish()}
    guard reviewed() else{return}
    if soft && (audioSession.isOtherAudioPlaying || audioSession.secondaryAudioShouldBeSilencedHint) { return }
    let audio=try AVAudioPlayer(data:data)
    audio.volume=(soft || preview != nil) ? 0.27 : 0.7
    audio.numberOfLoops=repeats
    guard access?.allowsPlayback ?? (preview != nil) else{return}
    guard audio.play() else{throw CocoaError(.fileReadUnknown)}
    player=audio;playbackProgress=0
    if preview==nil{audibleTrack=track;session.beginProfileActivityAudio(lease.id,generation:epoch)}
    defer{
     audio.stop()
     if player === audio { player=nil;playbackProgress=nil;audibleTrack=nil }
    }
    let clock=ContinuousClock()
    let playbackDeadline=clock.now.advanced(by:.seconds(15*(repeats+1)+1))
    let title=track.capitalized+(repeats>0 ? " · Loop" : "")
    while reviewed(),access?.allowsPlayback ?? (preview != nil),audio.isPlaying,clock.now<playbackDeadline {
     let fraction=min(1,max(0,audio.currentTime/max(0.001,audio.duration)))
     playbackProgress=fraction
     if preview==nil {
      headerAudio?.publish(id:lease.id,scope:scope,title:title,fraction:fraction,
       isAudible:{reviewed() && access?.allowsPlayback==true && audio.isPlaying},
       stop:{if audioLease === lease{stopAmbient()}})
     }
     do{try await Task.sleep(nanoseconds:120_000_000)}catch{return}
    }
    if reviewed() && !soft && access?.allowsPlayback==false{
     self.playbackError="Profile music stopped because access couldn’t be confirmed."
    }
   }catch{if owns(epoch,api),audioLease === lease,!soft{self.playbackError=repeats>0 ? "Couldn’t start the loop. Try Play once." : "Could not play the preview."}}
  }
  .modifier(PulseProfileOutputProtection(stop:stopAmbient))
  .onChange(of:scenePhase){_,phase in
   if phase != .active{
    resetPresentation()
   }
  }
  .onChange(of:presentationScope){_,next in
   if reviewedScope != next{resetPresentation()}
   autoStarted=false
  }
  .onDisappear{resetPresentation()}
 }
 private struct AmbientPlaybackKey: Equatable { let request:UUID; let track:String? }
 private func ambientPlaybackButton(_ music:String,preparing:Bool,playingTrack:Bool)->some View{
  Button(preparing ? "Cancel" : (playingTrack ? "Stop" : "Play")){
   guard hasCurrentReview,intent==nil,receipt?.music==music,audition==nil else{return}
   autoStarted=true;softPlayback=false;playbackError=nil
   if playing==music{stopAmbient()}else{playbackRequest=UUID();playing=music}
  }.buttonStyle(.bordered).disabled(audition != nil)
   .accessibilityLabel(preparing ? "Cancel preparing profile music" : (playingTrack ? "Stop profile music" : "Play profile music"))
 }
 private func resetPresentation(){
  reviewedScope=nil;receipt=nil;draft=nil;intent=nil;error=nil;playbackError=nil;saveNotice=nil;loopSelected=false
  stopAmbient();onScene?("classic");onAtmosphere?("natural")
 }
 private func stopAmbient(){
  if playing != nil || audioLease != nil{autoStarted=true}
  playing=nil;audition=nil;player?.volume=0;player?.stop();player=nil;playbackProgress=nil;audibleTrack=nil
  if let audioLease{
   headerAudio?.clear(id:audioLease.id)
   session.endProfileActivityAudio(audioLease.id);audioLease.finish()
  }
  audioLease=nil
 }
 private func owns(_ epoch:UUID,_ api:PulseAPIClient)->Bool{
  guard !Task.isCancelled, let scoped=PulseProfileSignedScope(epoch,api,viewer:session.viewer?.id,subject:subject) else{return false}
  return scoped==presentationScope
 }
}

@MainActor
struct AnuxeveCirclesPanel: View {
    private struct PageRequest: Equatable {
        let id = UUID()
        let search, after: String
    }

    private struct SaveReview {
        let id = UUID()
        let stamp: UUID
        let revision: Int
        let mode: String
        let ids: [String]
        let added: Int
        let removed: Int
        var summary: String {
            let label = mode == "close" ? "Close friends" : (mode == "private" ? "Only me" : "Connections")
            return "Default for new stories: \(label). Adding \(added) and removing \(removed) close friends. These membership changes also affect active close-friends stories."
        }
    }

    @ObservedObject var session: PulseSession
    let owner: String
    var openRequest: UUID? = nil
    @Environment(\.scenePhase) private var scenePhase
    @Environment(\.pulseBotanicalTheme) private var botanicalTheme
    @State private var baseline: AnuxeveCircles?
    @State private var page: AnuxeveCircles?
    @State private var pageStamp: UUID?
    @State private var pending: PageRequest?
    @State private var mode = "peers"
    @State private var selected: [AnuxeveCirclePeer] = []
    @State private var search = ""
    @State private var expanded = false
    @State private var conflict = false
    @State private var error: String?
    @State private var notice: String?
    @State private var review: SaveReview?
    @State private var saveRequest: SaveReview?
    private var saveID: UUID? { saveRequest?.id }
    @State private var foregroundEpoch = UUID()

    private var visible: Bool {
        expanded && scenePhase == .active && session.viewer?.id == owner
    }
    private var editable: Bool {
        visible && pageStamp != nil && saveID == nil && !conflict && error == nil
    }

    var body: some View {
        VStack(alignment: .leading, spacing: 10) {
            Button {
                expanded.toggle()
                notice = nil
                clearPage()
                if !conflict { error = nil }
                if expanded { startPage() }
            } label: {
                HStack {
                    Text("Story audience & close friends").font(.headline)
                    Spacer()
                    Image(systemName: expanded ? "chevron.up" : "chevron.down")
                }
            }
            .buttonStyle(.plain)
            .accessibilityValue(expanded ? "Expanded" : "Collapsed")
            .disabled(saveID != nil)
            if visible {
                if pending != nil || (baseline == nil && error == nil) { ProgressView() }
                if baseline != nil && !conflict { controls }
                if let notice { Text(notice).font(.caption).foregroundStyle(.secondary) }
                if let error {
                    Text(error).font(.caption).foregroundStyle(.red)
                    if !conflict { Button("Retry") { startPage() }.disabled(saveID != nil) }
                }
                if baseline != nil || conflict {
                    Button("Discard draft and reload saved settings") {
                        baseline = nil; mode = "peers"; selected = []; conflict = false; notice = nil
                        startPage()
                    }.disabled(saveID != nil)
                }
            }
        }
        .modifier(PulseBotanicalPanelChrome())
        .tint(botanicalTheme.seasonalAppearance == nil ? PulseTheme.accent : PulseTheme.emberGlowTop)
        .onChange(of: openRequest, initial: true) { _, request in
            guard request != nil, !expanded, scenePhase == .active, session.viewer?.id == owner else { return }
            expanded = true
            startPage()
        }
        .onChange(of: scenePhase) { _, phase in
            if phase != .active { foregroundEpoch = UUID(); review = nil; notice = nil; clearPage() }
            else if error == nil { startPage() }
        }
        .onChange(of: session.sessionGeneration) { _, _ in
            foregroundEpoch = UUID()
            expanded = false; baseline = nil; mode = "peers"; selected = []; search = ""
            conflict = false; error = nil; notice = nil; review = nil; saveRequest = nil
            clearPage()
        }
        .onDisappear { foregroundEpoch = UUID(); clearPage(); expanded = false; notice = nil; review = nil; saveRequest = nil }
        .alert("Save story audience?", isPresented: Binding(
            get: { review != nil },
            set: { if !$0 { review = nil } }
        ), presenting: review) { request in
            Button("Save audience") {
                review = nil
                if editable, pageStamp == request.stamp, baseline?.revision == request.revision,
                   mode == request.mode, selected.map(\.id) == request.ids {
                    saveRequest = request
                }
            }
            Button("Keep editing", role: .cancel) { review = nil }
        } message: { request in
            Text(request.summary)
        }
        .task(id: pending) { await load() }
        .task(id: saveID) { await save() }
    }

    private var controls: some View {
        VStack(alignment: .leading, spacing: 8) {
            Text("The default applies to new stories. Changes to your close friends list also affect active close-friends stories.")
                .font(.caption).foregroundStyle(.secondary)
            Picker("Story audience", selection: $mode) {
                Text("Connections").tag("peers")
                Text("Close friends").tag("close")
                Text("Only me").tag("private")
            }.pickerStyle(.menu).disabled(!editable)
            Text("Close friends · \(selected.count)/100").font(.subheadline.weight(.semibold))
            if pageStamp != nil {
                ForEach(selected) { peer in
                    HStack {
                        Text(peerDisplayName(peer))
                        Spacer()
                        Button("Remove") { if editable { selected.removeAll { $0.id == peer.id } } }.font(.caption).disabled(!editable)
                    }
                }
            }
            TextField("Search accepted connections", text: Binding(get: { search }, set: {
                if $0.utf8.count <= 256 { search = $0; clearPage(); error = nil }
            })).textFieldStyle(.roundedBorder).disabled(saveID != nil)
            Button("Search") { startPage() }.disabled(saveID != nil)
            if let page, let stamp = pageStamp {
                ForEach(page.candidates.filter { peer in !selected.contains { $0.id == peer.id } }) { peer in
                    HStack {
                        Text(peerDisplayName(peer))
                        Spacer()
                        Button("Add") {
                            if editable, pageStamp == stamp, selected.count < 100, !selected.contains(where: { $0.id == peer.id }) {
                                selected.append(peer)
                            }
                        }.disabled(!editable || selected.count >= 100)
                    }
                }
                if let after = page.nextCursor {
                    Button("More connections") { if pageStamp == stamp { startPage(after: after) } }.disabled(!editable)
                }
            }
            let changed = baseline.map { !matchesDraft($0) } ?? false
            Button(saveID == nil ? "Review audience" : "Saving…") {
                guard editable, changed, let baseline, let stamp = pageStamp else { return }
                let ids = selected.map(\.id)
                let before = Set(baseline.selected.map(\.id)), after = Set(ids)
                review = SaveReview(stamp: stamp, revision: baseline.revision, mode: mode, ids: ids,
                                    added: after.subtracting(before).count, removed: before.subtracting(after).count)
            }.buttonStyle(.borderedProminent).disabled(!editable || !changed)
        }
    }

    private func peerDisplayName(_ peer: AnuxeveCirclePeer) -> String {
        let name = peer.name.isEmpty ? nil : peer.name
        let handle = peer.username.flatMap { $0.isEmpty ? nil : "@\($0)" }
        let combined = [name, handle].compactMap { $0 }.joined(separator: " · ")
        return combined.isEmpty ? "Connection" : combined
    }

    private func matchesDraft(_ receipt: AnuxeveCircles) -> Bool {
        mode == receipt.mode && Set(selected.map(\.id)) == Set(receipt.selected.map(\.id))
    }

    private func clearPage() { pending = nil; page = nil; pageStamp = nil }
    private func startPage(after: String = "") {
        guard visible, !conflict, saveID == nil else { return }
        clearPage()
        error = nil
        pending = PageRequest(search: search, after: after)
    }

    private func current(_ epoch: UUID, _ api: PulseAPIClient, _ phase: UUID) -> Bool {
        !Task.isCancelled && visible && foregroundEpoch == phase &&
        session.sessionGeneration == epoch && session.api.baseURL == api.baseURL
    }

    private func load() async {
        guard let request = pending, visible else { return }
        let epoch = session.sessionGeneration, api = session.api, phase = foregroundEpoch
        do {
            let value = try await api.anuxeveCircles(search: request.search, after: request.after)
            guard current(epoch, api, phase), pending == request, search == request.search else { return }
            pending = nil
            guard let value else { error = "Story circles unavailable."; return }
            let dirty = baseline.map { !matchesDraft($0) } ?? false
            let matchesSaved = matchesDraft(value)
            if dirty, baseline?.revision != value.revision, !matchesSaved {
                conflict = true; error = "Saved settings changed elsewhere. Reload to discard this draft."
                return
            }
            if !dirty || matchesSaved { mode = value.mode; selected = value.selected }
            baseline = value; page = value; pageStamp = request.id
        } catch {
            guard current(epoch, api, phase), pending == request else { return }
            pending = nil; self.error = "Could not load story circles."
        }
    }

    private func save() async {
        guard let request = saveRequest else { return }
        let id = request.id
        let epoch = session.sessionGeneration, api = session.api, phase = foregroundEpoch
        defer {
            if session.sessionGeneration == epoch && saveID == id {
                saveRequest = nil
                if visible && page == nil && error == nil { startPage() }
            }
        }
        guard current(epoch, api, phase), pageStamp == request.stamp, !conflict,
              let baseline, baseline.revision == request.revision, !matchesDraft(baseline),
              mode == request.mode, selected.map(\.id) == request.ids else { return }
        clearPage()
        notice = nil
        do {
            let receipt=try await api.anuxeveCirclesSave(mode:request.mode,revision:request.revision,peerIds:request.ids,
                modern:baseline.operationVersion==1){current(epoch,api,phase)&&saveID==id}
            guard current(epoch, api, phase), saveID == id else { return }
            self.baseline = receipt; mode = receipt.mode; selected = receipt.selected
            search = ""; page = receipt; pageStamp = id; error = nil
            notice = "Story audience saved."
        } catch {
            guard current(epoch, api, phase), saveID == id else { return }
            // Check current state after an uncertain reply, but never resend.
            let observed = try? await api.anuxeveCircles(search: "", after: "")
            guard current(epoch, api, phase), saveID == id else { return }
            if let observed, observed.revision > request.revision {
                if observed.mode == request.mode && Set(observed.selected.map(\.id)) == Set(request.ids) {
                    self.baseline = observed; mode = observed.mode; selected = observed.selected
                    search = ""; page = observed; pageStamp = id; self.error = nil
                    notice="The current audience matches your review, but the original save wasn’t confirmed."
                } else {
                    conflict = true
                    self.error = "Saved settings changed elsewhere. Your draft hasn’t been reapplied."
                }
            } else {
                self.error = "Save not confirmed. Your draft is kept. Check saved settings before retrying."
            }
        }
    }
}

@MainActor
private struct AnuxeveAnalyticsPanel:View{
 @ObservedObject var session:PulseSession
 let scope:PulseProfileSignedScope
 let tier:String
 @Environment(\.scenePhase) private var phase
 private var scopeCurrent:Bool{
  phase == .active && PulseProfileSignedScope(session.sessionGeneration,session.api,viewer:session.viewer?.id,subject:scope.subject)==scope
 }
 @State private var days=7
 @State private var retry=0
 @State private var data:AnuxeveAnalyticsReceipt?
 @State private var failed=false
 var body:some View{
  VStack(alignment:.leading,spacing:8){
   Text("Personal analytics").font(.subheadline.weight(.semibold))
   Picker("Period",selection:$days){Text("7 days").tag(7);Text("30 days").tag(30)}.pickerStyle(.segmented)
   if scopeCurrent,let r=data,r.days==days,r.ownerId==scope.owner,r.tier==tier{
    let m=r.metrics
    ForEach(Array([("Messages sent",m.sent),("Messages received",m.received),("Messages with confirmed reads",m.confirmedReads),("Active stories",m.activeStories),("Visible story receipts",m.visibleStoryReceipts),("Current connections",m.connections)].enumerated()),id:\.offset){entry in
     HStack{Text(entry.element.0);Spacer();Text(String(entry.element.1)).monospacedDigit()}.font(.caption)
    }
    Text("Only messages you can currently access are counted. View-once and masked messages are excluded.").font(.caption).foregroundStyle(.secondary)
   }else if failed{Button("Analytics unavailable · Retry"){retry+=1}}else{ProgressView()}
  }.task(id:"\(session.sessionGeneration):\(days):\(retry)"){
   let api=session.api,period=days
   data=nil;failed=false
   while !Task.isCancelled && scopeCurrent{
    do{
     let r=try await api.anuxeveAnalytics(days:period)
     guard !Task.isCancelled,scopeCurrent,period==days else{return}
     guard r.tier==tier else{data=nil;failed=true;return}
     data=r
    }catch{guard !Task.isCancelled,scopeCurrent,period==days else{return};data=nil;failed=true;return}
    do{try await Task.sleep(nanoseconds:30_000_000_000)}catch{return}
   }
  }
 }
}


/// The saved immersive layout adds depth to the cover only, never to
/// buttons or scroll content. Reduced Motion leaves the larger layout static.
struct ProfileCoverDepth: ViewModifier {
    let layout: String?
    var mood: String? = nil
    @Environment(\.accessibilityReduceMotion) private var reducedMotion
    @Environment(\.scenePhase) private var phase
    @Environment(\.pulseAnimationIntensity) private var intensity

    private var moodTint: Color {
        switch mood {
        case "calm": Color(red:0.74,green:0.82,blue:0.78)
        case "joyful": Color(red:0.90,green:0.71,blue:0.47)
        case "reflective": Color(red:0.50,green:0.60,blue:0.74)
        case "focused": Color(red:0.73,green:0.77,blue:0.64)
        case "dreamy": Color(red:0.76,green:0.63,blue:0.80)
        case "vibrant": Color(red:0.92,green:0.60,blue:0.43)
        case "dark": Color(red:0.16,green:0.13,blue:0.25)
        case "dreamcore": Color(red:0.60,green:0.57,blue:0.79)
        default: .clear
        }
    }

    func body(content: Content) -> some View {
        Group {
            if layout == "immersive" && !reducedMotion && !PulseMotion.reduceMotion &&
                intensity != .still && phase == .active {
                let depth: CGFloat = intensity == .gentle ? 0.48 : 1
                content.visualEffect { artwork, proxy in
                    let shift: CGFloat = min(8, max(0, -proxy.frame(in: .global).minY * 0.14))
                    return artwork.scaleEffect(1 + 0.10 * depth).offset(y: shift * depth)
                }
            } else {
                content
            }
        }.overlay {
            if mood != nil && mood != "none" {
                LinearGradient(colors: [moodTint.opacity(0.16), .clear], startPoint: .top, endPoint: .bottom)
                    .allowsHitTesting(false)
            }
        }
    }
}

struct ProfileAvatarAura: View {
    let style: AnuxeveProfileExpression?
    var preview = false
    @Environment(\.accessibilityReduceMotion) private var reducedMotion
    @Environment(\.pulseAnimationIntensity) private var intensity
    @Environment(\.scenePhase) private var scenePhase
    @State private var started: ContinuousClock.Instant?
    @State private var presented: String?
    @State private var tap = 0
    @State private var consumedTap = 0

    private var motion: Bool {
        !reducedMotion && !PulseMotion.reduceMotion && intensity != .still && scenePhase == .active
    }

    private func tint(_ aura: String) -> Color {
        switch aura {
        case "amber": Color(red: 0.84, green: 0.68, blue: 0.40)
        case "jade": Color(red: 0.45, green: 0.71, blue: 0.63)
        case "moon": Color(red: 0.66, green: 0.73, blue: 0.93)
        case "rose": Color(red: 0.85, green: 0.64, blue: 0.70)
        case "pulse": Color(red: 0.59, green: 0.45, blue: 0.91)
        case "diamond": Color(red: 0.52, green: 0.86, blue: 0.93)
        default: .clear
        }
    }

    private struct Cue: Equatable {
        let signature: String
        let tap: Int
        let motion: Bool
    }

    var body: some View {
        ZStack(alignment: .bottomLeading) {
            if let style, style.aura != "none" {
                let aura = style.aura
                let cue = Cue(signature: preview ? aura + ":" + style.mood : aura, tap: tap, motion: motion)
                let gentle = intensity == .gentle
                let duration = Duration.milliseconds(gentle ? 570 : aura == "diamond" ? 980 : 760)
                TimelineView(.animation(minimumInterval: 1.0 / 30, paused: !motion || started == nil)) { _ in
                    let elapsed = started.map { $0.duration(to: ContinuousClock().now) }
                    let t = motion ? elapsed.map { min(1, max(0, $0 / duration)) } ?? 1 : 1
                    ring(aura, progress: 1 - pow(1 - t, 2), gentle: gentle)
                        .accessibilityHidden(true)
                        .allowsHitTesting(false)
                }
                .task(id: cue) {
                    guard !Task.isCancelled else { return }
                    let opening = presented != cue.signature && (preview || aura == "pulse")
                    let pressed = motion && cue.tap != consumedTap
                    consumedTap = cue.tap
                    presented = cue.signature
                    started = nil
                    if pressed || opening, motion { started = ContinuousClock().now }
                    guard let timestamp = started else { return }
                    do { try await Task.sleep(for: duration) } catch { return }
                    if !Task.isCancelled, started == timestamp { started = nil }
                }
                if aura == "diamond", motion {
                    Button { tap &+= 1 } label: {
                        Circle().fill(.clear).contentShape(Circle())
                    }
                    .buttonStyle(.plain)
                    .accessibilityLabel("Diamond aura")
                    .accessibilityHint("Sends light around the aura")
                }
            }
            if let style, style.avatarExpression == true, style.mood != "none" {
                ProfileMoodAvatarMark(mood: style.mood, moves: motion && style.avatarMotion == true)
                    .padding(2)
                    .allowsHitTesting(false)
                    .accessibilityLabel("Profile mood: \(style.mood.capitalized)")
                    .accessibilityHidden(preview)
            }
        }
        .onChange(of: motion) { _, allowed in if !allowed { started = nil; consumedTap = tap } }
        .onDisappear { started = nil; consumedTap = tap }
    }

    private func ring(_ aura: String, progress: Double, gentle: Bool) -> some View {
        Canvas { context, size in
            let c = CGPoint(x: size.width / 2, y: size.height / 2)
            let radius = min(size.width, size.height) / 2 - 3
            guard radius > 2 else { return }
            let inner = radius - 2
            let color = tint(aura)
            func point(_ degrees: Double, _ r: CGFloat) -> CGPoint {
                let angle = degrees * .pi / 180
                return CGPoint(x: c.x + CGFloat(cos(angle)) * r, y: c.y + CGFloat(sin(angle)) * r)
            }
            func circle(_ r: CGFloat) -> Path {
                Path(ellipseIn: CGRect(x: c.x - r, y: c.y - r, width: 2 * r, height: 2 * r))
            }
            func arc(_ start: Double, _ sweep: Double, _ r: CGFloat, _ width: CGFloat, _ ink: Color) {
                var path = Path()
                path.addArc(center: c, radius: r, startAngle: .degrees(start), endAngle: .degrees(start + sweep), clockwise: false)
                context.stroke(path, with: .color(ink), style: StrokeStyle(lineWidth: width, lineCap: .round))
            }
            context.stroke(circle(radius), with: .color(Color(red: 0.11, green: 0.09, blue: 0.14).opacity(0.83)), lineWidth: 3.2)
            context.stroke(circle(radius), with: .color(color.opacity(0.77)), lineWidth: 1.1)
            context.stroke(circle(inner), with: .color(color.opacity(0.32)), lineWidth: 0.7)
            let count = aura == "pulse" || aura == "diamond" ? 8 : 4
            for i in 0..<count {
                let d = -90 + 360 / Double(count) * Double(i)
                let short = i % 2 == 1
                let width = short ? 2.4 : 3.8
                let tip = point(d, radius + 0.9)
                var facet = Path()
                facet.move(to: tip)
                for p in [point(d + width, radius), point(d, inner - 1), point(d - width, radius)] { facet.addLine(to: p) }
                facet.closeSubpath()
                context.fill(facet, with: .color(color.opacity(short ? 0.57 : 0.92)))
                if !short {
                    var edge = Path()
                    edge.move(to: tip)
                    edge.addLine(to: point(d - width, radius))
                    context.stroke(edge, with: .color(.white.opacity(0.42)), lineWidth: 0.65)
                }
            }
            arc(202, 31, inner, 1.15, color.opacity(0.85))
            arc(204, 15, radius, 0.82, .white.opacity(0.48))
            let glow = max(0, 1 - abs(progress * 2 - 1))
            if glow > 0 {
                let d = (gentle ? -121.0 : -142.0) + (gentle ? 163.0 : 285.0) * progress
                arc(d - 44, 54, inner, 1.7, color.opacity(0.52 * glow))
                arc(d, 14, radius, 1.8, .white.opacity(0.9 * glow))
            }
        }
    }
}

private struct ProfileMoodAvatarMark: View {
    let mood: String
    let moves: Bool
    @State private var shown: String?
    @State private var edge = 0.0

    private var etching: [[CGPoint]] {
        switch mood {
        case "calm": return [[CGPoint(x: 3, y: 10), CGPoint(x: 7, y: 8), CGPoint(x: 12, y: 10), CGPoint(x: 17, y: 12), CGPoint(x: 21, y: 10)], [CGPoint(x: 3, y: 15), CGPoint(x: 7, y: 13), CGPoint(x: 12, y: 15), CGPoint(x: 17, y: 17), CGPoint(x: 21, y: 15)]]
        case "joyful": return [[CGPoint(x: 12, y: 3), CGPoint(x: 14.4, y: 9.6), CGPoint(x: 21, y: 12), CGPoint(x: 14.4, y: 14.4), CGPoint(x: 12, y: 21), CGPoint(x: 9.6, y: 14.4), CGPoint(x: 3, y: 12), CGPoint(x: 9.6, y: 9.6), CGPoint(x: 12, y: 3)]]
        case "reflective": return [[CGPoint(x: 4, y: 9), CGPoint(x: 12, y: 4), CGPoint(x: 20, y: 9)], [CGPoint(x: 4, y: 15), CGPoint(x: 12, y: 20), CGPoint(x: 20, y: 15)], [CGPoint(x: 8, y: 12), CGPoint(x: 16, y: 12)]]
        case "focused": return [[CGPoint(x: 12, y: 4), CGPoint(x: 20, y: 12), CGPoint(x: 12, y: 20), CGPoint(x: 4, y: 12), CGPoint(x: 12, y: 4)], [CGPoint(x: 12, y: 9), CGPoint(x: 12, y: 15)], [CGPoint(x: 9, y: 12), CGPoint(x: 15, y: 12)]]
        case "dreamy": return [[CGPoint(x: 17, y: 5), CGPoint(x: 12, y: 4), CGPoint(x: 7, y: 7), CGPoint(x: 5, y: 12), CGPoint(x: 7, y: 17), CGPoint(x: 12, y: 20), CGPoint(x: 17, y: 19), CGPoint(x: 13, y: 16), CGPoint(x: 11, y: 12), CGPoint(x: 13, y: 8), CGPoint(x: 17, y: 5)]]
        case "vibrant": return [[CGPoint(x: 14, y: 3), CGPoint(x: 5, y: 13), CGPoint(x: 11, y: 13), CGPoint(x: 10, y: 21), CGPoint(x: 19, y: 10), CGPoint(x: 13, y: 10), CGPoint(x: 14, y: 3)]]
        case "dark": return [[CGPoint(x: 4, y: 12), CGPoint(x: 8, y: 6), CGPoint(x: 16, y: 6), CGPoint(x: 20, y: 12), CGPoint(x: 16, y: 18), CGPoint(x: 8, y: 18), CGPoint(x: 4, y: 12)], [CGPoint(x: 8, y: 12), CGPoint(x: 16, y: 12)]]
        case "dreamcore": return [[CGPoint(x: 4, y: 18), CGPoint(x: 4, y: 9), CGPoint(x: 8, y: 6), CGPoint(x: 12, y: 9), CGPoint(x: 12, y: 18)], [CGPoint(x: 12, y: 18), CGPoint(x: 12, y: 9), CGPoint(x: 16, y: 6), CGPoint(x: 20, y: 9), CGPoint(x: 20, y: 18)], [CGPoint(x: 8, y: 18), CGPoint(x: 16, y: 18)]]
        default: return []
        }
    }

    private var tint: Color {
        switch mood {
        case "joyful": Color(red: 0.90, green: 0.71, blue: 0.47)
        case "vibrant": Color(red: 0.92, green: 0.60, blue: 0.43)
        case "reflective": Color(red: 0.50, green: 0.60, blue: 0.74)
        case "focused": Color(red: 0.73, green: 0.77, blue: 0.64)
        case "dreamy": Color(red: 0.76, green: 0.63, blue: 0.80)
        case "dreamcore": Color(red: 0.60, green: 0.57, blue: 0.79)
        case "dark": Color(red: 0.73, green: 0.67, blue: 0.81)
        default: Color(red: 0.74, green: 0.82, blue: 0.78)
        }
    }

    var body: some View {
        if !etching.isEmpty {
            Canvas { context, size in
                let r = min(size.width, size.height) / 2
                func point(_ x: CGFloat, _ y: CGFloat) -> CGPoint {
                    CGPoint(x: size.width / 2 + (x - 12) * r / 15, y: size.height / 2 + (y - 12) * r / 15)
                }
                let frame = [point(12, -2), point(23, 4), point(23, 20), point(12, 26), point(1, 20), point(1, 4)]
                var seal = Path()
                seal.move(to: frame[0])
                for p in frame.dropFirst() { seal.addLine(to: p) }
                seal.closeSubpath()
                context.fill(seal, with: .color(Color(red: 0.125, green: 0.114, blue: 0.157)))
                context.stroke(seal, with: .color(tint.opacity(0.66)), lineWidth: 0.85)
                var top = Path()
                top.move(to: frame[0]); top.addLine(to: frame[1])
                if moves { context.stroke(top, with: .color(.white.opacity(edge)), lineWidth: 1) }
                for line in etching {
                    guard let first = line.first else { continue }
                    var path = Path()
                    path.move(to: point(first.x, first.y))
                    for p in line.dropFirst() { path.addLine(to: point(p.x, p.y)) }
                    context.stroke(path, with: .color(tint), style: StrokeStyle(lineWidth: 1.2, lineCap: .round, lineJoin: .round))
                }
            }
            .frame(width: 27, height: 27)
            .accessibilityElement(children: .ignore)
            .task(id: "\(mood):\(moves)") {
                guard !Task.isCancelled else { return }
                let fresh = shown != mood
                shown = mood
                edge = moves && fresh ? 0.55 : 0
                if moves && fresh { withAnimation(.easeOut(duration: 0.58)) { edge = 0 } }
            }
        }
    }
}

/// Three original local vector silhouettes. Their flight never depends on a server or the viewer’s location.
private func drawProfileSwallows(into context: GraphicsContext, size: CGSize, scale: CGFloat,
                                 phase: Double, moving: Bool, ink: Color, solid: Bool) {
    for index in 0..<3 {
        let i = Double(index)
        let period = index == 2 ? 34.0 : 26.0
        let elapsed = phase + 4 + i * 3.15
        let t = moving ? elapsed.truncatingRemainder(dividingBy: period) / period : 0.25 - i * 0.081
        let x = CGFloat(-0.10 + 1.20 * t) * size.width
        let y = CGFloat(0.365 + i * 0.047 - 0.114 * sin(.pi * t)) * size.height
        let beat = moving ? sin(phase * (5.6 + i * 0.78) + i * 0.91) : 0.46
        let f = CGFloat(2.2 * beat)
        let distance = scale * CGFloat(1 - i * 0.15)
        func mark(_ dx: CGFloat, _ dy: CGFloat) -> CGPoint {
            CGPoint(x: x + dx * distance, y: y + dy * distance)
        }
        var bird = Path()
        bird.move(to: mark(8, -0.45))
        bird.addQuadCurve(to: mark(1.1, -1.35), control: mark(4, -2.2))
        bird.addQuadCurve(to: mark(-7.8, -6.1 + f), control: mark(-2.1, -5.1 + f))
        bird.addQuadCurve(to: mark(-2.9, -0.45), control: mark(-3.4, -2.7 + f * 0.45))
        bird.addLine(to: mark(-9.7, 2.9))
        bird.addLine(to: mark(-5.6, 2))
        bird.addLine(to: mark(-8.6, 5.2))
        bird.addQuadCurve(to: mark(-0.8, 1.8), control: mark(-3.9, 3.7))
        bird.addQuadCurve(to: mark(5.8, 5.6 - f), control: mark(2.7, 4.9 - f))
        bird.addQuadCurve(to: mark(3.4, 0.65), control: mark(4.5, 2.1 - f * 0.44))
        bird.addQuadCurve(to: mark(8, -0.45), control: mark(6, 0.06))
        bird.closeSubpath()
        context.fill(bird, with: .color(ink.opacity(solid ? 0.96 : 0.79 - i * 0.15)))
    }
}
