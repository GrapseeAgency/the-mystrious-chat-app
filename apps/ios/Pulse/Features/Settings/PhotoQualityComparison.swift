import Combine
import ImageIO
import SwiftUI
import UIKit
import UniformTypeIdentifiers

private struct PlateEncoding: Sendable {
    let bytes: Int
    let width: Int
    let height: Int
    let detailPNG: Data
}
private struct PlatePair: Sendable { let saved: PlateEncoding; let alternative: PlateEncoding }
private struct PlateRequest: Equatable { let id = UUID(); let saved: String; let alternative: String }

private enum LocalPhotoPlate {
    /// Use the same Data/ImageIO route used by a gallery photo. The display crop is taken *after* encoding.
    static func encode(_ input: Data, as quality: ChatPhotoQuality) throws -> PlateEncoding {
        try Task.checkCancellation()
        guard let jpeg = PulseMediaSupport.downscaledJPEGData(from: input, chat: quality),
              let source = CGImageSourceCreateWithData(jpeg as CFData, nil),
              (CGImageSourceGetType(source) as String?) == UTType.jpeg.identifier,
              let full = CGImageSourceCreateImageAtIndex(source, 0, nil),
              full.width >= 8, full.height >= 8, max(full.width, full.height) <= Int(quality.maxEdge) else {
            throw CocoaError(.fileReadCorruptFile)
        }
        try Task.checkCancellation()
        let w = full.width, h = full.height
        let box = CGRect(x: CGFloat(w * 3 / 8), y: CGFloat(h / 4), width: CGFloat(w / 4), height: CGFloat(h / 2))
        let buffer = NSMutableData()
        guard let crop = full.cropping(to: box),
              let destination = CGImageDestinationCreateWithData(buffer as CFMutableData, UTType.png.identifier as CFString, 1, nil) else {
            throw CocoaError(.fileReadCorruptFile)
        }
        CGImageDestinationAddImage(destination, crop, nil)
        guard CGImageDestinationFinalize(destination) else { throw CocoaError(.fileWriteUnknown) }
        return PlateEncoding(bytes: jpeg.count, width: w, height: h, detailPNG: buffer as Data)
    }
}

private extension ChatPhotoQuality {
    var plateTitle: String {
        switch self { case .saver: "Data saver"; case .balanced: "Balanced"; case .detail: "More detail" }
    }
}

struct SettingsPhotoQualityComparison: View {
    let saved: ChatPhotoQuality
    @Environment(\.scenePhase) private var phase
    @State private var expanded = false
    @State private var comparison: String
    @State private var showAlternative = false
    @State private var request: PlateRequest?
    @State private var result: PlatePair?
    @State private var failed = false
    @AccessibilityFocusState private var summaryFocused: Bool

    init(saved: ChatPhotoQuality) {
        self.saved = saved
        _comparison = State(initialValue: (saved == .saver ? ChatPhotoQuality.balanced : .saver).rawValue)
    }
    private var alternatives: [ChatPhotoQuality] { [ChatPhotoQuality.saver, .balanced, .detail].filter { $0 != saved } }
    private func invalidate() { request = nil; result = nil; failed = false; showAlternative = false; summaryFocused = false }
    private func close() { expanded = false; invalidate() }
    private func owns(_ trial: PlateRequest) -> Bool {
        trial == request && trial.saved == saved.rawValue && trial.alternative == comparison && expanded &&
            phase == .active && UIApplication.shared.applicationState == .active
    }

    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            Button(expanded ? "Close sample comparison" : "Compare on a sample") {
                if expanded { close() } else { invalidate(); expanded = true }
            }.buttonStyle(.bordered).disabled(phase != .active)
            if expanded, let other = ChatPhotoQuality(rawValue: comparison), other != saved {
                Text("Your saved setting is \(saved.plateTitle). Compare the same built-in image on this device. Nothing is sent or changed. Other photos will have different sizes.")
                    .font(.footnote).foregroundStyle(.secondary)
                Picker("Compare with", selection: Binding(get: { comparison }, set: { next in
                    guard alternatives.contains(where: { $0.rawValue == next }), comparison != next else { return }
                    invalidate(); comparison = next
                })) {
                    ForEach(alternatives, id: \.rawValue) { quality in Text(quality.plateTitle).tag(quality.rawValue) }
                }.pickerStyle(.menu)
                if let result {
                    VStack(alignment: .leading, spacing: 4) {
                        metric("Saved: \(saved.plateTitle)", result.saved)
                        metric("Comparison: \(other.plateTitle)", result.alternative)
                    }.accessibilityElement(children: .combine).accessibilityFocused($summaryFocused)
                    let visible = showAlternative ? result.alternative : result.saved
                    Text("Center detail: \(showAlternative ? other.plateTitle : saved.plateTitle)").font(.footnote.weight(.semibold))
                    if let image = UIImage(data: visible.detailPNG) {
                        Image(uiImage: image).resizable().scaledToFit().frame(maxHeight: 160)
                            .accessibilityLabel("Close-up of fine lines on a gold disc above curved blue lines.")
                    }
                    Button("Show \(showAlternative ? saved.plateTitle : other.plateTitle) detail") { showAlternative.toggle() }
                        .buttonStyle(.bordered)
                } else {
                    let busy = request != nil && !failed
                    Button(busy ? "Preparing samples…" : failed ? "Retry comparison" : "Compare samples") {
                        guard !busy, phase == .active, UIApplication.shared.applicationState == .active else { return }
                        invalidate(); request = PlateRequest(saved: saved.rawValue, alternative: comparison)
                    }.buttonStyle(.borderedProminent).disabled(busy || phase != .active)
                    if failed { Text("The image could not be prepared. Your setting is unchanged.").font(.footnote) }
                }
            }
        }
        .task(id: request) { [expected = request] in
            guard let expected, owns(expected), let other = ChatPhotoQuality(rawValue: expected.alternative) else { return }
            guard let input = NSDataAsset(name: "SettingsPhotoCalibration")?.data else { failed = true; return }
            let baseline = saved
            let worker = Task.detached(priority: .userInitiated) {
                let first = try LocalPhotoPlate.encode(input, as: baseline)
                try Task.checkCancellation()
                let second = try LocalPhotoPlate.encode(input, as: other)
                try Task.checkCancellation()
                return PlatePair(saved: first, alternative: second)
            }
            do {
                let pair = try await withTaskCancellationHandler(operation: { try await worker.value }, onCancel: { worker.cancel() })
                guard !Task.isCancelled, owns(expected) else { return }
                result = pair
                summaryFocused = true
            } catch {
                guard !Task.isCancelled, owns(expected) else { return }
                failed = true
            }
        }
        .onChange(of: phase) { _, now in if now != .active { close() } }
        .onReceive(NotificationCenter.default.publisher(for: UIApplication.willResignActiveNotification)) { _ in close() }
        .onDisappear { close() }
    }

    private func metric(_ title: String, _ sample: PlateEncoding) -> some View {
        Text("\(title): \(sample.width) × \(sample.height) px, \(sample.bytes.formatted()) bytes").font(.footnote)
    }
}
