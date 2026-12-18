import SwiftUI

/// Owner-authored metadata. No reading preferences, device locale or location are copied into an update.
struct UpdatesPostLabelsView:View{
    @ObservedObject var session:PulseSession
    let initialTopics:[String],apply:(String?,[String])->Void
    @Environment(\.dismiss) private var dismiss
    @Environment(\.locale) private var locale
    @Environment(\.scenePhase) private var phase
    @State private var language:String?
    @State private var selected:[String]
    @State private var query=""
    @State private var catalog:[UpdateTopic]?
    @State private var unavailable=false
    @State private var retry=UUID()
    init(session:PulseSession,language:String?,topics:[String],apply:@escaping (String?,[String])->Void){
        self.session=session;self.initialTopics=topics;self.apply=apply
        _language=State(initialValue:language?.isEmpty == false ? language : nil)
        var seen=Set<String>();_selected=State(initialValue:topics.filter{seen.insert($0).inserted})
    }
    private func name(_ s:String)->String{locale.localizedString(forIdentifier:s) ?? s}
    private var choices:[String]{
        let q=query.trimmingCharacters(in:.whitespacesAndNewlines).lowercased()
        guard !q.isEmpty else{return []}
        let validCodes=Locale.isoLanguageCodes.filter{$0.range(of:#"^[a-z]{2,3}$"#,options:.regularExpression) != nil}
        var found=Set<String>(),result:[String]=[]
        if q.range(of:#"^[a-z]{2,3}(-[a-z0-9]{2,8}){0,3}$"#,options:.regularExpression) != nil,
           let base=q.split(separator:"-").first,validCodes.contains(String(base)){found.insert(q);result.append(q)}
        for code in validCodes where code.hasPrefix(q) || (locale.localizedString(forLanguageCode:code) ?? code).localizedCaseInsensitiveContains(q){
            if found.insert(code).inserted{result.append(code)};if result.count==6{break}
        }
        return result
    }
    private var allowed:Bool{selected.count<=5 && selected.allSatisfy{id in catalog?.contains(where:{$0.id==id}) ?? initialTopics.contains(id)}}
    var body:some View{NavigationStack{Form{
        Text("Optional. Label what you wrote, not what you want to read.").font(.footnote)
        Section("Language"){
            if let language{Button("Remove "+name(language)+" ("+language+")"){self.language=nil}}else{Text("Not specified").foregroundStyle(.secondary)}
            TextField("Find a language by name or tag",text:$query).textInputAutocapitalization(.never).autocorrectionDisabled()
                .onChange(of:query){_,v in if v.count>80{query=String(v.prefix(80))}}
            ForEach(choices,id:\.self){tag in Button(name(tag)+" ("+tag+")"){language=tag;query=""}}
        }
        Section("Topics · "+String(selected.count)+"/5"){
            ForEach(selected,id:\.self){id in
                let t=catalog?.first(where:{$0.id==id})
                Button("Remove "+(t?.label ?? id)+(catalog != nil && t==nil ? " (no longer available)" : "")){selected.removeAll{$0==id}}
            }
            if let catalog{
                if selected.count<5{ForEach(catalog.filter{!selected.contains($0.id)}){t in Button("Add "+t.label){
                    if selected.count<5,!selected.contains(t.id){selected.append(t.id)}
                }}}
            }else if unavailable{Text("Available topics couldn’t be loaded.");Button("Retry topics"){retry=UUID()}}
            else{ProgressView().accessibilityLabel("Loading topics")}
        }
    }.navigationTitle("Post labels").toolbar{
        ToolbarItem(placement:.cancellationAction){Button("Cancel"){dismiss()}}
        ToolbarItem(placement:.confirmationAction){Button("Use on this post"){
            guard allowed,session.ownsForegroundSignIn(session.api,epoch:session.sessionGeneration) else{return}
            apply(language,selected);dismiss()
        }.disabled(!allowed)}
    }}.privacySensitive().opacity(phase == .active && session.isForeground ? 1 : 0)
    .task(id:retry.uuidString+session.sessionGeneration.uuidString+(phase == .active && session.isForeground ? "-active" : "-inactive")){
        catalog=nil;unavailable=false
        let api=session.api,epoch=session.sessionGeneration
        guard phase == .active,session.ownsForegroundSignIn(api,epoch:epoch) else{return}
        do{let value=try await api.readUpdatePostTopics()
            guard !Task.isCancelled,session.ownsForegroundSignIn(api,epoch:epoch) else{return};catalog=value
        }catch{if !Task.isCancelled,session.ownsForegroundSignIn(api,epoch:epoch){unavailable=true}}
    }}
}
