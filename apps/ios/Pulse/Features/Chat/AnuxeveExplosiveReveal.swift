import SwiftUI

/// In-thread interaction only. The data is always the recipient's real text;
/// authored Three.js path samples move the existing glyphs without a web scene.
@MainActor
struct AnuxeveExplosiveReveal: View {
    let content: String
    let mine: Bool
    @Environment(\.accessibilityReduceMotion) private var systemReduced
    @Environment(\.pulseAnimationIntensity) private var intensity
    @Environment(\.scenePhase) private var phase
    @AppStorage(PulsePrefs.reducedMotionKey) private var appReduced = false
    private var reduced: Bool { systemReduced || appReduced || intensity == .still }
    private var active: Bool { phase == .active }
    private var flightDuration: Double { ExplosiveFlight.duration * (intensity == .gentle ? 0.82 : 1) }
    @State private var opened = false
    @State private var reading: Bool
    @State private var pageIndex = 0
    @State private var pass = 0
    @State private var gatheredByPage: [Int: Set<Int>] = [:]
    @State private var orderByPage: [[Int]] = []
    @State private var flightStart: TimeInterval?

    init(content: String, mine: Bool) {
        self.content = content
        self.mine = mine
        self._reading = State(initialValue: mine)
    }

    private var pages: [[Character]] {
        let letters = Array(content)
        return stride(from: 0, to: letters.count, by: 12).map {
            Array(letters[$0..<min($0 + 12, letters.count)])
        }
    }

    var body: some View {
        VStack(alignment: .leading, spacing: 6) {
            if reading {
                Text(content).textSelection(.enabled)
                action("Scatter letters") { open() }
            } else if !opened {
                action("Open explosive message") { open() }
                action("Read without animation") { reading = true }
            } else {
                let allPages = pages
                let renderedPage = pageIndex
                let renderedPass = pass
                let page = allPages.indices.contains(pageIndex) ? allPages[pageIndex] : []
                let gathered = gatheredByPage[pageIndex] ?? []
                let order = orderByPage.indices.contains(pageIndex) ? orderByPage[pageIndex] : []
                let available = order.filter { !gathered.contains($0) }
                Text(available.isEmpty ? "Letters gathered" : flightStart == nil || reduced
                    ? "Drag letters to the tray or tap to gather them" : "Letters in flight")
                    .font(.caption)
                if available.isEmpty {
                    Text(String(page)).textSelection(.enabled)
                } else {
                    TimelineView(.animation(minimumInterval: intensity == .gentle ? 1.0 / 30 : 1.0 / 60,
                                            paused: flightStart == nil || reduced || !active)) { _ in
                        let fraction = reduced || !active ? 1 : flightStart.map {
                            min(1, max(0, (ProcessInfo.processInfo.systemUptime - $0) / flightDuration))
                        } ?? 1
                        ExplosiveLetterField(page: page, order: order, gathered: gathered, fraction: fraction,
                                             active: active, gentle: intensity == .gentle) { index in
                            guard active, pageIndex == renderedPage, pass == renderedPass, !reading else { return }
                            gatheredByPage[renderedPage, default: []].insert(index)
                        }
                        .id("\(renderedPass):\(renderedPage)")
                    }
                    Text(page.enumerated().map { index, letter in
                        gathered.contains(index) || letter.isWhitespace ? String(letter) : "·"
                    }.joined())
                }
                if allPages.count > 1 {
                    ViewThatFits(in: .horizontal) {
                        HStack(spacing: 10) { pager(allPages.count) }
                        VStack(alignment: .leading, spacing: 3) { pager(allPages.count) }
                    }
                }
                action("Read full message") { flightStart = nil; reading = true }
            }
        }
        .task(id: flightStart) {
            guard let start = flightStart else { return }
            do { try await Task.sleep(nanoseconds: UInt64(flightDuration * 1_000_000_000)) } catch { return }
            if start == flightStart { flightStart = nil }
        }
        .onChange(of: reduced) { _, reduced in if reduced { flightStart = nil } }
        .onChange(of: intensity) { _, _ in flightStart = nil }
        .onChange(of: phase) { _, phase in if phase != .active { flightStart = nil } }
        .onDisappear { flightStart = nil }
    }

    private func open() {
        guard active else { return }
        pass &+= 1
        pageIndex = 0
        gatheredByPage.removeAll()
        orderByPage = pages.map { page in
            var slots = page.indices.filter { !page[$0].isWhitespace }
            if slots.count > 1 {
                for i in stride(from: slots.count - 1, through: 1, by: -1) {
                    slots.swapAt(i, Int.random(in: 0..<i))
                }
            }
            return slots
        }
        reading = false
        opened = true
        flightStart = reduced ? nil : ProcessInfo.processInfo.systemUptime
    }

    private func changePage(by delta: Int) {
        guard active else { return }
        pageIndex = min(max(0, pageIndex + delta), max(0, pages.count - 1))
        flightStart = reduced || !(gatheredByPage[pageIndex] ?? []).isEmpty ? nil : ProcessInfo.processInfo.systemUptime
    }

    @ViewBuilder private func pager(_ count: Int) -> some View {
        if pageIndex > 0 { action("Back") { changePage(by: -1) } }
        Text("\(pageIndex + 1) / \(count)").font(.caption).fixedSize()
            .accessibilityLabel("Page \(pageIndex + 1) of \(count)")
        if pageIndex + 1 < count { action("Next") { changePage(by: 1) } }
    }

    private func action(_ title: String, activate: @escaping () -> Void) -> some View {
        Button(action: activate) {
            Text(title).font(.caption.weight(.semibold)).frame(minHeight: 44)
                .contentShape(Rectangle())
        }.buttonStyle(.plain).disabled(!active)
    }
}

private struct ExplosiveLetterField: View {
    let page: [Character]
    let order: [Int]
    let gathered: Set<Int>
    let fraction: Double
    let active: Bool
    let gentle: Bool
    let gather: (Int) -> Void
    @Environment(\.dynamicTypeSize) private var textSize
    @ScaledMetric(relativeTo: .subheadline) private var rowHeight: CGFloat = 46
    @ScaledMetric(relativeTo: .caption2) private var trayHeight: CGFloat = 48
    private var columns: Int { textSize.isAccessibilitySize ? 2 : 3 }

    var body: some View {
        let rows = (order.count + columns - 1) / columns
        let trayTop = CGFloat(rows) * rowHeight + 8
        let ordered = order.sorted()
        GeometryReader { space in
            let tileWidth = space.size.width / CGFloat(columns)
            let tray = CGRect(x: 0, y: trayTop, width: space.size.width, height: trayHeight)
            ZStack(alignment: .topLeading) {
                RoundedRectangle(cornerRadius: 10)
                    .fill(.primary.opacity(0.055))
                    .overlay(RoundedRectangle(cornerRadius: 10).strokeBorder(.primary.opacity(0.28)))
                    .overlay(Text("Gather letters here").font(.caption2))
                    .frame(width: tray.width, height: tray.height)
                    .position(x: tray.midX, y: tray.midY)
                    .allowsHitTesting(false)
                ForEach(Array(order.enumerated()), id: \.element) { destination, index in
                    if page.indices.contains(index), !gathered.contains(index), let source = ordered.firstIndex(of: index) {
                        let x = CGFloat(destination % columns) * tileWidth
                        let y = CGFloat(destination / columns) * rowHeight
                        let pose = Self.pose(index: index, fraction: fraction)
                        let dx = (CGFloat(source % columns) * tileWidth - x) * (1 - pose.x)
                        let dy = (CGFloat(source / columns) * rowHeight - y) * (1 - pose.x)
                            + pose.y * min(tileWidth, rowHeight) * (gentle ? 0.4 : 1)
                        ExplosiveLetter(letter: String(page[index]), tileWidth: tileWidth, tileHeight: rowHeight,
                            ready: active && fraction >= 1, tray: tray, gather: { gather(index) })
                            .rotationEffect(.degrees(Double(pose.z) * 35 * (gentle ? 0.4 : 1)))
                            .position(
                                x: tileWidth / 2 + min(max(x + dx, 0), max(0, space.size.width - tileWidth)),
                                y: rowHeight / 2 + min(max(y + dy, 0), max(0, tray.maxY - rowHeight))
                            )
                    }
                }
            }
            .frame(width: space.size.width, height: tray.maxY, alignment: .topLeading)
            .coordinateSpace(name: "anuxeve-letter-tray")
        }
        .frame(height: trayTop + trayHeight)
    }

    private static func pose(index: Int, fraction: Double) -> (x: CGFloat, y: CGFloat, z: CGFloat) {
        let track = ExplosiveFlight.tracks[index % ExplosiveFlight.tracks.count]
        let frame = min(1, max(0, fraction)) * Double(ExplosiveFlight.sampleCount - 1)
        let left = Int(frame)
        let right = min(left + 1, ExplosiveFlight.sampleCount - 1)
        let mix = CGFloat(frame - Double(left))
        func channel(_ offset: Int) -> CGFloat {
            track[3 * left + offset] * (1 - mix) + track[3 * right + offset] * mix
        }
        return (channel(0), channel(1), channel(2))
    }
}

private struct ExplosiveLetter: View {
    let letter: String
    let tileWidth: CGFloat
    let tileHeight: CGFloat
    let ready: Bool
    let tray: CGRect
    let gather: () -> Void
    @GestureState private var drag: CGSize = .zero

    var body: some View {
        Button(action: gather) {
            Text(letter)
                .font(.subheadline.weight(.semibold))
                .lineLimit(1)
                .minimumScaleFactor(0.65)
                .frame(minWidth: min(34, tileWidth), minHeight: 32)
                .background(RoundedRectangle(cornerRadius: 8).fill(.primary.opacity(0.085)))
                .overlay(RoundedRectangle(cornerRadius: 8).strokeBorder(.primary.opacity(0.18)))
                .frame(width: tileWidth, height: tileHeight)
                .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
        .accessibilityLabel(Text("Gather " + letter))
        .disabled(!ready)
        .offset(drag)
        .simultaneousGesture(DragGesture(minimumDistance: 8, coordinateSpace: .named("anuxeve-letter-tray"))
            .updating($drag) { value, state, _ in
                if ready { state = value.translation }
            }
            .onEnded { if ready && tray.contains($0.location) { gather() } })
    }
}
