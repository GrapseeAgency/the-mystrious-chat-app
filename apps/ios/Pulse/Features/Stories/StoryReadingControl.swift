import SwiftUI

private enum StoryReadingInk {
    static let paper = Color(red: 1, green: 241.0 / 255, blue: 207.0 / 255)
    static let shadow = Color(red: 16.0 / 255, green: 23.0 / 255, blue: 34.0 / 255)
}

/// A transparent native glyph and a solid ink backing remain legible on both bright photos and films.
struct StoryReadingControl: View {
    let paused: Bool
    let enabled: Bool
    let onChoose: () -> Void
    var body: some View {
        Button(action: onChoose) {
            HStack(spacing: 6) {
                Canvas { g, size in
                    let w = size.width, h = size.height
                    var p = Path()
                    if paused {
                        p.move(to: CGPoint(x: w*0.27, y: h*0.14))
                        p.addLine(to: CGPoint(x: w*0.82, y: h*0.5))
                        p.addLine(to: CGPoint(x: w*0.27, y: h*0.86))
                        p.closeSubpath()
                        g.fill(p, with: .color(StoryReadingInk.paper))
                    } else {
                        for k in [CGFloat(0.32), CGFloat(0.68)] {
                            p.move(to: CGPoint(x: w*k, y: h*0.16)); p.addLine(to: CGPoint(x: w*k, y: h*0.84))
                        }
                        g.stroke(p, with: .color(StoryReadingInk.paper), style: StrokeStyle(lineWidth: w*0.16, lineCap: .round))
                    }
                }.frame(width: 15, height: 15).accessibilityHidden(true).allowsHitTesting(false)
                Text(paused ? "Resume" : "Pause").font(.subheadline.weight(.semibold)).foregroundStyle(.white)
            }
            .padding(.horizontal, 12).frame(minHeight: 44)
            .background(StoryReadingInk.shadow.opacity(0.92), in: Capsule()).contentShape(Capsule())
        }
        .buttonStyle(.plain).disabled(!enabled)
        .accessibilityLabel(paused ? "Resume story playback" : "Pause story playback")
    }
}

/// Explicit page changes while the underlying content is free to scroll in reading mode.
struct StoryReadingStep: View {
    let forward: Bool
    let enabled: Bool
    let onStep: () -> Void
    var body: some View {
        Button(action: onStep) {
            Image(systemName: forward ? "chevron.forward" : "chevron.backward")
                .font(.system(size: 13, weight: .semibold)).foregroundStyle(.white)
                .frame(width: 29, height: 29).background(StoryReadingInk.shadow.opacity(0.92), in: Circle())
                .frame(width: 44, height: 44).contentShape(Rectangle())
        }
        .buttonStyle(.plain).disabled(!enabled)
        .accessibilityLabel(forward ? "Next story" : "Previous story")
    }
}
