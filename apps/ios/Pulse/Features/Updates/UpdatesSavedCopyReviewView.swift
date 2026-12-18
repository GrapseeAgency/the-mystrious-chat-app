import SwiftUI

struct UpdateSavedCopyVisit:Identifiable {
    let id=UUID(),epoch:UUID
}

struct UpdatesSavedCopyReviewView:View {
    @ObservedObject var session:PulseSession
    let visit:UpdateSavedCopyVisit,onAbsent:(Bool)->Void
    @Environment(\.dismiss) private var dismiss
    @Environment(\.scenePhase) private var phase
    @State private var proof:UpdateDraftWindow?
    @State private var busy=true
    @State private var loading=UUID()
    @State private var problem:String?
    @State private var clearing:Task<Void,Never>?
    private var current:Bool{phase == .active && session.ownsForegroundSignIn(session.api,epoch:visit.epoch)}
    var body:some View{NavigationStack{List{
        if busy{ProgressView().accessibilityLabel("Checking the saved copy")}
        if let p=proof,let d=p.draft{
            Section("Saved on your account"){
                Text(d.audience=="public" ? "Audience: Public" : "Audience: Connections").font(.caption)
                Text(d.body.isEmpty ? "No draft text" : d.body)
                if let language=d.language,!language.isEmpty{Text("Language: "+language)}
                if let topics=d.topics,!topics.isEmpty{Text("Topics: "+topics.joined(separator:", "))}
                ForEach(Array((d.media ?? []).enumerated()),id:\.element.id){i,m in
                    let status=p.unavailableMediaIds.contains(m.id) ? " · Unavailable" : ""
                    Text("Attachment "+String(i+1)+status+(m.description.isEmpty ? "" : ": "+m.description)).font(.footnote)
                }
            }
            Section{
                Button("Delete saved copy",role:.destructive){clear(p.revision)}.disabled(!current || busy)
                Text("Deleting this saved copy will not change the open editor or a published update.").font(.footnote).foregroundStyle(.secondary)
            }
        }
        if let problem{Section{Text(problem);Button("Check saved copy"){loading=UUID()}.disabled(busy || !current)}}
    }.navigationTitle("Review saved copy").toolbar{
        ToolbarItem(placement:.cancellationAction){Button("Close"){dismiss()}.disabled(busy)}
    }}.privacySensitive().opacity(current ? 1:0).interactiveDismissDisabled(busy)
    .task(id:loading.uuidString+(current ? "-active":"-idle")){
        let api=session.api;proof=nil;problem=nil;busy=true
        guard current else{return}
        do{
            let r=try await api.readUpdateDraft()
            guard !Task.isCancelled,current,session.ownsForegroundSignIn(api,epoch:visit.epoch) else{return}
            busy=false;if r.draft==nil{onAbsent(false)}else{proof=r}
        }catch{if !Task.isCancelled,current{busy=false;problem="The saved copy could not be checked. Your editor is unchanged."}}
    }.task(id:(proof.map{String($0.revision)} ?? "")+(busy ? "busy":"idle")){
        guard !busy,let p=proof else{return};do{try await Task.sleep(nanoseconds:60_000_000_000)}catch{return}
        if current,!busy,proof?.revision==p.revision{proof=nil;problem="This review expired. Check the saved copy again."}
    }.onDisappear{clearing?.cancel()}}
    private func clear(_ revision:Int64){
        let api=session.api;guard current,!busy,proof?.revision==revision else{return}
        busy=true;clearing=Task{@MainActor in
            do{
                let pending=try await UpdatePublicationJournal.shared.pending(owner:api.userId,gateway:api.baseURL)
                guard !Task.isCancelled,current,session.ownsForegroundSignIn(api,epoch:visit.epoch) else{return}
                if pending != nil{busy=false;proof=nil;problem="Return to the editor and check the pending send before changing a saved copy.";return}
                try await api.clearReviewedUpdateDraft(expected:revision)
                guard !Task.isCancelled,current,session.ownsForegroundSignIn(api,epoch:visit.epoch) else{return}
                busy=false;onAbsent(true)
            }catch{
                guard !Task.isCancelled,current,session.ownsForegroundSignIn(api,epoch:visit.epoch) else{return}
                busy=false;proof=nil;problem=(error as? PulseAPIClient.Failure)?.status==409 ?
                    "The saved copy changed. Check it again; your editor is unchanged." :
                    "Clearance was not confirmed. Check the saved copy before trying again."
            }
        }
    }
}
