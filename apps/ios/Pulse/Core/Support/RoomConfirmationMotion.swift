import SwiftUI

private struct RoomConfirmationScopeKey: EnvironmentKey {
    static let defaultValue: String? = nil
}

extension EnvironmentValues {
    var roomConfirmationScope: String? {
        get { self[RoomConfirmationScopeKey.self] }
        set { self[RoomConfirmationScopeKey.self] = newValue }
    }
}

/// A quiet, one-shot response to a new committed state, not a loading
/// flourish. The existing placeholder/checkmark remains the source of truth.
struct RoomConfirmationInk: ViewModifier {
    let confirmed: Bool
    var tombstone = false
    @Environment(\.accessibilityReduceMotion) private var systemReduced
    @Environment(\.pulseAnimationIntensity) private var intensity
    @Environment(\.roomConfirmationScope) private var roomScope
    @Environment(\.scenePhase) private var scenePhase
    @AppStorage(PulsePrefs.reducedMotionKey) private var appReduced=false
    @State private var pulse = 0

    private struct Observation: Equatable {
        let scope: String?
        let confirmed: Bool
    }
    private var observation: Observation {
        let active = scenePhase == .active && !systemReduced && !appReduced && intensity != .still
        return Observation(scope: active ? roomScope : nil, confirmed: confirmed)
    }

    func body(content: Content) -> some View {
        content.phaseAnimator([1.0, 0.0, 0.68, 1.0], trigger: pulse) { layer, phase in
            let amplitude = (observation.scope == nil || !confirmed) ? 0.0 : (intensity == .gentle ? 0.35 : 1.0)
            let settle = (1-phase)*(1-phase)*amplitude
            let returnStroke = sin(.pi*phase)*amplitude
            let scaleX = tombstone ? 1-0.035*settle : 1-0.13*settle+0.07*returnStroke
            let scaleY = tombstone ? 1-0.075*settle : scaleX
            layer.opacity(1-(tombstone ? 0.26 : 0.20)*settle)
                .scaleEffect(x: CGFloat(scaleX), y: CGFloat(scaleY))
                .offset(y: CGFloat(tombstone ? 4*settle : -2*returnStroke))
        } animation: { phase in
            phase == 0 ? .linear(duration: 0.04) : .easeOut(duration: phase < 1 ? 0.13 : 0.25)
        }
        .onChange(of:observation){before,after in
            if let scope = after.scope, before.scope == scope, !before.confirmed, after.confirmed {
                pulse &+= 1
            }
        }
    }
}

/// Only an exact, newly applied delete receipt can mint this one-use cue.
/// The view gets an ID and timestamp, never the deleted message content.
@MainActor final class RoomOwnDeleteCue: Equatable {
    let id:String
    private let issued = ProcessInfo.processInfo.systemUptime
    private var claimed = false
    init(id:String){self.id=id}
    nonisolated static func ==(lhs:RoomOwnDeleteCue,rhs:RoomOwnDeleteCue)->Bool{lhs === rhs}
    func claim()->Bool {
        guard !claimed, ProcessInfo.processInfo.systemUptime-issued <= 0.85 else{return false}
        claimed=true
        return true
    }
}

@MainActor final class RoomOwnDeletePresentation: ObservableObject {
    @Published private(set) var cue:RoomOwnDeleteCue?
    private var generation=UUID()
    func invalidate(){generation=UUID();cue=nil}
    func begin(id:String, foreground:Bool)->()->Void{
        let ticket=generation
        return { [weak self] in
            guard foreground,let self,self.generation==ticket else{return}
            self.cue=RoomOwnDeleteCue(id:id)
        }
    }
}

private struct OwnDeleteCueKey:EnvironmentKey { static let defaultValue:RoomOwnDeleteCue?=nil }
extension EnvironmentValues {
    var roomOwnDeleteCue:RoomOwnDeleteCue? {
        get{self[OwnDeleteCueKey.self]}
        set{self[OwnDeleteCueKey.self]=newValue}
    }
}

struct RoomOwnDeleteInk:ViewModifier {
    let id:String
    let tombstone:Bool
    @Environment(\.roomOwnDeleteCue) private var cue
    @Environment(\.roomConfirmationScope) private var scope
    @Environment(\.scenePhase) private var scene
    @Environment(\.accessibilityReduceMotion) private var systemReduced
    @Environment(\.pulseAnimationIntensity) private var intensity
    @AppStorage(PulsePrefs.reducedMotionKey) private var appReduced=false
    @State private var pulse=0

    private var activeCue:RoomOwnDeleteCue? {
        guard tombstone,scope != nil,scene == .active,!systemReduced,!appReduced,intensity != .still,
              let cue,cue.id == id else{return nil}
        return cue
    }

    func body(content:Content)->some View{
        content.phaseAnimator([1.0, 0.0, 0.67, 1.0], trigger: pulse) { layer, phase in
            let amplitude = activeCue == nil ? 0.0 : (intensity == .gentle ? 0.35 : 1.0)
            let settle = (1-phase)*(1-phase)*amplitude
            let fold = sin(.pi*phase)*amplitude
            layer.opacity(1-0.27*settle)
                .scaleEffect(x: CGFloat(1+0.05*settle-0.025*fold), y: CGFloat(1-0.14*settle+0.015*fold))
                .offset(y: CGFloat(5*settle))
        } animation: { phase in
            phase == 0 ? .linear(duration: 0.04) : .easeOut(duration: phase < 1 ? 0.15 : 0.29)
        }
        .onChange(of:activeCue,initial:true){_,fresh in
            if fresh?.claim()==true{pulse &+= 1}
        }
    }
}
