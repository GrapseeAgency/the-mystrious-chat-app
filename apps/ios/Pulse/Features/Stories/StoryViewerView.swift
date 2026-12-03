import SwiftUI
import UIKit
import AVFoundation
import Combine

/// Full-screen story viewer (Wave 4) - a thin renderer over the pure
/// [StoryViewerMachine]: 5000ms stories, per-group progress bars,
/// left-32%-prev tap zones, ≥240ms hold-to-pause with a "Paused" pill,
/// drag-down dismiss (>110px or >550px/s), optimistic view marking with a
/// single retry (D6), owner viewers sheet polling every 5s (D7) and a delete
/// confirm strip. Vanish auto-advance (D3) is the machine's job.
struct StoryViewerView: View {
    @ObservedObject var session: PulseSession
    /// Shared, activity-scoped owner of the feed (publish/delete/seen land everywhere at once).
    @ObservedObject var stories: StoriesSessionModel
    let startUserId: String?
    let onClose: () -> Void

    @StateObject private var machine: StoryViewerMachine
    @StateObject private var operations = PulseRoomOperations()
    @State private var ownerEpoch: UUID
    @State private var deleteError: String?
    @Environment(\.scenePhase) private var scenePhase
    @State private var viewersStoryId: String?
    @State private var deleteStoryId: String?
    @State private var holdTask: Task<Void, Never>?
    @State private var videoProgress: Double = 0
    @State private var videoReadyID: String?

    init(session: PulseSession, stories: StoriesSessionModel, startUserId: String?, onClose: @escaping () -> Void) {
        self.session = session
        self.stories = stories
        self.startUserId = startUserId
        self.onClose = onClose
        _machine = StateObject(wrappedValue: StoryViewerMachine(startUserId: startUserId))
        _ownerEpoch = State(initialValue: session.sessionGeneration)
    }

    private var playbackBlocked: Bool { scenePhase != .active || viewersOpen || constellation != nil || confirmDelete || !operations.pending.isEmpty || deleteError != nil }
    private var markTaskId: String {
        "\(ownerEpoch)|\(session.sessionGeneration)|\(playbackBlocked)|\(machine.state.pendingMark?.storyId ?? "")|\(machine.state.pendingMark?.attempt ?? 0)|\(videoReadyID ?? "")"
    }
    private var playbackNow: Int64 { Int64(ProcessInfo.processInfo.systemUptime * 1000) }
    @State private var viewersOpen = false
    @State private var constellation:StarlinkTarget?
    @State private var confirmDelete = false
    /// Vertical drag offset (visual only; the machine owns dismissal truth).
    @State private var dragY: CGFloat = 0
    @State private var dragStart = Date.distantPast
    @State private var dragging = false
    @State private var holdStarted = false

    var body: some View {
        ZStack {
            Color.black.ignoresSafeArea()

            if let current = machine.state.current {
                stage(for: current)
                    .offset(y: dragY)
                    .opacity(1 - Double(min(0.5, max(0, dragY / 600))))

                VStack(spacing: 0) {
                    header(for: current)
                        .padding(.horizontal, 10)
                        .padding(.top, 8)
                    Spacer()
                }
                .offset(y: dragY)

                if machine.state.paused && !dragging {
                    Text("Paused")
                        .font(.system(size: 13, weight: .semibold))
                        .foregroundStyle(.white)
                        .padding(.horizontal, 16)
                        .padding(.vertical, 8)
                        .background(Capsule().fill(Color.black.opacity(0.55)))
                }
            } else {
                ProgressView().tint(.white.opacity(0.6))
            }
        }
        .overlay(alignment: .bottom) {
            if let deleteError {
                Button { self.deleteError = nil } label: {
                    Text(deleteError).font(.system(size: 13)).foregroundStyle(.white)
                        .padding(12).background(RoundedRectangle(cornerRadius: 12).fill(Color.black.opacity(0.7)))
                }.buttonStyle(.plain).padding(20)
            }
        }
        .gesture(viewerGesture)
        .task(id: scenePhase) {
            guard scenePhase == .active else { return }
            while !Task.isCancelled && session.sessionGeneration == ownerEpoch {
                if stories.flags.loadedOnce || !stories.groups.isEmpty {
                    machine.groupsUpdated(stories.groups, nowMs: Int64(Date().timeIntervalSince1970 * 1000))
                }
                do { try await Task.sleep(nanoseconds: 1_000_000_000) } catch { break }
            }
        }
        .task(id: playbackBlocked) {
            machine.setPlaybackBlocked(playbackBlocked, nowMs: playbackNow)
            guard !playbackBlocked else { return }
            while !Task.isCancelled {
                if machine.state.current?.story.kind != "video" {
                    machine.tick(nowMs: playbackNow)
                }
                do { try await Task.sleep(nanoseconds: 33_000_000) } catch { break }
            }
        }
        .onChange(of: machine.state.current?.id) { _, id in
            videoProgress = 0; videoReadyID = nil
            if deleteStoryId != id { confirmDelete = false; deleteStoryId = nil }
            if constellation?.id != id{constellation=nil}
        }
        .onChange(of: scenePhase) { _, phase in
            if phase != .active {
                holdTask?.cancel()
                holdStarted = false
                dragging = false
                dragStart = .distantPast
                dragY = 0
                machine.holdEnd(nowMs: playbackNow)
            }
            machine.setPlaybackBlocked(playbackBlocked, nowMs: playbackNow)
        }
        .task(id: markTaskId) {
            guard !playbackBlocked, let mark = machine.state.pendingMark else { return }
            if let active = machine.state.current, active.story.kind == "video", videoReadyID != active.id { return }
            await markViewed(mark)
        }
        .onChange(of: session.sessionGeneration) { _, _ in operations.stop(); onClose() }
        .onChange(of: machine.state.dismissed) { _, dismissed in
            if dismissed { onClose() }
        }
        .onChange(of: stories.groups) { _, groups in
            machine.groupsUpdated(groups, nowMs: Int64(Date().timeIntervalSince1970 * 1000))
        }
        .task {
            // First feed lands through the same door as refreshes.
            guard !Task.isCancelled, session.sessionGeneration == ownerEpoch else { return }
            if stories.groups.isEmpty { await stories.refresh(quiet: false) }
            guard !Task.isCancelled, session.sessionGeneration == ownerEpoch else { return }
            machine.groupsUpdated(stories.groups, nowMs: Int64(Date().timeIntervalSince1970 * 1000))
            stories.startPolling()
        }
        .onDisappear {
            operations.stop()
            holdTask?.cancel()
            machine.setPlaybackBlocked(true, nowMs: playbackNow)
            stories.stopPolling()
        }
        .sheet(isPresented: $viewersOpen, onDismiss: { stories.resetViewers() }) {
            viewersSheet
        }
        .sheet(item:$constellation){target in
            StarlinkSheet(session:session,target:target,ownerEpoch:ownerEpoch,
                available:Set(machine.state.flat.filter{$0.userId==target.author}.map(\.id)),
                onClose:{constellation=nil},onOpen:{id in constellation=nil;machine.jump(to:id)})
                .presentationDetents([.large])
        }
    }

    // stage

    @ViewBuilder
    private func stage(for current: StoryViewerMachine.FlatStory) -> some View {
        if current.story.kind == "video" {
            ZStack(alignment: .bottom) {
                if let path = current.story.videoPath {
                    StoryVideoStage(api: session.api, storyID: current.id, path: path,
                                    paused: playbackBlocked || machine.state.paused, soundtrack: current.story.music,
                                    videoSticker: current.story.videoSticker, videoFilter: current.story.videoFilter) { fraction, playing in
                        guard session.sessionGeneration == ownerEpoch, machine.state.current?.id == current.id else { return }
                        videoProgress = fraction
                        if playing { videoReadyID = current.id }
                    } onFinish: {
                        guard session.sessionGeneration == ownerEpoch, machine.state.current?.id == current.id, !playbackBlocked else { return }
                        machine.tapNext()
                    }
                    .id(current.id)
                } else {
                    Text("Video unavailable").foregroundStyle(.white)
                        .frame(maxWidth: .infinity, maxHeight: .infinity)
                }
                if !caption.isEmpty {
                    Text(caption).foregroundStyle(.white).lineLimit(3)
                        .padding(10).background(Color.black.opacity(0.55), in: RoundedRectangle(cornerRadius: 12))
                        .padding(.horizontal, 24).padding(.bottom, 42)
                }
            }
        } else if current.isImage, let path = current.story.imagePath {
            ZStack(alignment: .bottom) {
                // R44 - authenticated media fetch (revocable URLs). The
                // story's 24h lifetime is its own revocation on the server.
                PulseMediaImage(url: PulseEndpoints.mediaURL(path)) { image in
                    Image(uiImage: image).resizable().scaledToFit()
                } placeholder: {
                    ZStack {
                        Color.black
                    }
                }
                .frame(maxWidth: .infinity, maxHeight: .infinity)
                .accessibilityLabel(caption.isEmpty ? "Story photo" : caption)

                if !caption.isEmpty {
                    Text(caption)
                        .font(.system(size: 15, weight: .regular))
                        .lineSpacing(5)
                        .foregroundStyle(.white)
                        .lineLimit(3)
                        .padding(.horizontal, 14)
                        .padding(.vertical, 8)
                        .background(RoundedRectangle(cornerRadius: 14).fill(Color.black.opacity(0.55)))
                        .padding(.bottom, 42)
                        .padding(.horizontal, 24)
                }
            }
        } else {
            ZStack {
                StoryPalette.gradient(for: current.story.background)
                    .ignoresSafeArea()
                ScrollView(showsIndicators: false) {
                    Text(caption)
                        .font(.system(size: 24, weight: .bold))
                        .lineSpacing(8)
                        .multilineTextAlignment(.center)
                        .foregroundStyle(.white)
                        .padding(.horizontal, 28)
                        .padding(.vertical, 90)
                    Spacer(minLength: 0)
                }
            }
        }
    }

    private var caption: String { machine.state.current?.story.caption ?? "" }

    // header

    private func header(for current: StoryViewerMachine.FlatStory) -> some View {
        VStack(spacing: 10) {
            bars(for: current)
            if !playbackBlocked && current.story.kind != "video" { StoryMusicPreview(track: current.story.music).id(current.id) }
            HStack(spacing: 10) {
                RowAvatar(name: current.userName, colorName: current.userColor, size: 34)
                VStack(alignment: .leading, spacing: 1) {
                    Text(current.mine ? "My status" : current.userName)
                        .font(.system(size: 14, weight: .semibold))
                        .foregroundStyle(.white)
                        .lineLimit(1)
                    let stamp = storyRelativeTime(
                        storyEpochMs(current.story.createdAt),
                        now: Int64(Date().timeIntervalSince1970 * 1000),
                    )
                    if !stamp.isEmpty {
                        Text(stamp)
                            .font(.system(size: 12, weight: .regular))
                            .foregroundStyle(.white.opacity(0.72))
                    }
                }
                Spacer()
                if confirmDelete {
                    Text("Delete this status?")
                        .font(.system(size: 13, weight: .medium))
                        .foregroundStyle(.white)
                    Button {
                        guard operations.pending.isEmpty, let id = deleteStoryId else { return }
                        confirmDelete = false; deleteStoryId = nil; deleteError = nil
                        operations.run(key: "delete", operation: {
                            guard !Task.isCancelled, session.sessionGeneration == ownerEpoch else { return false }
                            let accepted = await stories.deleteStory(id: id)
                            guard !Task.isCancelled, session.sessionGeneration == ownerEpoch else { return false }
                            if !accepted { deleteError = "Deletion wasn't confirmed. Reconnect and try again. Tap to resume." }
                            return accepted
                        })
                    } label: {
                        Image(systemName: "trash.fill")
                            .font(.system(size: 15, weight: .semibold))
                            .foregroundStyle(StoryPalette.pair(for: "rose").1)
                            .frame(width: 34, height: 34)
                            .background(Circle().fill(Color.white.opacity(0.10)))
                    }
                    .accessibilityLabel("Confirm delete")
                    Button {
                        confirmDelete = false
                    } label: {
                        Text("Keep")
                            .font(.system(size: 13, weight: .semibold))
                            .foregroundStyle(.white)
                    }
                } else {
                    if current.mine {
                        Button {
                            PulseHaptics.tap()
                            confirmDelete = false
                            viewersStoryId = current.id
                            stories.resetViewers()
                            viewersOpen = true
                        } label: {
                            ZStack(alignment: .topTrailing) {
                                Image(systemName: "eye")
                                    .font(.system(size: 15, weight: .semibold))
                                    .foregroundStyle(.white)
                                    .frame(width: 34, height: 34)
                                    .background(Circle().fill(Color.white.opacity(0.10)))
                                let count = current.story.viewCount ?? 0
                                if count > 0 {
                                    Text("\(count)")
                                        .font(.system(size: 10, weight: .bold))
                                        .foregroundStyle(.white)
                                        .padding(.horizontal, 4)
                                        .background(Capsule().fill(PulseTheme.emberChrome))
                                        .offset(x: 8, y: -4)
                                }
                            }
                        }
                        .accessibilityLabel("Viewers, \(current.story.viewCount ?? 0)")
                        Button {
                            PulseHaptics.tap()
                            deleteStoryId = current.id
                            confirmDelete = true
                        } label: {
                            Image(systemName: "trash")
                                .font(.system(size: 15, weight: .semibold))
                                .foregroundStyle(.white)
                                .frame(width: 34, height: 34)
                                .background(Circle().fill(Color.white.opacity(0.10)))
                        }
                        .accessibilityLabel("Delete status")
                    }
                    Button {
                        constellation=StarlinkTarget(id:current.id,author:current.userId)
                    } label: {
                        Image(systemName:"sparkles").font(.system(size:16,weight:.semibold))
                            .foregroundStyle(Color(red:0.95,green:0.86,blue:0.63))
                            .frame(width:38,height:44)
                    }.accessibilityLabel("Starlink constellation")
                    Button {
                        onClose()
                    } label: {
                        Image(systemName: "xmark")
                            .font(.system(size: 15, weight: .semibold))
                            .foregroundStyle(.white)
                            .frame(width: 34, height: 34)
                            .background(Circle().fill(Color.white.opacity(0.10)))
                    }
                    .accessibilityLabel("Close stories")
                }
            }
        }
    }

    /// Progress bars - CURRENT GROUP only (done / animated / future).
    private func bars(for current: StoryViewerMachine.FlatStory) -> some View {
        let groupStories = machine.state.flat.filter { $0.groupIndex == current.groupIndex }
        return HStack(spacing: 4) {
            ForEach(groupStories) { item in
                let fraction: CGFloat = item.storyIndexInGroup < current.storyIndexInGroup
                    ? 1
                    : (item.id == current.id ? CGFloat(current.story.kind == "video" ? videoProgress : machine.state.progress) : 0)
                GeometryReader { geo in
                    ZStack(alignment: .leading) {
                        Capsule().fill(Color.white.opacity(0.32))
                        Capsule().fill(Color.white)
                            .frame(width: max(0, min(geo.size.width, geo.size.width * fraction)))
                    }
                }
                .frame(height: 3)
            }
        }
    }

    // gestures

    /// Tap zones (left 32% = prev, else next) + hold ≥240ms pause + vertical
    /// drag-down dismiss. A drag release is never a tap; a hold pause RESUMES
    /// from elapsed (the machine preserves it).
    private var viewerGesture: some Gesture {
        DragGesture(minimumDistance: 0, coordinateSpace: .local)
            .onChanged { value in
                // First frame of the press = hold-detection clock start.
                guard !playbackBlocked else { return }
                if dragStart == .distantPast {
                    dragStart = Date()
                    holdTask?.cancel()
                    holdTask = Task { @MainActor in
                        do { try await Task.sleep(nanoseconds: 240_000_000) } catch { return }
                        guard !Task.isCancelled, !playbackBlocked else { return }
                        holdStarted = true
                        machine.holdStart(nowMs: playbackNow)
                    }
                }
                let heldMs = Int64(Date().timeIntervalSince(dragStart) * 1000)
                let t = value.translation

                if !dragging {
                    // Mostly-vertical pull beyond a small dead-zone = drag.
                    if t.height > 12, abs(t.height) > abs(t.width) * 1.4 {
                        dragging = true
                        if !holdStarted {
                            holdStarted = true
                            machine.holdStart(nowMs: playbackNow)
                        }
                    } else if heldMs >= StoryViewerMachine.holdThresholdMs {
                        // press-and-hold ≥240ms = pause (web hold timer).
                        if !holdStarted {
                            holdStarted = true
                            machine.holdStart(nowMs: playbackNow)
                        }
                    }
                }
                if dragging {
                    dragY = max(0, t.height)
                }
            }
            .onEnded { value in
                holdTask?.cancel()
                guard dragStart != .distantPast, !playbackBlocked else {
                    machine.holdEnd(nowMs: playbackNow)
                    dragStart = .distantPast
                    return
                }
                let heldMs = Int64(Date().timeIntervalSince(dragStart) * 1000)
                defer {
                    dragging = false
                    holdStarted = false
                    dragStart = .distantPast
                    dragY = 0
                }
                if dragging {
                    machine.holdEnd(nowMs: playbackNow)
                    let seconds = max(0.001, Double(heldMs) / 1000.0)
                    let velocity = CGFloat(Double(value.translation.height) / seconds)
                    if dragY > StoryViewerMachine.dismissDistancePx || velocity > StoryViewerMachine.dismissVelocityPxPerS {
                        machine.dragDismiss()
                    }
                    return // a drag release is never a zone tap
                }
                machine.holdEnd(nowMs: playbackNow)
                if heldMs >= StoryViewerMachine.holdThresholdMs {
                    return // pure pause - release resumes, never a zone tap
                }
                if value.startLocation.x < UIScreen.main.bounds.width * 0.32 {
                    machine.tapPrev()
                } else {
                    machine.tapNext()
                }
            }
    }

    // view marking (D6)

    private func markViewed(_ mark: StoryViewerMachine.PendingMark) async {
        guard !Task.isCancelled, session.sessionGeneration == ownerEpoch, !playbackBlocked else { return }
        let api = session.api
        // Section 9 item 9: the mark is journaled BEFORE the wire and the row
        // leaves ONLY on a confirmed ack (or a permanent refusal), so the
        // retry lifetime outlives this viewer's dismissal AND process death.
        let journal = PulseSection8Journal.shared
        let intent = journal.enqueue(owner: api.userId, kind: "story-view", targetId: mark.storyId)
        do {
            let receipt = try await api.markStoryViewed(id: mark.storyId)
            // The API call guarantees a non-negative viewCount before returning.
            let count = receipt.viewCount ?? 0
            guard !Task.isCancelled, session.sessionGeneration == ownerEpoch else { return }
            journal.confirm(owner: api.userId, clientId: intent.clientId)
            stories.markViewedLocally(storyId: mark.storyId, viewCount: count)
            machine.viewMarkOk(storyId: mark.storyId, viewCount: count)
        } catch let failure as PulseAPIClient.Failure
              where failure.kind == .notFound || failure.kind == .forbidden || failure.kind == .validation {
            guard !Task.isCancelled, session.sessionGeneration == ownerEpoch else { return }
            // The story expired/vanished: retire the tombstone honestly.
            journal.confirm(owner: api.userId, clientId: intent.clientId)
            machine.viewMarkFailed(storyId: mark.storyId)
        } catch {
            guard !Task.isCancelled, session.sessionGeneration == ownerEpoch else { return }
            // Failure is not a receipt: keep retry bookkeeping in the viewer,
            // rather than publishing a successful view into the shared feed.
            machine.viewMarkFailed(storyId: mark.storyId)
        }
    }

    // viewers sheet (D7)

    private var viewersSheet: some View {
        NavigationStack {
            ZStack {
                // PULSE EMBER (EMB-I): sunset ground under the viewers sheet.
                Rectangle().fill(PulseTheme.emberBackdrop).ignoresSafeArea()
                Group {
                    if stories.viewers.isEmpty {
                        VStack(spacing: 8) {
                            if stories.viewersLoading {
                                ProgressView()
                            } else if let error = stories.viewersError {
                                Text(error).font(.system(size: 13)).foregroundStyle(.secondary).multilineTextAlignment(.center).padding()
                            } else {
                                Text("No views yet")
                                    .font(.system(size: 13, weight: .medium))
                                    .foregroundStyle(.secondary)
                            }
                        }
                        .frame(maxWidth: .infinity, maxHeight: .infinity)
                    } else {
                        ScrollView {
                            LazyVStack(spacing: 0) {
                                ForEach(stories.viewers, id: \.userId) { viewer in
                                    HStack(spacing: 12) {
                                        RowAvatar(name: viewer.name ?? "Pulse user", colorName: viewer.color, size: 34)
                                        VStack(alignment: .leading, spacing: 1) {
                                            Text(viewer.name ?? "Pulse user")
                                                .font(.system(size: 14, weight: .medium))
                                                .foregroundStyle(PulseTheme.titleOnWash)
                                            if let username = viewer.username, !username.isEmpty {
                                                Text("@\(username)")
                                                    .font(.system(size: 12))
                                                    .foregroundStyle(.secondary)
                                            }
                                        }
                                        Spacer()
                                        Text(storyRelativeTime(
                                            storyEpochMs(viewer.viewedAt),
                                            now: Int64(Date().timeIntervalSince1970 * 1000),
                                        ))
                                        .font(.system(size: 12))
                                        .foregroundStyle(.secondary)
                                    }
                                    .padding(.horizontal, 20)
                                    .padding(.vertical, 8)
                                }
                            }
                        }
                    }
                }
            }
            .safeAreaInset(edge: .bottom) {
                if !stories.viewers.isEmpty, let error = stories.viewersError {
                    Text(error).font(.system(size: 12)).foregroundStyle(.white).padding(12)
                        .frame(maxWidth: .infinity).background(PulseTheme.emberChrome)
                }
            }
            // PULSE EMBER (EMB-I): the sheet subtree pins dark on the ground.
            .environment(\.colorScheme, .dark)
            .tint(.white)
            .navigationTitle("Viewers · \(stories.viewers.count)")
            .navigationBarTitleDisplayMode(.inline)
        }
        .presentationDetents([.medium, .large])
        .presentationDragIndicator(.visible)
        .task(id: "\(viewersOpen)|\(scenePhase == .active)|\(viewersStoryId ?? "")|\(session.sessionGeneration)") {
            guard scenePhase == .active, session.sessionGeneration == ownerEpoch else { return }
            // D7: poll every ≤5s while the sheet is open - the count badge
            // refreshes from each tick.
            while viewersOpen && !Task.isCancelled {
                if let id = viewersStoryId {
                    await stories.loadViewers(storyId: id)
                }
                do { try await Task.sleep(nanoseconds: 5_000_000_000) } catch { break }
            }
        }
    }
}


private struct StarlinkTarget:Identifiable {
    let id:String,author:String
}
@MainActor
private struct StarlinkSheet:View {
    @ObservedObject var session:PulseSession
    let target:StarlinkTarget
    let ownerEpoch:UUID
    let available:Set<String>
    let onClose:()->Void
    let onOpen:(String)->Void
    @State private var graph:StarlinkGraph?
    @State private var error:String?
    @State private var actionError:String?
    @State private var retry=0
    private struct Intent:Equatable{let id:String;let expected:Bool}
    @State private var intent:Intent?
    private var current:Bool{!Task.isCancelled && session.sessionGeneration==ownerEpoch && session.api.userId==session.viewer?.id}
    var body:some View{
        NavigationStack{
            ScrollView{
                VStack(alignment:.leading,spacing:16){
                    if let error{
                        Text(error).foregroundStyle(.secondary)
                        Button("Retry"){retry+=1}
                    }else if let g=graph{
                        Text(g.canEdit ? "Connect your active stories into a constellation. Up to three links per story." : "The author’s active story constellation.")
                            .font(.subheadline).foregroundStyle(.secondary)
                        StarlinkCanvas(graph:g,onSelect:{id in if current && intent==nil && id != target.id && available.contains(id){onOpen(id)}})
                        if g.hasMore{Text("Showing the selected story and up to 23 recent stories.").font(.caption).foregroundStyle(.secondary)}
                        if g.nodes.count==1{Text("Post another story to begin a constellation.").font(.subheadline)}
                        ForEach(Array(g.nodes.enumerated()),id:\.element.id){index,node in
                            let active=node.id==target.id,connected=g.linked(target.id,node.id)
                            HStack{
                                VStack(alignment:.leading,spacing:3){
                                    Text("\(index+1). \(node.label)").font(.subheadline.weight(.semibold))
                                    Text(active ? "Current story" : connected ? "Linked" : "Unlinked").font(.caption).foregroundStyle(.secondary)
                                }
                                Spacer()
                                if !active && available.contains(node.id){Button("Open"){if current{onOpen(node.id)}}.buttonStyle(.bordered).disabled(intent != nil)}
                                if !active && g.canEdit{Button(connected ? "Unlink":"Link"){intent=Intent(id:node.id,expected:connected)}.buttonStyle(.borderedProminent).disabled(intent != nil)}
                            }
                            Divider()
                        }
                        if intent != nil{ProgressView("Saving link…")}
                        if let actionError{Text(actionError).font(.caption).foregroundStyle(.red)}
                    }else{ProgressView("Finding stars…").frame(maxWidth:.infinity)}
                }.padding(20)
            }
            .navigationTitle("Starlink").navigationBarTitleDisplayMode(.inline)
            .toolbar{ToolbarItem(placement:.cancellationAction){Button("Close",action:onClose)}}
        }
        .task(id:"\(retry):\(intent != nil)"){
            guard intent==nil else{return}
            while current{
                await refresh()
                do{try await Task.sleep(nanoseconds:15_000_000_000)}catch{return}
            }
        }
        .task(id:intent){await save()}
    }
    private func refresh() async{
        guard current else{return}
        let api=session.api
        do{
            let result=try await api.starlinkGraph(storyId:target.id)
            guard current else{return}
            graph=result.flatMap{$0.authorId==target.author ? $0:nil}
            error=graph==nil ? "Starlink is unavailable for this story.":nil
        }catch{
            if current{graph=nil;self.error="Could not load Starlink."}
        }
    }
    private func save() async{
        guard current,let pending=intent else{return}
        let api=session.api
        actionError=nil
        defer{if current{intent=nil}}
        do{
            let result=try await api.starlinkChange(storyId:target.id,targetId:pending.id,linked:!pending.expected,expected:pending.expected)
            guard current else{return}
            if result.authorId==target.author{graph=result;error=nil}
            else{graph=nil;error="Story changed."}
        }catch{if current{actionError="Link not confirmed. Refresh and try again."}}
    }
}
private struct StarlinkCanvas:View {
    let graph:StarlinkGraph
    let onSelect:(String)->Void
    private func position(_ index:Int,_ size:CGSize)->CGPoint{
        let n=graph.nodes.count,outer=n<=12 || index<12
        let count=n<=12 ? n : outer ? 12 : n-12
        let i=outer ? index:index-12
        let angle=2*Double.pi*Double(i)/Double(max(1,count))-Double.pi/2
        let radius=min(size.width,size.height)*0.39*(outer ? 1:0.5)
        return CGPoint(x:size.width/2+CGFloat(cos(angle))*radius,y:size.height/2+CGFloat(sin(angle))*radius)
    }
    var body:some View{
        GeometryReader{geo in
            ZStack{
                RoundedRectangle(cornerRadius:16).fill(Color(red:0.067,green:0.114,blue:0.173))
                Canvas{context,size in
                    let points=Dictionary(uniqueKeysWithValues:graph.nodes.enumerated().map{($0.element.id,position($0.offset,size))})
                    for edge in graph.edges{
                        if let a=points[edge.lowId],let b=points[edge.highId]{
                            var path=Path();path.move(to:a);path.addLine(to:b)
                            context.stroke(path,with:.color(Color(red:0.79,green:0.65,blue:0.43)),lineWidth:1.4)
                        }
                    }
                }.accessibilityHidden(true)
                ForEach(Array(graph.nodes.enumerated()),id:\.element.id){i,node in
                    let active=node.id==graph.storyId
                    Button{onSelect(node.id)}label:{
                        ZStack{
                            Circle().fill(Color(red:0.95,green:0.86,blue:0.66).opacity(0.18)).frame(width:active ? 36:29,height:active ? 36:29)
                            Circle().fill(active ? Color(red:0.95,green:0.86,blue:0.66):Color(red:0.47,green:0.59,blue:0.72)).frame(width:active ? 26:22,height:active ? 26:22)
                            Text("\(i+1)").font(.system(size:10,weight:.bold)).foregroundStyle(Color.black.opacity(0.85))
                        }
                    }.buttonStyle(.plain).position(position(i,geo.size)).accessibilityLabel("Story \(i+1), \(node.label)")
                }
            }
        }.frame(height:240)
    }
}


@MainActor
private struct StoryVideoStage: View {
    let api: PulseAPIClient
    let storyID: String
    let path: String
    let paused: Bool
    let soundtrack: String?
    let videoSticker: String?
    let videoFilter: String?
    let onProgress: (Double, Bool) -> Void
    let onFinish: () -> Void

    @State private var player: AVPlayer?
    @State private var localFile: URL?
    @State private var unavailable = false
    @State private var presentationSize = CGSize.zero

    private var shouldPlay: Bool { player != nil && !paused && !unavailable }

    var body: some View {
        ZStack {
            Color.black
            if unavailable {
                Text("Video unavailable").foregroundStyle(.white)
            } else if let player {
                StoryVideoCanvas(player: player).allowsHitTesting(false)
                if presentationSize.width > 0, presentationSize.height > 0, videoSticker != nil {
                    GeometryReader { geometry in
                        let ratio = presentationSize.width / presentationSize.height
                        let width = min(geometry.size.width, geometry.size.height * ratio)
                        let height = width / ratio
                        let diameter = min(width, height) * 0.16
                        VideoStoryStickerArtwork(sticker: videoSticker)
                            .frame(width: diameter, height: diameter)
                            .padding(diameter * 0.20)
                            .frame(width: width, height: height, alignment: .topTrailing)
                            .frame(maxWidth: .infinity, maxHeight: .infinity)
                    }.allowsHitTesting(false)
                }
                if !paused {
                    StoryMusicPreview(track: soundtrack, mixWithVideo: true) { audible in
                        player.volume = audible ? 0.25 : 1
                    }
                    .frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .bottomLeading)
                    .padding(.leading, 20)
                    .padding(.bottom, 106)
                }
            } else {
                ProgressView().tint(.white)
            }
        }
        .accessibilityLabel("Video story")
        .task(id: storyID) {
            do {
                let file = try await api.downloadStoryVideo(id: storyID, path: path)
                guard !Task.isCancelled else {
                    try? FileManager.default.removeItem(at: file)
                    return
                }
                localFile = file
                let asset = AVURLAsset(url: file)
                let item = AVPlayerItem(asset: asset)
                if let videoFilter, ["warm", "cool", "mono"].contains(videoFilter) {
                    item.videoComposition = try await VideoStoryColorRendering.composition(for: asset, filter: videoFilter)
                }
                try Task.checkCancellation()
                let engine = AVPlayer(playerItem: item)
                engine.actionAtItemEnd = .pause
                player = engine
            } catch is CancellationError {
                return
            } catch {
                if !Task.isCancelled { unavailable = true }
            }
        }
        .onChange(of: shouldPlay, initial: true) { _, play in
            if play { player?.play() } else { player?.pause() }
        }
        .task(id: shouldPlay) {
            guard shouldPlay, let engine = player else { return }
            while !Task.isCancelled {
                if engine.currentItem?.status == .failed {
                    unavailable = true
                    cleanUp()
                    return
                }
                let size = engine.currentItem?.presentationSize ?? .zero
                if size != presentationSize, size.width.isFinite, size.height.isFinite { presentationSize = size }
                let duration = engine.currentItem?.duration.seconds ?? 0
                let current = engine.currentTime().seconds
                if duration.isFinite && duration > 0 && current.isFinite {
                    onProgress(min(1, max(0, current / duration)), engine.timeControlStatus == .playing)
                }
                do { try await Task.sleep(nanoseconds: 100_000_000) } catch { return }
            }
        }
        .onReceive(NotificationCenter.default.publisher(for: .AVPlayerItemDidPlayToEndTime)) { note in
            guard !paused, let item = note.object as? AVPlayerItem, item === player?.currentItem else { return }
            onProgress(1, true)
            onFinish()
        }
        .onDisappear { cleanUp() }
    }

    private func cleanUp() {
        player?.pause()
        player?.replaceCurrentItem(with: nil)
        player = nil
        if let localFile { try? FileManager.default.removeItem(at: localFile) }
        localFile = nil
    }
}

private struct StoryVideoCanvas: UIViewRepresentable {
    let player: AVPlayer

    final class Surface: UIView {
        override class var layerClass: AnyClass { AVPlayerLayer.self }
        var videoLayer: AVPlayerLayer { layer as! AVPlayerLayer }
    }

    func makeUIView(context: Context) -> Surface {
        let view = Surface()
        view.videoLayer.videoGravity = .resizeAspect
        return view
    }

    func updateUIView(_ view: Surface, context: Context) {
        view.videoLayer.player = player
    }

    static func dismantleUIView(_ view: Surface, coordinator: ()) {
        view.videoLayer.player = nil
    }
}

struct StoryMusicPreview: View {
    let track: String?
    var mixWithVideo = false
    var onAudible: (Bool) -> Void = { _ in }
    @Environment(\.scenePhase) private var phase
    @State private var player: AVAudioPlayer?
    @State private var job: Task<Void,Never>?
    @State private var playing = false
    @State private var failed = false
    var body: some View {
        if let track, ["dawn", "tide", "starlight"].contains(track) {
            Button {
                if playing { stop(); return }
                playing = true; failed = false
                job = Task {
                    let wav = await Task.detached(priority: .userInitiated) { AnuxeveAmbient.wav(track,duration:5) }.value
                    guard !Task.isCancelled, phase == .active else { return }
                    do {
                        let next = try AVAudioPlayer(data: wav)
                        if mixWithVideo { next.numberOfLoops = -1 }
                        guard next.play() else { playing = false; failed = true; return }
                        player = next
                        onAudible(true)
                        if !mixWithVideo {
                            try await Task.sleep(nanoseconds: 5_000_000_000)
                            if !Task.isCancelled { stop() }
                        }
                    } catch is CancellationError {} catch { failed = true; stop() }
                }
            } label: {
                Label(playing ? "Stop music" : failed ? "Retry sound" : "Play " + track.capitalized, systemImage: playing ? "speaker.slash" : "music.note")
                    .font(.caption.weight(.semibold)).foregroundStyle(.white)
                    .padding(.horizontal,12).padding(.vertical,8).background(Capsule().fill(Color.black.opacity(0.5)))
            }.buttonStyle(.plain)
            .onDisappear { stop() }
            .onChange(of: phase) { _, next in if next != .active { stop() } }
            .onChange(of: track) { _, _ in stop() }
            .onReceive(NotificationCenter.default.publisher(for: AVAudioSession.interruptionNotification)) { _ in stop() }
        }
    }
    private func stop() { job?.cancel(); job = nil; player?.stop(); player = nil; playing = false; onAudible(false) }
}
