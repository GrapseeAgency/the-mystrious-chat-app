import SwiftUI
import Network
import ImageIO
import UIKit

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

private struct SignedGroupPhotoSessionKey: EnvironmentKey {
    static let defaultValue: PulseSession? = nil
}
extension EnvironmentValues {
    var signedGroupPhotoSession: PulseSession? {
        get { self[SignedGroupPhotoSessionKey.self] }
        set { self[SignedGroupPhotoSessionKey.self] = newValue }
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
        let policy: ChatPhotoPolicy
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
                let scope=Scope(photo:key,session:session,policy:settings.policy)
                let policy = (explicitOpen || manual == scope) ? nil : settings.policy
                let restricted = policy == .unmetered
                let permitted = policy == nil || policy == .any || (restricted && settings.path.eligible)
                if permitted {
                    ChatPhotoAttempt(restricted:restricted,content:content,retry:{attempt=UUID()})
                        .id(LoadIdentity(scope:scope,explicitOpen:explicitOpen,automaticPolicy:policy,
                                         pathRevision:restricted ? settings.path.revision : nil,attempt:attempt))
                } else {
                    ChatPhotoLoadButton(title:restricted ? "Load photo using any network" : "Load photo") {
                        manual=scope;attempt=UUID()
                    }
                }
            }
        }
        .onChange(of:phase) { _,next in if next != .active { revokeIntent() } }
        .onChange(of:settings.session) { _,_ in revokeIntent() }
        .onChange(of:settings.policy) { _,_ in revokeIntent() }
        .onChange(of:key) { _,_ in revokeIntent() }
        .onDisappear { revokeIntent() }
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
            ChatPhotoLoadButton(title:restricted ? "Retry on unmetered network" : "Try loading photo",action:retry)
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


/// Ordinary still photos are scoped to the exact room message, account and
/// presentation. The separate view-once route never enters this loader.
@MainActor
struct ReviewedChatPhoto<Content: View, Placeholder: View>: View {
    @ObservedObject var session: PulseSession
    let message: WireChatMessage
    let load: ChatPhotoLoad
    let content: (UIImage) -> Content
    let placeholder: () -> Placeholder
    @Environment(\.scenePhase) private var phase
    @State private var image: (Attempt, UIImage)?

    private struct Attempt: Equatable {
        let scope: PulseProfileSignedScope?
        let room: String
        let messageId: String
        let path: String?
        let expiry: String?
        let unmetered: Bool
        let eligible: Bool
    }
    init(session: PulseSession, message: WireChatMessage, load: ChatPhotoLoad,
         @ViewBuilder content: @escaping (UIImage) -> Content, @ViewBuilder placeholder: @escaping () -> Placeholder) {
        self.session = session
        self.message = message
        self.load = load
        self.content = content
        self.placeholder = placeholder
    }

    private var attempt: Attempt {
        let api = session.api
        let gateway = PulseWalletOperations.gatewayKey(api.baseURL) == PulseWalletOperations.gatewayKey(PulseEndpoints.gatewayURL)
        let owned = gateway ? PulseProfileSignedScope(session.sessionGeneration, api, viewer: session.viewer?.id, subject: message.conversationId) : nil
        return Attempt(scope: owned, room: message.conversationId, messageId: message.id, path: message.imagePath,
            expiry: message.expiresAt, unmetered: load.requireUnmetered,
            eligible: phase == .active && session.isForeground && message.deletedAt == nil &&
                message.viewOnce != true && !message.id.hasPrefix("local_"))
    }
    private func current(_ key: Attempt) -> Bool {
        !Task.isCancelled && key == attempt && key.scope != nil && key.eligible && PulseRemediationLogic.isAlive(key.expiry)
    }
    var body: some View {
        let key = attempt
        Group {
            if let image, image.0 == key, current(key) { content(image.1) }
            else { placeholder() }
        }
        .task(id: key) {
            guard current(key) else { load.onFailure(); return }
            let api = session.api
            guard let data = try? await api.downloadReviewedRoomPhoto(message, unmetered: key.unmetered) else {
                if current(key) { load.onFailure() }
                return
            }
            guard current(key) else { return }
            let decoder = Task.detached(priority: .userInitiated) { Self.decode(data) }
            let rendered = await withTaskCancellationHandler { await decoder.value } onCancel: { decoder.cancel() }
            guard current(key) else { return }
            guard let rendered else { load.onFailure(); return }
            image = (key, UIImage(cgImage: rendered))
            if let expiry = key.expiry {
                while current(key), PulseRemediationLogic.isAlive(expiry) {
                    try? await Task.sleep(for: .milliseconds(250))
                }
                if image?.0 == key { image = nil }
            }
        }
        .onChange(of: key) { _, newKey in if image?.0 != newKey { image = nil } }
        .onDisappear { image = nil }
    }

    private nonisolated static func decode(_ data: Data) -> CGImage? {
        guard !Task.isCancelled,
              let source = CGImageSourceCreateWithData(data as CFData, [kCGImageSourceShouldCache: false] as CFDictionary),
              let sizes = CGImageSourceCopyPropertiesAtIndex(source, 0, nil) as? [CFString: Any],
              let w = sizes[kCGImagePropertyPixelWidth] as? NSNumber, let h = sizes[kCGImagePropertyPixelHeight] as? NSNumber,
              (1...16_384).contains(w.intValue), (1...16_384).contains(h.intValue),
              w.intValue * h.intValue <= 80_000_000 else { return nil }
        return CGImageSourceCreateThumbnailAtIndex(source, 0, [
            kCGImageSourceCreateThumbnailFromImageAlways: true, kCGImageSourceCreateThumbnailWithTransform: true,
            kCGImageSourceThumbnailMaxPixelSize: 2560
        ] as CFDictionary)
    }
}
