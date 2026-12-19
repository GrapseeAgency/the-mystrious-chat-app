import SwiftUI

enum StoryHistoryLane: String, CaseIterable, Identifiable {
    case yours = "Yours", viewed = "Viewed"
    var id: Self { self }
}

struct StoryHistoryEntry: Identifiable, Equatable {
    let id, byline, kind, caption: String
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
                result.append(Self(id:id, byline:byline,
                    kind:story.videoPath != nil ? "Video" : (story.imagePath != nil ? "Photo" : "Text"),
                    caption:(story.caption ?? "").trimmingCharacters(in:.whitespacesAndNewlines), posted:posted, expires:expires))
            }
        }
        return result.sorted { $0.posted == $1.posted ? $0.id < $1.id : $0.posted > $1.posted }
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

    private struct Request: Equatable {
        let lane: StoryHistoryLane
        let epoch, revision: UUID
        let active: Bool
    }
    private var request: Request {
        Request(lane:lane,epoch:session.sessionGeneration,revision:revision,
                active:scene == .active && session.ownsForegroundSignIn(session.api, epoch:session.sessionGeneration))
    }

    var body: some View {
        VStack(alignment:.leading,spacing:12) {
            Picker("Story history",selection:$lane) {
                ForEach(StoryHistoryLane.allCases) { Text($0.rawValue).tag($0) }
            }.pickerStyle(.segmented)
            Text(lane == .yours ? "Your live stories, newest posts first. Expired stories aren’t archived." :
                "Stories you viewed that are still live, sorted by when they were posted.")
                .font(.subheadline).foregroundStyle(.secondary).fixedSize(horizontal:false,vertical:true)
            if request.active {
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
                                VStack(alignment:.leading,spacing:5) {
                                    Text(entry.byline+" · "+entry.kind).font(.headline)
                                    if !entry.caption.isEmpty { Text(entry.caption).font(.body).lineLimit(3) }
                                    Text("Posted \(entry.posted.formatted(date:.abbreviated,time:.shortened))")
                                        .font(.caption).foregroundStyle(.secondary)
                                }.frame(maxWidth:.infinity,alignment:.leading).padding(.vertical,12)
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
        .task(id:request) { await load(request) }
        .onDisappear { verified=nil; entries=[] }
    }

    @MainActor private func load(_ key:Request) async {
        verified=nil;entries=[];failed=false
        let api=session.api
        func current() -> Bool {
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
