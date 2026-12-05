import ImageIO
import QuartzCore
import SwiftUI
import UIKit

/// Plays an offline-rendered Three.js atlas. There is no web runtime or chat
/// input here; the native view merely displays pre-rendered frames.
struct PulseBurstArtwork: UIViewRepresentable {
    var reaction: PulseReactionObject
    var onStarted: () -> Void = {}
    var onFinished: () -> Void = {}

    func makeUIView(context: Context) -> MotionAtlasView {
        MotionAtlasView(reaction: reaction, onStarted: onStarted, onFinished: onFinished)
    }

    func updateUIView(_ uiView: MotionAtlasView, context: Context) {
        uiView.onStarted = onStarted
        uiView.onFinished = onFinished
    }

    static func dismantleUIView(_ uiView: MotionAtlasView, coordinator: ()) {
        uiView.stop()
    }
}

@MainActor
final class MotionAtlasView: UIView, CAAnimationDelegate {
    private static let tile = 160
    private static let columns = 12
    private static let rows = 6
    private static let frameCount = columns * rows
    private static let atlases = NSCache<NSString, CGImage>()
    private let imageLayer = CALayer()
    private let reaction: PulseReactionObject
    private var hasPlayed = false
    private var cancelled = false
    var onStarted: () -> Void
    var onFinished: () -> Void

    init(reaction: PulseReactionObject, onStarted: @escaping () -> Void, onFinished: @escaping () -> Void) {
        self.reaction = reaction
        self.onStarted = onStarted
        self.onFinished = onFinished
        super.init(frame: .zero)
        isUserInteractionEnabled = false
        accessibilityElementsHidden = true
        isAccessibilityElement = false
        imageLayer.contentsGravity = .resize
        layer.addSublayer(imageLayer)
    }

    @available(*, unavailable)
    required init?(coder: NSCoder) { fatalError("MotionAtlasView requires an asset") }

    override func didMoveToWindow() {
        super.didMoveToWindow()
        if window == nil && hasPlayed { stop() }
        else { setNeedsLayout() }
    }

    override func layoutSubviews() {
        super.layoutSubviews()
        let side = min(bounds.width, bounds.height)
        CATransaction.begin()
        CATransaction.setDisableActions(true)
        imageLayer.frame = CGRect(
            x: (bounds.width - side) / 2, y: (bounds.height - side) / 2,
            width: side, height: side
        )
        CATransaction.commit()
        if window != nil, side > 0, !hasPlayed, !cancelled { play() }
    }

    private func play() {
        hasPlayed = true
        let key = reaction.stem as NSString
        if let atlas = Self.atlases.object(forKey: key) {
            present(atlas)
            return
        }
        guard let url = Bundle.main.url(forResource: reaction.stem, withExtension: "png") else {
            DispatchQueue.main.async { [weak self] in self?.onFinished() }
            return
        }
        DispatchQueue.global(qos: .userInitiated).async { [weak self] in
            let opts = [kCGImageSourceShouldCacheImmediately: true] as CFDictionary
            let atlas = CGImageSourceCreateWithURL(url as CFURL, nil)
                .flatMap { CGImageSourceCreateImageAtIndex($0, 0, opts) }
            DispatchQueue.main.async {
                guard let self, !self.cancelled, self.window != nil else { return }
                guard let atlas, atlas.width == Self.tile * Self.columns,
                      atlas.height == Self.tile * Self.rows else { self.onFinished(); return }
                Self.atlases.countLimit = 1
                Self.atlases.setObject(atlas, forKey: key)
                self.present(atlas)
            }
        }
    }

    private func present(_ atlas: CGImage) {
        let step = CAKeyframeAnimation(keyPath: "contentsRect")
        step.calculationMode = .discrete
        step.duration = CFTimeInterval(Self.frameCount) / 60
        let frames = (0..<Self.frameCount).map { i in
            NSValue(cgRect: CGRect(
                x: CGFloat(i % Self.columns) / CGFloat(Self.columns),
                y: CGFloat(i / Self.columns) / CGFloat(Self.rows),
                width: 1 / CGFloat(Self.columns), height: 1 / CGFloat(Self.rows)
            ))
        }
        guard let first = frames.first else { return }
        step.values = frames + [first]
        step.keyTimes = (0...Self.frameCount).map { NSNumber(value: Double($0) / Double(Self.frameCount)) }
        step.delegate = self
        CATransaction.begin()
        CATransaction.setDisableActions(true)
        imageLayer.contents = atlas
        imageLayer.contentsRect = first.cgRectValue
        imageLayer.add(step, forKey: "motion-atlas")
        CATransaction.commit()
        DispatchQueue.main.async { [weak self] in
            guard let self, !self.cancelled else { return }
            self.onStarted()
        }
    }

    func stop() {
        cancelled = true
        imageLayer.removeAnimation(forKey: "motion-atlas")
        imageLayer.contents = nil
    }

    nonisolated func animationDidStop(_ anim: CAAnimation, finished flag: Bool) {
        guard flag else { return }
        Task { @MainActor [weak self] in
            guard let self, !self.cancelled else { return }
            self.onFinished()
        }
    }
}
