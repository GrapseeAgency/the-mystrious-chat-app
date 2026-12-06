import SwiftUI
import CryptoKit
import ImageIO

/// GIFs never autoplay. Reduce Motion requests a still; playback is scoped
/// to this view and capped even when the file advertises infinite looping.
struct AnuxeveGIFPreview: View {
    let key: String
    var remote: Bool = false
    var confirmDisplay: (@Sendable (Int, String) async -> TimeInterval?)? = nil
    let loadBytes: @Sendable () async -> Data?
    @Environment(\.scenePhase) private var phase
    @Environment(\.accessibilityReduceMotion) private var systemReducedMotion
    @Environment(\.pulseAnimationIntensity) private var intensity
    @AppStorage(PulsePrefs.reducedMotionKey) private var appReducedMotion = false
    @State private var poster: CGImage?
    @State private var displayUntil: TimeInterval = 0
    @State private var frame: CGImage?
    @State private var request = 0
    @State private var wantsPlay = false
    @State private var busy = false
    @State private var failed = false
    @State private var otherPlaying = false
    private var reduced:Bool{systemReducedMotion || appReducedMotion || intensity == .still}

    var body: some View {
        VStack(alignment: .leading,spacing: 4) {
            if (!remote || (phase == .active && ProcessInfo.processInfo.systemUptime < displayUntil)),
               let image = frame ?? poster {
                Image(decorative:image,scale:1).resizable().scaledToFit()
                    .frame(maxWidth:240,maxHeight:160).accessibilityLabel("GIF preview")
            }
            if frame != nil {
                Button("Stop GIF"){request = 0;wantsPlay=false;frame=nil}
            } else if busy {
                ProgressView().controlSize(.small).accessibilityLabel("Loading GIF")
            } else if otherPlaying && !reduced {
                Button("Another GIF is playing. Retry") { wantsPlay=true;request+=1 }.font(.caption.weight(.semibold))
            } else if failed || !reduced || (remote && poster == nil) {
                Button(failed ? "Retry GIF" : (reduced ? "Show GIF still" : "Play GIF")) {
                    wantsPlay = !reduced; request += 1
                }.font(.caption.weight(.semibold))
            }
        }
        .task(id: displayUntil) {
            let end = displayUntil
            guard end > 0 else { return }
            do { try await Task.sleep(for: .seconds(max(0, end - ProcessInfo.processInfo.systemUptime))) } catch { return }
            if !Task.isCancelled, displayUntil == end { poster = nil; frame = nil; displayUntil = 0 }
        }
        .task(id:"\(key)|\(phase)|\(request)|\(reduced)") {
            guard phase == .active else { if remote{poster=nil;displayUntil=0}; frame=nil; return }
            guard !remote || request > 0 else { return }
            let animate = wantsPlay && !reduced
            let lease=UUID()
            busy=true;failed=false;otherPlaying=false
            if animate && !GIFPlaybackAdmission.shared.acquire(lease){busy=false;otherPlaying=true;return}
            defer {if animate{GIFPlaybackAdmission.shared.release(lease)}}
            let loader=loadBytes
            let needsProof = remote
            let work=Task.detached(priority:.userInitiated){()->Prepared? in
                guard let data=await loader(), !Task.isCancelled, let source=AnuxeveGIF.imageSource(data) else{return nil}
                let digest = needsProof ? SHA256.hash(data: data).map { String(format: "%02x", $0) }.joined() : ""
                let count=CGImageSourceGetCount(source)
                let maxPixel=animate ? min(420,Int(sqrt(8_000_000.0/Double(max(1,count))))) : 420
                let options=[
                    kCGImageSourceCreateThumbnailFromImageAlways: true,
                    kCGImageSourceThumbnailMaxPixelSize: maxPixel,
                    kCGImageSourceShouldCache: false
                ] as CFDictionary
                guard let still=CGImageSourceCreateThumbnailAtIndex(source,0,options) else{return nil}
                guard animate else{return Prepared(still:still,frames:[], length: data.count, digest: digest)}
                var frames:[Frame]=[]
                var duration=0.0
                for index in 0..<CGImageSourceGetCount(source){
                    guard !Task.isCancelled else{return nil}
                    let properties=CGImageSourceCopyPropertiesAtIndex(source,index,nil) as? [CFString:Any]
                    let gif=properties?[kCGImagePropertyGIFDictionary] as? [CFString:Any]
                    let raw=(gif?[kCGImagePropertyGIFUnclampedDelayTime] as? NSNumber)?.doubleValue
                        ?? (gif?[kCGImagePropertyGIFDelayTime] as? NSNumber)?.doubleValue ?? 0.1
                    let time=min(12-duration,max(0.02,raw.isFinite ? raw : 0.1))
                    if time<=0 {break}
                    guard let image=CGImageSourceCreateThumbnailAtIndex(source,index,options) else { return nil }
                    frames.append(Frame(image:image,delay:time));duration+=time
                }
                return Prepared(still:still,frames:frames, length: data.count, digest: digest)
            }
            let value=await withTaskCancellationHandler(operation:{await work.value},onCancel:{work.cancel()})
            guard !Task.isCancelled else{return}
            guard let value else { busy=false; failed=true; return }
            if remote {
                let end = await confirmDisplay?(value.length, value.digest)
                guard !Task.isCancelled else { return }
                guard phase == .active, let end, end > ProcessInfo.processInfo.systemUptime else {
                    busy = false; failed = true; poster = nil; frame = nil; displayUntil = 0
                    return
                }
                displayUntil = end
            }
            busy=false
            poster=value.still
            if animate,value.frames.count>1 {
                for item in value.frames {
                    guard !Task.isCancelled else{return}
                    let remaining = remote ? displayUntil - ProcessInfo.processInfo.systemUptime : item.delay
                    guard remaining > 0 else { break }
                    frame=item.image
                    do { try await Task.sleep(for: .seconds(min(item.delay, remaining))) } catch { return }
                }
                frame=nil
            }
        }
        .onChange(of: phase){_,state in if state != .active {frame=nil;wantsPlay=false;request=0;busy=false;if remote{poster=nil;displayUntil=0}}}
        .onChange(of: reduced){_,value in if value{frame=nil;wantsPlay=false;busy=false}}
        .onChange(of:key){_,_ in frame=nil;poster=nil;displayUntil=0;wantsPlay=false;request=0;busy=false;failed=false}
        .onDisappear{frame=nil;poster=nil;displayUntil=0;wantsPlay=false;request=0;busy=false;failed=false}
    }

    private struct Frame: @unchecked Sendable {let image:CGImage;let delay:Double}
    private struct Prepared: @unchecked Sendable {
        let still: CGImage
        let frames: [Frame]
        let length: Int
        let digest: String
    }
}


@MainActor
private final class GIFPlaybackAdmission {
    static let shared=GIFPlaybackAdmission()
    private var active:UUID?
    func acquire(_ token:UUID)->Bool {
        guard active==nil else{return false}
        active=token;return true
    }
    func release(_ token:UUID){if active==token{active=nil}}
}

/// Remote GIF bytes and rendered frames belong to this signed-in room presentation.
@MainActor
struct SignedChatGIF: View {
    private struct Scope: Equatable, Sendable {
        let epoch: UUID
        let owner: String
        let gateway: URL
        private let token: String

        @MainActor init?(_ session: PulseSession) {
            let client = session.api
            guard session.ready, session.viewer?.id == client.userId,
                  let token = client.authToken, !token.isEmpty else { return nil }
            epoch = session.sessionGeneration
            owner = client.userId
            gateway = client.baseURL
            self.token = token
        }
    }

    @ObservedObject var session: PulseSession
    let message: WireChatMessage
    let path: String
    @Environment(\.scenePhase) private var phase
    @State private var reviewed: Scope?
    @State private var presentation = UUID()

    private var scope: Scope? { Scope(session) }

    var body: some View {
        Group {
            if phase == .active, let scope, reviewed == scope,
               Self.current(session, scope, message: message) {
                let client = session.api
                let room = message.conversationId
                let snapshot = message
                let route = "/api/v2/rooms/\(room)/attachments/\(message.id)?media=gif"
                if AnuxeveGIF.uploadPath(route) == route && (path == route || path.hasPrefix("/api/uploads/")) {
                    AnuxeveGIFPreview(key: room + "|" + message.id + "|" + path, remote: true,
                        confirmDisplay: { [weak session] length, digest in
                            guard await Self.current(session, scope, message: snapshot) else { return nil }
                            let began = ProcessInfo.processInfo.systemUptime
                            do {
                                let expiry = try await client.confirmDownloadedRoomAttachment(room: room, message: snapshot.id,
                                    mime: "image/gif", length: Int64(length), digest: digest, timeoutCap: 3.5)
                                guard !Task.isCancelled, await Self.current(session, scope, message: snapshot) else { return nil }
                                let wall = [expiry, snapshot.expiresAt.flatMap(PulseFormat.date)].compactMap { $0 }.min()
                                let now = ProcessInfo.processInfo.systemUptime
                                return min(began + 12, now + max(0, min(12, wall?.timeIntervalSinceNow ?? 12)))
                            } catch { return nil }
                        }) { [weak session] in
                            guard await Self.current(session, scope, message: snapshot) else { return nil }
                            let bytes = await AnuxeveGIF.download(route, client: client, room: room)
                            guard !Task.isCancelled, await Self.current(session, scope, message: snapshot) else { return nil }
                            return bytes
                        }
                        .id(presentation)
                } else { Text("GIF unavailable").font(.caption) }
            } else {
                Text("GIF").font(.caption)
            }
        }
        .onAppear { reviewed = scope }
        .onChange(of: scope) { _, next in presentation = UUID(); reviewed = next }
        .onChange(of: phase) { _, _ in presentation = UUID() }
        .onReceive(session.messageVisibilityClock) { _ in
            if let scope, !Self.current(session, scope, message: message) { presentation = UUID() }
        }
    }

    private static func current(_ session: PulseSession?, _ scope: Scope, message: WireChatMessage) -> Bool {
        guard let session, session.isForeground, Scope(session) == scope, let store = session.store,
              (try? store.isDmRetired(message.conversationId)) == false,
              let row = try? store.message(id: message.id), row.kind == "image",
              row.deletedAt == nil, row.viewOnce != true,
              row.conversationId == message.conversationId, row.parentId == message.parentId,
              row.imagePath == message.imagePath, row.expiresAt == message.expiresAt,
              row.expiresAt.map({ PulseFormat.date($0).map { $0 > Date() } ?? false }) ?? true else { return false }
        if let root = row.parentId {
            guard !session.threadAccessDenied(rootId: root), let parent = try? store.message(id: root),
                  PulseRemediationLogic.threadRootAvailable(parent, roomId: row.conversationId, rootId: root) else { return false }
        }
        return true
    }
}
