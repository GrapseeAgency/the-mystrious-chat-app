import SwiftUI

/// More → Stories - the real surface behind the dock menu. It shows the live
/// 24h status feed (shared [StoriesSessionModel]) with "My status" first;
/// rows open the full-screen viewer, the persistent "Add status" affordance
/// opens the composer (web-defect D1 fixed: reachable even while a story is
/// live). Empty / failed / loading states are honest and distinct.
struct StoriesView: View {
    @ObservedObject var session: PulseSession

    @Environment(\.dismiss) private var dismiss
    @Environment(\.accessibilityReduceMotion) private var reduceMotion
    @Environment(\.pulseBotanicalTheme) private var botanicalTheme

    private var accent: Color { botanicalTheme == .glass ? PulseSoftSurface.accent : (botanicalTheme.seasonalAppearance == nil ? PulseTheme.emeraldDeep : PulseTheme.emberGlowTop) }
    private var ink:Color {botanicalTheme == .glass ? PulseSoftSurface.ink : PulseTheme.titleOnWash}

    private enum Phase: Equatable {
        case loading
        case loaded
        case failed(String)

        static func == (lhs: Phase, rhs: Phase) -> Bool {
            switch (lhs, rhs) {
            case (.loading, .loading), (.loaded, .loaded): return true
            case (.failed(let a), .failed(let b)): return a == b
            default: return false
            }
        }
    }

    @State private var phase: Phase = .loading
    @State private var viewerVisit: StoryListVisit?
    @State private var composerPresent = false

    private var model: StoriesSessionModel? { session.stories }

    var body: some View {
        NavigationStack {
            ZStack(alignment: .top) {
                switch phase {
                case .loading:
                    VStack(spacing: 14) {
                        Text("Loading live stories").font(.subheadline).foregroundStyle(.secondary)
                        ForEach(0..<3, id: \.self) { _ in
                            skeletonRow
                        }
                        Spacer()
                    }
                    .padding(.top, 12)

                case .failed(let message):
                    VStack(spacing: 14) {
                        ContentUnavailableCompat(title: "Can't load stories", systemImage: "wifi.exclamationmark", note: message)
                        Button("Retry") {
                            phase = .loading
                            Task { await load() }
                        }
                        .buttonStyle(PulseButtonStyle())
                        .foregroundStyle(accent)
                    }
                    .padding(16)

                case .loaded:
                    ScrollView {
                        LazyVStack(spacing: 0) {
                            addStatusRow
                            HStack{Text("Live now").font(.headline).accessibilityAddTraits(.isHeader);Spacer()}
                                .padding(.horizontal,20).padding(.top,16).padding(.bottom,6)
                            if (model?.groups ?? []).isEmpty {
                                ContentUnavailableCompat(
                                    title: "No stories yet",
                                    systemImage: "sparkles",
                                    note: "Share the first one.",
                                )
                                .padding(.top, 24)
                            } else {
                                ForEach(Array((model?.groups ?? []).enumerated()), id: \.offset) { _, group in
                                    storyRow(group)
                                }
                            }
                        }
                        .padding(.vertical, 8)
                    }.refreshable{await load()}
                }
            }
            .frame(maxWidth: .infinity, maxHeight: .infinity)
            .tint(accent)
            .seasonalSubpage()
            .navigationTitle("Stories")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .topBarLeading) {
                    NavigationLink { LiveStoryHistoryView(session: session) } label: { Text("History") }
                        .accessibilityIdentifier("stories-history")
                }
                ToolbarItem(placement: .topBarTrailing) {
                    Button("Done") { dismiss() }
                }
            }
            .modifier(StoryNavigationChrome())
        }
        .presentationDetents([.large])
        .presentationDragIndicator(.visible)
        .task {
            if model?.flags.loadedOnce != true { phase = .loading }
            await load()
        }
        .fullScreenCover(item: $viewerVisit) { visit in
            if let model,session.ownsForegroundSignIn(session.api,epoch:visit.epoch) {
                StoryViewerView(session:session,stories:model,startUserId:nil,listVisit:visit) {
                    viewerVisit=nil
                    Task { await load() } // Refresh rings on return.
                }.id(visit.id)
            } else {
                Button("Close stories") {viewerVisit=nil}
            }
        }
        .fullScreenCover(isPresented: $composerPresent) {
            if let model {
                StoryComposerView(session: session, stories: model, onPublished: {
                    composerPresent = false
                    Task { await load() }
                }, onClose: { composerPresent = false })
            }
        }
    }

    // D1: the composer is reachable even while a story is live

    private var addStatusRow: some View {
        Button {
            PulseHaptics.tap()
            composerPresent = true
        } label: {
            HStack(spacing: 14) {
                ZStack {
                    Circle()
                        .fill(accent.opacity(0.14))
                        .frame(width: 56, height: 56)
                    ChatInk.plus.glyph(20)
                        .foregroundStyle(accent)
                }
                VStack(alignment: .leading, spacing: 3) {
                    Text("Add a story")
                        .font(.headline)
                        .foregroundStyle(ink)
                    Text("Text, photo, or video · visible for 24 hours")
                        .font(.subheadline)
                        .foregroundStyle(.secondary)
                }
                Spacer()
            }
            .padding(.horizontal, 16)
            .padding(.vertical, 8)
            .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
        .accessibilityLabel("Add a story")
    }

    // rows

    private func storyRow(_ group: WireStoryGroup) -> some View {
        let name = group.user?.name ?? "Someone"
        let count = group.stories?.count ?? 0
        let isMine = group.mine == true
        let hasLive = !(group.stories ?? []).isEmpty
        return Button {
            PulseHaptics.tap()
            if isMine && !hasLive {
                composerPresent = true // web parity: empty own cell = composer
            } else {
                let epoch=session.sessionGeneration
                guard let author=group.user?.id,!author.isEmpty,
                      session.ownsForegroundSignIn(session.api,epoch:epoch) else{return}
                // SwiftUI presents the value with the tap, not a second optional
                // that the initial presentation closure could still see as nil.
                viewerVisit=StoryListVisit(author:author,epoch:epoch)
            }
        } label: {
            HStack(spacing: 14) {
                StoryRingCell(
                    name: name,
                    color: group.user?.color,
                    ring: ring(for: group),
                    plus: !isMine ? false : !hasLive, // D1: plus badge even while live
                    label: name,
                    onPress: {},
                )
                .disabled(true)
                .allowsHitTesting(false)

                VStack(alignment: .leading, spacing: 3) {
                    Text(isMine ? "Your story" : name)
                        .font(.headline)
                        .foregroundStyle(ink)
                        .fixedSize(horizontal:false,vertical:true)
                    Text(count == 1 ? "1 story" : "\(count) stories")
                        .font(.subheadline)
                        .foregroundStyle(.secondary)
                }
                Spacer()
                if isMine {
                    chip("You", icon: "person.fill")
                } else if group.allSeen == true {
                    chip("Seen", icon: "checkmark")
                }
                ChatInk.chevronRight.glyph(15)
                    .foregroundStyle(.tertiary)
            }
            .padding(.horizontal, 16)
            .padding(.vertical, 8)
            .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
        .accessibilityLabel("Story from \(isMine ? "you" : name), \(count == 1 ? "1 story" : "\(count) stories")")
    }

    private func chip(_ text: String, icon: String) -> some View {
        Label(text, systemImage: icon)
            .font(.caption.weight(.semibold))
            .foregroundStyle(accent)
            .padding(.horizontal, 9)
            .padding(.vertical, 4)
            .background(Capsule().fill(accent.opacity(0.14)))
    }

    private func ring(for group: WireStoryGroup) -> StoryRingCell.Ring {
        if group.allSeen == true { return .seen }
        return .unseen
    }

    private var skeletonRow: some View {
        HStack(spacing: 14) {
            Circle()
                .fill(PulseTheme.glassFill)
                .frame(width: 56, height: 56)
            VStack(alignment: .leading, spacing: 8) {
                RoundedRectangle(cornerRadius: 4)
                    .fill(PulseTheme.glassFill)
                    .frame(width: 120, height: 12)
                RoundedRectangle(cornerRadius: 4)
                    .fill(PulseTheme.glassFill)
                    .frame(width: 64, height: 10)
            }
            Spacer()
        }
        .padding(.horizontal, 16)
        .opacity(0.7)
    }

    // data

    private func load() async {
        guard let model else {
            phase = .failed("Pick who you are on this device first.")
            return
        }
        let api=session.api,epoch=session.sessionGeneration
        await model.refresh(quiet:false)
        guard !Task.isCancelled,session.ownsForegroundSignIn(api,epoch:epoch),session.stories===model else{
            phase = .failed("Reopen Stories with your signed-in account.");return
        }
        if model.flags.lastError != nil || model.flags.loading || !model.flags.loadedOnce {
            phase = .failed(model.flags.lastError ?? "Can't reach the gateway")
        } else {
            phase = .loaded
        }
    }
}

/// Seasonal pages render on a dark canvas even if the presenting sheet is
/// light. Specify the same mode for native nav buttons, title and Back, with
/// an opaque paired background so the OS cannot choose ink for the wrong layer.
struct StoryNavigationChrome: ViewModifier {
    @Environment(\.pulseBotanicalTheme) private var theme
    @Environment(\.colorScheme) private var systemScheme
    @Environment(\.colorSchemeContrast) private var contrast
    func body(content:Content)->some View {
        let scheme:ColorScheme=theme.seasonalAppearance != nil ? .dark : systemScheme
        let dark=scheme == .dark
        let background:Color=contrast == .increased ? (dark ? .black : .white) :
            (dark ? Color(red:0.17,green:0.14,blue:0.13) : Color(red:0.99,green:0.98,blue:0.96))
        return content
            .toolbarBackground(background,for:.navigationBar)
            .toolbarBackground(.visible,for:.navigationBar)
            .toolbarColorScheme(scheme,for:.navigationBar)
            .tint(dark ? Color.white : Color.black)
    }
}
