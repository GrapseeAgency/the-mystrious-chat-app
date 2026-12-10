import SwiftUI
import UIKit

/// Device schedules are clock values, not an instant on today's date: a DST gap must not shift a stored hour.
enum QuietHoursWallClock {
    static let calendar: Calendar = {
        var c = Calendar(identifier: .gregorian)
        c.timeZone = TimeZone(secondsFromGMT: 0)!
        return c
    }()
    static func date(_ minute: Int) -> Date { Date(timeIntervalSinceReferenceDate: Double(minute * 60)) }
    static func minute(of date: Date, in clock: Calendar) -> Int {
        let parts = clock.dateComponents([.hour, .minute], from: date)
        return (parts.hour ?? 0) * 60 + (parts.minute ?? 0)
    }
}

/// The check reads the saved local window. It has no reference to settings setters, notification APIs or audio.
struct QuietHoursInspector: View {
    let enabled: Bool
    let start: String
    let end: String
    @Environment(\.scenePhase) private var phase
    @Environment(\.locale) private var locale
    @State private var sample: Int?

    private var isActive: Bool { phase == .active && UIApplication.shared.applicationState == .active }
    private var from: Int { PulseWave8Logic.minutesOf(start) }
    private var until: Int { PulseWave8Logic.minutesOf(end) }

    private func display(_ minute: Int) -> String {
        let f = DateFormatter()
        f.locale = locale; f.calendar = QuietHoursWallClock.calendar; f.timeZone = QuietHoursWallClock.calendar.timeZone
        f.dateStyle = .none; f.timeStyle = .short
        return f.string(from: QuietHoursWallClock.date(minute))
    }
    private func choose(_ value: Int) {
        guard sample != nil, isActive, (0..<1440).contains(value) else { return }
        sample = value
    }
    private func validWallTime(_ value: String) -> Bool {
        let parts = value.split(separator: ":", omittingEmptySubsequences: false)
        guard parts.count == 2, (1...2).contains(parts[0].utf8.count), parts[1].utf8.count == 2,
              parts.allSatisfy({ $0.utf8.allSatisfy { (48...57).contains($0) } }),
              let h = Int(parts[0]), let m = Int(parts[1]) else { return false }
        return h < 24 && m < 60
    }

    var body: some View {
        VStack(alignment: .leading, spacing: 5) {
            if !validWallTime(start) || !validWallTime(end) {
                Text("One saved time is not a valid clock time. The app uses \(display(from)) to \(display(until)).")
                    .font(.footnote)
            } else if from == until {
                Text("From and Until match. No part of the day is quiet.").font(.footnote)
            }
            if let mark = sample, isActive {
                Text("Saved window: \(display(from)) to \(display(until))").font(.subheadline.weight(.semibold))
                if enabled {
                    Text("Check the daily window in local time. This does not change alerts or play a sound.").font(.footnote)
                } else {
                    Text("Quiet hours are off. You can check the saved window without turning them on.").font(.footnote)
                }
                QuietDayRail(start: from, end: until, minute: mark)
                DatePicker("Time to check", selection: Binding(
                    get: { QuietHoursWallClock.date(sample ?? mark) },
                    set: { choose(QuietHoursWallClock.minute(of: $0, in: QuietHoursWallClock.calendar)) }
                ), displayedComponents: .hourAndMinute)
                .environment(\.calendar, QuietHoursWallClock.calendar).environment(\.timeZone, QuietHoursWallClock.calendar.timeZone)
                let time = display(mark)
                let inside = PulseWave8Logic.isQuietHoursNow(enabled: true, start: start, end: end,
                    now: QuietHoursWallClock.date(mark), calendar: QuietHoursWallClock.calendar)
                if inside { Text("\(time) is inside the saved quiet window.").font(.subheadline) }
                else { Text("\(time) is outside the saved quiet window.").font(.subheadline) }
                ViewThatFits(in: .horizontal) {
                    HStack(spacing: 10) { edgeButtons }
                    VStack(alignment: .leading, spacing: 2) { edgeButtons }
                }
                Button { sample = nil } label: { Text("Close time check").frame(minHeight: 44) }
            } else {
                Button {
                    if isActive { sample = QuietHoursWallClock.minute(of: Date(), in: .current) }
                } label: {
                    Text("Check a time").frame(minHeight: 44)
                }.disabled(!isActive)
            }
        }
        .frame(maxWidth: .infinity, alignment: .leading)
        .onChange(of: phase) { _, next in if next != .active { sample = nil } }
        .onChange(of: enabled) { _, _ in sample = nil }
        .onChange(of: start) { _, _ in sample = nil }
        .onChange(of: end) { _, _ in sample = nil }
        .onDisappear { sample = nil }
    }

    @ViewBuilder private var edgeButtons: some View {
        Button { choose(from) } label: { Text("Check start").frame(minHeight: 44) }
        Button { choose(until) } label: { Text("Check end").frame(minHeight: 44) }
    }
}

private struct QuietDayRail: View {
    let start: Int, end: Int, minute: Int
    @Environment(\.layoutDirection) private var direction
    var body: some View {
        Canvas { context, size in
            let pad: CGFloat = 5, y = size.height * 0.54
            func x(_ m: Int) -> CGFloat {
                let t = CGFloat(m) / 1440
                return pad + (direction == .rightToLeft ? 1-t : t) * max(0, size.width-2*pad)
            }
            func line(_ a: CGPoint, _ b: CGPoint, _ ink: Color, _ width: CGFloat) {
                var p = Path(); p.move(to: a); p.addLine(to: b)
                context.stroke(p, with: .color(ink), lineWidth: width)
            }
            line(.init(x:x(0), y:y), .init(x:x(1440), y:y), .primary.opacity(0.45), 1)
            for h in stride(from: 0, through: 24, by: 6) {
                line(.init(x:x(h*60), y:y-3), .init(x:x(h*60), y:y+3), .primary.opacity(0.65), 1)
            }
            func band(_ a:Int,_ b:Int) {
                if a < b { line(.init(x:x(a), y:y), .init(x:x(b), y:y), .accentColor, 4) }
            }
            if start < end { band(start, end) } else if start > end { band(start,1440); band(0,end) }
            line(.init(x:x(minute), y:y-8), .init(x:x(minute), y:y+8), .primary, 2)
        }.frame(height: 24).accessibilityHidden(true).allowsHitTesting(false)
    }
}
