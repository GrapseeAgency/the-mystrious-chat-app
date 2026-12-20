import SwiftUI

enum StoryHistoryLane: String, CaseIterable, Identifiable {
    case yours = "Yours", viewed = "Viewed"
    var id: Self { self }
}

struct StoryHistoryEntry: Identifiable, Equatable {
    let id, author, byline, kind, caption: String
    let posted, expires: Date

    /// Deliberately does not produce a media URL, a persistent copy, a public view
    /// count or a fabricated seen-at time. This is a signed live-feed projection.
    static func project(_ groups: [WireStoryGroup], viewer: String, lane: StoryHistoryLane, now: Date) -> [Self] {
        guard !viewer.isEmpty else { return [] }
        var result: [Self] = []
        for group in groups {
            guard let user=group.user, !user.id.isEmpty, let mine=group.mine,
                  mine == (user.id == viewer), mine == (lane == .yours) else { continue }
            for story in group.stories ?? [] {
                guard let id=story.id, !id.isEmpty, let expires=PulseFormat.date(story.expiresAt),
                      let posted=PulseFormat.date(story.createdAt), expires > now, posted < expires,
                      mine || story.viewedByMe == true else { continue }
                let byline = mine ? "You" : (user.name.isEmpty ? "Story author" : user.name)
                result.append(Self(id:id, author:user.id, byline:byline,
                    kind:story.videoPath != nil ? "Video" : (story.imagePath != nil ? "Photo" : "Text"),
                    caption:(story.caption ?? "").trimmingCharacters(in:.whitespacesAndNewlines), posted:posted, expires:expires))
            }
        }
        return result.sorted { $0.posted == $1.posted ? $0.id < $1.id : $0.posted > $1.posted }
    }
}

/// Never convert a missing story into "the first one from that author".
struct StoryHistoryTarget: Identifiable, Equatable {
    let viewer, author, story: String
    let lane: StoryHistoryLane
    var id:String{story}

    func reviewed(_ groups:[WireStoryGroup],currentViewer:String,now:Date)->[WireStoryGroup] {
        guard !viewer.isEmpty,currentViewer==viewer,!author.isEmpty,!story.isEmpty else{return []}
        let matches=groups.filter{$0.user?.id==author}
        guard matches.count==1,let group=matches.first,let mine=group.mine,
              mine==(author==viewer),mine==(lane == .yours) else{return []}
        let selected=(group.stories ?? []).filter{$0.id==story}
        guard selected.count==1,let item=selected.first,let end=PulseFormat.date(item.expiresAt),
              let start=PulseFormat.date(item.createdAt),start<end,end>now,mine || item.viewedByMe==true else{return []}
        return [WireStoryGroup(user:group.user,mine:mine,allSeen:item.viewedByMe==true,stories:[item])]
    }
}

struct LiveStoryHistoryView: View {
    @ObservedObject var session: PulseSession
    @Environment(\.scenePhase) private var scene
    @State private var lane: StoryHistoryLane = .yours
    @State private var revision = UUID()
    @State private var verified: Request?
    @State private var entries: [StoryHistoryEntry] = []
    @State private var failed = false
    @State private var opening:Task<Void,Never>?
    @State private var pending:UUID?
    @State private var replay:StoryHistoryTarget?
    @State private var replayNotice:String?

    private struct Request: Equatable {
        let lane: StoryHistoryLane
        let epoch, revision: UUID
        let active: Bool
    }
    private var request: Request {
        Request(lane:lane,epoch:session.sessionGeneration,revision:revision,
                active:replay == nil && scene == .active && session.ownsForegroundSignIn(session.api, epoch:session.sessionGeneration))
    }

    var body: some View {
        VStack(alignment:.leading,spacing:12) {
            Picker("Story history",selection:$lane) {
                ForEach(StoryHistoryLane.allCases) { Text($0.rawValue).tag($0) }
            }.pickerStyle(.segmented).disabled(pending != nil || replay != nil)
            Text(lane == .yours ? "Your live stories, newest posts first. Expired stories aren’t archived." :
                "Stories you viewed that are still live, sorted by when they were posted.")
                .font(.subheadline).foregroundStyle(.secondary).fixedSize(horizontal:false,vertical:true)
            if request.active {
                if let replayNotice {Text(replayNotice).font(.footnote).foregroundStyle(.secondary)}
                if verified != request { ProgressView("Checking live history") }
                else if failed {
                    Text("History couldn’t refresh.")
                    Button("Try again"){revision=UUID()}
                } else if entries.isEmpty {
                    Text(lane == .yours ? "No live stories of your own." : "No viewed stories are still live.")
                } else {
                    ScrollView {
                        LazyVStack(alignment:.leading,spacing:0) {
                            ForEach(entries) { entry in
                                Button{open(entry)} label:{VStack(alignment:.leading,spacing:5) {
                                    Text(entry.byline+" · "+entry.kind).font(.headline)
                                    if !entry.caption.isEmpty { Text(entry.caption).font(.body).lineLimit(3) }
                                    Text("Posted \(entry.posted.formatted(date:.abbreviated,time:.shortened))")
                                        .font(.caption).foregroundStyle(.secondary)
                                }.frame(maxWidth:.infinity,alignment:.leading).padding(.vertical,12).contentShape(Rectangle())}
                                .buttonStyle(.plain).disabled(pending != nil)
                                .accessibilityIdentifier("history-story-"+entry.id)
                                .accessibilityHint("Opens this exact story if it is still available.")
                                Divider()
                            }
                        }
                    }
                }
            }
            Spacer(minLength:0)
        }.padding(.horizontal,20).padding(.top,12)
        .frame(maxWidth:.infinity,maxHeight:.infinity,alignment:.topLeading).seasonalSubpage()
        .navigationTitle("Story history").navigationBarTitleDisplayMode(.inline)
        .toolbar { ToolbarItem(placement:.topBarTrailing) {
            Button {revision=UUID()} label:{Image(systemName:"arrow.clockwise")}.accessibilityLabel("Refresh history")
        } }
        .modifier(StoryNavigationChrome())
        .accessibilityHidden(replay != nil)
        .task(id:request) { await load(request) }
        .onDisappear { opening?.cancel();pending=nil;verified=nil;entries=[] }
        .onChange(of:request){_,_ in opening?.cancel();pending=nil;replayNotice=nil}
        .fullScreenCover(item:$replay,onDismiss:{revision=UUID()}) { target in
            if let model=session.stories {
                StoryViewerView(session:session,stories:model,startUserId:target.author,historyTarget:target){replay=nil}
            }
        }
    }

    @MainActor private func open(_ entry:StoryHistoryEntry) {
        let key=request,api=session.api
        guard key.active,verified==key,pending==nil,entries.contains(entry),entry.expires>Date(),
              let model=session.stories else{return}
        let target=StoryHistoryTarget(viewer:api.userId,author:entry.author,story:entry.id,lane:key.lane)
        let local=UUID();pending=local;replayNotice=nil
        opening=Task{@MainActor in
            let confirmed=await model.refreshConfirmed()
            guard !Task.isCancelled,pending==local,request==key,session.stories===model,
                  session.ownsForegroundSignIn(api,epoch:key.epoch) else{return}
            pending=nil
            guard confirmed else{entries=[];failed=true;return}
            let now=Date()
            entries=StoryHistoryEntry.project(model.groups,viewer:api.userId,lane:key.lane,now:now)
            guard !target.reviewed(model.groups,currentViewer:api.userId,now:now).isEmpty else{
                replayNotice="This story can’t be opened now.";return
            }
            replay=target
        }
    }

    @MainActor private func load(_ key:Request) async {
        verified=nil;entries=[];failed=false
        let api=session.api
        @MainActor func current() -> Bool {
            !Task.isCancelled && key.active && request == key && session.ownsForegroundSignIn(api,epoch:key.epoch)
        }
        guard current() else { return }
        do {
            let page = try await api.storySnapshot(isCurrent:current)
            guard current() else { return }
            entries=StoryHistoryEntry.project(page.groups ?? [],viewer:api.userId,lane:key.lane,now:Date())
            verified=key
        } catch {
            guard current() else { return }
            failed=true;verified=key;return
        }
        // Match the ordinary Stories refresh interval. Earlier expirations remove
        // their entries at their own deadline, even if the screen isn't touched.
        let recheck=Date().addingTimeInterval(60)
        while current() {
            let next=min(entries.map(\.expires).min() ?? recheck,recheck)
            do { try await Task.sleep(nanoseconds:UInt64(max(0.001,min(60,next.timeIntervalSinceNow))*1_000_000_000)) }
            catch { return }
            guard current() else { return }
            let now=Date()
            entries.removeAll{$0.expires <= now}
            if now>=recheck { revision=UUID(); return }
        }
    }
}
