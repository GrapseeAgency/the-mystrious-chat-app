import Foundation
import simd

struct DeformedPerch {
    let center, tangent, outward: SIMD3<Double>
}
struct OrdinaryFootPair {
    let stem: String, along: Double, azimuthRad: Double, radiusM: Double
    let leftContact, rightContact: SIMD3<Double>
    let narrow, wide: Double
}
struct OrdinaryPerchProof {
    let leftFits, rightFits, bodyClear, loadVerified: Bool
    var usable: Bool { leftFits && rightFits && bodyClear && loadVerified }
}

/// Immutable for ONE actual deformation/camera/visibility/asset revision; no accepted art => no wood.
/// Sample visible, currently deformed sockets, not rest poses. RH +Y-up metres from the root collar.
@MainActor protocol ProfilePerchWood: AnyObject {
    var sceneKey: String { get }
    var scopeKey: String { get }
    var orderedWood: [ProfileTreeStem] { get }
    func sampleVisibleSocket(stem: String, along: Double, azimuthRad: Double) -> DeformedPerch?
    /// Verify both footprints at the shared morph; check local curvature/taper, clearance and load.
    /// A social mark, two points or radius alone cannot establish bearing capacity or art fit.
    func certifyOrdinaryPair(_ pair: OrdinaryFootPair, avoiding: [OrdinaryFootPair]) -> OrdinaryPerchProof?
}

struct OrdinaryBirdStill {
    let mark: String
    let feetCenter, xTangent, yOutward: SIMD3<Double>
    let gripNarrow, gripWide: Double
    var assetRole: String { "anuxeve.avifauna.ordinary.v1" }
    var clip: String { "perch_idle" }
    var seconds: Double { 0 }
    var rootNode: String { "Mount" }
    /// RH glTF +X twig / +Y bark normal / -Z beak. The host uses this matrix once in tree space,
    /// never as a screen projection or a second wind animation.
    var rootTransform: simd_float4x4 {
        func column(_ v: SIMD3<Double>, _ w: Float) -> SIMD4<Float> { .init(Float(v.x),Float(v.y),Float(v.z),w) }
        return .init(columns: (column(xTangent,0),column(yOutward,0),column(simd_cross(xTangent,yOutward),0),column(feetCenter,1)))
    }
    // Absolute grip_narrow / grip_wide AFTER sampling perch_idle(0), not on top of last frame's weights.
}

/// One slot per physical bird layer. queuePaint gets an opaque ticket, never poses that could be cached.
/// Consume it with presentIfCurrent at the final synchronous presentation boundary. maskAndDiscard hides
/// the bird layer and discards pending commands, instances and compositor buffers. A GPU completion may
/// not independently show an old pass. No slot or surface is installed by default.
@MainActor final class ProfileBirdSurface {
    private let readWood: @MainActor () -> ProfilePerchWood?
    private let queuePaint: @MainActor (ProfileBirdSubmission) -> Void
    private let maskAndDiscard: @MainActor () -> Void
    private weak var owner: ProfileBirdRenderer?
    private var pending: ProfileBirdSubmission?
    private var generation: UInt64 = 0

    init(readWood: @escaping @MainActor () -> ProfilePerchWood?, queuePaint: @escaping @MainActor (ProfileBirdSubmission) -> Void,
         maskAndDiscard: @escaping @MainActor () -> Void) {
        self.readWood = readWood; self.queuePaint = queuePaint; self.maskAndDiscard = maskAndDiscard; maskAndDiscard()
    }
    fileprivate var presentedWood: ProfilePerchWood? { readWood() }
    fileprivate func belongs(to renderer: ProfileBirdRenderer) -> Bool { owner === renderer }
    fileprivate func claim(_ renderer: ProfileBirdRenderer) {
        let old = owner; generation &+= 1; owner = renderer; pending = nil
        if old !== renderer { old?.lostSurface() }
        if owner === renderer { maskAndDiscard() }
    }
    fileprivate func queue(_ renderer: ProfileBirdRenderer, _ ticket: ProfileBirdSubmission) {
        guard owner === renderer else { return }; pending = ticket; queuePaint(ticket)
    }
    fileprivate func erase(_ renderer: ProfileBirdRenderer) {
        guard owner === renderer else { return }; generation &+= 1; pending = nil; maskAndDiscard()
    }
    fileprivate func release(_ renderer: ProfileBirdRenderer) {
        guard owner === renderer else { return }; generation &+= 1; pending = nil; owner = nil; maskAndDiscard()
    }
    @discardableResult func presentIfCurrent(_ ticket: ProfileBirdSubmission, present: ([OrdinaryBirdStill]) -> Void) -> Bool {
        guard pending === ticket else { return false }; pending = nil
        let before = generation
        var began = false
        defer {
            // Reentrant retirement/ownership transfer while drawing: mask after the callback as well.
            if began, generation != before { pending = nil; owner?.woodChanged(); maskAndDiscard() }
        }
        let accepted = owner?.consume(ticket) { rows in began = true; present(rows) } == true
        return accepted && generation == before
    }
    /// Signal cull, loss, and every camera/deformation/asset revision BEFORE presenting changed wood.
    func woodChanged() { owner?.woodChanged() }
}

// Delayed platform callbacks may outlive a view. Their ticket carries no pose, mark, wood or owner.
final class ProfileBirdSubmission { fileprivate init() {} }

@MainActor final class ProfileBirdRenderer {
    private let surface: ProfileBirdSurface
    private var session: UUID?, wake: (@MainActor () -> Void)?
    private var queued: ProfileBirdSubmission?, stills: [OrdinaryBirdStill]?
    private var wood: ProfilePerchWood?, permit: (@MainActor () -> Bool)?
    private var presented = false, serial: UInt64 = 0

    private var displaced: (@MainActor () -> Void)?
    init(surface: ProfileBirdSurface) { self.surface = surface }

    func attach(_ key: UUID, requestLocalFrame: @escaping @MainActor () -> Void, onDisplaced: @escaping @MainActor () -> Void) {
        let old = displaced
        session = key; wake = requestLocalFrame; displaced = onDisplaced; clear()
        old?()
        if session == key { surface.claim(self) }
    }
    func owns(_ key: UUID) -> Bool { session == key && surface.belongs(to: self) }
    func detach(_ key: UUID) {
        guard session == key else { return }
        session = nil; wake = nil; displaced = nil; clear(); surface.release(self)
    }
    fileprivate func lostSurface() {
        let notify = displaced
        session = nil; wake = nil; displaced = nil; clear(); notify?()
    }
    func revoke(_ key: UUID) { if owns(key) { clear() } }
    fileprivate func woodChanged() { clear(); wake?() }
    func hasPixelsOrWork(_ key: UUID) -> Bool { owns(key) && (presented || queued != nil) }
    func retainedIsCurrent(_ key: UUID) -> Bool {
        guard hasPixelsOrWork(key) else { return false }
        let generation = serial, here = surface.presentedWood
        guard permit?() == true else { if serial == generation { clear() }; return false }
        guard serial == generation else { return false }
        guard here === wood else { woodChanged(); return false }
        return true
    }

    private func clear() {
        let dirty = queued != nil || presented
        serial &+= 1; queued = nil; stills = nil; wood = nil; permit = nil; presented = false
        if dirty { surface.erase(self) }
    }

    private func sameStem(_ a: ProfileTreeStem, _ b: ProfileTreeStem) -> Bool {
        a.key == b.key && a.parent == b.parent && a.site == b.site && a.lengthQ == b.lengthQ &&
        a.radiusQ == b.radiusQ && a.angleMilliTurns == b.angleMilliTurns && a.parentAlong == b.parentAlong &&
        a.localDirection == b.localDirection && a.lengthM == b.lengthM &&
        a.baseRadiusM == b.baseRadiusM && a.tipRadiusM == b.tipRadiusM
    }
    private func finite(_ v: SIMD3<Double>) -> Bool { v.x.isFinite && v.y.isFinite && v.z.isFinite }

    private func floatSafe(_ v: SIMD3<Double>) -> Bool { Float(v.x).isFinite && Float(v.y).isFinite && Float(v.z).isFinite }

    func stage(_ key: UUID, frame: ProfileTreeFrame, current: @escaping @MainActor () -> Bool) {
        guard owns(key) else { return }
        clear()
        let generation = serial
        guard owns(key), (1...32).contains(frame.birds.count), (1...384).contains(frame.stems.count), current(), let tree = surface.presentedWood,
              tree.sceneKey == frame.sceneKey, tree.scopeKey == frame.scopeKey,
              frame.stems.elementsEqual(tree.orderedWood, by: sameStem) else { return }
        var stems: [String:ProfileTreeStem] = [:], used = Set<String>()
        for stem in frame.stems { guard stems.updateValue(stem, forKey: stem.key) == nil else { return } }
        var accepted = [OrdinaryBirdStill](), occupied = [OrdinaryFootPair]()
        for mark in frame.birds {
            guard mark.kind == "resident-bird", used.insert(mark.key).inserted, let stem = stems[mark.stem] else { return }
            let along = mark.mount.along, angle = mark.mount.azimuthRad
            let r = stem.baseRadiusM + along*(stem.tipRadiusM-stem.baseRadiusM)
            guard r.isFinite, (Self.minRadius...Self.maxRadius).contains(r),
                  let p = tree.sampleVisibleSocket(stem: stem.key, along: along, azimuthRad: angle),
                  finite(p.center), finite(p.tangent), finite(p.outward), abs(simd_length_squared(p.tangent)-1) < 1e-5,
                  abs(simd_length_squared(p.outward)-1) < 1e-5, abs(simd_dot(p.tangent,p.outward)) <= 1e-5 else { continue }
            let tangent = simd_normalize(p.tangent)
            let outward = simd_normalize(p.outward - tangent * simd_dot(p.outward,tangent))
            let rise = tangent.y
            guard abs(rise) <= Self.maxRise else { continue }
            let upDot = (outward.y - rise*simd_dot(outward,tangent)) / sqrt(1-rise*rise)
            guard upDot.isFinite, upDot >= Self.minUp else { continue }
            let feet = p.center + outward*r
            let left = feet - tangent*Self.halfSpan, right = feet + tangent*Self.halfSpan
            guard floatSafe(feet), floatSafe(left), floatSafe(right), left != right else { continue }
            let narrow = min(1,max(0,(Self.nominal-r)/(Self.nominal-Self.minRadius)))
            let wide = min(1,max(0,(r-Self.nominal)/(Self.maxRadius-Self.nominal)))
            let pair = OrdinaryFootPair(stem: stem.key, along: along, azimuthRad: angle, radiusM: r,
                                        leftContact: left, rightContact: right, narrow: narrow, wide: wide)
            guard tree.certifyOrdinaryPair(pair, avoiding: occupied)?.usable == true else { continue }
            occupied.append(pair)
            accepted.append(.init(mark: mark.key, feetCenter: feet, xTangent: tangent, yOutward: outward,
                                  gripNarrow: narrow, gripWide: wide))
        }
        guard !accepted.isEmpty, surface.presentedWood === tree, current(), serial == generation, owns(key) else { return }
        let submission = ProfileBirdSubmission()
        wood = tree; permit = current; stills = accepted; queued = submission
        surface.queue(self, submission)
    }

    fileprivate func consume(_ ticket: ProfileBirdSubmission, present: ([OrdinaryBirdStill]) -> Void) -> Bool {
        guard queued === ticket else { return false } // stale/replayed tickets do not erase a new visit
        let generation = serial
        guard surface.presentedWood === wood, permit?() == true, serial == generation, let batch = stills else {
            if queued === ticket { clear() }; return false
        }
        queued = nil; stills = nil; presented = true
        present(batch)
        // A backend may synchronously retire/replace the surface inside its own submission callback.
        if serial != generation { return false }
        guard surface.presentedWood === wood, permit?() == true, serial == generation else {
            if serial == generation { clear() }; return false
        }
        return true
    }

    // Validated ordinary art envelope on a straight, uniform cylindrical gauge (metres), not a release or load rule.
    private static let minRadius = 0.00287663, nominal = 0.00394058, maxRadius = 0.00500454, halfSpan = 0.00961966
    private static let maxRise = 0.42261826174069944, minUp = 0.9396926207859084 // sin(25°), cos(20°)
}
