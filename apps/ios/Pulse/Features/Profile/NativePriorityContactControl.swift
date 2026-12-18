import SwiftUI

private let priorityReviewLifetime:Duration = .seconds(22)

@MainActor
private func writeReviewedPriority(_ api:PulseAPIClient, peer:String, enabled:Bool, revision:Int,
    connection:Int,modern:Bool,durable:Bool,owns:()->Bool) async throws -> NativePriorityContactReceipt {
    let operation=modern ? UUID().uuidString.lowercased() : nil
    guard owns() else{throw CancellationError()}
    let intent=operation.flatMap{durable ? PriorityRecoveryIntent(peer:peer,enabled:enabled,revision:revision,
        connectionRevision:connection,operationId:$0) : nil}
    let journal=PulsePriorityRecoveryJournal(owner:api.userId,gateway:api.baseURL)
    if let intent{try journal.record(intent)}
    guard owns() else{throw CancellationError()}
    let current:NativePriorityContactReceipt
    do {
        current=try await api.setNativePriorityContact(peer:peer,enabled:enabled,revision:revision,
            connectionRevision:connection,operation:operation)
    }catch is CancellationError{throw CancellationError()}
    catch {
        guard let operation,owns() else{throw error}
        let fresh=try? await api.nativePriorityContact(peer:peer)
        guard owns(),let fresh,fresh.confirmsOperation(operation,reviewed:revision,connection:connection,desired:enabled) else{throw error}
        current=fresh
    }
    guard owns() else{throw CancellationError()}
    if let intent,intent.matches(current){try journal.remove(intent)}
    return current
}

@MainActor
private struct PriorityRecoveryPanel:View {
    let api:PulseAPIClient
    let peer:String?
    let visible:Bool
    let revision:UUID
    let owns:()->Bool
    let onReload:()->Void
    @Binding var hasPending:Bool
    @State private var pending:PriorityRecoveryIntent?
    @State private var message:String?
    private struct Work:Equatable {
        let choice:PriorityRecoveryIntent
        let retry:Bool
        let cancel:Bool
    }
    @State private var work:Work?
    private var journal:PulsePriorityRecoveryJournal{.init(owner:api.userId,gateway:api.baseURL)}

    var body:some View {
        if visible {
            VStack(alignment:.leading,spacing:4) {
                if let message{Text(message).font(.caption).foregroundStyle(.secondary)}
                if let pending{
                    Button("Check earlier change"){work=Work(choice:pending,retry:false,cancel:false)}
                    if pending.cancelRequested==true{
                        Button("Retry cancellation"){work=Work(choice:pending,retry:true,cancel:false)}
                    }else{
                        Button("Retry same choice"){work=Work(choice:pending,retry:true,cancel:false)}
                        Button("Cancel pending change"){work=Work(choice:pending,retry:false,cancel:true)}
                    }
                }
            }.disabled(work != nil)
            .task(id:revision){
                refreshJournal()
                if let pending{await resolve(Work(choice:pending,retry:false,cancel:false))}
            }
            .task(id:work){
                guard let work else{return}
                defer{if self.work==work{self.work=nil}}
                await resolve(work)
            }
        }
    }
    private func refreshJournal() {
        guard owns() else{return}
        do{
            let saved=try journal.pending()
            hasPending=saved != nil
            pending=saved.flatMap{peer==nil || peer==$0.peer ? $0 : nil}
            if saved != nil && pending==nil{message="Check the earlier change in Priority Contacts settings."}
        }catch{
            hasPending=true;pending=nil;message="Couldn’t read Priority Contacts recovery."
        }
    }
    private func resolve(_ request:Work) async {
        guard owns() else{return}
        do{
            guard try journal.pending()==request.choice else{refreshJournal();return}
            var intent=request.choice
            if request.cancel{intent.cancelRequested=true;try journal.record(intent)}
            var value=try await api.nativePriorityContact(peer:intent.peer)
            guard owns() else{return}
            if !intent.matches(value),!intent.superseded(value),(request.retry||request.cancel),value.priorityRecoveryVersion==1 {
                value=try await api.setNativePriorityContact(peer:intent.peer,enabled:intent.enabled,
                    revision:intent.revision,connectionRevision:intent.connectionRevision,operation:intent.operationId,
                    cancel:intent.cancelRequested==true)
            }
            guard owns() else{return}
            if intent.matches(value){
                try journal.remove(intent)
                if value.operation?.cancelled==true{message="Pending Priority Contacts change cancelled."}
                else if intent.cancelRequested==true{message="The change had already been applied."}
                else{message="Priority Contacts change confirmed."}
                onReload()
            }else if intent.superseded(value){
                try journal.remove(intent);message="This contact changed. Review the current setting."
                onReload()
            }else{message="The earlier change hasn’t been confirmed."}
        }catch is CancellationError{return}
        catch{if owns(){message="Couldn’t check the earlier change."}}
        refreshJournal()
    }
}

@MainActor
struct NativePriorityContactControl: View {
    @ObservedObject var session: PulseSession
    let peer: String
    @Environment(\.scenePhase) private var scenePhase
    @State private var receipt: NativePriorityContactReceipt?
    @State private var receiptDeadline:ContinuousClock.Instant?
    @State private var reviewedAPI: PulseAPIClient?
    @State private var reviewedEpoch: UUID?
    @State private var request: Task<Void, Never>?
    @State private var message: String?
    @State private var generation = UUID()
    @State private var recoveryRevision=UUID()
    @State private var profileReload=UUID()
    @State private var recoveryPending=false

    var body: some View {
        let api=session.api,epoch=session.sessionGeneration
        VStack(alignment: .leading, spacing: 6) {
            PriorityRecoveryPanel(api:api,peer:peer,visible:owns(api,epoch),revision:recoveryRevision,
                owns:{owns(api,epoch)},onReload:{profileReload=UUID()},hasPending:$recoveryPending)
                .id("\(epoch):\(api.baseURL.absoluteString):\(peer)")
            if let state = receipt, let api = reviewedAPI, let epoch = reviewedEpoch, owns(api, epoch),
                receiptDeadline.map({ $0 > ContinuousClock().now }) == true,
                state.eligible, state.userId == session.viewer?.id, state.peerId == peer {
                HStack {
                    Text("Priority contact").accessibilityHidden(true)
                    Spacer(minLength: 12)
                    Toggle("Priority contact", isOn: Binding(get: { state.enabled }, set: { apply($0, state: state) }))
                        .toggleStyle(SettingsJewelToggleStyle(accent: PulseTheme.emberGlowTop))
                        .disabled(request != nil || recoveryPending || state.connectionRevision == nil || scenePhase != .active)
                }
                Text("Direct alerts can come through Quiet Hours. Chat mute and Do Not Disturb still apply.")
                    .font(.caption)
                    .foregroundStyle(.secondary)
                if state.connectionRevision == nil {
                    Text("This server can show priority settings but cannot change them.").font(.caption).foregroundStyle(.secondary)
                }
                if let message {
                    Text(message).font(.caption).foregroundStyle(.secondary)
                }
            }
        }
        .task(id: "\(session.sessionGeneration):\(session.api.baseURL.absoluteString):\(peer):\(scenePhase):\(profileReload)") {
            guard scenePhase == .active else { return }
            let api = session.api, epoch = session.sessionGeneration
            while !Task.isCancelled && owns(api, epoch) {
                if request == nil {
                    let ticket = generation
                    let started=ContinuousClock().now
                    let next = try? await api.nativePriorityContact(peer: peer)
                    if owns(api, epoch) && ticket == generation && request == nil {
                        adopt(next,started:started);reviewedAPI = api; reviewedEpoch = epoch
                    }
                }
                do { try await Task.sleep(nanoseconds: 15_000_000_000) } catch { return }
            }
        }
        .task(id:receiptDeadline) {
            guard let deadline=receiptDeadline else{return}
            do{try await ContinuousClock().sleep(until:deadline,tolerance:.zero)}catch{return}
            guard !Task.isCancelled,receiptDeadline==deadline else{return}
            receipt=nil;receiptDeadline=nil
        }
        .onDisappear { reset() }
        .onChange(of: session.sessionGeneration) { _, _ in reset() }
        .onChange(of: peer) { _, _ in reset() }
        .onChange(of: scenePhase) { _, state in if state != .active { reset() } }
        .onChange(of: session.api.baseURL) { _, _ in reset() }
    }

    private func owns(_ api: PulseAPIClient, _ epoch: UUID) -> Bool {
        !Task.isCancelled && scenePhase == .active && session.sessionGeneration == epoch && api.userId == session.viewer?.id &&
            session.api.baseURL == api.baseURL && session.api.authToken == api.authToken && api.authToken?.isEmpty == false
    }

    private func apply(_ enabled: Bool, state: NativePriorityContactReceipt) {
        guard request == nil,!recoveryPending,scenePhase == .active,state.eligible, enabled != state.enabled,
              receiptDeadline.map({ $0 > ContinuousClock().now }) == true,
              let connectionRevision=state.connectionRevision, receipt?.connectionRevision==connectionRevision,
              receipt?.revision==state.revision, receipt?.peerId==state.peerId,
              let api = reviewedAPI, let epoch = reviewedEpoch, owns(api, epoch) else { return }
        let ticket = UUID()
        generation = ticket
        message = nil
        request = Task {
            defer{if generation==ticket{request=nil;recoveryRevision=UUID()}}
            do {
                guard owns(api,epoch),scenePhase == .active else{return}
                let started=ContinuousClock().now
                let accepted=try await writeReviewedPriority(api,peer:peer,enabled:enabled,revision:state.revision,
                    connection:connectionRevision,modern:state.priorityOperationVersion==1,durable:state.priorityRecoveryVersion==1) {
                    owns(api,epoch) && generation==ticket
                }
                if owns(api, epoch) && generation == ticket { adopt(accepted,started:started) }
            } catch {
                guard owns(api, epoch), generation == ticket else { return }
                message = "The priority setting wasn’t confirmed."
                let started=ContinuousClock().now
                let fresh = try? await api.nativePriorityContact(peer: peer)
                if owns(api, epoch) && generation == ticket { adopt(fresh,started:started) }
            }
        }
    }

    private func adopt(_ next:NativePriorityContactReceipt?,started:ContinuousClock.Instant) {
        let deadline=started.advanced(by:priorityReviewLifetime)
        receipt=deadline > ContinuousClock().now ? next : nil
        receiptDeadline=receipt == nil ? nil : deadline
    }

    private func reset() {
        generation = UUID()
        request?.cancel()
        request = nil
        receipt = nil; receiptDeadline=nil; reviewedAPI = nil; reviewedEpoch = nil
        message = nil
    }
}

@MainActor
struct NativePriorityContactsPanel:View{
    @ObservedObject var session:PulseSession
    @Environment(\.scenePhase) private var scenePhase
    @State private var expanded=false
    @State private var adding=false
    @State private var searchDraft=""
    @State private var search=""
    private var normalizedSearch:String{searchDraft.trimmingCharacters(in:.whitespacesAndNewlines)}
    @State private var busy=false
    @State private var page:NativePriorityListReceipt?
    @State private var previousCursors: [String] = []
    @State private var requestedCursor = ""
    @State private var confirmation: String?
    @State private var pageDeadline:ContinuousClock.Instant?
    @State private var pageAPI:PulseAPIClient?
    @State private var pageEpoch:UUID?
    @State private var error:String?
    @State private var reviewed:NativePriorityListEntry?
    @State private var confirming=false
    @State private var visibility=UUID()
    @State private var pageRequest=UUID()
    @State private var hintRefresh:Task<Void,Never>?
    @State private var recoveryRevision=UUID()
    @State private var recoveryPending=false

    var body:some View{
        let api=session.api,epoch=session.sessionGeneration,ticket=visibility
        VStack(alignment:.leading,spacing:6){
            Text("Manage which contacts can reach you during Quiet Hours. Chat mute and Do Not Disturb still apply.")
                .font(.caption).foregroundStyle(.secondary)
            Button(expanded ? "Hide priority contacts" : "Manage priority contacts"){
                expanded.toggle()
                if expanded{Task{await load(nil)}}else{
                    visibility=UUID();hintRefresh?.cancel();hintRefresh=nil
                    adding=false;page=nil;pageDeadline=nil;error=nil;reviewed=nil;confirming=false;search="";searchDraft=""
                    resetListNavigation()
                }
            }.disabled(busy)
            if expanded && scenePhase == .active{
                PriorityRecoveryPanel(api:api,peer:nil,visible:current(api,epoch,ticket),revision:recoveryRevision,
                    owns:{current(api,epoch,ticket)},onReload:{Task{await load(nil)}},hasPending:$recoveryPending)
                    .id("\(epoch):\(api.baseURL.absoluteString):\(ticket)")
                Button(adding ? "Back to priority contacts" : "Add a priority contact"){
                    adding.toggle();searchDraft=search;visibility=UUID();hintRefresh?.cancel();hintRefresh=nil
                    page=nil;pageDeadline=nil;reviewed=nil;confirming=false;error=nil
                    resetListNavigation()
                    Task{await load(nil)}
                }.disabled(busy)
                TextField("Name or @username",text:Binding(get:{searchDraft},set:{value in
                    searchDraft=String(String.UnicodeScalarView(Array(value.unicodeScalars
                        .filter{!CharacterSet.controlCharacters.contains($0)}.prefix(64))))
                    reviewed=nil;confirming=false
                })).textFieldStyle(.roundedBorder).submitLabel(.search).autocorrectionDisabled()
                    .onSubmit{if normalizedSearch != search{submitSearch(normalizedSearch)}}
                    .disabled(busy)
                HStack {
                    Button("Search"){submitSearch(normalizedSearch)}.disabled(busy || normalizedSearch==search)
                    if !search.isEmpty || !searchDraft.isEmpty {
                        Button("Clear search"){submitSearch("")}.disabled(busy)
                    }
                }
                if !search.isEmpty{Text("Results for “"+search+"”").font(.caption).foregroundStyle(.secondary)}
                if busy{ProgressView("Updating priority contacts…")}
                if let confirmation {
                    Label(confirmation, systemImage: "checkmark.seal")
                        .font(.caption).foregroundStyle(.primary)
                }
                if let error{Text(error).font(.caption).foregroundStyle(.secondary)}
                if let page=freshPage(),let api=pageAPI,let epoch=pageEpoch,current(api,epoch,visibility){
                    if page.entries.isEmpty{
                        Text(!page.after.isEmpty ? "No more contacts." :
                            (!search.isEmpty ? "No matching contacts." :
                                (adding ? "No other eligible contacts." : "No priority contacts."))).font(.caption)
                    }
                    ForEach(page.entries){entry in
                        Button((adding ? "Add " : "Remove ")+entry.label){
                            if freshPage()?.entries.contains(where:{ $0.peerId==entry.peerId &&
                                $0.revision==entry.revision && $0.connectionRevision==entry.connectionRevision })==true {
                                reviewed=entry;confirming=true
                            }
                        }.disabled(busy || normalizedSearch != search || recoveryPending || entry.connectionRevision == nil)
                    }
                    if let next=page.next{
                        Button("Next contacts") {
                            guard let displayed = freshPage(), displayed.next == next else { return }
                            let trail = Array((previousCursors + [displayed.after]).suffix(32))
                            Task { if visibility == ticket { await load(next, previous: trail) } }
                        }.disabled(busy || normalizedSearch != search)
                    }
                }
                if let previous = previousCursors.last {
                    Button("Previous contacts") {
                        let trail = Array(previousCursors.dropLast())
                        Task { if visibility == ticket { await load(previous, previous: trail) } }
                    }.disabled(busy || normalizedSearch != search)
                }
                if !busy && normalizedSearch == search {
                    Button("Refresh contacts") {
                        let cursor = requestedCursor, trail = previousCursors
                        Task { if visibility == ticket { await load(cursor, previous: trail, keepConfirmation: true) } }
                    }
                }
            }
        }
        .confirmationDialog(adding ? "Add priority contact?" : "Remove priority contact?",
            isPresented:$confirming,titleVisibility:.visible,presenting:reviewed){entry in
            Button(adding ? "Add" : "Remove",role:adding ? nil : .destructive){Task{await apply(entry)}}
        }message:{entry in
            Text(adding ? "Direct alerts from "+entry.label+" can come through Quiet Hours." :
                entry.label+" can still message you. Quiet Hours will apply normally.")
        }
        .onChange(of:scenePhase){_,phase in
            visibility=UUID();hintRefresh?.cancel();hintRefresh=nil
            page=nil;pageDeadline=nil;reviewed=nil;confirming=false;error=nil
            search="";searchDraft=""
            resetListNavigation()
            if phase == .active && expanded{Task{await load(nil)}}
        }
        .onChange(of:session.api.baseURL){_,_ in
            visibility=UUID();hintRefresh?.cancel();hintRefresh=nil
            page=nil;pageDeadline=nil;pageAPI=nil;pageEpoch=nil;reviewed=nil;confirming=false;error=nil
            search="";searchDraft=""
            resetListNavigation()
            if expanded && scenePhase == .active{Task{await load(nil)}}
        }
        .task(id:pageDeadline) {
            guard let deadline=pageDeadline else{return}
            do{try await ContinuousClock().sleep(until:deadline,tolerance:.zero)}catch{return}
            guard !Task.isCancelled,pageDeadline==deadline,expanded,scenePhase == .active else{return}
            page=nil;pageDeadline=nil;reviewed=nil;confirming=false
            error="Refresh priority contacts before continuing."
        }
        .task(id:"\(expanded):\(adding):\(scenePhase):\(session.sessionGeneration)") {
            guard expanded,scenePhase == .active else{return}
            while !Task.isCancelled {
                do{try await Task.sleep(for:.seconds(15))}catch{return}
                refreshVisiblePage()
            }
        }
        .onChange(of:session.inboxRefreshTick){_,_ in refreshVisiblePage()}
        .onDisappear{
            visibility=UUID();hintRefresh?.cancel();hintRefresh=nil
            page=nil;pageDeadline=nil;reviewed=nil;confirming=false;search="";searchDraft=""
            resetListNavigation()
        }
        .onChange(of:busy){_,isBusy in
            if !isBusy && expanded && scenePhase == .active && page == nil && error == nil {
                Task{await load(nil)}
            }
        }
    }

    private func current(_ api:PulseAPIClient,_ epoch:UUID,_ ticket:UUID)->Bool{
        !Task.isCancelled && expanded && scenePhase == .active && session.sessionGeneration==epoch
            && visibility==ticket && session.viewer?.id==api.userId && session.api.baseURL==api.baseURL
            && session.api.authToken==api.authToken && api.authToken?.isEmpty==false
    }
    private func freshPage()->NativePriorityListReceipt? {
        guard let page,(page.search ?? "")==search,let deadline=pageDeadline,deadline>ContinuousClock().now else{return nil}
        return page
    }
    private func adopt(_ received:NativePriorityListReceipt,api:PulseAPIClient,epoch:UUID,started:ContinuousClock.Instant) {
        let deadline=started.advanced(by:priorityReviewLifetime)
        guard deadline>ContinuousClock().now else{
            page=nil;pageDeadline=nil;reviewed=nil;confirming=false
            error="Refresh priority contacts before continuing."
            return
        }
        page=received;pageAPI=api;pageEpoch=epoch;pageDeadline=deadline;error=nil
    }
    private func fetch(_ after:String?,api:PulseAPIClient,epoch:UUID,ticket:UUID) async throws{
        let available=adding,requested=search
        let started=ContinuousClock().now
        let receipt=try await api.nativePriorityContacts(after:after,available:available,search:requested)
        if current(api,epoch,ticket) && adding==available && search==requested{adopt(receipt,api:api,epoch:epoch,started:started)}
    }
    private func refreshVisiblePage(){
        let api=session.api, epoch=session.sessionGeneration, ticket=visibility
        guard hintRefresh == nil, !busy, freshPage() != nil,current(api,epoch,ticket) else{return}
        hintRefresh=Task { @MainActor in
            defer { if visibility==ticket { hintRefresh=nil } }
            do { try await Task.sleep(nanoseconds:2_000_000_000) } catch { return }
            guard !busy,current(api,epoch,ticket),let snapshot=freshPage() else{return}
            let request=pageRequest, available=adding, requested=search
            let cursor=snapshot.after.isEmpty ? nil : snapshot.after
            let started=ContinuousClock().now
            guard let received=try? await api.nativePriorityContacts(after:cursor,available:available,search:requested),
                  !busy,current(api,epoch,ticket),pageRequest==request,adding==available,search==requested else{return}
            adopt(received,api:api,epoch:epoch,started:started)
            if let reviewed,!received.entries.contains(where: {
                $0.peerId==reviewed.peerId && $0.revision==reviewed.revision &&
                    $0.connectionRevision==reviewed.connectionRevision && $0.label==reviewed.label
            }){
                self.reviewed=nil;confirming=false
                error="This contact changed. Review the updated list."
            }
        }
    }
    private func submitSearch(_ value:String){
        guard !busy,current(session.api,session.sessionGeneration,visibility) else{return}
        search=value
        searchDraft=value
        visibility=UUID();hintRefresh?.cancel();hintRefresh=nil
        page=nil;pageDeadline=nil;reviewed=nil;confirming=false;error=nil
        Task{await load(nil)}
    }
    private func resetListNavigation() {
        requestedCursor = ""
        previousCursors = []
        confirmation = nil
    }
    private func load(_ after: String?, previous: [String] = [], keepConfirmation: Bool = false) async {
        let api=session.api,epoch=session.sessionGeneration,ticket=visibility
        guard !busy,current(api,epoch,ticket) else{return}
        requestedCursor = after ?? ""
        previousCursors = previous
        if !keepConfirmation { confirmation = nil }
        pageRequest=UUID();page=nil;pageDeadline=nil;error=nil;reviewed=nil;busy=true
        defer{busy=false}
        do{try await fetch(requestedCursor.isEmpty ? nil : requestedCursor,api:api,epoch:epoch,ticket:ticket)}catch{
            if current(api,epoch,ticket){self.error="Couldn’t load priority contacts."}
        }
    }
    private func apply(_ entry:NativePriorityListEntry)async{
        let enabled=adding
        let ticket=visibility
        guard let api=pageAPI,let epoch=pageEpoch,!busy,!recoveryPending,normalizedSearch==search,
              current(api,epoch,ticket),let connectionRevision=entry.connectionRevision,
              let shown=freshPage(),shown.entries.contains(where:{$0.peerId==entry.peerId&&$0.revision==entry.revision &&
                  $0.connectionRevision==connectionRevision&&$0.label==entry.label}) else{return}
        pageRequest=UUID();page=nil;pageDeadline=nil;reviewed=nil;error=nil;busy=true
        defer{busy=false;recoveryRevision=UUID()}
        var confirmed=false
        do{
            _=try await writeReviewedPriority(api,peer:entry.peerId,enabled:enabled,revision:entry.revision,
                connection:connectionRevision,modern:shown.priorityOperationVersion==1,durable:shown.priorityRecoveryVersion==1) {
                current(api,epoch,ticket)
            }
            confirmed=true
        }catch is CancellationError{return}
        catch{}
        guard current(api,epoch,ticket) else{return}
        if confirmed { confirmation = enabled ? "Priority contact added." : "Priority contact removed." }
        do{
            try await fetch(nil,api:api,epoch:epoch,ticket:ticket)
            if !confirmed,current(api,epoch,ticket){
                error=freshPage() != nil ? "The change wasn’t confirmed. Review the current list." :
                    "The change wasn’t confirmed. Refresh before trying again."
            }
        }catch{
            if current(api,epoch,ticket){
                self.error=confirmed ? "Couldn’t reload the list. Refresh contacts." : "The change wasn’t confirmed. Refresh before trying again."
            }
        }
    }
}

@MainActor
struct ConnectionRecoveryPanel:View {
    let api:PulseAPIClient
    let peer:String?
    let visible:Bool
    let revision:UUID
    let owns:()->Bool
    let onReload:()->Void
    var onOpenProfile:((String)->Void)?=nil
    @State private var verifiedPeer:String?
    @State private var nextChoice:ConnectionRecoveryIntent?
    @State private var pending:ConnectionRecoveryIntent?
    @State private var message:String?
    private struct Work:Equatable {
        let choice:ConnectionRecoveryIntent
        let retry:Bool
        let cancel:Bool
    }
    @State private var work:Work?
    private var journal:PulseConnectionRecoveryJournal{.init(owner:api.userId,gateway:api.baseURL)}

    var body:some View {
        if visible {
            VStack(alignment:.leading,spacing:4) {
                if let message{Text(message).font(.caption).foregroundStyle(.secondary)}
                if let pending{
                    Button("Check earlier change"){work=Work(choice:pending,retry:false,cancel:false)}
                    if peer != nil{
                        if pending.cancelRequested==true{
                            Button("Retry cancellation"){work=Work(choice:pending,retry:true,cancel:false)}
                        }else{
                            Button("Retry same choice"){work=Work(choice:pending,retry:true,cancel:false)}
                            Button("Cancel pending change"){work=Work(choice:pending,retry:false,cancel:true)}
                        }
                    }else{
                        if let onOpenProfile,verifiedPeer==pending.peer{
                            Button("Review on their profile"){if owns(){onOpenProfile(pending.peer)}}
                        }
                        if let nextChoice {
                            Button("Next pending change"){
                                self.pending=nextChoice;verifiedPeer=nil;message=nil
                                work=Work(choice:nextChoice,retry:false,cancel:false)
                            }
                        }
                    }
                }
            }.disabled(work != nil)
            .task(id:revision){
                refreshJournal()
                if let pending{await resolve(Work(choice:pending,retry:false,cancel:false))}
            }
            .task(id:work){
                guard let work else{return}
                defer{if self.work==work{self.work=nil}}
                await resolve(work)
            }
        }
    }
    private func refreshJournal() {
        guard owns() else{return}
        do{
            let previous=pending
            if let previous,let stillPending=try journal.pending(peer:previous.peer){pending=stillPending}
            else{pending=try journal.pending(peer:peer)}
            if peer==nil{nextChoice=try pending.flatMap{try journal.pending(afterPeer:$0.peer)}}else{nextChoice=nil}
        }catch{
            pending=nil;message="Couldn’t recover the earlier connection request."
        }
    }
    private func resolve(_ request:Work) async {
        guard owns() else{return}
        verifiedPeer=nil
        do{
            guard try journal.pending(peer:request.choice.peer)==request.choice else{refreshJournal();return}
            var intent=request.choice
            if request.cancel{intent.cancelRequested=true;try journal.record(intent)}
            guard var value=try await api.anuxevePair(intent.peer) else{
                if owns(){message="The earlier connection is currently unavailable."}
                refreshJournal();return
            }
            guard owns() else{return}
            if !intent.matches(value),!intent.superseded(value),(request.retry||request.cancel),value.recoveryFence==intent.reviewedFence {
                value=try await api.anuxeveChange(intent.peer,action:intent.action,revision:intent.revision,
                    operation:intent.operationId,fence:intent.reviewedFence,cancelPending:intent.cancelRequested==true)
            }
            guard owns() else{return}
            if intent.matches(value){
                try journal.remove(intent)
                if value.operation?.cancelled==true{message="Pending connection change cancelled."}
                else if intent.cancelRequested==true{message="The change had already been applied."}
                else{message="Earlier connection change confirmed."}
                onReload()
            }else if intent.superseded(value){
                try journal.remove(intent);message="The connection changed. Review its current state."
                onReload()
            }else{verifiedPeer=intent.peer;message="The earlier change hasn’t been confirmed."}
        }catch is CancellationError{return}
        catch{if owns(){message="Couldn’t check the earlier change."}}
        refreshJournal()
    }
}
