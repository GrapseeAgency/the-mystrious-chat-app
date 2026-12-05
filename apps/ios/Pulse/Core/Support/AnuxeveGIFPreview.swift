import SwiftUI
import ImageIO

/// GIFs never autoplay. Reduce Motion requests a still; playback is scoped
/// to this view and capped even when the file advertises infinite looping.
struct AnuxeveGIFPreview: View {
    let key: String
    var remote: Bool = false
    let loadBytes: @Sendable () async -> Data?
    @Environment(\.scenePhase) private var phase
    @Environment(\.accessibilityReduceMotion) private var systemReducedMotion
    @Environment(\.pulseAnimationIntensity) private var intensity
    @AppStorage(PulsePrefs.reducedMotionKey) private var appReducedMotion = false
    @State private var poster: CGImage?
    @State private var frame: CGImage?
    @State private var request = 0
    @State private var wantsPlay = false
    @State private var busy = false
    @State private var failed = false
    @State private var otherPlaying = false
    private var reduced:Bool{systemReducedMotion || appReducedMotion || intensity == .still}

    var body: some View {
        VStack(alignment: .leading,spacing: 4) {
            if let image = frame ?? poster {
                Image(decorative:image,scale:1).resizable().scaledToFit()
                    .frame(maxWidth:240,maxHeight:160).accessibilityLabel("GIF preview")
            }
            if frame != nil {
                Button("Stop GIF"){request = 0;wantsPlay=false;frame=nil}
            } else if busy {
                ProgressView().controlSize(.small).accessibilityLabel("Loading GIF")
            } else if otherPlaying && !reduced {
                Button("Another GIF is playing. Retry") { wantsPlay=true;request+=1 }.font(.caption.weight(.semibold))
            } else if failed || !reduced || (remote && poster == nil) {
                Button(failed ? "Retry GIF" : (reduced ? "Show GIF still" : "Play GIF")) {
                    wantsPlay = !reduced; request += 1
                }.font(.caption.weight(.semibold))
            }
        }
        .task(id:"\(key)|\(phase)|\(request)|\(reduced)") {
            guard phase == .active else { if remote{poster=nil}; frame=nil; return }
            guard !remote || request > 0 else { return }
            let animate = wantsPlay && !reduced
            let lease=UUID()
            busy=true;failed=false;otherPlaying=false
            if animate && !GIFPlaybackAdmission.shared.acquire(lease){busy=false;otherPlaying=true;return}
            defer {if animate{GIFPlaybackAdmission.shared.release(lease)}}
            let loader=loadBytes
            let work=Task.detached(priority:.userInitiated){()->Prepared? in
                guard let data=await loader(), !Task.isCancelled, let source=AnuxeveGIF.imageSource(data) else{return nil}
                let count=CGImageSourceGetCount(source)
                let maxPixel=animate ? min(420,Int(sqrt(8_000_000.0/Double(max(1,count))))) : 420
                let options=[
                    kCGImageSourceCreateThumbnailFromImageAlways: true,
                    kCGImageSourceThumbnailMaxPixelSize: maxPixel,
                    kCGImageSourceShouldCache: false
                ] as CFDictionary
                guard let still=CGImageSourceCreateThumbnailAtIndex(source,0,options) else{return nil}
                guard animate else{return Prepared(still:still,frames:[])}
                var frames:[Frame]=[]
                var duration=0.0
                for index in 0..<CGImageSourceGetCount(source){
                    guard !Task.isCancelled else{return nil}
                    let properties=CGImageSourceCopyPropertiesAtIndex(source,index,nil) as? [CFString:Any]
                    let gif=properties?[kCGImagePropertyGIFDictionary] as? [CFString:Any]
                    let raw=(gif?[kCGImagePropertyGIFUnclampedDelayTime] as? NSNumber)?.doubleValue
                        ?? (gif?[kCGImagePropertyGIFDelayTime] as? NSNumber)?.doubleValue ?? 0.1
                    let time=min(12-duration,max(0.02,raw.isFinite ? raw : 0.1))
                    if time<=0 {break}
                    guard let image=CGImageSourceCreateThumbnailAtIndex(source,index,options) else { return nil }
                    frames.append(Frame(image:image,delay:time));duration+=time
                }
                return Prepared(still:still,frames:frames)
            }
            let value=await withTaskCancellationHandler(operation:{await work.value},onCancel:{work.cancel()})
            guard !Task.isCancelled else{return}
            busy=false
            guard let value else { failed=true; return }
            poster=value.still
            if animate,value.frames.count>1 {
                for item in value.frames {
                    guard !Task.isCancelled else{return}
                    frame=item.image
                    do{try await Task.sleep(nanoseconds:UInt64(item.delay*1_000_000_000))}catch{return}
                }
                frame=nil
            }
        }
        .onChange(of: phase){_,state in if state != .active {frame=nil;wantsPlay=false;request=0;busy=false;if remote{poster=nil}}}
        .onChange(of: reduced){_,value in if value{frame=nil;wantsPlay=false;busy=false}}
        .onChange(of:key){_,_ in frame=nil;poster=nil;wantsPlay=false;request=0;busy=false;failed=false}
        .onDisappear{frame=nil;poster=nil;wantsPlay=false;request=0;busy=false;failed=false}
    }

    private struct Frame: @unchecked Sendable {let image:CGImage;let delay:Double}
    private struct Prepared: @unchecked Sendable {let still:CGImage;let frames:[Frame]}
}


@MainActor
private final class GIFPlaybackAdmission {
    static let shared=GIFPlaybackAdmission()
    private var active:UUID?
    func acquire(_ token:UUID)->Bool {
        guard active==nil else{return false}
        active=token;return true
    }
    func release(_ token:UUID){if active==token{active=nil}}
}
