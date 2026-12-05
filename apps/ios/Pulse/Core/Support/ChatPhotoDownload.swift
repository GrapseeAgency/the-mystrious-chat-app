import SwiftUI
import Network

enum ChatPhotoPolicy:String,Equatable,Sendable{
    case any,unmetered,manual
}

struct ChatPhotoEnvironment:Equatable{
    var policy:ChatPhotoPolicy = .any
    var unmetered=false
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

/// Observe only path availability and cost, without collecting network details.
@MainActor
final class ChatPhotoNetwork:ObservableObject{
    @Published private(set) var unmetered=false
    private var monitor:NWPathMonitor?
    private var watchID=UUID()
    private let queue=DispatchQueue(label:"app.pulse.chat-photo-path")

    func watch(_ enabled:Bool){
        if !enabled{
            watchID=UUID();monitor?.cancel();monitor=nil;unmetered=false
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
                self.unmetered=eligible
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
    private struct Scope: Equatable {
        let photo: String
        let session: UUID
    }

    let key:String
    let explicitOpen: Bool
    let content:(ChatPhotoLoad)->Content
    @Environment(\.chatPhotoEnvironment) private var settings
    @Environment(\.scenePhase) private var phase
    @State private var manual: Scope?
    @State private var failed = false
    @State private var attempt = UUID()

    init(key:String, explicitOpen: Bool = false, @ViewBuilder content:@escaping (ChatPhotoLoad)->Content){
        self.key=key;self.explicitOpen=explicitOpen;self.content=content
    }

    var body:some View{
        Group {
            if let session=settings.session, phase == .active {
                let scope=Scope(photo:key,session:session)
                let automatic=explicitOpen || settings.policy == .any || (settings.policy == .unmetered && settings.unmetered)
                if !failed && (manual == scope || automatic) {
                    let restricted = !explicitOpen && settings.policy == .unmetered && manual != scope
                    let ticket=attempt
                    content(ChatPhotoLoad(requireUnmetered: restricted, onFailure: {
                        if attempt==ticket && phase == .active && settings.session==session {
                            failed=true; manual=nil
                        }
                    }))
                    .id("\(key)|\(session)|\(restricted)|\(ticket)")
                } else {
                    Button{manual=scope;failed=false;attempt=UUID()}label:{
                        Label(failed ? "Try loading photo" : "Load photo",systemImage:"photo")
                            .font(.footnote.weight(.semibold)).frame(minHeight:44)
                    }.buttonStyle(.plain)
                }
            }
        }
        .onChange(of:phase) { _,next in if next != .active { revokeIntent() } }
        .onChange(of:settings.session) { _,_ in revokeIntent() }
        .onChange(of:key) { _,_ in revokeIntent() }
        .onChange(of:settings.policy) { _,_ in failed=false;attempt=UUID() }
        .onChange(of:settings.unmetered) { _,_ in
            if failed && settings.policy == .unmetered { failed=false;attempt=UUID() }
        }
    }

    private func revokeIntent(){
        manual=nil;failed=false;attempt=UUID()
    }
}
