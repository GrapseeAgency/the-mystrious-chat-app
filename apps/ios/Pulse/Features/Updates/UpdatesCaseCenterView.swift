import SwiftUI

private func caseState(_ code:String)->String{
    switch code{case "eligible":return "Eligible to appeal";case "pending":return "Appeal received"
    case "accepted":return "Appeal accepted";case "denied":return "Appeal not granted";default:return "Case closed"}
}
private func caseStamp(_ text:String)->String{updateCaseDate(text)?.formatted(date:.abbreviated,time:.shortened) ?? "Date unavailable"}

struct UpdatesCaseCenterView:View {
    @ObservedObject var session:PulseSession
    let epoch:UUID
    @Environment(\.scenePhase) private var phase
    @Environment(\.dismiss) private var dismiss
    @State private var scope=UpdateCaseScope.active
    @State private var trail=[""]
    @State private var refresh=UUID()
    @State private var selected:UpdateCaseTarget?
    @State private var page:UpdateAuthorCases?
    @State private var busy=true
    @State private var note:String?
    private var current:Bool{phase == .active && session.ownsForegroundSignIn(session.api,epoch:epoch)}
    private var cursor:String{trail.last ?? ""}
    private var readKey:String{scope.rawValue+":"+cursor+":"+refresh.uuidString+":"+(selected?.id ?? "")+(current ? ":active":":inactive")}
    var body:some View{
        NavigationStack{
            if let selected{
                UpdateCaseDetailView(session:session,epoch:epoch,target:selected,back:{self.selected=nil}).id(selected.id)
            }else{
                List{
                    Text("Only the status of your updates is shown, not reports or staff details.").font(.footnote)
                    Picker("Cases",selection:Binding(get:{scope},set:{v in if v != scope{page=nil;scope=v;trail=[""]}})){
                        ForEach(UpdateCaseScope.allCases){v in Text(v.label).tag(v)}
                    }.pickerStyle(.segmented)
                    if busy{ProgressView().accessibilityLabel("Checking cases")}
                    if let note{Text(note)}
                    if let page,page.scope==scope.rawValue,page.requestedCursor==cursor,current{
                        if page.items.isEmpty{Text(scope == .active ? "No active holds on this page." : "No submitted appeals on this page.")}
                        ForEach(page.items){item in Button{
                            self.page=nil;selected=item.target
                        }label:{VStack(alignment:.leading){
                            Text(caseState(item.status)+" · "+caseStamp(item.heldAt))
                            Text("Update ending "+String(item.postId.suffix(8))).font(.caption).foregroundStyle(.secondary)
                        }}}
                        if let next=page.next{Button("Older"){self.page=nil;trail=Array((trail+[next]).suffix(32))}}
                    }
                    if trail.count>1{Button("Previous"){page=nil;trail.removeLast()}}
                    if !cursor.isEmpty{Button("First page"){page=nil;trail=[""]}}
                }.navigationTitle("My moderation cases").toolbar{
                    ToolbarItem(placement:.cancellationAction){Button("Close"){dismiss()}}
                    ToolbarItem(placement:.confirmationAction){Button("Refresh"){page=nil;refresh=UUID()}.disabled(busy)}
                }
            }
        }.privacySensitive().opacity(current ? 1:0)
        .task(id:readKey){
            let client=session.api,stamp=readKey
            page=nil;note=nil;busy=true
            guard current,selected==nil else{return}
            do{
                let p=try await client.readUpdateCases(UpdateCaseRequest(scope:scope,cursor:cursor))
                guard !Task.isCancelled,current,readKey==stamp,session.ownsForegroundSignIn(client,epoch:epoch) else{return}
                page=p;busy=false
                try await Task.sleep(nanoseconds:60_000_000_000)
                guard !Task.isCancelled,current,readKey==stamp else{return}
                page=nil;note="This page expired. Refresh its current cases."
            }catch{
                guard !Task.isCancelled,current,readKey==stamp else{return}
                page=nil;busy=false
                switch (error as? PulseAPIClient.Failure)?.status{
                case 404:note="Author appeals aren’t available on this server."
                case 409:note="This page expired. Open the first page."
                default:note="Cases could not be checked. No saved copy is shown."
                }
            }
        }
    }
}

private struct UpdateCaseDetailView:View {
    @ObservedObject var session:PulseSession
    let epoch:UUID,target:UpdateCaseTarget,back:()->Void
    @Environment(\.scenePhase) private var phase
    @State private var proof:UpdateAuthorCase?
    @State private var note:String?
    @State private var statement=""
    @State private var refresh=UUID()
    @State private var busy=true
    @State private var discard=false
    @State private var sending:Task<Void,Never>?
    private var current:Bool{phase == .active && session.ownsForegroundSignIn(session.api,epoch:epoch)}
    private var text:String{statement.trimmingCharacters(in:.whitespacesAndNewlines)}
    private var reviewTaskID: String {
        refresh.uuidString + (current ? "-active" : "-inactive")
    }
    private var expiryTaskID: String {
        let status = proof?.status ?? ""
        return status + refresh.uuidString + (busy ? "busy" : "idle")
    }
    private var invalidStatement: Bool {
        !(1...1000).contains(text.unicodeScalars.count) || text.utf8.contains(0)
    }

    var body: some View {
        detailList
            .navigationTitle("My update case")
            .toolbar {
                ToolbarItem(placement: .cancellationAction) {
                    Button("Back to cases") {
                        if statement.isEmpty { back() } else { discard = true }
                    }.disabled(busy)
                }
            }
            .privacySensitive()
            .opacity(current ? 1 : 0)
            .interactiveDismissDisabled(busy || !statement.isEmpty)
            .confirmationDialog("Discard unsent appeal?", isPresented: $discard, titleVisibility: .visible) {
                Button("Discard and return", role: .destructive, action: back)
                Button("Keep editing", role: .cancel) {}
            }
            .task(id: reviewTaskID) { await readCurrentCase() }
            .task(id: expiryTaskID) { await expireCurrentProof() }
            .onDisappear { sending?.cancel() }
    }

    private var detailList: some View {
        List {
            if busy { ProgressView().accessibilityLabel("Checking case") }
            if let p = proof, current { currentDetails(p) }
            if let note { Text(note) }
            Button("Check case") { proof = nil; refresh = UUID() }.disabled(busy || !current)
        }
    }

    @ViewBuilder
    private func currentDetails(_ p: UpdateAuthorCase) -> some View {
        Section {
            Text(caseState(p.status))
            Text("Update ending " + String(p.postId.suffix(8)))
            Text("Held: " + caseStamp(p.heldAt))
            if let date = p.submittedAt { Text("Submitted: " + caseStamp(date)) }
            if let date = p.resolvedAt { Text("Resolved: " + caseStamp(date)) }
        }
        if p.status == "eligible" { appealEditor }
        else if p.status == "accepted" { Text("Removing this hold does not change your audience or other access rules.").font(.footnote) }
    }

    @ViewBuilder
    private var appealEditor: some View {
        TextField("Why should this hold be reviewed?", text: $statement, axis: .vertical)
            .lineLimit(3...6).disabled(busy)
        Text("\(text.unicodeScalars.count) / 1,000").font(.caption)
        Text("Only send text you intend the review team to read. Leaving the app clears unsent text.").font(.footnote)
        Button("Submit appeal", action: submit).disabled(busy || invalidStatement)
    }

    @MainActor
    private func readCurrentCase() async {
        let api = session.api
        proof = nil; note = nil; busy = true
        guard current else { statement = ""; return }
        do {
            let response = try await api.readUpdateCase(target)
            guard !Task.isCancelled, current, session.ownsForegroundSignIn(api, epoch: epoch) else { return }
            proof = response
            if response.status != "eligible" { statement = "" }
            busy = false
        } catch {
            guard !Task.isCancelled, current else { return }
            busy = false
            note = (error as? PulseAPIClient.Failure)?.status == 404
                ? "This case is no longer available." : "Could not confirm the current case."
        }
    }

    @MainActor
    private func expireCurrentProof() async {
        guard proof != nil, !busy else { return }
        do { try await Task.sleep(nanoseconds: 60_000_000_000) } catch { return }
        if current, !busy {
            proof = nil; note = "The case review expired. Check its current status before sending."
        }
    }
    private func submit(){
        guard current,!busy,proof?.status=="eligible" else{return}
        let api=session.api,value=text;busy=true
        sending=Task{@MainActor in
            do{
                let r=try await api.submitUpdateAppeal(target,statement:value)
                guard !Task.isCancelled,current,session.ownsForegroundSignIn(api,epoch:epoch) else{return}
                proof=r;statement="";busy=false;note=nil
            }catch{
                guard !Task.isCancelled,current,session.ownsForegroundSignIn(api,epoch:epoch) else{return}
                busy=false;proof=nil
                switch (error as? PulseAPIClient.Failure)?.status{
                case 404:note="This case is no longer available."
                case 409:note="The hold changed or an appeal already exists. Check the current case."
                default:note="Submission wasn’t confirmed. Check this case before trying again."
                }
            }
        }
    }
}
