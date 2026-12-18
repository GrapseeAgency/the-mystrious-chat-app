import SwiftUI

private struct ReportHistoryReadKey:Hashable{
    let page:UpdateReportReviewPage
    let revision,epoch:UUID
    let active:Bool
}
private func reportStamp(_ value:String)->String{updateCaseDate(value)?.formatted(date:.abbreviated,time:.shortened) ?? "Date unavailable"}

struct UpdatesReportHistoryView:View{
    @ObservedObject var session:PulseSession
    let epoch:UUID
    @Environment(\.scenePhase) private var phase
    @Environment(\.dismiss) private var dismiss
    @State private var trail=[UpdateReportReviewPage()]
    @State private var refresh=UUID()
    @State private var page:UpdateReportHistory?
    @State private var note:String?
    @State private var expanded:String?
    @State private var busy=true
    private var current:Bool{phase == .active && session.ownsForegroundSignIn(session.api,epoch:epoch)}
    private var request:UpdateReportReviewPage{trail.last ?? UpdateReportReviewPage()}
    private var key:ReportHistoryReadKey{ReportHistoryReadKey(page:request,revision:refresh,epoch:epoch,active:current)}
    var body:some View{
        NavigationStack{List{
            Text("These are your private receipts. Reviewed means the report was examined; it doesn’t tell you what action was taken.").font(.footnote)
            if busy{ProgressView().accessibilityLabel("Checking reports")}
            if let note{Text(note)}
            if let page,current,page.requestedCursor==request.cursor,page.requestedAfter==request.after{
                if page.items.isEmpty{Text("No retained reports on this page.")}
                ForEach(page.items){item in
                    VStack(alignment:.leading,spacing:4){
                        Text(item.status=="reviewed" ? "Reviewed" : "Received").font(.headline)
                        Text("Filed: "+reportStamp(item.submittedAt)).font(.subheadline)
                        if let at=item.reviewedAt{Text("Reviewed: "+reportStamp(at)).font(.subheadline)}
                        Button(expanded==item.postId ? "Hide update reference" : "Update ending "+String(item.postId.suffix(8))){
                            expanded=expanded==item.postId ? nil : item.postId
                        }.buttonStyle(.borderless)
                        if expanded==item.postId{Text(item.postId).font(.caption)}
                    }
                }
                if let older=page.older{Button("Older reports"){self.page=nil;trail=Array((trail+[older]).suffix(32))}}
            }
            if trail.count>1{Button("Previous page"){page=nil;trail.removeLast()}}
            if !request.cursor.isEmpty{Button("First page"){page=nil;trail=[UpdateReportReviewPage()]}}
        }.id(request).navigationTitle("Reports I filed").toolbar{
            ToolbarItem(placement:.cancellationAction){Button("Close"){dismiss()}}
            ToolbarItem(placement:.confirmationAction){Button("Refresh"){page=nil;refresh=UUID()}.disabled(busy)}
        }}.privacySensitive().opacity(current ? 1:0)
        .task(id:key){
            let stamp=key,client=session.api
            page=nil;expanded=nil;note=nil;busy=true
            guard current else{return}
            do{
                let fresh=try await client.readUpdateReportHistory(stamp.page)
                guard !Task.isCancelled,key==stamp,session.ownsForegroundSignIn(client,epoch:epoch) else{return}
                page=fresh;busy=false
                try await Task.sleep(nanoseconds:60_000_000_000)
                guard !Task.isCancelled,key==stamp,current else{return}
                page=nil;expanded=nil;note="Refresh to see the current status of your reports."
            }catch{
                guard !Task.isCancelled,key==stamp,current else{return}
                page=nil;busy=false
                note=(error as? PulseAPIClient.Failure)?.status==409 ? "This page expired. Open the first page." :
                       "Your reports could not be checked. No saved copy is shown."
            }
        }
    }
}
