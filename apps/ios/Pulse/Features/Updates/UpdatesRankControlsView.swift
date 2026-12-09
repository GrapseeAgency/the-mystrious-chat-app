import SwiftUI

private enum FeedControlReview {case reset,enable,discard,reload}

struct UpdatesRankControlsView:View{
    @ObservedObject var session:PulseSession
    let onClose:()->Void,onChanged:()->Void
    @State private var baseline:UpdateRankControls?
    @State private var wanted:UpdateRankControls?
    @State private var query=""
    @State private var busy=false
    @State private var stale=false
    @State private var note:String?
    @State private var review:FeedControlReview?
    @State private var job:Task<Void,Never>?
    @Environment(\.locale) private var locale
    private var dirty:Bool{baseline != wanted}
    private var needsConsent:Bool{
        (wanted?.recordFeedImpressions==true && baseline?.recordFeedImpressions==false) ||
        (wanted?.sharePublicFollowsForDiscovery==true && baseline?.sharePublicFollowsForDiscovery==false)
    }
    private func languageName(_ s:String)->String{locale.localizedString(forIdentifier:s) ?? s}
    private var suggestions:[String]{
        let raw=query.trimmingCharacters(in:.whitespacesAndNewlines).lowercased()
        guard !raw.isEmpty,(wanted?.languages.count ?? 8)<8 else{return []}
        var set=Set(wanted?.languages ?? []),result:[String]=[]
        if raw.range(of:#"^[a-z]{2,3}(-[a-z0-9]{2,8}){0,3}$"#,options:.regularExpression) != nil,set.insert(raw).inserted{result.append(raw)}
        for code in Locale.isoLanguageCodes where code.hasPrefix(raw) || (locale.localizedString(forLanguageCode:code) ?? code).localizedCaseInsensitiveContains(raw){
            if code.range(of:#"^[a-z]{2,3}$"#,options:.regularExpression) != nil,set.insert(code).inserted{result.append(code)};if result.count==6{break}
        }
        return result
    }
    private func set(_ path:WritableKeyPath<UpdateRankControls,Bool>,_ value:Bool){
        guard var v=wanted else{return};v[keyPath:path]=value
        if !v.learnFromActivity{v.recordFeedImpressions=false};wanted=v
    }
    private func bind(_ path:WritableKeyPath<UpdateRankControls,Bool>)->Binding<Bool>{
        Binding(get:{wanted?[keyPath:path] ?? false},set:{set(path,$0)})
    }
    var body:some View{NavigationStack{Form{
        if busy{ProgressView()};if let note{Text(note)}
        if let v=wanted{
            Section("Preferred feed languages"){
                Text("Choose up to eight. This guides ranking; it does not translate posts.").font(.footnote).foregroundStyle(.secondary)
                ForEach(v.languages,id:\.self){tag in
                    Button("Remove "+languageName(tag)+" ("+tag+")"){wanted?.languages.removeAll{$0==tag}}
                }
                if v.languages.count<8{
                    TextField("Find a language by name or tag",text:$query).textInputAutocapitalization(.never).autocorrectionDisabled()
                        .onChange(of:query){_,q in if q.count>80{query=String(q.prefix(80))}}
                    ForEach(suggestions,id:\.self){tag in Button("Add "+languageName(tag)+" ("+tag+")"){
                        wanted?.languages=(v.languages+[tag]).sorted();query=""
                    }}
                }
            }.disabled(busy || stale)
            Section("Activity and discovery"){
                Toggle(isOn:bind(\.learnFromActivity)){VStack(alignment:.leading){
                    Text("Learn from my activity");Text("Personalize For You using my activity. Explicit interests still apply when this is off.").font(.footnote)
                }}
                Toggle(isOn:bind(\.recordFeedImpressions)){VStack(alignment:.leading){
                    Text("Record feed impressions");Text("Allow measurement of which posts appeared in my ranked feed. Requires activity learning.").font(.footnote)
                }}.disabled(!v.learnFromActivity)
                Toggle(isOn:bind(\.sharePublicFollowsForDiscovery)){VStack(alignment:.leading){
                    Text("Contribute public follows");Text("Let my public follows contribute to creator discovery. Only available on public accounts.").font(.footnote)
                }}.disabled(!v.canSharePublicFollows)
                Button("Reset earlier feed learning"){review = .reset}.disabled(dirty)
            }.disabled(busy || stale)
        }
        if stale || baseline==nil{Button("Load current settings"){if dirty{review = .reload}else{load()}}.disabled(busy)}
    }.navigationTitle("Ranking and privacy").toolbar{
        ToolbarItem(placement:.cancellationAction){Button("Close"){if dirty{review = .discard}else{onClose()}}.disabled(busy)}
        ToolbarItem(placement:.confirmationAction){Button("Save choices"){if needsConsent{review = .enable}else{save(false)}}.disabled(busy || stale || !dirty)}
    }}.interactiveDismissDisabled(busy || dirty).task{load()}.onDisappear{job?.cancel()}
    .confirmationDialog("Review changes",isPresented:Binding(get:{review != nil},set:{if !$0{review=nil}}),titleVisibility:.visible,presenting:review){r in
        switch r{case .reset:Button("Reset learning",role:.destructive){save(true)}
        case .enable:Button("Save choices"){save(false)}
        case .discard:Button("Discard changes",role:.destructive){onClose()}
        case .reload:Button("Replace selections with current settings"){load()}}
        Button("Keep editing",role:.cancel){}
    }message:{r in
        switch r{
        case .reset:Text("Updates will stop using earlier activity for recommendations and remove recorded feed impressions. Your saved posts, Nods and chosen interests stay.")
        case .enable:Text([(wanted?.recordFeedImpressions==true && baseline?.recordFeedImpressions==false) ? "Record which posts appeared in your For You feed." : nil,
                           (wanted?.sharePublicFollowsForDiscovery==true && baseline?.sharePublicFollowsForDiscovery==false) ? "Use your public follows to help discover creators." : nil].compactMap{$0}.joined(separator:" "))
        case .discard:Text("These unsaved selections will not be applied.")
        case .reload:Text("Local selections are replaced only if the current settings load.")
        }
    }}
    private func load(){
        let c=session.api,e=session.sessionGeneration
        guard !busy,session.ownsForegroundSignIn(c,epoch:e) else{return}
        busy=true;job=Task{@MainActor in defer{busy=false}
            do{let v=try await c.readUpdateRankControls()
                guard !Task.isCancelled,session.ownsForegroundSignIn(c,epoch:e) else{return}
                baseline=v;wanted=v;stale=false;query="";note=nil
            }catch{if !Task.isCancelled,session.ownsForegroundSignIn(c,epoch:e){note="Couldn’t load current settings. No changes were applied."}}
        }
    }
    private func save(_ reset:Bool){
        let c=session.api,e=session.sessionGeneration
        guard !busy,!stale,let original=baseline,let desired=wanted,(!reset || !dirty),session.ownsForegroundSignIn(c,epoch:e) else{return}
        busy=true;job=Task{@MainActor in defer{busy=false}
            do{let v=try await c.writeUpdateRankControls(expected:original,wanted:desired,reset:reset)
                guard !Task.isCancelled,session.ownsForegroundSignIn(c,epoch:e) else{return}
                baseline=v;wanted=v;onChanged()
            }catch{if !Task.isCancelled,session.ownsForegroundSignIn(c,epoch:e){
                stale=(error as? PulseAPIClient.Failure)?.status==409
                note=stale ? "These settings changed elsewhere. Review the current values before applying your choices." : "The server didn’t confirm the change. Your selections remain here."
            }}
        }
    }
}
