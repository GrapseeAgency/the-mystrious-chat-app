import AVFoundation
import CoreImage

/// Same named presets as still stories, applied to the decoded video frames.
enum VideoStoryColorRendering {
    static func composition(for asset: AVAsset, filter: String) async throws -> AVVideoComposition {
        try await withCheckedThrowingContinuation { (continuation: CheckedContinuation<AVVideoComposition, Error>) in
            AVVideoComposition.videoComposition(with: asset, applyingCIFiltersWithHandler: { request in
                let input = request.sourceImage
                let red: CIVector, green: CIVector, blue: CIVector, bias: CIVector
                switch filter {
                case "warm":
                    red = CIVector(x: 1.06, y: 0, z: 0, w: 0)
                    green = CIVector(x: 0, y: 1.01, z: 0, w: 0)
                    blue = CIVector(x: 0, y: 0, z: 0.91, w: 0)
                    bias = CIVector(x: 5.0/255, y: 1.0/255, z: 0, w: 0)
                case "cool":
                    red = CIVector(x: 0.92, y: 0, z: 0, w: 0)
                    green = CIVector(x: 0, y: 1.01, z: 0, w: 0)
                    blue = CIVector(x: 0, y: 0, z: 1.08, w: 0)
                    bias = CIVector(x: 0, y: 1.0/255, z: 5.0/255, w: 0)
                case "mono":
                    let gray = CIVector(x: 0.213, y: 0.715, z: 0.072, w: 0)
                    red = gray; green = gray; blue = gray
                    bias = CIVector(x: 0, y: 0, z: 0, w: 0)
                default:
                    request.finish(with: input, context: nil)
                    return
                }
                let processed = input.applyingFilter("CIColorMatrix", parameters: [
                    "inputRVector": red, "inputGVector": green, "inputBVector": blue, "inputBiasVector": bias,
                ])
                request.finish(with: processed.cropped(to: input.extent), context: nil)
            }, completionHandler: { composition, error in
                if let composition {
                    continuation.resume(returning: composition)
                } else {
                    continuation.resume(throwing: error ?? CocoaError(.fileReadCorruptFile))
                }
            })
        }
    }
}
