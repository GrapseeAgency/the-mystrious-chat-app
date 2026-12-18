import SwiftUI

private struct PublicTrendReadKey:Equatable{
    let request:UpdateTrendRequest?
    let revision,epoch:UUID
    let active:Bool
}
struct UpdatesRisingTopicsView:View{
    @ObservedObject var session:PulseSession
    let epoch:UUID,back:()->Void
    @Environment(\.scenePhase) private var phase
    @FocusState private var editing:Bool
    @State private var draft=""
    @State private var topic=""
    @State private var opened=""
    @State private var seed:UpdateTrendRequest?
    @State private var page:UpdateTrendPage?
    @State private var trail=[""]
    @State private var refresh=UUID()
    @State private var busy=false
    @State private var problem:String?
    private var current:Bool{phase == .active && session.ownsForegroundSignIn(session.api,epoch:epoch)}
    private var language:String{draft.trimmingCharacters(in:.whitespacesAndNewlines).lowercased()}
    private var validTag:Bool{UpdateTrendRequest.acceptsLanguage(language)}
    private var request:UpdateTrendRequest?{
        guard var r=seed else{return nil};r.topic=topic;r.cursor=opened.isEmpty ? (trail.last ?? "") : "";r.openId=opened;return r
    }
    private var key:PublicTrendReadKey{PublicTrendReadKey(request:request,revision:refresh,epoch:epoch,active:current)}
    private var result:UpdateTrendPage?{
        guard current,let p=page,let r=request,p.requestId==r.requestId,p.language==r.language,p.topic==r.topic,
              p.requestedCursor==r.cursor,p.openId==r.openId else{return nil};return p
    }
    private func directory(){topic="";opened="";trail=[""];page=nil}
    private func begin(){guard current,validTag else{return};editing=false;directory();seed=UpdateTrendRequest(requestId:UUID().uuidString,language:language)}
    private func leave(){
        if !opened.isEmpty{page=nil;opened=""}else if !topic.isEmpty{directory()}else{back()}
    }
    var body:some View{
        NavigationStack{List{
            if topic.isEmpty{
                Section{
                    Text("Topics with more public authors posting in the last six hours than usual. Only public updates you can see count. This is not a news ranking.")
                    TextField("Optional language tag, e.g. en or sw-KE",text:Binding(get:{draft},set:{if $0.utf8.count<=30{draft=$0}})).focused($editing).textInputAutocapitalization(.never)
                        .autocorrectionDisabled().submitLabel(.search).onSubmit{begin()}
                        .onChange(of:draft){_,_ in
                            seed=nil;directory();problem=nil
                        }
                    Button("Show rising topics",action:begin).disabled(!current || !validTag || busy)
                }footer:{Text("Leave blank for all languages. A tag matches posts marked with that primary language; your feed preferences won’t change.")}
            }
            if busy{ProgressView().accessibilityLabel("Checking public topics")}
            if let problem{Text(problem)}
            if let p=result{
                if topic.isEmpty{
                    if p.topics.isEmpty{Text("No public topics meet the threshold for this language selection.")}
                    ForEach(p.topics){t in Button(t.label){page=nil;topic=t.topic;opened="";trail=[""]}}
                }else if opened.isEmpty{
                    if p.items.isEmpty{Text("No older qualifying updates on this page.")}
                    ForEach(p.items){v in Button{page=nil;opened=v.id}label:{VStack(alignment:.leading,spacing:4){
                        Text(v.author.name).fontWeight(.semibold)
                        Text(v.body.isEmpty ? "Media update" : v.body).lineLimit(3)
                    }.frame(maxWidth:.infinity,alignment:.leading)}.buttonStyle(.plain)}
                    if let next=p.next{Button("Older updates"){page=nil;trail=Array((trail+[next]).suffix(32))}}
                }else if let v=p.items.first{
                    Text(v.author.name).fontWeight(.semibold)
                    if !v.body.isEmpty{Text(v.body)}
                    if !v.media.isEmpty{UpdateImages(session:session,items:v.media)}
                }
            }
            if !topic.isEmpty,opened.isEmpty{
                if trail.count>1{Button("Previous page"){page=nil;trail.removeLast()}}
                if trail.last != ""{Button("First topic page"){page=nil;trail=[""]}}
            }
            if request != nil,!topic.isEmpty || problem != nil{Button("Refresh this view"){page=nil;refresh=UUID()}.disabled(busy || !current)}
        }.navigationTitle(topic.isEmpty ? "Rising public topics" : (opened.isEmpty ? (result?.topics.first?.label ?? "Public topic") : "Public update"))
        .navigationBarTitleDisplayMode(.inline).toolbar{ToolbarItem(placement:.cancellationAction){
            Button(opened.isEmpty ? (topic.isEmpty ? "Back to search" : "Back to topics") : "Back to topic posts",action:leave)
        }}}.privacySensitive().opacity(current ? 1:0)
        .task(id:key){
            let stamp=key,api=session.api;page=nil;problem=nil;busy=false
            guard current,let r=stamp.request else{return}
            busy=true
            do{
                let fresh=try await api.reviewRisingUpdates(r)
                guard !Task.isCancelled,stamp==key,session.ownsForegroundSignIn(api,epoch:epoch) else{return}
                busy=false;page=fresh
                try await Task.sleep(nanoseconds:60_000_000_000)
                guard !Task.isCancelled,stamp==key,current else{return}
                page=nil;problem="This view expired. Refresh to check current access."
            }catch{
                guard !Task.isCancelled,stamp==key,current else{return}
                busy=false;page=nil
                switch (error as? PulseAPIClient.Failure)?.status{
                case 404:problem="This topic or update no longer qualifies for this view."
                case 409:problem="This page expired. Start again from the first topic page."
                case 429:problem="Too many topic requests. Wait a minute before trying again."
                default:problem="Topics could not be checked. No saved copy is shown."
                }
            }
        }
    }
}
