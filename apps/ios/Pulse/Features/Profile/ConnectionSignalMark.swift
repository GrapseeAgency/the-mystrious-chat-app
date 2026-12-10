import SwiftUI

/// A faceted ignition stroke for Spark and two interlocking pen strokes for Flare.
struct ConnectionSignalMark: View {
    let signal: String?
    let state: String?
    let tint: Color
    var receiptCue: String? = nil
    var receiptAtUptime: TimeInterval? = nil
    @Environment(\.accessibilityReduceMotion) private var systemReduced
    @Environment(\.pulseAnimationIntensity) private var intensity
    @Environment(\.scenePhase) private var scenePhase
    @AppStorage(PulsePrefs.reducedMotionKey) private var appReduced = false
    @State private var sceneStart: TimeInterval?
    @State private var consumedCue: String?

    private var mayMove: Bool {
        receiptCue != nil && scenePhase == .active && !systemReduced && !appReduced && intensity != .still
    }

    var body: some View {
        TimelineView(.animation(minimumInterval: intensity == .gentle ? 1.0 / 30 : 1.0 / 60,
                                paused: !mayMove || sceneStart == nil)) { _ in
            let duration = intensity == .gentle ? 0.23 : 0.32
            let fraction = mayMove ? sceneStart.map { min(1, max(0, (ProcessInfo.processInfo.systemUptime - $0) / duration)) } ?? 1 : 1
            let remaining = 1 - fraction
            ConnectionSignalDrawing(signal: signal, state: state, tint: tint,
                                    progress: 1 - (intensity == .gentle ? 0.22 : 1.0) * remaining * remaining * remaining)
        }
        .accessibilityHidden(true)
        .onAppear {
            consumedCue = receiptCue
            // Only a current inbox action supplies its receipt time. Snapshot mounts remain still.
            if let receiptAtUptime, mayMove, validStart(receiptAtUptime) { sceneStart = receiptAtUptime }
        }
        .onChange(of: receiptCue) { _, current in
            guard let current else { sceneStart = nil; return }
            guard current != consumedCue else { return }
            consumedCue = current
            guard mayMove else {
                sceneStart = nil
                return
            }
            let start = receiptAtUptime ?? ProcessInfo.processInfo.systemUptime
            sceneStart = validStart(start) ? start : nil
        }
        .onChange(of: mayMove) { _, active in if !active { sceneStart = nil } }
        .onChange(of: intensity) { _, _ in sceneStart = nil }
        .onDisappear { sceneStart = nil }
        .task(id: sceneStart) {
            guard let started = sceneStart else { return }
            let left = (intensity == .gentle ? 0.23 : 0.32) - (ProcessInfo.processInfo.systemUptime - started)
            if left > 0 {
                do { try await Task.sleep(nanoseconds: UInt64(left * 1_000_000_000)) } catch { return }
            }
            if sceneStart == started { sceneStart = nil }
        }
    }

    private func validStart(_ start: TimeInterval) -> Bool {
        let age = ProcessInfo.processInfo.systemUptime - start
        return age >= 0 && age < (intensity == .gentle ? 0.23 : 0.32)
    }
}

private struct ConnectionSignalDrawing: View {
    let signal: String?
    let state: String?
    let tint: Color
    let progress: Double

    var body: some View {
        Canvas { context, size in
            let unit = min(size.width, size.height) / 24
            let dx = (size.width - 24 * unit) / 2
            let dy = (size.height - 24 * unit) / 2
            func point(_ x: CGFloat, _ y: CGFloat) -> CGPoint { CGPoint(x: dx + x * unit, y: dy + y * unit) }
            let accepted = state == "connected"
            let sent = state == "incoming" || state == "outgoing"
            let line = StrokeStyle(lineWidth: 1.55 * unit, lineCap: .round, lineJoin: .round)
            let t = min(1, max(0, progress))
            let inset = min(1, max(0, (t - 0.25) / 0.75))
            var primary = Path()
            var secondary = Path()
            if signal == "flare" {
                primary.move(to: point(12.2, 8.8))
                primary.addCurve(to: point(21, 9.2), control1: point(15.8, 4.4), control2: point(20.8, 5))
                primary.addCurve(to: point(11.3, 15.1), control1: point(21.1, 13), control2: point(16.3, 16.7))
                secondary.move(to: point(11.6, 15))
                secondary.addCurve(to: point(3, 14.7), control1: point(8, 19.4), control2: point(3.2, 18.8))
                secondary.addCurve(to: point(11.4, 8.7), control1: point(2.8, 11.4), control2: point(6.7, 7.7))
                if accepted {
                    secondary.addCurve(to: point(15, 11.8), control1: point(13.2, 9.1), control2: point(14.4, 10.2))
                } else if sent {
                    secondary.addCurve(to: point(13.7, 10.2), control1: point(12.6, 9.1), control2: point(13.2, 9.6))
                }
            } else {
                primary.move(to: point(14.8, 2.9))
                for pair in [(5.3, 12.9), (10.5, 12.9), (8.8, 21.1), (18.9, 10.5), (13.6, 10.5)] {
                    primary.addLine(to: point(CGFloat(pair.0), CGFloat(pair.1)))
                }
                primary.closeSubpath()
                secondary.move(to: point(accepted || sent ? 17.7 : 18.5, accepted || sent ? 4.4 : 5.2))
                secondary.addLine(to: point(accepted || sent ? 21.4 : 20.5, accepted || sent ? 7.8 : 7.2))
                if accepted {
                    var facet = Path()
                    facet.move(to: point(10.5, 12.9))
                    facet.addLine(to: point(13.6, 10.5))
                    facet.addLine(to: point(18.9, 10.5))
                    facet.addLine(to: point(8.8, 21.1))
                    facet.closeSubpath()
                    context.fill(facet, with: .color(tint.opacity(0.24 * inset)))
                }
            }
            context.stroke(primary.trimmedPath(from: 0, to: CGFloat(t)), with: .color(tint), style: line)
            context.stroke(secondary.trimmedPath(from: 0, to: CGFloat(inset)), with: .color(tint.opacity(0.82)), style: line)
        }
    }
}
