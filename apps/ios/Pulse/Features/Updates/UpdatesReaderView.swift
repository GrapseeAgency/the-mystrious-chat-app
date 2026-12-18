import SwiftUI
import ImageIO
import UIKit
import UniformTypeIdentifiers

/// No cached feed content survives a foreground or signed-account boundary. Only the
/// explicitly kept, opaque reading position may live across lane switches in this view.
struct UpdatesReaderView: View {
    @ObservedObject var session: PulseSession
    @Environment(\.scenePhase) private var scene
    @State private var lane: UpdateLane = .forYou
    @State private var places: [UpdateLane: UpdateWindow] = [:]
    @State private var returns:[UpdateLane:[UpdateWindow]]=[:]
    @State private var savedReturn:UpdateWindow?
    @State private var restoring:UpdateWindow?
    @State private var preferenceOrigin:UpdateWindow?
    @State private var sheet:UpdateSheet?
    @State private var followedReplyReturn:(target:UpdateFollowedReplyTarget,epoch:UUID)?
    @State private var savedReplyReturn:(target:UpdateSavedReplyTarget,epoch:UUID)?
    @State private var quoteReturn:(target:UpdateQuoteTarget,epoch:UUID)?
    @State private var change:UpdateReaderChange?
    var body: some View {
        let displayedLane=lane,displayedEpoch=session.sessionGeneration
        Group {
            if scene == .active && session.isForeground && session.ready && session.ownsForegroundSignIn(session.api, epoch: session.sessionGeneration) {
                UpdatesLaneView(session: session, lane: lane, select: { lane = $0 }, place: places[lane], setPlace: { places[lane] = $0 },sheet:$sheet,change:change,initial:restoring,entry:returns[displayedLane] ?? [],keepEntry:{ids in
                        if lane==displayedLane && session.sessionGeneration==displayedEpoch{returns[displayedLane]=ids.isEmpty ? nil : ids}
                    },
                    didRestore:{restoring=nil},openPreferences:{at in preferenceOrigin=at;sheet = .interests},leaveSaved:{
                        restoring=savedReturn;savedReturn=nil;lane=restoring?.lane ?? .forYou
                    })
                    .id(lane)
            } else {
                Text("Updates needs a signed-in connection.").foregroundStyle(.secondary)
            }
        }.sheet(item:$sheet,onDismiss:{
            if let p=followedReplyReturn{followedReplyReturn=nil
                if scene == .active,session.ownsForegroundSignIn(session.api,epoch:p.epoch){change=UpdateReaderChange(kind:"followedReplyReturn",anchor:p.target.carrier)}
            }
            if let pending=savedReplyReturn{savedReplyReturn=nil
                if lane == .saved,scene == .active,session.ownsForegroundSignIn(session.api,epoch:pending.epoch){change=UpdateReaderChange(kind:"savedReplyReturn",anchor:pending.target.reply)}
            }
            if let pending=quoteReturn{quoteReturn=nil
                if scene == .active,session.ownsForegroundSignIn(session.api,epoch:pending.epoch){
                    change=UpdateReaderChange(kind:"quoteReturn",anchor:pending.target.quote)
                }
            }
        }){chosen in
            switch chosen {
            case .followedReply(let t,let e):UpdatesFocusedReplyView(session:session,target:UpdateSavedReplyTarget(root:t.root,reply:t.reply),epoch:e,close:{sheet=nil},all:{sheet = .discussion(t.root)},followed:t)
                .id(t.carrier+":"+t.reply+":"+e.uuidString).onAppear{if session.ownsForegroundSignIn(session.api,epoch:e){followedReplyReturn=(t,e)}}
            case .savedReply(let target,let epoch):UpdatesFocusedReplyView(session:session,target:target,epoch:epoch,close:{sheet=nil},all:{sheet = .discussion(target.root)})
                .id(target.root+":"+target.reply+":"+epoch.uuidString).onAppear{if session.ownsForegroundSignIn(session.api,epoch:epoch){savedReplyReturn=(target,epoch)}}
            case .quote(let target,let epoch):UpdatesQuotedOriginalView(session:session,target:target,entryEpoch:epoch).id(target.quote+":"+target.original+":"+target.surface+":"+epoch.uuidString).onAppear{if session.ownsForegroundSignIn(session.api,epoch:epoch){quoteReturn=(target,epoch)}}
            case .search: UpdatesPublicSearchView(session:session,onClose:{sheet=nil})
            case .managed: UpdatesManagedView(session:session,onClose:finishGraph)
            case .follow(let target): UpdatesFollowView(session:session,target:target,onClose:finishGraph)
            case .activity: UpdatesActivityView(session:session)
            case .reportHistory(let epoch): UpdatesReportHistoryView(session:session,epoch:epoch).id(epoch)
            case .cases(let epoch): UpdatesCaseCenterView(session:session,epoch:epoch).id(epoch)
            case .controls: UpdatesRankControlsView(session:session,onClose:{sheet=nil},onChanged:{sheet=nil;places[.forYou]=nil;returns[.forYou]=nil;change=UpdateReaderChange(kind:"controls")})
            case .interests: UpdateInterestsSheet(session:session,openSearch:{preferenceOrigin=nil;sheet = .search},openRelationships:{preferenceOrigin=nil;sheet = .managed},openActivity:{preferenceOrigin=nil;sheet = .activity},openCases:{preferenceOrigin=nil;sheet = .cases(session.sessionGeneration)},openReports:{preferenceOrigin=nil;sheet = .reportHistory(session.sessionGeneration)},openControls:{preferenceOrigin=nil;sheet = .controls},onSaved:{sheet=nil;preferenceOrigin=nil;places[.forYou]=nil;returns[.forYou]=nil;change=UpdateReaderChange(kind:"interests")},openSaved:{
                savedReturn=preferenceOrigin ?? UpdateWindow(lane:lane);preferenceOrigin=nil;restoring=nil;sheet=nil;lane = .saved
            })
            case .compose(let target): UpdateTextComposer(target:target,session:session,onPosted:{
                if target.kind == .reply,let root=target.post {sheet = .discussion(root)}else{sheet=nil;change=UpdateReaderChange(kind:"published")}
            })
            case .discussion(let root): UpdateDiscussionSheet(session:session,root:root,onEdited:{
                places[lane]=nil;returns[lane]=nil;change=UpdateReaderChange(kind:"owner")
            })
            case .owner(let target): UpdateOwnerSheet(session:session,target:target,onClose:{refresh in
                sheet=nil
                if refresh{places[lane]=nil;returns[lane]=nil;change=UpdateReaderChange(kind:"owner")}
            })
            case .report(let post,let epoch): UpdateReportSheet(session:session,post:post,epoch:epoch,onSent:{sheet=nil;change=UpdateReaderChange(kind:"report")})
            }
        }.task { await Task.detached(priority:.utility){PulseAPIClient.prepareUpdatesMovieFiles()}.value }
        .onChange(of:scene){_,state in
            guard state != .active else{return}
            switch sheet {case .compose?,.discussion?:break;default:sheet=nil}
        }
        .onChange(of: session.sessionGeneration) { _, _ in places=[:];returns=[:];savedReturn=nil;restoring=nil;preferenceOrigin=nil;lane = .forYou;quoteReturn=nil;savedReplyReturn=nil;followedReplyReturn=nil;sheet=nil;change=nil }
    }
    private func finishGraph(_ refresh:Bool){
        sheet=nil
        if refresh {places[.forYou]=nil;places[.following]=nil;returns[.forYou]=nil;returns[.following]=nil;savedReturn=savedReturn.map{UpdateWindow(lane:$0.lane)};change=UpdateReaderChange(kind:"follow")}
    }
}
private struct UpdateReaderChange:Equatable {let kind:String;var anchor:String?=nil;let nonce=UUID()}
private struct UpdateFeedback {let id:String;var signal:UpdateSignal?=nil;var restoreEnabled:Bool=false}
private struct UpdateAuthorAction: Identifiable {
    let author:UpdateAuthor; let block:Bool
    var id:String{author.id+(block ? ":block" : ":mute")}
}
private struct UpdateOwnerTarget {
    let id,kind:String
    let isPublic:Bool
}
private enum UpdateSheet: Identifiable {
    case followedReply(UpdateFollowedReplyTarget,UUID)
    case savedReply(UpdateSavedReplyTarget,UUID)
    case interests, controls, activity, cases(UUID), reportHistory(UUID), search, managed, follow(UpdateFollowTarget), compose(UpdateTarget), quote(UpdateQuoteTarget,UUID), discussion(String), report(String,UUID), owner(UpdateOwnerTarget)
    var id:String {switch self {case .followedReply(let t,let e):return "followed-reply:"+t.carrier+":"+t.reply+":"+e.uuidString;case .savedReply(let t,let epoch):return "saved-reply:"+t.root+":"+t.reply+":"+epoch.uuidString;case .quote(let target,let epoch):return "quote:"+target.quote+":"+target.original+":"+target.surface+":"+epoch.uuidString;case .search:return "search";case .managed:return "managed";case .follow(let target):return "follow:"+target.postId+":"+target.authorId+":"+target.role;case .activity:return "activity";case .reportHistory(let epoch):return "report-history:"+epoch.uuidString;case .cases(let epoch):return "cases:"+epoch.uuidString;case .controls:return "controls";case .interests:return "interests";case .compose(let t):return "compose:"+t.id;case .discussion(let p):return "discussion:"+p;case .report(let p,let epoch):return "report:"+p+":"+epoch.uuidString;case .owner(let target):return "owner:"+target.id}}
}

private struct UpdatesLaneView: View {
    @ObservedObject var session: PulseSession
    let lane: UpdateLane
    @Environment(\.colorScheme) private var scheme
    let select: (UpdateLane) -> Void
    let place: UpdateWindow?
    let setPlace: (UpdateWindow?) -> Void
    @Binding var sheet:UpdateSheet?
    let change:UpdateReaderChange?
    let initial:UpdateWindow?
    let entry:[UpdateWindow],keepEntry:([UpdateWindow])->Void
    let didRestore:()->Void,openPreferences:(UpdateWindow)->Void,leaveSaved:()->Void
    @State private var topVisible:String?
    @State private var rows: [UpdateNote] = []
    @State private var next: UpdateWindow?
    @State private var snapshot: String?
    @State private var failed: UpdateWindow?
    @State private var scrollTo: String?
    @State private var busy = false
    @State private var acting = false
    @State private var loaded = false
    @State private var error: String?
    @State private var job: Task<Void, Never>?
    @State private var ticket = UUID()
    @State private var waiting: UpdateFreshness?
    @State private var undo:UpdateFeedback?
    @State private var authorAction:UpdateAuthorAction?
    var body: some View {
        lanePresentation
            .onChange(of: change) { _, fresh in applyReaderChange(fresh) }
            .alert(item: $authorAction) { authorAlert($0) }
            .task { restoreInitialPosition() }
            .task(id: readingPositionTaskID) { await retainReadingPosition() }
            .task(id: freshnessTaskID) { await pollFreshness() }
            .onDisappear { ticket = UUID(); job?.cancel() }
    }

    private var lanePresentation: some View {
        GeometryReader { frame in
            let textInset: CGFloat = frame.size.width < 390 ? 18 : 20
            let mediaInset: CGFloat = frame.size.width < 390 ? 12 : 16
            laneContent(textInset: textInset, mediaInset: mediaInset)
        }
        .overlay(alignment: .bottomTrailing) { composeOverlay }
    }

    private func laneContent(textInset: CGFloat, mediaInset: CGFloat) -> some View {
        VStack(alignment: .leading, spacing: 0) {
            laneLogo(mediaInset: mediaInset)
            laneTabs(textInset: textInset)
            laneStatus
            laneScroll(textInset: textInset, mediaInset: mediaInset)
        }.background(scheme == .dark ? Color(red:0.086,green:0.082,blue:0.09) : Color(uiColor:.systemBackground))
    }

    private func laneLogo(mediaInset: CGFloat) -> some View {
        ZStack(alignment:.trailing){
            HStack(alignment:.top,spacing:0){Text("A").font(.system(size:27,weight:.regular,design:.serif))
                Image(systemName:"sparkle").font(.system(size:6)).padding(.top,5)}
                .frame(maxWidth:.infinity).accessibilityElement(children:.ignore).accessibilityLabel("Anuxeve Updates")
            if lane != .saved{Button {
                let shown=rows.contains{$0.id==topVisible}
                openPreferences(shown && (lane != .forYou || snapshot != nil) ? UpdateWindow(lane:lane,snapshot:snapshot,anchor:topVisible) : UpdateWindow(lane:lane))
            } label:{Image(systemName:"slider.horizontal.3").font(.callout).frame(width:44,height:44)}
                .accessibilityLabel("Feed preferences")}
        }.buttonStyle(.plain).padding(.horizontal,mediaInset)
    }

    private func laneTabs(textInset: CGFloat) -> some View {
        HStack(spacing:18) {
            if lane == .saved{Button("Back to feed",action:leaveSaved);Text("Saved updates").font(.subheadline)}
            else{ForEach([UpdateLane.forYou,.following]) { l in
                Button {if lane != l {select(l)}} label:{
                    VStack(spacing:3){Text(l.label).font(.subheadline);Circle().fill(l==lane ? PostmarkInk.copper(scheme) : Color.clear).frame(width:3,height:3)}
                }.foregroundStyle(l == lane ? Color.primary : Color.secondary)
                    .frame(minHeight:44).accessibilityAddTraits(l == lane ? [.isSelected] : [])
            }
            }
            Spacer()
            Button("Refresh",systemImage:"arrow.clockwise"){load(UpdateWindow(lane:lane),append:false)}.labelStyle(.iconOnly)
        }.buttonStyle(.plain).padding(.horizontal,textInset).frame(minHeight:44)
    }

    @ViewBuilder
    private var laneStatus: some View {
        if let waiting,waiting.count>0 {
            Button(waiting.hasMore ? "99+ new posts" : waiting.count==1 ? "1 new post" : "\(waiting.count) new posts"){
                load(UpdateWindow(lane:lane),append:false)
            }.font(.subheadline).disabled(busy || acting).frame(maxWidth:.infinity,minHeight:44)
        }
        if let place {
            HStack { Button("Return to my place") { load(place,append:false) }; Spacer(); Button("Clear"){setPlace(nil)} }
                .font(.subheadline).padding(.horizontal,22)
        }
        if let error {
            HStack { Text(error);Spacer();if let undo {Button("Undo"){undoFeedback(undo)}.disabled(busy || acting)};if let failed {Button("Retry"){load(failed,append: !rows.isEmpty && failed == next)}} }
                .font(.footnote).padding(.horizontal,22)
        }
        if busy && rows.isEmpty { ProgressView().frame(maxWidth:.infinity) }
        if loaded && rows.isEmpty && error == nil {
            Text(lane == .saved ? "No saved updates you can read yet." : lane == .following ? "No posts from people you follow yet." : "No eligible updates yet.")
                .foregroundStyle(.secondary).padding(.horizontal,22).padding(.vertical,18)
        }
    }

    private func laneScroll(textInset: CGFloat, mediaInset: CGFloat) -> some View {
        ScrollViewReader { proxy in
            ScrollView {
                LazyVStack(spacing:0) {
                    ForEach(rows) { note in
                        laneArticle(note, textInset: textInset, mediaInset: mediaInset)
                    }
                    if let next, failed == nil {
                        Button("Read more updates"){load(next,append:true)}.disabled(busy || acting)
                            .onAppear { if sheet==nil && !busy && !acting {load(next,append:true)} }
                    }
                    if busy && !rows.isEmpty { ProgressView().padding() }
                }.scrollTargetLayout().padding(.bottom,64)
            }.scrollPosition(id:$topVisible,anchor:.top).onChange(of: scrollTo) { _, id in
                guard let id else { return }
                Task { @MainActor in await Task.yield();proxy.scrollTo(id,anchor:.top);scrollTo=nil }
            }
        }
    }

    @ViewBuilder
    private var composeOverlay: some View {
        if lane != .saved{Button { sheet = .compose(UpdateTarget(kind:.post)) } label:{Image(systemName:"pencil").font(.title3).frame(width:48,height:48).background(.regularMaterial,in:Circle())}
            .accessibilityLabel("Write an update").padding(.trailing,16).padding(.bottom,8)}
    }

    private func applyReaderChange(_ fresh: UpdateReaderChange?) {
        guard let fresh else{return}
        let rankChoices = fresh.kind=="controls" || fresh.kind=="interests"
        if (fresh.kind=="quoteReturn" || fresh.kind=="followedReplyReturn" || (fresh.kind=="savedReplyReturn" && lane == .saved)),let id=fresh.anchor {
            let anchor: [UpdateWindow] = (lane != .forYou || snapshot != nil) ? [UpdateWindow(lane:lane,snapshot:snapshot,anchor:id)] : []
            let hops=anchor+nearby(excluding:id)+[UpdateWindow(lane:lane)]
            ticket=UUID();job?.cancel();busy=false;acting=false;waiting=nil
            load(hops[0],append:false,recovery:Array(hops.dropFirst()))
        }else if fresh.kind=="follow" {
            ticket=UUID();job?.cancel();busy=false;acting=false;undo=nil;waiting=nil
            let retry=lane == .saved ? place : nil
            load(retry ?? UpdateWindow(lane:lane),append:false)
        } else if fresh.kind=="owner" || (rankChoices && lane == .forYou) {
            ticket=UUID();job?.cancel();busy=false;acting=false;undo=nil;waiting=nil;setPlace(nil);load(UpdateWindow(lane:lane),append:false)
        } else if rankChoices {error="Your For You settings were saved."}
        else if fresh.kind=="published"{error="Published."}
        else if fresh.kind=="report"{error="Report received. Its status is in Feed preferences → Reports I filed."}
    }

    private func authorAlert(_ change: UpdateAuthorAction) -> Alert {
        let title = (change.block ? "Block " : "Mute ") + change.author.name + "?"
        let message = change.block ? "This applies across Anuxeve, not just Updates."
            : "Their posts and related feed items won’t appear in Updates."
        return Alert(title: Text(title), message: Text(message),
                     primaryButton: .destructive(Text(change.block ? "Block account" : "Mute author")) {
                         applyAuthor(change)
                     },
                     secondaryButton: .cancel())
    }

    private func restoreInitialPosition() {
        let first=initial.flatMap{$0.lane==lane ? $0 : nil}
        var hops=[UpdateWindow]()
        if let first{hops.append(first)}
        if first==nil || first?.anchor != nil{
            for candidate in entry where candidate.lane==lane && candidate.anchor != nil && !hops.contains(candidate) && hops.count<2{hops.append(candidate)}
            hops.append(UpdateWindow(lane:lane))
        }
        load(hops[0],append:false,recovery:Array(hops.dropFirst()));didRestore()
    }

    private var readingPositionTaskID: String {
        let visibility = loaded && !busy && !acting ? "visible:" : "waiting:"
        return visibility + (snapshot ?? "") + ":" + (topVisible ?? "")
    }

    @MainActor
    private func retainReadingPosition() async {
        guard loaded,!busy,!acting,topVisible != nil else{return}
        do{try await Task.sleep(nanoseconds:160_000_000)}catch{return}
        let ids=nearby()
        if !Task.isCancelled,!ids.isEmpty{keepEntry(ids)}
    }

    private var freshnessTaskID: String {
        let state = loaded ? "yes:" : "no:"
        return state + (rows.first?.id ?? "")
    }

    @MainActor
    private func pollFreshness() async {
        guard lane == .following,loaded else{return}
        let head=rows.first?.id ?? "",client=session.api,epoch=session.sessionGeneration
        while !Task.isCancelled {
            do { try await Task.sleep(nanoseconds:45_000_000_000) } catch {return}
            guard !Task.isCancelled,session.ownsForegroundSignIn(client,epoch:epoch),(rows.first?.id ?? "")==head else{return}
            if busy || acting || failed != nil || sheet != nil || authorAction != nil {continue}
            let checkedTicket=ticket
            do {let proof=try await client.updatesWaiting(head:head)
                if !Task.isCancelled,session.ownsForegroundSignIn(client,epoch:epoch),checkedTicket==ticket,!busy,!acting,sheet==nil,(rows.first?.id ?? "")==head {waiting=proof}
            } catch {
                guard !Task.isCancelled,session.ownsForegroundSignIn(client,epoch:epoch) else{return}
                if checkedTicket != ticket || busy || acting || sheet != nil || (rows.first?.id ?? "") != head{continue}
                let status=(error as? PulseAPIClient.Failure)?.status ?? 0
                if [404,410].contains(status),!head.isEmpty{
                    let hops=nearby(excluding:head)+[UpdateWindow(lane:lane)]
                    if place?.anchor==head{setPlace(nil)}
                    keepEntry([]);waiting=nil
                    load(hops[0],append:false,recovery:Array(hops.dropFirst()));return
                }else if [401,403,404,410].contains(status){
                    rows=[];next=nil;snapshot=nil;loaded=false;waiting=nil;keepEntry([]);failed=UpdateWindow(lane:lane);self.error="This reading window has changed.";return
                }
            }
        }
    }

    private func laneArticle(_ note: UpdateNote, textInset: CGFloat, mediaInset: CGFloat) -> some View {
        UpdateArticle(note: note, session: session, textInset: textInset, mediaInset: mediaInset,
                      lane: lane, snapshot: snapshot, kept: place?.anchor == note.id, enabled: !busy && !acting,
                      keep: { setPlace(UpdateWindow(lane: lane, snapshot: snapshot, anchor: note.id)) },
                      act: { signal, enabled in action(note, signal, enabled) },
                      open: { sheet = $0 }, onAuthor: { authorAction = $0 })
            .id(note.id)
    }

    // Account- and lane-scoped in-memory hints only, never stored as viewing history.
    private func nearby(excluding withheld:String?=nil)->[UpdateWindow]{
        guard !rows.isEmpty,lane != .forYou || snapshot != nil else{return []}
        let i=topVisible.flatMap{id in rows.firstIndex{$0.id==id}} ?? 0
        var ids=[UpdateWindow]()
        for j in [i,i+1,i-1,i+2] where rows.indices.contains(j) && rows[j].id != withheld{
            let w=UpdateWindow(lane:lane,snapshot:snapshot,anchor:rows[j].id)
            if !ids.contains(w){ids.append(w)}
            if ids.count==2{break}
        }
        return ids
    }
    private func load(_ window: UpdateWindow,append: Bool,recovery:[UpdateWindow]=[]) {
        guard !busy && !acting else {return}
        let id=UUID(),client=session.api,epoch=session.sessionGeneration
        guard session.ownsForegroundSignIn(client,epoch:epoch) else{return}
        ticket=id;busy=true;error=nil;failed=nil
        if !append{rows=[];next=nil;snapshot=nil;loaded=false;waiting=nil}
        job=Task { @MainActor in
            defer{if ticket==id {busy=false}}
            do {
                let page=try await client.updatesPage(window)
                guard !Task.isCancelled, ticket==id, session.ownsForegroundSignIn(client,epoch:epoch) else{return}
                var seen=Set(rows.map(\.id))
                rows=append ? rows+page.items.filter{seen.insert($0.id).inserted}:page.items
                next=page.continuation;snapshot=page.snapshot;loaded=true
                if !append {scrollTo=window.anchor ?? rows.first?.id}
            } catch {
                guard !Task.isCancelled,ticket==id,session.ownsForegroundSignIn(client,epoch:epoch) else{return}
                let status=(error as? PulseAPIClient.Failure)?.status ?? 0
                if [401,403,404,410].contains(status) || ((append || window.anchor != nil) && status==409) {
                    rows=[];next=nil;snapshot=nil;loaded=false
                    if place==window{setPlace(nil)}
                    keepEntry([])
                    if [404,409,410].contains(status),!append,window.anchor != nil,let fallback=recovery.first{
                        busy=false;load(fallback,append:false,recovery:Array(recovery.dropFirst()));return
                    }
                    self.error=(append || window.anchor != nil) ? "That reading window is no longer available. Open a fresh page." : "Updates isn’t available on this account or server."
                    failed=UpdateWindow(lane:lane)
                } else {self.error="Couldn’t refresh Updates. Try again.";failed=window}
            }
        }
    }
    private func undoFeedback(_ step:UpdateFeedback) {
        guard !busy && !acting else{return}
        let c=session.api,e=session.sessionGeneration,id=UUID()
        guard session.ownsForegroundSignIn(c,epoch:e) else{return}
        ticket=id;acting=true
        job=Task{@MainActor in
            do{
                if let sig=step.signal{try await c.markUpdate(step.id,signal:sig,enabled:step.restoreEnabled)}
                else{try await c.muteUpdateAuthor(step.id,enabled:false)}
                guard !Task.isCancelled,ticket==id,session.ownsForegroundSignIn(c,epoch:e) else{return}
                acting=false;undo=nil;load(UpdateWindow(lane:lane),append:false)
            }catch{if !Task.isCancelled,ticket==id,session.ownsForegroundSignIn(c,epoch:e){acting=false;self.error="Undo was not confirmed."}}
        }
    }
    private func applyAuthor(_ change:UpdateAuthorAction) {
        guard !busy && !acting else{return}
        let c=session.api,e=session.sessionGeneration,id=UUID()
        guard session.ownsForegroundSignIn(c,epoch:e) else{return}
        ticket=id;acting=true
        job=Task{@MainActor in
            do{
                if change.block {try await c.block(userId:change.author.id)} else {try await c.muteUpdateAuthor(change.author.id,enabled:true)}
                guard !Task.isCancelled,ticket==id,session.ownsForegroundSignIn(c,epoch:e) else{return}
                acting=false;setPlace(nil);load(UpdateWindow(lane:lane),append:false)
                undo=change.block ? nil : UpdateFeedback(id:change.author.id)
                self.error=change.block ? "Account blocked." : "Author muted in Updates."
            }catch{if !Task.isCancelled,ticket==id,session.ownsForegroundSignIn(c,epoch:e){acting=false;self.error="The account action was not confirmed."}}
        }
    }
    private func action(_ note: UpdateNote,_ signal: UpdateSignal,_ enabled: Bool){
        guard !busy && !acting else{return}
        let client=session.api,epoch=session.sessionGeneration,id=UUID()
        guard session.ownsForegroundSignIn(client,epoch:epoch) else{return}
        ticket=id;acting=true;error=nil
        job=Task { @MainActor in
            defer{if ticket==id{acting=false}}
            do {
                try await client.markUpdate(note.id,signal:signal,enabled:enabled)
                guard !Task.isCancelled,ticket==id,session.ownsForegroundSignIn(client,epoch:epoch) else{return}
                if signal == .notInterested || signal == .hide {
                    rows.removeAll{$0.id==note.id || $0.original?.id==note.id};undo=UpdateFeedback(id:note.id,signal:signal)
                    if place?.anchor==note.id{setPlace(nil)}
                    self.error=(signal == .hide) ? "Post hidden." : "Feedback saved."
                }
                else if lane == .saved,signal == .save,!enabled{
                    rows.removeAll{$0.id==note.id};undo=UpdateFeedback(id:note.id,signal:.save,restoreEnabled:true)
                    if place?.anchor==note.id{setPlace(nil)};self.error="Removed from saved updates."
                }else if let index=rows.firstIndex(where:{$0.id==note.id}) {
                    undo=nil
                    if signal == .nod {rows[index].nodded=enabled} else {rows[index].saved=enabled}
                }
            } catch {
                guard !Task.isCancelled,ticket==id,session.ownsForegroundSignIn(client,epoch:epoch) else{return}
                if [401,403,404,410].contains((error as? PulseAPIClient.Failure)?.status ?? 0){
                    rows=[];next=nil;snapshot=nil;loaded=false;failed=UpdateWindow(lane:lane)
                }
                self.error="Couldn’t confirm that action. Refresh to check."
            }
        }
    }
}
private func updatesDate(_ value:String) -> Date? {
    if let fractional=try? Date.ISO8601FormatStyle(includingFractionalSeconds:true).parse(value){return fractional}
    return try? Date.ISO8601FormatStyle().parse(value)
}
private enum PostmarkInk {
    static func copper(_ scheme:ColorScheme)->Color {scheme == .dark ? Color(red:0.85,green:0.63,blue:0.49) : Color(red:0.55,green:0.28,blue:0.16)}
}
private struct UpdateFold:View {
    let active:Bool
    @Environment(\.colorScheme) private var scheme
    var body:some View{
        Canvas{ctx,size in let s=size.width; let c=active ? PostmarkInk.copper(scheme) : Color.secondary.opacity(0.48)
            var p=Path();p.move(to:.zero);p.addLine(to:CGPoint(x:s*0.22,y:0));p.addLine(to:CGPoint(x:s,y:s*0.79));p.addLine(to:CGPoint(x:s,y:s))
            p.addLine(to:CGPoint(x:s*0.9,y:s*0.79));p.addLine(to:CGPoint(x:s*0.52,y:s*0.79))
            p.addQuadCurve(to:CGPoint(x:s*0.22,y:s*0.52),control:CGPoint(x:s*0.22,y:s*0.79));p.addLine(to:CGPoint(x:s*0.22,y:0))
            if active{ctx.fill(p,with:.color(c.opacity(0.32)))};ctx.stroke(p,with:.color(c),lineWidth:0.8)
        }.frame(width:15,height:15).accessibilityHidden(true)
    }
}
private struct UpdateArticle: View {
    let note: UpdateNote
    @ObservedObject var session: PulseSession
    let textInset,mediaInset:CGFloat
    @Environment(\.colorScheme) private var scheme
    let lane:UpdateLane,snapshot:String?;var library:Bool{lane == .saved}
    let kept,enabled:Bool
    let keep: () -> Void
    let act: (UpdateSignal,Bool) -> Void
    let open: (UpdateSheet) -> Void
    let onAuthor:(UpdateAuthorAction)->Void
    @State private var expanded = false
    var body: some View {
        VStack(alignment:.leading,spacing:5){
            VStack(alignment:.leading,spacing:4){
            Divider()
            if kept {Text("Saved reading position").font(.caption).foregroundStyle(.secondary)}
            if note.kind == "repost" {Text("\(note.author.name) reposted").font(.caption).foregroundStyle(.secondary)}
            HStack {
                let author=(note.kind=="repost" ? note.original?.author:nil) ?? note.author
                UpdateAvatar(session:session,author:author);Text(author.name).fontWeight(.bold)
                Spacer()
                let authorDate=note.kind == "repost" ? note.original?.createdAt : note.createdAt
                let audience=note.kind == "repost" ? note.original?.audience : note.audience
                if let authorDate,let date=updatesDate(authorDate){Text(date,style:.relative).font(.caption).foregroundStyle(.secondary)}
                if let audience{Text(audience=="public" ? "Public" : "Connections").font(.caption).foregroundStyle(.secondary)}
                Menu {
                    Button("Keep my place",systemImage:"bookmark"){keep()}
                    Button(note.saved ? "Unsave" : "Save privately"){act(.save,!note.saved)}
                    if !library{Button("Hide post"){act(.hide,true)}}
                    if note.kind=="repost",note.author.id != author.id,note.author.id != session.api.userId{
                        Button("Following options · "+note.author.name+" (reposted)"){open(.follow(UpdateFollowTarget(postId:note.id,authorId:note.author.id,role:"reposter")))}
                    }
                    if author.id != session.api.userId {
                        Button("Following options · "+author.name){open(.follow(UpdateFollowTarget(postId:note.id,authorId:author.id,role:"author")))}
                        if !library{Button("Mute "+author.name){onAuthor(UpdateAuthorAction(author:author,block:false))}}
                        Button("Block "+author.name){onAuthor(UpdateAuthorAction(author:author,block:true))}
                    }
                    if note.author.id==session.api.userId{Button(note.kind=="repost" ? "Manage your repost" : "Manage your update"){
                        open(.owner(UpdateOwnerTarget(id:note.id,kind:note.kind,isPublic:note.audience=="public")))
                    }}
                    if note.author.id != session.api.userId {Button("Report update"){open(.report(note.id,session.sessionGeneration))}}
                    if !library{Button("Not interested"){act(.notInterested,true)}}
                } label:{Image(systemName:"ellipsis").font(.footnote).frame(minWidth:44,minHeight:44)}.disabled(!enabled).accessibilityLabel("More update actions")
                UpdateFold(active:note.nodded)
            }
            }.padding(.horizontal,textInset)
            let media = note.kind=="repost" ? note.original?.media ?? [] : note.media
            if !media.isEmpty {UpdateImages(session:session,items:media).padding(.horizontal,mediaInset)}
            VStack(alignment:.leading,spacing:4) {
            let bodyText = note.kind == "repost" ? note.original?.body ?? "" : note.body
            if !bodyText.isEmpty {
                if !expanded && bodyText.count>220 {
                    Text(String(bodyText.prefix(220))+"…");Button("Read more"){expanded=true}.font(.footnote)
                } else {Text(bodyText);if expanded{Button("Show less"){expanded=false}.font(.footnote)}}
            }
            if note.kind=="quote" {
                if let o=note.original {VStack(alignment:.leading,spacing:3){
                    Text(o.author.name).fontWeight(.bold)
                    if !o.body.isEmpty{Text(o.body+(o.truncated==true ? "…" : ""))}
                    Button("Open original"){open(.quote(UpdateQuoteTarget(quote:note.id,original:o.id,saved:library),session.sessionGeneration))}.disabled(!enabled)
                }.padding(.leading,10)}
                else {Text("Original unavailable").foregroundStyle(.secondary)}
            }
            HStack(spacing:18) {
                let root=note.kind=="repost" ? note.original?.id : note.id
                if library,note.saved,note.kind=="reply",let parent=note.parentId{
                    let target=UpdateSavedReplyTarget(root:parent,reply:note.id)
                    if target.valid{Button("View conversation"){open(.savedReply(target,session.sessionGeneration))}.disabled(!enabled)}
                }
                if let root,note.kind != "reply" {
                    Button{open(.discussion(root))}label:{Label("Replies",systemImage:"text.bubble").frame(minHeight:44)}.disabled(!enabled)
                    if note.kind != "quote" {Menu{
                        Button("Repost"){open(.compose(UpdateTarget(kind:.repost,post:root)))}
                        Button("Quote"){open(.compose(UpdateTarget(kind:.quote,post:root)))}
                    }label:{Label("Repost",systemImage:"arrowshape.turn.up.right").frame(minHeight:44)}.disabled(!enabled)}
                }
                Button {act(.nod,!note.nodded)} label:{
                    HStack(spacing:5){Text(note.nodded ? "Nodded" : "Nod")
                        Canvas{ctx,size in let s=size.width;var p=Path();p.move(to:CGPoint(x:s*0.09,y:s*0.46))
                            p.addQuadCurve(to:CGPoint(x:s*0.47,y:s*0.66),control:CGPoint(x:s*0.34,y:s*0.44))
                            p.addLine(to:CGPoint(x:s*0.91,y:s*0.16));p.move(to:CGPoint(x:s*0.22,y:s*0.82));p.addLine(to:CGPoint(x:s*0.6,y:s*0.82))
                            ctx.stroke(p,with:.foreground,lineWidth:1.2)}.frame(width:14,height:14)
                    }.foregroundStyle(note.nodded ? PostmarkInk.copper(scheme) : Color.secondary).frame(minHeight:44)
                }.disabled(!enabled).accessibilityValue(note.nodded ? "Privately nodded" : "Not nodded")
            }.buttonStyle(.plain).font(.footnote).foregroundStyle(.secondary)
            if let target=note.followedTarget(lane:lane,snapshot:snapshot),let reply=note.followedReply {
                Button{open(.followedReply(target,session.sessionGeneration))}label:{HStack(alignment:.top,spacing:6){Image(systemName:"arrow.turn.down.right").foregroundStyle(.secondary).accessibilityHidden(true)
                    VStack(alignment:.leading,spacing:3){HStack(spacing:4){Text(reply.name).fontWeight(.bold);Text("replied").foregroundStyle(.secondary)}
                        Text((reply.body.isEmpty && reply.mediaCount>0 ? "Media reply" : reply.body)+(reply.hasMoreText==true ? "…" : ""))}
                }.font(.subheadline).frame(maxWidth:.infinity,minHeight:44,alignment:.leading).contentShape(Rectangle())}
                .buttonStyle(.plain).disabled(!enabled).accessibilityHint("Opens this reply from someone you follow.")
            }
            }.padding(.horizontal,textInset)
        }.padding(.vertical,5).frame(maxWidth:.infinity,alignment:.leading)
    }
}
struct UpdateImages: View {
    @ObservedObject var session: PulseSession
    let items:[UpdateAttachment]
    @State private var selectedID:String?
    @State private var retry=0
    @State private var failed=false
    @State private var image: UIImage?
    @State private var imageID: String?
    @State private var playing:UpdateAttachment?
    var body: some View {
        let index=items.firstIndex(where:{$0.id==selectedID}) ?? 0
        if items.indices.contains(index){
        let m=items[index]
        VStack(alignment:.leading,spacing:4){
            if imageID==session.sessionGeneration.uuidString+":"+m.id, let image{
                Image(uiImage:image).resizable().scaledToFit()
                    .frame(maxWidth:.infinity).clipShape(RoundedRectangle(cornerRadius:8)).accessibilityLabel(m.description.isEmpty ? "Update media" : m.description)
            }
            else if failed {Button("Picture unavailable · Retry"){retry+=1}}
            else{ProgressView().accessibilityLabel("Loading picture")}
            if m.mime=="video/mp4"{Button("Play video",systemImage:"play.fill"){playing=m}.font(.subheadline)}
            if items.count>1 {HStack(spacing:9){Spacer();Button("Previous"){if items.indices.contains(index-1){selectedID=items[index-1].id}}.disabled(index==0)
                Text(String(format:"%02d / %02d",index+1,items.count)).monospacedDigit().padding(.horizontal,7).padding(.vertical,3)
                    .background(.secondary.opacity(0.15),in:RoundedRectangle(cornerRadius:5))
                Button("Next"){if items.indices.contains(index+1){selectedID=items[index+1].id}}.disabled(index+1>=items.count)}.font(.caption).frame(minHeight:44)}
        }.sheet(item:$playing){chosen in
            if items.contains(where:{$0.id==chosen.id && $0.mime=="video/mp4"}){
                UpdateMovieSheet(session:session,id:chosen.id).id(session.sessionGeneration.uuidString+":"+chosen.id)
            }
        }.onChange(of:items.map(\.id)){_,ids in if let p=playing,!ids.contains(p.id){playing=nil} }
        .onChange(of:session.sessionGeneration){_,_ in playing=nil;image=nil;imageID=nil}
        .task(id:"\(session.sessionGeneration):\(m.id):\(retry)") {
            let client=session.api,epoch=session.sessionGeneration
            selectedID=m.id;image=nil;imageID=nil;failed=false
            do {
                let data=try await client.updatePicture(m)
                let thumb=await Task.detached(priority:.utility){ () -> CGImage? in
                    guard let source=CGImageSourceCreateWithData(data as CFData,nil) else{return nil}
                    let opts=[kCGImageSourceCreateThumbnailFromImageAlways:true,kCGImageSourceThumbnailMaxPixelSize:1500,kCGImageSourceCreateThumbnailWithTransform:true] as CFDictionary
                    return CGImageSourceCreateThumbnailAtIndex(source,0,opts)
                }.value
                guard !Task.isCancelled,session.ownsForegroundSignIn(client,epoch:epoch) else{return}
                if let thumb{image=UIImage(cgImage:thumb);imageID=epoch.uuidString+":"+m.id}else{failed=true}
            } catch {if !Task.isCancelled,session.ownsForegroundSignIn(client,epoch:epoch){failed=true}}
        }
        }
    }
}
private struct UpdateMovieSheet:View{
    @ObservedObject var session:PulseSession
    let id:String
    @Environment(\.dismiss) private var dismiss
    @StateObject private var audio=StoryAudioPrivacy()
    @State private var paused=false
    @State private var revoked=false
    var body:some View{
        NavigationStack{
            Group {
                if revoked{Text("This video is no longer available.")}
                else{StoryVideoStage(storyID:"updates:"+id,paused:paused,soundtrack:nil,videoSticker:nil,videoFilter:nil,
                     audioPrivacy:audio,allowsExternalPlayback:false,load:{
                        let c=session.api,e=session.sessionGeneration
                        guard session.ownsForegroundSignIn(c,epoch:e) else{throw CancellationError()}
                        let file=try await c.updateMovieFile(id)
                        guard !Task.isCancelled,!revoked,session.ownsForegroundSignIn(c,epoch:e) else{try? FileManager.default.removeItem(at:file);throw CancellationError()}
                        return file
                     },onProgress:{_,_ in},onFinish:{dismiss()}).accessibilityLabel("Video update")}
            }.navigationTitle("Video").navigationBarTitleDisplayMode(.inline).toolbar{
                ToolbarItem(placement:.cancellationAction){Button("Close"){dismiss()}}
                ToolbarItem(placement:.primaryAction){Button(paused ? "Resume" : "Pause"){paused.toggle()}.disabled(revoked)}
            }.modifier(StoryAudioProtection(privacy:audio))
        }.task(id:id){
            let c=session.api,e=session.sessionGeneration
            while !Task.isCancelled && !revoked {
                do{try await Task.sleep(nanoseconds:10_000_000_000);try Task.checkCancellation()
                    guard session.ownsForegroundSignIn(c,epoch:e) else{revoked=true;return}
                    try await c.reviewUpdateMovie(id)
                }catch{if !Task.isCancelled{revoked=true};return}
            }
        }
    }
}
private struct UpdateChosenFile:Identifiable,Sendable {let url:URL;let id=UUID().uuidString}
private func readUpdateSelection(_ file:URL)throws->(Data,String) {
    let bad=PulseAPIClient.Failure(kind:.validation,message:"Choose a JPEG, PNG or MP4 file up to 10 MiB.")
    guard file.isFileURL else{throw bad}
    let access=file.startAccessingSecurityScopedResource();defer{if access{file.stopAccessingSecurityScopedResource()}}
    let f=try FileHandle(forReadingFrom:file);defer{try? f.close()}
    var data=Data()
    while let part=try f.read(upToCount:32*1024),!part.isEmpty {try Task.checkCancellation();guard part.count+data.count<=10*1024*1024 else{throw bad};data.append(part)}
    guard data.count>=12 else{throw bad}
    if data.starts(with:[0xff,0xd8,0xff]){return (data,"image/jpeg")}
    if data.starts(with:[0x89,0x50,0x4e,0x47,0x0d,0x0a,0x1a,0x0a]){return(data,"image/png")}
    if Array(data[4..<8])==Array("ftyp".utf8){return(data,"video/mp4")}
    throw bad
}
private struct UpdateTextComposer: View {
    let target:UpdateTarget
    @ObservedObject var session:PulseSession
    let onPosted:()->Void
    @Environment(\.dismiss) var dismiss
    @State private var bodyText=""
    @State private var audience="connections"
    @State private var key=UUID().uuidString
    @State private var frozen=false
    @State private var busy=false
    @State private var problem:String?
    @State private var submission:Task<Void,Never>?
    @Environment(\.scenePhase) private var phase
    @State private var selecting=false
    @State private var draftRevision:Int64?
    @State private var draftLanguage:String?
    @State private var draftTopics:[String]=[]
    @State private var missing:Set<String>=[]
    @State private var confirmRestore=false
    @State private var editingLabels=false
    @State private var confirmClose=false
    @State private var savedCopyVisit:UpdateSavedCopyVisit?
    @State private var savedEditor:UpdateDraftData?
    private var editor:UpdateDraftData{UpdateDraftData(body:bodyText,audience:audience,language:draftLanguage,media:attachments,topics:draftTopics)}
    private var dirty:Bool{!queue.isEmpty || editor != (savedEditor ?? UpdateDraftData(body:"",audience:"connections",media:[],topics:[]))}
    @State private var receiptKey:String?
    @State private var receiptState:UpdateSendState?
    @State private var receiptNote:String?
    @State private var journalReady=false
    @State private var probe=UUID()
    @State private var confirmCancelSend=false
    @State private var attachments:[UpdateAttachmentInput]=[]
    @State private var queue:[UpdateChosenFile]=[]
    @State private var stageFailed=false
    @State private var retry=UUID()
    var body:some View{
        NavigationStack {Form{
            if let receiptNote{Section("Publication receipt"){
                Text(receiptNote);Button("Check send status"){probe=UUID()}
                if receiptKey != nil,receiptState == .committed || receiptState == .cancelled {Button("Acknowledge receipt"){resolveReceipt()}}
                if receiptKey != nil,receiptState == .notObserved {Button("Cancel pending send",role:.destructive){confirmCancelSend=true}}
            }}
            if target.kind != .repost {TextField("What would you like to share?",text:$bodyText,axis:.vertical).lineLimit(3...10).disabled(frozen)}
            if target.kind == .post {
                Button("Load saved draft"){if dirty{confirmRestore=true}else{readDraft()}}
                    .disabled(frozen || busy || !queue.isEmpty)
                Button("Save draft",action:saveDraft).disabled(frozen || busy || !queue.isEmpty || attachments.contains(where:{missing.contains($0.id)}))
                Button("Manage saved copy"){savedCopyVisit=UpdateSavedCopyVisit(epoch:session.sessionGeneration)}
                    .disabled(frozen || busy || !queue.isEmpty || !journalReady || receiptKey != nil)
            }
            if target.kind != .repost{
                Button("Add photos or video",systemImage:"photo.on.rectangle"){selecting=true}.disabled(frozen || attachments.count>=8 || !queue.isEmpty)
                ForEach(attachments){item in
                    VStack(alignment:.leading){
                        let index=attachments.firstIndex(where:{$0.id==item.id}) ?? 0
                        if missing.contains(item.id){Text("Unavailable attachment").foregroundStyle(.red)}
                        TextField("Description for attachment "+String(index+1),text:Binding(get:{attachments.first(where:{$0.id==item.id})?.description ?? ""},
                            set:{v in if v.unicodeScalars.count<=1000,let i=attachments.firstIndex(where:{$0.id==item.id}){attachments[i].description=v}})).disabled(frozen)
                        HStack{Button("Remove"){attachments.removeAll{$0.id==item.id}}.disabled(frozen)
                            if index>0{Button("Move earlier"){if let i=attachments.firstIndex(where:{$0.id==item.id}),i>0{attachments.swapAt(i,i-1)}}.disabled(frozen)}}
                    }
                }
                if !queue.isEmpty{Text(stageFailed ? "Upload paused." : "Uploading · "+String(queue.count)+" remaining")
                    if stageFailed{Button("Retry attachment"){stageFailed=false;retry=UUID()}
                        Button("Remove attachment"){queue.removeFirst();stageFailed=false;retry=UUID();problem=nil}}}
            }
            if target.kind != .repost{
                Button(draftLanguage==nil && draftTopics.isEmpty ? "Add language or topics" :
                        "Post labels · "+(draftLanguage ?? "No language")+" · "+String(draftTopics.count)+" topics"){editingLabels=true}
                    .disabled(frozen || busy || !queue.isEmpty)
            }
            Picker("Audience",selection:$audience){Text("Connections").tag("connections");Text("Public").tag("public")}.disabled(frozen)
            if let problem{Text(problem)}
        }.navigationTitle(target.title).toolbar{
            ToolbarItem(placement:.cancellationAction){Button("Close"){if dirty{confirmClose=true}else{dismiss()}}.disabled(busy)}
            ToolbarItem(placement:.confirmationAction){Button(frozen ? "Retry" : (target.kind == .repost ? "Repost" : "Post"),action:submit).disabled(busy || !journalReady || (receiptKey != nil && (receiptKey != key || receiptState == .committed || receiptState == .cancelled)) || !queue.isEmpty || attachments.contains(where:{missing.contains($0.id)}) || (target.kind != .repost && attachments.isEmpty && bodyText.trimmingCharacters(in:.whitespacesAndNewlines).isEmpty) || bodyText.unicodeScalars.count>5000)}
        }}.disabled(busy).interactiveDismissDisabled(busy || dirty).privacySensitive()
        .sheet(isPresented:$editingLabels){UpdatesPostLabelsView(session:session,language:draftLanguage,topics:draftTopics){lang,topics in
            draftLanguage=lang;draftTopics=topics
        }}
        .sheet(item:$savedCopyVisit){visit in
            UpdatesSavedCopyReviewView(session:session,visit:visit,onAbsent:{confirmed in
                guard session.ownsForegroundSignIn(session.api,epoch:visit.epoch) else{return}
                savedCopyVisit=nil;draftRevision=nil;savedEditor=nil
                problem=confirmed ? "The reviewed saved copy is gone. Your current editor is unchanged." : "No saved draft. Your current editor is unchanged."
            })
        }.onChange(of:phase){_,state in if state != .active{savedCopyVisit=nil}}
        .confirmationDialog("Leave the editor?",isPresented:$confirmClose,titleVisibility:.visible){
            Button("Discard unsaved changes",role:.destructive){dismiss()};Button("Keep editing",role:.cancel){}
        }message:{Text("Unsaved text, labels and attachment changes will be discarded. Closing does not cancel a send already submitted.")}
        .opacity(phase == .active ? 1 : 0).onDisappear{submission?.cancel()}
        .task(id:probe.uuidString+(phase == .active ? "-active":"-idle")){await checkPriorReceipt()}
        .confirmationDialog("Cancel the unconfirmed send?",isPresented:$confirmCancelSend,titleVisibility:.visible){
            Button("Cancel pending send",role:.destructive){resolveReceipt(cancel:true)};Button("Keep receipt",role:.cancel){}
        }message:{Text("If the server already published it, the post stays. Otherwise this prevents that send from publishing later.")}
        .alert("Replace your current editor?",isPresented:$confirmRestore){
            Button("Keep editing",role:.cancel){}
            Button("Load saved draft",action:readDraft)
        }message:{Text("Unsaved changes are replaced only after the saved draft is retrieved.")}
        .fileImporter(isPresented:$selecting,allowedContentTypes:[.jpeg,.png,.mpeg4Movie],allowsMultipleSelection:true){ result in
            guard case .success(let urls)=result else{return}
            guard !frozen,queue.isEmpty,urls.count<=8-attachments.count else{problem="Choose up to eight attachments.";return}
            queue=urls.map{UpdateChosenFile(url:$0)};stageFailed=false;problem=nil
        }.task(id:(queue.first?.id ?? "")+retry.uuidString+(phase == .active ? "active":"inactive")){
            guard phase == .active,!stageFailed,let chosen=queue.first else{return}
            let c=session.api,e=session.sessionGeneration
            guard session.ownsForegroundSignIn(c,epoch:e) else{return}
            do{
                let (bytes,mime)=try await Task.detached(priority:.utility){try readUpdateSelection(chosen.url)}.value
                try Task.checkCancellation()
                guard session.ownsForegroundSignIn(c,epoch:e) else{return}
                let id=try await c.uploadUpdateAttachment(bytes:bytes,mime:mime,key:chosen.id)
                guard !Task.isCancelled,session.ownsForegroundSignIn(c,epoch:e),queue.first?.id==chosen.id else{return}
                if !attachments.contains(where:{$0.id==id}){attachments.append(UpdateAttachmentInput(id:id))}
                queue.removeFirst();problem=nil
            }catch{if !Task.isCancelled{stageFailed=true;problem="Attachment wasn’t confirmed. Retry uses the same upload identity, or remove it."}}
        }
    }
    private func readDraft(){
        let c=session.api,e=session.sessionGeneration
        guard !busy,!frozen,queue.isEmpty,session.ownsForegroundSignIn(c,epoch:e) else{return}
        busy=true
        submission=Task{@MainActor in defer{busy=false}
            do{
                let r=try await c.readUpdateDraft()
                guard !Task.isCancelled,session.ownsForegroundSignIn(c,epoch:e) else{return}
                guard let d=r.draft else{draftRevision=nil;savedEditor=nil;problem="No saved draft. Your editor is unchanged.";return}
                bodyText=d.body;audience=d.audience.isEmpty ? "connections" : d.audience;attachments=d.media ?? []
                draftRevision=r.revision;draftLanguage=d.language?.isEmpty == false ? d.language:nil;draftTopics=d.topics ?? [];missing=Set(r.unavailableMediaIds)
                savedEditor=UpdateDraftData(body:d.body,audience:d.audience.isEmpty ? "connections":d.audience,language:draftLanguage,media:d.media ?? [],topics:draftTopics)
                problem=missing.isEmpty ? "Saved draft restored." : "Remove or replace unavailable attachments before saving or publishing."
            }catch{if !Task.isCancelled{problem="Draft unavailable. Your editor is unchanged."}}
        }
    }
    private func saveDraft(){
        let c=session.api,e=session.sessionGeneration
        guard !busy,!frozen,queue.isEmpty,session.ownsForegroundSignIn(c,epoch:e) else{return}
        let v=UpdateDraftData(body:bodyText,audience:audience,language:draftLanguage,media:attachments,topics:draftTopics)
        busy=true
        submission=Task{@MainActor in defer{busy=false}
            do{
                let r=try await c.readUpdateDraft()
                guard !Task.isCancelled,session.ownsForegroundSignIn(c,epoch:e) else{return}
                if (draftRevision==nil && r.draft != nil) || (draftRevision != nil && r.revision != draftRevision) {
                    problem="Another saved draft exists or changed. Your editor wasn’t overwritten. Load its latest version to replace these edits.";return
                }
                let saved=try await c.writeUpdateDraft(expected:r.revision,data:v)
                guard !Task.isCancelled,session.ownsForegroundSignIn(c,epoch:e) else{return}
                draftRevision=saved.revision;savedEditor=v;missing=[];problem="Draft saved."
            }catch{if !Task.isCancelled{
                let f=error as? PulseAPIClient.Failure
                problem=f?.status==400 && f?.message?.contains("available interest categories")==true ?
                    "A post topic is no longer available. Remove or replace it in Post labels. Your saved draft is unchanged." :
                    "Draft wasn’t confirmed. Your local edits are still here."
            }}
        }
    }
    @MainActor private func checkPriorReceipt()async{
        let c=session.api,e=session.sessionGeneration
        guard phase == .active,session.ownsForegroundSignIn(c,epoch:e) else{return}
        journalReady=false
        do{
            let prior=try await UpdatePublicationJournal.shared.pending(owner:c.userId,gateway:c.baseURL)
            guard !Task.isCancelled,session.ownsForegroundSignIn(c,epoch:e) else{return}
            receiptKey=prior;receiptState=nil;receiptNote=nil
            if let prior{
                if prior != key{frozen=false}
                do{
                    let value=try await c.updatePublicationStatus(key:prior)
                    guard !Task.isCancelled,session.ownsForegroundSignIn(c,epoch:e) else{return}
                    receiptState=value
                    switch value{case .committed:receiptNote="The server recorded your earlier publication."
                    case .cancelled:receiptNote="Your earlier send was cancelled before publication."
                    case .notObserved:receiptNote="The server hasn’t seen this send yet. Check again or cancel it safely."}
                }catch{
                    guard !Task.isCancelled,session.ownsForegroundSignIn(c,epoch:e) else{return}
                    receiptNote="The server couldn’t confirm your earlier publication."
                }
            }
            journalReady=true
        }catch{
            guard !Task.isCancelled,session.ownsForegroundSignIn(c,epoch:e) else{return}
            receiptNote="The device’s send receipt couldn’t be read. Nothing new has been submitted."
        }
    }
    private func resolveReceipt(cancel:Bool=false){
        let c=session.api,e=session.sessionGeneration
        guard !busy,let prior=receiptKey,receiptState != nil,cancel==(receiptState == .notObserved),session.ownsForegroundSignIn(c,epoch:e) else{return}
        busy=true;submission=Task{@MainActor in defer{busy=false}
            do{
                let state=try await c.updatePublicationStatus(key:prior,cancel:cancel)
                guard !Task.isCancelled,session.ownsForegroundSignIn(c,epoch:e) else{return}
                guard state != .notObserved else{receiptNote="The server hasn’t settled that send yet.";return}
                if state == .committed,receiptState != .committed{receiptState=state;receiptNote="Your earlier publication was recorded before cancellation. It has not been deleted.";return}
                try await UpdatePublicationJournal.shared.clear(owner:c.userId,gateway:c.baseURL,key:prior)
                guard !Task.isCancelled,session.ownsForegroundSignIn(c,epoch:e) else{return}
                receiptKey=nil;receiptState=nil;receiptNote=nil;journalReady=true
                if state == .committed,prior==key{onPosted()}else{
                    if prior==key{key=UUID().uuidString;frozen=false}
                    problem=state == .committed ? "Earlier publication confirmed. This editor hasn’t posted anything." : "The server confirmed cancellation. Nothing new was posted."
                }
            }catch{if !Task.isCancelled,session.ownsForegroundSignIn(c,epoch:e){receiptNote="The receipt could not be resolved. Nothing new was sent."}}
        }
    }
    private func submit(){
        let client=session.api,epoch=session.sessionGeneration
        guard !busy,journalReady,(receiptKey==nil || (receiptKey==key && receiptState != .committed && receiptState != .cancelled)),session.ownsForegroundSignIn(client,epoch:epoch) else{return}
        frozen=true;busy=true
        submission=Task{@MainActor in defer{busy=false}
            do{_ = try await client.publishTextUpdate(clientId:key,body:bodyText,audience:audience,target:target,media:attachments,draft:UpdateDraftSettings(revision:draftRevision,language:draftLanguage,topics:draftTopics),stillAuthorized:{session.ownsForegroundSignIn(client,epoch:epoch)})
                guard !Task.isCancelled,session.ownsForegroundSignIn(client,epoch:epoch) else{return};onPosted()
            }catch{if !Task.isCancelled {
                let f=error as? PulseAPIClient.Failure
                if f?.status == 409,f?.message?.contains("Draft changed")==true{problem="Draft changed on another device. Cancel the unconfirmed send before revising it; your edits are intact."}
                else if f?.status==400,f?.message?.contains("available interest categories")==true{problem="A post topic is no longer available. Cancel the unconfirmed send, then remove or replace it in Post labels."}
                else if target.kind == .reply,f?.status==404{problem="This discussion is unavailable. Check your send receipt before trying again."}
                else{problem="Publication wasn’t confirmed. Retry sends the same update."};probe=UUID()
            }}
        }
    }
}

private struct UpdateAvatar: View {
    @ObservedObject var session: PulseSession
    let author: UpdateAuthor
    @State private var photo: UIImage?
    @State private var photoKey: String?
    private var mediaKey:String{session.sessionGeneration.uuidString+":"+author.id+":"+(author.avatar ?? "")}
    var body: some View {
        ZStack {
            Circle().fill(.secondary.opacity(0.18))
            if let photo,photoKey==mediaKey { Image(uiImage:photo).resizable().scaledToFill() }
            else { Text(String(author.name.prefix(1)).uppercased()).font(.system(size:9)) }
        }.frame(width:18,height:18).clipShape(Circle()).accessibilityHidden(true)
        .task(id:mediaKey){
            photo=nil;photoKey=nil
            let client=session.api,epoch=session.sessionGeneration
            guard let path=author.avatar,session.ownsForegroundSignIn(client,epoch:epoch),
                  let data=try? await client.downloadReviewedProfileAvatar(subject:author.id,rawAsset:path),
                  !Task.isCancelled,session.ownsForegroundSignIn(client,epoch:epoch),
                  let source=CGImageSourceCreateWithData(data as CFData,nil) else{return}
            let opts=[kCGImageSourceCreateThumbnailFromImageAlways:true,kCGImageSourceThumbnailMaxPixelSize:80,kCGImageSourceCreateThumbnailWithTransform:true] as CFDictionary
            if let cg=CGImageSourceCreateThumbnailAtIndex(source,0,opts) {photo=UIImage(cgImage:cg);photoKey=mediaKey}
        }
    }
}
private enum UpdateReplyTool:Identifiable{
    case write,manage(UpdateOwnerTarget),report(String,UUID)
    var id:String{switch self{case .write:return "write";case .manage(let target):return "owner:"+target.id;case .report(let id,let epoch):return "report:"+id+":"+epoch.uuidString}}
}
private struct UpdateDiscussionSheet:View{
    @ObservedObject var session:PulseSession
    let root:String,onEdited:()->Void
    @Environment(\.scenePhase) private var phase
    @State private var tool:UpdateReplyTool?
    @State private var headAfterSend=false
    @State private var reportReceived=false
    @State private var saveNotice:String?
    @State private var clipped=false
    @Environment(\.dismiss) var dismiss
    @State private var order=UpdateReplyOrder.latest
    @State private var history:[String]=[]
    @State private var refresh=UUID()
    @State private var result:UpdateThreadPage?
    @State private var message:String?
    @State private var busy=true
    private var cursor:String{history.last ?? ""}
    private var readable:Bool{phase == .active && session.ownsForegroundSignIn(session.api,epoch:session.sessionGeneration) && tool==nil}
    private var key:String{root+":"+order.rawValue+":"+cursor+":"+refresh.uuidString+":"+session.sessionGeneration.uuidString+(readable ? ":read" : ":covered")}
    private var verifiedPage:UpdateThreadPage?{
        guard readable,let p=result,p.viewerId==session.api.userId,p.rootId==root,p.order==order.rawValue,p.requestedCursor==cursor,
              session.ownsForegroundSignIn(session.api,epoch:session.sessionGeneration) else{return nil}
        return p
    }
    private func clear(){result=nil;message=nil;busy=true}
    private func first(afterSend:Bool=false){clear();clipped=false;headAfterSend=afterSend;reportReceived=false;history=[];refresh=UUID()}
    private func open(_ child:UpdateReplyTool){guard verifiedPage != nil else{return};clear();reportReceived=false;tool=child}
    var body:some View{NavigationStack{List{
        Picker("Reply order",selection:Binding(get:{order},set:{value in if order != value{order=value;first()}})){
            ForEach(UpdateReplyOrder.allCases){o in Text(o.label).tag(o)}
        }.pickerStyle(.segmented)
        if let saveNotice{Text(saveNotice).font(.footnote)}
        if reportReceived{Text("Reply report received.").font(.footnote)}
        if headAfterSend{Text(verifiedPage==nil ? "Reply published." : "Reply published. Showing a fresh "+order.label+" page.").font(.footnote)}
        if order == .relevant{Text("Thread author first, then people you follow, then your replies. Newest first in each group.").font(.footnote).foregroundStyle(.secondary)}
        if busy{ProgressView().accessibilityLabel("Loading replies")}
        if let message{Text(message);Button("Open first page"){first()}}
        if let page=verifiedPage {
            Section{Text("In reply to "+page.parent.author.name).fontWeight(.semibold)
                if !page.parent.body.isEmpty{Text(page.parent.body+(page.parent.hasMore ? "…" : "")).font(.subheadline)}
            }
            if page.items.isEmpty{Text("No replies you can see on this page.")}
            ForEach(page.items){note in VStack(alignment:.leading){
                HStack{UpdateAvatar(session:session,author:note.author);Text(note.author.name).fontWeight(.bold)}
                if !note.body.isEmpty{Text(note.body)}
                if !note.media.isEmpty{UpdateImages(session:session,items:note.media)}
                ReplyLibraryControl(session:session,target:UpdateSavedReplyTarget(root:root,reply:note.id),epoch:session.sessionGeneration,saved:note.saved){status in
                    saveNotice=status;clear();refresh=UUID()
                }
                if note.author.id==session.api.userId{Button("Manage your reply"){open(.manage(UpdateOwnerTarget(id:note.id,kind:note.kind,isPublic:note.audience=="public")))}}
                else{Button("Report reply"){open(.report(note.id,session.sessionGeneration))}}
            }}
        }
        HStack{
            if history.count>1 || (!history.isEmpty && !clipped){Button("Previous"){clear();headAfterSend=false;reportReceived=false;history.removeLast()}.buttonStyle(.borderless)}
            else if clipped{Button("First page"){first()}.buttonStyle(.borderless)}
            Spacer();Button("Refresh"){clear();refresh=UUID()}.buttonStyle(.borderless);Spacer()
            if let next=verifiedPage?.next{Button("Next"){clear();headAfterSend=false;reportReceived=false;history.append(next)
                if history.count>32{history.removeFirst();clipped=true}}.buttonStyle(.borderless)}
        }.disabled(busy)
    }.navigationTitle("Replies").toolbar{
        ToolbarItem(placement:.cancellationAction){Button("Close"){dismiss()}}
        ToolbarItem(placement:.confirmationAction){Button("Reply"){open(.write)}.disabled(verifiedPage==nil)}
    }}.privacySensitive().opacity(phase == .active && session.isForeground ? 1 : 0)
    .sheet(item:$tool){child in
        switch child {
        case .write:UpdateTextComposer(target:UpdateTarget(kind:.reply,post:root),session:session,onPosted:{
            first(afterSend:true);tool=nil
        })
        case .report(let id,let epoch):UpdateReportSheet(session:session,post:id,epoch:epoch,replyRoot:root,onSent:{reportReceived=true;tool=nil})
        case .manage(let target):UpdateOwnerSheet(session:session,target:target,onClose:{changed in
            if changed{onEdited()};tool=nil
        })
        }
    }.onChange(of:phase){_,p in
        if p != .active {clear();switch tool{case .manage?,.report?:tool=nil;default:break}}
    }.task(id:key){
        let client=session.api,epoch=session.sessionGeneration,expected=key
        clear()
        guard readable else{return}
        do{let page=try await client.readUpdateThread(UpdateThreadWindow(root:root,order:order,cursor:cursor))
            guard !Task.isCancelled,key==expected,session.ownsForegroundSignIn(client,epoch:epoch) else{return}
            result=page;busy=false
            try await Task.sleep(nanoseconds:60_000_000_000)
            guard !Task.isCancelled,key==expected,session.ownsForegroundSignIn(client,epoch:epoch) else{return}
            result=nil;message="This discussion view expired. Refresh to recheck access."
        }catch{
            guard !Task.isCancelled,key==expected,session.ownsForegroundSignIn(client,epoch:epoch) else{return}
            result=nil;busy=false
            switch (error as? PulseAPIClient.Failure)?.status{
            case 404:message="This discussion is no longer available."
            case 409:message="This reply page changed. Open its first page again."
            case 429:message="Too many requests. Wait a minute before refreshing."
            default:message="Replies are unavailable. No saved copy is shown."
            }
        }
    }}
}
private enum UpdateOwnerConfirm {case reload,restrict,delete,discard}
private struct UpdateOwnerSheet:View{
    @ObservedObject var session:PulseSession
    let target:UpdateOwnerTarget,onClose:(Bool)->Void
    @State private var baseline:UpdateOwnerEdit?
    @State private var bodyText=""
    @State private var media:[UpdateAttachmentInput]=[]
    @State private var busy=false
    @State private var touched=false
    @State private var confirm:UpdateOwnerConfirm?
    @State private var message:String?
    @State private var work:Task<Void,Never>?
    private var dirty:Bool{baseline.map{$0.body != bodyText || $0.media != media} ?? false}
    var body:some View{NavigationStack{Form{
        if busy{ProgressView()}
        if target.kind != "repost"{
            if baseline != nil{
                Section("Caption"){TextField("Caption",text:$bodyText,axis:.vertical).lineLimit(2...10)}
                if !media.isEmpty{Section("Attachment descriptions"){
                    ForEach(media){row in
                        let label="Description · attachment "+String((media.firstIndex(where:{$0.id==row.id}) ?? 0)+1)
                        TextField(label,text:Binding(get:{media.first(where:{$0.id==row.id})?.description ?? ""},
                            set:{value in if let i=media.firstIndex(where:{$0.id==row.id}){media[i].description=value}}),axis:.vertical)
                    }
                }}
            }
            Button("Load current version"){if dirty{confirm = .reload}else{reload()}}
        }
        Section("Manage"){
            if target.isPublic{Button("Limit to Connections"){confirm = .restrict}}
            Button(target.kind=="repost" ? "Delete repost" : "Delete update",role:.destructive){confirm = .delete}
        }
        if let message{Text(message)}
    }.disabled(busy).navigationTitle(target.kind=="repost" ? "Your repost" : "Your update")
     .toolbar{ToolbarItem(placement:.cancellationAction){Button("Close"){if dirty{confirm = .discard}else{onClose(touched)}}.disabled(busy)}
        if target.kind != "repost"{ToolbarItem(placement:.confirmationAction){Button("Save changes"){commit(nil)}
            .disabled(busy || !dirty || (bodyText.trimmingCharacters(in:.whitespacesAndNewlines).isEmpty && media.isEmpty) || !UpdateDraftData(body:bodyText,audience:"",media:media).valid)}}
     }}.interactiveDismissDisabled(busy || dirty || touched)
      .confirmationDialog("Confirm change",isPresented:Binding(get:{confirm != nil},set:{if !$0{confirm=nil}}),titleVisibility:.visible,presenting:confirm){choice in
        switch choice{
        case .discard:Button("Discard unsaved edits",role:.destructive){onClose(touched)}
        case .reload:Button("Replace edits with current version"){reload()}
        case .restrict:Button("Limit audience to Connections"){commit(.restrict)}
        case .delete:Button(target.kind=="repost" ? "Delete this repost" : "Delete this update",role:.destructive){commit(.delete)}
        }
        Button("Cancel",role:.cancel){}
      }message:{choice in
        switch choice{
        case .discard:Text("The unsaved caption and descriptions will not be kept.")
        case .reload:Text("Your changes are only replaced if the current version loads successfully.")
        case .restrict:Text("People outside your connections will lose access. This cannot be switched back to Public here.")
        case .delete:Text(target.kind=="repost" ? "This only removes your repost, not the original." : "Your update and its attachments will be removed. This can’t be undone.")
        }
      }.task{reload()}.onDisappear{work?.cancel()}
    }
    private func reload(){
        let c=session.api,e=session.sessionGeneration
        guard !busy,target.kind != "repost",session.ownsForegroundSignIn(c,epoch:e) else{return}
        busy=true;work=Task{@MainActor in defer{busy=false}
            do{let value=try await c.readOwnedUpdate(post:target.id)
                guard !Task.isCancelled,session.ownsForegroundSignIn(c,epoch:e) else{return}
                baseline=value;bodyText=value.body;media=value.media;message=nil
            }catch{if !Task.isCancelled,session.ownsForegroundSignIn(c,epoch:e){message="Couldn’t load the current version. Existing edits were not replaced."}}
        }
    }
    private func commit(_ change:UpdateOwnerAction?){
        let c=session.api,e=session.sessionGeneration,old=baseline
        guard !busy,session.ownsForegroundSignIn(c,epoch:e),change != nil || (old != nil && dirty) else{return}
        busy=true;touched=true;message=nil;work=Task{@MainActor in defer{busy=false}
            do{
                if let change{try await c.changeOwnedUpdate(post:target.id,action:change)}
                else if let old{_ = try await c.writeOwnedUpdate(post:target.id,expected:old.revision,body:bodyText,media:media)}
                else{return}
                guard !Task.isCancelled,session.ownsForegroundSignIn(c,epoch:e) else{return}
                onClose(true)
            }catch{if !Task.isCancelled,session.ownsForegroundSignIn(c,epoch:e){
                message=(error as? PulseAPIClient.Failure)?.status==409 ? "This update changed or can’t be edited. Your changes are still here." : "The action wasn’t confirmed. Reload before retrying; your edits are still here."
            }}
        }
    }
}

private struct UpdateReportSheet:View{
    @ObservedObject var session:PulseSession
    let post:String,epoch:UUID
    var replyRoot:String?=nil
    let onSent:()->Void
    @Environment(\.scenePhase) private var phase
    @Environment(\.dismiss) var dismiss
    @State private var reason=""
    @State private var details=""
    @State private var busy=false
    @State private var message:String?
    @State private var work:Task<Void,Never>?
    private var current:Bool{phase == .active && session.ownsForegroundSignIn(session.api,epoch:epoch)}
    var body:some View{NavigationStack{Form{
        Picker("Reason",selection:$reason){Text("Choose a reason").tag("");ForEach(["spam","harassment","inappropriate","scam","other"],id:\.self){r in Text(r.capitalized).tag(r)}}
        TextField("Details (optional)",text:$details,axis:.vertical).lineLimit(2...4)
        Text("\(details.unicodeScalars.count) / 500").font(.caption).foregroundStyle(.secondary)
        if let message{Text(message)}
    }.disabled(busy || !current).navigationTitle(replyRoot==nil ? "Report update" : "Report reply").toolbar{
        ToolbarItem(placement:.cancellationAction){Button("Cancel"){dismiss()}.disabled(busy)}
        ToolbarItem(placement:.confirmationAction){Button("Send report"){
            let client=session.api;guard current,!busy else{return}
            busy=true;work=Task{@MainActor in defer{busy=false}
                do{try await client.updateReport(post:post,reason:reason,details:details,replyRoot:replyRoot)
                    guard !Task.isCancelled,current,session.ownsForegroundSignIn(client,epoch:epoch) else{return};onSent()
                }catch{
                    guard !Task.isCancelled,current,session.ownsForegroundSignIn(client,epoch:epoch) else{return}
                    switch (error as? PulseAPIClient.Failure)?.status{
                    case 404:message="This item is no longer available to report."
                    case 409:message="You already filed a different report for this item."
                    case 429:message="Your report limit was reached. Try again later."
                    default:message="Report was not confirmed. You can retry the same report."
                    }
                }
            }
        }.disabled(!current || busy || reason.isEmpty || details.unicodeScalars.count>500 || details.utf8.contains(0))}
    }}.privacySensitive().opacity(current ? 1:0).interactiveDismissDisabled(busy).onDisappear{work?.cancel()}}
}

private struct UpdateInterestsSheet: View {
    @ObservedObject var session:PulseSession
    let openSearch:()->Void,openRelationships:()->Void,openActivity:()->Void,openCases:()->Void,openReports:()->Void,openControls:()->Void,onSaved:()->Void,openSaved:()->Void
    @Environment(\.dismiss) var dismiss
    @State private var value:UpdateInterests?
    @State private var selected=Set<String>()
    @State private var error:String?
    @State private var busy=false
    @State private var stale=false
    @State private var confirm:InterestReviewAction?
    @State private var job:Task<Void,Never>?
    private enum InterestReviewAction {case reload,discard}
    private var dirty:Bool{value.map{Set($0.review.topics) != selected} ?? false}
    var body:some View{NavigationStack{List{
        Section{Button("Search public updates",action:openSearch).disabled(busy || dirty)
            Button("Following and muted accounts",action:openRelationships).disabled(busy || dirty)
            Button("Activity on your updates",action:openActivity).disabled(busy || dirty)
            Button("Reports I filed",action:openReports).disabled(busy || dirty)
            Button("My moderation cases",action:openCases).disabled(busy || dirty)
            Button("Open saved updates",action:openSaved).disabled(busy || dirty)
            Button("Ranking and privacy",action:openControls).disabled(busy || dirty)
            if dirty{Text("Save or cancel your interest changes before opening another page.").font(.footnote)}}
        if let error{Text(error)}
        if busy{ProgressView()}
        if !busy && (value==nil || stale){Button("Load current interests"){if dirty{confirm = .reload}else{load()}}}
        if let catalog=value?.catalog {
            ForEach(catalog){topic in Button{
                if selected.contains(topic.id){selected.remove(topic.id)}else if selected.count<25{selected.insert(topic.id)}
            }label:{HStack{Text(topic.label);Spacer();if selected.contains(topic.id){Image(systemName:"checkmark")}}}
                .disabled(busy || stale || (!selected.contains(topic.id) && selected.count==25))
                .accessibilityAddTraits(selected.contains(topic.id) ? [.isSelected]:[]) }
        }
    }.navigationTitle("Feed preferences").toolbar{
        ToolbarItem(placement:.cancellationAction){Button("Close"){if dirty{confirm = .discard}else{dismiss()}}.disabled(busy)}
        ToolbarItem(placement:.confirmationAction){Button("Save interests"){save()}.disabled(busy || stale || !dirty)}
    }}.interactiveDismissDisabled(busy || dirty).onDisappear{job?.cancel()}.task{load()}
    .confirmationDialog("Review changes",isPresented:Binding(get:{confirm != nil},set:{if !$0{confirm=nil}}),titleVisibility:.visible,presenting:confirm){action in
        switch action{
        case .reload:Button("Load current interests"){load()}
        case .discard:Button("Discard changes",role:.destructive){dismiss()}}
        Button("Keep editing",role:.cancel){}
    }message:{action in
        switch action{case .reload:Text("Local choices are replaced only if current interests load.")
        case .discard:Text("Your unsaved choices won’t be applied.")}
    }}
    private func load(){
        let c=session.api,e=session.sessionGeneration
        guard !busy,session.ownsForegroundSignIn(c,epoch:e) else{return}
        busy=true;job=Task{@MainActor in defer{busy=false}
            do{let current=try await c.readUpdateInterests()
                guard !Task.isCancelled,session.ownsForegroundSignIn(c,epoch:e) else{return}
                value=current;selected=Set(current.review.topics);stale=false;error=nil
            }catch{if !Task.isCancelled,session.ownsForegroundSignIn(c,epoch:e){self.error="Couldn’t load current interests. Your selections haven’t been replaced."}}
        }
    }
    private func save(){
        let c=session.api,e=session.sessionGeneration
        guard !busy,!stale,dirty,let original=value?.review,session.ownsForegroundSignIn(c,epoch:e) else{return}
        busy=true;job=Task{@MainActor in defer{busy=false}
            do{_ = try await c.writeUpdateInterests(expected:original,selected:selected)
                guard !Task.isCancelled,session.ownsForegroundSignIn(c,epoch:e) else{return}
                onSaved()
            }catch{if !Task.isCancelled,session.ownsForegroundSignIn(c,epoch:e){
                stale=true
                self.error=(error as? PulseAPIClient.Failure)?.status==409 ? "Interests or ranking settings changed elsewhere. Load the current choices to review them." : "The change wasn’t confirmed. Load current interests before trying again."
            }}
        }
    }
}
