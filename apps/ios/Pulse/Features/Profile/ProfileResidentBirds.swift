import UIKit

@MainActor final class ProfileResidentBirds: NSObject {
    private var renderer: ProfileBirdRenderer?
    private var permit: (@MainActor () -> Bool)?, audience: (@MainActor () -> UUID)?
    private var openAccess: (@MainActor (@escaping @MainActor () -> UUID?) -> NativeProfileTreeAccess?)?
    private let owner = UUID()
    private var revision: UUID?, source: NativeProfileTreeAccess?, request: Task<Void,Error>?
    private var lifetime: ProfileTreeFrameLifetime?, stopWatching: (@MainActor () -> Void)?
    private var display: CADisplayLink?, geometryDirty = false

    init(renderer: ProfileBirdRenderer, permit: @escaping @MainActor () -> Bool, audience: @escaping @MainActor () -> UUID,
         openAccess: @escaping @MainActor (@escaping @MainActor () -> UUID?) -> NativeProfileTreeAccess?) {
        self.renderer = renderer; self.permit = permit; self.audience = audience; self.openAccess = openAccess
        super.init()
        renderer.attach(owner, requestLocalFrame: { [weak self] in self?.scheduleLocal() },
                        onDisplaced: { [weak self] in self?.invalidate() })
    }

    deinit {
        request?.cancel()
        // A released owner cannot leave a valid-looking last frame on a longer-lived native surface.
        let retired = renderer, key = owner, access = source, unwatch = stopWatching
        if retired != nil || access != nil {
            Task { @MainActor in unwatch?(); retired?.detach(key); access?.close() }
        }
    }

    /// Explicit new grant only. A camera change, recull, or transport loss is never a network request.
    func refresh() async throws {
        invalidate()
        guard !Task.isCancelled, renderer?.owns(owner) == true, permit?() == true, let epoch = audience?(), let openAccess else { return }
        let visit = UUID(); revision = visit
        guard let access = openAccess({ [weak self] in
            guard let self, self.audience?() == epoch else { return nil }
            return self.revision
        }) else { invalidate(); return }
        source = access
        let job = Task { try await access.refreshFrame() }; request = job
        defer { if revision == visit { request = nil } }
        do {
            try await withTaskCancellationHandler { try await job.value } onCancel: { job.cancel() }
            try Task.checkCancellation()
            guard revision == visit, source === access else { return }
            guard permit?() == true, audience?() == epoch, renderer?.owns(owner) == true,
                  let life = access.currentFrameLifetime() else { invalidate(); return }
            lifetime = life
            stopWatching = life.onRetirement { [weak self, weak life] in
                guard let self, let life, self.revision == visit, self.lifetime === life else { return }
                self.invalidate()
            }
            guard stopWatching != nil else { invalidate(); return }
            draw()
        } catch {
            if revision == visit { invalidate() }
            if Task.isCancelled { throw CancellationError() }
        }
    }

    private func scheduleLocal() { geometryDirty = true; scheduleTick() }
    private func scheduleTick() {
        guard display == nil, lifetime?.isLive == true, renderer?.owns(owner) == true else { return }
        let link = CADisplayLink(target: self, selector: #selector(tick(_:)))
        display = link; link.add(to: .main, forMode: .common)
    }
    @objc private func tick(_ sender: CADisplayLink) {
        guard display === sender else { sender.invalidate(); return }
        if geometryDirty { geometryDirty = false; draw() }
        else if renderer?.retainedIsCurrent(owner) == true { return }
        if !geometryDirty, renderer?.hasPixelsOrWork(owner) != true { sender.invalidate(); if display === sender { display = nil } }
    }

    private func draw() {
        guard let sink = renderer, sink.owns(owner), let life = lifetime, life.isLive,
              permit?() == true, let source, let visit = revision, let frame = source.currentFrame() else { invalidate(); return }
        sink.stage(owner, frame: frame) { [weak self, weak source, weak life] in
            guard let self, let source, let life, self.renderer?.owns(self.owner) == true,
                  self.revision == visit, self.lifetime === life, life.isLive, self.source === source,
                  self.permit?() == true, source.currentFrame() != nil else { return false }
            return life.isLive
        }
        // Static trees recheck authorization/wood identity only. An unfitted or absent bird starts no ticker.
        if sink.hasPixelsOrWork(owner) { scheduleTick() }
    }

    func invalidate() {
        revision = nil; display?.invalidate(); display = nil; geometryDirty = false
        stopWatching?(); stopWatching = nil; lifetime = nil
        request?.cancel(); request = nil
        let access = source; source = nil
        renderer?.revoke(owner); access?.close()
    }
    func close() { invalidate(); renderer?.detach(owner); renderer = nil; permit = nil; audience = nil; openAccess = nil }
}
