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
        content.phaseAnimator([1.0,0.70,1.0],trigger:pulse) { layer, phase in
            let value=(observation.scope == nil || !confirmed) ? 1.0 : 1-(1-phase)*(intensity == .gentle ? 0.42:1)
            layer.opacity(value).scaleEffect(CGFloat(0.92+0.08*value)).offset(y:CGFloat((1-value)*4))
        } animation: { _ in .easeOut(duration:0.15) }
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
        content.phaseAnimator([0.0,1.0,0.0],trigger:pulse){layer,phase in
            let travel=activeCue == nil ? 0 : phase*(intensity == .gentle ? 0.38:1)
            layer.opacity(1-0.28*travel).scaleEffect(x:1+0.06*travel,y:1-0.07*travel)
                .offset(y:4*travel)
        }animation:{_ in .easeOut(duration:0.18)}
        .onChange(of:activeCue,initial:true){_,fresh in
            if fresh?.claim()==true{pulse &+= 1}
        }
    }
}
