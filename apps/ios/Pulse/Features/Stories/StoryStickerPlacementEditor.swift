import ImageIO
import SwiftUI

/// Coordinates are normalized inside the usable area of the photo itself. The JPEG compositor
/// uses these same margins and radius; letterboxing and a device's layout direction are irrelevant.
struct StoryStickerPlacement: Equatable, Sendable {
    var x: Double = 1, y: Double = 1, size: Double = 0.09

    func project(in image: CGSize) -> (center: CGPoint, radius: CGFloat) {
        let radius = min(image.width, image.height) * CGFloat(min(0.18, max(0.04, size)))
        let margin = radius * 1.35
        return (CGPoint(x: margin + (image.width - 2 * margin) * CGFloat(min(1, max(0, x))),
                         y: margin + (image.height - 2 * margin) * CGFloat(min(1, max(0, y)))), radius)
    }

    func moving(to point: CGPoint, in image: CGSize) -> Self {
        guard image.width > 0, image.height > 0, point.x.isFinite, point.y.isFinite else { return self }
        let margin = project(in: image).radius * 1.35
        return .init(x: Double(min(1, max(0, (point.x - margin) / (image.width - 2 * margin)))),
                     y: Double(min(1, max(0, (point.y - margin) / (image.height - 2 * margin)))), size: size)
    }
}

struct StoryStickerPlacementEditor: View {
    let sticker: String
    let placement: StoryStickerPlacement
    let enabled: Bool
    let loadUnstampedPhoto: @Sendable () throws -> Data
    let move: (StoryStickerPlacement) -> Void
    @Environment(\.scenePhase) private var phase
    @State private var expanded = false
    @State private var image: CGImage?
    @State private var failed = false
    @State private var attempt = 0
    @State private var gestureOffset: CGSize?
    @GestureState private var dragging = false
    @State private var coordinateName = UUID()

    var body: some View {
        VStack(alignment: .leading, spacing: 6) {
            Button(expanded ? "Close positioning preview" : "Move sticker on photo") { expanded.toggle() }
                .buttonStyle(.bordered).disabled(!enabled || phase != .active)
            if expanded && enabled && phase == .active {
                VStack(alignment: .leading, spacing: 6) {
                    if let image {
                        Text("Tap the photo or drag the sticker. Use Apply to keep its position.").font(.caption)
                        placementCanvas(image)
                    } else if failed {
                        Button("Preview unavailable. Retry") { failed = false; attempt += 1 }
                    } else {
                        ProgressView("Preparing placement preview…")
                    }
                }
                .task(id: attempt) { await prepare() }
            }
        }
        .onChange(of: dragging) { _, active in if !active { gestureOffset = nil } }
        .onChange(of: expanded) { _, open in if !open { releasePreview() } }
        .onChange(of: enabled) { _, enabled in if !enabled { close() } }
        .onChange(of: phase) { _, phase in if phase != .active { close() } }
        .onDisappear { close() }
    }

    private func close() {
        expanded = false
        releasePreview()
    }

    private func releasePreview() {
        gestureOffset = nil
        image = nil
        failed = false
    }

    @MainActor
    private func prepare() async {
        guard expanded, enabled, phase == .active, image == nil, !failed else { return }
        let load = loadUnstampedPhoto
        failed = false
        let operation = Task.detached(priority: .userInitiated) { () throws -> CGImage in
            try Task.checkCancellation()
            let data = try load()
            try Task.checkCancellation()
            guard (1...3_375_000).contains(data.count),
                  let source = CGImageSourceCreateWithData(data as CFData, nil),
                  let properties = CGImageSourceCopyPropertiesAtIndex(source, 0, nil) as? [CFString: Any],
                  let width = properties[kCGImagePropertyPixelWidth] as? Int,
                  let height = properties[kCGImagePropertyPixelHeight] as? Int,
                  (1...1280).contains(width), (1...1280).contains(height),
                  let decoded = CGImageSourceCreateImageAtIndex(source, 0, [kCGImageSourceShouldCacheImmediately: true] as CFDictionary)
            else { throw CocoaError(.fileReadCorruptFile) }
            try Task.checkCancellation()
            return decoded
        }
        do {
            let result = try await withTaskCancellationHandler(operation: { try await operation.value },
                                                               onCancel: { operation.cancel() })
            guard !Task.isCancelled, expanded, enabled, phase == .active else { return }
            image = result
        } catch is CancellationError { return }
        catch {
            if !Task.isCancelled && expanded && enabled && phase == .active { failed = true }
        }
    }

    private func placementCanvas(_ image: CGImage) -> some View {
        let ratio = CGFloat(image.width) / CGFloat(image.height)
        return GeometryReader { viewport in
            // Touches are attached only to the fitted photo; the surrounding gutter scrolls normally.
            let width = min(viewport.size.width, viewport.size.height * ratio)
            let size = CGSize(width: width, height: width / ratio)
            let stamp = placement.project(in: size)
            ZStack {
                Image(decorative: image, scale: 1).resizable().frame(width: size.width, height: size.height)
                    .contentShape(Rectangle())
                    .gesture(SpatialTapGesture().onEnded { tap in
                        guard enabled, phase == .active else { return }
                        move(placement.moving(to: tap.location, in: size))
                    })
                let hit = max(48, stamp.radius * 2)
                Color.clear.frame(width: hit, height: hit)
                    .overlay {
                        VideoStoryStickerArtwork(sticker: sticker).frame(width: stamp.radius * 2, height: stamp.radius * 2)
                        Circle().stroke(Color.black.opacity(0.78), lineWidth: 2)
                            .frame(width: stamp.radius * 2 + 4, height: stamp.radius * 2 + 4)
                        Circle().stroke(Color.white, lineWidth: 1)
                            .frame(width: stamp.radius * 2 + 4, height: stamp.radius * 2 + 4)
                    }
                    .contentShape(Rectangle())
                    .gesture(DragGesture(minimumDistance: 3, coordinateSpace: .named(coordinateName))
                        .updating($dragging) { _, state, _ in state = true }
                        .onChanged { event in
                            guard enabled, phase == .active else { gestureOffset = nil; return }
                            let offset = gestureOffset ?? CGSize(width: stamp.center.x - event.startLocation.x,
                                                                 height: stamp.center.y - event.startLocation.y)
                            gestureOffset = offset
                            let point = CGPoint(x: event.location.x + offset.width, y: event.location.y + offset.height)
                            move(placement.moving(to: point, in: size))
                        }
                        .onEnded { _ in gestureOffset = nil })
                    .position(stamp.center)
            }
            .frame(width: size.width, height: size.height).clipped()
            .coordinateSpace(name: coordinateName)
            .position(x: viewport.size.width / 2, y: viewport.size.height / 2)
        }
        .frame(maxWidth: .infinity).frame(height: 224)
        .background(Color.black.opacity(0.14), in: RoundedRectangle(cornerRadius: 8))
        .accessibilityHidden(true) // Same operations are available on the labeled position/size sliders.
    }
}
