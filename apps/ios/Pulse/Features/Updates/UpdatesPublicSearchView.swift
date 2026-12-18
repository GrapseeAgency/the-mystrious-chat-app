import SwiftUI

struct UpdatesPublicSearchView:View {
    @ObservedObject var session:PulseSession
    let onClose:()->Void
    @State private var draft=""
    @State private var opened=""
    @State private var risingEpoch:UUID?
    @State private var submitted:UpdateSearchRequest?
    @State private var trail:[String]=[]
    @State private var page:UpdateSearchPage?
    @State private var error:String?
    @State private var generation=UUID()
    @State private var display=UUID()
    @State private var busy=false
    @State private var job:Task<Void,Never>?
    @FocusState private var editing:Bool
    private var phrase:String{draft.trimmingCharacters(in:.whitespacesAndNewlines)}
    private var canSearch:Bool{(2...100).contains(phrase.unicodeScalars.count) && !phrase.unicodeScalars.contains(where:{$0.value==0})}
    var body:some View{Group{if let epoch=risingEpoch{UpdatesRisingTopicsView(session:session,epoch:epoch,back:{risingEpoch=nil}).id(epoch)}else{searchBody}}}
    private var searchBody:some View{NavigationStack{List{
        Section{
            TextField("Words or a phrase",text:$draft).focused($editing).submitLabel(.search).autocorrectionDisabled()
                .onSubmit{start()}.onChange(of:draft){_,_ in clear()}
            Button("Search"){start()}.disabled(!canSearch || busy)
            if submitted==nil{Button("Browse rising public topics"){let epoch=session.sessionGeneration
                guard session.ownsForegroundSignIn(session.api,epoch:epoch) else{return};editing=false;clear();risingEpoch=epoch}}
        }footer:{Text("Find public posts and quotes from the past 90 days. Your searches aren’t saved here.")}
        if busy{ProgressView().accessibilityLabel("Checking public updates")}
        if let error{Text(error).foregroundStyle(.secondary)}
        if let seed=submitted{
            if !opened.isEmpty{
                Button("Back to results"){fetch(seed,trail)}
                if let note=page?.items.first{
                    Section{
                        Text(note.author.name).fontWeight(.semibold)
                        if !note.body.isEmpty{Text(note.body)}
                        if !note.media.isEmpty{UpdateImages(session:session,items:note.media)}
                        if let original=note.original{
                            Text("Quoted · "+original.author.name).fontWeight(.semibold);Text(original.body)
                        }else if note.originalUnavailable{Text("Original update unavailable.").foregroundStyle(.secondary)}
                    }
                }else if !busy{Button("Check again"){fetch(seed,trail,opened)}}
            }else{
                if let page{
                    if page.items.isEmpty{Text("No matching public updates.").foregroundStyle(.secondary)}
                    ForEach(page.items){note in
                        Button{fetch(seed,trail,note.id)}label:{VStack(alignment:.leading,spacing:3){
                            Text(note.author.name).fontWeight(.semibold)
                            Text(note.body.isEmpty ? (note.kind=="quote" ? "Quoted update" : "Media update") : note.body).lineLimit(3)
                        }.frame(maxWidth:.infinity,alignment:.leading)}.buttonStyle(.plain)
                    }
                }
                HStack{
                    if !trail.isEmpty{Button("Previous"){fetch(seed,Array(trail.dropLast()))}.buttonStyle(.borderless)}
                    Spacer();Button("Refresh"){fetch(seed,trail)}.buttonStyle(.borderless);Spacer()
                    if let next=page?.next{Button("Next"){fetch(seed,trail+[next])}.buttonStyle(.borderless)}
                }.disabled(busy)
            }
        }
    }.navigationTitle("Search public updates").navigationBarTitleDisplayMode(.inline)
    .toolbar{ToolbarItem(placement:.cancellationAction){Button("Done",action:onClose)}}}
    .onDisappear{clear()}
    .task(id:display){
        guard page != nil else{return}
        do{try await Task.sleep(nanoseconds:60_000_000_000)}catch{return}
        if !Task.isCancelled{page=nil;error="This view has expired. Refresh to recheck access."}
    }}
    private func clear(){
        job?.cancel();generation=UUID();display=UUID();busy=false;page=nil;submitted=nil;trail=[];opened="";error=nil
    }
    private func start(){guard canSearch,!busy else{return};editing=false;fetch(UpdateSearchRequest(query:phrase,requestId:UUID().uuidString),[])}
    private func fetch(_ seed:UpdateSearchRequest,_ path:[String],_ id:String=""){
        let client=session.api,epoch=session.sessionGeneration,ticket=UUID()
        guard session.ownsForegroundSignIn(client,epoch:epoch) else{clear();return}
        job?.cancel();generation=ticket;display=UUID();page=nil;error=nil;busy=true;opened=id;submitted=seed;trail=path
        var input=seed;input.cursor=id.isEmpty ? (path.last ?? "") : "";input.openId=id
        job=Task{@MainActor in
            do{let result=try await client.searchPublicUpdates(input)
                guard !Task.isCancelled,generation==ticket,session.ownsForegroundSignIn(client,epoch:epoch) else{return}
                page=result;display=UUID();busy=false
            }catch{
                guard !Task.isCancelled,generation==ticket,session.ownsForegroundSignIn(client,epoch:epoch) else{return}
                busy=false;page=nil
                switch (error as? PulseAPIClient.Failure)?.status{
                case 404:self.error="This update is no longer in this search."
                case 409:self.error="This search page expired. Start a new search."
                case 429:self.error="Too many searches. Wait a minute and try again."
                default:self.error="Search is unavailable. No saved copy is shown."
                }
            }
        }
    }
}
