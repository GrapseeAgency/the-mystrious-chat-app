import SwiftUI
import ImageIO

/// The note stays selectable; the original Three.js line is only decorative.
struct AnuxeveWhisperlineView: View {
    let content: String

    @Environment(\.scenePhase) private var phase
    @Environment(\.accessibilityReduceMotion) private var systemReduced
    @Environment(\.pulseAnimationIntensity) private var intensity
    @AppStorage(PulsePrefs.reducedMotionKey) private var appReduced = false
    @State private var poster: CGImage?
    @State private var frames: [CGImage] = []
    @State private var playID: UUID?
    @State private var playSource: String?
    @State private var start: TimeInterval?

    private static let width = 180
    private static let height = 36
    private static let columns = 8
    private static let rows = 4
    private var duration: TimeInterval { intensity == .gentle ? 0.82 : 1.04 }
    private var enabled: Bool { phase == .active && !systemReduced && !appReduced && intensity != .still }

    var body: some View {
        VStack(alignment: .leading, spacing: 5) {
            Text("WHISPERLINE").font(.caption2.weight(.semibold)).tracking(1.7)
            Text(content).lineSpacing(3).textSelection(.enabled)
            if let poster {
                if enabled {
                    Button {
                        if playID == nil {
                            playSource = content
                            playID = UUID()
                        } else { reset() }
                    } label: {
                        artwork(poster).frame(width: 112, height: 44, alignment: .leading)
                            .contentShape(Rectangle())
                    }
                    .buttonStyle(.plain)
                    .accessibilityLabel(playID == nil ? "Play Whisperline artwork" : "Stop Whisperline artwork")
                } else {
                    Image(decorative: poster, scale: 1).resizable().scaledToFit()
                        .frame(width: 112, height: 23)
                        .accessibilityHidden(true)
                }
            }
        }
        .padding(.horizontal, 12)
        .padding(.vertical, 8)
        .background(.primary.opacity(0.045), in: RoundedRectangle(cornerRadius: 12))
        .overlay(RoundedRectangle(cornerRadius: 12).strokeBorder(.primary.opacity(0.24), lineWidth: 1))
        .task {
            let work = Task.detached(priority: .utility) { Self.load(atlas: false) }
            let image = await withTaskCancellationHandler(operation: { await work.value }, onCancel: { work.cancel() })
            if !Task.isCancelled { poster = image }
        }
        .task(id: playID) {
            guard let request = playID, playSource == content, enabled else { return }
            let work = Task.detached(priority: .userInitiated) { Self.loadFrames() }
            let decoded = await withTaskCancellationHandler(operation: { await work.value }, onCancel: { work.cancel() })
            guard !Task.isCancelled, enabled, playID == request, playSource == content else { return }
            guard !decoded.isEmpty else { reset(); return }
            frames = decoded
            start = ProcessInfo.processInfo.systemUptime
            do { try await Task.sleep(for: .seconds(duration)) } catch { return }
            if !Task.isCancelled, playID == request { reset() }
        }
        .onChange(of: enabled) { _, active in if !active { reset() } }
        .onChange(of: intensity) { _, _ in reset() }
        .onChange(of: content) { _, _ in reset() }
        .onDisappear { reset() }
    }

    @ViewBuilder private func artwork(_ poster: CGImage) -> some View {
        if let start, enabled, playID != nil, playSource == content, !frames.isEmpty {
            TimelineView(.animation(minimumInterval: 1.0 / 30)) { _ in
                let elapsed = max(0, ProcessInfo.processInfo.systemUptime - start)
                let index = min(frames.count - 1, Int(elapsed / duration * Double(frames.count)))
                Image(decorative: frames[index], scale: 1).resizable().scaledToFit().frame(height: 23)
            }.accessibilityHidden(true)
        } else {
            Image(decorative: poster, scale: 1).resizable().scaledToFit().frame(height: 23)
                .accessibilityHidden(true)
        }
    }

    private func reset() { playID = nil; playSource = nil; start = nil; frames = [] }

    private nonisolated static func load(atlas: Bool) -> CGImage? {
        let name = atlas ? "whisperline-nacre" : "whisperline-nacre-still"
        guard let url = Bundle.main.url(forResource: name, withExtension: "webp"),
              let source = CGImageSourceCreateWithURL(url as CFURL, nil),
              let image = CGImageSourceCreateImageAtIndex(source, 0, nil),
              image.width == width * (atlas ? columns : 1),
              image.height == height * (atlas ? rows : 1) else { return nil }
        return image
    }

    private nonisolated static func loadFrames() -> [CGImage] {
        guard let atlas = load(atlas: true) else { return [] }
        var result: [CGImage] = []
        for frame in 0..<(columns * rows) {
            if Task.isCancelled { return [] }
            let crop = CGRect(x: CGFloat(frame % columns * width), y: CGFloat(frame / columns * height),
                              width: CGFloat(width), height: CGFloat(height))
            guard let image = atlas.cropping(to: crop) else { return [] }
            result.append(image)
        }
        return result
    }
}
