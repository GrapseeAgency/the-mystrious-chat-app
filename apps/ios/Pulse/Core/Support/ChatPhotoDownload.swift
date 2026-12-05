import SwiftUI
import Network

enum ChatPhotoPolicy:String,Hashable,Sendable{
    case any,unmetered,manual
}

struct ChatPhotoEnvironment:Equatable{
    var policy:ChatPhotoPolicy = .any
    var path=ChatPhotoPath()
    var session: UUID? = nil
}
private struct ChatPhotoEnvironmentKey:EnvironmentKey {
    static let defaultValue=ChatPhotoEnvironment()
}
extension EnvironmentValues{
    var chatPhotoEnvironment:ChatPhotoEnvironment{
        get{self[ChatPhotoEnvironmentKey.self]}
        set{self[ChatPhotoEnvironmentKey.self]=newValue}
    }
}

struct ChatPhotoPath:Equatable{
    var eligible=false
    var revision=UUID()
}

/// Observe only path availability and cost, without collecting network details.
@MainActor
final class ChatPhotoNetwork:ObservableObject{
    @Published private(set) var path=ChatPhotoPath()
    private var monitor:NWPathMonitor?
    private var watchID=UUID()
    private let queue=DispatchQueue(label:"app.pulse.chat-photo-path")

    func watch(_ enabled:Bool){
        if !enabled{
            watchID=UUID();monitor?.cancel();monitor=nil;path=ChatPhotoPath()
            return
        }
        guard monitor==nil else{return}
        let id=UUID()
        watchID=id
        let observer=NWPathMonitor()
        monitor=observer
        observer.pathUpdateHandler={ [weak self] path in
            let eligible=path.status == .satisfied && !path.isExpensive && !path.isConstrained
            DispatchQueue.main.async{ [weak self] in
                guard let self,self.watchID==id else{return}
                if self.path.eligible != eligible { self.path=ChatPhotoPath(eligible:eligible) }
            }
        }
        observer.start(queue:queue)
    }
    deinit{monitor?.cancel()}
}

struct ChatPhotoLoad {
    let requireUnmetered: Bool
    let onFailure: () -> Void
}

/// Manual loading is scoped to one photo in one active session. Never unlock view-once.
struct ChatPhotoDownload<Content:View>:View{
    private struct Scope: Hashable {
        let photo: String
        let session: UUID
    }

    private struct LoadIdentity: Hashable {
        let scope: Scope
        let explicitOpen: Bool
        let automaticPolicy: ChatPhotoPolicy?
        let pathRevision: UUID?
        let attempt: UUID
    }

    let key:String
    let explicitOpen: Bool
    let content:(ChatPhotoLoad)->Content
    @Environment(\.chatPhotoEnvironment) private var settings
    @Environment(\.scenePhase) private var phase
    @State private var manual: Scope?
    @State private var attempt = UUID()

    init(key:String, explicitOpen: Bool = false, @ViewBuilder content:@escaping (ChatPhotoLoad)->Content){
        self.key=key;self.explicitOpen=explicitOpen;self.content=content
    }

    var body:some View{
        Group {
            if let session=settings.session, phase == .active {
                let scope=Scope(photo:key,session:session)
                let policy = (explicitOpen || manual == scope) ? nil : settings.policy
                let restricted = policy == .unmetered
                let permitted = policy == nil || policy == .any || (restricted && settings.path.eligible)
                let request = { manual=scope;attempt=UUID() }
                if permitted {
                    ChatPhotoAttempt(restricted:restricted,content:content,retry:request)
                        .id(LoadIdentity(scope:scope,explicitOpen:explicitOpen,automaticPolicy:policy,
                                         pathRevision:restricted ? settings.path.revision : nil,attempt:attempt))
                } else {
                    ChatPhotoLoadButton(title:"Load photo", action:request)
                }
            }
        }
        .onChange(of:phase) { _,next in if next != .active { revokeIntent() } }
        .onChange(of:settings.session) { _,_ in revokeIntent() }
        .onChange(of:key) { _,_ in revokeIntent() }
    }

    private func revokeIntent(){
        manual=nil;attempt=UUID()
    }
}

/// Keep a cancelled or failed fetch from changing the state of a newer load.
private struct ChatPhotoAttempt<Content:View>:View{
    let restricted:Bool
    let content:(ChatPhotoLoad)->Content
    let retry:()->Void
    @State private var failed=false

    var body:some View{
        if failed {
            ChatPhotoLoadButton(title:"Try loading photo",action:retry)
        } else {
            content(ChatPhotoLoad(requireUnmetered:restricted,onFailure:{failed=true}))
        }
    }
}

private struct ChatPhotoLoadButton:View{
    let title:LocalizedStringKey
    let action:()->Void

    var body:some View{
        Button(action:action){
            Label(title,systemImage:"photo")
                .font(.footnote.weight(.semibold)).frame(minHeight:44)
        }.buttonStyle(.plain)
    }
}
