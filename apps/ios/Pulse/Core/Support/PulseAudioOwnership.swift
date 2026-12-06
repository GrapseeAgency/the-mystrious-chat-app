import Foundation
import AVFoundation
import Combine
import SwiftUI

/// In-process exclusion for audio-session configuration. An old teardown must
/// not restore/deactivate a newer owner's session. OS interruptions are separate.
final class PulseAudioOwnership {
    static let shared = PulseAudioOwnership()
    private let lock = NSLock()
    private var owner: UUID?
    private var pausePlayback: (() -> Void)?

    /// A real call/recorder may ask a passive preview to yield. Never call
    /// view code under the ownership lock, or take over an exclusive owner.
    func acquire(_ token: UUID) -> Bool {
        lock.lock()
        let pause = owner != token ? pausePlayback : nil
        lock.unlock()
        pause?()
        lock.lock(); defer { lock.unlock() }
        guard owner == nil || owner == token else { return false }
        owner = token
        pausePlayback = nil
        return true
    }

    /// Optional gesture capture must not interrupt a playing note or soundtrack.
    func acquireIfIdle(_ token: UUID) -> Bool {
        lock.lock(); defer { lock.unlock() }
        guard owner == nil else { return false }
        owner = token
        return true
    }

    func acquirePlayback(_ token:UUID, pause:@escaping ()->Void)->Bool {
        lock.lock(); defer{lock.unlock()}
        guard owner==nil || owner==token else{return false}
        owner=token
        pausePlayback=pause
        return true
    }

    func release(_ token: UUID) {
        lock.lock(); defer { lock.unlock() }
        if owner == token { owner = nil; pausePlayback=nil }
    }
}

enum PulseMediaRouteLoss {
    static func disconnected(_ note:Notification)->Bool{
        guard let reason=note.userInfo?[AVAudioSessionRouteChangeReasonKey] as? UInt,
              AVAudioSession.RouteChangeReason(rawValue:reason) == .oldDeviceUnavailable else{return false}
        let previous=(note.userInfo?[AVAudioSessionRouteChangePreviousRouteKey] as? AVAudioSessionRouteDescription)?.outputs
        if let previous,!previous.isEmpty,
           previous.allSatisfy({$0.portType == .builtInSpeaker || $0.portType == .builtInReceiver}){
            return false
        }
        return true
    }
}

struct PulseProfileOutputProtection:ViewModifier {
    let stop:()->Void
    func body(content:Content)->some View{
        content
            .onReceive(NotificationCenter.default.publisher(for:AVAudioSession.routeChangeNotification).receive(on:DispatchQueue.main)){note in
                if PulseMediaRouteLoss.disconnected(note){stop()}
            }
            .onReceive(NotificationCenter.default.publisher(for:AVAudioSession.interruptionNotification).receive(on:DispatchQueue.main)){note in
                let reason=note.userInfo?[AVAudioSessionInterruptionTypeKey] as? UInt
                if reason==AVAudioSession.InterruptionType.began.rawValue{stop()}
            }
    }
}

/// A passive, operation-bound lease. The caller silences its exact player
/// before releasing it; a finishing old task cannot stop a newer player.
@MainActor
final class PulseProfilePlaybackLease{
    let id=UUID()
    private var onLoss:(()->Void)?
    private(set) var active=false

    static func begin(onLoss:@escaping ()->Void)->PulseProfilePlaybackLease?{
        let lease=PulseProfilePlaybackLease()
        lease.onLoss=onLoss
        guard PulseAudioOwnership.shared.acquirePlayback(lease.id,pause:{[weak lease] in
            if Thread.isMainThread {
                MainActor.assumeIsolated{lease?.interrupt()}
            }else{
                DispatchQueue.main.async{lease?.interrupt()}
            }
        }) else{return nil}
        lease.active=true
        return lease
    }

    private func interrupt(){
        guard active else{return}
        onLoss?()
        finish()
    }

    func finish(){
        guard active else{return}
        active=false
        onLoss=nil
        PulseAudioOwnership.shared.release(id)
    }
}
