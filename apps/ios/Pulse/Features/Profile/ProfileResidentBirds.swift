import UIKit
import simd

struct DeformedPerch {
    let center, tangent, outward: SIMD3<Double>
}
struct OrdinaryBirdStill {
    let mark: String
    let feetCenter, xTangent, yOutward: SIMD3<Double>
    var assetRole: String { "anuxeve.avifauna.ordinary.v1" }
    var clip: String { "perch_idle" }
    var seconds: Double { 0 }
}

/// Sampling happens on already-deformed, currently presented wood. Return nil unless the approved
/// ordinary bird fits the actual radius, tilt and grip. No guessed measurements or juvenile fallback.
@MainActor protocol ProfileBirdRenderer: AnyObject {
    func matchesWood(sceneKey: String, scopeKey: String, orderedWood: [ProfileTreeStem]) -> Bool
    func ordinaryGrip(stemKey: String, along: Double, azimuthRad: Double, radiusM: Double) -> DeformedPerch?
    /// Atomic replacement only, ordinary idle t=0. Feet center +X tangent, +Y outward, forward -Z.
    /// Never animate an old-only mark or retain pixels across grants.
    func replaceOrdinaryStills(_ birds: [OrdinaryBirdStill])
    func clearImmediately()
}

@MainActor final class ProfileResidentBirds: NSObject {
    private weak var renderer: ProfileBirdRenderer?
    private var permit: (@MainActor () -> Bool)?, audience: (@MainActor () -> UUID)?
    private var openAccess: (@MainActor (@escaping @MainActor () -> UUID?) -> NativeProfileTreeAccess?)?
    private var revision: UUID?, source: NativeProfileTreeAccess?, request: Task<Void,Error>?
    private var display: CADisplayLink?

    init(renderer: ProfileBirdRenderer, permit: @escaping @MainActor () -> Bool, audience: @escaping @MainActor () -> UUID,
         openAccess: @escaping @MainActor (@escaping @MainActor () -> UUID?) -> NativeProfileTreeAccess?) {
        self.renderer = renderer; self.permit = permit; self.audience = audience; self.openAccess = openAccess
    }

    /// Does not enroll or restore old data. Nothing fetches on binding, and the native release gate stays closed.
    func refresh() async throws {
        invalidate()
        guard !Task.isCancelled, permit?() == true, let epoch = audience?(), let openAccess else { return }
        let visit = UUID()
        revision = visit
        guard let access = openAccess({ [weak self] in
            guard let self, self.audience?() == epoch else { return nil }
            return self.revision
        }) else { invalidate(); return }
        source = access
        let job = Task { try await access.refreshFrame() }
        request = job
        defer { if revision == visit { request = nil } }
        do {
            try await withTaskCancellationHandler { try await job.value } onCancel: { job.cancel() }
            try Task.checkCancellation()
            if revision == visit, source === access, permit?() == true, audience?() == epoch { draw() }
        } catch {
            if revision == visit { invalidate() }
            if Task.isCancelled { throw CancellationError() }
        }
    }

    @objc private func tick(_ sender: CADisplayLink) { draw() }

    private func draw() {
        guard let sink = renderer, permit?() == true, let source, let frame = source.currentFrame() else {
            invalidate(); return
        }
        guard !frame.birds.isEmpty, sink.matchesWood(sceneKey: frame.sceneKey, scopeKey: frame.scopeKey, orderedWood: frame.stems) else {
            stopDrawing(); return
        }
        let wood = Dictionary(uniqueKeysWithValues: frame.stems.map { ($0.key,$0) })
        var rows: [OrdinaryBirdStill] = []
        for mark in frame.birds {
            guard mark.kind == "resident-bird", let stem = wood[mark.stem] else { stopDrawing(); return }
            let r = stem.baseRadiusM + mark.mount.along * (stem.tipRadiusM - stem.baseRadiusM)
            guard r.isFinite, r > 0 else { stopDrawing(); return }
            guard let p = sink.ordinaryGrip(stemKey: stem.key, along: mark.mount.along, azimuthRad: mark.mount.azimuthRad, radiusM: r),
                  abs(simd_length_squared(p.tangent)-1) < 1e-5, abs(simd_length_squared(p.outward)-1) < 1e-5,
                  abs(simd_dot(p.tangent,p.outward)) < 1e-5 else { continue }
            let feet = p.center + p.outward*r
            if feet.x.isFinite, feet.y.isFinite, feet.z.isFinite {
                rows.append(.init(mark: mark.key, feetCenter: feet, xTangent: p.tangent, yOutward: p.outward))
            }
        }
        // No suspensions since the first read; still recheck the lease in case sampling crossed expiry.
        guard !rows.isEmpty, permit?() == true, self.source === source,
              let now = source.currentFrame(), now.sharesRenderScope(with: frame) else { stopDrawing(); return }
        sink.replaceOrdinaryStills(rows)
        if display == nil, self.source === source, revision != nil {
            let link = CADisplayLink(target: self, selector: #selector(tick(_:)))
            display = link; link.add(to: .main, forMode: .common)
        }
    }
    private func stopDrawing() { display?.invalidate(); display = nil; renderer?.clearImmediately() }
    func invalidate() {
        revision = nil; request?.cancel(); request = nil
        source?.close(); source = nil; stopDrawing()
    }
    func close() { invalidate(); renderer = nil; permit = nil; audience = nil; openAccess = nil }
}
