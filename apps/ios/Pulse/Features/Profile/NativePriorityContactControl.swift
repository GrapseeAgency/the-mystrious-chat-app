import SwiftUI

private let priorityReviewLifetime:Duration = .seconds(22)

@MainActor
private func writeReviewedPriority(_ api:PulseAPIClient, peer:String, enabled:Bool, revision:Int,
    connection:Int, modern:Bool, owns:()->Bool) async throws -> NativePriorityContactReceipt {
    let operation=modern ? UUID().uuidString.lowercased() : nil
    guard owns() else{throw CancellationError()}
    do {
        return try await api.setNativePriorityContact(peer:peer,enabled:enabled,revision:revision,
            connectionRevision:connection,operation:operation)
    }catch is CancellationError{throw CancellationError()}
    catch {
        guard let operation,owns() else{throw error}
        let fresh=try? await api.nativePriorityContact(peer:peer)
        if owns(),let fresh,fresh.confirmsOperation(operation,reviewed:revision,connection:connection,desired:enabled) {
            return fresh
        }
        throw error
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

    var body: some View {
        VStack(alignment: .leading, spacing: 6) {
            if let state = receipt, let api = reviewedAPI, let epoch = reviewedEpoch, owns(api, epoch),
                receiptDeadline.map({ $0 > ContinuousClock().now }) == true,
                state.eligible, state.userId == session.viewer?.id, state.peerId == peer {
                Toggle("Priority contact", isOn: Binding(get: { state.enabled }, set: { apply($0, state: state) }))
                    .disabled(request != nil || state.connectionRevision == nil || scenePhase != .active)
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
        .task(id: "\(session.sessionGeneration):\(session.api.baseURL.absoluteString):\(peer):\(scenePhase)") {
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
        guard request == nil, scenePhase == .active, state.eligible, enabled != state.enabled,
              receiptDeadline.map({ $0 > ContinuousClock().now }) == true,
              let connectionRevision=state.connectionRevision, receipt?.connectionRevision==connectionRevision,
              receipt?.revision==state.revision, receipt?.peerId==state.peerId,
              let api = reviewedAPI, let epoch = reviewedEpoch, owns(api, epoch) else { return }
        let ticket = UUID()
        generation = ticket
        message = nil
        request = Task {
            defer { if generation == ticket { request = nil } }
            do {
                guard owns(api,epoch),scenePhase == .active else{return}
                let started=ContinuousClock().now
                let accepted=try await writeReviewedPriority(api,peer:peer,enabled:enabled,revision:state.revision,
                    connection:connectionRevision,modern:state.priorityOperationVersion==1) {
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
    @State private var busy=false
    @State private var page:NativePriorityListReceipt?
    @State private var pageDeadline:ContinuousClock.Instant?
    @State private var pageAPI:PulseAPIClient?
    @State private var pageEpoch:UUID?
    @State private var error:String?
    @State private var reviewed:NativePriorityListEntry?
    @State private var confirming=false
    @State private var visibility=UUID()
    @State private var pageRequest=UUID()
    @State private var hintRefresh:Task<Void,Never>?

    var body:some View{
        VStack(alignment:.leading,spacing:6){
            Text("Manage which contacts can reach you during Quiet Hours. Chat mute and Do Not Disturb still apply.")
                .font(.caption).foregroundStyle(.secondary)
            Button(expanded ? "Hide priority contacts" : "Manage priority contacts"){
                expanded.toggle()
                if expanded{Task{await load(nil)}}else{
                    visibility=UUID();hintRefresh?.cancel();hintRefresh=nil
                    adding=false;page=nil;pageDeadline=nil;error=nil;reviewed=nil
                }
            }.disabled(busy)
            if expanded && scenePhase == .active{
                Button(adding ? "Back to priority contacts" : "Add a priority contact"){
                    adding.toggle();visibility=UUID();hintRefresh?.cancel();hintRefresh=nil
                    page=nil;pageDeadline=nil;reviewed=nil;confirming=false;error=nil
                    Task{await load(nil)}
                }.disabled(busy)
                if busy{ProgressView("Updating priority contacts…")}
                if let error{Text(error).font(.caption).foregroundStyle(.secondary)}
                if let page=freshPage(),let api=pageAPI,let epoch=pageEpoch,current(api,epoch,visibility){
                    if page.entries.isEmpty{
                        Text(!page.after.isEmpty ? "No more contacts." :
                            (adding ? "No other eligible contacts." : "No priority contacts.")).font(.caption)
                    }
                    ForEach(page.entries){entry in
                        Button((adding ? "Add " : "Remove ")+entry.label){
                            if freshPage()?.entries.contains(where:{ $0.peerId==entry.peerId &&
                                $0.revision==entry.revision && $0.connectionRevision==entry.connectionRevision })==true {
                                reviewed=entry;confirming=true
                            }
                        }.disabled(busy || entry.connectionRevision == nil)
                    }
                    if let next=page.next{
                        Button("Next contacts"){if freshPage()?.next==next{Task{await load(next)}}}.disabled(busy)
                    }
                }
                if !busy{Button("Refresh from start"){Task{await load(nil)}}}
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
            if phase == .active && expanded{Task{await load(nil)}}
        }
        .onChange(of:session.api.baseURL){_,_ in
            visibility=UUID();hintRefresh?.cancel();hintRefresh=nil
            page=nil;pageDeadline=nil;pageAPI=nil;pageEpoch=nil;reviewed=nil;confirming=false;error=nil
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
        guard let deadline=pageDeadline,deadline>ContinuousClock().now else{return nil}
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
        let available=adding
        let started=ContinuousClock().now
        let receipt=try await api.nativePriorityContacts(after:after,available:available)
        if current(api,epoch,ticket) && adding==available{adopt(receipt,api:api,epoch:epoch,started:started)}
    }
    private func refreshVisiblePage(){
        let api=session.api, epoch=session.sessionGeneration, ticket=visibility
        guard hintRefresh == nil, !busy, freshPage() != nil,current(api,epoch,ticket) else{return}
        hintRefresh=Task { @MainActor in
            defer { if visibility==ticket { hintRefresh=nil } }
            do { try await Task.sleep(nanoseconds:2_000_000_000) } catch { return }
            guard !busy,current(api,epoch,ticket),let snapshot=freshPage() else{return}
            let request=pageRequest, available=adding
            let cursor=snapshot.after.isEmpty ? nil : snapshot.after
            let started=ContinuousClock().now
            guard let received=try? await api.nativePriorityContacts(after:cursor,available:available),
                  !busy,current(api,epoch,ticket),pageRequest==request,adding==available else{return}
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
    private func load(_ after:String?)async{
        let api=session.api,epoch=session.sessionGeneration,ticket=visibility
        guard !busy,current(api,epoch,ticket) else{return}
        pageRequest=UUID();page=nil;pageDeadline=nil;error=nil;reviewed=nil;busy=true
        defer{busy=false}
        do{try await fetch(after,api:api,epoch:epoch,ticket:ticket)}catch{
            if current(api,epoch,ticket){self.error="Couldn’t load priority contacts."}
        }
    }
    private func apply(_ entry:NativePriorityListEntry)async{
        let enabled=adding
        let ticket=visibility
        guard let api=pageAPI,let epoch=pageEpoch,!busy,current(api,epoch,ticket),let connectionRevision=entry.connectionRevision,
              let shown=freshPage(),shown.entries.contains(where:{$0.peerId==entry.peerId&&$0.revision==entry.revision&&$0.connectionRevision==connectionRevision}) else{return}
        pageRequest=UUID();page=nil;pageDeadline=nil;reviewed=nil;error=nil;busy=true
        defer{busy=false}
        var confirmed=false
        do{
            _=try await writeReviewedPriority(api,peer:entry.peerId,enabled:enabled,revision:entry.revision,
                connection:connectionRevision,modern:shown.priorityOperationVersion==1) {
                current(api,epoch,ticket)
            }
            confirmed=true
        }catch is CancellationError{return}
        catch{}
        guard current(api,epoch,ticket) else{return}
        do{
            try await fetch(nil,api:api,epoch:epoch,ticket:ticket)
            if !confirmed,current(api,epoch,ticket){
                error=freshPage() != nil ? "The change wasn’t confirmed. Review the current list." :
                    "The change wasn’t confirmed. Refresh before trying again."
            }
        }catch{
            if current(api,epoch,ticket){
                error=confirmed ? "Couldn’t refresh priority contacts." : "The change wasn’t confirmed. Refresh before trying again."
            }
        }
    }
}
