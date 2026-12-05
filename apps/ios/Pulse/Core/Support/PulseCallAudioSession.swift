import Foundation
import AVFoundation
import Combine

enum PulseCallOutput: String, Equatable {
    case speaker="Speaker", receiver="Earpiece", bluetooth="Bluetooth", headphones="Headphones"
    case external="External audio", system="System audio", inactive="Audio"

    var icon:String {
        switch self {
        case .speaker: return "speaker.wave.2.fill"
        case .receiver: return "iphone.gen3"
        case .bluetooth,.headphones: return "headphones"
        default: return "speaker.wave.2"
        }
    }
}
struct PulseCallRoute:Equatable {
    var output:PulseCallOutput = .inactive
    var canToggleSpeaker=false
    var accessibilityLabel:String{
        let current="Call audio: "+output.rawValue
        if !canToggleSpeaker{return current}
        return current+(output == .speaker ? ". Use system audio routing" : ". Switch to speaker")
    }
}

// Call output follows AVAudioSession.currentRoute. The app doesn't make
// speaker the default or route over wired/Bluetooth accessories.

@MainActor
public final class PulseCallAudioSession: ObservableObject {
    public static let shared = PulseCallAudioSession()

    private struct SavedSession {
        let category: AVAudioSession.Category
        let options: AVAudioSession.CategoryOptions
        let mode: AVAudioSession.Mode
    }

    /// The pre-call session snapshot - restored exactly once, on call end.
    private var saved: SavedSession?
    private let ownershipToken = UUID()
    private var owner:UUID?
    private var routeEpoch=UUID()
    private var appSpeakerOverride=false
    private var routeObserver: NSObjectProtocol?
    private var interruptionObserver: NSObjectProtocol?

    private var onInterruption:(()->Void)?
    @Published private(set) var route=PulseCallRoute()
    private init() {}

    func ownsRoute(_ token:UUID)->Bool {owner==token && saved != nil}
    func setInterruptionHandler(owner token:UUID,_ handler:@escaping ()->Void){
        if ownsRoute(token){onInterruption=handler}
    }

    // call lifecycle

    /// Call start / accept - snapshot the pre-call session once, then apply
    /// the voice-chat configuration. Nested calls (accept while already
    /// active - cannot happen, the machine guards it) would keep the FIRST
    /// snapshot so the original session always wins the restore.
    @discardableResult
    public func activateForCall(owner token:UUID) -> Bool {
        if let owner{return owner==token && saved != nil}
        guard PulseAudioOwnership.shared.acquire(ownershipToken) else { return false }
        owner=token
        routeEpoch=UUID()
        let session = AVAudioSession.sharedInstance()
        saved = SavedSession(category: session.category, options: session.categoryOptions, mode: session.mode)
        do {
            try session.setCategory(
                .playAndRecord,
                mode: .voiceChat,
                options: [.allowBluetooth]
            )
            try session.setActive(true)
            startObserving(owner:token,epoch:routeEpoch)
            refreshRoute()
            return true
        } catch {
            restore(owner:token)
            return false
        }
    }

    /// Call end - restore the saved category/mode/options and deactivate with
    /// notifyOthers so background audio (music, voice-note playback) resumes.
    public func restore(owner token:UUID) {
        guard owner==token else{return}
        owner=nil
        routeEpoch=UUID()
        if let routeObserver{NotificationCenter.default.removeObserver(routeObserver)}
        if let interruptionObserver{NotificationCenter.default.removeObserver(interruptionObserver)}
        routeObserver=nil;interruptionObserver=nil;onInterruption=nil
        let session=AVAudioSession.sharedInstance()
        if appSpeakerOverride && classify(session.currentRoute.outputs) == .speaker {
            try? session.overrideOutputAudioPort(.none)
        }
        appSpeakerOverride=false
        if let saved { try? session.setCategory(saved.category, mode: saved.mode, options: saved.options) }
        try? session.setActive(false,options:[.notifyOthersOnDeactivation])
        saved=nil
        PulseAudioOwnership.shared.release(ownershipToken)
        route=PulseCallRoute()
    }

    func toggleSpeaker(owner token:UUID){
        guard ownsRoute(token) else{return}
        refreshRoute()
        guard route.canToggleSpeaker else{return}
        let enabled=route.output != .speaker
        let session=AVAudioSession.sharedInstance()
        do{
            try session.overrideOutputAudioPort(enabled ? .speaker : .none)
            appSpeakerOverride=enabled
        }catch{
            // Leave selection derived from currentRoute even if the OS rejects the action.
        }
        refreshRoute()
    }

    // mic permission

    /// The honest gate before any call: asks when undetermined, reports the
    /// real verdict otherwise. Denied → the engine shows the error card.
    public func requestMicPermission() async -> Bool {
        let session = AVAudioSession.sharedInstance()
        switch session.recordPermission {
        case .granted:
            return true
        case .denied:
            return false
        case .undetermined:
            return await withCheckedContinuation { continuation in
                session.requestRecordPermission { granted in
                    continuation.resume(returning: granted)
                }
            }
        @unknown default:
            return false
        }
    }

    // Route notifications and interruption callbacks belong to this acquisition,
    // not merely to whichever call happens to be visible afterward.
    private func startObserving(owner token:UUID,epoch:UUID){
        routeObserver=NotificationCenter.default.addObserver(
            forName:AVAudioSession.routeChangeNotification,object:nil,queue:.main
        ){[weak self] notification in
            let reason=(notification.userInfo?[AVAudioSessionRouteChangeReasonKey] as? UInt)
                .flatMap(AVAudioSession.RouteChangeReason.init(rawValue:))
            Task { @MainActor in
                guard let self,self.ownsRoute(token),self.routeEpoch==epoch else{return}
                if reason == .newDeviceAvailable,self.appSpeakerOverride{
                    let session=AVAudioSession.sharedInstance()
                    if self.classify(session.currentRoute.outputs) == .speaker{
                        // Relinquish our pin for the system to select the new output.
                        try? session.overrideOutputAudioPort(.none)
                    }
                    self.appSpeakerOverride=false
                }
                self.refreshRoute()
            }
        }
        interruptionObserver=NotificationCenter.default.addObserver(
            forName:AVAudioSession.interruptionNotification,object:nil,queue:.main
        ){[weak self] notification in
            guard let raw=notification.userInfo?[AVAudioSessionInterruptionTypeKey] as? UInt,
                  AVAudioSession.InterruptionType(rawValue:raw) == .began else{return}
            Task { @MainActor in
                guard let self,self.ownsRoute(token),self.routeEpoch==epoch else{return}
                self.route=PulseCallRoute(output:.system)
                self.onInterruption?()
            }
        }
    }

    private func classify(_ outputs:[AVAudioSessionPortDescription])->PulseCallOutput {
        guard !outputs.isEmpty else{return .system}
        if outputs.count != 1{return .external}
        switch outputs[0].portType {
        case .builtInSpeaker:return .speaker
        case .builtInReceiver:return .receiver
        case .bluetoothA2DP,.bluetoothHFP,.bluetoothLE:return .bluetooth
        case .headphones,.headsetMic:return .headphones
        default:return .external
        }
    }

    private func refreshRoute(){
        guard owner != nil else{return}
        let actual=classify(AVAudioSession.sharedInstance().currentRoute.outputs)
        // A receiver can be switched explicitly. External outputs never
        // enable this control, and a non-app speaker choice stays with the OS.
        if actual != .speaker && actual != .receiver{appSpeakerOverride=false}
        route=PulseCallRoute(output:actual,canToggleSpeaker:actual == .receiver || (actual == .speaker && appSpeakerOverride))
    }
}
