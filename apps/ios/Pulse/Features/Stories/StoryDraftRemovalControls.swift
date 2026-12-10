import SwiftUI

struct StoryDraftRemovalControls: View {
    let photo: Bool
    let reviewing: Bool
    let onReview: () -> Void
    let onKeep: () -> Void
    let onRemove: () -> Void
    @AccessibilityFocusState private var focusQuestion: Bool

    var body: some View {
        VStack(alignment: .leading, spacing: 4) {
            HStack(spacing: 7) {
                StoryProofSleeve(reviewing: reviewing)
                if reviewing {
                    let question: LocalizedStringKey = photo ? "Remove this photo from the draft?" : "Remove this video from the draft?"
                    Text(question).font(.subheadline.weight(.semibold))
                        .accessibilityAddTraits(.isHeader).accessibilityFocused($focusQuestion)
                } else {
                    let review: LocalizedStringKey = photo ? "Remove photo from draft" : "Remove video from draft"
                    Button(action: onReview) {
                        Text(review).frame(minHeight: 44)
                    }
                }
            }
            if reviewing {
                Text("Your caption and music stay. The original file is not deleted.").font(.footnote)
                ViewThatFits(in: .horizontal) {
                    HStack(spacing: 10) { choices }
                    VStack(alignment: .leading, spacing: 3) { choices }
                }
            }
        }
        .foregroundStyle(.white)
        .frame(maxWidth: .infinity, alignment: .leading)
        .onChange(of: reviewing) { _, open in focusQuestion = open }
    }

    @ViewBuilder private var choices: some View {
        let keep: LocalizedStringKey = photo ? "Keep photo" : "Keep video"
        let remove: LocalizedStringKey = photo ? "Remove photo" : "Remove video"
        Button(action: onKeep) { Text(keep).frame(minHeight: 44) }.buttonStyle(.bordered)
        Button(role: .destructive, action: onRemove) { Text(remove).frame(minHeight: 44) }
    }
}

/// Two independent ink strokes: the sleeve stays put while its slip lifts for review.
private struct StoryProofSleeve: View {
    let reviewing: Bool
    @Environment(\.accessibilityReduceMotion) private var systemStill
    @Environment(\.pulseAnimationIntensity) private var intensity
    @AppStorage(PulsePrefs.reducedMotionKey) private var appStill = false

    var body: some View {
        ZStack {
            Slip(lift: reviewing ? 3 : 0)
                .stroke(Color.white.opacity(0.83), style: StrokeStyle(lineWidth: 1.45, lineCap: .round, lineJoin: .round))
            Sleeve().stroke(Color.white, style: StrokeStyle(lineWidth: 1.45, lineCap: .round, lineJoin: .round))
        }
        .frame(width: 24, height: 24)
        .animation(systemStill || appStill || intensity == .still ? nil :
            .easeInOut(duration: intensity == .gentle ? 0.20 : 0.145), value: reviewing)
        .allowsHitTesting(false).accessibilityHidden(true)
    }

    private struct Slip: Shape {
        var lift: CGFloat
        var animatableData: CGFloat {
            get { lift }
            set { lift = newValue }
        }
        func path(in rect: CGRect) -> Path {
            var p = Path()
            p.move(to: .init(x: 5, y: 13-lift)); p.addLine(to: .init(x: 5, y: 6-lift))
            p.addLine(to: .init(x: 17, y: 6-lift)); p.addLine(to: .init(x: 17, y: 12-lift))
            p.move(to: .init(x: 8, y: 9-lift)); p.addLine(to: .init(x: 12, y: 9-lift))
            return p
        }
    }

    private struct Sleeve: Shape {
        func path(in rect: CGRect) -> Path {
            var p = Path()
            p.move(to: .init(x: 3, y: 11)); p.addLine(to: .init(x: 9, y: 15))
            p.addLine(to: .init(x: 13, y: 15)); p.addLine(to: .init(x: 20, y: 11))
            p.addLine(to: .init(x: 20, y: 20)); p.addLine(to: .init(x: 3, y: 20))
            p.closeSubpath()
            return p
        }
    }
}
