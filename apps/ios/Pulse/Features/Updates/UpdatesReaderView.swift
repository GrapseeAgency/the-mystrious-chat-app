import SwiftUI
import PhotosUI
import CoreTransferable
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
    @State private var postDraft:UpdatePostDraft
    @MainActor init(session:PulseSession) {
        self.session=session
        _postDraft=State(initialValue:UpdatePostDraft(owner:session.sessionGeneration))
    }
    @State private var followedReplyReturn:(target:UpdateFollowedReplyTarget,epoch:UUID)?
    @State private var savedReplyReturn:(target:UpdateSavedReplyTarget,epoch:UUID)?
    @State private var quoteReturn:(target:UpdateQuoteTarget,epoch:UUID)?
    @State private var change:UpdateReaderChange?
    var body: some View {
        let displayedLane=lane,displayedEpoch=session.sessionGeneration
        Group {
            if scene == .active && session.isForeground && session.ready && session.ownsForegroundSignIn(session.api, epoch: session.sessionGeneration) {
                UpdatesLaneView(session: session, lane: lane, select: { lane = $0 }, place: places[lane], setPlace: { places[lane] = $0 },sheet:$sheet,postDraft:$postDraft,change:change,initial:restoring,entry:returns[displayedLane] ?? [],keepEntry:{ids in
                        if lane==displayedLane && session.sessionGeneration==displayedEpoch{returns[displayedLane]=ids.isEmpty ? nil : ids}
                    },
                    didRestore:{restoring=nil},openPreferences:{at in preferenceOrigin=at;sheet = .interests},leaveSaved:{
                        restoring=savedReturn;savedReturn=nil;lane=restoring?.lane ?? .forYou
                    })
                    .id(lane)
            } else {
                VStack(alignment: .leading, spacing: 10) {
                    Text("Updates").font(.largeTitle.weight(.semibold)).accessibilityAddTraits(.isHeader)
                    Text("Updates needs a signed-in connection.").font(.subheadline).foregroundStyle(.secondary)
                }
                .frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .topLeading)
                .padding(20)
            }
        }.sheet(item:$sheet,onDismiss:{
            postDraft.handOff() // A dismissed editor may still have a pending native input callback.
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
            case .stories: StoriesView(session:session)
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
            case .compose(let target,let mediaEpoch): UpdateTextComposer(target:target,session:session,mediaEntryEpoch:mediaEpoch,sharedDraft:target.kind == .post && postDraft.owner==session.sessionGeneration ? $postDraft : nil,onPosted:{ completedRoot in
                if let completedRoot {sheet = .discussion(completedRoot)} else if target.kind == .reply,let root=target.post {sheet = .discussion(root)}else{sheet=nil;change=UpdateReaderChange(kind:"published")}
            })
            case .discussion(let root): UpdateDiscussionSheet(session:session,root:root,onPrivateLike:{ id,value in
                change=UpdateReaderChange(kind:"privateLike",anchor:id,enabled:value)
            },onEdited:{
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
        .onChange(of: session.sessionGeneration) { _, owner in postDraft=UpdatePostDraft(owner:owner);places=[:];returns=[:];savedReturn=nil;restoring=nil;preferenceOrigin=nil;lane = .forYou;quoteReturn=nil;savedReplyReturn=nil;followedReplyReturn=nil;sheet=nil;change=nil }
    }
    private func finishGraph(_ refresh:Bool){
        sheet=nil
        if refresh {places[.forYou]=nil;places[.following]=nil;returns[.forYou]=nil;returns[.following]=nil;savedReturn=savedReturn.map{UpdateWindow(lane:$0.lane)};change=UpdateReaderChange(kind:"follow")}
    }
}
private struct UpdateReaderChange:Equatable {let kind:String;var anchor:String?=nil;var enabled:Bool?=nil;let nonce=UUID()}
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
    case stories, interests, controls, activity, cases(UUID), reportHistory(UUID), search, managed, follow(UpdateFollowTarget), compose(UpdateTarget,mediaEpoch:UUID? = nil), quote(UpdateQuoteTarget,UUID), discussion(String), report(String,UUID), owner(UpdateOwnerTarget)
    var id:String {switch self {case .stories:return "stories";case .followedReply(let t,let e):return "followed-reply:"+t.carrier+":"+t.reply+":"+e.uuidString;case .savedReply(let t,let epoch):return "saved-reply:"+t.root+":"+t.reply+":"+epoch.uuidString;case .quote(let target,let epoch):return "quote:"+target.quote+":"+target.original+":"+target.surface+":"+epoch.uuidString;case .search:return "search";case .managed:return "managed";case .follow(let target):return "follow:"+target.postId+":"+target.authorId+":"+target.role;case .activity:return "activity";case .reportHistory(let epoch):return "report-history:"+epoch.uuidString;case .cases(let epoch):return "cases:"+epoch.uuidString;case .controls:return "controls";case .interests:return "interests";case .compose(let t,let mediaEpoch):return "compose:"+t.id+":"+(mediaEpoch?.uuidString ?? "write");case .discussion(let p):return "discussion:"+p;case .report(let p,let epoch):return "report:"+p+":"+epoch.uuidString;case .owner(let target):return "owner:"+target.id}}
}

private struct UpdatesLaneView: View {
    @ObservedObject var session: PulseSession
    let lane: UpdateLane
    @Environment(\.colorScheme) private var scheme
    @Environment(\.pulseBotanicalTheme) private var theme
    @Environment(\.pulseRaisedContrast) private var stronger
    private var soft: Bool { theme == .glass }
    private var ink: Color { soft ? PulseSoftSurface.ink : .primary }
    private var quiet: Color { soft ? PulseSoftSurface.quiet : .secondary }
    private var accent: Color { soft ? PulseSoftSurface.accent : PostmarkInk.copper(scheme) }
    let select: (UpdateLane) -> Void
    let place: UpdateWindow?
    let setPlace: (UpdateWindow?) -> Void
    @Binding var sheet:UpdateSheet?
    @Binding var postDraft:UpdatePostDraft
    @FocusState private var inlineFocused:Bool
    @State private var inlineLimitNote=false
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
            laneHeader(inset: textInset)
            laneTabs(textInset: textInset)
            Divider().overlay(soft ? PulseSoftSurface.stroke : .clear)
                .padding(.horizontal, textInset)
            laneStatus
            laneScroll(textInset: textInset, mediaInset: mediaInset)
        }
        .foregroundStyle(ink)
        .tint(accent)
        .background(soft ? PulseSoftSurface.floor : Color(uiColor: .systemBackground))
    }

    private func laneHeader(inset: CGFloat) -> some View {
        HStack(spacing: 10) {
            Text(lane == .saved ? "Saved updates" : "Updates")
                .font(.largeTitle.weight(.semibold))
                .accessibilityAddTraits(.isHeader)
                .frame(maxWidth: .infinity, alignment: .leading)
            if lane != .saved {
                Button { sheet = .stories } label: {
                    ChatInk.updates.glyph(20).frame(width:44,height:44)
                        .foregroundStyle(accent).background(soft ? PulseSoftSurface.control : Color(uiColor:.secondarySystemBackground),in:Circle())
                }.accessibilityLabel("Stories").accessibilityIdentifier("updates-live-stories").accessibilityHint("View or share a 24-hour story.")
                Button {
                    let shown = rows.contains { $0.id == topVisible }
                    openPreferences(shown && (lane != .forYou || snapshot != nil)
                                    ? UpdateWindow(lane: lane, snapshot: snapshot, anchor: topVisible)
                                    : UpdateWindow(lane: lane))
                } label: {
                    laneControl("slider.horizontal.3")
                }
                .accessibilityLabel("Feed preferences")
            }
        }
        .buttonStyle(.plain)
        .padding(.horizontal, inset)
        .padding(.top, 12)
        .padding(.bottom, 6)
    }

    private func laneTabs(textInset: CGFloat) -> some View {
        HStack(alignment: .top, spacing: 6) {
            if lane == .saved {
                Button("Back to feed", action: leaveSaved).frame(minHeight: 44)
            } else {
                ViewThatFits(in: .horizontal) {
                    HStack(spacing: 12) { laneChoices }
                        .fixedSize(horizontal: true, vertical: false)
                    VStack(alignment: .leading, spacing: 4) { laneChoices }
                }
            }
            Spacer(minLength: 0)
            Button {
                load(UpdateWindow(lane: lane), append: false)
            } label: {
                laneControl("arrow.clockwise")
            }
            .accessibilityLabel("Refresh")
            .disabled(busy || acting)
        }
        .buttonStyle(.plain)
        .padding(.horizontal, textInset)
        .padding(.bottom, 6)
    }

    @ViewBuilder private var laneChoices: some View {
        ForEach([UpdateLane.forYou, .following]) { option in
            Button {
                if lane != option { select(option) }
            } label: {
                VStack(alignment: .leading, spacing: 5) {
                    Text(option.label).font(.subheadline.weight(lane == option ? .semibold : .regular))
                        .fixedSize(horizontal: false, vertical: true)
                    Capsule()
                        .fill(lane == option ? accent : .clear)
                        .frame(width: 18, height: 2)
                        .accessibilityHidden(true)
                }
                .padding(.horizontal, 8)
                .frame(minHeight: 44)
                .contentShape(Rectangle())
                .foregroundStyle(lane == option ? ink : quiet)
            }
            .accessibilityAddTraits(lane == option ? [.isSelected] : [])
        }
    }

    private func laneControl(_ icon: String) -> some View {
        Image(systemName: icon)
            .font(.callout.weight(.medium))
            .foregroundStyle(accent)
            .frame(width: 44, height: 44)
            .background(soft ? PulseSoftSurface.control : Color(uiColor: .secondarySystemBackground), in: Circle())
            .overlay {
                if soft && stronger { Circle().strokeBorder(PulseSoftSurface.strongStroke).allowsHitTesting(false) }
            }
            .contentShape(Circle())
    }

    @ViewBuilder
    private var laneStatus: some View {
        if let waiting, waiting.count > 0 {
            Button(waiting.hasMore ? "99+ new posts" : waiting.count == 1 ? "1 new post" : "\(waiting.count) new posts") {
                load(UpdateWindow(lane: lane), append: false)
            }
            .font(.subheadline.weight(.semibold))
            .disabled(busy || acting)
            .frame(maxWidth: .infinity, minHeight: 44)
        }
        if let place {
            ViewThatFits(in: .horizontal) {
                HStack(spacing: 14) { placeActions(place) }.fixedSize(horizontal: true, vertical: false)
                VStack(alignment: .leading) { placeActions(place) }
            }
            .font(.subheadline).padding(.horizontal, 20)
        }
        if let error {
            VStack(alignment: .leading, spacing: 2) {
                Text(error).font(.footnote).foregroundStyle(quiet)
                if let undo { Button("Undo") { undoFeedback(undo) }.disabled(busy || acting).frame(minHeight: 44) }
                if let failed { Button("Retry") { load(failed, append: !rows.isEmpty && failed == next) }.frame(minHeight: 44) }
            }.padding(.horizontal, 20).padding(.vertical, 10)
        }
        if busy && rows.isEmpty {
            ProgressView("Loading updates…").frame(maxWidth: .infinity, alignment: .leading)
                .padding(20)
        }
        if loaded && rows.isEmpty && error == nil {
            Text(lane == .saved ? "No saved updates you can read yet." : lane == .following ? "No posts from people you follow yet." : "No eligible updates yet.")
                .font(.subheadline).foregroundStyle(quiet).padding(20)
        }
    }

    @ViewBuilder private func placeActions(_ place: UpdateWindow) -> some View {
        Button("Return to my place") { load(place, append: false) }.frame(minHeight: 44)
        Button("Clear") { setPlace(nil) }.frame(minHeight: 44)
    }

    private func laneScroll(textInset: CGFloat, mediaInset: CGFloat) -> some View {
        ScrollViewReader { proxy in
            ScrollView {
                LazyVStack(spacing:0) {
                    if lane != .saved {
                        inlineComposer(inset:textInset)
                    }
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

    private func reviewPost(media:Bool=false){
        let epoch=session.sessionGeneration
        guard sheet==nil,postDraft.owner==epoch,session.ownsForegroundSignIn(session.api,epoch:epoch) else{return}
        postDraft.handOff();inlineFocused=false;inlineLimitNote=false
        sheet = .compose(UpdateTarget(kind:.post),mediaEpoch:media ? epoch : nil)
    }
    @ViewBuilder private func inlineComposer(inset:CGFloat)->some View {
        let epoch=session.sessionGeneration,key=postDraft.key,field=postDraft.field
        if postDraft.owner==epoch {
            VStack(alignment:.leading,spacing:4){
                HStack(alignment:.top,spacing:8){
                    Button{reviewPost()}label:{
                        ChatInk.edit.glyph(19).foregroundStyle(accent).frame(width:38,height:38)
                            .background(soft ? PulseSoftSurface.control : Color(uiColor:.secondarySystemBackground),in:Circle())
                            .frame(width:44,height:44).contentShape(Rectangle())
                    }.buttonStyle(.plain).accessibilityIdentifier("updates-feed-write").accessibilityLabel("Open full update editor")
                    TextField("What’s happening?",text:Binding(get:{
                        postDraft.owner==epoch && postDraft.key==key && postDraft.field==field && sheet==nil ? postDraft.text : ""
                    },set:{value in
                        guard sheet==nil,postDraft.owner==epoch,postDraft.key==key,postDraft.field==field,
                              session.ownsForegroundSignIn(session.api,epoch:epoch) else{return}
                        inlineLimitNote = !postDraft.editInline(value,epoch:epoch,key:key,field:field,visible:true)
                    }),axis:.vertical).font(.body).lineLimit(1...5).focused($inlineFocused)
                        .frame(maxWidth:.infinity,minHeight:44).accessibilityLabel("Update draft")
                        .accessibilityIdentifier("updates-feed-inline-body")
                    Button{reviewPost(media:true)}label:{ChatInk.photo.glyph(19).foregroundStyle(quiet).frame(width:44,height:44).contentShape(Rectangle())}
                        .buttonStyle(.plain).accessibilityIdentifier("updates-feed-media").accessibilityLabel("Add photos or video to an update")
                }
                if inlineLimitNote{Text("A post can contain up to 5,000 characters and no null character.").font(.footnote).foregroundStyle(quiet)}
                if sheet==nil && !postDraft.text.isEmpty {
                    HStack{Text("Not posted.").font(.footnote).foregroundStyle(quiet);Spacer()
                        Button{reviewPost()}label:{
                            Text("Review post").font(.subheadline.weight(.semibold))
                                .padding(.horizontal,14).padding(.vertical,7)
                                .foregroundStyle(soft ? PulseSoftSurface.onAction : Color(uiColor:.systemBackground))
                                .background(soft ? PulseSoftSurface.accent : Color.primary,in:Capsule())
                                .frame(minHeight:44).contentShape(Rectangle())
                        }.buttonStyle(.plain).accessibilityIdentifier("updates-feed-review")
                            .accessibilityHint("Opens the same draft. You choose Post to publish.")
                    }
                }
            }.padding(.horizontal,inset).padding(.vertical,8)
        }
    }
    @ViewBuilder
    private var composeOverlay: some View {
        if lane != .saved {
            Button {reviewPost()} label: {
                ChatInk.edit.glyph(22)
                    .foregroundStyle(soft ? PulseSoftSurface.onAction : Color.primary)
                    .frame(width: 52, height: 52)
                    .background(soft ? PulseSoftSurface.accent : Color(uiColor: .secondarySystemBackground),
                                in: RoundedRectangle(cornerRadius: 18))
            }
            .buttonStyle(.plain)
            .accessibilityLabel("Write an update")
            .padding(.trailing, 20)
            .padding(.bottom, 8)
        }
    }

    private func applyReaderChange(_ fresh: UpdateReaderChange?) {
        guard let fresh else{return}
        if fresh.kind=="privateLike",let id=fresh.anchor,let enabled=fresh.enabled {
            if let index=rows.firstIndex(where:{$0.id==id}){rows[index].nodded=enabled}
            return
        }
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
        VStack(alignment:.leading,spacing:10){
            Divider().opacity(0.65).padding(.horizontal,textInset)
            VStack(alignment:.leading,spacing:4){
            if kept {Text("Saved reading position").font(.caption).foregroundStyle(.secondary)}
            if note.kind == "repost" {Text("\(note.author.name) reposted").font(.caption).foregroundStyle(.secondary)}
            HStack(spacing:10) {
                let author=(note.kind=="repost" ? note.original?.author:nil) ?? note.author
                UpdateAvatar(session:session,author:author)
                let authorDate=note.kind == "repost" ? note.original?.createdAt : note.createdAt
                let audience=note.kind == "repost" ? note.original?.audience : note.audience
                VStack(alignment:.leading,spacing:3) {
                    Text(author.name).font(.headline)
                    ViewThatFits(in:.horizontal) {
                        HStack(spacing:5) { postMetadata(authorDate,audience) }.fixedSize(horizontal:true,vertical:false)
                        VStack(alignment:.leading,spacing:2) { postMetadata(authorDate,audience) }
                    }.font(.caption).foregroundStyle(.secondary)
                }
                Spacer(minLength:2)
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
                } label:{ChatInk.more.glyph(20).frame(minWidth:44,minHeight:44)}.disabled(!enabled).accessibilityLabel("More update actions")
            }
            }.padding(.horizontal,textInset)
            let media = note.kind=="repost" ? note.original?.media ?? [] : note.media
            VStack(alignment:.leading,spacing:8) {
            let bodyText = note.kind == "repost" ? note.original?.body ?? "" : note.body
            if !bodyText.isEmpty {
                if !expanded && bodyText.count>220 {
                    Text(String(bodyText.prefix(220))+"…");Button("Read more"){expanded=true}.font(.footnote)
                } else {Text(bodyText);if expanded{Button("Show less"){expanded=false}.font(.footnote)}}
            }
            if !media.isEmpty { UpdateImages(session:session,items:media).padding(.horizontal,mediaInset-textInset) }
            if note.kind=="quote" {
                if let o=note.original {VStack(alignment:.leading,spacing:3){
                    Text(o.author.name).fontWeight(.bold)
                    if !o.body.isEmpty{Text(o.body+(o.truncated==true ? "…" : ""))}
                    Button("Open original"){open(.quote(UpdateQuoteTarget(quote:note.id,original:o.id,saved:library),session.sessionGeneration))}.disabled(!enabled)
                }.padding(.leading,10)}
                else {Text("Original unavailable").foregroundStyle(.secondary)}
            }
            ViewThatFits(in:.horizontal) {
                HStack(spacing:8){ socialLeading; Spacer(minLength:4); privateLike }.frame(maxWidth:.infinity)
                VStack(alignment:.leading,spacing:0){socialLeading;privateLike}
            }.buttonStyle(.plain).font(.subheadline).foregroundStyle(.secondary)
            if let target=note.followedTarget(lane:lane,snapshot:snapshot),let reply=note.followedReply {
                Button{open(.followedReply(target,session.sessionGeneration))}label:{HStack(alignment:.top,spacing:6){Image(systemName:"arrow.turn.down.right").foregroundStyle(.secondary).accessibilityHidden(true)
                    VStack(alignment:.leading,spacing:3){HStack(spacing:4){Text(reply.name).fontWeight(.bold);Text("replied").foregroundStyle(.secondary)}
                        Text((reply.body.isEmpty && reply.mediaCount>0 ? "Media reply" : reply.body)+(reply.hasMoreText==true ? "…" : ""))}
                }.font(.subheadline).frame(maxWidth:.infinity,minHeight:44,alignment:.leading).contentShape(Rectangle())}
                .buttonStyle(.plain).disabled(!enabled).accessibilityHint("Opens this reply from someone you follow.")
            }
            }.padding(.horizontal,textInset)
        }.padding(.bottom,8).frame(maxWidth:.infinity,alignment:.leading)
    }
    @ViewBuilder private func postMetadata(_ published:String?,_ audience:String?) -> some View {
        if let published,let date=updatesDate(published) { Text(date,style:.relative) }
        if let audience { Text(audience=="public" ? "Public" : "Connections") }
    }
    @ViewBuilder private var socialLeading: some View {
                let root=note.kind=="repost" ? note.original?.id : note.id
                if library,note.saved,note.kind=="reply",let parent=note.parentId{
                    let target=UpdateSavedReplyTarget(root:parent,reply:note.id)
                    if target.valid{Button("View conversation"){open(.savedReply(target,session.sessionGeneration))}.disabled(!enabled)}
                }
                if let root,note.kind != "reply" {
                    Button{open(.discussion(root))}label:{
                        HStack(spacing:5){ChatInk.message.glyph(18);Text("Reply")}.fixedSize(horizontal:true,vertical:false).padding(.horizontal,4).frame(minHeight:44)
                    }.disabled(!enabled).accessibilityIdentifier("updates-open-detail").accessibilityLabel("Open post and replies")
                    if note.kind != "quote" {Menu{
                        Button("Repost"){open(.compose(UpdateTarget(kind:.repost,post:root)))}
                        Button("Quote"){open(.compose(UpdateTarget(kind:.quote,post:root)))}
                    }label:{HStack(spacing:5){ChatInk.repost.glyph(18);Text("Repost")}.fixedSize(horizontal:true,vertical:false)
                        .padding(.horizontal,4).frame(minHeight:44)}.disabled(!enabled)}
                }
    }
    private var privateLike: some View {
        UpdateLikeControl(liked:note.nodded,enabled:enabled){act(.nod,!note.nodded)}
    }
}
private struct UpdateLikeControl:View {
    let liked:Bool,enabled:Bool,onChange:()->Void
    @Environment(\.pulseBotanicalTheme) private var theme
    @Environment(\.pulseRaisedContrast) private var highContrast
    var body:some View {
        let soft=theme == .glass && !highContrast
        Button(action:onChange){
            HStack(spacing:5){ChatInk.heart.glyph(17);Text(liked ? "Liked" : "Like")}.fixedSize(horizontal:true,vertical:false)
                .font(.subheadline.weight(.semibold)).padding(.horizontal,13).padding(.vertical,7)
                .foregroundStyle(soft ? (liked ? PulseSoftSurface.onAction : PulseSoftSurface.accent) : (liked ? Color(uiColor:.systemBackground) : Color.primary))
                .background(soft ? (liked ? PulseSoftSurface.accent : PulseSoftSurface.selected) : (liked ? Color.primary : Color(uiColor:.secondarySystemBackground)),in:Capsule())
                .overlay{if highContrast{Capsule().strokeBorder(.primary,lineWidth:1)}}
                .frame(minHeight:44)
        }.buttonStyle(.plain).disabled(!enabled).accessibilityIdentifier("updates-private-like")
        .accessibilityLabel(liked ? "Remove private like" : "Like privately").accessibilityValue(liked ? "Liked privately" : "Not liked")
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
                Button{playing=m}label:{
                    Image(uiImage:image).resizable().scaledToFit()
                        .frame(maxWidth:.infinity).clipShape(RoundedRectangle(cornerRadius:16,style:.continuous))
                }.buttonStyle(.plain).accessibilityLabel(m.description.isEmpty ? (m.mime=="video/mp4" ? "Video preview":"Photo") : m.description)
                .accessibilityHint(m.mime=="video/mp4" ? "Plays the video" : "Opens the photo")
            }
            else if m.mime=="video/mp4" && !m.hasPoster {Text("No video preview").font(.caption).foregroundStyle(.secondary)}
            else if failed {Button("Picture unavailable · Retry"){retry+=1}.frame(minHeight:44)}
            else{ProgressView().accessibilityLabel("Loading picture")}
            if m.mime=="video/mp4"{Button("Play video",systemImage:"play.fill"){playing=m}.font(.subheadline)}
            if items.count>1 {HStack(spacing:9){Spacer();Button("Previous"){if items.indices.contains(index-1){selectedID=items[index-1].id}}.disabled(index==0)
                Text(String(format:"%02d / %02d",index+1,items.count)).monospacedDigit().padding(.horizontal,7).padding(.vertical,3)
                    .background(.secondary.opacity(0.15),in:RoundedRectangle(cornerRadius:5))
                Button("Next"){if items.indices.contains(index+1){selectedID=items[index+1].id}}.disabled(index+1>=items.count)}.font(.caption).frame(minHeight:44)}
        }.fullScreenCover(item:$playing){chosen in
            if items.contains(where:{$0.id==chosen.id && ["image/jpeg","image/png"].contains($0.mime)}) {
                UpdatePhotoLightbox(session:session,photos:items.filter{["image/jpeg","image/png"].contains($0.mime)},initial:chosen.id).id(session.sessionGeneration)
            } else if items.contains(where:{$0.id==chosen.id && $0.mime=="video/mp4"}){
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
private struct UpdateChosenFile:Identifiable {
    enum Source {case file(URL),photos(PhotosPickerItem)}
    let source:Source
    let review:UpdateMediaPickReview
    let id=UUID().uuidString
    func bytes()async throws->(Data,String){
        switch source{
        case .file(let url):return try await Task.detached(priority:.utility){try readUpdateSelection(url)}.value
        case .photos(let item):
            guard let picked=try await item.loadTransferable(type:UpdatePickedMedia.self) else{throw CocoaError(.fileReadUnsupportedScheme)}
            return(picked.data,picked.mime)
        }
    }
}
private struct UpdatePickedMedia:Transferable,Sendable {
    let data:Data,mime:String
    static var transferRepresentation:some TransferRepresentation {
        FileRepresentation(importedContentType:.jpeg){try read($0.file,as:"image/jpeg")}
        FileRepresentation(importedContentType:.png){try read($0.file,as:"image/png")}
        FileRepresentation(importedContentType:.mpeg4Movie){try read($0.file,as:"video/mp4")}
    }
    private static func read(_ url:URL,as expected:String)throws->Self {
        // Only this bounded item leaves the provider's temporary file scope.
        let (data,mime)=try readUpdateSelection(url)
        guard mime==expected else{throw CocoaError(.fileReadCorruptFile)}
        return Self(data:data,mime:mime)
    }
}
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
    var mediaEntryEpoch:UUID?=nil
    var sharedDraft:Binding<UpdatePostDraft>?=nil
    @State private var dismissedMediaEntry=false
    let onPosted:(String?)->Void
    @Environment(\.dismiss) var dismiss
    @State private var privateDraft=UpdatePostDraft()
    private var draft:Binding<UpdatePostDraft>{sharedDraft ?? $privateDraft}
    private var bodyText:String {get{draft.wrappedValue.text} nonmutating set{draft.wrappedValue.text=newValue}}
    private var key:String {get{draft.wrappedValue.key} nonmutating set{draft.wrappedValue.key=newValue}}
    private func retireSharedDraft(){
        guard let sharedDraft,sharedDraft.wrappedValue.owner==session.sessionGeneration else{return}
        sharedDraft.wrappedValue=UpdatePostDraft(owner:session.sessionGeneration)
    }
    private struct EmojiVisit:Identifiable {let id=UUID();let account:UUID;let draft:String;let part:UUID?}
    @State private var emojiVisit:EmojiVisit?
    @State private var plan=UpdateThreadPlan()
    @State private var showDrafts=false
    @FocusState private var focusedDraft:UpdateDraftField?
    private var actualTarget:UpdateTarget {plan.root.map{UpdateTarget(kind:.reply,post:$0)} ?? target}
    private var canSend:Bool {
        !busy && journalReady && (receiptKey==nil || (receiptKey==key && receiptState != .committed && receiptState != .cancelled))
        && queue.isEmpty && !attachments.contains(where:{missing.contains($0.id)})
        && (target.kind == .repost || !attachments.isEmpty || !bodyText.trimmingCharacters(in:.whitespacesAndNewlines).isEmpty)
        && !bodyText.utf8.contains(0) && bodyText.unicodeScalars.count<=5000 && plan.valid
    }
    private var canRecoverRoot:Bool {receiptKey==key && receiptState == .committed && frozen && plan.root==nil && !plan.waiting.isEmpty}
    private var postLabel:String {
        if frozen {return "Retry"}
        if plan.active {return "Post part "+String(plan.current)}
        switch target.kind {case .repost:return "Repost";case .reply:return "Reply";default:return "Post"}
    }
    @State private var audience="connections"
    @State private var frozen=false
    @State private var busy=false
    @State private var problem:String?
    @State private var submission:Task<Void,Never>?
    @Environment(\.scenePhase) private var phase
    @State private var selecting=false
    @State private var mediaChoices=false
    @State private var photoLibrary=false
    @State private var photos:[PhotosPickerItem]=[]
    @State private var pickerScope:UpdateMediaPickReview?
    @State private var draftRevision:Int64?
    @State private var draftLanguage:String?
    @State private var draftTopics:[String]=[]
    @State private var missing:Set<String>=[]
    @State private var confirmRestore=false
    @State private var editingLabels=false
    @State private var confirmClose=false
    @State private var savedCopyVisit:UpdateSavedCopyVisit?
    @State private var savedEditor:UpdateDraftData?
    @State private var durableVisit:UpdateDurableDraftVisit?
    private func recordDurableCopy(_ revision:Int64,epoch:UUID){
        guard let sharedDraft,sharedDraft.wrappedValue.owner==epoch else{return}
        let draft=sharedDraft.wrappedValue
        durableVisit=UpdateDurableDraftVisit(owner:epoch,key:draft.key,field:draft.field,revision:revision)
    }
    private func closeEditor(){
        let epoch=session.sessionGeneration
        guard !busy,phase == .active,session.ownsForegroundSignIn(session.api,epoch:epoch) else{return}
        switch decideUpdateEditorExit(dirty:dirty,durable:durableVisit,draft:draft.wrappedValue,
                                      epoch:epoch,revision:draftRevision,journalReady:journalReady,pending:receiptKey != nil){
        case .confirmDiscard:confirmClose=true
        case .reviewReceipt:problem=receiptKey==nil ? "Check the send receipt before closing this saved draft." :
            "Review the pending send receipt before closing this saved draft."
        case .retireInline:retireSharedDraft();dismiss()
        case .leave:dismiss()
        }
    }
    private var editor:UpdateDraftData{UpdateDraftData(body:bodyText,audience:audience,language:draftLanguage,media:attachments,topics:draftTopics)}
    private var dirty:Bool{plan.active || !queue.isEmpty || editor != (savedEditor ?? UpdateDraftData(body:"",audience:"connections",media:[],topics:[]))}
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
        NavigationStack {ScrollView{VStack(alignment:.leading,spacing:16){
            if let receiptNote{Section("Publication receipt"){
                Text(receiptNote);Button("Check send status"){probe=UUID()}
                if canRecoverRoot {Button("Recover thread link"){submit(recoverRoot:true)}} else if receiptKey != nil,receiptState == .committed || receiptState == .cancelled {Button("Acknowledge receipt"){resolveReceipt()}}
                if receiptKey != nil,receiptState == .notObserved {Button("Cancel pending send",role:.destructive){confirmCancelSend=true}}
            }}
            socialEditor
            if showsFeedMediaEntry {
                VStack(alignment:.leading,spacing:6){
                    Text("Add media").font(.headline)
                    Text("Choose JPEG, PNG or MP4. Selected files upload privately before you post.")
                        .font(.footnote).foregroundStyle(.secondary).fixedSize(horizontal:false,vertical:true)
                    ViewThatFits(in:.horizontal){HStack{feedMediaSources};VStack(alignment:.leading){feedMediaSources}}
                    Button("Not now"){dismissedMediaEntry=true}.frame(minHeight:44)
                }.frame(maxWidth:.infinity,alignment:.leading).padding(14)
                    .background(PulseSoftSurface.control,in:RoundedRectangle(cornerRadius:16))
            }
            if target.kind == .post && !plan.active {
                DisclosureGroup("Saved draft",isExpanded:$showDrafts){
                    VStack(alignment:.leading,spacing:12){
                        Button("Load saved draft"){if dirty{confirmRestore=true}else{readDraft()}}
                        Button("Save draft",action:saveDraft).disabled(attachments.contains(where:{missing.contains($0.id)}))
                        Button("Manage saved copy"){savedCopyVisit=UpdateSavedCopyVisit(epoch:session.sessionGeneration)}
                            .disabled(!journalReady || receiptKey != nil)
                    }.frame(maxWidth:.infinity,alignment:.leading).padding(.vertical,8)
                }.disabled(frozen || busy || !queue.isEmpty)
            }
            if target.kind != .repost{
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
            if draftLanguage != nil || !draftTopics.isEmpty {
                Text("Labels: "+([draftLanguage].compactMap{$0}+draftTopics).joined(separator:", ")).font(.footnote)
            }
            Picker("Audience",selection:$audience){Text("Connections").tag("connections");Text("Public").tag("public")}
                .pickerStyle(.menu).disabled(frozen || plan.root != nil)
            if let problem{Text(problem).font(.subheadline)}
        }.padding(20)}.background(PulseSoftSurface.floor).foregroundStyle(PulseSoftSurface.ink).tint(PulseSoftSurface.accent)
        .navigationTitle(plan.active ? "Write a thread" : target.title).navigationBarTitleDisplayMode(.inline).toolbar{
            ToolbarItem(placement:.cancellationAction){Button("Close",action:closeEditor).disabled(busy)}
            ToolbarItem(placement:.confirmationAction){Button{submit()}label:{
                Text(postLabel).font(.subheadline.weight(.semibold)).padding(.horizontal,14).padding(.vertical,7)
                    .foregroundStyle(canSend ? PulseSoftSurface.onAction : PulseSoftSurface.quiet)
                    .background(canSend ? PulseSoftSurface.accent : PulseSoftSurface.control,in:Capsule())
            }.buttonStyle(.plain).accessibilityIdentifier("updates-confirm-part").disabled(!canSend)}
        }}.disabled(busy).interactiveDismissDisabled(busy || dirty || durableVisit != nil).privacySensitive()
        // A loaded/saved copy uses Close so its signed visit can be retired
        // without taking the full snapshot (and its publication receipt) apart.
        .sheet(item:$emojiVisit){visit in
            UpdateEmojiSheet { symbol in
                guard phase == .active, session.ownsForegroundSignIn(session.api,epoch:visit.account),
                      visit.draft==key, !busy, !frozen, queue.isEmpty else{return}
                if let part=visit.part {
                    guard let original=plan.queuedText(part) else{return}
                    if let value=appendUpdateEmoji(original,symbol){plan.editQueued(part,text:value)}
                    else{problem="This emoji won’t fit. Each part can contain 5,000 characters."}
                }else if let value=appendUpdateEmoji(bodyText,symbol){bodyText=value}
                else{problem="This emoji won’t fit. Each part can contain 5,000 characters."}
            }
        }
        .sheet(isPresented:$editingLabels){UpdatesPostLabelsView(session:session,language:draftLanguage,topics:draftTopics){lang,topics in
            draftLanguage=lang;draftTopics=topics
        }}
        .sheet(item:$savedCopyVisit){visit in
            UpdatesSavedCopyReviewView(session:session,visit:visit,onAbsent:{confirmed in
                guard session.ownsForegroundSignIn(session.api,epoch:visit.epoch) else{return}
                savedCopyVisit=nil;draftRevision=nil;savedEditor=nil;durableVisit=nil
                problem=confirmed ? "The reviewed saved copy is gone. Your current editor is unchanged." : "No saved draft. Your current editor is unchanged."
            })
        }.onChange(of:phase){_,state in if state != .active{savedCopyVisit=nil;emojiVisit=nil;journalReady=false}}
        .confirmationDialog("Leave the editor?",isPresented:$confirmClose,titleVisibility:.visible){
            Button("Discard unsaved changes",role:.destructive){retireSharedDraft();dismiss()};Button("Keep editing",role:.cancel){}
        }message:{Text("Unsaved text, labels and attachment changes will be discarded. Closing does not cancel a send already submitted.")}
        .opacity(phase == .active ? 1 : 0).onDisappear{submission?.cancel()}
        .task(id:probe.uuidString+session.sessionGeneration.uuidString+(phase == .active ? "-active":"-idle")){await checkPriorReceipt()}
        .confirmationDialog("Cancel the unconfirmed send?",isPresented:$confirmCancelSend,titleVisibility:.visible){
            Button("Cancel pending send",role:.destructive){resolveReceipt(cancel:true)};Button("Keep receipt",role:.cancel){}
        }message:{Text("If the server already published it, the post stays. Otherwise this prevents that send from publishing later.")}
        .alert("Replace your current editor?",isPresented:$confirmRestore){
            Button("Keep editing",role:.cancel){}
            Button("Load saved draft",action:readDraft)
        }message:{Text("Unsaved changes are replaced only after the saved draft is retrieved.")}
        .confirmationDialog("Add media",isPresented:$mediaChoices,titleVisibility:.visible){
            Button("Choose from Photos"){openPicker(photos:true)}
            Button("Browse Files"){openPicker(photos:false)}
            Button("Cancel",role:.cancel){}
        }message:{Text("Selected items upload privately before you post. Choose JPEG, PNG, or MP4, up to 10 MiB each.")}
        .photosPicker(isPresented:$photoLibrary,selection:$photos,maxSelectionCount:max(1,8-attachments.count),
                      selectionBehavior:.ordered,matching:.any(of:[.images,.videos]),preferredItemEncoding:.compatible)
        .onChange(of:photos){_,items in
            guard !items.isEmpty else{return}
            photos=[];acceptPicked(items.map{.photos($0)})
        }
        .fileImporter(isPresented:$selecting,allowedContentTypes:[.jpeg,.png,.mpeg4Movie],allowsMultipleSelection:true){ result in
            guard case .success(let urls)=result else{pickerScope=nil;return}
            acceptPicked(urls.map{.file($0)})
        }.task(id:mediaStageKey){await stageFirst()}
    }

    private var mediaStageKey:String {
        [queue.first?.id ?? "",retry.uuidString,session.sessionGeneration.uuidString,key,
         phase == .active ? "active":"covered",journalReady ? "checked":"checking",receiptKey ?? "",
         busy ? "working":"idle",frozen ? "frozen":"editable"].joined(separator:":")
    }
    @MainActor private func stageFirst() async {
        guard let chosen=queue.first else{return}
        let c=session.api,e=session.sessionGeneration
        @MainActor func decision()->UpdateMediaPickReview.Stage {
            chosen.review.stage(epoch:session.sessionGeneration,editor:key,foreground:phase == .active,
                journalReady:journalReady,pending:receiptKey != nil,editable:!busy && !frozen,
                available:8-attachments.count,remaining:queue.count)
        }
        @MainActor func owned()->Bool {
            !Task.isCancelled && queue.first?.id==chosen.id && decision() == .ready && session.ownsForegroundSignIn(c,epoch:e)
        }
        switch decision(){
        case .wait:return
        case .discard:queue=[];stageFailed=false;return
        case .ready:break
        }
        guard !stageFailed,owned() else{return}
        @MainActor func cleared() async -> Bool {
            guard owned() else{return false}
            do {
                let pending=try await UpdatePublicationJournal.shared.pending(owner:c.userId,gateway:c.baseURL)
                guard owned() else{return false}
                if pending==nil{return true}
            }catch {guard owned() else{return false}}
            queue=[];journalReady=false;probe=UUID();problem="Review the send receipt before choosing media again."
            return false
        }
        do{
            try await stageReviewedUpdateMedia(cleared:cleared,read:{
                do{return try await chosen.bytes()}catch{throw UpdateSelectionIssue.unreadable}
            },upload:{prepared in
                try await c.uploadUpdateAttachment(bytes:prepared.0,mime:prepared.1,key:chosen.id)
            },attach:{id in
                if !attachments.contains(where:{$0.id==id}){attachments.append(UpdateAttachmentInput(id:id))}
                queue.removeFirst();problem=nil
            })
        }catch{if owned(){
            stageFailed=true;problem=error is UpdateSelectionIssue ? "Couldn’t open this selection as JPEG, PNG, or MP4 up to 10 MiB. Retry or remove this item." :
                "Attachment wasn’t confirmed. Retry uses the same upload identity, or remove it."
        }}
    }
    private enum UpdateSelectionIssue:Error {case unreadable}
    private var showsFeedMediaEntry:Bool {
        mediaEntryEpoch != nil && mediaEntryEpoch==session.sessionGeneration && !dismissedMediaEntry && target.kind == .post && !plan.active
    }
    @ViewBuilder private var feedMediaSources:some View {
        Button("Choose from Photos"){openPicker(photos:true)}.frame(minHeight:44)
            .disabled(!journalReady || receiptKey != nil || busy || frozen || !queue.isEmpty || attachments.count>=8)
        Button("Browse Files"){openPicker(photos:false)}.frame(minHeight:44)
            .disabled(!journalReady || receiptKey != nil || busy || frozen || !queue.isEmpty || attachments.count>=8)
    }
    private func openPicker(photos:Bool) {
        guard phase == .active,journalReady,receiptKey==nil,!busy,!frozen,queue.isEmpty,attachments.count<8,session.ownsForegroundSignIn(session.api,epoch:session.sessionGeneration) else{return}
        dismissedMediaEntry=true
        pickerScope=UpdateMediaPickReview(epoch:session.sessionGeneration,draft:key,slots:8-attachments.count)
        if photos {photoLibrary=true}else{selecting=true}
    }
    private func acceptPicked(_ inputs:[UpdateChosenFile.Source]) {
        defer{pickerScope=nil}
        // A picker can return before the scene resumes. Keep only its opaque
        // handles here; the foreground + signed guard above precedes byte I/O.
        guard let scope=pickerScope else{return}
        switch scope.decide(epoch:session.sessionGeneration,editor:key,available:8-attachments.count,count:inputs.count,
                            editable:!busy && !frozen && receiptKey==nil && queue.isEmpty){
        case .ignore:return
        case .overflow:problem="Choose no more than "+String(8-attachments.count)+" more attachments.";return
        case .accept:break
        }
        queue=inputs.map{UpdateChosenFile(source:$0,review:scope)};stageFailed=false;problem=nil
    }
    private func draftField(_ part:UUID?)->UpdateDraftField {
        UpdateDraftField(epoch:session.sessionGeneration,editor:key,part:part)
    }
    private func textBinding(_ field:UpdateDraftField)->Binding<String> {
        let lease=draft.wrappedValue.field
        return Binding(get:{draft.wrappedValue.field==lease ? (field.text(epoch:session.sessionGeneration,editor:key,body:bodyText,plan:plan) ?? "") : ""},
                set:{value in
            guard draft.wrappedValue.field==lease,session.ownsForegroundSignIn(session.api,epoch:field.epoch) else{return}
            switch field.edit(value,epoch:session.sessionGeneration,editor:key,
                              editable:phase == .active && !frozen && !busy,plan:plan) {
            case .body(let text):bodyText=text
            case .queued(let id,let text):plan.editQueued(id,text:text)
            case nil:break
            }
        })
    }
    @ViewBuilder private var socialEditor:some View {
        if plan.active {Text("Part "+String(plan.current)+" of "+String(plan.total)).font(.caption.weight(.semibold)).foregroundStyle(.secondary)}
        HStack(alignment:.top,spacing:12) {
            if let me=session.viewer,me.id==session.api.userId {
                UpdateAvatar(session:session,author:UpdateAuthor(id:me.id,name:me.name,username:me.username,avatar:me.avatar))
            } else {ChatInk.account.glyph(22).frame(width:36,height:36)}
            VStack(alignment:.leading,spacing:8) {
                Text(session.viewer?.id==session.api.userId ? (session.viewer?.name ?? "You") : "You").font(.headline)
                if target.kind == .repost {Text("Share the original post with your audience.").foregroundStyle(.secondary)}
                else {
                    let field=draftField(nil)
                    TextField(actualTarget.kind == .reply ? "Write your reply…" : (target.kind == .quote ? "Add your thoughts…" : "What’s happening?"),
                    text:textBinding(field),axis:.vertical).font(.title3).lineLimit(3...10).disabled(frozen)
                    .focused($focusedDraft,equals:field).accessibilityIdentifier("updates-draft-body").id(field)
                    if bodyText.unicodeScalars.count>=4500 {Text(String(bodyText.unicodeScalars.count)+" / 5000").font(.caption).monospacedDigit()}
                }
            }.frame(maxWidth:.infinity,alignment:.leading)
        }
        if target.kind != .repost {
            Divider()
            ViewThatFits(in:.horizontal){HStack(spacing:10){composerTools}.fixedSize(horizontal:true,vertical:false);VStack(alignment:.leading){composerTools}}
        }
        if target.kind == .post && plan.active {
            Text("Each part is a separate reply to the first post. Review and send one at a time.").font(.footnote).foregroundStyle(.secondary)
            ForEach(Array(plan.waiting.enumerated()),id:\.element.id) { position,part in
                let field=draftField(part.id)
                VStack(alignment:.leading,spacing:6){
                    let number=position+plan.current+1
                    HStack {Text("Part "+String(number)).font(.headline);Spacer()
                        emojiButton(part:part.id,label:"Append emoji to part "+String(number))
                        Button("Remove"){
                            guard !busy,!frozen,key==field.editor,session.ownsForegroundSignIn(session.api,epoch:field.epoch) else{return}
                            if focusedDraft==field{focusedDraft=nil};plan.removeQueued(part.id)
                        }.disabled(frozen).accessibilityLabel("Remove part "+String(number))
                        .accessibilityIdentifier("updates-remove-part-"+String(number))}
                    TextField("Continue the thought…",text:textBinding(field),axis:.vertical).lineLimit(2...8).disabled(frozen)
                        .focused($focusedDraft,equals:field)
                        .accessibilityLabel("Thread part "+String(number)).accessibilityIdentifier("updates-thread-draft-"+String(number))
                }.padding(14).background(PulseSoftSurface.control,in:RoundedRectangle(cornerRadius:16))
            }
        }
    }
    private func emojiButton(part:UUID?,label:String)->some View {
        Button {
            guard phase == .active,!busy,!frozen,queue.isEmpty,
                  session.ownsForegroundSignIn(session.api,epoch:session.sessionGeneration) else{return}
            emojiVisit=EmojiVisit(account:session.sessionGeneration,draft:key,part:part)
        } label:{Image(systemName:"face.smiling").font(.system(size:21,weight:.regular)).frame(width:44,height:44)}
        .disabled(busy || frozen || !queue.isEmpty).accessibilityLabel(label)
        .accessibilityHint("Adds a character at the end of this part without publishing.")
    }
    @ViewBuilder private var composerTools:some View {
        if !showsFeedMediaEntry {Button{mediaChoices=true}label:{ChatInk.photo.glyph(21).frame(width:44,height:44)}.disabled(!journalReady || receiptKey != nil || frozen || attachments.count>=8 || !queue.isEmpty)
            .accessibilityLabel("Add photos or video")}
        emojiButton(part:nil,label:"Append emoji")
        Button{editingLabels=true}label:{ChatInk.features.glyph(21).frame(width:44,height:44)}.disabled(frozen || !queue.isEmpty)
            .accessibilityLabel("Add language or topics")
        if target.kind == .post && plan.canAppend {
            Button{plan.add()}label:{HStack(spacing:5){ChatInk.plus.glyph(17);Text("Add part")}.frame(minHeight:44)}
                .disabled(frozen || !queue.isEmpty).accessibilityIdentifier("updates-add-part").accessibilityLabel("Add another thread part")
        }
    }
    private func acceptConfirmed(_ publishedID:String?) {
        focusedDraft=nil
        switch plan.confirmed(publishedID) {
        case .finished(let root):
            let destination=confirmedUpdateDestination(threadRoot:root,signedID:publishedID,originalPost:target.kind == .post)
            retireSharedDraft();onPosted(destination)
        case .needsRoot:problem="Your first part was published. Recover its link before sending another part."
        case .next(let next):
            bodyText=next;attachments=[];missing=[];draftRevision=nil;draftLanguage=nil;draftTopics=[];savedEditor=nil;durableVisit=nil
            key=UUID().uuidString;frozen=false;receiptKey=nil;receiptState=nil;receiptNote=nil;journalReady=false
            problem="Part "+String(plan.sent)+" is published. Review and send the next part.";probe=UUID()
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
                guard let d=r.draft else{draftRevision=nil;savedEditor=nil;durableVisit=nil;problem="No saved draft. Your editor is unchanged.";return}
                bodyText=d.body;audience=d.audience.isEmpty ? "connections" : d.audience;attachments=d.media ?? []
                draftRevision=r.revision;draftLanguage=d.language?.isEmpty == false ? d.language:nil;draftTopics=d.topics ?? [];missing=Set(r.unavailableMediaIds)
                savedEditor=UpdateDraftData(body:d.body,audience:d.audience.isEmpty ? "connections":d.audience,language:draftLanguage,media:d.media ?? [],topics:draftTopics)
                recordDurableCopy(r.revision,epoch:e)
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
                draftRevision=saved.revision;savedEditor=v;recordDurableCopy(saved.revision,epoch:e);missing=[];problem="Draft saved."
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
                if state == .committed,prior==key{acceptConfirmed(nil)}else{
                    if prior==key{key=UUID().uuidString;frozen=false}
                    problem=state == .committed ? "Earlier publication confirmed. This editor hasn’t posted anything." : "The server confirmed cancellation. Nothing new was posted."
                }
            }catch{if !Task.isCancelled,session.ownsForegroundSignIn(c,epoch:e){receiptNote="The receipt could not be resolved. Nothing new was sent."}}
        }
    }
    private func submit(recoverRoot:Bool=false){
        let client=session.api,epoch=session.sessionGeneration,sendTarget=actualTarget
        guard (recoverRoot ? (canRecoverRoot && !busy && journalReady) : canSend),session.ownsForegroundSignIn(client,epoch:epoch) else{return}
        frozen=true;busy=true;focusedDraft=nil
        submission=Task{@MainActor in defer{busy=false}
            do{let postID = try await client.publishTextUpdate(clientId:key,body:bodyText,audience:audience,target:sendTarget,media:attachments,draft:UpdateDraftSettings(revision:draftRevision,language:draftLanguage,topics:draftTopics),stillAuthorized:{session.ownsForegroundSignIn(client,epoch:epoch)})
                guard !Task.isCancelled,session.ownsForegroundSignIn(client,epoch:epoch) else{return};acceptConfirmed(postID)
            }catch{if !Task.isCancelled {
                let f=error as? PulseAPIClient.Failure
                if f?.status == 409,f?.message?.contains("Draft changed")==true{problem="Draft changed on another device. Cancel the unconfirmed send before revising it; your edits are intact."}
                else if f?.status==400,f?.message?.contains("available interest categories")==true{problem="A post topic is no longer available. Cancel the unconfirmed send, then remove or replace it in Post labels."}
                else if sendTarget.kind == .reply,f?.status==404{problem="This discussion is unavailable. Check your send receipt before trying again."}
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
            else { Text(String(author.name.prefix(1)).uppercased()).font(.subheadline.weight(.semibold)) }
        }.frame(width:36,height:36).clipShape(Circle()).accessibilityHidden(true)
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
    case write,share(UpdatePublicationKind),manage(UpdateOwnerTarget),report(String,UUID)
    var id:String{switch self{case .write:return "write";case .share(let kind):return "share:"+kind.rawValue;case .manage(let target):return "owner:"+target.id;case .report(let id,let epoch):return "report:"+id+":"+epoch.uuidString}}
}
private struct UpdateDiscussionSheet:View{
    @ObservedObject var session:PulseSession
    let root:String,onPrivateLike:(String,Bool)->Void,onEdited:()->Void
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
    @State private var fullPost:UpdateNote?
    @State private var likeJob:Task<Void,Never>?
    @State private var liking=false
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
    private func clear(){likeJob?.cancel();likeJob=nil;liking=false;fullPost=nil;result=nil;message=nil;busy=true}
    private func toggleLike(){
        guard !liking,let p=verifiedPage,let current=fullPost,p.parent.confirms(current) else{return}
        let client=session.api,epoch=session.sessionGeneration,scope=key,after = !current.nodded
        liking=true
        likeJob=Task{@MainActor in
            do {try await client.markUpdate(root,signal:.nod,enabled:after)
                guard !Task.isCancelled,key==scope,verifiedPage != nil,session.ownsForegroundSignIn(client,epoch:epoch) else{return}
                fullPost?.nodded=after;onPrivateLike(root,after)
            } catch {
                guard !Task.isCancelled,key==scope,session.ownsForegroundSignIn(client,epoch:epoch) else{return}
                saveNotice="Your like wasn’t confirmed. Refresh to check the current state."
            }
            liking=false
        }
    }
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
            Section {
                HStack(spacing:10){UpdateAvatar(session:session,author:page.parent.author);Text(page.parent.author.name).font(.headline)}
                if let full=fullPost,page.parent.confirms(full) {
                    if !full.body.isEmpty {Text(full.body).font(.body)}
                    if !full.media.isEmpty {UpdateImages(session:session,items:full.media)}
                    if full.kind=="quote" {Text(full.original.map{$0.author.name+": "+$0.body+($0.truncated==true ? "…" : "")} ?? "Original unavailable").font(.subheadline).foregroundStyle(.secondary)}
                    ViewThatFits(in:.horizontal){
                        HStack(spacing:8){postTools(full);Spacer(minLength:4);UpdateLikeControl(liked:full.nodded,enabled:!liking,onChange:toggleLike)}
                        VStack(alignment:.leading,spacing:4){postTools(full);UpdateLikeControl(liked:full.nodded,enabled:!liking,onChange:toggleLike)}
                    }
                } else {
                    if !page.parent.body.isEmpty{Text(page.parent.body+(page.parent.hasMore ? "…" : "")).font(.body)}
                    Text("Full post unavailable. Showing the verified preview.").font(.caption).foregroundStyle(.secondary)
                }
            } header:{Text("Post")}
            Text("Replies").font(.headline).accessibilityAddTraits(.isHeader)
            if page.items.isEmpty{Text("No replies you can see on this page.")}
            ForEach(page.items){note in VStack(alignment:.leading){
                HStack{UpdateAvatar(session:session,author:note.author);Text(note.author.name).fontWeight(.bold)}
                if !note.body.isEmpty{Text(note.body)}
                if !note.media.isEmpty{UpdateImages(session:session,items:note.media)}
                Button { open(.write) } label: {
                    HStack(spacing:6){ChatInk.reply.glyph(16);Text("Reply to original post")}
                        .frame(maxWidth:.infinity,minHeight:44,alignment:.leading).contentShape(Rectangle())
                }.buttonStyle(.borderless).accessibilityLabel("Reply to original post").accessibilityIdentifier("updates-reply-original-"+note.id)
                .accessibilityHint("Replies go to the original post. Replies to individual replies aren’t supported.")
                DisclosureGroup("Reply actions") {VStack(alignment:.leading,spacing:6){
                Text("Replies go to the original post. Replies to individual replies aren’t supported.")
                    .font(.footnote).foregroundStyle(.secondary).fixedSize(horizontal:false,vertical:true)
                ReplyLibraryControl(session:session,target:UpdateSavedReplyTarget(root:root,reply:note.id),epoch:session.sessionGeneration,saved:note.saved){status in
                    saveNotice=status;clear();refresh=UUID()
                }
                if note.author.id==session.api.userId{Button("Manage your reply"){open(.manage(UpdateOwnerTarget(id:note.id,kind:note.kind,isPublic:note.audience=="public")))}}
                else{Button("Report reply"){open(.report(note.id,session.sessionGeneration))}}
                }.frame(maxWidth:.infinity,alignment:.leading)}
            }}
        }
        HStack{
            if history.count>1 || (!history.isEmpty && !clipped){Button("Previous"){clear();headAfterSend=false;reportReceived=false;history.removeLast()}.buttonStyle(.borderless)}
            else if clipped{Button("First page"){first()}.buttonStyle(.borderless)}
            Spacer();Button("Refresh"){clear();refresh=UUID()}.buttonStyle(.borderless);Spacer()
            if let next=verifiedPage?.next{Button("Next"){clear();headAfterSend=false;reportReceived=false;history.append(next)
                if history.count>32{history.removeFirst();clipped=true}}.buttonStyle(.borderless)}
        }.disabled(busy)
    }.listStyle(.plain).scrollContentBackground(.hidden).background(PulseSoftSurface.floor).tint(PulseSoftSurface.accent)
    .navigationTitle("Post").navigationBarTitleDisplayMode(.inline).toolbar{
        ToolbarItem(placement:.cancellationAction){Button("Close"){dismiss()}}
        ToolbarItem(placement:.confirmationAction){Button("Reply"){open(.write)}.disabled(verifiedPage==nil)}
    }}.privacySensitive().opacity(phase == .active && session.isForeground ? 1 : 0)
    .sheet(item:$tool){child in
        switch child {
        case .write:UpdateTextComposer(target:UpdateTarget(kind:.reply,post:root),session:session,onPosted:{ _ in
            first(afterSend:true);tool=nil
        })
        case .share(let kind):UpdateTextComposer(target:UpdateTarget(kind:kind,post:root),session:session,onPosted:{_ in
            saveNotice=kind == .quote ? "Quote published." : "Repost published.";tool=nil;refresh=UUID()
        })
        case .report(let id,let epoch):UpdateReportSheet(session:session,post:id,epoch:epoch,replyRoot:root,onSent:{reportReceived=true;tool=nil})
        case .manage(let target):UpdateOwnerSheet(session:session,target:target,onClose:{changed in
            if changed{onEdited()};tool=nil
        })
        }
    }.onDisappear{likeJob?.cancel();likeJob=nil;liking=false}.onChange(of:phase){_,p in
        if p != .active {clear();switch tool{case .manage?,.report?:tool=nil;default:break}}
    }.task(id:key){
        let client=session.api,epoch=session.sessionGeneration,expected=key
        clear()
        guard readable else{return}
        do{let detail=try? await client.readDiscussionPost(root)
            try Task.checkCancellation();guard key==expected,session.ownsForegroundSignIn(client,epoch:epoch) else{return}
            let page=try await client.readUpdateThread(UpdateThreadWindow(root:root,order:order,cursor:cursor))
            guard !Task.isCancelled,key==expected,session.ownsForegroundSignIn(client,epoch:epoch) else{return}
            fullPost=detail.flatMap{page.parent.confirms($0) ? $0 : nil};result=page;busy=false
            try await Task.sleep(nanoseconds:60_000_000_000)
            guard !Task.isCancelled,key==expected,session.ownsForegroundSignIn(client,epoch:epoch) else{return}
            // Never keep the old page actionable beyond its lease. Reload the same scope.
            clear();refresh=UUID()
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
    @ViewBuilder private func postTools(_ post:UpdateNote)->some View {
        Button{open(.write)}label:{HStack(spacing:5){ChatInk.message.glyph(17);Text("Reply")}.fixedSize().frame(minHeight:44)}.buttonStyle(.plain)
        if post.kind == "post" {
            Menu {Button("Repost"){open(.share(.repost))};Button("Quote"){open(.share(.quote))}} label:{HStack(spacing:5){ChatInk.repost.glyph(17);Text("Repost")}.fixedSize().frame(minHeight:44)}
        }
    }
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
