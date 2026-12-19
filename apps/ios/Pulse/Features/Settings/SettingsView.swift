import SwiftUI
import Network
import UIKit

/// More → Settings - the real app-level surface. Wave 8 extends it to the
/// web's section registry (settings-screen.tsx SECTION_MAP, labels verbatim):
/// Account · Appearance · Chat · Notifications · Privacy & Security ·
/// Real-time & Voice · Accessibility · Data & Storage · About. Every control
/// is real: the appearance/chat/privacy toggles optimistic-apply locally and
/// PATCH /api/settings, quiet hours gate incoming pings + haptics locally,
/// the gateway probe hits the API, drafts/outbox read the GRDB tables, the
/// footprint measures the real SQLite file.
/// Account · Appearance · Chat · Notifications · Privacy & Security ·
@MainActor
struct SettingsView: View {
    @ObservedObject var session: PulseSession
    @ObservedObject var prefs: PulsePrefs
    // R14 5-b - the Hub handoff (web settings-screen.tsx "Explore" group:
    // the onOpenHub prop only renders the row when the shell provides it).
    var onOpenHub: (() -> Void)?
    // R105 - the artboard mirror audit gate: the SAME "ui.mirrorAudit"
    // UserDefaults key RootView routes on (MirrorRootView's documented
    // R59 contract, implemented at last). Device-local, never synced.
    @AppStorage(PulseMirrorAuditGate.key) private var mirrorAudit = PulseMirrorAuditGate.defaultValue
    // 3-d - the honest remote-push registration state (Notifications card).
    @ObservedObject private var pushCenter = PulsePushRegistrationCenter.shared
    private struct AudienceSettingsPresentation {
        let scope: PulseProfileSignedScope
        let identity = UUID()
    }
    @State private var audienceSettingsPresentation: AudienceSettingsPresentation?
    private static let storyAudienceAnchor = "settings-privacy-story-audience"

    private var storyAudienceScope: PulseProfileSignedScope? {
        guard settingsPhase == .active, session.isForeground, session.ready, !session.hasRejectedCurrentSignIn else { return nil }
        return PulseProfileSignedScope(session.sessionGeneration, session.api, viewer: session.viewer?.id,
                                       subject: Self.storyAudienceAnchor)
    }

    private struct PrivateAccountReadKey: Equatable {
        let scope: PulseProfileSignedScope?
        let active: Bool
        let available: Bool
        let pending: UUID?
        let revision: Int64?
        let refresh: UUID
    }
    private enum PrivateAccountRead {
        case confirmed(Bool), unavailable
    }
    @State private var privateAccountRefresh = UUID()
    @State private var privateAccountRead: (key: PrivateAccountReadKey, result: PrivateAccountRead)?
    @State private var privateAccountSaveFailed = false
    @State private var locationSharingAllowed = ChatLocationPrivacy.allowed
    @State private var locationSharingSaveFailed = false
    // R14 5-b - the Device network row (web navigator.onLine parity).
    @StateObject private var networkMonitor = PulseNetworkMonitor()

    @Environment(\.dismiss) private var dismiss
    @Environment(\.colorScheme) private var systemScheme
    @Environment(\.accessibilityReduceMotion) private var systemReduceMotion
    @Environment(\.colorSchemeContrast) private var systemContrast
    @Environment(\.pulseRaisedContrast) private var settingsRaisedContrast
    @Environment(\.pulseBotanicalTheme) private var botanicalTheme
    @Environment(\.dynamicTypeSize) private var dynamicTypeSize
    @Environment(\.chatPhotoEnvironment) private var effectivePhotoSettings

    private var seasonal: Bool { botanicalTheme.seasonalAppearance != nil }
    private var softSettings: Bool { botanicalTheme == .glass }
    // Settings retains its existing dark control surface, including the deeply
    // nested native security and preference controls with dark-only materials.
    private var settingsAccent: Color {
        softSettings ? Color(red: 0.95, green: 0.74, blue: 0.66) : seasonal ? PulseTheme.emberGlowTop : .white
    }


    @State private var probing = false
    @State private var probeResult: ProbeResult?
    @State private var serverField = PulseEndpoints.configuredBase ?? ""
    // Wave 6 - blocked accounts (F-CP-05, P-SE-05).
    @State private var blockedOpen = false
    // Wave 8 - new section surfaces + local UI state.
    @AppStorage(MagicGestureDeviceSettings.swipe) private var swipeReveal = true
    @AppStorage(MagicGestureDeviceSettings.shake) private var showShakeReveal = true
    @AppStorage(MagicGestureDeviceSettings.blow) private var showBlowReveal = true
    @AppStorage(MagicGestureDeviceSettings.sensitivity) private var magicSensitivity="standard"
    @State private var draftsOutboxOpen = false
    @State private var roomTimerOpen = false
    @State private var editProfileOpen = false
    @State private var draftCount = 0
    @State private var queuedCount = 0
    @State private var localStorageError: String?
    @State private var copiedUserId = false
    @State private var footprintBytes: Int64?
    // R5-A Item 4 - "Your footprint" live stats (web settings-screen.tsx
    // DataSection): the viewer's real counts from GET /api/users/{id}/stats -
    // the same endpoint the user pages call. Loading + honest failure states.
    @State private var footprintStats: WireUserStats?
    @State private var footprintLoading = false
    @State private var footprintFailed = false
    @State private var footprintGate = ProfileMutationGate()
    @State private var footprintTask: Task<Void, Never>?

    private var footprintOwner: ProfileMutationGate.Owner? {
        guard let id = session.viewer?.id, prefs.viewer?.id == id,
              PulseWalletOperations.gatewayKey(session.api.baseURL) == PulseWalletOperations.gatewayKey(PulseEndpoints.gatewayURL) else { return nil }
        return .init(userId: id, session: session.sessionGeneration)
    }

    private enum ProbeResult: Equatable {
        case ok(String)
        case fail(String)
    }

    private var version: String {
        Bundle.main.infoDictionary?["CFBundleShortVersionString"] as? String ?? "-"
    }

    private var build: String {
        Bundle.main.infoDictionary?["CFBundleVersion"] as? String ?? "-"
    }

    private var gatewayHost: String {
        PulseEndpoints.configuredBase
            ?? PulseEndpoints.gatewayURL.host
            ?? PulseEndpoints.gatewayURL.absoluteString
    }

    @State private var appLockConfirmation = UUID()
    @Environment(\.scenePhase) private var settingsPhase
    @Environment(\.pulseAnimationIntensity) private var settingsIntensity
    @State private var settingsJump: SectionJump?
    @State private var alertPreview: AlertTraceCue?
    private struct AlertTraceCue: Equatable {
        let started: ContinuousClock.Instant
        let vibration: PulseMessageVibration
        let sound: PulseMessageSoundPack
    }
    private struct SectionJump: Equatable {
        let destination: String
        let trigger = UUID()
    }
    private static let sectionIndex: [(title: String, icon: String)] = [
        ("Account", "person.crop.circle.fill"), ("Appearance", "paintpalette.fill"),
        ("Chat", "bubble.left.and.bubble.right.fill"), ("Connections", "person.2.fill"),
        ("Notifications", "bell.fill"), ("Privacy & Security", "shield.checkerboard"),
        ("Real-time & Voice", "dot.radiowaves.left.and.right"), ("Accessibility", "accessibility"),
        ("Data & Storage", "externaldrive.fill"), ("Support", "questionmark.circle"),
        ("About", "app.badge.fill")
    ]
    private var mayAnimateSection: Bool {
        !systemReduceMotion && !prefs.reducedMotion && settingsIntensity != .still && settingsPhase == .active
    }

    var body: some View {
        NavigationStack {
            ZStack(alignment: .top) {
                Group {
                    if softSettings {
                        PulseSoftSurface.floor
                    } else {
                        PulseSeasonalBackdrop()
                    }
                }
                .environment(\.colorScheme, .dark)
                .ignoresSafeArea()

                ScrollViewReader { proxy in
                    ScrollView {
                        VStack(spacing: 18) {
                            Text("Settings")
                                .font(.largeTitle.weight(.semibold))
                                .foregroundStyle(softSettings ? PulseSoftSurface.ink : .white)
                                .accessibilityAddTraits(.isHeader)
                                .frame(maxWidth: .infinity, alignment: .leading)
                                .padding(.horizontal, 4)
                            settingsSyncNotice
                            accountCard
                            appearanceCard
                            chatCard
                            connectionsCard
                            notificationsCard
                            privacyCard
                            realtimeCard
                            accessibilityCard
                            dataCard
                            supportCard
                            aboutCard
                        }
                        .frame(maxWidth: 560)
                        .padding(.horizontal, 18)
                        .padding(.top, 12)
                        .padding(.bottom, 28)
                        .frame(maxWidth: .infinity)
                    }
                    .onChange(of: settingsJump) { _, jump in
                        guard let jump, settingsPhase == .active else { return }
                        if mayAnimateSection {
                            withAnimation(.easeOut(duration: settingsIntensity == .gentle ? 0.20 : 0.32)) {
                                proxy.scrollTo(jump.destination, anchor: .top)
                            }
                        } else {
                            var transaction = Transaction()
                            transaction.disablesAnimations = true
                            withTransaction(transaction) { proxy.scrollTo(jump.destination, anchor: .top) }
                        }
                    }
                }
                .environment(\.colorScheme, .dark)
            }
            .onChange(of: settingsPhase) { _, phase in
                if phase != .active { settingsJump = nil }
            }
            .task(id: storyAudienceScope) {
                guard !Task.isCancelled else { return }
                if let scope = storyAudienceScope {
                    if audienceSettingsPresentation?.scope != scope {
                        audienceSettingsPresentation = AudienceSettingsPresentation(scope: scope)
                    }
                } else {
                    audienceSettingsPresentation = nil
                }
            }
            .tint(systemScheme == .dark ? settingsAccent : (softSettings ? PulseSoftSurface.accent : Color.primary))
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .topBarLeading) {
                    Menu {
                        ForEach(Self.sectionIndex.indices, id: \.self) { index in
                            let entry = Self.sectionIndex[index]
                            Button {
                                settingsJump = SectionJump(destination: entry.title)
                            } label: {
                                Label(entry.title, systemImage: entry.icon)
                            }
                        }
                    } label: {
                        Label("Sections", systemImage: "list.bullet.rectangle")
                            .labelStyle(.iconOnly)
                    }
                    .accessibilityLabel("Jump to settings section")
                }
                ToolbarItem(placement: .topBarTrailing) {
                    Button("Done") { dismiss() }
                }
            }
        }
        .presentationDetents([.large])
        .presentationDragIndicator(.visible)
        // R17 Neo - sheets at 28pt (web sheet radius parity; iOS 16.4+ API
        // under the iOS 17 deployment floor).
        .presentationCornerRadius(28)
        .sheet(isPresented: $blockedOpen) {
            BlockedListView(session: session)
        }
        .sheet(isPresented: $roomTimerOpen) { RoomTimerSettingsPicker(session: session) }
        .sheet(isPresented: $draftsOutboxOpen) {
            DraftsOutboxManagerView(session: session)
        }
        .sheet(isPresented: $editProfileOpen) {
            ProfileEditView(session: session, prefs: prefs)
        }
        .onAppear {
            refreshLocalCounts()
            loadFootprintStats()
        }
        .onDisappear {
            appLockConfirmation = UUID()
            footprintTask?.cancel(); footprintTask = nil
            footprintGate.invalidate(); footprintLoading = false
        }
        .onChange(of: session.sessionGeneration) { _, _ in
            refreshLocalCounts()
            loadFootprintStats()
        }
        .onChange(of: draftsOutboxOpen) { _, open in
            if !open { refreshLocalCounts() }
        }
    }

    // ── Account ──────────────────────────────────────────────

    private var accountCard: some View {
        settingsCard(title: "Account", icon: "person.crop.circle.fill") {
            if let owner = session.viewer?.id {
                AnuxeveMembershipPanel(session: session, subject: owner).id(session.sessionGeneration)
                NativeStoreMembershipPanel(session: session).id(session.sessionGeneration)
                NativePaidChatAppearancePanel(session: session).id(session.sessionGeneration)
                NativeCommunityPreviewPanel(session: session).id(session.sessionGeneration)
                NativeLegacyInvitationPanel(session: session).id(session.sessionGeneration)
                NativeCommunitiesEntry(session: session).id(session.sessionGeneration)
                AnuxeveSecurityPanel(session: session).id(session.sessionGeneration)
            }
            HStack(spacing: 12) {
                PulseAvatar(
                    name: prefs.viewer?.name ?? "You",
                    color: PulseTheme.color(named: prefs.viewer?.color),
                    photoPath: prefs.viewer?.avatar,
                    size: 52, subject: prefs.viewer?.id,
                )
                VStack(alignment: .leading, spacing: 2) {
                    HStack(spacing: 6) {
                        Text(prefs.viewer?.name ?? "Signed out")
                            .font(.system(size: 15.5, weight: .bold))
                            .foregroundStyle(.white)
                            .lineLimit(1)
                        if prefs.viewer != nil {
                            Text("You")
                                .font(.system(size: 9.5, weight: .bold))
                                .tracking(0.5)
                                .foregroundStyle(PulseTheme.emberGlowTop)
                                .padding(.horizontal, 6)
                                .padding(.vertical, 2)
                                .background(Capsule().fill(PulseTheme.emberGlowTop.opacity(0.12)))
                        }
                    }
                    Text(prefs.viewer?.username.map { "@\($0)" } ?? "No handle yet")
                        .font(.system(size: 12.5, weight: .medium))
                        .foregroundStyle(PulseTheme.emberLabelInk(fallback: Color.white.opacity(0.55)))
                    if let statusLine, !statusLine.isEmpty {
                        Text(statusLine)
                            .font(.system(size: 12))
                            .foregroundStyle(PulseTheme.emberLabelInk(fallback: Color.white.opacity(0.40)))
                            .lineLimit(1)
                    }
                    // R14 5-b - the member-since line (web AccountSection card
                    // formatMemberSince parity, settings-screen.tsx :821). The
                    // date rides the REAL stats payload already fetched for
                    // the footprint (server-side joinedAt = the row's
                    // createdAt); a failed fetch simply omits the line.
                    if let joined = memberSinceText {
                        Text("Member since \(joined)")
                            .font(.system(size: 11, weight: .medium))
                            .tracking(0.4)
                            .textCase(.uppercase)
                            .foregroundStyle(PulseTheme.emberLabelInk(fallback: Color.white.opacity(0.40)))
                            .lineLimit(1)
                    }
                }
                Spacer()
            }
            .accessibilityElement(children: .combine)

            Button {
                PulseHaptics.tap()
                editProfileOpen = true
            } label: {
                settingsLinkRow(icon: "pencil", label: "Edit profile", caption: "Name, handle, status and avatar - in the Profile tab", value: "Open")
            }
            .buttonStyle(.plain)

            // User ID - UIPasteboard copy with an inline confirmation
            // (the app toast lives under the sheet, so it shows here).
            HStack(spacing: 10) {
                emberTileIcon("number")
                VStack(alignment: .leading, spacing: 1) {
                    Text("User ID")
                        .font(.system(size: 14, weight: .medium))
                        .foregroundStyle(.white)
                    Text(prefs.viewer?.id ?? "-")
                        .font(.system(size: 11.5, design: .monospaced))
                        .foregroundStyle(PulseTheme.emberLabelInk(fallback: Color.white.opacity(0.55)))
                        .lineLimit(1)
                        .truncationMode(.middle)
                }
                Spacer()
                Button {
                    copyUserId()
                } label: {
                    Label(copiedUserId ? "Copied" : "Copy", systemImage: copiedUserId ? "checkmark" : "doc.on.doc")
                        .font(.system(size: 12, weight: .semibold))
                        .foregroundStyle(copiedUserId ? PulseTheme.emberOnline : PulseTheme.emberGlowTop)
                        .padding(.horizontal, 12)
                        .frame(minHeight: 32)
                        .background(Capsule().fill(PulseTheme.emberGlowTop.opacity(0.10)))
                }
                .buttonStyle(.plain)
                .disabled(prefs.viewer == nil)
                .accessibilityLabel("Copy user ID")
            }
            .frame(minHeight: 44)

            settingsRow(
                icon: "iphone",
                label: "Session scope",
                value: prefs.viewer == nil ? "None" : "Active on this device",
            )
        }
    }

    private var statusLine: String? {
        let emoji = prefs.viewerStatusEmoji ?? ""
        let text = prefs.viewerStatusText ?? ""
        let combined = "\(emoji) \(text)".trimmingCharacters(in: .whitespaces)
        if !combined.isEmpty { return combined }
        return nil
    }

    /// R14 5-b - "Member since …" from the stats joinedAt (UserPageView
    /// stampsFooter precedent: stats.joinedAt ?? createdAt). Format rides the
    /// web formatMemberSince month-year stamp (pulse-utils.ts :280-283).
    private var memberSinceText: String? {
        guard let joined = footprintStats?.joinedAt else { return nil }
        let text = PulseFormat.monthYear(joined)
        return text.isEmpty ? nil : text
    }

    private func copyUserId() {
        guard let id = prefs.viewer?.id else { return }
        UIPasteboard.general.string = id
        PulseHaptics.success()
        copiedUserId = true
        Task {
            try? await Task.sleep(nanoseconds: 2_000_000_000)
            copiedUserId = false
        }
    }

    // ── R10-b - app lock enable/disable ──────────────────────

    /// Disable: persisted immediately and any pending gate clears (the
    /// toggle can only be reached while the app is unlocked, so this is
    /// belt-and-braces). Enable: one no-UI availability probe, then ONE
    /// real evaluatePolicy - success persists the toggle, any failure
    /// surfaces the honest reason through the toast and keeps the stored
    /// value off (the toggle visually reverts by itself).
    private func confirmAppLock(_ enable: Bool) async {
        let ticket = UUID()
        appLockConfirmation = ticket
        let epoch = session.sessionGeneration
        guard enable else {
            prefs.setAppLockEnabled(false)
            // Section 13 item 5 - even the disable write must prove itself;
            // a failed write keeps the previous (on) value and says so.
            if let writeError = prefs.appLockWriteError {
                session.toasts.show(writeError)
            } else {
                PulseAppLock.shared.needsLock = false
            }
            return
        }
        if let problem = PulseAppLock.availabilityProblem() {
            session.toasts.show(problem)
            return
        }
        let confirmed = await PulseAppLock.shared.runEnableConfirmation()
        guard !Task.isCancelled, appLockConfirmation == ticket, session.sessionGeneration == epoch else { return }
        if confirmed {
            prefs.setAppLockEnabled(true)
            // Section 13 item 5 - a persistence failure reverts the toggle and
            // surfaces honestly; the enable toast must not claim victory.
            if let writeError = prefs.appLockWriteError {
                session.toasts.show(writeError)
            } else {
                session.toasts.show("App lock is on - Pulse locks when backgrounded.")
            }
        } else {
            session.toasts.show(PulseAppLock.shared.statusMessage ?? "App lock needs Face ID, Touch ID or the device passcode.")
        }
    }

    // ── Appearance ───────────────────────────────────────────

    private var appearanceCard: some View {
        settingsCard(title: "Appearance", icon: "paintpalette.fill") {
            settingsChoices("Color mode", selection: Binding(
                get: { prefs.appearance },
                set: { prefs.setAppearance($0) }
            ), options: [("light", "Light"), ("dark", "Dark"), ("system", "System")])
            settingsChoices("Animation intensity", selection:Binding(
                get:{prefs.animationIntensity.rawValue},
                set:{if let mode=PulseAnimationIntensity(rawValue:$0){prefs.setAnimationIntensity(mode)}}
            ),options:[("standard","Full"),("gentle","Gentle"),("still","Still")])
            Text("Gentle softens message motion. Still stops decorative animation. Reduce Motion always takes priority.")
                .font(.caption).foregroundStyle(.secondary)
            SettingsMotionStudy(mode: prefs.animationIntensity, ink: PulseTheme.emberGlowTop)

            // R2-D - the five locked design languages (web ui-theme.ts R25
            // parity; the selection persists under the web's exact
            // `pulse.uiTheme.v2` key and re-skins every PulseTheme-fed token).
            VStack(alignment: .leading, spacing: 8) {
                Text("App theme")
                    .font(.system(size: 13, weight: .semibold))
                    .foregroundStyle(PulseTheme.emberLabelInk(fallback: Color.white.opacity(0.55)))
                Text(prefs.uiTheme.appearanceDetail)
                    .font(.system(size: 11.5))
                    .foregroundStyle(PulseTheme.emberLabelInk(fallback: Color.white.opacity(0.55)))
                    .fixedSize(horizontal: false, vertical: true)
                LazyVGrid(columns: Array(repeating: GridItem(.flexible(), spacing: 10), count: dynamicTypeSize.isAccessibilitySize ? 1 : 3), spacing: 10) {
                    ForEach(PulseUiTheme.allMeta(), id: \.id) { themeMeta in
                        uiThemeSwatch(themeMeta)
                    }
                }
                settingsValueLayout {
                    Text("Saved on this device. Chat wallpapers stay separate.")
                        .font(.caption2)
                        .foregroundStyle(PulseTheme.emberLabelInk(fallback: Color.white.opacity(0.55)))
                    if !dynamicTypeSize.isAccessibilitySize { Spacer(minLength: 8) }
                    if prefs.uiTheme != PulseUiTheme.defaultId {
                        Button("Restore Autumn") {
                            PulseHaptics.tap()
                            prefs.setUiTheme(PulseUiTheme.defaultId)
                        }
                        .font(.caption.weight(.semibold))
                        .foregroundStyle(PulseTheme.emberGlowTop)
                        .frame(minHeight: 44)
                        .accessibilityHint("Changes only the app appearance on this device.")
                    }
                }
            }
            .padding(.vertical, 4)

            // R105 - the artboard mirror preview gate. ON = the whole shell
            // becomes the artboard home/room language (the R59-R104 mirror
            // surfaces: home rails, room trays, one-chrome sheets); OFF = the
            // native feature shell. Exit also lives inside the preview
            // (Profile > Settings > Exit artboard preview) so nobody gets
            // trapped in it. Device-local switch - never syncs, survives restart.
            toggleRow(
                icon: "square.grid.2x2",
                title: "Artboard preview",
                description: "Preview the redesigned home and chat surfaces. Exit anytime from Profile > Settings inside the preview.",
                isOn: mirrorAudit
            ) { newValue in
                mirrorAudit = newValue
            }
            .padding(.vertical, 4)

            VStack(alignment: .leading, spacing: 8) {
                Text("Navigation")
                    .font(.subheadline.weight(.semibold))
                Text("Chats, Calls, Updates and Explore are in the capsule. Profile is the separate button.")
                    .font(.footnote)
                    .foregroundStyle(.secondary)
            }
            .padding(.vertical, 4)

            VStack(alignment: .leading, spacing: 8) {
                Text("Chat wallpaper")
                    .font(.system(size: 13, weight: .semibold))
                    .foregroundStyle(PulseTheme.emberLabelInk(fallback: Color.white.opacity(0.55)))
                Text("Background behind every chat room - currently \(prefs.wallpaper.label).")
                    .font(.system(size: 11.5))
                    .foregroundStyle(PulseTheme.emberLabelInk(fallback: Color.white.opacity(0.55)))
                LazyVGrid(columns: Array(repeating: GridItem(.flexible(), spacing: 8),
                    count: dynamicTypeSize.isAccessibilitySize ? 2 : 4), spacing: 8) {
                    ForEach(PulseWallpaper.allCases, id: \.self) { token in
                        wallpaperSwatch(token)
                    }
                }
            }
            .padding(.vertical, 4)
        }
    }

    private func wallpaperSwatch(_ token: PulseWallpaper) -> some View {
        let selected = prefs.wallpaper == token
        return Button {
            PulseHaptics.tap()
            prefs.setWallpaper(token)
        } label: {
            VStack(spacing: 5) {
                ZStack {
                    RoundedRectangle(cornerRadius: 10, style: .continuous)
                        .fill(token.wash(dark: systemScheme == .dark) ?? LinearGradient(colors: [PulseTheme.zinc(100), PulseTheme.zinc(100)], startPoint: .top, endPoint: .bottom))
                        .overlay(
                            RoundedRectangle(cornerRadius: 10, style: .continuous)
                                .strokeBorder(
                                    selected ? PulseTheme.emberGlowTop : Color.white.opacity(0.14),
                                    lineWidth: selected ? 2 : 1,
                                ),
                        )
                    if selected {
                        Image(systemName: "checkmark")
                            .font(.system(size: 12, weight: .bold))
                            .foregroundStyle(.white)
                    }
                }
                .frame(height: 44)
                .frame(maxWidth: .infinity)
                Text(token.label)
                    .font(.system(size: 10, weight: .semibold))
                    .foregroundStyle(selected ? PulseTheme.emberGlowTop : PulseTheme.emberLabelInk(fallback: Color.white.opacity(0.55)))
            }
        }
        .buttonStyle(.plain)
        .accessibilityLabel("\(token.label) wallpaper")
        .accessibilityAddTraits(selected ? .isSelected : [])
    }

    /// R2-D - one design-language card: diagonal accent-pair swatch
    /// (web swatch order preserved) + label, selected ring like the
    /// wallpaper swatches.
    private func uiThemeSwatch(_ themeMeta: PulseUiThemeMeta) -> some View {
        let selected = prefs.uiTheme == themeMeta.id
        let label = themeMeta.id.appearanceTitle
        let artwork = themeMeta.id.seasonalAppearance
        let first = PulseUiThemeColor(hex: themeMeta.swatch.first ?? "#10b981").color
        let second = PulseUiThemeColor(hex: themeMeta.swatch.count > 1 ? themeMeta.swatch[1] : themeMeta.swatch.first ?? "#0ea5e9").color
        return Button {
            PulseHaptics.tap()
            prefs.setUiTheme(themeMeta.id)
        } label: {
            VStack(spacing: 5) {
                ZStack {
                    let shape = RoundedRectangle(cornerRadius: 12, style: .continuous)
                    shape.fill(
                        LinearGradient(
                            colors: artwork == nil ? [first, second] : [
                                first.opacity(0.42), PulseUiTheme.tokens(for: themeMeta.id, dark: true).pageBg.color,
                            ],
                            startPoint: .topLeading,
                            endPoint: .bottomTrailing
                        )
                    )
                    .overlay {
                        if let artwork { PulseSeasonalPlates(artwork: artwork, preview: true) }
                    }
                    .frame(height: 44)
                    .clipShape(shape)
                    .overlay(shape.strokeBorder(
                        selected ? first : PulseTheme.emberQuietRim(fallback: Color.white.opacity(0.14)),
                        lineWidth: selected ? 2 : 1
                    ))
                    if artwork != nil {
                        PulseSeasonImprint(theme: themeMeta.id, dark: true)
                            .frame(width: 26, height: 26)
                            .frame(maxWidth: .infinity, alignment: .leading)
                            .padding(.horizontal, 5)
                    }
                    if selected {
                        Image(systemName: "checkmark")
                            .font(.system(size: 12, weight: .bold))
                            .foregroundStyle(.white)
                            .frame(width: 20, height: 20)
                            .background(Color.black.opacity(0.85), in: Circle())
                            .frame(maxWidth: .infinity, alignment: .trailing)
                            .padding(.horizontal, 5)
                            .accessibilityHidden(true)
                    }
                }
                Text(label)
                    .font(.caption2.weight(.semibold))
                    .foregroundStyle(selected ? PulseTheme.emberGlowTop : PulseTheme.emberLabelInk(fallback: Color.white.opacity(0.55)))
                    .multilineTextAlignment(.center)
                    .fixedSize(horizontal: false, vertical: true)
            }
        }
        .buttonStyle(.plain)
        .accessibilityLabel("\(label) theme. \(themeMeta.id.appearanceDetail)")
        .accessibilityAddTraits(selected ? .isSelected : [])
    }

    /// R4-A item 3 - one navigation-style card: glyph + the web's verbatim
    /// label + hint line, selected ring exactly like the design-language
    /// swatches. Selection persists instantly (RootView mirrors it live).
    private func navStyleCard(_ style: PulseNavStyle) -> some View {
        let selected = prefs.navStyle == style
        return Button {
            PulseHaptics.tap()
            prefs.setNavStyle(style)
        } label: {
            VStack(alignment: .leading, spacing: 4) {
                HStack(spacing: 6) {
                    Image(systemName: style.pickerIcon)
                        .font(.system(size: 13, weight: .semibold))
                        .foregroundStyle(selected ? PulseTheme.emberGlowTop : PulseTheme.emberLabelInk(fallback: Color.white.opacity(0.55)))
                    Text(style.label)
                        .font(.system(size: 11.5, weight: .semibold))
                        .foregroundStyle(selected ? PulseTheme.emberGlowTop : .white)
                        .lineLimit(1)
                        .minimumScaleFactor(0.8)
                    Spacer(minLength: 0)
                    if selected {
                        Image(systemName: "checkmark")
                            .font(.system(size: 11, weight: .bold))
                            .foregroundStyle(PulseTheme.emberGlowTop)
                    }
                }
                Text(style.hint)
                    .font(.system(size: 10))
                    .foregroundStyle(PulseTheme.emberLabelInk(fallback: Color.white.opacity(0.55)))
                    .fixedSize(horizontal: false, vertical: true)
            }
            .padding(.horizontal, 10)
            .padding(.vertical, 8)
            .frame(maxWidth: .infinity, alignment: .leading)
            .background(
                RoundedRectangle(cornerRadius: 12, style: .continuous)
                    .fill(selected ? PulseTheme.emberGlowTop.opacity(0.08) : Color.white.opacity(0.05)),
            )
            .overlay(
                RoundedRectangle(cornerRadius: 12, style: .continuous)
                    .strokeBorder(
                        selected ? PulseTheme.emberGlowTop : Color.white.opacity(0.10),
                        lineWidth: selected ? 2 : 1,
                    ),
            )
        }
        .buttonStyle(.plain)
        .accessibilityLabel("\(style.label) navigation style - \(style.hint)")
        .accessibilityAddTraits(selected ? .isSelected : [])
    }

    // ── Chat ─────────────────────────────────────────────────

    private var chatCard: some View {
        settingsCard(title: "Chat", icon: "bubble.left.and.bubble.right.fill") {
            Button { roomTimerOpen = true } label: {
                settingsLinkRow(icon: "timer", label: "Auto-delete timer",
                    caption: "Choose a chat and set its timer for new messages.", value: "Per chat")
            }
            .buttonStyle(.plain)
            .disabled(session.viewer == nil)
            toggleRow(icon: "bubble.left", title: "Allow incoming Whisperline",
                description: "Allow new Whisperline notes in direct chats after the server confirms your setting. This does not change notes already sent.",
                isOn: prefs.allowWhisperline) { prefs.setAllowWhisperline($0) }
                .disabled(session.viewer == nil)
            if prefs.pendingWhisperlineSetting {
                Text("Your Whisperline setting is waiting for server confirmation.")
                    .font(.caption).foregroundStyle(PulseTheme.textSecondary)
            }
            toggleRow(icon: "hand.draw", title: "Swipe to reveal",
                description: "Swipe across covered Magic messages.", isOn: swipeReveal) { swipeReveal = $0 }
            toggleRow(icon: "iphone.radiowaves.left.and.right", title: "Shake to reveal",
                description: "Show the shake option on covered Magic messages on this device.",
                isOn: showShakeReveal) { showShakeReveal = $0 }
            toggleRow(icon: "mic", title: "Blow to reveal",
                description: "Show the microphone option. It listens only after you arm it.",
                isOn: showBlowReveal) { showBlowReveal = $0 }
            settingsChoices("Swipe and shake strength", selection: $magicSensitivity,
                options: [("light", "Light"), ("standard", "Standard"), ("firm", "Firm")])
            Text("Tap always works. These controls stay on this device.").font(.caption).foregroundStyle(.secondary)
            SettingsMagicRevealPractice(swipe: swipeReveal, shake: showShakeReveal, blow: showBlowReveal,
                                        strength: magicSensitivity, accent: settingsAccent)

            settingsChoices("Bubble corners", selection: Binding(
                get: { prefs.bubbleRadius },
                set: { prefs.setBubbleRadius($0) }
            ), options: PulseBubbleRadius.allCases.map { ($0, $0.label) })

            settingsChoices("Message density", selection: Binding(
                get: { prefs.density },
                set: { prefs.setDensity($0) }
            ), options: PulseDensity.allCases.map { ($0, $0.label) })

            settingsChoices("Default list filter", selection: Binding(
                get: { prefs.chatsFilter },
                set: { prefs.setChatsFilter($0) }
            ), options: PulsePrefs.ChatsFilter.allCases.map { ($0, filterLabel($0)) })

            Button {
                PulseHaptics.tap()
                draftsOutboxOpen = true
            } label: {
                settingsLinkRow(
                    icon: "doc.text",
                    label: "Drafts & outbox",
                    caption: "Per-conversation drafts + the offline send queue",
                    value: draftCount + queuedCount > 0 ? "\(draftCount + queuedCount)" : "Empty",
                )
            }
            .buttonStyle(.plain)
            .accessibilityLabel("Drafts and outbox manager")
        }
    }

    // ── Notifications ────────────────────────────────────────

    private var notificationsCard: some View {
        settingsCard(title: "Notifications", icon: "bell.fill") {
            toggleRow(icon: "eye", title: "Message previews", description: "Show message text in in-app alert toasts.", isOn: prefs.notifPreviews) {
                prefs.setNotifPreviews($0)
            }
            toggleRow(icon: "bell", title: "Message pop", description: "Soft pop for incoming messages.", isOn: prefs.notifSound) {
                prefs.setNotifSound($0)
            }
            // R14 5-b - the device-local MASTER ding gate (web
            // pulse-settings.ts soundOn, default true). The pop above plays
            // only when this is on too (web gate chain parity).
            toggleRow(icon: "speaker.wave.2", title: "Incoming sound", description: "Master ding gate - the incoming pop plays only while this is on.", isOn: prefs.soundOn) {
                prefs.setSoundOn($0)
            }
            toggleRow(icon: "iphone.radiowaves.left.and.right", title: "Vibration", description: "Buzz on incoming messages.", isOn: prefs.notifVibrate) {
                prefs.setNotifVibrate($0)
            }

            Divider().padding(.vertical, 4)

            NativePriorityContactsPanel(session:session).id(session.sessionGeneration)
            // Wave 8 - LOCAL quiet hours (pulse.settings.v1 parity):
            // silences incoming sounds/vibration/preview toasts in-window.
            settingsChoices("Sound packs", selection: Binding(get: { prefs.messageSoundPack }, set: prefs.setMessageSoundPack),
                options: PulseMessageSoundPack.allCases.map { ($0, $0.label) })
            Text(pushCenter.messageSoundPolicySynced
                ? "This sound pack is synced for message pushes. Your iPhone notification settings still apply."
                : "The in-app sound is set. The native gateway has not confirmed this device’s push sound setting.")
                .font(.footnote).foregroundStyle(.secondary)
            settingsChoices("Vibration patterns", selection: Binding(get: { prefs.messageVibration }, set: prefs.setMessageVibration),
                options: PulseMessageVibration.allCases.map { ($0, $0.label) })
            Text("Applies to in-app alerts. For push notifications, iOS controls vibration.")
                .font(.footnote).foregroundStyle(.secondary)
            toggleRow(icon: "moon.stars.fill", title: "Quiet hours", description: "Silence sounds and vibration inside the window.", isOn: prefs.quietHoursOn) {
                prefs.setQuietHoursOn($0)
            }
            if prefs.quietHoursOn {
                let quietLayout = dynamicTypeSize.isAccessibilitySize
                    ? AnyLayout(VStackLayout(alignment: .leading, spacing: 8))
                    : AnyLayout(HStackLayout(spacing: 12))
                quietLayout {
                    VStack(alignment: .leading, spacing: 4) {
                        Text("From")
                            .font(.caption.weight(.semibold))
                            .foregroundStyle(PulseTheme.emberLabelInk(fallback: Color.white.opacity(0.40)))
                        DatePicker("Quiet hours start", selection: quietStartBinding, displayedComponents: .hourAndMinute)
                            .labelsHidden()
                            .environment(\.calendar, QuietHoursWallClock.calendar).environment(\.timeZone, QuietHoursWallClock.calendar.timeZone)
                            .tint(PulseTheme.emberGlowTop)
                    }
                    VStack(alignment: .leading, spacing: 4) {
                        Text("Until")
                            .font(.caption.weight(.semibold))
                            .foregroundStyle(PulseTheme.emberLabelInk(fallback: Color.white.opacity(0.40)))
                        DatePicker("Quiet hours end", selection: quietEndBinding, displayedComponents: .hourAndMinute)
                            .labelsHidden()
                            .environment(\.calendar, QuietHoursWallClock.calendar).environment(\.timeZone, QuietHoursWallClock.calendar.timeZone)
                            .tint(PulseTheme.emberGlowTop)
                    }
                }
                .frame(maxWidth: .infinity, alignment: .leading)
                .modifier(PulseBotanicalPanelChrome())
                TimelineView(.periodic(from: .now, by: 30)) { _ in
                    settingsRow(
                        icon: "moon.stars",
                        label: "Window status",
                        value: prefs.isQuietHoursNow ? "Active now" : "Idle"
                    )
                }
                Text("\(prefs.quietStart) → \(prefs.quietEnd) - overnight windows are supported.")
                    .font(.system(size: 11.5))
                    .foregroundStyle(PulseTheme.emberLabelInk(fallback: Color.white.opacity(0.55)))
            }

            QuietHoursInspector(enabled: prefs.quietHoursOn, start: prefs.quietStart, end: prefs.quietEnd)

            Text(pushCenter.quietHoursPolicyNote)
                .font(.footnote).foregroundStyle(.secondary)
                .accessibilityLabel("Background push policy. \(pushCenter.quietHoursPolicyNote)")
            Divider().padding(.vertical, 4)

            TimelineView(.periodic(from:.now,by:30)){_ in
                let sound=prefs.soundOn && prefs.notifSound
                let vibration=prefs.hapticsOn && prefs.notifVibrate
                let blocked: String? = {
                    if prefs.presenceMode=="dnd" { return "Do Not Disturb is on." }
                    if prefs.isQuietHoursNow { return "Quiet hours are active." }
                    if !sound && !vibration { return "Turn on message sound or vibration to preview an alert." }
                    return nil
                }()
                VStack(alignment:.leading,spacing:6){
                    Button {
                        guard settingsPhase == .active, session.isForeground, !prefs.isQuietHoursNow,
                              prefs.presenceMode != "dnd" else { return }
                        if prefs.soundOn, prefs.notifSound { PulseMessageAlertFeedback.sound(prefs.messageSoundPack) }
                        if prefs.hapticsOn, prefs.notifVibrate {
                            PulseMessageAlertFeedback.vibe(prefs.messageVibration)
                            alertPreview = mayAnimateSection ? AlertTraceCue(started: ContinuousClock().now,
                                vibration: prefs.messageVibration, sound: prefs.messageSoundPack) : nil
                        }
                    } label: {
                        Label("Preview alert",systemImage:"play")
                            .font(.system(size:13.5,weight:.semibold))
                            .foregroundStyle(blocked == nil ? PulseTheme.emberGlowTop : PulseTheme.textSecondary)
                            .frame(maxWidth:.infinity,minHeight:44)
                            .background(RoundedRectangle(cornerRadius:12,style:.continuous)
                                .fill(PulseTheme.emberGlowTop.opacity(blocked == nil ? 0.10 : 0.04)))
                    }
                    .buttonStyle(.plain).disabled(blocked != nil || settingsPhase != .active || !session.isForeground)
                    if sound {
                        Text("Sound: \(prefs.messageSoundPack.label)").font(.caption).foregroundStyle(.secondary)
                    }
                    if vibration {
                        Text("Vibration pattern: \(prefs.messageVibration.label)").font(.caption).foregroundStyle(.secondary)
                        let cue = alertPreview.flatMap {
                            blocked == nil && mayAnimateSection && session.isForeground && $0.vibration == prefs.messageVibration &&
                                $0.sound == prefs.messageSoundPack ? $0.started : nil
                        }
                        SettingsAlertVibrationTrace(pattern: prefs.messageVibration, started: cue,
                            gentle: settingsIntensity == .gentle, ink: settingsAccent)
                            .frame(height: 22)
                            .accessibilityHidden(true)
                    }
                    Text(blocked ?? "Uses the selected sound and vibration. Device notification settings still apply.")
                        .font(.system(size:11.5))
                        .foregroundStyle(PulseTheme.emberLabelInk(fallback: Color.white.opacity(0.55)))
                }
            }
            .task(id: alertPreview) {
                guard let cue = alertPreview else { return }
                do { try await Task.sleep(for: .milliseconds(320)) } catch { return }
                if !Task.isCancelled, alertPreview == cue { alertPreview = nil }
            }
            .onChange(of: mayAnimateSection) { _, _ in alertPreview = nil }
            .onChange(of: settingsIntensity) { _, _ in alertPreview = nil }
            .onChange(of: prefs.messageVibration) { _, _ in alertPreview = nil }
            .onChange(of: prefs.messageSoundPack) { _, _ in alertPreview = nil }
            .onChange(of: prefs.notifVibrate) { _, _ in alertPreview = nil }
            .onChange(of: prefs.hapticsOn) { _, _ in alertPreview = nil }
            .onChange(of: prefs.quietHoursOn) { _, _ in alertPreview = nil }
            .onChange(of: prefs.presenceMode) { _, _ in alertPreview = nil }
            .onDisappear { alertPreview = nil }

            // 3-d - REMOTE push (R8-web transport parity): the honest
            // registration state. The rows above are all in-app surfaces;
            // this one is the only thing that reaches a CLOSED app. Tapping
            // (re)runs activation - authorization ask-once, then APNs, then
            // the token POST. Failures (simulator, unsigned build, denied,
            // no gateway) surface VERBATIM - never a fake success.
            Divider().padding(.vertical, 4)
            Button {
                if pushCenter.status == .permissionDenied {
                    if let url = URL(string: UIApplication.openSettingsURLString) { UIApplication.shared.open(url) }
                } else {
                    PulsePushNotifications.activate()
                }
            } label: {
                HStack(spacing: 10) {
                    emberTileIcon("antenna.radiowaves.left.and.right")
                    VStack(alignment: .leading, spacing: 1) {
                        settingsValueLayout {
                            Text("Remote push")
                                .font(.subheadline.weight(.medium))
                                .foregroundStyle(PulseTheme.titleOnPanel)
                            Text(pushCenter.statusLabel)
                                .font(.system(size: 10.5, weight: .bold))
                                .tracking(0.6)
                                .textCase(.uppercase)
                                .foregroundStyle(pushCenter.status == .registered ? PulseTheme.emberOnline : PulseTheme.emberLabelInk(fallback: Color.white.opacity(0.55)))
                                .padding(.horizontal, 7)
                                .padding(.vertical, 2)
                                .background(Capsule().fill(pushCenter.status == .registered
                                    ? PulseTheme.emberOnline.opacity(0.10) : settingsAccent.opacity(0.10)))
                        }
                        Text(pushCenter.statusNote)
                            .font(.system(size: 11.5))
                            .foregroundStyle(PulseTheme.emberLabelInk(fallback: Color.white.opacity(0.55)))
                            .multilineTextAlignment(.leading)
                    }
                    Spacer()
                    Image(systemName: pushCenter.status == .permissionDenied ? "arrow.up.right.square" : "arrow.clockwise")
                        .font(.system(size: 12, weight: .semibold))
                        .foregroundStyle(PulseTheme.emberLabelInk(fallback: Color.white.opacity(0.55)))
                }
                .frame(minHeight: 44)
                .contentShape(Rectangle())
            }
            .buttonStyle(.plain)
            .accessibilityElement(children: .combine)
            .accessibilityLabel("Remote push: \(pushCenter.statusLabel). \(pushCenter.statusNote)")
            .accessibilityHint(pushCenter.status == .permissionDenied ? "Opens system settings." : "Checks notification registration.")
        }
    }

    private var quietStartBinding: Binding<Date> {
        Binding(
            get: { Self.date(fromHHmm: prefs.quietStart) },
            set: { prefs.setQuietStart(Self.hhmm(from: $0)) },
        )
    }

    private var quietEndBinding: Binding<Date> {
        Binding(
            get: { Self.date(fromHHmm: prefs.quietEnd) },
            set: { prefs.setQuietEnd(Self.hhmm(from: $0)) },
        )
    }

    /// A fixed reference day is only the picker's face; the saved string remains local HH:mm.
    static func date(fromHHmm value: String) -> Date {
        QuietHoursWallClock.date(PulseWave8Logic.minutesOf(value))
    }

    static func hhmm(from date: Date) -> String {
        let minute = QuietHoursWallClock.minute(of: date, in: QuietHoursWallClock.calendar)
        return String(format: "%02d:%02d", minute / 60, minute % 60)
    }

    private var connectionsCard: some View {
        settingsCard(title: "Connections", icon: "person.2.fill") {
            ConnectionSignalPreferencesView(session: session, accent: settingsAccent).id(session.sessionGeneration)
            ConnectionAutoAcceptSettingsView(session: session).id(session.sessionGeneration)
            Button {
                guard storyAudienceScope != nil else { return }
                settingsJump = SectionJump(destination: Self.storyAudienceAnchor)
            } label: {
                settingsLinkRow(icon: "person.2.circle", label: "Story audience & close friends",
                    caption: "Manage your circles and the default audience for new stories in Privacy & Security.",
                    value: "Privacy")
            }
            .buttonStyle(.plain)
            .disabled(storyAudienceScope == nil)
        }
    }

    // ── Privacy & Security ───────────────────────────────────

    private var privateAccountKey: PrivateAccountReadKey {
        let client = session.api
        let owns = prefs.viewer?.id == session.viewer?.id &&
            PulseWalletOperations.gatewayKey(client.baseURL) == PulseWalletOperations.gatewayKey(PulseEndpoints.gatewayURL)
        let scope = owns ? PulseProfileSignedScope(session.sessionGeneration, client, viewer: session.viewer?.id, subject: "private-account") : nil
        let intent = try? prefs.reviewedPrivateAccountIntent()
        return PrivateAccountReadKey(scope: scope, active: session.isForeground,
            available: intent != nil, pending: intent?.token,
            revision: prefs.settingsRevision, refresh: privateAccountRefresh)
    }

    private var privateAccountControl: some View {
        let ticket = privateAccountKey
        let intent = ticket.scope != nil ? (try? prefs.reviewedPrivateAccountIntent()) : nil
        let result = privateAccountRead.flatMap { $0.key == ticket ? $0.result : nil }
        let server: Bool? = if case .some(.confirmed(let value)) = result { value } else { nil }
        let status: String = switch result {
        case .some(.confirmed(true)): "Last confirmed by server: private."
        case .some(.confirmed(false)): "Last confirmed by server: public."
        case .some(.unavailable): "The server could not confirm your privacy status."
        case nil: "Privacy status is not yet confirmed."
        }
        let pending: String? = switch intent?.desired {
        case .some(true): "Switching to private is awaiting server confirmation."
        case .some(false): "Switching to public is awaiting server confirmation."
        case nil: nil
        }
        return VStack(alignment: .leading, spacing: 4) {
            toggleRow(icon: "lock", title: "Private account",
                description: "Hide profile details and discovery listing outside accepted connections. Basic chat identity stays visible. " +
                    ([pending, status].compactMap { $0 }.joined(separator: " ")),
                isOn: intent?.desired ?? server ?? false) { value in
                guard ticket == privateAccountKey, ticket.active, ticket.scope != nil, ticket.available else { return }
                privateAccountSaveFailed = !prefs.setPrivateAccount(value)
            }
            .disabled(!ticket.active || ticket.scope == nil || !ticket.available || (server == nil && intent?.desired == nil))
            if prefs.privateAccountSuperseded && intent?.desired == nil && ticket.scope != nil {
                Text("A newer privacy choice replaced your last change.").font(.caption).foregroundStyle(.secondary)
            }
            if privateAccountSaveFailed {
                Text("Could not save this privacy change. Please try again.").font(.caption).foregroundStyle(.red)
            }
            if ticket.scope != nil && ticket.active {
                Button("Check privacy status") { privateAccountRefresh = UUID() }
                    .font(.caption)
            }
        }
        .task(id: ticket) {
            guard ticket.active, ticket.scope != nil, ticket.available, ticket == privateAccountKey else { return }
            let client = session.api
            let snapshot = try? await client.privateAccountSnapshot()
            guard !Task.isCancelled, ticket == privateAccountKey,
                  PulseWalletOperations.gatewayKey(client.baseURL) == PulseWalletOperations.gatewayKey(PulseEndpoints.gatewayURL) else { return }
            if let snapshot, let value = snapshot.preferences?.privateAccount, let revision = snapshot.revision,
               revision >= (ticket.revision ?? -1) {
                privateAccountRead = (ticket, .confirmed(value))
            } else {
                privateAccountRead = (ticket, .unavailable)
            }
        }
        .onChange(of: ticket.scope) { _, _ in
            privateAccountRead = nil
            privateAccountSaveFailed = false
        }
        .onChange(of: ticket.active) { _, active in
            if !active { privateAccountRead = nil }
        }
    }

    private var storyAudiencePrivacyControl: some View {
        VStack(alignment: .leading, spacing: 4) {
            if let scope = storyAudienceScope, let presentation = audienceSettingsPresentation,
               presentation.scope == scope {
                AnuxeveCirclesPanel(session: session, owner: scope.owner,
                    openRequest: settingsJump?.destination == Self.storyAudienceAnchor ? settingsJump?.trigger : nil)
                    .id(presentation.identity)
            } else if settingsPhase == .active && session.isForeground {
                settingsRow(icon: "person.2.circle", label: "Story audience & close friends",
                            value: storyAudienceScope == nil ? "Sign in to manage" : "Checking connection")
            }
        }
        .id(Self.storyAudienceAnchor)
    }

    private var privacyCard: some View {
        settingsCard(title: "Privacy & Security", icon: "shield.checkerboard") {
            toggleRow(icon: "location", title: "Allow approximate location",
                description: "For individual chat pins. Anuxeve reads one position only when requested and never shares without confirmation.",
                isOn: locationSharingAllowed) {
                locationSharingSaveFailed = !ChatLocationPrivacy.setAllowed($0)
                locationSharingAllowed = ChatLocationPrivacy.allowed
            }
            if locationSharingSaveFailed {
                Text("Couldn’t change location sharing.").font(.footnote).foregroundStyle(.red)
            }
            settingsChoices("Availability", selection: Binding(
                get: { prefs.presenceMode },
                set: { prefs.setPresenceMode($0) }
            ), options: [
                ("available", "Available"), ("away", "Away"),
                ("dnd", "Do not disturb"), ("invisible", "Invisible")
            ], stacked: true)
            Text(prefs.presenceMode=="dnd" ? "Suppress incoming message alerts." : prefs.presenceMode=="invisible" ? "Hide last seen, online presence and typing." : prefs.presenceMode=="away" ? "Manually mark yourself away." : "Actual online presence depends on your connection and privacy.")
                .font(.caption).foregroundStyle(.secondary)
            privateAccountControl
            toggleRow(icon: "eye", title: "Last seen & online", description: "Let people see when you were last active or online.", isOn: prefs.lastSeenVisible) {
                prefs.setLastSeenVisible($0)
            }
            toggleRow(icon: "checkmark.circle", title: "Read receipts", description: "Show others when you've read their messages.", isOn: prefs.readReceipts) {
                prefs.setReadReceipts($0)
            }
            storyAudiencePrivacyControl
            // Section 9 item 3: story-specific read privacy - off means your
            // story views NEVER disclose to authors (lists, counts, receipts).
            toggleRow(icon: "eye.circle", title: "Story view receipts", description: "Share new views with story authors. Views you make while this is off aren't sent to authors.", isOn: prefs.storyViewReceipts) {
                prefs.setStoryViewReceipts($0)
            }
            toggleRow(icon: "pencil.line", title: "Typing indicator", description: "Show others when you're typing.", isOn: prefs.typingVisible) {
                prefs.setTypingVisible($0)
            }

            Divider().padding(.vertical, 4)

            // R10-b - biometric app lock (LAContext.deviceOwnerAuthentication).
            // Enabling runs ONE real evaluatePolicy confirmation first - a
            // device that cannot enforce the lock never keeps the toggle on.
            // The persisted value is only written on success, so a failure
            // leaves the toggle visually off (the honest revert) with the
            // reason surfaced through the session toast.
            toggleRow(icon: "faceid", title: "App lock", description: "Ask for Face ID, Touch ID or the passcode when returning to Pulse.", isOn: prefs.appLockEnabled) { newValue in
                Task { await self.confirmAppLock(newValue) }
            }
            Text("App lock guards this device only - it never syncs to your account.")
                .font(.system(size: 11.5))
                .foregroundStyle(PulseTheme.emberLabelInk(fallback: Color.white.opacity(0.55)))

            Divider().padding(.vertical, 4)

            Button {
                PulseHaptics.tap()
                blockedOpen = true
            } label: {
                settingsLinkRow(icon: "person.badge.minus", label: "Blocked accounts", caption: "Blocked accounts cannot message you in direct chats - the server enforces the boundary.", value: "Open")
            }
            .buttonStyle(.plain)
            .accessibilityLabel("Blocked accounts - open the blocked list")

            Text("These sync to your Pulse account and are enforced server-side - hidden last-seen also hides your online status, hidden typing ends the relay before it reaches anyone, and blocked accounts cannot DM you.")
                .font(.system(size: 11.5))
                .foregroundStyle(PulseTheme.emberLabelInk(fallback: Color.white.opacity(0.55)))
        }
    }

    // ── Real-time & Voice ────────────────────────────────────

    private var realtimeCard: some View {
        settingsCard(title: "Real-time & Voice", icon: "dot.radiowaves.left.and.right") {
            settingsRow(
                icon: "network",
                label: "Gateway",
                value: PulseEndpoints.configuredBase == nil ? "Not set - offline-first" : gatewayHost,
            )
            settingsRow(
                icon: "bolt",
                label: "Realtime socket",
                value: session.connected ? "Live" : (PulseEndpoints.socketURL == nil ? "Offline" : "Reconnecting"),
            )
            settingsRow(
                icon: "person.2",
                label: "People online now",
                value: "\(session.onlineUserIds.count)",
            )
            // R14 5-b - the Device network row (web RealtimeSection
            // navigator.onLine badge, settings-screen.tsx :1483-1492): the
            // honest NWPathMonitor verdict for THIS device.
            settingsRow(
                icon: networkMonitor.isOnline ? "wifi" : "wifi.slash",
                label: "Device network",
                value: networkMonitor.isOnline ? "Online" : "Offline",
            )
            VStack(alignment: .leading, spacing: 6) {
                Text("Server address")
                    .font(.system(size: 13, weight: .semibold))
                    .foregroundStyle(PulseTheme.emberLabelInk(fallback: Color.white.opacity(0.55)))
                TextField("https://your-pulse-server", text: $serverField)
                    .textFieldStyle(.roundedBorder)
                    .keyboardType(.URL)
                    .autocorrectionDisabled()
                    .textInputAutocapitalization(.never)
                    .font(.system(size: 14, design: .monospaced))
                Text("Paste the origin of your Pulse web server. Applied on next launch; Test probes it right away.")
                    .font(.system(size: 11.5))
                    .foregroundStyle(PulseTheme.emberLabelInk(fallback: Color.white.opacity(0.55)))
                HStack(spacing: 18) {
                    Button("Test") { probe(hostOverride: serverField) }
                        .font(.system(size: 14, weight: .semibold))
                        .foregroundStyle(PulseTheme.emberGlowTop)
                        .disabled(probing)
                    Button("Save") {
                        PulseEndpoints.configuredBase = serverField.isEmpty ? nil : serverField
                    }
                    .font(.system(size: 14, weight: .semibold))
                    .foregroundStyle(PulseTheme.emberGlowTop)
                    if PulseEndpoints.configuredBase != nil {
                        Button("Go offline", role: .destructive) {
                            PulseEndpoints.configuredBase = nil
                            serverField = ""
                        }
                        .font(.system(size: 14, weight: .semibold))
                    }
                    Spacer()
                }
            }
            .padding(.vertical, 4)
            Button {
                probe()
            } label: {
                HStack {
                    if probing {
                        ProgressView().controlSize(.small)
                    } else {
                        Image(systemName: "dot.radiowaves.left.and.right")
                            .font(.system(size: 15, weight: .medium))
                            .foregroundStyle(PulseTheme.emberGlowTop)
                    }
                    Text(probing ? "Probing gateway…" : "Check gateway now")
                        .font(.system(size: 14.5, weight: .semibold))
                        .foregroundStyle(PulseTheme.emberGlowTop)
                    Spacer()
                    if let probeResult {
                        switch probeResult {
                        case .ok:
                            Image(systemName: "checkmark.circle.fill")
                                .foregroundStyle(PulseTheme.emberOnline)
                        case .fail:
                            Image(systemName: "exclamationmark.triangle.fill")
                                .foregroundStyle(.orange)
                        }
                    }
                }
                .padding(.horizontal, 12)
                .frame(minHeight: 44)
                .contentShape(Rectangle())
            }
            .buttonStyle(.plain)
            .disabled(probing)

            if let probeResult {
                switch probeResult {
                case .ok(let detail):
                    settingsStatusNotice(detail, icon: "checkmark.circle", statusInk: PulseTheme.emberOnline)
                        .modifier(PulseBotanicalPanelChrome())
                case .fail(let detail):
                    settingsStatusNotice(detail, icon: "exclamationmark.triangle", statusInk: .orange)
                        .modifier(PulseBotanicalPanelChrome())
                }
            }

            settingsRow(
                icon: "mic",
                label: "Voice rooms",
                value: session.voiceRooms == nil ? "Idle" : "Ready",
            )
            Text("Studio capture with echo cancellation, noise suppression and auto gain. Quality presets are not configurable yet.")
                .font(.system(size: 11.5))
                .foregroundStyle(PulseTheme.emberLabelInk(fallback: Color.white.opacity(0.55)))
        }
    }

    // ── Accessibility ────────────────────────────────────────

    private var accessibilityCard: some View {
        settingsCard(title: "Accessibility", icon: "accessibility") {
            settingsReadingPreview
            SettingsVoiceControlGuide(accent: settingsAccent)
            settingsChoices("Minimum text size",selection:Binding(
                get:{prefs.textSizeFloor.rawValue},
                set:{if let floor=PulseTextSizeFloor(rawValue:$0){prefs.setTextSizeFloor(floor)}}
            ),options:[("system","System"),("larger","Larger"),("largest","Largest")])
            Text("Larger iOS system text still takes priority.").font(.caption).foregroundStyle(.secondary)
            if systemContrast == .increased {
                settingsRow(icon:"circle.lefthalf.filled",label:"Contrast",value:"iOS Increase Contrast")
            }else{
                toggleRow(icon:"circle.lefthalf.filled",title:"Increase contrast",
                    description:"Stronger text, boundaries, and solid backgrounds on supported surfaces.",
                    isOn:prefs.raisedContrast){prefs.setRaisedContrast($0)}
            }
            settingsChoices("Magic Gesture sensitivity",selection:$magicSensitivity,
                options:[("light","Light"),("standard","Standard"),("firm","Firm")])
            Text("Changes swipe and shake strength only. Tap and microphone behavior stay the same.")
                .font(.caption).foregroundStyle(.secondary)
            SettingsMagicRevealPractice(swipe: swipeReveal, shake: showShakeReveal, blow: showBlowReveal,
                                        strength: magicSensitivity, accent: settingsAccent)
            toggleRow(icon: "accessibility", title: "Reduced motion", description: "Calm the interface - instant transitions, no ambient particles or message effects.", isOn: prefs.reducedMotion) {
                prefs.setReducedMotion($0)
            }
            settingsRow(
                icon: "desktopcomputer",
                label: "System preference",
                value: systemReduceMotion ? "Reduce" : "Full",
            )
            Text(systemReduceMotion
                ? "Your OS asks apps to reduce motion - motion is reduced regardless of the toggle."
                : "When the OS Reduce Motion setting is on, motion is reduced regardless of the toggle above.")
                .font(.system(size: 11.5))
                .foregroundStyle(PulseTheme.emberLabelInk(fallback: Color.white.opacity(0.55)))
            toggleRow(icon: "iphone.radiowaves.left.and.right", title: "Haptics", description: "Vibration on taps, sends and incoming alerts.", isOn: prefs.hapticsOn) {
                prefs.setHapticsOn($0)
            }
        }
    }

    private var settingsReadingPreview: some View {
        let contrast = systemContrast == .increased ? "iOS increased contrast" :
            settingsRaisedContrast ? "Anuxeve increased contrast" : "Standard contrast"
        return VStack(alignment: .leading, spacing: 6) {
            Text("Reading preview")
                .font(.caption.weight(.semibold)).foregroundStyle(settingsCaptionInk)
                .accessibilityAddTraits(.isHeader)
            Text("A moment to read").font(.headline).foregroundStyle(.white)
            Text("This sample uses your current text size and contrast. It isn’t a message.")
                .font(.body).foregroundStyle(.white).fixedSize(horizontal: false, vertical: true)
            Text(dynamicTypeSize.isAccessibilitySize ? "Accessibility text size" : "Current app text size")
                .font(.footnote).foregroundStyle(settingsCaptionInk)
            Text(contrast).font(.footnote).foregroundStyle(settingsCaptionInk)
        }
        .padding(12)
        .frame(maxWidth: .infinity, alignment: .leading)
        .background(cardPanel)
        .accessibilityElement(children: .contain)
    }

    // ── Data & Storage ───────────────────────────────────────

    /// R5-A Item 4 - the viewer's live footprint (web StatTile row parity:
    /// messages / photos / voice notes / chats / groups / days active).
    /// Signed-out renders the honest notice; a failed fetch shows Try again.
    private func loadFootprintStats() {
        footprintTask?.cancel()
        footprintGate.invalidate()
        footprintStats = nil; footprintLoading = false; footprintFailed = false
        guard let owner = footprintOwner else { return }
        footprintGate.bind(owner)
        guard let ticket = footprintGate.begin(current: owner) else { return }
        let api = session.api, accountStore = session.store
        footprintLoading = true
        footprintTask = Task {
            defer {
                if footprintGate.active == ticket {
                    footprintGate.finish(ticket)
                    footprintLoading = false
                    footprintTask = nil
                }
            }
            guard !Task.isCancelled, footprintGate.accepts(ticket, current: footprintOwner),
                  session.ownsSignedRoomRead(api, generation: owner.session, store: accountStore) else { return }
            do {
                let stats = try await api.userStats(owner.userId)
                guard !Task.isCancelled, footprintGate.accepts(ticket, current: footprintOwner),
                  session.ownsSignedRoomRead(api, generation: owner.session, store: accountStore) else { return }
                footprintStats = stats
            } catch {
                guard !Task.isCancelled, footprintGate.accepts(ticket, current: footprintOwner),
                  session.ownsSignedRoomRead(api, generation: owner.session, store: accountStore) else { return }
                footprintFailed = true
            }
        }
    }

    /// Web StatTile twin: icon over the value over the label.
    private func footprintTile(icon: String, value: Int?, label: String) -> some View {
        let valueLabel = value.map { String($0) } ?? "Unavailable"
        return VStack(spacing: 3) {
            Image(systemName: icon)
                .font(.system(size: 13, weight: .medium))
                .foregroundStyle(PulseTheme.emberGlowTop)
            Text(valueLabel)
                .font(.system(size: 17, weight: .black, design: .rounded))
                .monospacedDigit()
                .foregroundStyle(PulseTheme.titleOnPanel)
                .lineLimit(1)
                .minimumScaleFactor(0.7)
            Text(label)
                .font(.system(size: 10, weight: .medium))
                .foregroundStyle(PulseTheme.emberLabelInk(fallback: Color.white.opacity(0.55)))
                .lineLimit(1)
                .minimumScaleFactor(0.8)
        }
        .frame(maxWidth: .infinity, minHeight: 74)
        .background(
            RoundedRectangle(cornerRadius: 14, style: .continuous)
                .fill(Color.white.opacity(0.05)),
        )
        .accessibilityElement(children: .ignore)
        .accessibilityLabel("\(label): \(valueLabel)")
    }

    @ViewBuilder
    private var footprintSection: some View {
        HStack(spacing: 10) {
            emberTileIcon("chart.bar.xaxis")
            VStack(alignment: .leading, spacing: 0) {
                Text("Your footprint")
                    .font(.system(size: 14.5, weight: .semibold))
                    .foregroundStyle(.white)
                Text("Straight from the Pulse database.")
                    .font(.system(size: 11.5))
                    .foregroundStyle(PulseTheme.emberLabelInk(fallback: Color.white.opacity(0.55)))
            }
            Spacer()
            Button {
                PulseHaptics.tap()
                loadFootprintStats()
            } label: {
                Image(systemName: "arrow.clockwise")
                    .font(.system(size: 13, weight: .semibold))
                    .foregroundStyle(PulseTheme.emberLabelInk(fallback: Color.white.opacity(0.55)))
                    .rotationEffect(.degrees(footprintLoading && !systemReduceMotion ? 360 : 0))
                    .animation(systemReduceMotion ? nil : footprintLoading ? .linear(duration: 0.9).repeatForever(autoreverses: false) : .default, value: footprintLoading)
                    .frame(width: 44, height: 44)
                    .contentShape(Rectangle())
            }
            .buttonStyle(.plain)
            .accessibilityLabel("Refresh stats")
        }

        if session.viewer == nil && prefs.viewer == nil {
            Text("Sign in to see your stats.")
                .font(.system(size: 13))
                .foregroundStyle(PulseTheme.emberLabelInk(fallback: Color.white.opacity(0.55)))
        } else if footprintLoading && footprintStats == nil {
            // Loading - six honest placeholder tiles (web Skeleton grid).
            HStack(spacing: 0) {
                ProgressView()
                    .controlSize(.small)
                    .frame(maxWidth: .infinity)
                Text("Counting your messages, photos, voice notes, chats, groups and days…")
                    .font(.system(size: 11.5))
                    .foregroundStyle(PulseTheme.emberLabelInk(fallback: Color.white.opacity(0.55)))
                    .frame(maxWidth: .infinity, alignment: .leading)
            }
        } else if footprintFailed && footprintStats == nil {
            VStack(alignment: .leading, spacing: 6) {
                Text("Couldn't load your stats.")
                    .font(.system(size: 13))
                    .foregroundStyle(PulseTheme.emberLabelInk(fallback: Color.white.opacity(0.55)))
                Button {
                    loadFootprintStats()
                } label: {
                    Label("Try again", systemImage: "arrow.clockwise")
                        .font(.system(size: 12.5, weight: .semibold))
                }
                .buttonStyle(.bordered)
                .controlSize(.small)
            }
        } else if let stats = footprintStats {
            LazyVGrid(columns: Array(repeating: GridItem(.flexible(), spacing: 8), count: 3), spacing: 8) {
                footprintTile(icon: "text.bubble", value: stats.messages, label: "Messages sent")
                footprintTile(icon: "photo", value: stats.photos, label: "Photos")
                footprintTile(icon: "mic.fill", value: stats.voiceNotes, label: "Voice notes")
                footprintTile(icon: "person.fill", value: stats.chats, label: "Chats")
                footprintTile(icon: "person.2.fill", value: stats.groups, label: "Groups")
                footprintTile(icon: "calendar", value: stats.days, label: "Days since joining")
            }
        }
    }

    private var dataCard: some View {
        settingsCard(title: "Data & Storage", icon: "externaldrive.fill") {
            if let owner = session.viewer?.id {
                PulseDeviceBackupOptions(prefs: prefs, session: session, owner: owner).id(session.sessionGeneration)
            }
            Divider().padding(.vertical, 4)
            PulseCacheManagement().id(session.sessionGeneration)
            settingsChoices("Photos you send",selection:Binding(
                get:{prefs.chatPhotoQuality.rawValue},
                set:{if let quality=ChatPhotoQuality(rawValue:$0){prefs.setChatPhotoQuality(quality)}}
            ),options:[("saver","Data saver"),("balanced","Balanced"),("detail","More detail")])
            Text("Affects ordinary photos you send, not GIFs or documents.").font(.caption).foregroundStyle(.secondary)
            let quality = prefs.chatPhotoQuality
            Text("Longest edge: up to \(Int(quality.maxEdge)) px").font(.footnote)
            Text("JPEG quality setting: \(Int((quality.compression * 100).rounded()))%")
                .font(.caption).foregroundStyle(.secondary)
            PhotoEncodingRuler(edge: quality.maxEdge, reference: max(ChatPhotoQuality.detail.maxEdge, ChatPhotoQuality.balanced.maxEdge),
                               ink: settingsAccent)
                .frame(height: 20).accessibilityHidden(true)
            SettingsPhotoQualityComparison(saved: quality).id("\(session.sessionGeneration):\(quality.rawValue)")
            settingsChoices("Automatically load chat photos",selection:Binding(
                get:{prefs.chatPhotoPolicy.rawValue},
                set:{if let policy=ChatPhotoPolicy(rawValue:$0){prefs.setChatPhotoPolicy(policy)}}
            ),options:[("any","Any network"),("unmetered","Unmetered"),("manual","Manually")])
            Text("Applies to full-size chat photos on this device. With Unmetered, loading on another network requires an explicit tap. GIFs, files, and view-once media always need a tap.")
                .font(.caption).foregroundStyle(.secondary)
            let behavior: String = switch prefs.chatPhotoPolicy {
            case .any: "Eligible photos can load without a tap on any connection."
            case .manual: "Automatic loading is off. Tap an individual photo to load it."
            case .unmetered:
                effectivePhotoSettings.policy == .unmetered && effectivePhotoSettings.path.eligible
                    ? "Unmetered connection detected. Eligible photos can load automatically."
                    : "No unmetered connection confirmed. Tap to load an individual photo."
            }
            Text(behavior).font(.caption).foregroundStyle(.secondary)
            // R5-A Item 4 - the footprint tiles sit ABOVE the SQLite line
            // (web order: "Your footprint" section, then the local-data rows).
            footprintSection

            Divider().padding(.vertical, 2)

            settingsRow(
                icon: "cylinder",
                label: "Local database",
                value: footprintText,
            )
            Text("The offline store (GRDB/SQLite) keeps conversations, drafts, the outbox, call history and stories readable without a network.")
                .font(.system(size: 11.5))
                .foregroundStyle(PulseTheme.emberLabelInk(fallback: Color.white.opacity(0.55)))

            Divider().padding(.vertical, 4)

            if let localStorageError {
                settingsStatusNotice(localStorageError, icon: "exclamationmark.triangle", statusInk: .orange)
                    .modifier(PulseBotanicalPanelChrome())
            }
            Button {
                PulseHaptics.tap()
                draftsOutboxOpen = true
            } label: {
                actionRow(icon: "doc.text", title: "Clear drafts", caption: localStorageError != nil ? "Open the manager to retry loading drafts." : (draftCount > 0 ? "\(draftCount) saved on this device - review before clearing." : "Empty - nothing to clear."), actionLabel: "Review", disabled: draftCount == 0 && localStorageError == nil)
            }
            .buttonStyle(.plain)
            .disabled(draftCount == 0 && localStorageError == nil)

            Button {
                PulseHaptics.tap()
                draftsOutboxOpen = true
            } label: {
                actionRow(icon: "cloud.slash", title: "Discard offline queue", caption: localStorageError != nil ? "Open the manager to retry loading saved sends." : (queuedCount > 0 ? "\(queuedCount) retained - review before discarding. An in-flight send may still arrive." : "Empty - nothing queued right now."), actionLabel: "Review", disabled: queuedCount == 0 && localStorageError == nil)
            }
            .buttonStyle(.plain)
            .disabled(queuedCount == 0 && localStorageError == nil)

            settingsRow(icon: "arrow.triangle.2.circlepath", label: "Updates", value: "App Store pipeline")
            Text("iOS updates ship through the App Store pipeline - in-place live updates are the Android build's superpower. This screen always shows the exact installed version below.")
                .font(.system(size: 11.5))
                .foregroundStyle(PulseTheme.emberLabelInk(fallback: Color.white.opacity(0.55)))

            // R14 5-b - the Hub link row (web "Explore" group,
            // settings-screen.tsx :1676-1686). Dismisses this sheet and
            // selects the Hub tab through the RootView handoff.
            if let onOpenHub {
                Divider().padding(.vertical, 4)
                Button {
                    PulseHaptics.tap()
                    onOpenHub()
                } label: {
                    settingsLinkRow(
                        icon: "info.circle",
                        label: "The Hub",
                        caption: "Wallet · Tasks · Market · Swap · Apps · Logs",
                        value: "Open",
                    )
                }
                .buttonStyle(.plain)
                .accessibilityLabel("The Hub - open the hub tab")
            }
        }
    }

    private var footprintText: String {
        guard let bytes = footprintBytes else { return "-" }
        let formatter = ByteCountFormatter()
        formatter.countStyle = .file
        return formatter.string(fromByteCount: bytes)
    }

    // ── About ────────────────────────────────────────────────

    private var supportCard: some View {
        settingsCard(title: "Support", icon: "questionmark.circle") {
            AnuxeveOfflineHelpCenter()
            if let owner = session.viewer?.id {
                let gateway = session.api.baseURL
                let epoch = session.sessionGeneration
                AnuxeveLegalLinks(gateway: gateway.absoluteString, isCurrent: {
                    settingsPhase == .active && session.ready && session.viewer?.id == owner &&
                     session.sessionGeneration == epoch && session.api.baseURL == gateway
                }).id("support-policy:\(epoch):\(gateway)")
                AnuxeveSupportPanel(session: session).id("\(session.sessionGeneration):\(session.api.baseURL)")
            } else {
                Text("Sign in to contact support or report an issue.").font(.footnote).foregroundStyle(.secondary)
            }
        }
    }

    private var aboutCard: some View {
        settingsCard(title: "About", icon: "app.badge.fill") {
            // R14 5-b - the identity card (web AboutSection glass-deep card:
            // gradient logo tile + wordmark + tagline + version badge).
            HStack(spacing: 12) {
                Image(systemName: "sparkles")
                    .font(.system(size: 20))
                    .foregroundStyle(.white)
                    .frame(width: 44, height: 44)
                    .background(
                        RoundedRectangle(cornerRadius: 14, style: .continuous)
                            .fill(PulseTheme.emberSignalGradient),
                    )
                    .shadow(color: PulseTheme.emberGlowBottom.opacity(0.25), radius: 6, y: 3)
                VStack(alignment: .leading, spacing: 1) {
                    Text("Pulse")
                        .font(.system(size: 15, weight: .bold))
                        .foregroundStyle(.white)
                    Text("Real-time chat with a built-in economy")
                        .font(.system(size: 12))
                        .foregroundStyle(PulseTheme.emberLabelInk(fallback: Color.white.opacity(0.55)))
                        .lineLimit(2)
                }
                Spacer()
                Text("v\(version)")
                    .font(.system(size: 10.5, weight: .bold))
                    .foregroundStyle(PulseTheme.emberGlowTop)
                    .padding(.horizontal, 8)
                    .padding(.vertical, 3)
                    .background(Capsule().fill(PulseTheme.emberGlowTop.opacity(0.12)))
            }
            .padding(.vertical, 2)
            .accessibilityElement(children: .combine)

            AnuxeveLegalLinks(gateway: session.api.baseURL.absoluteString)
            settingsRow(icon: "number", label: "Version", value: "\(version) (\(build))")
            settingsRow(icon: "ship", label: "Platform", value: "iOS · native Swift")
            settingsRow(icon: "gearshape.2", label: "Bundle", value: "app.pulse.chat")
            // R14 5-b - the missing web About rows (settings-screen.tsx
            // :1712-1726): the realtime transport + the data layer.
            settingsRow(
                icon: "command",
                label: "Realtime",
                value: session.connected ? "socket.io relay · live" : "socket.io relay",
            )
            settingsRow(icon: "cylinder", label: "Data", value: "Prisma ORM + SQLite, zero mock data")

            // R14 5-b - the GitHub repository link (web AboutSection Project
            // group) - opens the real repo in Safari.
            Button {
                PulseHaptics.tap()
                if let url = URL(string: Self.githubURL) {
                    UIApplication.shared.open(url)
                }
            } label: {
                settingsLinkRow(
                    icon: "link",
                    label: "GitHub repository",
                    caption: "GrapseeAgency/the-mystrious-chat-app",
                    value: "Open",
                )
            }
            .buttonStyle(.plain)
            .accessibilityLabel("GitHub repository - opens in Safari")

            // R14 5-b - the web footer (heart + wordmark + live-sync line).
            VStack(spacing: 4) {
                Image(systemName: "heart.fill")
                    .font(.system(size: 13))
                    .foregroundStyle(PulseTheme.emberOnline)
                Text("Made with Pulse")
                    .font(.system(size: 13, weight: .semibold))
                    .foregroundStyle(.white)
                Text("Version \(version) · chats, hub economy and settings sync live")
                    .font(.system(size: 11))
                    .foregroundStyle(PulseTheme.emberLabelInk(fallback: Color.white.opacity(0.55)))
                    .multilineTextAlignment(.center)
            }
            .frame(maxWidth: .infinity)
            .padding(.top, 6)
            .accessibilityElement(children: .combine)
        }
    }

    /// R14 5-b - the shared repo URL (web GITHUB_URL verbatim).
    static let githubURL = "https://github.com/GrapseeAgency/the-mystrious-chat-app"

    // ── primitives ───────────────────────────────────────────

    private func filterLabel(_ filter: PulsePrefs.ChatsFilter) -> String {
        switch filter {
        case .all: return "All"
        case .unread: return "Unread"
        case .groups: return "Groups"
        }
    }

    private func settingsCard<Content: View>(
        title: String,
        icon _: String,
        @ViewBuilder content: () -> Content,
    ) -> some View {
        VStack(alignment: .leading, spacing: 8) {
            HStack(spacing: 8) {
                Text(title)
                    .font(.headline)
                    .foregroundStyle(softSettings ? PulseSoftSurface.ink : .white)
                    .fixedSize(horizontal: false, vertical: true)
                    .accessibilityAddTraits(.isHeader)
                Spacer(minLength: 6)
                if !settingsStackValues {
                    SettingsSectionTrace(trigger: settingsJump?.destination == title ? settingsJump?.trigger : nil,
                                         allowed: mayAnimateSection,
                                         gentle: settingsIntensity == .gentle, ink: settingsAccent)
                        .frame(width: 33, height: 12)
                        .accessibilityHidden(true)
                }
            }
            .padding(.horizontal, 6)
            VStack(alignment: .leading, spacing: 8) {
                content()
            }
            .padding(14)
            .frame(maxWidth: .infinity, alignment: .leading)
            .background(cardPanel)
        }
        .frame(maxWidth: .infinity, alignment: .leading)
        .accessibilityElement(children: .contain)
        .id(title)
    }

    @ViewBuilder
    private var settingsSyncNotice: some View {
        if let note = prefs.lastSyncNote {
            VStack(alignment: .leading, spacing: 4) {
                settingsStatusNotice(note, icon: "icloud.slash", statusInk: .orange)
                Button { prefs.retryPendingSettings() } label: {
                    Label("Retry unconfirmed settings", systemImage: "arrow.clockwise")
                        .font(.footnote.weight(.semibold))
                        .frame(minHeight: 44, alignment: .leading)
                        .contentShape(Rectangle())
                }
            }
            .frame(maxWidth: .infinity, alignment: .leading)
            .modifier(PulseBotanicalPanelChrome())
        }
    }

    private func settingsStatusNotice(_ message: String, icon: String, statusInk: Color) -> some View {
        Label {
            Text(message)
                .foregroundStyle(PulseTheme.emberLabelInk(fallback: Color.white.opacity(0.72)))
                .fixedSize(horizontal: false, vertical: true)
        } icon: {
            Image(systemName: icon).foregroundStyle(statusInk).accessibilityHidden(true)
        }
        .font(.footnote)
        .frame(maxWidth: .infinity, alignment: .leading)
    }

    /// App settings share one glyph role across all nested sections.
    private func emberTileIcon(_ name: String) -> some View {
        let shape = RoundedRectangle(cornerRadius: 11, style: .continuous)
        let facet = softSettings ? PulseSoftSurface.accent : seasonal ? settingsAccent : Color.white.opacity(0.80)
        return Image(systemName: name)
            .font(.system(size: 15, weight: .medium))
            .foregroundStyle(facet)
            .frame(width: 34, height: 34)
            .background(softSettings ? PulseSoftSurface.control : facet.opacity(0.12), in: shape)
            .overlay {
                if settingsRaisedContrast || systemContrast == .increased {
                    shape.strokeBorder(softSettings ? PulseSoftSurface.strongStroke : facet.opacity(0.75))
                }
            }
            .accessibilityHidden(true)
    }

    private var settingsCaptionInk: Color {
        if softSettings {
            return settingsRaisedContrast ? PulseSoftSurface.ink : PulseSoftSurface.quiet
        }
        return settingsRaisedContrast ? Color.white.opacity(0.90) : PulseTheme.emberLabelInk(fallback: Color.white.opacity(0.55))
    }

    private var cardPanel: some View {
        let shape = RoundedRectangle(cornerRadius: 20, style: .continuous)
        let stronger = settingsRaisedContrast || systemContrast == .increased
        let fill = softSettings ? PulseSoftSurface.panel : stronger
            ? (seasonal ? PulseContrast.material(PulseTheme.emberChrome) : Color(red: 0.12, green: 0.12, blue: 0.14))
            : (seasonal ? PulseTheme.emberChrome.opacity(0.88) : Color.white.opacity(0.05))
        let border = softSettings ? (stronger ? PulseSoftSurface.strongStroke : .clear)
            : stronger ? Color.white.opacity(0.58) : (seasonal ? PulseTheme.hairlinePanel : .clear)
        return shape.fill(fill)
            .overlay(shape.strokeBorder(border, lineWidth: stronger ? 1.5 : 1).allowsHitTesting(false))
    }

    private func settingsChoices<Value: Hashable>(
        _ title: String,
        selection: Binding<Value>,
        options: [(Value, String)],
        stacked: Bool = false
    ) -> some View {
        let useColumn = stacked || dynamicTypeSize >= .xxxLarge
        let layout = useColumn
            ? AnyLayout(VStackLayout(alignment: .leading, spacing: 4))
            : AnyLayout(HStackLayout(spacing: 4))
        return VStack(alignment: .leading, spacing: 6) {
            Text(title)
                .font(.subheadline.weight(.semibold))
                .foregroundStyle(PulseTheme.emberLabelInk(fallback: Color.white.opacity(0.72)))
                .accessibilityAddTraits(.isHeader)
            layout {
                ForEach(options.indices, id: \.self) { index in
                    let (value, label) = options[index]
                    let active = selection.wrappedValue == value
                    let shape = RoundedRectangle(cornerRadius: 12, style: .continuous)
                    Button {
                        if !active { selection.wrappedValue = value }
                    } label: {
                        HStack(spacing: 5) {
                            Text(label)
                                .font(.subheadline.weight(active ? .semibold : .regular))
                                .fixedSize(horizontal: false, vertical: true)
                            if useColumn {
                                Spacer(minLength: 4)
                                if active {
                                    Image(systemName: "checkmark")
                                        .foregroundStyle(settingsAccent)
                                        .accessibilityHidden(true)
                                }
                            }
                        }
                        .foregroundStyle(PulseTheme.emberLabelInk(fallback: .white))
                        .frame(maxWidth: .infinity, minHeight: 44)
                        .padding(.horizontal, 6)
                        .background(shape.fill(active ? settingsAccent.opacity(0.16) : Color.clear))
                        .overlay(shape.strokeBorder(
                            active ? (settingsRaisedContrast ? Color.white : settingsAccent.opacity(0.56)) : .clear,
                            lineWidth: settingsRaisedContrast ? 1.5 : 1
                        ).allowsHitTesting(false))
                        .contentShape(shape)
                    }
                    .buttonStyle(.plain)
                    .accessibilityAddTraits(active ? .isSelected : [])
                }
            }
            .padding(4)
            .background(RoundedRectangle(cornerRadius: 16).fill(seasonal ? PulseTheme.emberChrome : Color.white.opacity(0.07)))
        }
        .padding(.vertical, 4)
    }

    private var settingsStackValues: Bool { dynamicTypeSize >= .xxxLarge }

    private var settingsValueLayout: AnyLayout {
        if settingsStackValues {
            return AnyLayout(VStackLayout(alignment: .leading, spacing: 4))
        }
        return AnyLayout(HStackLayout(spacing: 8))
    }

    private func settingsRow(icon: String, label: String, value: String) -> some View {
        HStack(alignment: settingsStackValues ? .top : .center, spacing: 10) {
            emberTileIcon(icon)
            settingsValueLayout {
                Text(label)
                    .font(.subheadline.weight(.medium))
                    .foregroundStyle(.white)
                    .frame(maxWidth: .infinity, alignment: .leading)
                Text(value)
                    .font(.footnote.weight(.semibold))
                    .foregroundStyle(settingsCaptionInk)
                    .lineLimit(settingsStackValues ? nil : 2)
                    .truncationMode(.middle)
            }
        }
        .frame(minHeight: 44)
        .contentShape(Rectangle())
        .accessibilityElement(children: .ignore)
        .accessibilityLabel(label)
        .accessibilityValue(value)
    }

    /// Row with caption under the label; a large-text stack keeps the
    /// current value readable without reducing the whole-row tap target.
    private func settingsLinkRow(icon: String, label: String, caption: String, value: String) -> some View {
        HStack(alignment: settingsStackValues ? .top : .center, spacing: 10) {
            emberTileIcon(icon)
            settingsValueLayout {
                VStack(alignment: .leading, spacing: 2) {
                    Text(label)
                        .font(.subheadline.weight(.medium))
                        .foregroundStyle(.white)
                    Text(caption)
                        .font(.caption)
                        .foregroundStyle(settingsCaptionInk)
                        .multilineTextAlignment(.leading)
                }
                .frame(maxWidth: .infinity, alignment: .leading)
                Text(value)
                    .font(.footnote.weight(.semibold))
                    .foregroundStyle(seasonal ? settingsAccent : Color.white.opacity(0.55))
            }
            Image(systemName: "chevron.right")
                .font(.footnote.weight(.semibold))
                .foregroundStyle(PulseTheme.emberLabelInk(fallback: Color.white.opacity(0.30)))
                .accessibilityHidden(true)
        }
        .frame(minHeight: 44)
        .contentShape(Rectangle())
        .accessibilityElement(children: .ignore)
        .accessibilityLabel(label)
        .accessibilityHint(caption)
        .accessibilityValue(value)
    }

    private func toggleRow(
        icon: String,
        title: String,
        description: String,
        isOn: Bool,
        onChange: @escaping (Bool) -> Void,
    ) -> some View {
        HStack(alignment: settingsStackValues ? .top : .center, spacing: 10) {
            emberTileIcon(icon)
            settingsValueLayout {
                VStack(alignment: .leading, spacing: 2) {
                    Text(title).font(.subheadline.weight(.medium)).foregroundStyle(.white)
                    Text(description).font(.caption).foregroundStyle(settingsCaptionInk)
                        .multilineTextAlignment(.leading)
                }
                .frame(maxWidth: .infinity, alignment: .leading)
                .accessibilityHidden(true)
                Toggle(title, isOn: Binding(get: { isOn }, set: { newValue in
                    PulseHaptics.tap()
                    onChange(newValue)
                }))
                .labelsHidden()
                .toggleStyle(SettingsJewelToggleStyle(accent: settingsAccent))
                .fixedSize()
                .accessibilityHint(description)
            }
        }
        .frame(minHeight: 44)
    }

    private func actionRow(icon: String, title: String, caption: String, actionLabel: String, disabled: Bool) -> some View {
        HStack(alignment: settingsStackValues ? .top : .center, spacing: 10) {
            emberTileIcon(icon)
            settingsValueLayout {
                VStack(alignment: .leading, spacing: 2) {
                    Text(title).font(.subheadline.weight(.medium)).foregroundStyle(.white)
                    Text(caption).font(.caption).foregroundStyle(settingsCaptionInk)
                        .multilineTextAlignment(.leading)
                }
                .frame(maxWidth: .infinity, alignment: .leading)
                Text(actionLabel)
                    .font(.footnote.weight(.semibold))
                    .foregroundStyle(disabled ? settingsCaptionInk : (settingsRaisedContrast ? Color.white : PulseTheme.emberGlowTop))
                    .padding(.horizontal, 12)
                    .frame(minHeight: 32)
                    .background(Capsule().fill(PulseTheme.emberGlowTop.opacity(disabled ? 0.04 : 0.10)))
            }
        }
        .frame(minHeight: 44)
        .contentShape(Rectangle())
        .accessibilityElement(children: .combine)
        .accessibilityLabel("\(title), \(actionLabel)")
        .accessibilityHint(caption)
    }

    // ── actions ──────────────────────────────────────────────

    private func refreshLocalCounts() {
        guard let store = session.store else {
            draftCount = 0; queuedCount = 0; footprintBytes = nil
            localStorageError = "Local storage is unavailable for this session."
            return
        }
        do {
            let drafts = try store.allDraftRows().count
            let queue = try store.countOutbox()
            draftCount = drafts
            queuedCount = queue
            localStorageError = nil
        } catch { localStorageError = "Local storage couldn't be read. The queue is not known to be empty." }
        footprintBytes = Self.databaseFootprint(path: store.storageIdentity)
    }

    /// The active account/gateway database and its WAL/SHM, not the retired
    /// Documents/pulse.sqlite that belonged to the pre-isolation cache.
    static func databaseFootprint(path: String) -> Int64? {
        guard !path.hasPrefix("memory:") else { return nil }
        var total: Int64 = 0
        var found = false
        for suffix in ["", "-wal", "-shm"] {
            guard let attrs = try? FileManager.default.attributesOfItem(atPath: path + suffix),
                  let size = attrs[.size] as? Int64 else { continue }
            found = true
            total += size
        }
        return found ? total : nil
    }

    private func probe(hostOverride: String? = nil) {
        guard !probing else { return }
        probing = true
        probeResult = nil
        Task {
            let started = Date()
            // The probe must honor the FIELD, not the frozen session base -
            // build a throwaway client against the candidate origin.
            let target: String
            if let hostOverride, !hostOverride.isEmpty {
                target = hostOverride.trimmingCharacters(in: .whitespacesAndNewlines)
            } else {
                target = PulseEndpoints.gatewayURL.absoluteString
            }
            let candidate = PulseAPIClient(baseURL: URL(string: target) ?? PulseEndpoints.gatewayURL)
            do {
                _ = try await candidate.users()
                let ms = Int(Date().timeIntervalSince(started) * 1000)
                withAnimation { probeResult = .ok("Reachable - identities endpoint answered in \(ms) ms.") }
            } catch {
                withAnimation {
                    probeResult = .fail("No answer - the offline-first store keeps your chats readable meanwhile.")
                }
            }
            probing = false
        }
    }
}

// ── R14 5-b - the Device network verdict (web navigator.onLine parity) ──

/// NWPathMonitor-backed online/offline truth for the Real-time card's
/// "Device network" row (web RealtimeSection :1483-1492). The outbox
/// engine runs its own private monitor for the flush trigger - this one is
/// the UI mirror, evaluated on the main actor.
@MainActor
final class PulseNetworkMonitor: ObservableObject {
    @Published private(set) var isOnline = true
    private let monitor = NWPathMonitor()

    init() {
        monitor.pathUpdateHandler = { [weak self] path in
            let satisfied = path.status == .satisfied
            Task { @MainActor in
                self?.isOnline = satisfied
            }
        }
        monitor.start(queue: DispatchQueue(label: "app.pulse.chat.network-monitor"))
    }

    deinit {
        monitor.cancel()
    }
}

@MainActor
private struct AnuxeveReviewedSignIns: View {
    @ObservedObject var session: PulseSession
    let bulkReview: String?
    let onChanged: () -> Void
    @Environment(\.scenePhase) private var phase
    @State private var open = false
    @State private var page: AnuxeveSignIns?
    @State private var pageUntil: ContinuousClock.Instant?
    @State private var cursor: String?
    @State private var previous: [String?] = []
    @State private var attempt = UUID()
    @State private var loading = false
    @State private var revoking = false
    @State private var picked: AnuxeveSignIn?
    @State private var alert = false
    @State private var notice: String?
    @State private var error: String?
    @State private var mutation: Task<Void,Never>?
    @State private var mutationID: UUID?

    private var scope: PulseProfileSignedScope? {
        guard phase == .active, session.isForeground, session.ready, let owner = session.viewer?.id else { return nil }
        return PulseProfileSignedScope(session.sessionGeneration,session.api,viewer:owner,subject:owner)
    }
    private struct PageRequest: Equatable {
        let open: Bool
        let scope: PulseProfileSignedScope?
        let cursor: String?
        let generation: UUID
        let bulkReview: String?
        let revoking: Bool
    }
    private var request: PageRequest {
        PageRequest(open:open,scope:scope,cursor:cursor,generation:attempt,bulkReview:bulkReview,revoking:revoking)
    }
    private var ready: Bool { !loading && !revoking }
    private var freshPage: AnuxeveSignIns? {
        guard open, scope != nil, let pageUntil, pageUntil > ContinuousClock().now else { return nil }
        return page
    }

    var body: some View {
        VStack(alignment:.leading,spacing:10) {
            Button(open ? "Hide individual sign-ins" : "Review individual sign-ins") {
                open.toggle()
                if !open { firstPage(); notice=nil; error=nil }
            }.disabled(revoking || scope == nil)
            if open {
                if loading || revoking { ProgressView(revoking ? "Revoking reviewed sign-in…" : "Loading sign-ins…") }
                if let error {
                    Text(error).font(.caption).foregroundStyle(.red)
                    Button("Refresh sign-ins"){attempt=UUID()}.disabled(!ready)
                    if cursor != nil { Button("Back to first page"){firstPage()}.disabled(!ready) }
                }
                if let notice{Text(notice).font(.caption)}
                if let page = freshPage {
                    Text("Page \(previous.count + 1)").font(.caption.weight(.semibold))
                    Text("The app reports its platform. This doesn’t identify a specific device.")
                        .font(.caption).foregroundStyle(.secondary)
                    if cursor==nil && page.sessions.allSatisfy(\.current) {
                        Text("No other active sign-ins.").font(.caption).foregroundStyle(.secondary)
                    }
                    ForEach(page.sessions){signIn in
                        VStack(alignment:.leading,spacing:3) {
                            Text(signIn.label).font(.subheadline.weight(.semibold))
                            let platform = signIn.current ? (signIn.platform == "android" ? " · Android" :
                                signIn.platform == "ios" ? " · iOS" : "") : ""
                            Text("Signed in \(signInDate(signIn.openedAt))\(platform)").font(.caption).foregroundStyle(.secondary)
                            Text("Expires \(signInDate(signIn.expiresAt))").font(.caption).foregroundStyle(.secondary)
                            if !signIn.current {
                                Button("Review revocation",role:.destructive) {
                                    guard ready, freshPage?.sessions.contains(signIn) == true else { return }
                                    picked=signIn;alert=true
                                }.disabled(!ready)
                            }
                        }
                    }
                    HStack {
                        if !previous.isEmpty {
                            Button("Previous"){
                                retirePage();cursor=previous.removeLast()
                            }.disabled(!ready)
                        }
                        if let next=page.nextCursor {
                            Button("Next"){
                                retirePage();previous=Array((previous+[cursor]).suffix(100));cursor=next
                            }.disabled(!ready)
                        }
                    }.buttonStyle(.borderless)
                }
            }
        }
        .confirmationDialog("Revoke this sign-in?",isPresented:$alert,titleVisibility:.visible) {
            if let picked {
                Button("Revoke this sign-in",role:.destructive) { revoke(picked) }
            }
            Button("Cancel",role:.cancel) { picked=nil }
        } message: {
            if let picked {
                Text("This signs out only the reviewed credential created \(signInDate(picked.openedAt)). Your current sign-in stays active.")
            }
        }
        .task(id:request) { await load(request) }
        .task(id: pageUntil) {
            guard let deadline = pageUntil else { return }
            do { try await ContinuousClock().sleep(until: deadline) } catch { return }
            guard !Task.isCancelled, pageUntil == deadline, open, !revoking else { return }
            retirePage()
            error = "Sign-in review expired. Refresh sign-ins."
        }
        .onChange(of:scope) { _, _ in retire() }
        .onDisappear { retire() }
    }

    private func signInDate(_ value:String) -> String {
        PulseFormat.date(value)?.formatted(date:.abbreviated,time:.shortened) ?? "at an unavailable time"
    }

    private func retirePage() {
        page = nil; pageUntil = nil; picked = nil; alert = false
    }

    private func firstPage() {
        retirePage();cursor=nil;previous=[];attempt=UUID()
    }

    private func retire() {
        open=false;alert=false;firstPage();notice=nil;error=nil
        mutation?.cancel();mutation=nil;mutationID=nil;revoking=false;loading=false
    }

    private func load(_ requested:PageRequest) async {
        guard requested.open,requested.scope != nil,requested==request,!revoking else{return}
        let api=session.api
        loading=true;error=nil
        retirePage()
        let expires = ContinuousClock().now.advanced(by: .seconds(30))
        defer { if request==requested { loading=false } }
        do {
            let received=try await api.anuxeveSignIns(cursor:requested.cursor)
            guard !Task.isCancelled,request==requested else{return}
            guard expires > ContinuousClock().now else {
                error = "Sign-in review expired. Refresh sign-ins."; return
            }
            page=received; pageUntil=expires
        }catch {
            guard !Task.isCancelled,request==requested else{return}
            retirePage()
            self.error = "Sign-ins couldn't be confirmed. Refresh to retry."
        }
    }

    private func revoke(_ reviewed:AnuxeveSignIn) {
        guard let original=scope,open,ready,!reviewed.current,freshPage?.sessions.contains(reviewed)==true else{return}
        let api=session.api,id=UUID()
        mutationID=id;revoking=true;alert=false;picked=nil;notice=nil;error=nil
        mutation=Task {
            defer { if mutationID==id { mutationID=nil;mutation=nil;revoking=false } }
            do {
                let proof=try await api.revokeReviewedSignIn(reviewed)
                guard !Task.isCancelled,scope==original,open,mutationID==id else{return}
                if proof.state=="revoked"||proof.state=="expired" {
                    notice=proof.state=="revoked" ? "That sign-in is no longer active." : "That sign-in had already expired."
                    firstPage();onChanged()
                }else{
                    retirePage();notice="The sign-out wasn't confirmed. Review its current status before retrying."
                }
            }catch{
                guard !Task.isCancelled,scope==original,open,mutationID==id else{return}
                retirePage();notice="The sign-out wasn't confirmed. Review its current status before retrying."
            }
        }
    }
}

@MainActor
private struct NativeDeletionRequestPanel: View {
    @ObservedObject var session: PulseSession
    @Environment(\.scenePhase) private var phase
    @State private var receipt: AnuxeveDeletionRequestReceipt?
    @State private var receiptScope: PulseProfileSignedScope?
    @State private var password = ""
    @State private var open = false
    @State private var notice: String?
    @State private var work: Task<Void, Never>?
    @State private var ticket: UUID?

    private var scope: PulseProfileSignedScope? {
        guard session.ready, let owner = session.viewer?.id else { return nil }
        return PulseProfileSignedScope(session.sessionGeneration, session.api, viewer: owner, subject: owner)
    }

    var body: some View {
        let status = scope != nil && receiptScope == scope && phase == .active ? receipt?.state : nil
        VStack(alignment: .leading, spacing: 8) {
            Text("Account deletion").font(.subheadline.weight(.semibold))
            if status == "pending" {
                Text("A deletion request is pending. Your account has not been deleted.").font(.caption)
            } else if status == "available" {
                if open {
                    Text("This submits a request. It does not immediately delete your account or cancel a store subscription.").font(.caption)
                    SecureField("Current password", text: $password).textContentType(.password)
                    Button("Submit deletion request", role: .destructive) {
                        guard !password.isEmpty, password.utf8.count <= 256 else { return }
                        start(password)
                    }.disabled(password.isEmpty || password.utf8.count > 256 || work != nil)
                    Button("Cancel", role: .cancel) { open = false; password = "" }
                } else {
                    Button("Request account deletion", role: .destructive) { open = true; notice = nil }
                        .disabled(work != nil)
                }
            } else if status == "unavailable" {
                Text("Deletion requests are unavailable on this gateway.").font(.caption)
            }
            if work != nil { ProgressView() }
            else if !open { Button("Check deletion request status") { start() }.disabled(scope == nil || phase != .active) }
            if let notice, receiptScope == scope, phase == .active { Text(notice).font(.caption) }
        }
        .onAppear { start() }
        .onChange(of: scope) { _, _ in reset(); start() }
        .onChange(of: phase) { _, value in
            reset()
            if value == .active { start() }
        }
        .onDisappear { reset() }
    }

    private func reset() {
        work?.cancel()
        work = nil
        ticket = nil
        password = ""
        open = false
        receiptScope = nil
        receipt = nil
        notice = nil
    }

    private func start(_ credential: String? = nil) {
        guard phase == .active, work == nil, let original = scope, let store = session.store else { return }
        guard credential == nil || (receiptScope == original && receipt?.state == "available") else { return }
        let operation = credential.map { _ in UUID().uuidString.lowercased() }
        let client = session.api, epoch = session.sessionGeneration, id = UUID()
        guard session.ownsSignedRoomRead(client, generation: epoch, store: store) else { return }
        ticket = id
        password = ""
        open = false
        notice = nil
        work = Task { @MainActor in
            defer { if ticket == id { ticket = nil; work = nil } }
            guard !Task.isCancelled, ticket == id, phase == .active, scope == original,
                  session.ownsSignedRoomRead(client, generation: epoch, store: store) else { return }
            var result: AnuxeveDeletionRequestReceipt?
            if let credential, let operation {
                result = try? await client.anuxeveRequestDeletion(password: credential, operation: operation)
            }
            if result == nil, !Task.isCancelled, ticket == id, phase == .active, scope == original,
               session.ownsSignedRoomRead(client, generation: epoch, store: store) {
                result = try? await client.anuxeveDeletionRequestState()
            }
            guard !Task.isCancelled, ticket == id, phase == .active, scope == original,
                  session.ownsSignedRoomRead(client, generation: epoch, store: store) else { return }
            receipt = result
            receiptScope = original
            if let operation {
                if result?.state == "pending", result?.operationId == operation {
                    notice = "This deletion request was received."
                } else if result?.state == "pending" {
                    notice = "A request is already pending. This submission wasn’t confirmed as the source."
                } else {
                    notice = "Request not confirmed. Check status before trying again."
                }
            } else if result == nil {
                notice = "Couldn’t confirm deletion request status."
            }
        }
    }
}

private struct NativePasswordChangePanel: View {
    @ObservedObject var session: PulseSession
    let onChanged: () -> Void
    @Environment(\.scenePhase) private var phase
    @State private var available: Bool?
    @State private var exposure = UUID()
    @State private var open = false
    @State private var currentPassword = ""
    @State private var nextPassword = ""
    @State private var repeatedPassword = ""
    @State private var operation: String?
    @State private var notice: String?
    @State private var pendingTask: Task<Void, Never>?
    @State private var pendingTicket: UUID?

    private var canSubmit: Bool {
        !currentPassword.isEmpty && nextPassword != currentPassword && nextPassword == repeatedPassword &&
            nextPassword.unicodeScalars.count >= 15 && nextPassword.utf8.count <= 256
    }

    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            Text("Password").font(.subheadline.weight(.semibold))
            if available == nil { ProgressView("Checking password options…") }
            if available == false {
                Text("Password changes are unavailable on this gateway.").font(.caption)
                Button("Refresh password options") { available = nil; exposure = UUID() }
            }
            if available == true {
                if let operation {
                    Text("This password change may have reached the server.").font(.caption)
                    Button("Check password change") { observe(operation) }.disabled(pendingTask != nil)
                    Button("Stop checking", role: .cancel) {
                        let client = session.api
                        guard let store = session.store, let key = client.nativePasswordObservationKey,
                              session.ownsSignedRoomRead(client, generation: session.sessionGeneration, store: store) else { return }
                        do {
                            try store.forgetPasswordObservation(key: key, operation: operation)
                            self.operation = nil; notice = nil; clearFields()
                        } catch { notice = "Couldn’t clear this observation. Check again." }
                    }.disabled(pendingTask != nil)
                } else if !open {
                    Button("Change password") { open = true; notice = nil }
                } else {
                    Text("Changing your password signs out your other sessions. This sign-in stays active.").font(.caption)
                    SecureField("Current password", text: $currentPassword).textContentType(.password)
                    SecureField("New password", text: $nextPassword).textContentType(.newPassword)
                    SecureField("Confirm new password", text: $repeatedPassword).textContentType(.newPassword)
                    Text("Use at least 15 characters.").font(.caption).foregroundStyle(.secondary)
                    Button("Change password and sign out others") { change() }.disabled(!canSubmit || pendingTask != nil)
                    Button("Cancel", role: .cancel) { clearFields(); open = false }.disabled(pendingTask != nil)
                }
            }
            if pendingTask != nil { ProgressView() }
            if let notice { Text(notice).font(.caption) }
        }
        .task(id: "\(session.sessionGeneration):\(session.api.nativePasswordObservationKey ?? ""):\(phase):\(exposure)") {
            guard phase == .active, let store = session.store else { return }
            let client = session.api, epoch = session.sessionGeneration
            guard let key = client.nativePasswordObservationKey,
                  session.ownsSignedRoomRead(client, generation: epoch, store: store) else { return }
            let receipt = try? await client.anuxevePasswordChangeState()
            guard !Task.isCancelled, phase == .active, session.ownsSignedRoomRead(client, generation: epoch, store: store) else { return }
            do {
                if let stored = try store.loadWave7Cache(key: key) {
                    let now = Int64(Date().timeIntervalSince1970 * 1000)
                    if stored.updatedAt <= now - PulseStore.passwordObservationLifetime {
                        try store.forgetPasswordObservation(key: key, operation: stored.json)
                        operation = nil
                    } else {
                        guard stored.json.range(of: "^[A-Za-z0-9_-]{16,128}$", options: .regularExpression) != nil else {
                            available = false; return
                        }
                        operation = stored.json
                    }
                } else { operation = nil }
                available = receipt?.state == "available"
            } catch { available = false }
        }
        .onChange(of: phase) { _, next in
            if next != .active { clearFields(); open = false }
        }
        .onChange(of: session.api.nativePasswordObservationKey) { _, _ in
            reset(); available = nil; exposure = UUID()
        }
        .onDisappear { reset() }
    }

    private func clearFields() { currentPassword = ""; nextPassword = ""; repeatedPassword = "" }

    private func reset() {
        clearFields(); open = false; operation = nil; notice = nil
        pendingTicket = nil; pendingTask?.cancel(); pendingTask = nil
    }

    private func finish(_ receipt: AnuxevePasswordChangeReceipt, store: PulseStore, key: String, operation id: String) {
        try? store.forgetPasswordObservation(key: key, operation: id)
        operation = nil; open = false
        notice = (receipt.revokedOtherSessions ?? 0) > 0
            ? "Password changed. Other sign-ins were revoked."
            : "Password changed. This sign-in stays active."
        onChanged()
    }

    private func change() {
        guard phase == .active, canSubmit, pendingTask == nil, operation == nil, let store = session.store else { return }
        let client = session.api, epoch = session.sessionGeneration
        guard let key = client.nativePasswordObservationKey,
              session.ownsSignedRoomRead(client, generation: epoch, store: store) else { return }
        let old = currentPassword, next = nextPassword, id = UUID().uuidString, ticket = UUID()
        do {
            guard try store.stagePasswordObservation(key: key, operation: id,
                    now: Int64(Date().timeIntervalSince1970 * 1000)) else {
                notice = "Check the earlier password change first."
                exposure = UUID()
                return
            }
        } catch {
            notice = "Couldn’t save the confirmation reference. No password was sent."
            return
        }
        clearFields(); operation = id; notice = nil; pendingTicket = ticket
        pendingTask = Task { @MainActor in
            defer { if pendingTicket == ticket { pendingTask = nil; pendingTicket = nil } }
            @MainActor func active() -> Bool {
                !Task.isCancelled && pendingTicket == ticket &&
                    session.ownsSignedRoomRead(client, generation: epoch, store: store)
            }
            guard active(), phase == .active else { return }
            do {
                let receipt = try await client.anuxeveChangePassword(current: old, next: next, operation: id)
                if active() { finish(receipt, store: store, key: key, operation: id) }
            } catch {
                guard active() else { return }
                let status = (error as? PulseAPIClient.Failure)?.status ?? 0
                if [400, 401, 403, 404, 429].contains(status) {
                    try? store.forgetPasswordObservation(key: key, operation: id)
                    operation = nil
                    notice = status == 403 ? "The current password wasn’t accepted." :
                        status == 429 ? "Too many attempts. Try again later." : "Password change was refused."
                } else {
                    notice = "Password change not confirmed. Check its status before starting another."
                }
            }
        }
    }

    private func observe(_ id: String) {
        guard phase == .active, pendingTask == nil, operation == id, let store = session.store else { return }
        let client = session.api, epoch = session.sessionGeneration, ticket = UUID()
        guard let key = client.nativePasswordObservationKey,
              session.ownsSignedRoomRead(client, generation: epoch, store: store) else { return }
        pendingTicket = ticket
        pendingTask = Task { @MainActor in
            defer { if pendingTicket == ticket { pendingTask = nil; pendingTicket = nil } }
            let result = try? await client.anuxevePasswordChangeState(operation: id)
            guard !Task.isCancelled, pendingTicket == ticket,
                  session.ownsSignedRoomRead(client, generation: epoch, store: store) else { return }
            if let result, result.state == "changed" { finish(result, store: store, key: key, operation: id) }
            else { notice = "Not confirmed yet. Nothing was resent." }
        }
    }
}

private struct AnuxeveSecurityPanel: View {
    @ObservedObject var session: PulseSession
    @Environment(\.scenePhase) private var phase
    @State private var data: AnuxeveSecurityReceipt?
    @State private var bulkUntil: ContinuousClock.Instant?
    @State private var notice: String?
    @State private var confirmation: AnuxeveSecurityReceipt?
    @State private var showConfirmation = false
    @State private var busy = false
    @State private var revoking = false
    @State private var action: Task<Void, Never>?
    @State private var actionId: UUID?
    @State private var reviewedScope: PulseProfileSignedScope?

    private var securityScope: PulseProfileSignedScope? {
        guard session.ready, session.isForeground, !session.hasRejectedCurrentSignIn, let owner = session.viewer?.id else { return nil }
        return PulseProfileSignedScope(session.sessionGeneration, session.api, viewer: owner, subject: owner)
    }
    private var currentData: AnuxeveSecurityReceipt? {
        guard phase == .active, securityScope != nil, reviewedScope == securityScope,
              let bulkUntil, bulkUntil > ContinuousClock().now else { return nil }
        return data
    }

    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            Text("Account security").font(.headline)
            if busy {
                ProgressView(revoking ? "Revoking other sessions…" : "Loading session count…")
            } else {
                Text(currentData.map { receipt in
                    switch receipt.otherSessions {
                    case 0: "No other sign-ins"
                    case 1: "1 other sign-in"
                    default: "\(receipt.otherSessions) other sign-ins"
                    }
                } ?? "Session count unavailable")
                    .font(.subheadline)
            }
            Text("Counts sign-in credentials, not unique devices. This device stays signed in.")
                .font(.caption).foregroundStyle(.secondary)
            Button("Refresh") { request() }.disabled(busy)
            if let data = currentData, data.otherSessions > 0, data.reviewVersion == 1, data.review != nil {
                Button("Revoke other sessions", role: .destructive) {
                    guard data.review == currentData?.review else { return }
                    confirmation = data
                    showConfirmation = true
                }.disabled(busy)
            } else if let data = currentData, data.otherSessions > 0 {
                Text("Reviewed revocation is unavailable on this server.").font(.caption).foregroundStyle(.secondary)
            }
            if let notice { Text(notice).font(.caption) }
            AnuxeveReviewedSignIns(session:session,bulkReview:currentData?.review) { request() }
            NativeDeletionRequestPanel(session: session)
            NativePasswordChangePanel(session: session) { request() }
        }
        .frame(maxWidth: .infinity, alignment: .leading)
        .modifier(PulseBotanicalPanelChrome())
        .confirmationDialog("Revoke other sessions?", isPresented: $showConfirmation, titleVisibility: .visible) {
            Button("Revoke", role: .destructive) {
                let reviewed = confirmation
                confirmation = nil
                if let reviewed { request(reviewed) }
            }
            Button("Cancel", role: .cancel) { confirmation = nil }
        } message: {
            if let confirmation {
                Text("Revoke the \(confirmation.otherSessions) reviewed sign-ins. If the list changes, nothing will be revoked.")
            }
        }
        .task(id: bulkUntil) {
            guard let deadline = bulkUntil else { return }
            do { try await ContinuousClock().sleep(until: deadline) } catch { return }
            guard !Task.isCancelled, bulkUntil == deadline, !busy else { return }
            data = nil; bulkUntil = nil; confirmation = nil; showConfirmation = false
            notice = "Session review expired. Refresh to see the current count."
        }
        .onAppear { if currentData == nil { request() } }
        .onChange(of: phase) { _, next in
            if next != .active { retireReview() }
            else if currentData == nil { request() }
        }
        .onChange(of: securityScope) { _, _ in
            retireReview()
            request()
        }
        .onDisappear { retireReview() }
    }

    private func retireReview() {
        confirmation = nil; showConfirmation = false
        action?.cancel(); action = nil; actionId = nil
        data = nil; bulkUntil = nil; reviewedScope = nil; notice = nil; busy = false
    }

    private func request(_ reviewed: AnuxeveSecurityReceipt? = nil) {
        guard let scoped = securityScope, phase == .active, !busy else { return }
        if let reviewed {
            guard phase == .active, reviewed.reviewVersion == 1, reviewed.review != nil, reviewed.otherSessions > 0,
                  reviewed.review == currentData?.review, reviewed.otherSessions == currentData?.otherSessions else { return }
        }
        let api = session.api
        let identifier = UUID()
        let expires = ContinuousClock().now.advanced(by: .seconds(30))
        actionId = identifier
        let undoOthers = reviewed != nil
        busy = true
        revoking = undoOthers
        notice = nil
        action = Task {
            defer {
                if actionId == identifier { busy = false; action = nil; actionId = nil }
            }
            guard !Task.isCancelled, securityScope == scoped, phase == .active, actionId == identifier else { return }
            do {
                let value = try await api.anuxeveSecurity(revoke: undoOthers, review: reviewed?.review)
                guard !Task.isCancelled, securityScope == scoped, phase == .active, actionId == identifier else { return }
                if let reviewed, value.revoked != reviewed.otherSessions {
                    data = nil; bulkUntil = nil
                    notice = "Session state not confirmed. Refresh to retry."
                    return
                }
                reviewedScope = scoped
                let fresh = expires > ContinuousClock().now
                data = fresh ? value : nil
                bulkUntil = fresh ? expires : nil
                if undoOthers { notice = "Other sign-ins revoked." }
                else if !fresh { notice = "Session review expired. Refresh to see the current count." }
            } catch {
                guard !Task.isCancelled, securityScope == scoped, phase == .active, actionId == identifier else { return }
                data = nil; bulkUntil = nil
                let message = (error as? PulseAPIClient.Failure)?.message ?? ""
                notice = message.localizedCaseInsensitiveContains("sessions changed")
                    ? "Other sessions changed. Refresh and review before revoking."
                    : "Session state not confirmed. Refresh to retry."
            }
        }
    }
}

@MainActor
private struct ConnectionAutoAcceptSettingsView: View {
    @ObservedObject var session: PulseSession
    @Environment(\.scenePhase) private var scenePhase
    @Environment(\.dynamicTypeSize) private var textSize
    @Environment(\.pulseBotanicalTheme) private var botanicalTheme

    private struct PageTicket: Equatable {
        let scope: PulseProfileSignedScope
        let cursor: String
        let visit: UUID
    }
    private struct PageSnapshot {
        let ticket: PageTicket
        let value: AnuxeveAutoAcceptPage
    }
    private struct RemovalReview: Identifiable {
        let id = UUID()
        let ticket: PageTicket
        let rule: AnuxeveAutoAcceptEntry

        func matches(_ current: AnuxeveAutoAcceptEntry) -> Bool {
            rule.peerId == current.peerId && rule.signal == current.signal && rule.revision == current.revision
        }
    }
    private struct ReadKey: Equatable {
        let ticket: PageTicket?
        let reload: UUID
        let removal: UUID?
    }

    @State private var expanded = false
    @State private var visit = UUID()
    @State private var cursor = ""
    @State private var preceding: [String] = []
    @State private var reload = UUID()
    @State private var snapshot: PageSnapshot?
    @State private var review: RemovalReview?
    @State private var removal: RemovalReview?
    @State private var loading = false
    @State private var error: String?
    @State private var notice: String?

    private var scope: PulseProfileSignedScope? {
        guard scenePhase == .active, session.isForeground else { return nil }
        return PulseProfileSignedScope(session.sessionGeneration, session.api, viewer: session.viewer?.id,
                                       subject: "auto-accept rules")
    }
    private var ticket: PageTicket? {
        guard expanded, let scope else { return nil }
        return PageTicket(scope: scope, cursor: cursor, visit: visit)
    }
    private var page: AnuxeveAutoAcceptPage? { snapshot?.ticket == ticket ? snapshot?.value : nil }
    private var canBrowse: Bool { ticket != nil && !loading && removal == nil }
    private var canReview: Bool { canBrowse && error == nil && page != nil }
    private var accent: Color { botanicalTheme.seasonalAppearance == nil ? PulseTheme.accent : PulseTheme.emberGlowTop }
    private var readKey: ReadKey { ReadKey(ticket: ticket, reload: reload, removal: removal?.id) }

    var body: some View {
        DisclosureGroup("Auto-accept rules", isExpanded: $expanded) {
            if ticket != nil {
                VStack(alignment: .leading, spacing: 9) {
                    Text("A rule can accept one matching request from that person. Set a rule from their profile. Only you can see your rules.")
                        .font(.caption).foregroundStyle(PulseTheme.textSecondary)
                    if removal != nil { ProgressView("Checking and turning off rule…") }
                    else if loading { ProgressView("Checking rules…") }
                    if let page {
                        Text("Page \(preceding.count + 1)").font(.caption.weight(.semibold))
                        if !loading && page.rules.isEmpty {
                            Text(cursor.isEmpty ? "No active auto-accept rules." : "No more active rules on this page.")
                                .font(.caption).foregroundStyle(PulseTheme.textSecondary)
                        }
                        ForEach(page.rules) { row in ruleRow(row) }
                    }
                    if let notice {
                        Text(notice).font(.caption).foregroundStyle(PulseTheme.textSecondary)
                    }
                    if let error { Text(error).font(.caption).foregroundStyle(.red) }
                    pageControls
                }
                .padding(.vertical, 4)
            } else if expanded {
                Text("Sign in to manage your rules.").font(.caption).foregroundStyle(PulseTheme.textSecondary)
            }
        }
        .disabled(removal != nil)
        .alert("Turn off auto-accept?", isPresented: Binding(
            get: { review != nil },
            set: { if !$0 { review = nil } }
        ), presenting: review) { current in
            Button("Turn off rule", role: .destructive) {
                review = nil
                guard canReview, current.ticket == ticket,
                      page?.rules.contains(where: current.matches) == true else {
                    notice = "The rule could not be confirmed. Refresh before reviewing again."
                    return
                }
                notice = nil
                removal = current
            }
            Button("Keep rule", role: .cancel) { review = nil }
        } message: { current in
            Text("The next \(connectionSignalName(current.rule.signal)) from \(name(current.rule)) won’t be auto-accepted by this rule. This doesn’t change existing connections.")
        }
        .onChange(of: expanded) { _, _ in retire() }
        .onChange(of: scope) { _, _ in retire() }
        .onDisappear(perform: retire)
        .task(id: readKey) { [key = readKey] in await read(key) }
        .task(id: removal?.id) { [request = removal] in
            if let request { await turnOff(request) }
        }
    }

    private func name(_ row: AnuxeveAutoAcceptEntry) -> String {
        if !row.name.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty { return row.name }
        return row.username.isEmpty ? "This person" : "@\(row.username)"
    }

    private func ruleRow(_ row: AnuxeveAutoAcceptEntry) -> some View {
        let layout = textSize.isAccessibilitySize
            ? AnyLayout(VStackLayout(alignment: .leading, spacing: 7))
            : AnyLayout(HStackLayout(spacing: 8))
        return layout {
            HStack(alignment: .top, spacing: 8) {
                SettingsSignalFacet(flare: row.signal == "flare", ink: accent)
                VStack(alignment: .leading, spacing: 2) {
                    Text(name(row)).font(.subheadline.weight(.semibold))
                    if !row.username.isEmpty && name(row) != "@\(row.username)" {
                        Text("@\(row.username)").font(.caption).foregroundStyle(PulseTheme.textSecondary)
                    }
                    Text("Next \(connectionSignalName(row.signal)) · one-time rule")
                        .font(.caption).foregroundStyle(PulseTheme.textSecondary)
                }
                .fixedSize(horizontal: false, vertical: true)
                .frame(maxWidth: .infinity, alignment: .leading)
            }
            Button("Review removal") {
                guard canReview, let ticket, page?.rules.contains(where: {
                    $0.peerId == row.peerId && $0.signal == row.signal && $0.revision == row.revision
                }) == true else { return }
                review = RemovalReview(ticket: ticket, rule: row)
            }
            .font(.caption.weight(.semibold))
            .buttonStyle(.bordered)
            .frame(minHeight: 44)
            .disabled(!canReview)
            .accessibilityLabel("Review removing auto-accept for \(name(row))")
        }
        .padding(8)
        .background(accent.opacity(0.07), in: RoundedRectangle(cornerRadius: 10))
        .overlay(RoundedRectangle(cornerRadius: 10).strokeBorder(accent.opacity(0.18), lineWidth: 1))
    }

    private var pageControls: some View {
        let layout = textSize.isAccessibilitySize
            ? AnyLayout(VStackLayout(alignment: .leading, spacing: 4))
            : AnyLayout(HStackLayout(spacing: 4))
        return layout {
            Button("Refresh rules") { restartRead() }
                .disabled(!canBrowse)
            if !preceding.isEmpty {
                Button("Previous page") {
                    guard canBrowse, let previous = preceding.popLast() else { return }
                    cursor = previous
                    restartRead()
                }.disabled(!canBrowse)
            }
            if let next = page?.nextCursor, next > cursor {
                Button("Next page") {
                    guard canReview, page?.nextCursor == next else { return }
                    preceding.append(cursor)
                    cursor = next
                    restartRead()
                }.disabled(!canReview)
            }
        }
        .font(.caption.weight(.medium))
        .buttonStyle(.bordered)
    }

    private func restartRead() {
        snapshot = nil
        review = nil
        error = nil
        reload = UUID()
    }

    private func retire() {
        visit = UUID()
        cursor = ""
        preceding = []
        restartRead()
        removal = nil
        loading = false
        notice = nil
    }

    private func owns(_ current: PageTicket) -> Bool {
        !Task.isCancelled && ticket == current
    }

    private func read(_ key: ReadKey) async {
        guard let current = key.ticket, key.removal == nil, owns(current), readKey == key else { return }
        let api = session.api
        while owns(current), readKey == key {
            let tick = session.realtimeRefreshTick
            loading = true
            do {
                let result = try await api.anuxeveAutoAcceptRules(after: current.cursor)
                guard owns(current), readKey == key else { return }
                snapshot = result.map { PageSnapshot(ticket: current, value: $0) }
                error = result == nil ? "This server does not offer auto-accept rule management." : nil
                if let review, result?.rules.contains(where: review.matches) != true {
                    self.review = nil
                    notice = "That rule changed. Review its current state before taking action."
                }
            } catch {
                guard owns(current), readKey == key else { return }
                snapshot = nil; review = nil
                self.error = "Couldn’t verify auto-accept rules. Refresh to try again."
            }
            loading = false
            do { try await session.waitForConnectionRefresh(since: tick) } catch { return }
        }
    }

    private func turnOff(_ request: RemovalReview) async {
        guard removal?.id == request.id, owns(request.ticket) else { return }
        let api = session.api
        func current() -> Bool { owns(request.ticket) && removal?.id == request.id }
        defer {
            if current() {
                restartRead()
                loading = false
                removal = nil
            }
        }

        let checked: AnuxeveAutoAcceptPage?
        do { checked = try await api.anuxeveAutoAcceptRules(after: request.ticket.cursor) }
        catch {
            if current() { notice = "Couldn’t verify the current rule. No change was sent." }
            return
        }
        guard current() else { return }
        guard let checked else {
            notice = "This server no longer offers rule management. No change was sent."
            return
        }
        guard checked.rules.contains(where: request.matches) else {
            notice = "That rule already changed. No change was sent."
            return
        }
        do {
            _ = try await api.setAnuxeveAutoAcceptRule(peer: request.rule.peerId, signal: "off",
                revision: request.rule.revision, modern: checked.operationVersion == 1, owns: current)
            guard current() else { return }
            notice = "Rule turned off."
        } catch {
            guard current() else { return }
            notice = "Turn-off was not confirmed. Check the refreshed rules before trying again."
        }
    }
}

@MainActor
private struct ConnectionSignalPreferencesView: View {
    @ObservedObject var session: PulseSession
    let accent: Color
    @Environment(\.scenePhase) private var scenePhase
    @Environment(\.dynamicTypeSize) private var textSize
    @State private var receipt: AnuxeveConnectionPreferences?
    private struct Change: Equatable {
        var signal: String? = nil
        var spark: Bool? = nil
        var flare: Bool? = nil
        var limit: Int? = nil
    }
    private struct ReviewedChange: Equatable {
        let id = UUID()
        let revision: Int
        let change: Change
    }
    @State private var pending: ReviewedChange?
    @State private var foregroundStamp = UUID()
    @State private var retry = 0
    @State private var loading = true
    @State private var unavailable = false
    @State private var error: String?

    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            Text("Preferred connection request").font(.subheadline.weight(.semibold))
            Text("Shown first when you connect from a profile. This is private and does not send anything.")
                .font(.caption).foregroundStyle(PulseTheme.textSecondary)
            if let receipt {
                let layout = textSize.isAccessibilitySize
                    ? AnyLayout(VStackLayout(alignment: .leading, spacing: 6))
                    : AnyLayout(HStackLayout(spacing: 6))
                layout {
                    preferenceChoice("Spark", kind: "spark", receipt: receipt)
                    preferenceChoice("Flare", kind: "flare", receipt: receipt)
                }
                Text("Incoming requests").font(.subheadline.weight(.semibold)).accessibilityAddTraits(.isHeader)
                if receipt.acceptsSpark == nil || receipt.acceptsFlare == nil {
                    Text("Some incoming request settings aren't available on this server.").font(.caption)
                }
                if let spark = receipt.acceptsSpark {
                    requestSwitch("Spark", kind: "spark", isOn: spark) {
                        queue(Change(spark: $0), from: receipt)
                    }
                }
                if let flare = receipt.acceptsFlare {
                    requestSwitch("Flare", kind: "flare", isOn: flare) {
                        queue(Change(flare: $0), from: receipt)
                    }
                }
                if receipt.acceptsSpark != nil || receipt.acceptsFlare != nil {
                    Text("Turning a request type off affects new requests only.").font(.caption)
                }
                if let limit = receipt.connectionLimit {
                    ConnectionLimitEditor(limit: limit, activeConnections: receipt.activeConnections, disabled: loading || pending != nil || error != nil) { value, reviewedUsage in
                        guard self.receipt?.activeConnections == reviewedUsage else { return }
                        queue(Change(limit: value), from: receipt)
                    }.id("\(receipt.ownerId):\(receipt.revision):\(limit)")
                }
            }
            if let change = pending?.change {
                ProgressView(pendingDescription(change))
                    .font(.caption)
            } else if loading { ProgressView("Checking preference…") }
            if unavailable { Text("Connection preferences are unavailable on this server.").font(.caption) }
            if let error {
                Text(error).font(.caption).foregroundStyle(.red)
                Button("Refresh preference") { retry += 1 }.disabled(loading || pending != nil)
            }
        }
        .onChange(of: scenePhase) { _, phase in
            if phase != .active { invalidateForeground() }
        }
        .onChange(of: session.sessionGeneration) { _, _ in invalidateForeground() }
        .onDisappear { invalidateForeground() }
        .task(id: "\(retry):\(scenePhase):\(pending != nil):\(session.sessionGeneration):\(foregroundStamp)") {
            let api = session.api, epoch = session.sessionGeneration, stamp = foregroundStamp
            guard pending == nil, owns(api, epoch, stamp) else { return }
            while owns(api, epoch, stamp), pending == nil {
                let tick = session.realtimeRefreshTick
                loading = true
                await read(api, epoch, stamp)
                if owns(api, epoch, stamp) { loading = false }
                do { try await session.waitForConnectionRefresh(since: tick) } catch { return }
            }
        }
        .task(id: pending) {
            let api = session.api, epoch = session.sessionGeneration, stamp = foregroundStamp
            guard let reviewed = pending else { return }
            defer { if session.sessionGeneration == epoch && pending?.id == reviewed.id { self.pending = nil } }
            guard owns(api, epoch, stamp), receipt?.revision == reviewed.revision else { return }
            let change = reviewed.change
            do {
                let accepted = try await api.setAnuxeveConnectionPreferences(revision: reviewed.revision, signal: change.signal,
                    spark:change.spark,flare:change.flare,limit:change.limit,modern:receipt?.operationVersion==1){
                    owns(api,epoch,stamp)&&self.pending?.id==reviewed.id
                }
                guard owns(api, epoch, stamp), self.pending?.id == reviewed.id else { return }
                self.receipt = accepted
            } catch {
                guard owns(api, epoch, stamp), self.pending?.id == reviewed.id else { return }
                await read(api, epoch, stamp, reviewed: reviewed)
                guard owns(api,epoch,stamp),self.pending?.id==reviewed.id else{return}
                self.error = "Change not confirmed. Refresh before trying again."
            }
        }
    }
    private var editingBlocked: Bool { scenePhase != .active || loading || pending != nil || error != nil }

    private func preferenceChoice(_ title: String, kind: String, receipt: AnuxeveConnectionPreferences) -> some View {
        let active = receipt.preferredSignal == kind
        let wait = pending?.change.signal == kind
        let shape = RoundedRectangle(cornerRadius: 12, style: .continuous)
        return Button { queue(Change(signal: kind), from: receipt) } label: {
            HStack(spacing: 8) {
                SettingsSignalFacet(flare: kind == "flare", ink: accent)
                VStack(alignment: .leading, spacing: 2) {
                    Text(title).font(.subheadline.weight(active ? .semibold : .regular))
                    if active {
                        Text("Confirmed").font(.caption).foregroundStyle(PulseTheme.textSecondary)
                    } else if wait {
                        Text("Pending").font(.caption).foregroundStyle(PulseTheme.textSecondary)
                    }
                }
                Spacer(minLength: 0)
            }
            .padding(.horizontal, 8)
            .frame(maxWidth: .infinity, minHeight: 48, alignment: .leading)
            .background(shape.fill(accent.opacity(active ? 0.15 : 0.04)))
            .overlay(shape.strokeBorder(accent.opacity(active ? 0.60 : 0.18), lineWidth: 1))
            .contentShape(shape)
        }
        .buttonStyle(.plain)
        .disabled(editingBlocked)
        .accessibilityAddTraits(active ? .isSelected : [])
    }

    private func requestSwitch(_ title: String, kind: String, isOn: Bool, change: @escaping (Bool) -> Void) -> some View {
        HStack(spacing: 8) {
            SettingsSignalFacet(flare: kind == "flare", ink: accent)
            Text("Allow \(title) requests")
                .font(.subheadline)
                .fixedSize(horizontal: false, vertical: true)
                .accessibilityHidden(true)
            Spacer(minLength: 4)
            Toggle(isOn: Binding(get: { isOn }, set: { next in
                guard !editingBlocked, next != isOn else { return }
                PulseHaptics.tap()
                change(next)
            })) { Text("Allow \(title) requests") }
                .toggleStyle(SettingsJewelToggleStyle(accent: accent))
                .labelsHidden()
                .fixedSize()
                .accessibilityValue(isOn ? "On, confirmed" : "Off, confirmed")
                .disabled(editingBlocked)
        }
        .frame(minHeight: 44)
    }

    private func pendingDescription(_ change: Change) -> String {
        if let signal = change.signal { return "Preferred request: \(signal.capitalized) pending confirmation." }
        if let spark = change.spark { return "\(spark ? "Allowing" : "Turning off") Spark requests. Waiting for confirmation." }
        if let flare = change.flare { return "\(flare ? "Allowing" : "Turning off") Flare requests. Waiting for confirmation." }
        return "Connection limit change pending confirmation."
    }

    private func invalidateForeground() {
        foregroundStamp = UUID(); pending = nil; receipt = nil
        loading = true; unavailable = false; error = nil
    }
    private func queue(_ change: Change, from reviewed: AnuxeveConnectionPreferences) {
        guard scenePhase == .active, session.viewer?.id == reviewed.ownerId, pending == nil, !loading, error == nil,
              receipt?.revision == reviewed.revision,
              change.spark == nil || reviewed.acceptsSpark != nil,
              change.flare == nil || reviewed.acceptsFlare != nil,
              change.limit == nil || reviewed.connectionLimit != nil,
              !reviewed.matches(signal: change.signal, spark: change.spark, flare: change.flare, limit: change.limit) else { return }
        pending = ReviewedChange(revision: reviewed.revision, change: change)
    }
    private func owns(_ api: PulseAPIClient, _ epoch: UUID, _ stamp: UUID) -> Bool {
        !Task.isCancelled && scenePhase == .active && foregroundStamp == stamp &&
        session.sessionGeneration == epoch && session.viewer?.id == api.userId && session.api.baseURL == api.baseURL && api.authToken?.isEmpty == false && session.api.authToken == api.authToken
    }
    private func read(_ api: PulseAPIClient, _ epoch: UUID, _ stamp: UUID, reviewed: ReviewedChange? = nil) async {
        do {
            let result = try await api.anuxeveConnectionPreferences()
            guard owns(api, epoch, stamp), pending?.id == reviewed?.id else { return }
            if result == nil || (result?.revision ?? -1) >= (receipt?.revision ?? -1) {
                receipt = result; unavailable = result == nil; error = nil
            }
        } catch {
            if owns(api, epoch, stamp), pending?.id == reviewed?.id { self.error = "Could not check the preference." }
        }
    }
}

private struct SettingsVoiceControlGuide: View {
    let accent: Color
    @Environment(\.scenePhase) private var phase
    @State private var expanded = false
    @State private var practiceOpen = false
    @State private var draft = ""
    @State private var completed = false
    @State private var inputTooLong = false
    @FocusState private var practiceFocused: Bool

    private let practiceLimit = 80
    private var canFinish: Bool {
        phase == .active && !inputTooLong && !draft.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty
    }

    var body: some View {
        DisclosureGroup(isExpanded: $expanded) {
            VStack(alignment: .leading, spacing: 10) {
                guide("Set up in iOS",
                      "Open the iPhone Settings app, then Accessibility → Voice Control. Choose Set Up Voice Control and follow Apple’s setup. Apple’s Voice Control Tutorial is in the same menu.")
                guide("Find a control by name or number",
                      "Say “Show names” or “Show numbers,” then “Tap” followed by the control’s name or number. Use the overlay if the name you see on screen is different.")
                guide("Use it in Anuxeve",
                      "In a chat, say “Tap Message,” then dictate. With text entered, say “Tap Send message.” In a thread, use “Tap Reply,” then “Tap Send reply” when the reply is ready.")
                Text("Voice Control is managed by iOS. Anuxeve doesn’t check whether it’s on or request microphone access here.")
                    .font(.footnote).foregroundStyle(PulseTheme.textSecondary)
                if practiceOpen {
                    practice
                    Button("Close practice") { clearPractice() }
                        .buttonStyle(.borderless)
                        .frame(minHeight: 44)
                } else {
                    Button("Open Voice Control practice") {
                        guard phase == .active else { return }
                        practiceOpen = true
                    }
                    .buttonStyle(.bordered)
                    .frame(minHeight: 44)
                }
            }
            .padding(.vertical, 8)
        } label: {
            HStack(spacing: 8) {
                Image(systemName: "waveform").foregroundStyle(accent).accessibilityHidden(true)
                VStack(alignment: .leading, spacing: 2) {
                    Text("Voice controls").font(.subheadline.weight(.semibold))
                    Text("Managed by iOS").font(.caption).foregroundStyle(PulseTheme.textSecondary)
                }
            }
            .frame(minHeight: 44, alignment: .leading)
            .accessibilityElement(children: .combine)
        }
        .accessibilityHint("Shows how to set up and practice iPhone Voice Control")
        .onChange(of: expanded) { _, open in if !open { clearPractice() } }
        .onChange(of: phase) { _, next in if next != .active { clearPractice() } }
        .onDisappear(perform: clearPractice)
    }

    private func guide(_ title: String, _ details: String) -> some View {
        VStack(alignment: .leading, spacing: 3) {
            Text(title).font(.subheadline.weight(.semibold)).accessibilityAddTraits(.isHeader)
            Text(details).font(.footnote).foregroundStyle(PulseTheme.textSecondary)
        }
    }

    private var practice: some View {
        VStack(alignment: .leading, spacing: 8) {
            Text("Practice with a short sample").font(.subheadline.weight(.semibold)).accessibilityAddTraits(.isHeader)
            Text("Say “Tap Practice text,” enter something like “hello,” then say “Tap Finish practice.” You can also tap. Anuxeve won’t store the sample or send a message.")
                .font(.caption).foregroundStyle(PulseTheme.textSecondary)
            TextField("Practice text", text: Binding(get: { draft }, set: { value in
                guard phase == .active, practiceOpen else { return }
                completed = false
                inputTooLong = value.utf16.count > practiceLimit
                if !inputTooLong { draft = value }
            }))
            .textFieldStyle(.roundedBorder)
            .frame(minHeight: 44)
            .focused($practiceFocused)
            .accessibilityLabel("Practice text")
            .accessibilityInputLabels([Text("Practice text")])
            if inputTooLong {
                Text("Keep the practice text shorter, then try again.")
                    .font(.caption).foregroundStyle(PulseTheme.textSecondary)
            }
            Button("Finish practice") {
                guard canFinish, practiceOpen else { return }
                draft = ""
                practiceFocused = false
                completed = true
            }
            .buttonStyle(.bordered)
            .frame(minHeight: 44)
            .disabled(!canFinish)
            if completed {
                Label("Practice complete. Nothing was sent.", systemImage: "checkmark.circle")
                    .font(.footnote)
                    .foregroundStyle(accent)
            }
        }
        .padding(10)
        .background(accent.opacity(0.05), in: RoundedRectangle(cornerRadius: 12))
        .overlay(RoundedRectangle(cornerRadius: 12).strokeBorder(accent.opacity(0.20)))
    }

    private func clearPractice() {
        draft = ""
        completed = false
        inputTooLong = false
        practiceFocused = false
        practiceOpen = false
    }
}

private struct SettingsMagicRevealPractice: View {
    private enum Method: String, CaseIterable, Identifiable {
        case tap, swipe, shake, blow
        var id: Self { self }
        var title: String { rawValue.capitalized }
        var revealAction: String {
            switch self {
            case .tap: "Tap to practice"
            case .swipe: "Reveal without swiping"
            case .shake: "Simulate shake"
            case .blow: "Simulate blow"
            }
        }
    }

    let swipe: Bool
    let shake: Bool
    let blow: Bool
    let strength: String
    let accent: Color
    @State private var method: Method = .tap
    @State private var revealed = false
    @Environment(\.dynamicTypeSize) private var textSize
    @Environment(\.scenePhase) private var phase
    @Environment(\.accessibilityReduceMotion) private var systemReduced
    @Environment(\.pulseAnimationIntensity) private var intensity
    @AppStorage(PulsePrefs.reducedMotionKey) private var appReduced = false

    private var sensitivity: MagicGestureSensitivity { MagicGestureSensitivity(rawValue: strength) ?? .standard }
    private var canAnimate: Bool { !systemReduced && !appReduced && phase == .active && intensity != .still }

    var body: some View {
        let current = enabled(method) ? method : .tap
        let layout = textSize.isAccessibilitySize
            ? AnyLayout(VStackLayout(alignment: .leading, spacing: 4))
            : AnyLayout(HStackLayout(spacing: 5))
        VStack(alignment: .leading, spacing: 8) {
            Text("Practice Magic Gesture").font(.subheadline.weight(.semibold)).accessibilityAddTraits(.isHeader)
            layout {
                ForEach(Method.allCases) { option in
                    let selected = current == option
                    Button {
                        guard phase == .active, enabled(option), current != option else { return }
                        reset()
                        method = option
                    } label: {
                        Text(option.title).font(.subheadline.weight(selected ? .semibold : .regular))
                            .multilineTextAlignment(.center)
                            .frame(maxWidth: .infinity, minHeight: 44)
                            .background(accent.opacity(selected ? 0.16 : 0.04), in: RoundedRectangle(cornerRadius: 10))
                            .overlay(RoundedRectangle(cornerRadius: 10).strokeBorder(accent.opacity(selected ? 0.64 : 0.16)))
                    }
                    .buttonStyle(.plain)
                    .disabled(!enabled(option) || phase != .active)
                    .accessibilityAddTraits(selected ? .isSelected : [])
                }
            }
            SettingsPracticeEtching(revealed: revealed, gentle: intensity == .gentle || !canAnimate, ink: accent)
                .frame(height: 62)
                .accessibilityHidden(true)
                .magicRevealSwipe(enabled: current == .swipe && !revealed && phase == .active,
                                  sensitivity: sensitivity, reveal: reveal)
            Text(revealed ? "Practice sample revealed." : instruction(current))
                .font(.caption)
                .foregroundStyle(PulseTheme.textSecondary)
            Button(revealed ? "Reset practice" : current.revealAction) {
                if revealed { reset() } else { reveal() }
            }
            .buttonStyle(.bordered)
            .frame(minHeight: 44)
            .disabled(phase != .active)
            Text("This is a local preview. It never enables the microphone or motion sensors and sends nothing.")
                .font(.caption).foregroundStyle(.secondary)
        }
        .onChange(of: phase) { _, next in if next != .active { reset() } }
        .onChange(of: canAnimate) { _, allowed in if !allowed { reset() } }
        .onChange(of: swipe) { _, _ in reset() }
        .onChange(of: shake) { _, _ in reset() }
        .onChange(of: blow) { _, _ in reset() }
        .onChange(of: sensitivity) { _, _ in reset() }
        .onDisappear(perform: reset)
    }

    private func enabled(_ choice: Method) -> Bool {
        switch choice {
        case .tap: true
        case .swipe: swipe
        case .shake: shake
        case .blow: blow
        }
    }

    private func instruction(_ choice: Method) -> String {
        switch choice {
        case .tap: "Tap below to uncover the practice sample."
        case .swipe: "Swipe across the cover using your selected strength, or use the button below."
        case .shake: "Preview what a recognized shake would reveal. No movement is measured here."
        case .blow: "Preview what a recognized blow would reveal. The microphone stays off."
        }
    }

    private func reveal() {
        guard phase == .active, !revealed else { return }
        if canAnimate {
            withAnimation(.timingCurve(0.21, 0.70, 0.30, 1, duration: intensity == .gentle ? 0.32 : 0.51)) { revealed = true }
        } else { revealed = true }
    }

    private func reset() {
        var transaction = Transaction()
        transaction.disablesAnimations = true
        withTransaction(transaction) { revealed = false }
    }
}

private struct SettingsPracticeEtching: View {
    let revealed: Bool
    let gentle: Bool
    let ink: Color

    var body: some View {
        let frame = RoundedRectangle(cornerRadius: 13, style: .continuous)
        ZStack {
            frame.fill(Color.black.opacity(0.23))
            Canvas { context, size in
                let cx = size.width / 2, cy = size.height / 2
                var engraving = Path()
                engraving.move(to: CGPoint(x: cx - 48, y: cy))
                engraving.addQuadCurve(to: CGPoint(x: cx, y: cy - 10), control: CGPoint(x: cx - 25, y: cy - 10))
                engraving.addQuadCurve(to: CGPoint(x: cx + 48, y: cy), control: CGPoint(x: cx + 25, y: cy - 10))
                engraving.addQuadCurve(to: CGPoint(x: cx, y: cy + 10), control: CGPoint(x: cx + 25, y: cy + 10))
                engraving.addQuadCurve(to: CGPoint(x: cx - 48, y: cy), control: CGPoint(x: cx - 25, y: cy + 10))
                context.stroke(engraving, with: .color(ink.opacity(0.62)), lineWidth: 0.9)
                let cut = Path { shape in
                    shape.move(to: CGPoint(x: cx, y: cy - 15))
                    shape.addLine(to: CGPoint(x: cx + 12, y: cy))
                    shape.addLine(to: CGPoint(x: cx, y: cy + 15))
                    shape.addLine(to: CGPoint(x: cx - 12, y: cy))
                    shape.closeSubpath()
                }
                context.fill(cut, with: .linearGradient(Gradient(colors: [ink.opacity(0.75), ink.opacity(0.23)]),
                                                       startPoint: CGPoint(x: cx, y: cy - 15),
                                                       endPoint: CGPoint(x: cx, y: cy + 15)))
                context.stroke(cut, with: .color(ink.opacity(0.90)), lineWidth: 1)
            }
            .opacity(revealed ? 1 : 0)
            VStack(spacing: 3) {
                ForEach(0..<5) { row in
                    let step = CGFloat(row - 2)
                    Capsule().fill(LinearGradient(colors: [ink.opacity(0.08), ink.opacity(0.50), ink.opacity(0.14)],
                                                startPoint: .leading, endPoint: .trailing))
                        .frame(width: 94 - abs(step) * 12, height: 2)
                        .rotationEffect(.degrees(Double(step) * 7))
                        .offset(x: revealed && !gentle ? step * 12 : 0,
                                y: revealed && !gentle ? step * 6 : 0)
                }
            }
            .opacity(revealed ? 0 : 1)
            if !revealed { MagicFrostInk(progress: 0) }
        }
        .overlay(frame.strokeBorder(ink.opacity(0.31), lineWidth: 1))
        .clipShape(frame)
        .contentShape(frame)
    }
}

private struct SettingsSignalFacet: View {
    let flare: Bool
    let ink: Color

    var body: some View {
        Canvas { context, size in
            let center = CGPoint(x: size.width / 2, y: size.height / 2)
            func pt(_ x: CGFloat, _ y: CGFloat) -> CGPoint { CGPoint(x: center.x + x, y: center.y + y) }
            let outline = Path { shape in
                shape.move(to: pt(0, -9))
                shape.addLine(to: pt(flare ? 8 : 5, -2))
                shape.addLine(to: pt(flare ? 5 : 4, 5))
                shape.addLine(to: pt(0, 9))
                shape.addLine(to: pt(flare ? -5 : -4, 5))
                shape.addLine(to: pt(flare ? -8 : -5, -2))
                shape.closeSubpath()
            }
            let facet = Path { shape in
                shape.move(to: pt(0, -9)); shape.addLine(to: pt(2, -1))
                shape.addLine(to: pt(0, 9)); shape.addLine(to: pt(-2, -1)); shape.closeSubpath()
            }
            context.fill(outline, with: .color(ink.opacity(0.16)))
            context.fill(facet, with: .color(ink.opacity(0.30)))
            context.stroke(outline, with: .color(ink.opacity(0.82)), lineWidth: 0.85)
            let crease = Path { shape in
                shape.move(to: pt(flare ? -8 : -5, -2))
                shape.addLine(to: pt(0, 1))
                shape.addLine(to: pt(flare ? 8 : 5, -2))
            }
            context.stroke(crease, with: .color(ink.opacity(0.56)), lineWidth: 0.7)
        }
        .frame(width: 28, height: 28)
        .background(ink.opacity(0.07), in: RoundedRectangle(cornerRadius: 8))
        .accessibilityHidden(true)
        .allowsHitTesting(false)
    }
}

private struct ConnectionLimitEditor: View {
    private struct Review {
        let proposed: Int
        let usage: Int64?
    }

    let limit: Int
    let activeConnections: Int64?
    let disabled: Bool
    let save: (Int, Int64?) -> Void
    @State private var text: String
    @State private var review: Review?

    init(limit: Int, activeConnections: Int64?, disabled: Bool, save: @escaping (Int, Int64?) -> Void) {
        self.limit = limit
        self.activeConnections = activeConnections
        self.disabled = disabled
        self.save = save
        _text = State(initialValue: String(limit))
    }

    private var capacityLabel: String? {
        guard let count = activeConnections else { return nil }
        if limit == 0 { return "\(count) active · No limit" }
        if count >= Int64(limit) { return "\(count) active · At or above your limit. New accepts are paused." }
        return "\(count) of \(limit) used"
    }

    var body: some View {
        let value = Int32(text).map { Int($0) }
        VStack(alignment: .leading, spacing: 6) {
            Text("Connection limit").font(.subheadline.weight(.semibold))
            Text("Applies to future connections. Existing connections stay in place. Set 0 for no limit.")
                .font(.caption).foregroundStyle(PulseTheme.textSecondary)
            if let capacityLabel { Text(capacityLabel).font(.caption).foregroundStyle(PulseTheme.textSecondary) }
            TextField("Maximum connections", text: Binding(
                get: { text },
                set: { candidate in
                    if candidate.count <= 10 && candidate.utf8.allSatisfy({ (48...57).contains($0) }) {
                        text = candidate
                    }
                }
            )).keyboardType(.numberPad).textFieldStyle(.roundedBorder).disabled(disabled)
            if !text.isEmpty && value == nil {
                Text("Enter a smaller number.").font(.caption).foregroundStyle(.red)
            }
            Button("Save limit") {
                guard let value else { return }
                if value > 0, activeConnections.map({ $0 >= Int64(value) }) ?? true {
                    review = Review(proposed: value, usage: activeConnections)
                } else { save(value, activeConnections) }
            }.disabled(disabled || value == nil || value == limit)
        }
        .alert("Review connection limit", isPresented: Binding(
            get: { review != nil },
            set: { if !$0 { review = nil } }
        ), presenting: review) { reviewed in
            if reviewed.usage == activeConnections && !disabled {
                Button("Save limit") { save(reviewed.proposed, reviewed.usage) }
            }
            Button("Keep editing", role: .cancel) {}
        } message: { reviewed in
            if reviewed.usage != activeConnections {
                Text("Connection usage changed. Close this review and check the new usage before saving.")
            } else if let count = reviewed.usage {
                Text("You have \(count) active connections. A limit of \(reviewed.proposed) pauses new accepts until usage is below it. Existing connections stay.")
            } else {
                Text("Current usage is unavailable. A limit of \(reviewed.proposed) pauses new accepts if usage reaches it. Existing connections stay.")
            }
        }
    }
}

private struct AnuxeveOfflineHelpCenter: View {
    private struct Article: Identifiable {
        let id: String
        let title: String
        let category: String
        let answer: String
        let searchWords: [String]

        init(_ id: String, _ title: String, _ category: String, _ keywords: String, _ answer: String) {
            self.id = id
            self.title = title
            self.category = category
            self.answer = answer
            self.searchWords = AnuxeveOfflineHelpCenter.words("\(title) \(category) \(keywords) \(answer)")
        }
    }

    @State private var expanded = false
    @State private var query = ""
    @State private var topic: String?
    @State private var openedArticle: String?
    @FocusState private var searching: Bool
    @Environment(\.accessibilityReduceMotion) private var systemReduced
    @Environment(\.pulseAnimationIntensity) private var intensity
    @Environment(\.scenePhase) private var phase
    @AppStorage(PulsePrefs.reducedMotionKey) private var appReduced = false

    private var topics: [String] {
        Self.articles.reduce(into: []) { values, article in
            if !values.contains(article.category) { values.append(article.category) }
        }
    }

    private var sealMotion: Animation? {
        guard phase == .active, !systemReduced, !appReduced, intensity != .still else { return nil }
        return .timingCurve(0.2, 0.78, 0.24, 1, duration: intensity == .gentle ? 0.14 : 0.23)
    }


    nonisolated private static func words(_ value: String) -> [String] {
        value.folding(options: [.caseInsensitive, .diacriticInsensitive], locale: Locale(identifier: "en_US_POSIX"))
            .components(separatedBy: CharacterSet.alphanumerics.inverted)
            .filter { !$0.isEmpty }
    }

    private static let articles: [Article] = [
        Article("password", "Reset a forgotten password", "Account", "login sign in recover email otp code", "On the sign-in screen, choose Forgot password? Enter the recovery code there. Never send a recovery code or password to support."),
        Article("drafts", "Find drafts and queued messages", "Chat", "offline pending outbox retry unsent discard", "Open Settings → Chat → Drafts & outbox. Review a saved draft or queued send before discarding it. A send already in progress may still arrive."),
        Article("timer", "Set an auto-delete timer", "Chat", "disappearing message expiry retention delete", "Open Settings → Chat → Auto-delete timer and choose a chat to review its setting. Changes apply to new messages; they do not reset earlier messages."),
        Article("audience", "Review your story audience", "Connections", "starlink stories visibility privacy close friends circle audience", "Open Settings → Privacy & Security → Story audience & close friends to review the default and manage your circle. Check the audience shown in the Story composer before posting."),
        Article("requests", "Manage Spark and Flare requests", "Connections", "pending follow followers approval auto accept rules cap limit", "Open Settings → Connections to review which requests you allow, active auto-accept rules, and your connection limit. Lowering the limit keeps existing connections."),
        Article("notifications", "Use quiet hours", "Notifications", "mute notifications sound vibration night do not disturb dnd", "Open Settings → Notifications → Quiet hours to choose the time window. Device notification permissions and alert settings still apply."),
        Article("blocked", "Review blocked accounts", "Privacy", "block unblock safety direct chat", "Open Settings → Privacy & Security → Blocked accounts to review the list. Blocking prevents the account from messaging you in direct chats."),
        Article("issue", "Report an app issue", "Support", "bug crash error broken feedback diagnostics screenshots", "In Settings → Support, choose Report an issue. Describe what happened, what you expected, and how to reproduce it. Review your text before sending. Anuxeve does not attach logs or screenshots."),
        Article("support-send", "Check an unconfirmed support send", "Support", "ticket pending submitted duplicate retry recovery request missing not sent", "In Settings → Support, choose Check last send. It looks for your original request or reply without sending it again. If the server hasn’t confirmed it yet, wait and check again. Stopping tracking does not cancel the send."),
        Article("voice", "Use voice to navigate chats", "Accessibility", "voice access voice control speech labels numbers dictate accessibility talk hands free", "Open Settings → Accessibility → Voice controls for device setup and chat command names. Anuxeve does not listen for commands."),
        Article("photo-policy", "Control when chat photos load", "Data & Storage", "image wifi cellular data metered manual download jpeg photo quality", "Review Chat photos in Settings → Data & Storage. Choose Unmetered to limit automatic loading or Manually to choose each photo yourself. Photos you send is separate and doesn’t change GIFs or files."),
        Article("signins", "Review your signed-in devices", "Account", "sessions device revoke login stolen unknown expiration passcode", "Open Account security from Settings to review sign-ins. If you don’t recognize a sign-in, select that exact row, review it, then revoke it. If the review expires, refresh before continuing."),
        Article("cache", "Clear the network cache", "Data & Storage", "storage disk downloaded photos images network space clear cache", "Open Settings → Data & Storage → Clear network cache. This clears replaceable network responses, not chats, drafts, or saved attachments."),
    ]

    private var results: [Article] {
        let words = Set(Self.words(query))
        return Self.articles.filter { article in
            (topic == nil || topic == article.category) &&
                words.allSatisfy { word in article.searchWords.contains { $0.hasPrefix(word) } }
        }
    }

    var body: some View {
        DisclosureGroup(isExpanded: $expanded) {
            if expanded {
                let matches = results
                VStack(alignment: .leading, spacing: 10) {
                    Text("Guides are available offline. Searching doesn’t send anything to support.")
                        .font(.footnote).foregroundStyle(PulseTheme.textSecondary)
                    TextField("Search help", text: Binding(get: { query }, set: { value in
                        query = String(value.prefix(120))
                        openedArticle = nil
                    }))
                    .focused($searching)
                    .textFieldStyle(.roundedBorder)
                    .autocorrectionDisabled()
                    .textInputAutocapitalization(.never)
                    if !query.isEmpty {
                        Button("Clear search") { query = ""; openedArticle = nil }
                    }
                    Picker("Filter help by topic", selection: $topic) {
                        Text("All topics").tag(nil as String?)
                        ForEach(topics, id: \.self) { Text($0).tag(Optional($0)) }
                    }
                    .pickerStyle(.menu)
                    .onChange(of: topic) { _, _ in
                        searching = false
                        openedArticle = nil
                    }
                    Text(matches.isEmpty ? "No guides match. Try another search or choose All topics." :
                         matches.count == 1 ? "1 guide" : "\(matches.count) guides")
                        .font(.footnote).foregroundStyle(PulseTheme.textSecondary)
                    ForEach(matches) { article in
                        let isOpen = openedArticle == article.id
                        DisclosureGroup(isExpanded: Binding(get: { isOpen }, set: { open in
                            searching = false
                            if open { openedArticle = article.id }
                            else if openedArticle == article.id { openedArticle = nil }
                        })) {
                            Text(article.answer)
                                .font(.body).foregroundStyle(PulseTheme.titleOnPanel)
                                .frame(maxWidth: .infinity, alignment: .leading)
                                .padding(.top, 6)
                        } label: {
                            VStack(alignment: .leading, spacing: 3) {
                                Text(article.category).font(.caption2).foregroundStyle(PulseTheme.textSecondary)
                                Text(article.title).font(.subheadline.weight(.semibold))
                                    .foregroundStyle(PulseTheme.titleOnPanel)
                            }
                            .frame(minHeight: 44, alignment: .leading)
                        }
                        .padding(.horizontal, 12)
                        .modifier(PulseBotanicalPanelChrome())
                    }
                }
                .padding(.vertical, 6)
            }
        } label: {
            HStack(spacing: 10) {
                HelpGuideSeal(reveal: expanded ? 1 : 0)
                    .stroke(PulseTheme.emberLabelInk(fallback: .accentColor), style: StrokeStyle(lineWidth: 1.15, lineJoin: .round))
                    .frame(width: 27, height: 27)
                    .animation(sealMotion, value: expanded)
                    .accessibilityHidden(true)
                Text("Help Center").font(.subheadline.weight(.semibold))
                    .foregroundStyle(PulseTheme.titleOnPanel)
            }
            .frame(minHeight: 44)
        }
        // Browsing state belongs only to this open panel.
        .onChange(of: expanded) { _, isOpen in
            if !isOpen { searching = false; query = ""; topic = nil; openedArticle = nil }
        }
    }
}

private struct HelpGuideSeal: Shape {
    var reveal: CGFloat

    var animatableData: CGFloat {
        get { reveal }
        set { reveal = newValue }
    }

    func path(in rect: CGRect) -> Path {
        let u = min(rect.width, rect.height) / 24
        func point(_ x: CGFloat, _ y: CGFloat) -> CGPoint {
            CGPoint(x: rect.midX + (x - 12) * u, y: rect.midY + (y - 12) * u)
        }
        return Path { path in
            path.move(to: point(12, 1))
            let corners: [(CGFloat, CGFloat)] = [(22, 7), (22, 17), (12, 23), (2, 17), (2, 7)]
            for (x, y) in corners {
                path.addLine(to: point(x, y))
            }
            path.closeSubpath()
            let fold = 10 - 3 * reveal
            path.move(to: point(12, 7))
            path.addLine(to: point(fold, 10))
            path.addLine(to: point(fold, 15))
            path.addLine(to: point(12, 17))
            path.addLine(to: point(24 - fold, 15))
            path.addLine(to: point(24 - fold, 10))
            path.closeSubpath()
            path.move(to: point(12, 7))
            path.addLine(to: point(12, 17))
        }
    }
}

@MainActor
private struct AnuxeveSupportPanel:View{
 @ObservedObject var session:PulseSession
 @State private var data:AnuxeveSupportReceipt?
 @State private var subject=""
 @State private var requestMessage=""
 @State private var category="help"
 @State private var followedUp=false
 @State private var destination: Destination = .general
 @State private var replyDrafts:[String:String]=[:]
 @State private var unresolved:AnuxeveSupportOperation?
 @State private var draftOperation:AnuxeveSupportOperation?
 @State private var journalReady=false
 @State private var confirmForget=false
 @State private var busy=false
 @State private var error:String?
 @State private var issueReview:IssueReview?
 @State private var confirmClose=false
 @State private var closeReview:CloseReview?
 @State private var closeNeedsRefresh=false
 @Environment(\.scenePhase) private var scenePhase
 private enum Destination: String, CaseIterable {
  case general, membership, legacyTeam
  var title:String {
   switch self {
   case .general: "General support"
   case .membership: "Membership support"
   case .legacyTeam: "Legacy community team"
   }
  }
 }
 private func available(_ target:Destination)->Bool{
  switch target {
  case .general: true
  case .membership: data?.membershipSupport==true
  case .legacyTeam: data?.legacyTeamSupport==true
  }
 }
 private func destinationOf(_ ticket:AnuxeveSupportTicket)->Destination{
  ticket.legacyTeamLane==true ? .legacyTeam : ticket.membershipLane==true ? .membership : .general
 }
 private struct IssueReview: Identifiable {
  let id = UUID()
  let owner:String, gateway:URL, epoch:UUID
  let subject:String, message:String
  let destination:Destination
 }
 private struct CloseReview{
  let owner:String, gateway:URL, epoch:UUID
  let ticket:String, version:String, subject:String
 }
 @State private var failedRead=false
 @State private var loadTarget:String?
 @State private var loadCursor:String?
 @State private var requestsCursor:String?
 @Environment(\.pulseBotanicalTheme) private var botanicalTheme
 @FocusState private var focused: Field?
 private enum Field:Hashable{case subject,details,reply}
 private var accent:Color{botanicalTheme.seasonalAppearance == nil ? PulseTheme.accent : PulseTheme.emberGlowTop}
 private var supportsRecovery:Bool{data?.messageReceiptVersion==1&&data?.recoveryVersion==1}
 private var canConfirmMessages:Bool{supportsRecovery&&journalReady&&unresolved==nil&&scenePhase == .active}
 private var seasonal:Bool{botanicalTheme.seasonalAppearance != nil}
 var body:some View{
  VStack(alignment:.leading,spacing:10){
   Text(category == "issue" ? "Report an issue" : "Contact support")
    .font(.headline).accessibilityAddTraits(.isHeader)
   Text("Contact support or report an issue. Elite and Legacy requests receive queue priority. Never include passwords or payment details.").font(.caption).foregroundStyle(.secondary)
   if let error{Text(error).font(.caption).foregroundStyle(.red)}
   if !journalReady,!busy{
    Text("Support send recovery is unavailable on this device.").font(.caption).foregroundStyle(.secondary)
    Button("Retry opening recovery"){reloadJournal()}
   }
   if let unresolved{
    Text("A previous send hasn’t been reconciled. Checking does not resend it.").font(.caption).foregroundStyle(.secondary)
    Button("Check last send"){Task{await checkLastSend(unresolved)}}.disabled(busy||scenePhase != .active)
    Button("Stop tracking on this device"){confirmForget=true}.disabled(busy||scenePhase != .active)
   }
   if data != nil,!supportsRecovery{
    Text("This server can show requests but can’t confirm new messages. Update the server to send.").font(.caption).foregroundStyle(.secondary)
   }
   if let ticket=data?.ticket{
    Button("Back to requests"){Task{await load(nil,cursor:requestsCursor)}}.disabled(busy)
    Text(ticket.subject).font(.subheadline.weight(.semibold))
    if destinationOf(ticket) != .general { Text(destinationOf(ticket).title).font(.caption.weight(.semibold)).foregroundStyle(accent) }
    let priorities = ["Standard", "Elite priority", "Legacy priority"]
    let priority = priorities.indices.contains(ticket.priority) ? priorities[ticket.priority] : "Priority unavailable"
    Text(ticket.state.capitalized+" · "+priority).font(.caption)
    ForEach(data?.messages ?? []){m in VStack(alignment:.leading,spacing:3){Text(m.role=="staff" ? destinationOf(ticket).title:"You").font(.caption).foregroundStyle(.secondary);Text(m.body).font(.subheadline)}}
    if !subject.isEmpty || !requestMessage.isEmpty {
     Text("Your new request draft is kept while you browse.").font(.caption).foregroundStyle(.secondary)
    }
    let reply=replyDrafts[ticket.id] ?? ""
    let remaining=data?.remainingThreadMessages
    let threadFull=remaining==0
    let closed=ticket.state=="closed"
    if threadFull || closed {
      Text(closed ? "This request is closed. Its messages are still available." :
            "This request is full. Its messages are still available.")
       .font(.caption).foregroundStyle(.secondary)
      if !subject.isEmpty || !requestMessage.isEmpty {
       Text("Finish your existing new request draft before preparing a follow-up.")
        .font(.caption).foregroundStyle(.secondary)
      }else{
       Button(reply.isEmpty ? "Prepare follow-up" : "Copy reply into follow-up"){
        Task{await prepareFollowUp(ticket)}
       }.buttonStyle(.bordered).disabled(busy || !journalReady || unresolved != nil || scenePhase != .active)
      }
    }else if let remaining,remaining<=5{
     Text(remaining==1 ? "1 message slot left in this request." : "\(remaining) message slots left in this request.")
      .font(.caption).foregroundStyle(.secondary)
    }
    if !closed {
     let laneAllowsReply=ticket.legacyTeamLane != true || data?.legacyTeamCanReply == true
     let canReplyHere=laneAllowsReply && !threadFull
     if !laneAllowsReply {
      Text("This thread is read-only for you. General support is still available.").font(.caption).foregroundStyle(.secondary)
     }
     if !threadFull || !reply.isEmpty {
      supportField("Reply",field:.reply){
       TextField("Reply",text:Binding(get:{replyDrafts[ticket.id] ?? ""},set:{value in
        guard !busy,unresolved==nil,data?.ticket?.id==ticket.id,data?.ticket?.state=="open" else{return}
        replyDrafts[ticket.id]=value.isEmpty ? nil : value
       }),axis:.vertical).lineLimit(2...5).focused($focused,equals:.reply).disabled(!canReplyHere)
      }
     }
     if !threadFull {
      Button("Send reply"){Task{await write("reply",replyTo:ticket.id)}}.buttonStyle(.borderedProminent).tint(accent)
       .disabled(busy || !canConfirmMessages || !canReplyHere || reply.trimmingCharacters(in:.whitespacesAndNewlines).isEmpty||reply.unicodeScalars.count>2000)
     }
     if let revision=ticket.closeReview,!closeNeedsRefresh,data?.staff==false{
      Button("Close request",role:.destructive){
       guard let owner=session.viewer?.id,scenePhase == .active,session.ready else{return}
       closeReview=CloseReview(owner:owner,gateway:session.api.baseURL,epoch:session.sessionGeneration,
                               ticket:ticket.id,version:revision,subject:ticket.subject)
       confirmClose=true
      }.disabled(busy||scenePhase != .active)
     }else if closeNeedsRefresh{
      Text("Refresh before closing this request.").font(.caption).foregroundStyle(.secondary)
     }else{
      Text("Reviewed closing isn’t available on this server.").font(.caption).foregroundStyle(.secondary)
     }
    }
   }else{
    if let page=data{
     if page.tickets.isEmpty{
      Text(page.pageCursor==nil ? "No support requests yet." : "No older requests on this page.").font(.caption).foregroundStyle(.secondary)
     }
     ForEach(page.tickets){t in Button(t.subject+" · "+t.state+(destinationOf(t) != .general ? " · "+destinationOf(t).title : "")){Task{await load(t.id)}}.disabled(busy)}
     if page.pageCursor != nil{
      Button("Most recent requests"){Task{await load(nil)}}.disabled(busy)
     }
     if let next=page.nextCursor{
      Button("Older requests"){Task{await load(nil,cursor:next)}}.disabled(busy)
     }
    }
    // Draft and preview an issue locally, even if support hasn't loaded.
    Group{
     if category != "issue"{
      Button("Report an issue"){category="issue"}.buttonStyle(.bordered).disabled(busy || unresolved != nil)
     }else{
      Text("Describe what happened, what you expected, and how to reproduce it. Only the text you enter is sent. Don’t include passwords or recovery codes.")
       .font(.caption).foregroundStyle(.secondary)
     }
     if followedUp{
      Text("Follow-up draft ready. Review it before sending.").font(.caption).foregroundStyle(.secondary)
     }
     if data == nil {
      Text("You can write a draft now. Reconnect and load support before sending.")
       .font(.caption).foregroundStyle(.secondary)
     }
     let destinations=Destination.allCases.filter{available($0)||$0==destination}
     if destinations.count>1 {
      Picker("Send to",selection:$destination){
       ForEach(destinations,id:\.self){target in Text(target.title).tag(target).disabled(!available(target))}
      }.pickerStyle(.menu).disabled(busy || unresolved != nil)
      if !available(destination) {
       Text("That team is unavailable. Your draft is unchanged. Choose an available destination before sending.")
        .font(.caption).foregroundStyle(.secondary)
      }else if destination == .legacyTeam {
       Text("Contact the authorized Anuxeve community team privately.").font(.caption).foregroundStyle(.secondary)
      }
     }
     Picker("Category",selection:$category){ForEach(["help","issue","account","billing"],id:\.self){Text($0.capitalized).tag($0)}}.disabled(busy || unresolved != nil)
     supportField("Subject",field:.subject){TextField("Subject",text:$subject).focused($focused,equals:.subject)}
     supportField("Details",field:.details){TextField("Details",text:$requestMessage,axis:.vertical).lineLimit(3...6).focused($focused,equals:.details)}
     Button(category == "issue" ? "Review issue report" : "Submit request"){
      if category == "issue",let owner=session.viewer?.id {
       focused=nil
       issueReview=IssueReview(owner:owner,gateway:session.api.baseURL,epoch:session.sessionGeneration,
                               subject:subject.trimmingCharacters(in:.whitespacesAndNewlines),
                               message:requestMessage.trimmingCharacters(in:.whitespacesAndNewlines),destination:destination)
      }else{Task{await write("create")}}
     }.buttonStyle(.borderedProminent).tint(accent)
      .disabled(busy || unresolved != nil || scenePhase != .active || (category != "issue" && !canConfirmMessages) || !available(destination) ||
               subject.trimmingCharacters(in:.whitespacesAndNewlines).isEmpty ||
               requestMessage.trimmingCharacters(in:.whitespacesAndNewlines).isEmpty ||
               subject.unicodeScalars.count>120 || requestMessage.unicodeScalars.count>2000)
    }
   }
   if busy{
    ProgressView(data == nil ? "Loading support…" : "Updating support…").tint(accent)
   }else{
    Button(failedRead ? "Retry loading support" : "Refresh support"){Task{await load(failedRead ? loadTarget : data?.ticket?.id,cursor:failedRead ? loadCursor : (data?.ticket == nil ? requestsCursor : nil))}}
   }
  }
  .frame(maxWidth:.infinity,alignment:.leading)
  .modifier(PulseBotanicalPanelChrome())
  .task(id:session.sessionGeneration){reloadJournal();await load(nil)}
  .onChange(of:scenePhase){_,phase in
   if phase != .active {confirmClose=false;closeReview=nil;confirmForget=false;issueReview=nil}
  }
  .sheet(item:$issueReview){report in
   NavigationStack{
    ScrollView{
     VStack(alignment:.leading,spacing:12){
      Text("This goes to " + report.destination.title + ". No logs or screenshots are attached.").font(.footnote)
      if !canConfirmMessages {
       Text("Reconnect and load support before sending.").font(.footnote).foregroundStyle(.secondary)
      }
      Text(report.subject).font(.headline)
      Text(report.message).font(.body).textSelection(.enabled)
     }.frame(maxWidth:.infinity,alignment:.leading).padding()
    }
    .navigationTitle("Review issue report").navigationBarTitleDisplayMode(.inline)
    .toolbar{
     ToolbarItem(placement:.cancellationAction){Button("Keep editing"){issueReview=nil}}
     ToolbarItem(placement:.confirmationAction){
      Button("Send"){issueReview=nil;Task{await write("create",report:report)}}
       .disabled(busy || !canConfirmMessages || !available(report.destination)).accessibilityLabel("Send issue report")
     }
    }
   }
  }
  .alert("Stop tracking this send?",isPresented:$confirmForget,presenting:unresolved){reference in
   Button("Stop tracking",role:.destructive){forgetLastSend(reference)}
   Button("Keep tracking",role:.cancel){}
  }message:{_ in
   Text("This does not cancel the request. It may still arrive, and sending again could create a duplicate.")
  }
  .confirmationDialog("Close this support request?",isPresented:$confirmClose,titleVisibility:.visible,presenting:closeReview){review in
   Button("Close request",role:.destructive){closeReview=nil;Task{await close(review)}}
   Button("Cancel",role:.cancel){closeReview=nil}
  }message:{review in
   Text("“\(review.subject)” will remain readable, but you won’t be able to reply.")
  }
 }
 private func supportField<Content:View>(_ label:String,field:Field,@ViewBuilder content:()->Content)->some View{
  let shape=RoundedRectangle(cornerRadius:12,style:.continuous)
  return VStack(alignment:.leading,spacing:4){
   Text(label).font(.caption.weight(.semibold))
    .foregroundStyle(PulseTheme.emberLabelInk(fallback:PulseTheme.textSecondary))
    .accessibilityHidden(true)
   content()
    .textFieldStyle(.plain)
    .tint(accent)
    .foregroundStyle(PulseTheme.titleOnPanel)
    .padding(10)
    .frame(minHeight:44)
    .background(shape.fill(seasonal ? PulseTheme.emberQuietFill(fallback:.clear) : Color.secondary.opacity(0.1)))
    .overlay(shape.strokeBorder(focused==field ? accent : PulseTheme.hairlineStrong).allowsHitTesting(false))
  }
  .disabled(busy||unresolved != nil)
 }
 @discardableResult
 private func load(_ id:String?,cursor:String?=nil)async -> Bool{
  guard !busy,let owner=session.viewer?.id else{return false}
  busy=true;error=nil;failedRead=false;loadTarget=id;loadCursor=cursor
  let epoch=session.sessionGeneration,api=session.api
  defer{busy=false}
  do{
   let receipt=try await api.anuxeveSupport(ticketId:id,cursor:cursor)
   guard !Task.isCancelled,session.sessionGeneration==epoch,session.viewer?.id==owner,session.api.baseURL==api.baseURL else{return false}
   if id == nil { requestsCursor = receipt.pageCursor }
   if data?.ticket?.id != receipt.ticket?.id{focused=nil}
   data=receipt;confirmClose=false;closeReview=nil;closeNeedsRefresh=false
   return true
  }catch{
   guard !Task.isCancelled,session.sessionGeneration==epoch,session.viewer?.id==owner,session.api.baseURL==api.baseURL else{return false}
   failedRead=true;self.error="Couldn't load support. Your draft is unchanged."
   return false
  }
 }
 private func prepareFollowUp(_ ticket:AnuxeveSupportTicket)async{
  guard !busy,journalReady,unresolved==nil,subject.isEmpty,requestMessage.isEmpty,
        scenePhase == .active,session.ready,let owner=session.viewer?.id,
        data?.ticket?.id==ticket.id,(data?.ticket?.state=="closed" || data?.remainingThreadMessages==0) else{return}
  let epoch=session.sessionGeneration,gateway=session.api.baseURL
  let reply=replyDrafts[ticket.id] ?? ""
  guard await load(nil,cursor:requestsCursor),!Task.isCancelled,session.ready,
        session.viewer?.id==owner,session.sessionGeneration==epoch,session.api.baseURL==gateway,
        scenePhase == .active,unresolved==nil,data?.ticket==nil,subject.isEmpty,requestMessage.isEmpty else{return}
  subject=ticket.subject
  requestMessage=reply
  category=["help","issue","account","billing"].contains(ticket.category) ? ticket.category : "help"
  // Do not silently redirect a draft if its original queue is unavailable.
  destination=destinationOf(ticket)
  followedUp=true
 }
 private func close(_ review:CloseReview)async{
  func current()->Bool{
   session.ready && session.viewer?.id==review.owner && session.sessionGeneration==review.epoch &&
   session.api.baseURL==review.gateway
  }
  guard !busy,!closeNeedsRefresh,current(),scenePhase == .active,data?.staff==false,
        let ticket=data?.ticket,ticket.id==review.ticket,ticket.state=="open",ticket.closeReview==review.version else{return}
  let api=session.api
  let input=AnuxeveSupportWrite(action:"close",ticketId:review.ticket,clientId:UUID().uuidString,closeReview:review.version)
  busy=true;error=nil;failedRead=false
  defer{busy=false}
  do{
   let receipt=try await api.anuxeveSupportWrite(input)
   guard !Task.isCancelled,current() else{return}
   guard receipt.ownerId==review.owner,!receipt.staff,receipt.ticket?.id==review.ticket,receipt.ticket?.state=="closed",
         receipt.closedFromReview==review.version,receipt.closeClientId==input.clientId else{
    closeNeedsRefresh=true
    error="Close not confirmed. Refresh the request and review it before trying again."
    return
   }
   data=receipt;focused=nil
  }catch{
   guard !Task.isCancelled,current() else{return}
   closeNeedsRefresh=true
   self.error="Close not confirmed. Refresh the request and review it before trying again."
  }
 }
 private func recoveryJournal()->PulseSupportOperationJournal?{
  guard session.ready,let owner=session.viewer?.id else{return nil}
  return PulseSupportOperationJournal(owner:owner,gateway:session.api.baseURL)
 }
 private func reloadJournal(){
  guard let journal=recoveryJournal() else{journalReady=false;return}
  do{unresolved=try journal.pending();journalReady=true}
  catch{journalReady=false}
 }
 private func sameAccount(_ journal:PulseSupportOperationJournal,_ epoch:UUID)->Bool{
  session.ready&&session.sessionGeneration==epoch&&session.viewer?.id==journal.owner&&session.api.baseURL==journal.gateway
 }
 private func clearSentDraft(_ reference:AnuxeveSupportOperation){
  if reference.action=="create"{subject="";requestMessage="";destination = .general;followedUp=false}
  else if reference.action=="reply"{replyDrafts.removeValue(forKey:reference.ticketId)}
 }
 private func write(_ action:String,report:IssueReview?=nil,replyTo:String?=nil)async{
  guard !busy,canConfirmMessages,let journal=recoveryJournal() else{return}
  let epoch=session.sessionGeneration,api=session.api
  if action=="create",!available(destination){return}
  if action=="reply",data?.ticket?.legacyTeamLane==true,data?.legacyTeamCanReply != true{return}
  if action=="create",category=="issue"{
   guard let report,data?.ticket==nil,report.owner==journal.owner,report.gateway==journal.gateway,report.epoch==epoch,
         report.subject==subject.trimmingCharacters(in:.whitespacesAndNewlines),
         report.message==requestMessage.trimmingCharacters(in:.whitespacesAndNewlines),report.destination==destination else{return}
  }else if report != nil{return}
  let outboundBody:String
  if action=="reply"{
   guard let replyTo,data?.ticket?.id==replyTo,data?.ticket?.state=="open",data?.remainingThreadMessages != 0 else{return}
   outboundBody=(replyDrafts[replyTo] ?? "").trimmingCharacters(in:.whitespacesAndNewlines)
  }else{
   guard data?.ticket==nil,!subject.trimmingCharacters(in:.whitespacesAndNewlines).isEmpty,
         subject.unicodeScalars.count<=120 else{return}
   outboundBody=report?.message ?? requestMessage.trimmingCharacters(in:.whitespacesAndNewlines)
  }
  guard !outboundBody.isEmpty,outboundBody.unicodeScalars.count<=2000 else{return}
  let reference=AnuxeveSupportOperation(action:action,clientId:UUID().uuidString,ticketId:replyTo ?? "")
  guard reference.valid else{return}
  let input=AnuxeveSupportWrite(action:action,ticketId:reference.ticketId,clientId:reference.clientId,
   subject:action=="create" ? (report?.subject ?? subject.trimmingCharacters(in:.whitespacesAndNewlines)) : "",category:category,
   body:outboundBody,messageReceiptVersion:1,membershipLane:action=="create" && destination == .membership,
   legacyTeamLane:action=="create" && destination == .legacyTeam)
  busy=true;error=nil;failedRead=false
  defer{busy=false}
  do{
   try journal.record(reference)
   draftOperation=reference;unresolved=reference
   guard !Task.isCancelled,sameAccount(journal,epoch),scenePhase == .active else{return}
   let receipt=try await api.anuxeveSupportWrite(input)
   guard !Task.isCancelled,sameAccount(journal,epoch) else{return}
   data=receipt;clearSentDraft(reference);draftOperation=nil;focused=nil
   do{try journal.remove(reference);unresolved=nil}
   catch{self.error="The send was accepted, but tracking couldn’t be cleared. Check the last send."}
  }catch{
   guard !Task.isCancelled,sameAccount(journal,epoch) else{return}
   reloadJournal()
   self.error="Send not confirmed. Check the last send before trying again."
  }
 }
 private func checkLastSend(_ reference:AnuxeveSupportOperation)async{
  guard !busy,unresolved==reference,scenePhase == .active,let journal=recoveryJournal() else{return}
  let epoch=session.sessionGeneration,api=session.api
  busy=true;error=nil;failedRead=false
  defer{busy=false}
  do{
   let proof=try await api.anuxeveSupportOperation(reference)
   guard !Task.isCancelled,sameAccount(journal,epoch) else{return}
   guard proof.state=="accepted",let id=proof.ticketId else{
    error="The server hasn’t confirmed this send. It could still arrive."
    return
   }
   guard let receipt=try? await api.anuxeveSupport(ticketId:id),receipt.messages.contains(where:{$0.id==proof.messageId&&$0.role=="user"}) else{
    if !Task.isCancelled,sameAccount(journal,epoch){error="The send was accepted, but the request couldn’t be opened. Check again to load it."}
    return
   }
   guard !Task.isCancelled,sameAccount(journal,epoch) else{return}
   try journal.remove(reference)
   data=receipt;unresolved=nil;focused=nil
   if draftOperation==reference{clearSentDraft(reference);draftOperation=nil}
   error="Last send confirmed."
  }catch{
   if !Task.isCancelled,sameAccount(journal,epoch){self.error="Couldn’t check the last send. No message was resent."}
  }
 }
 private func forgetLastSend(_ reference:AnuxeveSupportOperation){
  guard !busy,unresolved==reference,scenePhase == .active,let journal=recoveryJournal() else{return}
  do{
   try journal.remove(reference);unresolved=nil
   if draftOperation==reference{draftOperation=nil}
   error="Stopped tracking the last send on this device."
  }catch{self.error="Couldn’t stop tracking the last send."}
 }
}

@MainActor
private struct RoomTimerSettingsPicker: View {
    @ObservedObject var session: PulseSession
    @Environment(\.dismiss) private var dismiss
    @Environment(\.scenePhase) private var phase
    @State private var page: ReviewedRooms?
    @State private var query = ""
    @State private var selected: SelectedRoom?
    @State private var loadError: String?
    @State private var retry = 0
    @State private var readTicket: UUID?
    @State private var pickerOwner: TimerPickerOwner?
    @State private var visible = true
    @State private var sheetVisit = UUID()

    private struct TimerPickerOwner {
        let visit: UUID
        let epoch: UUID
        let client: PulseAPIClient
        let viewerID: String
    }
    private struct ReviewedRooms {
        let id = UUID()
        let owner: TimerPickerOwner
        let rows: [WireConversationSummary]
        let expiresAt: TimeInterval
    }
    private struct SelectedRoom {
        let id = UUID()
        let owner: TimerPickerOwner
        let room: WireConversationSummary
    }

    var body: some View {
        let opening = sheetVisit
        return NavigationStack {
            List {
                if let selected, owns(selected.owner) {
                    NativeDisappearingTimer(room: selected.room.id, session: session, reviewBeforeSaving: true) {}
                        .id(selected.id)
                } else if let shown = page, current(shown) {
                    let needle = query.trimmingCharacters(in: .whitespacesAndNewlines)
                    let filterReady = withinFilterBudget(needle)
                    let filtered = filterReady ? shown.rows.filter { matches($0, owner: shown.owner.viewerID, needle: needle) } : []
                    if !shown.rows.isEmpty {
                        TextField("Search chats", text: SwiftUI.Binding<String>(get: { current(shown) ? query : "" }, set: {
                            if current(shown) { query = $0 }
                        })).autocorrectionDisabled().accessibilityLabel("Search chats")
                    }
                    if !filterReady { Text("Shorten the chat filter to see matches. Nothing was removed from your text.").foregroundStyle(.secondary) }
                    else if filtered.isEmpty { Text(shown.rows.isEmpty ? "No chats available." : "No matching chats.").foregroundStyle(.secondary) }
                    ForEach(filtered, id: \.id) { room in
                        Button {
                            let currentNeedle = query.trimmingCharacters(in: .whitespacesAndNewlines)
                            guard current(shown), withinFilterBudget(currentNeedle), let exact = page?.rows.first(where: { $0.id == room.id }),
                                  matches(exact, owner: shown.owner.viewerID, needle: currentNeedle) else { return }
                            page = nil; readTicket = nil; query = ""
                            selected = SelectedRoom(owner: shown.owner, room: exact)
                        } label: {
                            VStack(alignment: .leading, spacing: 3) {
                                Text(title(for: room, owner: shown.owner.viewerID))
                                Text(room.broadcastMode == true ? "Channel" : room.isGroup ? "Group chat" : "Direct chat")
                                    .font(.caption).foregroundStyle(.secondary)
                            }
                        }
                    }
                } else if let loadError {
                    Text(loadError).foregroundStyle(.secondary)
                    Button("Reload chats") { if visible && phase == .active { retry += 1 } }
                } else { ProgressView().accessibilityLabel("Loading chats") }
            }
            .navigationTitle(selected.flatMap { owns($0.owner) ? title(for: $0.room, owner: $0.owner.viewerID) : nil } ?? "Auto-delete timer")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                if let choice = selected, owns(choice.owner) {
                    ToolbarItem(placement: .cancellationAction) {
                        Button("Chats") {
                            guard selected?.id == choice.id, owns(choice.owner) else { return }
                            page = nil; readTicket = nil; query = ""; selected = nil
                        }
                    }
                }
                ToolbarItem(placement: .confirmationAction) { Button("Done") { if sheetVisit == opening { close() } } }
            }
        }
        .task(id: "\(session.sessionGeneration):\(session.isForeground):\(session.ready):\(retry):\(selected?.id.uuidString ?? "")") {
            guard visible, sheetVisit == opening else { return }
            guard phase == .active, session.ready, session.isForeground, let store = session.store else { close(); return }
            guard selected == nil else { return }
            let owner = pickerOwner ?? TimerPickerOwner(visit: opening, epoch: session.sessionGeneration, client: session.api, viewerID: session.api.userId)
            guard owns(owner) else { close(); return }
            let request = UUID(), deadline = ProcessInfo.processInfo.systemUptime + 30
            pickerOwner = owner; page = nil; loadError = nil; readTicket = request
            do {
                let received = try await session.refreshCanonicalInbox(client: owner.client, epoch: owner.epoch, store: store, reuseRecent: false)
                guard !Task.isCancelled, readTicket == request, selected == nil, owns(owner) else { return }
                guard let received, ProcessInfo.processInfo.systemUptime < deadline else {
                    loadError = "Refresh to review your current chats."; return
                }
                var seen = Set<String>()
                let rows = received.filter { room in
                    room.isSelf != true && room.members.filter { $0.id == owner.viewerID }.count == 1 && seen.insert(room.id).inserted
                }
                page = ReviewedRooms(owner: owner, rows: rows, expiresAt: deadline)
            } catch {
                guard !Task.isCancelled, readTicket == request, selected == nil, owns(owner) else { return }
                loadError = RoomViewModel.describe(error)
            }
        }
        .task(id: page?.id) { [shown = page] in
            guard let shown else { return }
            let remaining = max(0, shown.expiresAt - ProcessInfo.processInfo.systemUptime)
            do { try await Task.sleep(for: .seconds(remaining)) } catch { return }
            guard !Task.isCancelled, page?.id == shown.id, selected == nil else { return }
            page = nil; readTicket = nil; loadError = "Refresh to review your current chats."
        }
        .onChange(of: phase) { _, now in if now != .active { close() } }
        .onChange(of: session.sessionGeneration) { _, _ in close() }
        .onChange(of: session.authRejectedTick) { _, _ in close() }
        .onAppear { if !visible { visible = true; retry += 1 } }
        .onDisappear { if sheetVisit == opening { retire() } }
    }

    private func retire() { visible = false; sheetVisit = UUID(); page = nil; readTicket = nil; selected = nil; query = ""; pickerOwner = nil }
    private func close() { if visible { retire(); dismiss() } }
    private func owns(_ scope: TimerPickerOwner) -> Bool {
        visible && sheetVisit == scope.visit && phase == .active && session.ready && session.isForeground && session.viewer?.id == scope.viewerID &&
            session.ownsForegroundSignIn(scope.client, epoch: scope.epoch)
    }
    private func current(_ shown: ReviewedRooms) -> Bool {
        owns(shown.owner) && selected == nil && page?.id == shown.id && ProcessInfo.processInfo.systemUptime < shown.expiresAt
    }
    private func withinFilterBudget(_ needle: String) -> Bool { needle.unicodeScalars.prefix(121).count <= 120 }
    private func matches(_ room: WireConversationSummary, owner: String, needle: String) -> Bool {
        needle.isEmpty || title(for: room, owner: owner).localizedStandardContains(needle)
    }
    private func title(for room: WireConversationSummary, owner: String) -> String {
        if let title = room.name, !title.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty { return title }
        let peer = room.isGroup ? nil : room.members.first(where: { $0.id != owner })?.name
        return peer ?? "Chat"
    }
}

extension PaidChatLook {
    var label: String { self == .standard ? "Default" : rawValue.capitalized }

    var gradient: LinearGradient {
        let colors: [Color] = switch self {
        case .aurora: [Color(red: 0.09, green: 0.24, blue: 0.26), Color(red: 0.17, green: 0.16, blue: 0.32)]
        case .neon: [Color(red: 0.10, green: 0.18, blue: 0.27), Color(red: 0.06, green: 0.14, blue: 0.22)]
        case .ember: [Color(red: 0.28, green: 0.15, blue: 0.11), Color(red: 0.22, green: 0.14, blue: 0.23)]
        case .standard: [PulseTheme.emberBubbleOutgoing, PulseTheme.emberBubbleOutgoing]
        }
        return LinearGradient(colors: colors, startPoint: .topLeading, endPoint: .bottomTrailing)
    }

    var ink: Color {
        switch self {
        case .aurora: Color(red: 0.89, green: 1, blue: 0.96)
        case .neon: Color(red: 0.57, green: 0.95, blue: 1)
        case .ember: Color(red: 1, green: 0.90, blue: 0.80)
        case .standard: .white
        }
    }
}
private struct PaidChatLookKey: EnvironmentKey {
    static let defaultValue: PaidChatLook? = nil
}
extension EnvironmentValues {
    var paidChatLook: PaidChatLook? {
        get { self[PaidChatLookKey.self] }
        set { self[PaidChatLookKey.self] = newValue }
    }
}

struct PaidChatLookLease {
    let id = UUID()
    let state: NativePaidChatTheme
    let deadline: ContinuousClock.Instant
    let api: PulseAPIClient
    let epoch: UUID

    init(_ state: NativePaidChatTheme, started: ContinuousClock.Instant, api: PulseAPIClient, epoch: UUID) {
        self.state = state
        deadline = started.advanced(by: .milliseconds(state.displayForMillis))
        self.api = api
        self.epoch = epoch
    }

    var active: Bool { state.canCustomize && ContinuousClock().now < deadline }

    @MainActor func accountMatches(_ session: PulseSession) -> Bool {
        epoch == session.sessionGeneration && session.viewer?.id == api.userId &&
            session.api.baseURL == api.baseURL && session.api.authToken == api.authToken
    }
}

@MainActor
private struct NativePaidChatAppearancePanel: View {
    @ObservedObject var session: PulseSession
    @Environment(\.scenePhase) private var phase
    @Environment(\.pulseRaisedContrast) private var raisedContrast
    @State private var lease: PaidChatLookLease?
    @State private var choice: PaidChatLook?
    @State private var choiceRevision: Int64?
    @State private var request: PaidChatLook?
    @State private var notice: String?
    @State private var retry = 0

    private var reviewed: PaidChatLookLease? {
        guard phase == .active, let lease, lease.active, lease.accountMatches(session) else { return nil }
        return lease
    }

    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            if reviewed != nil || notice != nil || request != nil {
                Text("Paid chat looks").font(.subheadline.weight(.semibold))
                Text("Only you see this look. Your chat wallpaper and tint stay as they are.")
                    .font(.caption).foregroundStyle(.secondary)
            }
            if let reviewed {
                let selected = choiceRevision == reviewed.state.revision ? choice ?? reviewed.state.theme : reviewed.state.theme
                if choice != nil && choiceRevision != reviewed.state.revision {
                    Text("Chat appearance changed elsewhere. Choose your look again.")
                        .font(.caption).foregroundStyle(.secondary)
                }
                Picker("Chat look", selection: Binding(get: { selected }, set: { choice = $0; choiceRevision = reviewed.state.revision })) {
                    ForEach(PaidChatLook.allCases, id: \.self) { Text($0.label).tag($0) }
                }
                .pickerStyle(.menu).disabled(request != nil)
                if selected != .standard {
                    Text("Message preview").font(.subheadline).foregroundStyle(raisedContrast ? .white : selected.ink)
                        .padding(.horizontal, 12).padding(.vertical, 8)
                        .background {
                            if raisedContrast {
                                RoundedRectangle(cornerRadius: 12).fill(PulseTheme.emberBubbleOutgoing)
                            } else {
                                RoundedRectangle(cornerRadius: 12).fill(selected.gradient)
                            }
                        }
                }
                Button(request == nil ? "Apply look" : "Saving…") { request = selected }
                    .buttonStyle(.bordered).disabled(request != nil || selected == reviewed.state.theme)
            }
            if let notice {
                Text(notice).font(.caption).foregroundStyle(.secondary)
                Button("Reload look") { choice = nil; self.notice = nil; retry += 1 }
            }
        }
        .task(id: "\(session.sessionGeneration):\(session.api.baseURL):\(phase):\(retry):\(request != nil)") {
            guard phase == .active, request == nil else { return }
            let api = session.api, epoch = session.sessionGeneration
            while owns(api, epoch), request == nil {
                let started = ContinuousClock().now
                let state = try? await api.nativePaidChatTheme()
                guard owns(api, epoch), request == nil else { return }
                lease = state.map { PaidChatLookLease($0, started: started, api: api, epoch: epoch) }
                do { try await Task.sleep(for: .seconds(15)) } catch { return }
            }
        }
        .task(id: lease?.id) {
            guard let lease, lease.state.canCustomize else { return }
            do { try await ContinuousClock().sleep(until: lease.deadline) } catch { return }
            if self.lease?.id == lease.id { self.lease = nil }
        }
        .task(id: request) { await save() }
        .onChange(of: phase) { _, current in
            if current != .active { lease = nil; request = nil; choice = nil }
        }
    }

    private func owns(_ api: PulseAPIClient, _ epoch: UUID) -> Bool {
        !Task.isCancelled && phase == .active && session.sessionGeneration == epoch &&
            session.viewer?.id == api.userId && api.authToken?.isEmpty == false &&
            session.api.baseURL == api.baseURL && session.api.authToken == api.authToken
    }

    private func save() async {
        guard let request else { return }
        guard let reviewed, reviewed.state.revision == choiceRevision else { self.request = nil; return }
        let api = reviewed.api, epoch = reviewed.epoch
        guard owns(api, epoch) else { self.request = nil; return }
        notice = nil
        let started = ContinuousClock().now
        let result = try? await api.saveNativePaidChatTheme(request, revision: reviewed.state.revision)
        guard owns(api, epoch), self.request == request else { return }
        self.request = nil
        if let result {
            lease = PaidChatLookLease(result, started: started, api: api, epoch: epoch)
            choice = nil
        } else {
            lease = nil
            notice = "Change not confirmed. Review the current look before saving again."
        }
    }
}

@MainActor
private struct NativeCommunityPreviewPanel: View {
    @ObservedObject var session: PulseSession
    @Environment(\.scenePhase) private var phase
    @State private var review: Review?
    @State private var choice: Review?
    @State private var pending: Review?
    @State private var notice: String?
    @State private var refresh = 0

    private struct Review: Identifiable {
        let id = UUID()
        let state: NativeFeaturePreview
        let deadline: ContinuousClock.Instant
        let api: PulseAPIClient
        let epoch: UUID
    }

    private var current: Review? {
        guard let review, owns(review.api, review.epoch), ContinuousClock().now < review.deadline else { return nil }
        return review
    }

    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            if current != nil || notice != nil || pending != nil {
                Text("Feature previews").font(.subheadline.weight(.semibold))
            }
            if let current {
                let state = current.state
                Text((state.stage == "alpha" ? "Alpha" : "Early access") + " · Community mentions").font(.subheadline)
                Text(state.enabled && state.eligible ? "Preview on. Open a community and select Mentions." :
                     state.enabled ? "Preview access is paused for your tier. You can still leave it." :
                     "See mentions of you in Communities before general release. This does not turn on alerts.")
                    .font(.caption).foregroundStyle(.secondary)
                Button(pending != nil ? "Saving…" : state.enabled ? "Leave preview" : "Join preview") { choice = current }
                    .buttonStyle(.bordered).disabled(pending != nil || (!state.enabled && !state.eligible))
            }
            if let notice {
                Text(notice).font(.caption).foregroundStyle(.secondary)
                Button("Refresh previews") { self.notice = nil; refresh += 1 }
            }
        }
        .task(id: "\(session.sessionGeneration):\(session.api.baseURL):\(phase):\(refresh):\(pending != nil)") {
            let api = session.api, epoch = session.sessionGeneration
            while owns(api, epoch), pending == nil {
                let began = ContinuousClock().now
                let state = try? await api.nativeCommunityPreview()
                guard owns(api, epoch), pending == nil else { return }
                review = makeReview(state, began: began, api: api, epoch: epoch)
                do { try await Task.sleep(for: .seconds(review == nil ? 60 : 12)) } catch { return }
            }
        }
        .task(id: review?.id) {
            guard let review else { return }
            do { try await ContinuousClock().sleep(until: review.deadline) } catch { return }
            if review.id == self.review?.id { self.review = nil; choice = nil }
        }
        .task(id: pending?.id) {
            guard let pending else { return }
            await apply(pending)
        }
        .confirmationDialog(choice?.state.enabled == true ? "Leave Community mentions preview?" : "Join Community mentions preview?",
            isPresented: Binding(get: { choice != nil }, set: { if !$0 { choice = nil } }),
            titleVisibility: .visible, presenting: choice) { selected in
                Button(selected.state.enabled ? "Leave preview" : "Join preview") { pending = selected; choice = nil }
                Button("Cancel", role: .cancel) { choice = nil }
            } message: { selected in
                Text(selected.state.enabled ?
                     "You’ll lose preview access to Mentions. Your messages and alert preferences won’t change." :
                     "Mentions stay private to you. The preview may change or end, and it won’t add notifications.")
            }
        .onChange(of: phase) { _, value in
            if value != .active { review = nil; choice = nil; pending = nil; notice = nil }
        }
    }

    private func owns(_ api: PulseAPIClient, _ epoch: UUID) -> Bool {
        !Task.isCancelled && phase == .active && session.sessionGeneration == epoch &&
            session.viewer?.id == api.userId && api.authToken?.isEmpty == false &&
            session.api.baseURL == api.baseURL && session.api.authToken == api.authToken
    }

    private func makeReview(_ state: NativeFeaturePreview?, began: ContinuousClock.Instant,
                            api: PulseAPIClient, epoch: UUID) -> Review? {
        guard let state, state.feature != nil, let life = state.displayForMillis else { return nil }
        return Review(state: state, deadline: began.advanced(by: .milliseconds(life)), api: api, epoch: epoch)
    }

    private func apply(_ selection: Review) async {
        guard let current, current.state.stageRevision == selection.state.stageRevision,
              current.state.revision == selection.state.revision, current.state.stage == selection.state.stage else {
            pending = nil
            notice = "The preview changed. Review it again before saving."
            return
        }
        let start = ContinuousClock().now
        let result = try? await selection.api.saveNativeCommunityPreview(selection.state, enabled: !selection.state.enabled)
        guard owns(selection.api, selection.epoch), pending?.id == selection.id else { return }
        pending = nil
        review = makeReview(result, began: start, api: selection.api, epoch: selection.epoch)
        if result == nil { notice = "Choice not confirmed. Refresh previews before trying again." }
    }
}

@MainActor
private struct NativeLegacyInvitationPanel: View {
    @ObservedObject var session: PulseSession
    @Environment(\.scenePhase) private var phase
    @State private var offer: Offer?
    @State private var choice: Choice?
    @State private var pending: Choice?
    @State private var lastChoice: Choice?
    @State private var notice: String?
    @State private var refresh = 0

    private struct Offer: Identifiable {
        let id = UUID()
        let value: NativeLegacyInvitation
        let deadline: ContinuousClock.Instant
        let api: PulseAPIClient
        let epoch: UUID
    }
    private struct Choice: Identifiable {
        let id = UUID()
        let offer: Offer
        let action: String
        let nonce: UUID
    }

    private var current: Offer? {
        guard let offer, owns(offer.api, offer.epoch), ContinuousClock().now < offer.deadline else { return nil }
        return offer
    }

    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            if current != nil || notice != nil || pending != nil { Text("Legacy invitation").font(.subheadline.weight(.semibold)) }
            if let current {
                Text("You’ve been invited to Legacy, a lifetime tier with no purchase.").font(.caption)
                HStack {
                    Button("Accept Legacy") { choose(current, action: "accept") }.buttonStyle(.borderedProminent)
                    Button("Decline") { choose(current, action: "decline") }.buttonStyle(.bordered)
                }.disabled(pending != nil)
            }
            if pending != nil { ProgressView("Saving decision…") }
            if let notice {
                Text(notice).font(.caption).foregroundStyle(.secondary)
                Button("Refresh invitation") { self.notice = nil; refresh += 1 }.disabled(pending != nil)
            }
        }
        .task(id: "\(session.sessionGeneration):\(session.api.baseURL):\(phase):\(refresh):\(pending != nil)") {
            let api = session.api, epoch = session.sessionGeneration
            while owns(api, epoch), pending == nil {
                let began = ContinuousClock().now
                let value = try? await api.nativeLegacyInvitation()
                guard owns(api, epoch), pending == nil else { return }
                offer = value.map { Offer(value: $0, deadline: began.advanced(by: .milliseconds($0.displayForMillis)), api: api, epoch: epoch) }
                do { try await Task.sleep(for: .seconds(offer == nil ? 60 : 12)) } catch { return }
            }
        }
        .task(id: offer?.id) {
            guard let offer else { return }
            do { try await ContinuousClock().sleep(until: offer.deadline) } catch { return }
            if offer.id == self.offer?.id { self.offer = nil; choice = nil }
        }
        .task(id: pending?.id) { if let pending { await apply(pending) } }
        .confirmationDialog(choice?.action == "decline" ? "Decline this invitation?" : "Accept Legacy membership?",
            isPresented: Binding(get: { choice != nil }, set: { if !$0 { choice = nil } }),
            titleVisibility: .visible, presenting: choice) { selected in
                Button(selected.action=="accept" ? "Accept Legacy" : "Decline invitation") { pending = selected; choice = nil }
                Button("Cancel", role: .cancel) { choice = nil }
            } message: { selected in
                Text(selected.action=="accept" ?
                     "Legacy has no charge. Accepting won’t cancel any existing store subscription." :
                     "This invitation can’t be accepted after you decline it.")
            }
        .onChange(of: phase) { _, value in if value != .active { offer = nil; choice = nil; pending = nil } }
    }

    private func owns(_ api: PulseAPIClient, _ epoch: UUID) -> Bool {
        !Task.isCancelled && phase == .active && session.sessionGeneration == epoch &&
            session.viewer?.id == api.userId && api.authToken?.isEmpty == false &&
            session.api.baseURL == api.baseURL && session.api.authToken == api.authToken
    }

    private func choose(_ offer: Offer, action: String) {
        let same = lastChoice.flatMap {
            $0.offer.value.id == offer.value.id && $0.offer.value.revision == offer.value.revision && $0.action == action ? $0 : nil
        }
        choice = Choice(offer: offer, action: action, nonce: same?.nonce ?? UUID())
    }

    private func apply(_ selection: Choice) async {
        guard let current, current.value.id == selection.offer.value.id,
              current.value.revision == selection.offer.value.revision else {
            pending = nil; notice = "The invitation changed. Refresh before deciding."; return
        }
        lastChoice = selection; notice = nil
        do {
            try await current.api.decideNativeLegacyInvitation(current.value, action: selection.action, nonce: selection.nonce)
            guard owns(current.api, current.epoch), pending?.id == selection.id else { return }
            pending = nil; offer = nil; lastChoice = nil
            notice = selection.action=="accept" ? "Legacy membership confirmed." : "Invitation declined."
        } catch {
            guard owns(current.api, current.epoch), pending?.id == selection.id else { return }
            pending = nil; offer = nil
            notice = "Decision not confirmed. Refresh Account and check your membership before retrying."
        }
    }
}


// One semantic system toggle over an authored jewel face. A failed or pending
// write never advances the art unless its existing bound value changes.
/// The rail shows the pattern's scheduled impacts, not a hardware receipt.
private struct PhotoEncodingRuler: View {
    let edge: CGFloat
    let reference: CGFloat
    let ink: Color
    var body: some View {
        Canvas { context, size in
            guard reference > 0, size.width > 10 else { return }
            let width = size.width - 10
            let y = size.height * 0.40
            func point(_ fraction: CGFloat, _ dy: CGFloat = 0) -> CGPoint {
                CGPoint(x: 5 + width * fraction, y: y + dy)
            }
            var rule = Path()
            rule.move(to: point(0)); rule.addLine(to: point(1))
            context.stroke(rule, with: .color(ink.opacity(0.32)), lineWidth: 0.85)
            var marks = Path()
            for tick in 0...4 {
                let division = CGFloat(tick) / 4
                marks.move(to: point(division, 3)); marks.addLine(to: point(division, 6))
            }
            context.stroke(marks, with: .color(ink.opacity(0.52)), lineWidth: 0.8)
            let center = point(min(1, max(0, edge / reference)))
            var measured = Path()
            measured.move(to: point(0)); measured.addLine(to: center)
            context.stroke(measured, with: .color(ink.opacity(0.87)), style: StrokeStyle(lineWidth: 1.5, lineCap: .round))
            var facet = Path()
            facet.move(to: CGPoint(x: center.x, y: center.y - 3))
            facet.addLine(to: CGPoint(x: center.x + 3, y: center.y))
            facet.addLine(to: CGPoint(x: center.x, y: center.y + 3))
            facet.addLine(to: CGPoint(x: center.x - 3, y: center.y))
            facet.closeSubpath()
            context.fill(facet, with: .color(ink))
        }
    }
}

private struct SettingsAlertVibrationTrace: View {
    let pattern: PulseMessageVibration
    let started: ContinuousClock.Instant?
    let gentle: Bool
    let ink: Color

    var body: some View {
        TimelineView(.animation(minimumInterval: 1.0 / 30, paused: started == nil)) { _ in
            let length = Duration.milliseconds(320)
            let elapsed = started.map { min(320, max(0, 320 * ($0.duration(to: ContinuousClock().now) / length))) }
            Canvas { context, size in
                let y = size.height / 2
                let pad: CGFloat = 5
                let w = max(0, size.width - 2 * pad)
                func point(_ ms: Double, _ vertical: CGFloat) -> CGPoint {
                    CGPoint(x: pad + w * CGFloat(ms / 320), y: vertical)
                }
                var rule = Path()
                rule.move(to: point(0, y)); rule.addLine(to: point(320, y))
                for ms in [0.0, 80, 160, 240, 320] {
                    rule.move(to: point(ms, y + 3)); rule.addLine(to: point(ms, y + 6))
                }
                context.stroke(rule, with: .color(ink.opacity(0.36)), lineWidth: 1)
                for beat in pattern.previewBeatMilliseconds {
                    let center = point(beat, y)
                    let radius: CGFloat = 3
                    let tile = Path(ellipseIn: CGRect(x: center.x - radius, y: center.y - radius, width: 2 * radius, height: 2 * radius))
                    context.fill(tile, with: .color(ink.opacity(0.72)))
                    if let elapsed, elapsed >= beat, elapsed < beat + 65 {
                        let brightness = gentle ? 0.36 : 0.82 * (1 - (elapsed - beat) / 65)
                        context.fill(tile, with: .color(.white.opacity(brightness)))
                    }
                }
            }
        }
    }
}

private struct SettingsSectionTrace: View {
    let trigger: UUID?
    let allowed: Bool
    let gentle: Bool
    let ink: Color
    @State private var start: ContinuousClock.Instant?
    @State private var began: UUID?

    private struct Key: Equatable {
        let trigger: UUID?
        let allowed: Bool
        let gentle: Bool
    }

    var body: some View {
        let live = allowed && start != nil && trigger == began
        TimelineView(.animation(minimumInterval: 1.0 / 30, paused: !live)) { _ in
            let duration = Duration.milliseconds(gentle ? 420 : 630)
            let t = live ? start.map { min(1, max(0, $0.duration(to: ContinuousClock().now) / duration)) } ?? 1 : 1
            Canvas { context, size in
                let y = size.height * 0.5, x = size.width * 0.67
                let points = [CGPoint(x: 0, y: y), CGPoint(x: x - 5, y: y),
                              CGPoint(x: x - 1, y: y - 4), CGPoint(x: x + 3, y: y),
                              CGPoint(x: x - 1, y: y + 4), CGPoint(x: x - 5, y: y),
                              CGPoint(x: size.width, y: y)]
                var trace = Path()
                trace.move(to: points[0])
                for point in points.dropFirst() { trace.addLine(to: point) }
                context.stroke(trace, with: .color(ink.opacity(0.30)), style: StrokeStyle(lineWidth: 0.8, lineJoin: .round))
                if live {
                    let progress = CGFloat(t)
                    context.stroke(trace.trimmedPath(from: max(0, progress - 0.40), to: progress),
                                   with: .color(ink.opacity((1 - abs(t * 2 - 1)) * 0.85)),
                                   style: StrokeStyle(lineWidth: 1.3, lineCap: .round, lineJoin: .round))
                }
            }
        }
        .task(id: Key(trigger: trigger, allowed: allowed, gentle: gentle)) {
            guard !Task.isCancelled else { return }
            start = nil
            let fresh = trigger != nil && trigger != began
            began = trigger
            guard fresh, allowed else { return }
            let time = ContinuousClock().now
            start = time
            do { try await Task.sleep(for: .milliseconds(gentle ? 420 : 630)) } catch { return }
            if !Task.isCancelled, start == time { start = nil }
        }
        .allowsHitTesting(false)
    }
}

struct SettingsJewelToggleStyle: ToggleStyle {
    let accent: Color
    func makeBody(configuration: Configuration) -> some View {
        SettingsJewelToggleFace(isOn: configuration.$isOn, accent: accent)
            .accessibilityRepresentation {
                Toggle(isOn: configuration.$isOn) { configuration.label }
                    .toggleStyle(.switch)
            }
    }
}

private struct SettingsJewelToggleFace: View {
    @Binding var isOn: Bool
    let accent: Color
    @Environment(\.accessibilityReduceMotion) private var systemReduced
    @Environment(\.pulseAnimationIntensity) private var intensity
    @Environment(\.scenePhase) private var phase
    @Environment(\.isEnabled) private var enabled
    @AppStorage(PulsePrefs.reducedMotionKey) private var appReduced = false
    private var animate: Bool { phase == .active && !systemReduced && !appReduced && intensity != .still }

    var body: some View {
        Button { isOn.toggle() } label: {
            ZStack {
                Capsule().fill(LinearGradient(colors: [accent.opacity(isOn ? 0.38 : 0.06), .primary.opacity(0.12)],
                                             startPoint: .top, endPoint: .bottom))
                Capsule().strokeBorder(isOn && enabled ? accent : .primary.opacity(0.38), lineWidth: 1)
                Circle()
                    .fill(LinearGradient(colors: [.white.opacity(enabled ? 0.94 : 0.64), .white.opacity(0.60)],
                                         startPoint: .topLeading, endPoint: .bottomTrailing))
                    .overlay {
                        Capsule().fill(accent.opacity(isOn ? 0.82 : 0.22))
                            .frame(width: 5, height: 2).offset(y: 1.5)
                    }
                    .frame(width: 17, height: 17)
                    .offset(x: isOn ? 10 : -10)
                    .animation(animate ? .timingCurve(0.2, 0.78, 0.24, 1, duration: intensity == .gentle ? 0.15 : 0.235) : nil,
                               value: isOn)
            }
            .frame(width: 44, height: 24)
            .frame(minWidth: 44, minHeight: 44)
            .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
    }
}

/// Read-only preview of the active policy. This never changes a preference.
private struct SettingsMotionStudy: View {
    let mode: PulseAnimationIntensity
    let ink: Color
    @Environment(\.accessibilityReduceMotion) private var systemReduced
    @Environment(\.scenePhase) private var phase
    @AppStorage(PulsePrefs.reducedMotionKey) private var appReduced = false

    private var canPlay: Bool { mode != .still && !appReduced && !systemReduced && phase == .active }

    var body: some View {
        SettingsMotionStudyPanel(mode: mode, ink: ink, canPlay: canPlay)
            .id("\(mode.rawValue)-\(canPlay)")
    }
}

private struct SettingsMotionStudyPanel: View {
    let mode: PulseAnimationIntensity
    let ink: Color
    let canPlay: Bool
    @State private var start: Date?
    private var duration: TimeInterval { mode == .gentle ? 0.36 : 0.62 }

    var body: some View {
        ViewThatFits(in: .horizontal) {
            HStack(spacing: 10) {
                artwork
                action.fixedSize(horizontal: true, vertical: false)
            }
            VStack(alignment: .leading, spacing: 0) {
                artwork
                action
            }
        }
        .onDisappear { start = nil }
        .task(id: start) {
            guard let onset = start else { return }
            do { try await Task.sleep(nanoseconds: UInt64(duration * 1_000_000_000)) }
            catch { return }
            if start == onset { start = nil }
        }
    }

    private var artwork: some View {
        Group {
            if canPlay, let start {
                TimelineView(.animation(minimumInterval: 1.0 / 60.0)) { frame in
                    let t = min(1, max(0, frame.date.timeIntervalSince(start) / duration))
                    study(progress: CGFloat(1 - pow(1 - t, 2.2)))
                }
            } else {
                study(progress: 1)
            }
        }
        .frame(width: 120, height: 44)
        .accessibilityHidden(true)
    }

    @ViewBuilder private var action: some View {
        if canPlay {
            Button("Preview motion") { start = Date() }
                .buttonStyle(.plain)
                .foregroundStyle(ink)
                .frame(minHeight: 44)
        } else {
            Text("Still preview").foregroundStyle(ink)
        }
    }

    private func study(progress: CGFloat) -> some View {
        let height: CGFloat = !canPlay ? 0 : mode == .gentle ? 5 : 13
        return Canvas { context, size in
            let u = size.width / 120
            let baseline = size.height * 0.65
            let first = CGPoint(x: 7 * u, y: baseline)
            let last = CGPoint(x: 113 * u, y: baseline)
            var arc = Path()
            arc.move(to: first)
            arc.addCurve(to: CGPoint(x: 51 * u, y: baseline - height * u),
                         control1: CGPoint(x: 28 * u, y: baseline),
                         control2: CGPoint(x: 33 * u, y: baseline - height * u))
            arc.addCurve(to: last,
                         control1: CGPoint(x: 71 * u, y: baseline - height * u),
                         control2: CGPoint(x: 78 * u, y: baseline))
            var marks = Path()
            let ticks: [CGFloat] = [7, 33.5, 60, 86.5, 113]
            for x in ticks {
                marks.move(to: CGPoint(x: x * u, y: baseline + 5 * u))
                marks.addLine(to: CGPoint(x: x * u, y: baseline + 8 * u))
            }
            context.stroke(marks, with: .color(ink.opacity(0.46)), lineWidth: u)
            context.stroke(arc, with: .color(ink.opacity(0.30)),
                           style: StrokeStyle(lineWidth: 1.2 * u, lineCap: .round))
            context.stroke(arc.trimmedPath(from: 0, to: progress), with: .color(ink),
                           style: StrokeStyle(lineWidth: 1.8 * u, lineCap: .round))
            for point in progress >= 0.995 ? [first, last] : [first] {
                let r = 2.2 * u
                context.fill(Path(ellipseIn: CGRect(x: point.x-r, y: point.y-r, width: 2*r, height: 2*r)),
                             with: .color(ink))
            }
        }
    }
}

private struct SettingsDockIconSwatches: View {
    @Binding var selection: PulseDockIconStyle
    let artboard: Bool
    let commandBar: Bool
    @Environment(\.dynamicTypeSize) private var typeSize

    private var caption: String {
        if artboard { return "Classic and Outline share symbols in the artboard dock." }
        if commandBar { return "The Command Bar uses text for its tabs. These symbols apply to icon-based docks." }
        return "Changes tab symbols without changing their destinations."
    }

    var body: some View {
        VStack(alignment: .leading, spacing: 6) {
            Text("Navigation icon style")
                .font(.subheadline.weight(.semibold))
                .accessibilityAddTraits(.isHeader)
            Text(caption)
                .font(.footnote)
                .foregroundStyle(.secondary)
            ForEach(PulseDockIconStyle.allCases, id: \.self) { style in
                let active = selection == style
                Button {
                    if !active { selection = style }
                } label: {
                    let layout = typeSize.isAccessibilitySize
                        ? AnyLayout(VStackLayout(alignment: .leading, spacing: 6))
                        : AnyLayout(HStackLayout(spacing: 8))
                    layout {
                        Text(style.label)
                            .font(.subheadline.weight(active ? .semibold : .medium))
                            .foregroundStyle(PulseTheme.titleOnPanel)
                            .frame(maxWidth: .infinity, alignment: .leading)
                        HStack(spacing: 8) {
                            ForEach(PulseNavDestinations.all) { item in
                                let spotlight = item.tab == .chats
                                Image(systemName: artboard
                                      ? item.artboardSymbol(style)
                                      : style.symbol(outline: item.icon, filled: item.filled, active: spotlight))
                                    .font(.system(size: 15, weight: spotlight ? .semibold : .medium))
                                    .foregroundStyle(spotlight ? PulseTheme.titleOnPanel : PulseTheme.textSecondary)
                                    .frame(width: 19)
                            }
                        }
                        .accessibilityHidden(true)
                    }
                    .padding(.horizontal, 10)
                    .padding(.vertical, 8)
                    .frame(minHeight: 52)
                    .background(active ? PulseTheme.emberGlowTop.opacity(0.12) : Color.clear,
                                in: RoundedRectangle(cornerRadius: 14))
                    .overlay {
                        RoundedRectangle(cornerRadius: 14)
                            .strokeBorder(active ? PulseTheme.emberGlowTop : PulseTheme.emberQuietRim(fallback: .white.opacity(0.18)),
                                          lineWidth: 1)
                            .allowsHitTesting(false)
                    }
                    .contentShape(Rectangle())
                }
                .buttonStyle(.plain)
                .accessibilityLabel(style.label)
                .accessibilityAddTraits(active ? .isSelected : [])
            }
        }
    }
}
