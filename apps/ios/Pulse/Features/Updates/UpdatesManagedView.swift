import SwiftUI

private struct ManagedCursor:Equatable{let after:String,revision:Int64}
struct UpdatesManagedView:View{
    @ObservedObject var session:PulseSession
    let onClose:(Bool)->Void
    @State private var kind=UpdateRelationKind.following
    @State private var history:[ManagedCursor]=[]
    @State private var epoch=UUID()
    @State private var notice:String?
    @State private var touched=false
    @State private var writing=false
    var body:some View{NavigationStack{
        ManagedWindowView(session:session,kind:kind,anchor:history.last,notice:notice,
            setKind:{kind=$0;first(nil)},older:{history.append($0)},newer:{if !history.isEmpty{history.removeLast()}},
            restart:{first($0)},markWrite:{writing=$0;if $0{touched=true}},close:{onClose(touched)})
            .id(kind.rawValue+":"+(history.last?.after ?? "")+":"+epoch.uuidString)
    }.interactiveDismissDisabled(touched || writing)}
    private func first(_ message:String?){notice=message;history=[];epoch=UUID()}
}
private struct ManagedWindowView:View{
    @ObservedObject var session:PulseSession
    let kind:UpdateRelationKind,anchor:ManagedCursor?,notice:String?
    let setKind:(UpdateRelationKind)->Void,older:(ManagedCursor)->Void,newer:()->Void,restart:(String?)->Void,markWrite:(Bool)->Void,close:()->Void
    @State private var page:UpdateManagedPage?
    @State private var selected:UpdateManagedAccount?
    @State private var busy=false
    @State private var failure:String?
    @State private var job:Task<Void,Never>?
    var body:some View{List{
        Picker("Relationship",selection:Binding(get:{kind},set:setKind)){
            ForEach(UpdateRelationKind.allCases){k in Text(k.label).tag(k)}
        }.pickerStyle(.segmented).disabled(busy)
        Text(kind == .following ? "People you follow in Updates. This is separate from your connections." : "Accounts you muted in Updates. Your blocks are separate.").font(.footnote)
        if let notice{Text(notice).font(.footnote)};if let failure{Text(failure)}
        if busy{ProgressView()}
        if let page{
            if page.items.isEmpty{Text("No accounts on this page.")}
            ForEach(page.items){entry in HStack{
                Text(label(entry));Spacer()
                Button(kind == .following ? "Unfollow" : "Unmute"){load(forId:entry.id)}.buttonStyle(.borderless).disabled(busy)
            }}
        }
        HStack{if anchor != nil{Button("Previous",action:newer).buttonStyle(.borderless)};Spacer()
            if let page,let next=page.nextAfter{Button("Next"){older(ManagedCursor(after:next,revision:page.revision))}.buttonStyle(.borderless)}
        }.disabled(busy)
        Button("First page"){restart(nil)}.disabled(busy)
    }.navigationTitle("Following and muted accounts").toolbar{ToolbarItem(placement:.cancellationAction){Button("Done",action:close).disabled(busy)}}
    .task{load();while !Task.isCancelled{do{try await Task.sleep(nanoseconds:30_000_000_000)}catch{return};if selected==nil{load()}}}
    .onDisappear{job?.cancel()}
    .confirmationDialog(kind == .following ? "Unfollow this account?" : "Unmute this account?",isPresented:Binding(get:{selected != nil},set:{if !$0{selected=nil}}),
        titleVisibility:.visible,presenting:selected){entry in
            Button(kind == .following ? "Unfollow in Updates" : "Unmute in Updates",role:.destructive){remove(entry)}
            Button("Cancel",role:.cancel){selected=nil}
        }message:{entry in Text(label(entry)+". "+(kind == .following ? "This only removes this entry from your Updates follows." : "Their eligible updates may appear again. Blocks and private audiences still apply."))}}
    private func label(_ e:UpdateManagedAccount)->String{
        guard let p=e.profile else{return "Unavailable account"}
        return p.name.isEmpty ? (p.username ?? "Updates account") : p.name
    }
    private func load(forId:String?=nil){
        let c=session.api,e=session.sessionGeneration
        guard !busy,session.ownsForegroundSignIn(c,epoch:e) else{return}
        selected=nil;busy=true;job=Task{@MainActor in defer{busy=false}
            do{let value=try await c.readUpdateManaged(kind:kind,after:anchor?.after,revision:anchor?.revision)
                guard !Task.isCancelled,session.ownsForegroundSignIn(c,epoch:e) else{return}
                page=value;failure=nil
                if let forId{selected=value.items.first{$0.id==forId};if selected==nil{failure="That entry is no longer on this page."}}
            }catch{if !Task.isCancelled,session.ownsForegroundSignIn(c,epoch:e){
                page=nil;failure="This list is unavailable or has changed. Open its first page to check again."
            }}
        }
    }
    private func remove(_ entry:UpdateManagedAccount){
        let c=session.api,e=session.sessionGeneration
        guard !busy,let prior=page,session.ownsForegroundSignIn(c,epoch:e) else{return}
        selected=nil;busy=true;markWrite(true)
        job=Task{@MainActor in
            let text:String
            do{try await c.removeUpdateManaged(kind:kind,page:prior,entry:entry);text=kind == .following ? "No longer in Following." : "No longer on your Updates mute list."}
            catch{text="Removal wasn’t confirmed. The list has been reloaded; nothing will be retried automatically."}
            guard !Task.isCancelled,session.ownsForegroundSignIn(c,epoch:e) else{return}
            markWrite(false);busy=false;page=nil;restart(text)
        }
    }
}
