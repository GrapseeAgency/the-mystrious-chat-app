import SwiftUI
import ImageIO

/// Wave 6 - the full user page (F-CP-03, user-route-page.tsx +
/// user-profile-sheet.tsx parity): hero + presence, @handle, status
/// glyph+text, bio, REAL stats grid (GET /api/users/{id}/stats), rooms in
/// common (max 3 + "+N more"), member-since/last-seen stamps, and the
/// Message / Block|Unblock / Report actions.
public struct UserRoute: Hashable {
    public let userId: String
    public let name: String
    /// Section 14 item 3 - the navigation generation captured when this
    /// route was REQUESTED. A newer navigation choice after that must yield
    /// the delivery. Defaulted so every existing constructor call site and
    /// test keeps compiling unchanged.
    public var navGeneration: UUID? = nil

    public init(userId: String, name: String, navGeneration: UUID? = nil) {
        self.userId = userId
        self.name = name
        self.navGeneration = navGeneration
    }

    /// True when no NEWER navigation intent displaced this route while it
    /// was in flight (the pure yield contract, unit-tested).
    public func shouldDeliver(currentGeneration: UUID?) -> Bool {
        navGeneration == nil || navGeneration == currentGeneration
    }
}

struct UserPageView: View {
    @ScaledMetric(relativeTo:.title2) private var profileNameSize:CGFloat=22.0
    @ScaledMetric(relativeTo:.caption) private var handleSize:CGFloat=12.0
    let initial: WireUser?
    let userId: String
    @ObservedObject var session: PulseSession
    var onOpenRoom: (WireConversationSummary) -> Void

    @State private var messageTask: Task<Void, Never>?
    @State private var blockTask: Task<Void, Never>?
    @State private var roomTask: Task<Void, Never>?
    @State private var openingSharedRoom: String?
    @State private var sharedRoomError: String?
    @State private var profileRetry=0
    @State private var retryingProfile=false
    @State private var presenceFresh=false
    @State private var coverStyle: AnuxeveProfileExpression?
    @StateObject private var profileHeaderAudio = ProfileHeaderAudio()
    @State private var worldScene = "classic"
    @State private var worldAtmosphere = "natural"
    @State private var verifiedProfile: WireVerificationBadge?
    private var coverHeight: CGFloat {
        switch coverStyle?.layout { case "immersive": 186; case "dynamic": 148; default: 120 }
    }
    @Environment(\.scenePhase) private var scenePhase
    @Environment(\.pulseBotanicalTheme) private var botanicalTheme

    private var seasonal: Bool { botanicalTheme.seasonalAppearance != nil }
    private var profileAccent: Color { seasonal ? PulseTheme.emberGlowTop : PulseTheme.accent }
    private var messageInk: Color { seasonal ? Color(red: 0.15, green: 0.10, blue: 0.08) : .white }
    private var messageFill: AnyShapeStyle {
        seasonal ? AnyShapeStyle(profileAccent) : AnyShapeStyle(PulseTheme.brandGradient)
    }
    @StateObject private var model = UserPageModel()

    private struct ProfileReadKey: Equatable {
        let scope: PulseProfileSignedScope?
        let phase: ScenePhase
        let retry: Int
    }
    private var profileScope: PulseProfileSignedScope? {
        PulseProfileSignedScope(session.sessionGeneration,session.api,viewer:session.viewer?.id,subject:userId)
    }
    private var sharedRoomScope: PulseProfileSignedScope? {
        guard scenePhase == .active, model.isConfigured(epoch: session.sessionGeneration,target:userId),
              model.user?.id==userId,model.profileIsCurrent,model.blockKnown,!model.blocked,session.viewer?.id != userId else{return nil}
        return profileScope
    }

    var body: some View {
        Group {
            if !model.isConfigured(epoch: session.sessionGeneration, target: userId) {
                ProgressView("Loading profile…")
            } else if let user = model.user,model.profileIsCurrent,scenePhase == .active,!model.blocked {
                content(user)
                    .fullProfileNativeAccess(session: session, subject: userId, entry: .visitor) {
                        scenePhase == .active && model.isConfigured(epoch: session.sessionGeneration, target: userId) &&
                            model.user?.id == userId && model.profileIsCurrent &&
                            (session.viewer?.id == userId || model.blockKnown) && !model.blocked && !model.blockBusy
                    }
            } else if model.blockKnown && model.blocked {
                VStack(spacing: 16) {
                    ContentUnavailableCompat(title: "Profile unavailable", systemImage: "person.slash", note: "You blocked this account.")
                    Button("Unblock") {
                        blockTask?.cancel()
                        blockTask = Task { await model.toggleBlock() }
                    }
                    .disabled(model.blockBusy)
                }
            } else if let error = model.errorText {
                VStack(spacing:16) {
                    ContentUnavailableCompat(title:"Profile unavailable",systemImage:"person.slash",note:error)
                    if retryingProfile {
                        ProgressView("Retrying…")
                    }else{
                        Button("Retry"){retryingProfile=true;profileRetry+=1}.disabled(model.blockBusy||scenePhase != .active)
                    }
                }
            } else {
                ProgressView("Loading profile…")
            }
        }
        .frame(maxWidth: .infinity, maxHeight: .infinity)
        .seasonalSubpage()
        .tint(profileAccent)
        .navigationTitle(scenePhase == .active && model.profileIsCurrent &&
            model.isConfigured(epoch:session.sessionGeneration,target:userId) ? (model.user?.name ?? "Profile") : "Profile")
        .navigationBarTitleDisplayMode(.inline)
        .task(id: ProfileReadKey(scope:profileScope,phase:scenePhase,retry:profileRetry)) {
            presenceFresh=false
            guard scenePhase == .active,let scope=profileScope else { return }
            let epoch=session.sessionGeneration
            model.configure(session: session, userId: userId)
            await model.load()
            guard !Task.isCancelled,scenePhase == .active,profileScope==scope,model.isConfigured(epoch:epoch,target:userId) else{return}
            presenceFresh=model.user?.id==userId
            retryingProfile=false
            while !Task.isCancelled {
                do { try await Task.sleep(nanoseconds: 15_000_000_000) } catch { return }
                await model.refreshProfile()
                guard !Task.isCancelled,scenePhase == .active,profileScope==scope,model.isConfigured(epoch:epoch,target:userId) else{return}
                presenceFresh=model.user?.id==userId
            }
        }
        .task(id: sharedRoomScope) {
            guard !Task.isCancelled else { return }
            model.retireSharedRooms()
            guard let scope = sharedRoomScope else { return }
            while !Task.isCancelled && sharedRoomScope == scope {
                await model.refreshSharedRooms()
                do { try await Task.sleep(for: .seconds(15)) } catch { return }
            }
        }
        .task(id:model.profileUntil){
            guard let deadline=model.profileUntil else{return}
            do{try await ContinuousClock().sleep(until:deadline,tolerance:.zero)}catch{return}
            if !Task.isCancelled { model.expireProfile(at:deadline) }
        }
        .task(id: model.sharedRoomsUntil) {
            guard let deadline = model.sharedRoomsUntil else { return }
            do { try await ContinuousClock().sleep(until:deadline,tolerance:.zero) } catch { return }
            if !Task.isCancelled { model.expireSharedRooms(at:deadline) }
        }
        .onChange(of: sharedRoomScope) { _, _ in
            roomTask?.cancel();roomTask=nil;openingSharedRoom=nil;sharedRoomError=nil
        }
        .onChange(of:scenePhase){_,phase in
            if phase != .active{presenceFresh=false;model.retireProfile()}
        }
        .onDisappear {
            presenceFresh=false
            messageTask?.cancel();blockTask?.cancel();roomTask?.cancel();model.retireProfile()
        }
        .onChange(of: profileScope) { _, _ in messageTask?.cancel(); blockTask?.cancel() }
    }

    @ViewBuilder
    private func content(_ user: WireUser) -> some View {
        ScrollView {
            VStack(spacing: 14) {
                hero(user)
                if session.viewer?.id != nil && session.viewer?.id != userId && model.blockKnown && !model.blocked {
                    AnuxevePeerPanel(session: session, peer: userId)
                        .id("\(session.sessionGeneration)-\(userId)")
                }
                statusAndBio(user)
                if session.viewer?.id != nil && session.viewer?.id != userId && model.blockKnown && !model.blocked {
                    // Keep signed playback discoverable before unrelated profile panels.
                    AnuxeveWorldPanel(session:session,subject:userId,onScene:{worldScene=$0},onAtmosphere:{worldAtmosphere=$0},headerAudio:profileHeaderAudio)
                        .id("\(session.sessionGeneration)-\(userId)-world")
                    NativeProfileSoundtrackPanel(session:session,subject:userId,headerAudio:profileHeaderAudio).id("\(session.sessionGeneration)-\(userId)-soundtrack")
                }
                if session.viewer?.id == user.id { statsGrid }
                roomsInCommon
                stampsFooter(user)
                actions(user)
                if session.viewer?.id != nil && session.viewer?.id != userId {
                    if model.blockKnown && !model.blocked {
                        AnuxeveTrophyShelf(session: session, subject: userId).id("\(session.sessionGeneration)-\(userId)-trophies")
                        NativePriorityContactControl(session: session, peer: userId)
                        NativeVoiceBioPanel(session: session, subject: userId)
                        NativeActivityPresencePanel(session:session,subject:userId).id("\(session.sessionGeneration)-\(userId)-activity")
                        AnuxeveExpressionPanel(session:session,subject:userId,onStyle:{coverStyle=$0}).id("\(session.sessionGeneration)-\(userId)-expression")
                    }
                }
                if model.reportOpen {
                    ReportPanelView(reported: user, session: session) {
                        model.reportOpen = false
                    }
                }
            }
            .padding(14)
            .padding(.bottom, 24)
        }
    }

    // hero

    private var online:Bool{
        guard presenceFresh,scenePhase == .active,let user=model.user,user.id==userId,user.lastSeenAt != nil,
              user.availability != "offline",user.availability != "away" else{return false}
        return session.isOnline(userId)
    }

    private func hero(_ user: WireUser) -> some View {
        VStack(spacing: 10) {
            // R39 - cover picture banner (web parity) when the member set one.
            if let cover = user.coverImage, !cover.isEmpty {
                // R45 re-audit: the member's cover rides the authenticated
                // media fetch (co-member grant server-side); the glass band
                // stays the fallback on any denial.
                ProtectedProfileCover(session: session, subject: user.id, path: cover)
                .frame(height: coverHeight)
                .frame(maxWidth: .infinity)
                .modifier(ProfileCoverDepth(layout: coverStyle?.layout, mood: coverStyle?.mood))
                .clipShape(RoundedRectangle(cornerRadius: 24, style: .continuous))
                .overlay(
                    RoundedRectangle(cornerRadius: 24, style: .continuous)
                        .strokeBorder(PulseTheme.hairlineSoft, lineWidth: 1)
                )
                .accessibilityLabel("Cover picture of \(user.name)")
            } else if let layout = coverStyle?.layout, layout != "classic" {
                AnuxeveProfileScene(theme: worldScene, interactive: layout == "immersive", atmosphere: worldAtmosphere)
                    .frame(height: coverHeight)
                    .modifier(ProfileCoverDepth(layout: layout, mood: coverStyle?.mood))
                    .clipShape(RoundedRectangle(cornerRadius: 24))
            }
            PulseAvatar(
                name: user.name,
                color: PulseTheme.color(named: user.color),
                photoURL: PulseTheme.photoURL(user.avatar),
                online: online,
                size: 96, subject: user.id,
            )
            .overlay { ProfileAvatarAura(style: coverStyle) }
            .overlay { ProfileVerificationRim(badge: verifiedProfile) }
            HStack(spacing: 6) {
                Text(user.name)
                    .font(.system(size: profileNameSize, weight: .bold))
                    .foregroundStyle(PulseTheme.titleOnWash)
                    .multilineTextAlignment(.center)
                ProfileVerifiedNameMark(badge: verifiedProfile)
            }
            .modifier(ProfileVerificationFeed(session: session, subject: user.id, update: { verifiedProfile = $0 }))
            if let handle = user.username {
                PremiumProfileHandle(text:"@\(handle)",enabled:coverStyle?.nameMotion==true,tint:profileAccent)
                    .font(.system(size: handleSize, weight: .bold, design: .monospaced))
                    .foregroundStyle(profileAccent)
                    .padding(.horizontal, 12)
                    .padding(.vertical, 5)
                    .background(Capsule().fill(PulseTheme.glassFill))
                    .overlay(Capsule().strokeBorder(PulseTheme.hairlineStrong, lineWidth: 1))
            } else {
                Text("No handle yet")
                    .font(.system(size: 11, weight: .medium))
                    .foregroundStyle(PulseTheme.textTertiary)
            }
            if model.blockKnown && !model.blocked {
                ProfileHeaderAudioBar(audio: profileHeaderAudio, scope:
                    PulseProfileSignedScope(session.sessionGeneration, session.api, viewer: session.viewer?.id, subject: userId))
            }
            presencePill(user)
        }
        .frame(maxWidth: .infinity)
    }

    private func presencePill(_ user: WireUser) -> some View {
        let inForeground=scenePhase == .active && presenceFresh
        let showsOnline=inForeground && online && user.lastSeenAt != nil && user.availability != "offline" && user.availability != "away"
        let label: String
        if !inForeground {
            label = "Status unavailable"
        } else if user.availability == "offline" {
            label = "Offline"
        } else if user.lastSeenAt != nil && user.availability == "dnd" {
            label = "Do not disturb"
        } else if user.lastSeenAt != nil && user.availability == "away" {
            label = "Away"
        } else if showsOnline {
            label = "Online now"
        } else if let lastSeen = user.lastSeenAt {
            label = PulseFormat.rowTime(lastSeen)
        } else {
            label = "Last seen hidden"
        }
        return HStack(spacing: 6) {
            Circle()
                .fill(showsOnline ? PulseTheme.emerald : PulseTheme.presenceOffline)
            Text(label)
                .font(.system(size: 11, weight: .bold, design: .default))
                .textCase(.uppercase)
                .foregroundStyle(PulseTheme.textSecondary)
        }
        .padding(.horizontal, 12)
        .padding(.vertical, 6)
        .background(Capsule().fill(PulseTheme.glassFill))
        .overlay(Capsule().strokeBorder(PulseTheme.hairlineStrong, lineWidth: 1))
    }

    // status + bio

    @ViewBuilder
    private func statusAndBio(_ user: WireUser) -> some View {
        VStack(alignment: .leading, spacing: 6) {
            if user.statusEmoji != nil || (user.statusText ?? "").isEmpty == false {
                HStack(spacing: 6) {
                    // R18-b - the stored value is an icon ID; unknown/stale
                    // values normalize to the registry default (never raw emoji).
                    if let id = PulseStatusIconId.normalize(user.statusEmoji) {
                        Image(systemName: id.symbolName)
                            .font(.system(size: 13, weight: .semibold))
                            .foregroundStyle(profileAccent)
                            .accessibilityLabel(id.label)
                    }
                    if let text = user.statusText {
                        Text(text)
                            .font(.system(size: 13, weight: .semibold))
                            .foregroundStyle(PulseTheme.textPrimary)
                    }
                }
                .modifier(ProfileStatusMotion(effect: model.blockKnown && !model.blocked ? coverStyle?.statusMotion : nil,
                                              tint: profileAccent, glyph: user.statusEmoji, text: user.statusText))
                .id(session.sessionGeneration)
            }
            let bio = user.about?.trimmingCharacters(in: .whitespacesAndNewlines) ?? ""
            ProfileBioText(text: bio.isEmpty ? "No bio yet" : bio,
                style: bio.isEmpty ? nil : coverStyle?.bioStyle,
                accent: profileAccent, foreground: PulseTheme.textSecondary,
                typeface: bio.isEmpty ? nil : coverStyle?.bioFont,
                useGradient: bio.isEmpty ? nil : coverStyle?.bioGradient, animate: bio.isEmpty ? nil : coverStyle?.bioAnimated)
        }
        .frame(maxWidth: .infinity, alignment: .leading)
        .padding(12)
        .background(RoundedRectangle(cornerRadius: 16).fill(PulseTheme.rowFill))
        .overlay(RoundedRectangle(cornerRadius: 16).strokeBorder(PulseTheme.rowRim, lineWidth: 1))
    }

    /// stats (real GET /stats numbers)

    @ViewBuilder
    private var statsGrid: some View {
        VStack(alignment: .leading, spacing: 8) {
            Text("Activity")
                .font(.system(size: 11, weight: .semibold))
                .textCase(.uppercase)
                .foregroundStyle(PulseTheme.textSecondary)
            if let stats = model.stats {
                LazyVGrid(columns: [GridItem(.flexible()), GridItem(.flexible()), GridItem(.flexible())], spacing: 8) {
                    statCell("messages", stats.messages)
                    statCell("reactions", stats.reactions)
                    statCell("photos", stats.photos)
                    statCell("voice", stats.voiceNotes)
                    statCell("chats", stats.chats)
                    statCell("groups", stats.groups)
                }
            } else if model.statsFailed {
                Text("Stats unavailable right now.")
                    .font(.system(size: 12))
                    .foregroundStyle(PulseTheme.textSecondary)
                    .multilineTextAlignment(.center)
                    .frame(maxWidth: .infinity)
                    .padding(.vertical, 14)
                    .background(RoundedRectangle(cornerRadius: 12).fill(PulseTheme.glassFill))
                    .overlay(RoundedRectangle(cornerRadius: 12).strokeBorder(PulseTheme.hairlineSoft, lineWidth: 1))
            } else {
                RoundedRectangle(cornerRadius: 12)
                    .fill(PulseTheme.glassFill)
                    .frame(height: 56)
            }
        }
    }

    private func statCell(_ label: String, _ value: Int?) -> some View {
        let valueLabel = value.map { String($0) } ?? "Unavailable"
        return VStack(spacing: 2) {
            Text(valueLabel)
                .font(.system(size: 17, weight: .bold, design: .rounded))
                .foregroundStyle(PulseTheme.titleOnPanel)
            Text(label)
                .font(.system(size: 11))
                .foregroundStyle(PulseTheme.textTertiary)
        }
        .frame(maxWidth: .infinity, minHeight: 56)
        .background(RoundedRectangle(cornerRadius: 14).fill(PulseTheme.rowFill))
        .accessibilityElement(children: .combine)
        .accessibilityLabel("\(label): \(valueLabel)")
    }

    // rooms in common (max 3 + "+N more")

    @ViewBuilder
    private var roomsInCommon: some View {
        if sharedRoomScope != nil, !model.sharedRooms.isEmpty || sharedRoomError != nil {
            VStack(alignment: .leading, spacing: 8) {
                Text("Rooms in common")
                    .font(.system(size: 11, weight: .semibold))
                    .textCase(.uppercase)
                    .foregroundStyle(PulseTheme.textSecondary)
                ForEach(Array(model.sharedRooms.prefix(3)), id: \.id) { room in
                    Button {
                        guard let scope=sharedRoomScope,roomTask==nil else{return}
                        PulseHaptics.tap()
                        messageTask?.cancel()
                        sharedRoomError=nil
                        openingSharedRoom=room.id
                        roomTask=Task {
                            let reviewed=await model.confirmSharedRoom(room.id)
                            guard !Task.isCancelled,sharedRoomScope==scope,openingSharedRoom==room.id else{return}
                            roomTask=nil;openingSharedRoom=nil
                            if let reviewed{onOpenRoom(reviewed)}
                            else{sharedRoomError="This room couldn’t be confirmed as shared."}
                        }
                    } label: {
                        HStack(spacing: 10) {
                            RowAvatar(name: room.name ?? "Group", colorName: nil, photoPath: room.photo, size: 32, groupID: room.id)
                            Text(room.name ?? "Group")
                                .font(.system(size: 13, weight: .semibold))
                                .foregroundStyle(PulseTheme.titleOnPanel)
                                .lineLimit(1)
                            Spacer()
                            if openingSharedRoom==room.id {
                                ProgressView().controlSize(.small).accessibilityLabel("Confirming room access")
                            }else{
                                Text("\(room.members.count) \(room.members.count == 1 ? "member" : "members")")
                                    .font(.system(size: 11))
                                    .foregroundStyle(PulseTheme.textTertiary)
                            }
                        }
                        .padding(8)
                        .background(RoundedRectangle(cornerRadius: 12).fill(PulseTheme.rowFill))
                    }
                    .buttonStyle(PulseButtonStyle()).disabled(roomTask != nil)
                }
                if let sharedRoomError {
                    Text(sharedRoomError).font(.caption).foregroundStyle(.secondary)
                }
                if model.sharedRooms.count > 3 {
                    Text("+\(model.sharedRooms.count - 3) more")
                        .font(.system(size: 11, weight: .medium))
                        .foregroundStyle(PulseTheme.textTertiary)
                }
            }
        }
    }

    // member since / last seen

    private func stampsFooter(_ user: WireUser) -> some View {
        let joined = model.stats?.joinedAt ?? user.createdAt
        let joinedText = joined.flatMap { PulseFormat.dayLabel($0) } ?? ""
        let lastSeen: String
        if scenePhase != .active || !presenceFresh {
            lastSeen = "Status unavailable"
        } else if online && user.lastSeenAt != nil && user.availability != "offline" && user.availability != "away" {
            lastSeen = "Online now"
        } else if let stamp = user.lastSeenAt {
            // Profile authorization is the only source of the visitor's last
            // seen timestamp. A stats response may have a different lifetime.
            lastSeen = "Last active \(PulseFormat.rowTime(stamp))"
        } else {
            lastSeen = user.availability=="offline" ? "Offline" : "Last seen hidden"
        }
        return Text(joinedText.isEmpty ? lastSeen : "Member since \(joinedText)  ·  \(lastSeen)")
            .font(.system(size: 11))
            .foregroundStyle(PulseTheme.textSecondary)
            .frame(maxWidth: .infinity, alignment: .leading)
    }

    // actions

    private func actions(_ user: WireUser) -> some View {
        let isViewer = user.id == session.viewer?.id
        return VStack(spacing: 8) {
            if !isViewer {
                Button {
                    guard messageTask == nil, blockTask == nil, let scope=sharedRoomScope else { return }
                    session.noteRoomNavigationIntent()
                    let navigation = session.roomNavigationGeneration
                    messageTask = Task { @MainActor in
                        defer { messageTask = nil }
                        guard session.roomNavigationGeneration == navigation else { return }
                        if let conversation = await model.message(), !Task.isCancelled,
                           sharedRoomScope==scope,session.roomNavigationGeneration==navigation {
                            onOpenRoom(conversation)
                        }
                    }
                } label: {
                    Group {
                        if model.messaging {
                            ProgressView().tint(messageInk)
                        } else {
                            Label("Message \(firstName(user))", systemImage: "message.fill")
                                .font(.system(size: 14, weight: .bold))
                        }
                    }
                    .frame(maxWidth: .infinity, minHeight: 48)
                    .background(RoundedRectangle(cornerRadius: 16).fill(messageFill))
                    .foregroundStyle(messageInk)
                }
                .buttonStyle(PulseButtonStyle())

                HStack(spacing: 8) {
                    Button {
                        guard blockTask == nil else { return }
                        session.noteRoomNavigationIntent()
                        messageTask?.cancel()
                        blockTask = Task { @MainActor in
                            defer { blockTask = nil }
                            await model.toggleBlock()
                        }
                    } label: {
                        Group {
                            if model.blockBusy {
                                ProgressView()
                            } else {
                                Text(!model.blockKnown ? "Retry block status" : model.blocked ? "Unblock" : "Block")
                                    .font(.system(size: 13, weight: .semibold))
                            }
                        }
                        .frame(maxWidth: .infinity, minHeight: 42)
                    }
                    .buttonStyle(.bordered)
                    .tint(PulseTheme.rose500)

                    Button {
                        session.noteRoomNavigationIntent()
                        messageTask?.cancel()
                        PulseHaptics.tap()
                        withAnimation(.pulse(.pulseSoft, reduceMotion: PulseMotion.reduceMotion)) { model.reportOpen.toggle() }
                    } label: {
                        Text(model.reportOpen ? "Hide report" : "Report")
                            .font(.system(size: 13, weight: .semibold))
                            .frame(maxWidth: .infinity, minHeight: 42)
                    }
                    .buttonStyle(.bordered)
                    .tint(profileAccent)
                }
            }
        }
    }

    private func firstName(_ user: WireUser) -> String {
        user.name.split(separator: " ").first.map(String.init) ?? user.name
    }
}

// UserPage state holder (UDF): user + stats + pair block state +
// rooms-in-common overlap from the live conversations list.
@MainActor
final class UserPageModel: ObservableObject {
    @Published private(set) var user: WireUser?
    @Published private(set) var profileUntil: ContinuousClock.Instant?
    var profileIsCurrent:Bool { profileUntil.map{$0>ContinuousClock().now}==true }
    @Published private(set) var stats: WireUserStats?
    @Published private(set) var statsFailed = false
    @Published private(set) var blocked = false
    @Published private(set) var blockKnown = false
    private var reviewedBlockedAt: String?
    @Published private(set) var sharedRooms: [WireConversationSummary] = []
    @Published private(set) var sharedRoomsUntil: ContinuousClock.Instant?
    private var sharedRoomsRequest=UUID()
    private var openingRoom:UUID?
    @Published private(set) var messaging = false
    @Published private(set) var blockBusy = false
    @Published private(set) var errorText: String?
    @Published var reportOpen = false

    private weak var session: PulseSession?
    private var userId = ""
    private var configuredEpoch: UUID?
    private var configuredScope: PulseProfileSignedScope?
    private var blockRevision: UInt = 0
    private var profileRevision = UUID()
    private var profileRequest = UUID()
    private var serverProfileRevision: Int64?

    func isConfigured(epoch: UUID, target: String) -> Bool {
        guard configuredEpoch==epoch,userId==target,let session,let configuredScope else{return false}
        return configuredScope==PulseProfileSignedScope(epoch,session.api,viewer:session.viewer?.id,subject:target)
    }

    func configure(session: PulseSession, userId: String) {
        guard let scope=PulseProfileSignedScope(session.sessionGeneration,session.api,viewer:session.viewer?.id,subject:userId),
              configuredScope != scope else{return}
        configuredScope=scope
        configuredEpoch = session.sessionGeneration
        profileRevision = UUID()
        profileRequest = UUID(); serverProfileRevision = nil
        blockRevision &+= 1
        self.session = session
        self.userId = userId
        retireProfile();statsFailed=false;errorText=nil
        blocked = false; blockKnown = false; blockBusy = false; reviewedBlockedAt = nil
    }

    func load() async {
        guard let session, configuredEpoch == session.sessionGeneration else { return }
        let api = session.api, epoch = session.sessionGeneration, target = userId, blockTicket = blockRevision, accountStore = session.store
        let profileTicket = profileRevision
        func isCurrent() -> Bool {
            !Task.isCancelled && session.ownsSignedRoomRead(api, generation: epoch, store: accountStore) &&
                userId == target && profileRevision == profileTicket
        }
        await refreshProfile()
        guard isCurrent() else { return }
        if stats == nil, target == api.userId, user?.id == target {
            do {
                let fresh = try await api.userStats(target)
                guard isCurrent() else { return }
                stats = fresh
                statsFailed = false
            } catch {
                guard isCurrent() else { return }
                statsFailed = true
            }
        }
        guard isCurrent() else { return }
        if let state = try? await api.blockSnapshot(target: target) {
            guard isCurrent(), session.ownsSignedRoomRead(api, generation: epoch, store: accountStore) else { return }
            if blockTicket == blockRevision { blocked = state.blocked; reviewedBlockedAt = state.blockedAt; blockKnown = true }
        }
    }

    func retireProfile(){
        user=nil;profileUntil=nil;stats=nil;retireSharedRooms()
    }

    func expireProfile(at deadline:ContinuousClock.Instant){
        if profileUntil==deadline{
            retireProfile()
            errorText="Profile access couldn’t be confirmed."
        }
    }

    func retireSharedRooms() {
        sharedRoomsRequest=UUID();openingRoom=nil;sharedRoomsUntil=nil;sharedRooms=[]
    }

    func expireSharedRooms(at deadline:ContinuousClock.Instant) {
        if sharedRoomsUntil==deadline { sharedRoomsUntil=nil;sharedRooms=[] }
    }

    func refreshSharedRooms() async {
        if openingRoom==nil { _=await readSharedRooms(force:false) }
    }

    func confirmSharedRoom(_ id:String) async -> WireConversationSummary? {
        guard openingRoom==nil,let deadline=sharedRoomsUntil,deadline>ContinuousClock().now,
              sharedRooms.contains(where:{$0.id==id}) else{return nil}
        let operation=UUID()
        openingRoom=operation
        defer{if openingRoom==operation{openingRoom=nil}}
        return await readSharedRooms(force:true)?.first(where:{$0.id==id})
    }

    private func readSharedRooms(force:Bool) async -> [WireConversationSummary]? {
        guard let session,let store=session.store else{return nil}
        let api=session.api, epoch=session.sessionGeneration,target=userId,profileTicket=profileRevision,ticket=UUID()
        sharedRoomsRequest=ticket
        func owns() -> Bool {
            !Task.isCancelled && sharedRoomsRequest==ticket && isConfigured(epoch:epoch,target:target) &&
                profileRevision==profileTicket && blockKnown && !blocked && !blockBusy &&
                user?.id==target && profileIsCurrent && target != api.userId &&
                session.ownsSignedRoomRead(api,generation:epoch,store:store)
        }
        guard owns() else{return nil}
        let clock=ContinuousClock()
        let deadline=clock.now.advanced(by:.seconds(25))
        do {
            let inbox=try await session.refreshCanonicalInbox(client:api,epoch:epoch,store:store,reuseRecent:!force)
            guard owns() else{return nil}
            guard let inbox,deadline>clock.now else{retireSharedRooms();return nil}
            let shared=inbox.filter{ room in
                room.isGroup && room.members.contains(where:{$0.id==api.userId}) && room.members.contains(where:{$0.id==target})
            }
            sharedRoomsUntil=deadline;sharedRooms=shared
            return shared
        }catch{
            if owns(){retireSharedRooms()}
            return nil
        }
    }

    func refreshProfile(allowDuringConfirmedChange: Bool = false) async {
        guard let session, configuredEpoch == session.sessionGeneration, !blockBusy || allowDuringConfirmedChange else { return }
        let api = session.api, epoch = session.sessionGeneration, target = userId, ticket = profileRevision
        let store = session.store, read = UUID()
        profileRequest = read
        guard session.ownsSignedRoomRead(api, generation: epoch, store: store) else { return }
        if blocked {
            let state = try? await api.blockState(target: target)
            guard !Task.isCancelled, isConfigured(epoch: epoch, target: target),
                  session.ownsSignedRoomRead(api, generation: epoch, store: store),
                  profileRevision == ticket, profileRequest == read, !blockBusy, state == false else { return }
            blocked = false
        }
        func isCurrent() -> Bool {
            !Task.isCancelled && configuredEpoch == epoch && session.ownsSignedRoomRead(api, generation: epoch, store: store) &&
            userId == target && profileRevision == ticket && profileRequest == read && !blocked
        }
        let clock=ContinuousClock(),deadline=ContinuousClock().now.advanced(by:.seconds(30))
        do {
            let fresh=try await api.confirmedProfile(target)
            guard isCurrent(),session.isForeground else{return}
            guard deadline>clock.now else{
                retireProfile();errorText="Profile access couldn’t be confirmed.";return
            }
            if let current = serverProfileRevision, let revision = fresh.revision, revision < current { return }
            if let revision = fresh.revision { serverProfileRevision = revision }
            profileUntil=deadline;user=fresh.user;errorText=nil
        }catch{
            guard isCurrent(),session.isForeground else{return}
            retireProfile()
            errorText="Profile access could not be confirmed."
        }
    }

    /// Return the confirmed DM to the owning view; it knows which tab must open.
    func message() async -> WireConversationSummary? {
        guard let session, !messaging, let viewer = session.viewer,let store=session.store,
              user?.id==userId,blockKnown,!blocked,!blockBusy else { return nil }
        let api=session.api,epoch=session.sessionGeneration,target=userId,revision=profileRevision
        func owns()->Bool{
            !Task.isCancelled && session.isForeground && isConfigured(epoch:epoch,target:target) && profileRevision==revision &&
                user?.id==target && profileIsCurrent && blockKnown && !blocked && !blockBusy &&
                session.ownsSignedRoomRead(api,generation:epoch,store:store)
        }
        guard owns() else{return nil}
        messaging=true
        defer{messaging=false}
        do {
            let conv = try await PulseConversationNavigation.create(viewerId: viewer.id,
                memberIds: [target], isGroup: false) {
                guard owns() else{throw CancellationError()}
                return try await api.createConversation(memberIds:[target],isGroup:false)
            }
            guard owns() else{return nil}
            PulseHaptics.success()
            session.noteInboxChanged()
            return conv
        } catch {
            guard owns() else{return nil}
            session.toasts.show(ChatsViewModel.describe(error))
            return nil
        }
    }

    /// Block/unblock with the honest toasts - the pair state refetches
    /// afterwards (server truth, no optimistic lies).
    func toggleBlock() async {
        guard let session,session.isForeground,isConfigured(epoch:session.sessionGeneration,target:userId),!blockBusy else{return}
        let api = session.api, epoch = session.sessionGeneration, target = userId, wasBlocked = blocked
        let store = session.store
        let gateway = PulseWalletOperations.gatewayKey(api.baseURL)
        guard session.ownsSignedRoomRead(api, generation: epoch, store: store) else { return }
        blockBusy = true
        blockRevision &+= 1
        let ticket = blockRevision
        let journal = PulseSection8Journal.shared
        var attempted: PulseSection8Journal.Intent?
        func current() -> Bool {
            !Task.isCancelled && session.isForeground && session.ownsSignedRoomRead(api, generation: epoch, store: store) &&
                isConfigured(epoch:epoch,target:target) && blockRevision==ticket
        }
        defer { if configuredEpoch == epoch, userId == target, blockRevision == ticket { blockBusy = false } }
        do {
            if !blockKnown || (wasBlocked && reviewedBlockedAt == nil) {
                let state = try await api.blockSnapshot(target: target)
                guard current() else { return }
                blocked = state.blocked
                reviewedBlockedAt = state.blockedAt
                blockKnown = true
                if blocked && reviewedBlockedAt == nil {
                    session.toasts.show("Review this account in Blocked Accounts before unblocking.")
                }
                return
            }
            guard current() else{return}
            if wasBlocked {
                guard let reviewedBlockedAt else { return }
                try await api.unblockReviewed(userId: target, blockedAt: reviewedBlockedAt)
            } else {
                guard let intent = journal.enqueueOrReusePairBlock(owner: api.userId, gateway: gateway, target: target) else {
                    throw PulseAPIClient.Failure(kind: .validation, message: "Couldn’t save your block request.")
                }
                attempted = intent
                let formatter = ISO8601DateFormatter()
                formatter.formatOptions = [.withInternetDateTime, .withFractionalSeconds]
                let stamp = formatter.string(from: Date(timeIntervalSince1970: Double(intent.intentAtMs) / 1000))
                try await api.block(userId: target, clientId: intent.clientId, intentAt: stamp)
            }
            guard current() else { return }
            session.retireProfileAudience()
            if let attempted { journal.confirm(owner: api.userId, clientId: attempted.clientId) }
            if wasBlocked { journal.retirePairBlockAfterReviewedUnblock(owner: api.userId, gateway: gateway, target: target) }
            blocked = !wasBlocked
            reviewedBlockedAt = nil
            profileRevision = UUID()
            if blocked {
                retireProfile()
            } else {
                await refreshProfile(allowDuringConfirmedChange: true)
            }
            guard current() else { return }
            PulseHaptics.success()
            session.toasts.show("\(wasBlocked ? "Unblocked" : "Blocked") \(user?.name ?? "account")")
            if let fresh = try? await api.blockSnapshot(target: target), current() {
                blocked = fresh.blocked
                reviewedBlockedAt = fresh.blockedAt
            }
        } catch {
            guard current() else { return }
            if let failure = error as? PulseAPIClient.Failure, failure.code == "stale_block_intent", let attempted {
                journal.confirm(owner: api.userId, clientId: attempted.clientId)
            }
            session.toasts.show(ChatsViewModel.describe(error))
            if let fresh = try? await api.blockSnapshot(target: target), current() {
                blocked = fresh.blocked
                blockKnown = true
                reviewedBlockedAt = fresh.blockedAt
            }
        }
    }
}

private enum ProfileActivityStamp: String {
    case anuxeve
    case profileAudio = "profile-audio"
    case game = "declared-game"
    case music = "declared-music"

    var sharedLabel: String {
        switch self {
        case .anuxeve: "Using Anuxeve"
        case .profileAudio: "Listening to profile audio"
        case .game: "Playing a game · shared by this person"
        case .music: "Listening to music · shared by this person"
        }
    }

    var routes: [[CGPoint]] {
        switch self {
        case .anuxeve: [[CGPoint(x: 3, y: 12), CGPoint(x: 8, y: 5), CGPoint(x: 12, y: 8), CGPoint(x: 16, y: 5), CGPoint(x: 21, y: 12), CGPoint(x: 16, y: 19), CGPoint(x: 12, y: 16), CGPoint(x: 8, y: 19), CGPoint(x: 3, y: 12)], [CGPoint(x: 8, y: 12), CGPoint(x: 12, y: 8), CGPoint(x: 16, y: 12), CGPoint(x: 12, y: 16), CGPoint(x: 8, y: 12)]]
        case .profileAudio: [[CGPoint(x: 5, y: 15), CGPoint(x: 5, y: 9), CGPoint(x: 6.4, y: 6), CGPoint(x: 9, y: 4.4), CGPoint(x: 12, y: 4), CGPoint(x: 15, y: 4.4), CGPoint(x: 17.6, y: 6), CGPoint(x: 19, y: 9), CGPoint(x: 19, y: 15)], [CGPoint(x: 5, y: 16), CGPoint(x: 8, y: 16), CGPoint(x: 8, y: 11), CGPoint(x: 5, y: 11)], [CGPoint(x: 19, y: 16), CGPoint(x: 16, y: 16), CGPoint(x: 16, y: 11), CGPoint(x: 19, y: 11)]]
        case .game: [[CGPoint(x: 4, y: 10), CGPoint(x: 8, y: 7), CGPoint(x: 16, y: 7), CGPoint(x: 20, y: 10), CGPoint(x: 21, y: 16), CGPoint(x: 18.5, y: 18), CGPoint(x: 15, y: 15), CGPoint(x: 9, y: 15), CGPoint(x: 5.5, y: 18), CGPoint(x: 3, y: 16), CGPoint(x: 4, y: 10)], [CGPoint(x: 7, y: 11), CGPoint(x: 11, y: 11)], [CGPoint(x: 9, y: 9), CGPoint(x: 9, y: 13)], [CGPoint(x: 15, y: 11), CGPoint(x: 15.3, y: 11)], [CGPoint(x: 18, y: 11), CGPoint(x: 18.3, y: 11)]]
        case .music: [[CGPoint(x: 5, y: 13), CGPoint(x: 5, y: 15)], [CGPoint(x: 8.5, y: 9), CGPoint(x: 8.5, y: 17)], [CGPoint(x: 12, y: 5), CGPoint(x: 12, y: 19)], [CGPoint(x: 15.5, y: 9), CGPoint(x: 15.5, y: 17)], [CGPoint(x: 19, y: 13), CGPoint(x: 19, y: 15)]]
        }
    }
}

private struct ProfileActivityBadge: View {
    let stamp: ProfileActivityStamp
    let label: String
    var timer: String?
    var temporary = false
    @Environment(\.scenePhase) private var phase
    @Environment(\.pulseAnimationIntensity) private var intensity
    @Environment(\.accessibilityReduceMotion) private var systemReduced
    @State private var shown: ProfileActivityStamp?
    @State private var edge = 0.0

    private var motion: Bool {
        phase == .active && intensity != .still && !systemReduced && !PulseMotion.reduceMotion
    }

    private struct Cue: Equatable {
        let stamp: ProfileActivityStamp
        let motion: Bool
        let gentle: Bool
    }

    var body: some View {
        let cue = Cue(stamp: stamp, motion: motion, gentle: intensity == .gentle)
        HStack(spacing: 6) {
            Canvas { context, size in
                let r = min(size.width, size.height) / 24
                func point(_ x: CGFloat, _ y: CGFloat) -> CGPoint {
                    CGPoint(x: size.width / 2 + (x - 12) * r, y: size.height / 2 + (y - 12) * r)
                }
                var border = Path()
                border.move(to: point(12, 1))
                for p in [point(22, 6), point(22, 18), point(12, 23), point(2, 18), point(2, 6)] { border.addLine(to: p) }
                border.closeSubpath()
                let ink = PulseTheme.textSecondary
                context.fill(border, with: .color(PulseTheme.emberGlowTop.opacity(0.13)))
                context.stroke(border, with: .color(ink.opacity(0.44)), lineWidth: 0.7)
                if motion {
                    var light = Path()
                    light.move(to: point(12, 1)); light.addLine(to: point(22, 6))
                    context.stroke(light, with: .color(PulseTheme.emberGlowTop.opacity(edge)), lineWidth: 1.5)
                }
                for route in stamp.routes {
                    guard let first = route.first else { continue }
                    var line = Path()
                    line.move(to: point(first.x, first.y))
                    for p in route.dropFirst() { line.addLine(to: point(p.x, p.y)) }
                    context.stroke(line, with: .color(ink), style: StrokeStyle(lineWidth: 1, lineCap: .round, lineJoin: .round))
                }
            }.frame(width: 22, height: 22).accessibilityHidden(true)
            VStack(alignment: .leading, spacing: 2) {
                Text(label).font(.footnote)
                if temporary {
                    if let timer { Text("Expires in \(timer)").font(.caption2).monospacedDigit() }
                    else { Text("Temporary").font(.caption2) }
                }
            }.foregroundStyle(PulseTheme.textSecondary)
        }
        .padding(.horizontal, 8).padding(.vertical, 4)
        .background(PulseTheme.textSecondary.opacity(0.09), in: RoundedRectangle(cornerRadius: 10))
        .accessibilityElement(children: .combine)
        .task(id: cue) {
            guard !Task.isCancelled else { return }
            let changed = shown != nil && shown != cue.stamp
            shown = cue.stamp
            edge = 0
            guard changed, cue.motion else { return }
            let rise = cue.gentle ? 100 : 150
            let fall = cue.gentle ? 230 : 390
            withAnimation(.easeOut(duration: Double(rise) / 1000)) { edge = 0.82 }
            do { try await Task.sleep(for: .milliseconds(rise)) } catch { return }
            if !Task.isCancelled { withAnimation(.easeOut(duration: Double(fall) / 1000)) { edge = 0 } }
        }
    }
}

struct NativeActivityPresencePanel: View {
    @ObservedObject var session: PulseSession
    let subject: String
    @Environment(\.scenePhase) private var phase
    @State private var status: NativeActivityPresence?
    @State private var badgeDeadline: ContinuousClock.Instant?
    @State private var manualDeadline: ContinuousClock.Instant?
    @State private var manualSeconds: Int?
    @State private var manualReview: ManualReview?
    @State private var pending: Intent?
    @State private var pendingManual: ManualIntent?
    @State private var request: Task<Void, Never>?
    @State private var reviewRevision: Int?
    @State private var failed = false
    @State private var unavailable = false
    @State private var reload = 0
    private struct ManualIntent {
        let kind: String, revision: Int, id: String
    }
    private struct ManualReview {
        let kind:String, revision:Int
    }
    private struct Intent {
        let sharing: Bool
        let revision: Int
        let id: String
    }

    private var presentingReview: Binding<Bool> {
        Binding(get: { reviewRevision != nil }, set: { if !$0 { reviewRevision = nil } })
    }

    private var presentingManualReview: Binding<Bool>{
        Binding(get:{manualReview != nil},set:{if !$0{manualReview=nil}})
    }
    private func manualLabel(_ kind:String)->String{
        kind=="declared-game" ? "Playing a game" : "Listening to music"
    }
    var body: some View {
        Group {
            if session.viewer?.id == subject {
                VStack(alignment: .leading, spacing: 5) {
                    Text("Activity status").font(.subheadline.weight(.semibold))
                    if let status {
                        if status.sharing == true {
                            Text(status.eligible == true
                                ? "Your connections can see when you’re using Anuxeve or listening to profile audio."
                                : "Activity isn’t shared while your presence is hidden. Check this setting again if you make your presence visible.")
                                .font(.footnote)
                            Button("Turn off sharing") { change(false) }.disabled(request != nil || phase != .active)
                            if status.eligible==true,status.manualActivityVersion==1,let revision=status.revision{
                                if let current = status.manualActivity, let stamp = ProfileActivityStamp(rawValue: current),
                                   status.manualDisplayForSeconds == nil ||
                                   ((manualSeconds ?? 0) > 0 && (manualDeadline.map { $0 > ContinuousClock().now } ?? false)) {
                                    let remaining = status.manualDisplayForSeconds == nil ? nil : manualSeconds
                                    let time = remaining.map { "\($0 / 60):" + String(format: "%02d", $0 % 60) }
                                    ProfileActivityBadge(stamp: stamp, label: manualLabel(current), timer: time, temporary: true)
                                    Button("Clear temporary activity") { changeManual("none",reviewed:revision) }
                                        .disabled(request != nil || phase != .active)
                                }
                                Text("Choose a temporary activity. Anuxeve won’t look at other apps.")
                                    .font(.footnote).foregroundStyle(.secondary)
                                ForEach(["declared-game","declared-music"],id:\.self){kind in
                                    Button(manualLabel(kind)){manualReview=ManualReview(kind:kind,revision:revision)}
                                        .disabled(request != nil || phase != .active)
                                }
                            }
                        } else if status.eligible == true {
                            Text("Off. Your connections don’t see your current activity.").font(.footnote)
                            Button("Share activity") { reviewRevision = status.revision }.disabled(request != nil || phase != .active)
                        } else {
                            Text("Unavailable while your presence is hidden.").font(.footnote)
                        }
                    } else if unavailable && !failed {
                        Text("Activity status couldn’t be loaded.").font(.footnote).foregroundStyle(PulseTheme.textSecondary)
                        Button("Retry") { reload += 1 }.disabled(request != nil)
                    } else if !failed {
                        Text("Loading activity status…").font(.footnote).foregroundStyle(PulseTheme.textSecondary)
                    }
                    if failed {
                        Text("Change not confirmed.").font(.footnote).foregroundStyle(PulseTheme.textSecondary)
                        Button("Refresh activity status") { reload += 1 }
                    }
                    if request != nil { ProgressView() }
                }
                .frame(maxWidth: .infinity, alignment: .leading)
            } else if phase == .active, session.isForeground, let owner = session.viewer?.id,
                      status?.ownerId == owner, status?.subjectId == subject,
                      let deadline = badgeDeadline, deadline > ContinuousClock().now, let kind = status?.activity,
                      let stamp = ProfileActivityStamp(rawValue: kind) {
                ProfileActivityBadge(stamp: stamp, label: stamp.sharedLabel)
            }
        }
        .task(id: "\(session.sessionGeneration)|\(subject)|\(phase)|\(reload)|\(request != nil)") {
            guard phase == .active, request == nil, let owner = session.viewer?.id else {
                if session.viewer?.id != subject { status = nil; badgeDeadline = nil }
                return
            }
            let epoch = session.sessionGeneration, api = session.api, clock = ContinuousClock()
            while !Task.isCancelled {
                let started = clock.now
                let result = try? await api.nativeActivity(subject: subject)
                guard !Task.isCancelled, phase == .active, owns(epoch, owner), request == nil else { return }
                if owner == subject {
                    manualDeadline = result?.manualDisplayForSeconds.map { started.advanced(by: .seconds($0)) }
                    status = result
                } else if let result, result.activity != nil, let seconds = result.displayForSeconds {
                    let deadline = started.advanced(by: .seconds(seconds))
                    badgeDeadline = deadline > clock.now ? deadline : nil
                    status = badgeDeadline != nil ? result : nil
                } else {
                    status = nil; badgeDeadline = nil
                }
                unavailable = owner == subject && result == nil
                if result == nil { reviewRevision = nil; manualReview = nil }
                if owner == subject, let result {
                    if let attempt = pending, let revision = result.revision, revision > attempt.revision {
                        failed = result.operationId != attempt.id || revision != attempt.revision + 1 ||
                            result.sharing != attempt.sharing
                        pending = nil
                    }
                    if let attempt = pendingManual, let revision = result.revision, revision > attempt.revision {
                        let expected = attempt.kind == "none" ? nil : attempt.kind
                        failed = result.operationId != attempt.id || revision != attempt.revision + 1 ||
                            result.manualActivity != expected || result.sharing != true || result.eligible != true
                        pendingManual = nil
                    }
                    if result.eligible != true || result.sharing != false || reviewRevision != result.revision {
                        reviewRevision = nil
                    }
                    if result.eligible != true || result.sharing != true || manualReview?.revision != result.revision {
                        manualReview = nil
                    }
                }
                do { try await Task.sleep(nanoseconds: owner == subject ? 15_000_000_000 : 10_000_000_000) }
                catch { return }
            }
        }
        .task(id: badgeDeadline) {
            guard let deadline = badgeDeadline else { return }
            do { try await ContinuousClock().sleep(until: deadline, tolerance: .zero) }
            catch { return }
            guard !Task.isCancelled, badgeDeadline == deadline else { return }
            status = nil; badgeDeadline = nil
        }
        .task(id: manualDeadline) {
            guard let end = manualDeadline, phase == .active else { manualSeconds = nil; return }
            let clock = ContinuousClock()
            while !Task.isCancelled && manualDeadline == end && phase == .active {
                let remaining = clock.now.duration(to: end)
                let components = remaining.components
                let seconds = remaining > .zero ? Int(components.seconds) + (components.attoseconds > 0 ? 1 : 0) : 0
                manualSeconds = seconds
                if seconds == 0 { return }
                do { try await clock.sleep(until: end.advanced(by: .seconds(1 - seconds)), tolerance: .zero) }
                catch { return }
            }
        }
        .confirmationDialog("Share your Anuxeve activity?", isPresented: presentingReview, titleVisibility: .visible, presenting: reviewRevision) { revision in
            Button("Share activity") { change(true, reviewedRevision: revision) }
            Button("Cancel", role: .cancel) { }
        } message: { _ in
            Text("Accepted connections can see when you’re using Anuxeve or listening to profile audio. Anuxeve never reads other apps, music titles, or private messages for this.")
        }
        .confirmationDialog("Share temporary activity?",isPresented:presentingManualReview,titleVisibility:.visible,presenting:manualReview){review in
            Button("Share for 10 minutes"){changeManual(review.kind,reviewed:review.revision)}
            Button("Cancel",role:.cancel){}
        }message:{review in
            Text("Accepted connections can see “"+manualLabel(review.kind)+"” for up to 10 minutes. You can clear it sooner.")
        }
        .onDisappear {
            request?.cancel(); reviewRevision = nil; manualReview = nil
            status = nil; badgeDeadline = nil; manualDeadline = nil; manualSeconds = nil
        }
        .onChange(of: phase) { _, newPhase in
            if newPhase != .active {
                reviewRevision = nil; manualReview = nil
                status = nil; badgeDeadline = nil; manualDeadline = nil; manualSeconds = nil
            }
        }
        .onChange(of: session.sessionGeneration) { _, _ in
            request?.cancel(); request = nil; pending = nil; pendingManual = nil; status = nil; failed = false
            unavailable = false; reviewRevision = nil; badgeDeadline = nil; manualDeadline = nil; manualSeconds = nil; manualReview = nil
        }
    }

    private func owns(_ epoch: UUID, _ owner: String) -> Bool {
        session.sessionGeneration == epoch && session.viewer?.id == owner
    }

    private func changeManual(_ kind:String,reviewed:Int){
        guard request==nil,phase == .active,session.viewer?.id==subject,
              let status,status.sharing==true,status.eligible==true,status.manualActivityVersion==1,
              status.revision==reviewed else{return}
        let epoch=session.sessionGeneration,api=session.api
        let attempt: ManualIntent
        if let pendingManual, pendingManual.kind == kind, pendingManual.revision == reviewed {
            attempt = pendingManual
        } else {
            attempt = ManualIntent(kind: kind, revision: reviewed, id: UUID().uuidString.lowercased())
        }
        failed=false;manualReview=nil
        request=Task{
            defer{if owns(epoch,subject){request=nil}}
            do{
                guard !Task.isCancelled,owns(epoch,subject),phase == .active,session.api.baseURL==api.baseURL else{return}
                pending = nil
                pendingManual = attempt
                let started = ContinuousClock().now
                let result=try await api.setNativeManualActivity(kind,revision:reviewed,operation:attempt.id)
                guard !Task.isCancelled,phase == .active,owns(epoch,subject),session.api.baseURL==api.baseURL else{return}
                manualDeadline = result.manualDisplayForSeconds.map { started.advanced(by: .seconds($0)) }
                self.status=result;pendingManual=nil;unavailable=false
            }catch{
                guard !Task.isCancelled,phase == .active,owns(epoch,subject),session.api.baseURL==api.baseURL else{return}
                self.status=nil;manualDeadline=nil;failed=true;reload+=1
            }
        }
    }

    private func change(_ sharing: Bool, reviewedRevision: Int? = nil) {
        guard request == nil, phase == .active, session.viewer?.id == subject,
              let status, let revision = status.revision else { return }
        if sharing {
            guard status.eligible == true, status.sharing == false, reviewedRevision == revision else { return }
        } else {
            guard status.sharing == true else { return }
        }
        let epoch = session.sessionGeneration, api = session.api
        let attempt: Intent
        if let pending, pending.sharing == sharing, pending.revision == revision { attempt = pending }
        else { attempt = Intent(sharing: sharing, revision: revision, id: UUID().uuidString.lowercased()) }
        pendingManual = nil
        pending = attempt
        failed = false
        request = Task {
            defer { if owns(epoch, subject) { request = nil } }
            do {
                let result = try await api.setNativeActivitySharing(sharing, revision: revision, operation: attempt.id)
                guard !Task.isCancelled, phase == .active, owns(epoch, subject), session.api.baseURL == api.baseURL else { return }
                self.status = result; manualDeadline = nil; pending = nil; unavailable = false
            } catch {
                guard !Task.isCancelled, phase == .active, owns(epoch, subject), session.api.baseURL == api.baseURL else { return }
                self.status = nil; failed = true; reload += 1
            }
        }
    }
}


@MainActor
struct ProtectedProfileCover: View {
    @ObservedObject var session: PulseSession
    let subject: String
    let path: String
    var group = false
    var transparentPlaceholder = false
    @Environment(\.scenePhase) private var phase
    @State private var rendered: (key: Key, image: UIImage)?
    @State private var groupDisplayUntil: TimeInterval = 0

    private struct Key: Equatable {
        let scope: PulseProfileSignedScope?
        let path: String
        let group: Bool
        let connected: Bool
        let foreground: Bool
        let authRejection: Int?
    }
    private var key: Key {
        let api = session.api
        let sameGateway = PulseWalletOperations.gatewayKey(api.baseURL) == PulseWalletOperations.gatewayKey(PulseEndpoints.gatewayURL)
        return Key(scope: sameGateway && !session.hasRejectedCurrentSignIn
                   ? PulseProfileSignedScope(session.sessionGeneration, api, viewer: session.viewer?.id, subject: subject) : nil,
                   path: path, group: group, connected: group && session.connected,
                   foreground: phase == .active && session.isForeground, authRejection: group ? session.authRejectedTick : nil)
    }

    var body: some View {
        let attempt = key
        Group {
            if attempt.foreground, attempt.scope != nil, let rendered, rendered.key == attempt,
               !group || ProcessInfo.processInfo.systemUptime < groupDisplayUntil {
                Image(uiImage: rendered.image).resizable().scaledToFill()
            } else if !transparentPlaceholder {
                Rectangle().fill(PulseTheme.glassFill)
            }
        }
        .task(id: attempt) {
            guard attempt == key, attempt.foreground, attempt.scope != nil else { return }
            let api = session.api
            let epoch = session.sessionGeneration
            guard session.ownsForegroundSignIn(api, epoch: epoch) else { return }
            var reviewedAt = ProcessInfo.processInfo.systemUptime
            let response: Data?
            if group {
                response = try? await api.downloadGroupPhoto(room: subject, path: path)
            }
            else { response = try? await api.downloadProfileCover(subject: subject, path: path) }
            guard let bytes = response, !Task.isCancelled, attempt == key else { return }
            let decode = Task.detached(priority: .userInitiated) { Self.decode(bytes) }
            let img = await withTaskCancellationHandler { await decode.value } onCancel: { decode.cancel() }
            guard !Task.isCancelled, attempt == key, session.ownsForegroundSignIn(api, epoch: epoch),
                  let img else { return }
            if group {
                guard ProcessInfo.processInfo.systemUptime < reviewedAt + 30 else { return }
                groupDisplayUntil = reviewedAt + 30
            }
            rendered = (attempt, UIImage(cgImage: img))
            guard group else { return }

            let jitter = Double(UInt(bitPattern: subject.hashValue) % 3000) / 1000
            while !Task.isCancelled, attempt == key, session.ownsForegroundSignIn(api, epoch: epoch) {
                let delay = max(0, reviewedAt + 20 + jitter - ProcessInfo.processInfo.systemUptime)
                do { try await Task.sleep(nanoseconds: UInt64(delay * 1_000_000_000)) } catch { return }
                guard !Task.isCancelled, attempt == key, session.ownsForegroundSignIn(api, epoch: epoch),
                      rendered?.key == attempt else { break }
                reviewedAt = ProcessInfo.processInfo.systemUptime
                do { try await api.confirmGroupPhoto(room: subject, path: path) }
                catch { break }
                guard !Task.isCancelled, attempt == key, session.ownsForegroundSignIn(api, epoch: epoch),
                      rendered?.key == attempt, ProcessInfo.processInfo.systemUptime < groupDisplayUntil else { break }
                groupDisplayUntil = reviewedAt + 30
            }
            if !Task.isCancelled, rendered?.key == attempt { rendered = nil }
        }
        .task(id: groupDisplayUntil) {
            let deadline = groupDisplayUntil
            guard group, deadline > 0 else { return }
            let remaining = max(0, deadline - ProcessInfo.processInfo.systemUptime)
            do { try await Task.sleep(nanoseconds: UInt64(remaining * 1_000_000_000)) } catch { return }
            if !Task.isCancelled, groupDisplayUntil == deadline { rendered = nil }
        }
        .onChange(of: attempt) { _, newKey in
            if rendered?.key != newKey { rendered = nil; groupDisplayUntil = 0 }
        }
        .onDisappear { rendered = nil; groupDisplayUntil = 0 }
    }

    private nonisolated static func decode(_ data: Data) -> CGImage? {
        guard !Task.isCancelled,
              let source = CGImageSourceCreateWithData(data as CFData, [kCGImageSourceShouldCache: false] as CFDictionary),
              let sizes = CGImageSourceCopyPropertiesAtIndex(source, 0, nil) as? [CFString: Any],
              let width = sizes[kCGImagePropertyPixelWidth] as? NSNumber,
              let height = sizes[kCGImagePropertyPixelHeight] as? NSNumber,
              (1...16_384).contains(width.intValue), (1...16_384).contains(height.intValue),
              width.intValue * height.intValue <= 80_000_000 else { return nil }
        return CGImageSourceCreateThumbnailAtIndex(source, 0, [
            kCGImageSourceCreateThumbnailFromImageAlways: true,
            kCGImageSourceCreateThumbnailWithTransform: true,
            kCGImageSourceThumbnailMaxPixelSize: 2048
        ] as CFDictionary)
    }
}
