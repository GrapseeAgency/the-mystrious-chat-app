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

/// Explicit scalar types avoid SwiftUI's phase-builder numeric overload explosion.
private struct RoomConfirmationTransform: ViewModifier {
    let alpha: Double
    let x: CGFloat
    let y: CGFloat
    let offsetY: CGFloat
    func body(content: Content) -> some View {
        content.opacity(alpha).scaleEffect(x: x, y: y).offset(y: offsetY)
    }
}

/// A quiet, one-shot response to a new committed state, not a loading
/// flourish. The existing placeholder/checkmark remains the source of truth.
@MainActor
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

    private func transform(at phase: Double) -> RoomConfirmationTransform {
        let amplitude: Double = (observation.scope == nil || !confirmed) ? 0 : (intensity == .gentle ? 0.35 : 1)
        let settle: Double = (1 - phase) * (1 - phase) * amplitude
        let stroke: Double = sin(Double.pi * phase) * amplitude
        let x: Double = tombstone ? 1 - 0.035 * settle : 1 - 0.13 * settle + 0.07 * stroke
        let y: Double = tombstone ? 1 - 0.075 * settle : x
        let alpha: Double = 1 - (tombstone ? 0.26 : 0.20) * settle
        let offset: Double = tombstone ? 4 * settle : -2 * stroke
        return RoomConfirmationTransform(alpha: alpha, x: CGFloat(x), y: CGFloat(y), offsetY: CGFloat(offset))
    }

    func body(content: Content) -> some View {
        content.phaseAnimator([1.0, 0.0, 0.68, 1.0] as [Double], trigger: pulse) { layer, phase in
            layer.modifier(transform(at: phase))
        } animation: { phase in
            phase == 0 ? Animation.linear(duration: 0.04) : Animation.easeOut(duration: phase < 1 ? 0.13 : 0.25)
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

@MainActor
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

    private func transform(at phase: Double) -> RoomConfirmationTransform {
        let amplitude: Double = activeCue == nil ? 0 : (intensity == .gentle ? 0.35 : 1)
        let settle: Double = (1 - phase) * (1 - phase) * amplitude
        let fold: Double = sin(Double.pi * phase) * amplitude
        let x: Double = 1 + 0.05 * settle - 0.025 * fold
        let y: Double = 1 - 0.14 * settle + 0.015 * fold
        return RoomConfirmationTransform(alpha: 1 - 0.27 * settle, x: CGFloat(x), y: CGFloat(y), offsetY: CGFloat(5 * settle))
    }

    func body(content:Content)->some View{
        content.phaseAnimator([1.0, 0.0, 0.67, 1.0] as [Double], trigger: pulse) { layer, phase in
            layer.modifier(transform(at: phase))
        } animation: { phase in
            phase == 0 ? Animation.linear(duration: 0.04) : Animation.easeOut(duration: phase < 1 ? 0.15 : 0.29)
        }
        .onChange(of:activeCue,initial:true){_,fresh in
            if fresh?.claim()==true{pulse &+= 1}
        }
    }
}
