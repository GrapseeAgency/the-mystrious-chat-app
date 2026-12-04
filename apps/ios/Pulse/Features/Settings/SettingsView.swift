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
    // R14 5-b - the Device network row (web navigator.onLine parity).
    @StateObject private var networkMonitor = PulseNetworkMonitor()

    @Environment(\.dismiss) private var dismiss
    @Environment(\.colorScheme) private var systemScheme
    @Environment(\.accessibilityReduceMotion) private var systemReduceMotion
    @Environment(\.pulseBotanicalTheme) private var botanicalTheme
    @Environment(\.dynamicTypeSize) private var dynamicTypeSize

    private var seasonal: Bool { botanicalTheme.seasonalAppearance != nil }
    private var settingsAccent: Color { seasonal ? PulseTheme.emberGlowTop : .white }


    @State private var probing = false
    @State private var probeResult: ProbeResult?
    @State private var serverField = PulseEndpoints.configuredBase ?? ""
    // Wave 6 - blocked accounts (F-CP-05, P-SE-05).
    @State private var blockedOpen = false
    // Wave 8 - new section surfaces + local UI state.
    @AppStorage(MagicGestureDeviceSettings.shake) private var showShakeReveal = true
    @AppStorage(MagicGestureDeviceSettings.blow) private var showBlowReveal = true
    @State private var draftsOutboxOpen = false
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

    var body: some View {
        NavigationStack {
            ZStack(alignment: .top) {
                // PULSE EMBER (EMB-I): the sunset ground under the whole
                // sheet; the content subtree pins dark so every adaptive
                // token resolves onto the ember surface.
                PulseSeasonalBackdrop()
                    .ignoresSafeArea()

                ScrollView {
                    VStack(spacing: 14) {
                        settingsSyncNotice
                        accountCard
                        appearanceCard
                        chatCard
                        notificationsCard
                        privacyCard
                        realtimeCard
                        accessibilityCard
                        dataCard
                        aboutCard
                    }
                    .padding(.horizontal, 16)
                    .padding(.top, 8)
                    .padding(.bottom, 28)
                }
                .environment(\.colorScheme, .dark)
            }
            .tint(settingsAccent)
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .principal) {
                    Text("Settings").font(.headline)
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
            if let owner=session.viewer?.id{AnuxeveMembershipPanel(session:session,subject:owner).id(session.sessionGeneration);AnuxeveSecurityPanel(session:session).id(session.sessionGeneration);AnuxeveSupportPanel(session:session).id(session.sessionGeneration)}
            HStack(spacing: 12) {
                PulseAvatar(
                    name: prefs.viewer?.name ?? "You",
                    color: PulseTheme.color(named: prefs.viewer?.color),
                    photoURL: PulseTheme.photoURL(prefs.viewer?.avatar),
                    size: 52,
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

            // R2-D - the five locked design languages (web ui-theme.ts R25
            // parity; the selection persists under the web's exact
            // `pulse.uiTheme.v2` key and re-skins every PulseTheme-fed token).
            VStack(alignment: .leading, spacing: 8) {
                Text("App theme")
                    .font(.system(size: 13, weight: .semibold))
                    .foregroundStyle(PulseTheme.emberLabelInk(fallback: Color.white.opacity(0.55)))
                Text(PulseUiTheme.meta(for: prefs.uiTheme).detail)
                    .font(.system(size: 11.5))
                    .foregroundStyle(PulseTheme.emberLabelInk(fallback: Color.white.opacity(0.55)))
                    .fixedSize(horizontal: false, vertical: true)
                LazyVGrid(columns: Array(repeating: GridItem(.flexible(), spacing: 10), count: dynamicTypeSize.isAccessibilitySize ? 2 : 3), spacing: 10) {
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

            // R4-A item 3 - the navigation architectures (web
            // nav-registry.ts:51-63; label + hint strings VERBATIM,
            // `pulse.navStyle.v2` parity key). R14 5-b - the registry is
            // 13/13; the five ex-desktop idioms render as honest mobile
            // adaptations (NavDockStyles.swift). Label cards like the
            // design-language grid; live previews not required.
            VStack(alignment: .leading, spacing: 8) {
                Text("Navigation style")
                    .font(.system(size: 13, weight: .semibold))
                    .foregroundStyle(PulseTheme.emberLabelInk(fallback: Color.white.opacity(0.55)))
                Text("How the app's dock is laid out - currently \(prefs.navStyle.label).")
                    .font(.system(size: 11.5))
                    .foregroundStyle(PulseTheme.emberLabelInk(fallback: Color.white.opacity(0.55)))
                    .fixedSize(horizontal: false, vertical: true)
                LazyVGrid(columns: Array(repeating: GridItem(.flexible(), spacing: 10), count: dynamicTypeSize.isAccessibilitySize ? 1 : 2), spacing: 10) {
                    ForEach(PulseNavStyle.allCases, id: \.self) { style in
                        navStyleCard(style)
                    }
                }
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
        let artwork = themeMeta.id.seasonalAppearance?.assetName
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
                    .overlay(alignment: .topTrailing) {
                        if let artwork {
                            GeometryReader { proxy in
                                Image(artwork)
                                    .resizable()
                                    .scaledToFit()
                                    .frame(width: proxy.size.width * 0.78)
                                    .offset(x: proxy.size.width * 0.25, y: -4)
                                    .opacity(0.76)
                            }
                            .accessibilityHidden(true)
                        }
                    }
                    .frame(height: 44)
                    .clipShape(shape)
                    .overlay(shape.strokeBorder(
                        selected ? first : PulseTheme.emberQuietRim(fallback: Color.white.opacity(0.14)),
                        lineWidth: selected ? 2 : 1
                    ))
                    if selected {
                        Image(systemName: "checkmark")
                            .font(.system(size: 12, weight: .bold))
                            .foregroundStyle(.white)
                            .shadow(color: .black.opacity(0.35), radius: 2, y: 1)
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
        .accessibilityLabel("\(label) theme. \(themeMeta.detail)")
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
            toggleRow(icon: "iphone.radiowaves.left.and.right", title: "Shake to reveal",
                description: "Show the shake option on covered Magic messages on this device.",
                isOn: showShakeReveal) { showShakeReveal = $0 }
            toggleRow(icon: "mic", title: "Blow to reveal",
                description: "Show the microphone option. It listens only after you arm it.",
                isOn: showBlowReveal) { showBlowReveal = $0 }
            Text("Tap and swipe always remain available.").font(.caption).foregroundStyle(.secondary)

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

            Text("Choose priority contacts from their profiles. Chat mute and Do Not Disturb still apply.")
                .font(.caption).foregroundStyle(.secondary)
            // Wave 8 - LOCAL quiet hours (pulse.settings.v1 parity):
            // silences incoming sounds/vibration/preview toasts in-window.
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
                            .tint(PulseTheme.emberGlowTop)
                    }
                    VStack(alignment: .leading, spacing: 4) {
                        Text("Until")
                            .font(.caption.weight(.semibold))
                            .foregroundStyle(PulseTheme.emberLabelInk(fallback: Color.white.opacity(0.40)))
                        DatePicker("Quiet hours end", selection: quietEndBinding, displayedComponents: .hourAndMinute)
                            .labelsHidden()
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

            Divider().padding(.vertical, 4)

            Button {
                // Preview alert - honors the toggles above exactly like the
                // incoming path (quiet hours AND the soundOn master gate).
                if !prefs.isQuietHoursNow {
                    if prefs.soundOn, prefs.notifSound { PulseSounds.incoming() }
                    if prefs.notifVibrate { PulseHaptics.incoming() }
                }
            } label: {
                Label("Preview alert", systemImage: "play")
                    .font(.system(size: 13.5, weight: .semibold))
                    .foregroundStyle(PulseTheme.emberGlowTop)
                    .frame(maxWidth: .infinity, minHeight: 42)
                    .background(RoundedRectangle(cornerRadius: 12, style: .continuous).fill(PulseTheme.emberGlowTop.opacity(0.10)))
            }
            .buttonStyle(.plain)
            Text("Plays the incoming pop and fires a buzz, honoring the toggles above and quiet hours.")
                .font(.system(size: 11.5))
                .foregroundStyle(PulseTheme.emberLabelInk(fallback: Color.white.opacity(0.55)))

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

    /// "HH:mm" ↔ Date (today, local calendar) for the hourAndMinute pickers.
    static func date(fromHHmm value: String) -> Date {
        let minutes = PulseWave8Logic.minutesOf(value)
        var components = Calendar.current.dateComponents([.year, .month, .day], from: Date())
        components.hour = minutes / 60
        components.minute = minutes % 60
        return Calendar.current.date(from: components) ?? Date()
    }

    static func hhmm(from date: Date) -> String {
        let components = Calendar.current.dateComponents([.hour, .minute], from: date)
        let hour = components.hour ?? 0
        let minute = components.minute ?? 0
        return String(format: "%02d:%02d", hour, minute)
    }

    // ── Privacy & Security ───────────────────────────────────

    private var privacyCard: some View {
        settingsCard(title: "Privacy & Security", icon: "shield.checkerboard") {
            ConnectionSignalPreferencesView(session: session).id(session.sessionGeneration)
            ConnectionAutoAcceptSettingsView(session: session).id(session.sessionGeneration)
            if let owner = session.viewer?.id {
                AnuxeveCirclesPanel(session: session, owner: owner).id(session.sessionGeneration)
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
            toggleRow(icon:"lock",title:"Private account",description:"Hide profile details and discovery listing outside accepted connections. Basic chat identity remains visible.",isOn:prefs.privateAccount){prefs.setPrivateAccount($0)}
            toggleRow(icon: "eye", title: "Last seen & online", description: "Let people see when you were last active or online.", isOn: prefs.lastSeenVisible) {
                prefs.setLastSeenVisible($0)
            }
            toggleRow(icon: "checkmark.circle", title: "Read receipts", description: "Show others when you've read their messages.", isOn: prefs.readReceipts) {
                prefs.setReadReceipts($0)
            }
            // Section 9 item 3: story-specific read privacy - off means your
            // story views NEVER disclose to authors (lists, counts, receipts).
            toggleRow(icon: "eye.circle", title: "Story view receipts", description: "Let others see when you view their status.", isOn: prefs.storyViewReceipts) {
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
        let api = session.api
        footprintLoading = true
        footprintTask = Task {
            defer {
                if footprintGate.active == ticket {
                    footprintGate.finish(ticket)
                    footprintLoading = false
                    footprintTask = nil
                }
            }
            guard !Task.isCancelled, footprintGate.accepts(ticket, current: footprintOwner) else { return }
            do {
                let stats = try await api.userStats(owner.userId)
                guard !Task.isCancelled, footprintGate.accepts(ticket, current: footprintOwner) else { return }
                footprintStats = stats
            } catch {
                guard !Task.isCancelled, footprintGate.accepts(ticket, current: footprintOwner) else { return }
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
                footprintTile(icon: "calendar", value: stats.days, label: "Days active")
            }
        }
    }

    private var dataCard: some View {
        settingsCard(title: "Data & Storage", icon: "externaldrive.fill") {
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
        icon: String,
        @ViewBuilder content: () -> Content,
    ) -> some View {
        VStack(alignment: .leading, spacing: 10) {
            // R17 Neo - accent-tinted section tile (web IconTile: accent 12%
            // rounded square + accent glyph) beside the section label.
            HStack(spacing: 8) {
                emberTileIcon(icon)
                Text(title)
                    .font(.system(size: 13, weight: .bold))
                    .foregroundStyle(PulseTheme.emberLabelInk(fallback: Color.white.opacity(0.55)))
                    .textCase(.uppercase)
            }
            VStack(alignment: .leading, spacing: 4) {
                content()
            }
        }
        .padding(14)
        .frame(maxWidth: .infinity, alignment: .leading)
        .background(cardPanel)
        .accessibilityElement(children: .contain)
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
        Image(systemName: name)
            .font(.system(size: 14, weight: .medium))
            .foregroundStyle(seasonal ? settingsAccent : Color.white.opacity(0.80))
            .frame(width: 24)
            .accessibilityHidden(true)
    }

    private var cardPanel: some View {
        let shape = RoundedRectangle(cornerRadius: 16, style: .continuous)
        return shape
            .fill(seasonal ? PulseTheme.emberChrome.opacity(0.88) : Color.white.opacity(0.05))
            .overlay(shape.strokeBorder(seasonal ? PulseTheme.hairlinePanel : .clear, lineWidth: 1))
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
                        .overlay(shape.strokeBorder(active ? settingsAccent.opacity(0.56) : Color.clear))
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

    private var settingsValueLayout: AnyLayout {
        if dynamicTypeSize.isAccessibilitySize {
            return AnyLayout(VStackLayout(alignment: .leading, spacing: 4))
        }
        return AnyLayout(HStackLayout(spacing: 8))
    }

    private func settingsRow(icon: String, label: String, value: String) -> some View {
        HStack(alignment: dynamicTypeSize.isAccessibilitySize ? .top : .center, spacing: 10) {
            emberTileIcon(icon)
            settingsValueLayout {
                Text(label)
                    .font(.subheadline.weight(.medium))
                    .foregroundStyle(.white)
                    .frame(maxWidth: .infinity, alignment: .leading)
                Text(value)
                    .font(.footnote.weight(.semibold))
                    .foregroundStyle(PulseTheme.emberLabelInk(fallback: Color.white.opacity(0.55)))
                    .lineLimit(dynamicTypeSize.isAccessibilitySize ? nil : 2)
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
        HStack(alignment: dynamicTypeSize.isAccessibilitySize ? .top : .center, spacing: 10) {
            emberTileIcon(icon)
            settingsValueLayout {
                VStack(alignment: .leading, spacing: 2) {
                    Text(label)
                        .font(.subheadline.weight(.medium))
                        .foregroundStyle(.white)
                    Text(caption)
                        .font(.caption)
                        .foregroundStyle(PulseTheme.emberLabelInk(fallback: Color.white.opacity(0.55)))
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
        HStack(spacing: 10) {
            emberTileIcon(icon)
            VStack(alignment: .leading, spacing: 1) {
                Text(title)
                    .font(.system(size: 14, weight: .medium))
                    .foregroundStyle(.white)
                Text(description)
                    .font(.system(size: 11.5))
                    .foregroundStyle(PulseTheme.emberLabelInk(fallback: Color.white.opacity(0.55)))
                    .multilineTextAlignment(.leading)
            }
            Spacer()
            Toggle("", isOn: Binding(get: { isOn }, set: { newValue in
                PulseHaptics.tap()
                onChange(newValue)
            }))
            .labelsHidden()
            .tint(settingsAccent)
            .fixedSize()
        }
        .frame(minHeight: 44)
        .accessibilityElement(children: .combine)
        .accessibilityLabel("\(title). \(description).")
        .accessibilityValue(isOn ? "On" : "Off")
    }

    private func actionRow(icon: String, title: String, caption: String, actionLabel: String, disabled: Bool) -> some View {
        HStack(spacing: 10) {
            emberTileIcon(icon)
            VStack(alignment: .leading, spacing: 1) {
                Text(title)
                    .font(.system(size: 14, weight: .medium))
                    .foregroundStyle(.white)
                Text(caption)
                    .font(.system(size: 11.5))
                    .foregroundStyle(PulseTheme.emberLabelInk(fallback: Color.white.opacity(0.55)))
                    .multilineTextAlignment(.leading)
            }
            Spacer()
            Text(actionLabel)
                .font(.system(size: 12.5, weight: .semibold))
                .foregroundStyle(disabled ? Color.secondary : PulseTheme.emberGlowTop)
                .padding(.horizontal, 12)
                .frame(minHeight: 32)
                .background(Capsule().fill(PulseTheme.emberGlowTop.opacity(disabled ? 0.04 : 0.10)))
        }
        .frame(minHeight: 44)
        .contentShape(Rectangle())
        .accessibilityElement(children: .combine)
        .accessibilityLabel("\(title) - \(actionLabel)")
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
private struct AnuxeveSecurityPanel:View{
 @ObservedObject var session:PulseSession
 @State private var data:AnuxeveSecurityReceipt?
 @State private var notice=""
 @State private var retry=0
 @State private var armed=false
 @State private var revoke=false
 @State private var busy=false
 var body:some View{
  VStack(alignment:.leading,spacing:8){
   Text("Account security").font(.headline)
   if busy {
    ProgressView(revoke ? "Revoking other sessions…" : "Loading session count…")
   } else {
    Text(data.map{"\($0.otherSessions) other accepted credentials"} ?? "Session count unavailable").font(.subheadline)
   }
   Text("Counts sign-in credentials, not unique devices. Revocation keeps this credential active.").font(.caption).foregroundStyle(.secondary)
   Button("Refresh"){revoke=false;retry+=1}.disabled(busy)
   if (data?.otherSessions ?? 0)>0{
    Button(armed ? "Confirm revoke other sessions":"Revoke other sessions",role:.destructive){if armed{revoke=true;retry+=1}else{armed=true}}.disabled(busy)
    if armed{Button("Cancel"){armed=false}.disabled(busy)}
   }
   if !notice.isEmpty{Text(notice).font(.caption)}
  }
  .frame(maxWidth:.infinity,alignment:.leading)
  .modifier(PulseBotanicalPanelChrome())
  .task(id:retry){
   let epoch=session.sessionGeneration,api=session.api,action=revoke
   busy=true;notice=""
   defer{if session.sessionGeneration==epoch{busy=false}}
   do{
    let value=try await api.anuxeveSecurity(revoke:action)
    guard !Task.isCancelled,session.sessionGeneration==epoch,session.viewer?.id==api.userId else{return}
    data=value;armed=false;revoke=false
    if action{notice="Other credentials revoked."}
   }catch{guard !Task.isCancelled,session.sessionGeneration==epoch else{return};data=nil;armed=false;revoke=false;notice="Session state not confirmed. Refresh to retry."}
  }
 }
}

@MainActor
private struct ConnectionAutoAcceptSettingsView: View {
    @ObservedObject var session: PulseSession
    @Environment(\.scenePhase) private var scenePhase
    @State private var expanded = false
    @State private var page: AnuxeveAutoAcceptPage?
    @State private var after = ""
    @State private var reload = 0
    @State private var loading = false
    @State private var revoking: AnuxeveAutoAcceptEntry?
    @State private var error: String?

    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            DisclosureGroup("Auto-accept rules", isExpanded: $expanded) {
                VStack(alignment: .leading, spacing: 8) {
                    Text("Set up a one-time rule from someone’s profile. Only you can see your rules.")
                        .font(.caption).foregroundStyle(PulseTheme.textSecondary)
                    if loading { ProgressView("Checking rules…") }
                    if !loading, error == nil, page?.rules.isEmpty == true { Text("No active rules on this page.").font(.caption) }
                    ForEach(page?.rules ?? []) { row in
                        HStack {
                            VStack(alignment: .leading) {
                                Text(row.name.isEmpty ? row.username : row.name)
                                Text("@\(row.username) · Next \(connectionSignalName(row.signal))").font(.caption)
                            }
                            Spacer()
                            Button("Turn off") { revoking = row }.disabled(loading || revoking != nil || error != nil)
                                .accessibilityLabel("Turn off auto-accept for \(row.name.isEmpty ? row.username : row.name)")
                        }
                    }
                    if let error { Text(error).font(.caption).foregroundStyle(.red) }
                    HStack {
                        Button("Refresh") { reload += 1 }.disabled(loading || revoking != nil)
                        if !after.isEmpty {
                            Button("First page") { page = nil; after = "" }.disabled(loading || revoking != nil)
                        }
                        if let next = page?.nextCursor {
                            Button("Next page") { page = nil; after = next }.disabled(loading || revoking != nil || error != nil)
                        }
                    }.font(.caption)
                }
            }.disabled(revoking != nil)
        }
        .task(id: "\(expanded):\(after):\(reload):\(scenePhase):\(revoking != nil)") {
            let api = session.api, epoch = session.sessionGeneration
            guard expanded, scenePhase == .active, revoking == nil, owns(api, epoch) else { return }
            while owns(api, epoch), revoking == nil {
                let tick = session.realtimeRefreshTick
                loading = page == nil
                await refresh(api, epoch)
                if session.sessionGeneration == epoch { loading = false }
                do { try await session.waitForConnectionRefresh(since: tick) } catch { return }
            }
        }
        .task(id: revoking?.peerId) {
            guard let row = revoking else { return }
            let api = session.api, epoch = session.sessionGeneration
            guard owns(api, epoch) else { return }
            defer { if session.sessionGeneration == epoch { revoking = nil } }
            let receipt = try? await api.setAnuxeveAutoAcceptRule(peer: row.peerId, signal: "off", revision: row.revision)
            guard owns(api, epoch) else { return }
            await refresh(api, epoch)
            if owns(api, epoch), receipt == nil, page?.rules.contains(where: { $0.peerId == row.peerId }) == true {
                error = "Revocation not confirmed. Refresh and retry."
            }
        }
    }

    private func owns(_ api: PulseAPIClient, _ epoch: UUID) -> Bool {
        !Task.isCancelled && session.sessionGeneration == epoch && session.viewer?.id == api.userId
    }

    private func refresh(_ api: PulseAPIClient, _ epoch: UUID) async {
        do {
            let result = try await api.anuxeveAutoAcceptRules(after: after)
            guard owns(api, epoch) else { return }
            page = result
            error = result == nil ? "Auto-accept management is unavailable on this server." : nil
        } catch {
            if owns(api, epoch) { self.error = "Couldn’t refresh auto-accept rules." }
        }
    }
}

@MainActor
private struct ConnectionSignalPreferencesView: View {
    @ObservedObject var session: PulseSession
    @Environment(\.scenePhase) private var scenePhase
    @State private var receipt: AnuxeveConnectionPreferences?
    private struct Change: Equatable {
        var signal: String? = nil
        var spark: Bool? = nil
        var flare: Bool? = nil
        var limit: Int? = nil
    }
    @State private var pending: Change?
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
                Picker("Preferred connection request", selection: Binding(
                    get: { receipt.preferredSignal },
                    set: { if pending == nil, $0 != receipt.preferredSignal { pending = Change(signal: $0) } }
                )) {
                    Text("Spark").tag("spark")
                    Text("Flare").tag("flare")
                }
                .pickerStyle(.segmented).disabled(loading || pending != nil || error != nil)
                if let spark = receipt.acceptsSpark, let flare = receipt.acceptsFlare {
                    Text("Incoming requests").font(.subheadline.weight(.semibold))
                    Toggle("Allow Spark requests", isOn: Binding(
                        get: { spark },
                        set: { if pending == nil, $0 != spark { pending = Change(spark: $0) } }
                    )).disabled(loading || pending != nil || error != nil)
                    Toggle("Allow Flare requests", isOn: Binding(
                        get: { flare },
                        set: { if pending == nil, $0 != flare { pending = Change(flare: $0) } }
                    )).disabled(loading || pending != nil || error != nil)
                    Text("Turning a request type off affects new requests only.").font(.caption)
                }
                if let limit = receipt.connectionLimit {
                    ConnectionLimitEditor(limit: limit, disabled: loading || pending != nil || error != nil) {
                        if pending == nil { pending = Change(limit: $0) }
                    }.id("\(receipt.ownerId):\(limit)")
                }
            }
            if loading || pending != nil { ProgressView("Checking preference…") }
            if unavailable { Text("Connection preferences are unavailable on this server.").font(.caption) }
            if let error {
                Text(error).font(.caption).foregroundStyle(.red)
                Button("Refresh preference") { retry += 1 }.disabled(loading || pending != nil)
            }
        }
        .task(id: "\(retry):\(scenePhase):\(pending != nil)") {
            let api = session.api, epoch = session.sessionGeneration
            guard scenePhase == .active, pending == nil, owns(api, epoch) else { return }
            while owns(api, epoch), pending == nil {
                let tick = session.realtimeRefreshTick
                loading = true
                await read(api, epoch)
                if owns(api, epoch) { loading = false }
                do { try await session.waitForConnectionRefresh(since: tick) } catch { return }
            }
        }
        .task(id: pending) {
            let api = session.api, epoch = session.sessionGeneration
            guard owns(api, epoch), let pending, let receipt else { return }
            defer { if owns(api, epoch) { self.pending = nil } }
            do {
                let accepted = try await api.setAnuxeveConnectionPreferences(revision: receipt.revision, signal: pending.signal, spark: pending.spark, flare: pending.flare, limit: pending.limit)
                guard owns(api, epoch) else { return }
                self.receipt = accepted
            } catch {
                guard owns(api, epoch) else { return }
                await read(api, epoch)
                guard owns(api, epoch), self.receipt?.matches(signal: pending.signal, spark: pending.spark, flare: pending.flare, limit: pending.limit) != true else { return }
                self.error = "Change not confirmed. Refresh before trying again."
            }
        }
    }
    private func owns(_ api: PulseAPIClient, _ epoch: UUID) -> Bool {
        !Task.isCancelled && session.sessionGeneration == epoch && session.viewer?.id == api.userId
    }
    private func read(_ api: PulseAPIClient, _ epoch: UUID) async {
        do {
            let result = try await api.anuxeveConnectionPreferences()
            guard owns(api, epoch) else { return }
            if result == nil || (result?.revision ?? -1) >= (receipt?.revision ?? -1) {
                receipt = result; unavailable = result == nil; error = nil
            }
        } catch {
            if owns(api, epoch) { self.error = "Could not check the preference." }
        }
    }
}

private struct ConnectionLimitEditor: View {
    let limit: Int
    let disabled: Bool
    let save: (Int) -> Void
    @State private var text: String

    init(limit: Int, disabled: Bool, save: @escaping (Int) -> Void) {
        self.limit = limit
        self.disabled = disabled
        self.save = save
        _text = State(initialValue: String(limit))
    }

    var body: some View {
        let value = Int32(text).map { Int($0) }
        VStack(alignment: .leading, spacing: 6) {
            Text("Connection limit").font(.subheadline.weight(.semibold))
            Text("Applies to future connections. Existing connections stay in place. Set 0 for no limit.")
                .font(.caption).foregroundStyle(PulseTheme.textSecondary)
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
            Button("Save limit") { if let value { save(value) } }
                .disabled(disabled || value == nil || value == limit)
        }
    }
}

@MainActor
private struct AnuxeveSupportPanel:View{
 @ObservedObject var session:PulseSession
 @State private var data:AnuxeveSupportReceipt?
 @State private var subject="",message="",category="help"
 @State private var pending:AnuxeveSupportWrite?
 @State private var busy=false
 @State private var error:String?
 @State private var confirmClose=false
 @State private var failedRead=false
 @State private var loadTarget:String?
 @Environment(\.pulseBotanicalTheme) private var botanicalTheme
 @FocusState private var focused: Field?
 private enum Field:Hashable{case subject,details,reply}
 private var accent:Color{botanicalTheme.seasonalAppearance == nil ? PulseTheme.accent : PulseTheme.emberGlowTop}
 private var seasonal:Bool{botanicalTheme.seasonalAppearance != nil}
 var body:some View{
  VStack(alignment:.leading,spacing:10){
   Text("Support").font(.headline).accessibilityAddTraits(.isHeader)
   Text("Contact support or report an issue. Elite and Legacy requests receive queue priority. Never include passwords or payment details.").font(.caption).foregroundStyle(.secondary)
   if let error{Text(error).font(.caption).foregroundStyle(.red)}
   if let ticket=data?.ticket{
    Button("Back to requests"){Task{await load(nil)}}.disabled(busy)
    Text(ticket.subject).font(.subheadline.weight(.semibold))
    Text(ticket.state.capitalized+" · "+["Standard","Elite priority","Legacy priority"][ticket.priority]).font(.caption)
    ForEach(data?.messages ?? []){m in VStack(alignment:.leading,spacing:3){Text(m.role=="staff" ? "Support team":"You").font(.caption).foregroundStyle(.secondary);Text(m.body).font(.subheadline)}}
    if ticket.state=="open"{
     supportField("Reply",field:.reply){TextField("Reply",text:$message,axis:.vertical).lineLimit(2...5).focused($focused,equals:.reply)}
     Button("Send reply"){Task{await write("reply")}}.buttonStyle(.borderedProminent).tint(accent).disabled(busy||message.trimmingCharacters(in:.whitespacesAndNewlines).isEmpty||message.count>2000)
     Button("Close request",role:.destructive){confirmClose=true}.disabled(busy)
    }
   }else{
    ForEach(data?.tickets ?? []){t in Button(t.subject+" · "+t.state){Task{await load(t.id)}}.disabled(busy)}
    if data != nil{
     Picker("Category",selection:$category){ForEach(["help","issue","account","billing"],id:\.self){Text($0.capitalized).tag($0)}}.disabled(busy)
     supportField("Subject",field:.subject){TextField("Subject",text:$subject).focused($focused,equals:.subject)}
     supportField("Details",field:.details){TextField("Details",text:$message,axis:.vertical).lineLimit(3...6).focused($focused,equals:.details)}
     Button("Submit request"){Task{await write("create")}}.buttonStyle(.borderedProminent).tint(accent).disabled(busy||subject.trimmingCharacters(in:.whitespacesAndNewlines).isEmpty||message.trimmingCharacters(in:.whitespacesAndNewlines).isEmpty||subject.count>120||message.count>2000)
    }
   }
   if busy{
    ProgressView(data == nil ? "Loading support…" : "Updating support…").tint(accent)
   }else{
    Button(failedRead ? "Retry loading support" : "Refresh support"){Task{await load(failedRead ? loadTarget : data?.ticket?.id)}}
   }
  }
  .frame(maxWidth:.infinity,alignment:.leading)
  .modifier(PulseBotanicalPanelChrome())
  .task(id:session.sessionGeneration){await load(nil)}
  .confirmationDialog("Close this support request?",isPresented:$confirmClose,titleVisibility:.visible){Button("Close request",role:.destructive){Task{await write("close")}}}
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
  .disabled(busy)
 }
 private func load(_ id:String?)async{
  guard !busy,let owner=session.viewer?.id else{return}
  busy=true;error=nil;failedRead=false;loadTarget=id
  let epoch=session.sessionGeneration,api=session.api
  defer{busy=false}
  do{
   let receipt=try await api.anuxeveSupport(ticketId:id)
   guard !Task.isCancelled,session.sessionGeneration==epoch,session.viewer?.id==owner else{return}
   if data?.ticket?.id != receipt.ticket?.id{message="";pending=nil;focused=nil}
   data=receipt
  }catch{
   guard !Task.isCancelled,session.sessionGeneration==epoch,session.viewer?.id==owner else{return}
   failedRead=true;self.error="Couldn't load support. Your draft is unchanged."
  }
 }
 private func write(_ action:String)async{
  guard !busy,let owner=session.viewer?.id else{return}
  var draft=AnuxeveSupportWrite(action:action,ticketId:data?.ticket?.id ?? "",subject:action=="create" ? subject.trimmingCharacters(in:.whitespacesAndNewlines):"",category:category,body:action=="close" ? "":message.trimmingCharacters(in:.whitespacesAndNewlines))
  if var p=pending{let id=p.clientId;p.clientId="";if p==draft{draft.clientId=id}}
  if draft.clientId.isEmpty{draft.clientId=UUID().uuidString}
  pending=draft;busy=true;error=nil;failedRead=false;let epoch=session.sessionGeneration,api=session.api
  defer{busy=false}
  do{let r=try await api.anuxeveSupportWrite(draft);guard !Task.isCancelled,session.sessionGeneration==epoch,session.viewer?.id==owner else{return};data=r;pending=nil;subject="";message=""}catch{if !Task.isCancelled,session.sessionGeneration==epoch{self.error="Request not confirmed. Retry the same request."}}
 }
}
