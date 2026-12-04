import SwiftUI

/// All graphemes remain available. Only the current small page animates,
/// so long messages do not create thousands of simultaneous native views.
@MainActor
struct AnuxeveExplosiveReveal: View {
    let content: String
    let mine: Bool
    @Environment(\.accessibilityReduceMotion) private var systemReduced
    @AppStorage(PulsePrefs.reducedMotionKey) private var appReduced = false
    private var reduced: Bool { systemReduced || appReduced }
    private struct Arrival: Equatable {
        let page: Int
        let reduced: Bool
    }
    @State private var opened = false
    @State private var reading: Bool
    @State private var pageIndex = 0
    @State private var gathered = Set<Int>()
    @State private var entered = true

    init(content: String, mine: Bool) {
        self.content = content
        self.mine = mine
        self._reading = State(initialValue: mine)
    }

    private var pages: [[Character]] {
        guard opened else { return [] }
        let letters = Array(content)
        return stride(from: 0, to: letters.count, by: 24).map {
            Array(letters[$0..<min($0 + 24, letters.count)])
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
                let page = allPages.indices.contains(pageIndex) ? allPages[pageIndex] : []
                let available = page.indices.filter { !page[$0].isWhitespace && !gathered.contains($0) }
                Text(available.isEmpty ? "Letters gathered" : "Drag down or tap each letter to gather it")
                    .font(.caption)
                if available.isEmpty {
                    Text(String(page)).textSelection(.enabled)
                } else {
                    LazyVGrid(columns: [GridItem(.adaptive(minimum: 44), spacing: 5)], spacing: 5) {
                        ForEach(available, id: \.self) { index in
                            ExplosiveLetter(letter: String(page[index])) { _ = gathered.insert(index) }
                                .offset(y: entered || reduced ? 0 : (index.isMultiple(of: 2) ? -15 : 15))
                                .rotationEffect(.degrees(entered || reduced ? 0 : Double(index % 5 - 2) * 9))
                                .opacity(entered || reduced ? 1 : 0.45)
                        }
                    }
                    .id(pageIndex)
                }
                if allPages.count > 1 {
                    HStack(spacing: 10) {
                        if pageIndex > 0 { action("Back") { changePage(by: -1) } }
                        Text("\(pageIndex + 1) / \(allPages.count)").font(.caption)
                        if pageIndex + 1 < allPages.count { action("Next") { changePage(by: 1) } }
                    }
                }
                action("Read full message") { reading = true }
            }
        }
        .task(id: Arrival(page: opened && !reading ? pageIndex : -1, reduced: reduced)) {
            guard opened, !reading, !reduced else { entered = true; return }
            entered = false
            do { try await Task.sleep(nanoseconds: 30_000_000) } catch { return }
            guard !Task.isCancelled, !reduced else { return }
            withAnimation(.easeOut(duration: 0.24)) { entered = true }
        }
    }

    private func open() {
        pageIndex = 0
        gathered.removeAll()
        reading = false
        opened = true
    }

    private func changePage(by delta: Int) {
        pageIndex += delta
        gathered.removeAll()
    }

    private func action(_ title: String, activate: @escaping () -> Void) -> some View {
        Button(action: activate) {
            Text(title).font(.caption.weight(.semibold)).frame(minHeight: 44)
                .contentShape(Rectangle())
        }.buttonStyle(.plain)
    }
}

private struct ExplosiveLetter: View {
    let letter: String
    let gather: () -> Void
    @GestureState private var drag: CGFloat = 0

    var body: some View {
        Button(action: gather) {
            Text(letter)
                .font(.subheadline.weight(.semibold))
                .frame(minWidth: 44, minHeight: 44)
                .background(RoundedRectangle(cornerRadius: 7).strokeBorder(.primary.opacity(0.28)))
                .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
        .accessibilityLabel(Text("Gather " + letter))
        .offset(y: drag)
        .simultaneousGesture(DragGesture(minimumDistance: 8)
            .updating($drag) { value, state, _ in state = min(32, max(0, value.translation.height)) }
            .onEnded { if $0.translation.height >= 22 { gather() } })
    }
}
