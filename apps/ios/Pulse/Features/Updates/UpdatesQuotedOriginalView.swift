import SwiftUI

struct UpdatesQuotedOriginalView:View{
    @ObservedObject var session:PulseSession
    let target:UpdateQuoteTarget
    let entryEpoch:UUID
    @Environment(\.scenePhase) private var scene
    @Environment(\.dismiss) private var dismiss
    @State private var source:UpdateQuotedSource?
    @State private var failed=false
    @State private var retry=UUID()
    private var current:Bool{scene == .active && session.ownsForegroundSignIn(session.api,epoch:entryEpoch)}
    var body:some View{NavigationStack{ScrollView{
        VStack(alignment:.leading,spacing:10){
            if let value=source,current{
                Text(value.author.name).fontWeight(.bold)
                Text(value.audience=="public" ? "Public":"Connections").font(.caption).foregroundStyle(.secondary)
                if !value.body.isEmpty{Text(value.body)}
                if !value.media.isEmpty{UpdateImages(session:session,items:value.media)}
            }else if failed && current{Text("The original could not be confirmed. No saved copy is shown.");Button("Check again"){retry=UUID()}}
            else if current{ProgressView().accessibilityLabel("Checking the quoted update")}
        }.frame(maxWidth:.infinity,alignment:.leading).padding()
    }.navigationTitle("Original update").toolbar{ToolbarItem(placement:.cancellationAction){Button("Back to feed"){dismiss()}}}}
    .privacySensitive().opacity(current ? 1:0).task(id:session.sessionGeneration.uuidString+retry.uuidString+(current ? "-active":"-inactive")){
        source=nil;failed=false
        let api=session.api,epoch=entryEpoch
        while !Task.isCancelled,current,session.ownsForegroundSignIn(api,epoch:epoch){
            do{
                let value=try await api.readQuotedUpdate(target)
                guard !Task.isCancelled,current,session.ownsForegroundSignIn(api,epoch:epoch) else{return}
                source=value
            }catch{if !Task.isCancelled,session.ownsForegroundSignIn(api,epoch:epoch){source=nil;failed=true};return}
            do{try await Task.sleep(nanoseconds:45_000_000_000)}catch{return}
        }
    }}
}
