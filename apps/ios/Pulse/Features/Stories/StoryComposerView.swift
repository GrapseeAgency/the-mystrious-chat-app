import PhotosUI
import AVFoundation
import CoreTransferable
import UniformTypeIdentifiers
import CoreImage
import CoreImage.CIFilterBuiltins
import ImageIO
import UIKit
import SwiftUI

/// Full-screen story composer (Wave 4): Text/Photo pill toggle, hard 280-char
/// caption with live counter, 8 gradient swatches (text mode), explicit Post
/// button (Enter inserts a newline - never send-on-Enter), photo pick →
/// compress (≤1280px JPEG q0.82) → upload → preview + optional caption,
/// spinner states and user-visible errors. Success closes via [onPublished].
struct StoryComposerView: View {
    @ObservedObject var session: PulseSession
    @ObservedObject var stories: StoriesSessionModel
    let onPublished: () -> Void
    let onClose: () -> Void

    @State private var cs = StoryComposerState()
    @State private var music = "none"
    @State private var videoSticker = "none"
    @State private var videoFilter = "original"
    @State private var localPreview: UIImage?
    @State private var originalPhoto: Data?
    @State private var photoFilter: StoryPhotoFilter = .original
    @State private var photoSticker: StoryPhotoSticker = .none
    @State private var placement=StoryStickerPlacement()
    @State private var placementDraft=StoryStickerPlacement()
    @State private var photoItem: PhotosPickerItem?
    @State private var pickerPresent = false
    @State private var pickerOwner: UUID?
    @State private var canPickVideo = false
    @StateObject private var operations = PulseRoomOperations()
    @Environment(\.accessibilityReduceMotion) private var reduceMotion
    @Environment(\.pulseBotanicalTheme) private var botanicalTheme

    var body: some View {
        ZStack {
            // PULSE EMBER (EMB-I): the sunset ground behind the composer.
            PulseSeasonalBackdrop().ignoresSafeArea()

            VStack(spacing: 12) {
                header
                ScrollView {
                    VStack(spacing: 12) {
                        modePills.disabled(cs.posting)
                        stage.frame(minHeight: 210, idealHeight: 260, maxHeight: 320).disabled(cs.posting)
                        captionRow.disabled(cs.posting)
                        HStack {
                            Picker("Soundtrack", selection: $music) {
                                ForEach(["none", "dawn", "tide", "starlight"], id: \.self) { Text($0.capitalized).tag($0) }
                            }.tint(editorAccent)
                            Spacer()
                            if !cs.posting { StoryMusicPreview(track: music).id(music) }
                        }.disabled(cs.posting)
                        if cs.mode == .video {
                            Picker("Video filter", selection: $videoFilter) {
                                ForEach(["original", "warm", "cool", "mono"], id: \.self) { Text($0.capitalized).tag($0) }
                            }.pickerStyle(.segmented).disabled(cs.posting)
                            HStack {
                                Picker("Video sticker", selection: $videoSticker) {
                                    ForEach(["none", "star", "heart", "moon"], id: \.self) {
                                        Text($0.capitalized).tag($0)
                                    }
                                }.pickerStyle(.segmented)
                                VideoStoryStickerArtwork(sticker: videoSticker).frame(width: 42, height: 42)
                            }.disabled(cs.posting)
                        }
                        if cs.mode == .text { swatches.disabled(cs.posting) }
                        else if cs.mode == .photo, originalPhoto != nil {
                            filterPicker.disabled(cs.posting || cs.uploading)
                            Picker("Sticker",selection:Binding(get:{photoSticker},set:{applyFilter(photoFilter,sticker:$0)})){
                                ForEach(StoryPhotoSticker.allCases,id:\.self){Text($0.rawValue.capitalized).tag($0)}
                            }.pickerStyle(.segmented).disabled(cs.posting || cs.uploading).accessibilityLabel("Photo sticker")
                            if photoSticker != .none{
                                VStack(alignment:.leading,spacing:4){
                                    Text("Sticker placement").font(.caption.bold())
                                    HStack{Text("Horizontal").font(.caption);Slider(value:$placementDraft.x,in:0...1).accessibilityLabel("Horizontal")}
                                    HStack{Text("Vertical").font(.caption);Slider(value:$placementDraft.y,in:0...1).accessibilityLabel("Vertical")}
                                    HStack{Text("Size").font(.caption);Slider(value:$placementDraft.size,in:0.04...0.18).accessibilityLabel("Size")}
                                    HStack{Button("Reset"){placementDraft=StoryStickerPlacement()}.buttonStyle(.bordered);Button("Apply"){applyFilter(photoFilter,sticker:photoSticker,requested:placementDraft)}.buttonStyle(.borderedProminent).disabled(placementDraft==placement)}
                                    if placementDraft != placement{Text("Apply to update the published photo.").font(.caption)}
                                }.disabled(cs.posting||cs.uploading)
                            }
                        }
                        if let error = cs.error { errorBanner(error) }
                    }
                    .padding(.bottom, 12)
                }
                .scrollDismissesKeyboard(.interactively)
                .tint(editorAccent)
            }
            .padding(14)
        }
        .onChange(of: photoItem) { _, item in
            guard let item else { return }
            let owner = pickerOwner
            pickerOwner = nil; photoItem = nil
            guard owner == session.sessionGeneration else { return }
            if cs.mode == .photo { pickAndUpload(item) }
            if cs.mode == .video { pickAndUploadVideo(item) }
        }
        .photosPicker(isPresented: $pickerPresent, selection: $photoItem, matching: cs.mode == .video ? .videos : .images)
        .task(id: session.sessionGeneration) {
            let generation = session.sessionGeneration
            let available = await session.api.canPublishStoryVideo()
            guard !Task.isCancelled, session.sessionGeneration == generation else { return }
            canPickVideo = available
        }
        .onDisappear { operations.stop() }
        .onChange(of: session.sessionGeneration) { _, _ in
            operations.stop()
            pickerOwner = nil; pickerPresent = false
            cs = StoryComposerState(); localPreview = nil; photoItem = nil; originalPhoto = nil; photoFilter = .original; photoSticker = .none; placement=StoryStickerPlacement();placementDraft=placement
            onClose()
        }
    }

    // Apply the app theme to editor controls only, never to the status
    // background authored by the account or its media preview.
    private var seasonalEditor: Bool {
        botanicalTheme.seasonalAppearance != nil
    }

    private var editorAccent: Color {
        seasonalEditor ? PulseTheme.emberGlowTop : StoryPalette.pair(for: "emerald").1
    }

    private var editorAccentInk: Color {
        seasonalEditor ? PulseTheme.emberChrome : .white
    }

    private var editorPill: Color {
        seasonalEditor ? PulseTheme.emberChrome.opacity(0.86) : Color.white.opacity(0.10)
    }

    // header

    private var header: some View {
        HStack(spacing: 10) {
            Button {
                pickerOwner = nil
                operations.stop()
                onClose()
            } label: {
                Image(systemName: "xmark")
                    .font(.system(size: 14, weight: .semibold))
                    .foregroundStyle(.white)
                    .frame(width: 44, height: 44)
                    .background(Circle().fill(editorPill))
            }
            .accessibilityLabel("Close composer")

            Text("New status")
                .font(.system(size: 17, weight: .semibold))
                .foregroundStyle(.white)
            Spacer()

            Button {
                post()
            } label: {
                HStack(spacing: 8) {
                    if cs.posting {
                        ProgressView().tint(cs.canPost ? editorAccentInk : .white).controlSize(.small)
                    }
                    Text("Post")
                        .font(.system(size: 14, weight: .bold))
                }
                .padding(.horizontal, 16)
                .frame(minHeight: 44)
                .background(Capsule().fill(cs.canPost ? editorAccent : editorPill))
                .foregroundStyle(cs.canPost ? editorAccentInk : .white)
            }
            .disabled(!cs.canPost)
            .accessibilityLabel("Post status")
        }
    }

    // mode pills

    private var modePills: some View {
        HStack(spacing: 0) {
            modePill("Text", systemImage: "textformat", active: cs.mode == .text) {
                cancelImageImport()
                cs = cs.withMode(.text)
            }
            modePill("Photo", systemImage: "photo", active: cs.mode == .photo) {
                cancelImageImport()
                cs = cs.withMode(.photo)
                // Replacing a photo must not require deleting the confirmed one first.
                // Capture the picker launch owner, not whichever account receives its callback.
                pickerOwner = session.sessionGeneration
                pickerPresent = true
            }
            if canPickVideo {
                modePill("Video", systemImage: "film", active: cs.mode == .video) {
                    cancelImageImport()
                    cs = cs.withMode(.video)
                    pickerOwner = session.sessionGeneration
                    pickerPresent = true
                }
            }
        }
        .background(Capsule().fill(editorPill))
    }

    private func modePill(_ label: String, systemImage: String, active: Bool, action: @escaping () -> Void) -> some View {
        Button {
            PulseHaptics.tap()
            action()
        } label: {
            Label(label, systemImage: systemImage)
                .font(.system(size: 13, weight: .semibold))
                .foregroundStyle(active ? editorAccentInk : .white)
                .padding(.horizontal, 14)
                .frame(minHeight: 44)
                .background(Capsule().fill(active ? editorAccent : Color.clear))
        }
        .buttonStyle(PulseButtonStyle())
        .accessibilityAddTraits(active ? .isSelected : [])
    }

    // stage

    @ViewBuilder
    private var stage: some View {
        switch cs.mode {
        case .text:
            ZStack {
                StoryPalette.gradient(for: cs.background)
                    .clipShape(RoundedRectangle(cornerRadius: 22))
                TextField(
                    "Type your status…",
                    text: Binding(get: { cs.caption }, set: { cs = cs.withCaption($0) }),
                    axis: .vertical,
                )
                .font(.system(size: 22, weight: .bold))
                .foregroundStyle(.white)
                .multilineTextAlignment(.center)
                .tint(.white)
                .padding(.horizontal, 20)
            }
        case .photo:
            ZStack {
                RoundedRectangle(cornerRadius: 22).fill(Color.white.opacity(0.08))
                if cs.uploading {
                    VStack(spacing: 10) {
                        ProgressView().tint(.white.opacity(0.7))
                        Text("Uploading…")
                            .font(.system(size: 13, weight: .medium))
                            .foregroundStyle(.white.opacity(0.75))
                    }
                } else if let localPreview {
                    Image(uiImage: localPreview)
                        .resizable()
                        .scaledToFit()
                        .clipShape(RoundedRectangle(cornerRadius: 22))
                } else if let path = cs.imagePath, let url = PulseEndpoints.mediaURL(path) {
                    // R45 re-audit: this preview stays HEADERLESS on purpose.
                    // The draft's image is uploaded but not yet posted - the
                    // server has no story row to grant against (upload files
                    // carry no owner record), so an authenticated fetch would
                    // 403 the preview after a composer-state restore. The
                    // moment the story is posted, its 24h lifetime binds and
                    // every other surface fetches authenticated.
                    AsyncImage(url: url) { phase in
                        if let image = phase.image {
                            image.resizable().scaledToFit()
                        } else {
                            ProgressView().tint(.white.opacity(0.6))
                        }
                    }
                    .clipShape(RoundedRectangle(cornerRadius: 22))
                } else {
                    Text("Pick a photo to share")
                        .font(.system(size: 14, weight: .medium))
                        .foregroundStyle(.white.opacity(0.6))
                }
            }
            .overlay(alignment: .bottomTrailing) {
                if cs.imagePath != nil || localPreview != nil {
                    Button {
                        PulseHaptics.tap()
                        cancelImageImport()
                        cs = cs.withImage(nil)
                        localPreview = nil
                        originalPhoto = nil; photoFilter = .original; photoSticker = .none; placement=StoryStickerPlacement();placementDraft=placement
                    } label: {
                        Image(systemName: "arrow.counterclockwise")
                            .font(.system(size: 13, weight: .semibold))
                            .foregroundStyle(.white)
                            .frame(width: 34, height: 34)
                            .background(Circle().fill(Color.black.opacity(0.55)))
                    }
                    .padding(10)
                    .accessibilityLabel("Change photo")
                }
            }
        case .video:
            ZStack {
                RoundedRectangle(cornerRadius: 22).fill(Color.white.opacity(0.08))
                VStack(spacing: 12) {
                    if cs.uploading {
                        ProgressView().tint(.white)
                        Text("Uploading video…")
                    } else {
                        Image(systemName: cs.videoPath == nil ? "film" : "checkmark.circle")
                            .font(.system(size: 28, weight: .semibold))
                        Text(cs.videoPath == nil ? "Choose an MP4 up to 10 MiB" : "Video uploaded and ready to post")
                        Button(cs.videoPath == nil ? "Choose video" : "Replace video") {
                            pickerOwner = session.sessionGeneration
                            pickerPresent = true
                        }
                        .buttonStyle(.bordered)
                    }
                }
                .foregroundStyle(.white)
                .padding(16)
            }
        }
    }

    // caption + counter

    private var captionRow: some View {
        HStack(spacing: 10) {
            TextField(
                cs.mode == .text ? "Type your status…" : "Add a caption (optional)…",
                text: Binding(get: { cs.caption }, set: { cs = cs.withCaption($0) }),
                axis: .vertical,
            )
            .font(.system(size: 15))
            .foregroundStyle(.white)
            .tint(seasonalEditor ? editorAccent : .white)
            .padding(12)
            .background(RoundedRectangle(cornerRadius: 14).fill(editorPill))

            let remaining = StoryComposerState.captionMax - cs.caption.utf16.count
            Text("\(remaining)")
                .font(.system(size: 12, weight: .semibold))
                .foregroundStyle(remaining <= 20 ? StoryPalette.pair(for: "rose").1 : Color.white.opacity(0.4))
        }
    }

    // swatches (text mode only - wire rule)

    private var filterPicker: some View {
        Picker("Photo filter",selection:Binding(get:{photoFilter},set:{applyFilter($0)})){
            ForEach(StoryPhotoFilter.allCases,id:\.self){filter in
                Text(filter.rawValue.capitalized).tag(filter)
            }
        }.pickerStyle(.segmented).accessibilityLabel("Photo filter")
    }

    private var swatches: some View {
        ScrollView(.horizontal, showsIndicators: false) {
            HStack(spacing: 8) {
                ForEach(StoryPalette.keys, id: \.self) { key in
                    let selected = key == cs.background
                    Button {
                        PulseHaptics.tap()
                        cs = cs.withBackground(key)
                    } label: {
                        Circle()
                            .fill(StoryPalette.gradient(for: key))
                            .frame(width: 34, height: 34)
                            .overlay(Circle().strokeBorder(selected ? Color.white : Color.white.opacity(0.25), lineWidth: selected ? 2.5 : 1))
                            .frame(width: 44, height: 44)
                    }
                    .buttonStyle(PulseButtonStyle())
                    .accessibilityLabel("Background \(key)")
                    .accessibilityAddTraits(selected ? .isSelected : [])
                }
            }
            .padding(.horizontal, 2)
        }
    }

    private func errorBanner(_ message: String) -> some View {
        Text(message)
            .font(.system(size: 13, weight: .medium))
            .foregroundStyle(StoryPalette.pair(for: "rose").1)
            .frame(maxWidth: .infinity, alignment: .leading)
            .padding(12)
            .background(RoundedRectangle(cornerRadius: 12).fill(StoryPalette.pair(for: "rose").1.opacity(0.10)))
    }

    // actions

    private func cancelImageImport() {
        guard !cs.posting else { return }
        pickerOwner = nil
        operations.stop()
        cs = cs.withUploading(false)
    }

    private func post() {
        guard cs.canPost else { return }
        let submitted = cs
        let selectedMusic = music
        let selectedSticker = submitted.mode == .video ? videoSticker : nil
        let selectedFilter = submitted.mode == .video ? videoFilter : nil
        let generation = session.sessionGeneration
        cs = cs.withPosting(true)
        operations.run(key: "publish", operation: {
            guard !Task.isCancelled, session.sessionGeneration == generation else { return false }
            let error = await stories.publish(caption: submitted.caption,
                background: submitted.mode == .text ? submitted.background : nil,
                imagePath: submitted.mode == .photo ? submitted.imagePath : nil, music: selectedMusic,
                videoPath: submitted.mode == .video ? submitted.videoPath : nil, videoSticker: selectedSticker, videoFilter: selectedFilter)
            guard !Task.isCancelled, session.sessionGeneration == generation else { return false }
            if let error { cs = cs.withPosting(false).withError(error); return false }
            return true
        }, onSuccess: onPublished)
    }

    /// The presentation owns both preparation and upload; a new selection invalidates
    /// the old result. Keep the previous confirmed photo if its replacement fails.
    private func applyFilter(_ next:StoryPhotoFilter,sticker:StoryPhotoSticker?=nil,requested:StoryStickerPlacement?=nil){
        let chosen=sticker ?? photoSticker,transform=requested ?? placement
        guard let original=originalPhoto,(next != photoFilter || chosen != photoSticker || transform != placement),!cs.posting,!cs.uploading else{return}
        cancelImageImport()
        let generation=session.sessionGeneration,api=session.api
        cs=cs.withUploading(true)
        operations.run(key:"photo",operation:{
            do{
                let rendered=try await Task.detached(priority:.userInitiated){try StoryPhotoFilter.render(original,next,chosen,transform)}.value
                try Task.checkCancellation()
                guard session.sessionGeneration==generation else{return false}
                let path=try await api.uploadMedia(dataUrl:PulseMediaSupport.dataUrl(mime:"image/jpeg",data:rendered))
                try Task.checkCancellation()
                guard session.sessionGeneration==generation else{return false}
                localPreview=UIImage(data:rendered)
                photoFilter=next;photoSticker=chosen;placement=transform;placementDraft=transform
                cs=cs.withImage(path).withUploading(false)
                return true
            }catch{
                guard !Task.isCancelled,session.sessionGeneration==generation else{return false}
                cs=cs.withUploading(false).withError("Couldn't apply that filter. Your previous photo is kept.")
                return false
            }
        })
    }

    private func pickAndUploadVideo(_ item: PhotosPickerItem) {
        guard canPickVideo, cs.mode == .video, !cs.posting else { return }
        cancelImageImport()
        let generation = session.sessionGeneration
        let api = session.api
        let uploadKey = UUID().uuidString
        cs = cs.withUploading(true)
        operations.run(key: "video", operation: {
            do {
                guard let clip = try await item.loadTransferable(type: PickedStoryMP4.self) else {
                    throw PulseAPIClient.Failure(kind: .validation, message: "Choose a playable MP4 no larger than 10 MiB.")
                }
                try Task.checkCancellation()
                guard session.sessionGeneration == generation, cs.mode == .video else { return false }
                let path = try await api.uploadStoryVideo(clip.bytes, clientKey: uploadKey)
                try Task.checkCancellation()
                guard session.sessionGeneration == generation, cs.mode == .video else { return false }
                cs = cs.withVideo(path).withUploading(false)
                return true
            } catch {
                guard !Task.isCancelled, session.sessionGeneration == generation, cs.mode == .video else { return false }
                cs = cs.withUploading(false).withError((error as? PulseAPIClient.Failure)?.message ??
                    "Couldn’t prepare that video. Choose a playable MP4 no larger than 10 MiB.")
                return false
            }
        })
    }

    private func pickAndUpload(_ item: PhotosPickerItem) {
        guard !cs.posting else { return }
        cancelImageImport()
        let generation = session.sessionGeneration
        let api = session.api
        cs = cs.withUploading(true)
        operations.run(key: "photo", operation: {
            guard !Task.isCancelled, session.sessionGeneration == generation else { return false }
            do {
                guard let photo = try await item.loadTransferable(type: PulsePickedPhoto.self) else { throw CocoaError(.fileReadCorruptFile) }
                try Task.checkCancellation()
                guard session.sessionGeneration == generation else { return false }
                let path = try await api.uploadMedia(dataUrl: PulseMediaSupport.dataUrl(mime: "image/jpeg", data: photo.jpeg))
                try Task.checkCancellation()
                guard session.sessionGeneration == generation else { return false }
                localPreview = UIImage(data: photo.jpeg)
                originalPhoto = photo.jpeg
                photoFilter = .original; photoSticker = .none; placement=StoryStickerPlacement();placementDraft=placement
                cs = cs.withImage(path).withUploading(false)
                return true
            } catch {
                guard !Task.isCancelled, session.sessionGeneration == generation else { return false }
                cs = cs.withUploading(false).withError("Couldn't prepare or upload that photo. Any previous photo is kept; try again.")
                return false
            }
        })
    }
}


private struct PickedStoryMP4: Transferable, Sendable {
    let bytes: Data

    static var transferRepresentation: some TransferRepresentation {
        FileRepresentation(importedContentType: .mpeg4Movie, shouldAttemptToOpenInPlace: false) { received in
            let limit = PulseAPIClient.storyVideoLimit
            let fileSize = try received.file.resourceValues(forKeys: [.fileSizeKey]).fileSize ?? 0
            guard (1...limit).contains(fileSize) else {
                throw PulseAPIClient.Failure(kind: .validation, message: "Choose an MP4 no larger than 10 MiB.")
            }
            let asset = AVURLAsset(url: received.file)
            let tracks = try await asset.loadTracks(withMediaType: .video)
            guard !tracks.isEmpty else {
                throw PulseAPIClient.Failure(kind: .validation, message: "This file has no video track.")
            }
            let handle = try FileHandle(forReadingFrom: received.file)
            defer { try? handle.close() }
            var bytes = Data()
            while let chunk = try handle.read(upToCount: 64 * 1024), !chunk.isEmpty {
                try Task.checkCancellation()
                guard bytes.count + chunk.count <= limit else {
                    throw PulseAPIClient.Failure(kind: .validation, message: "Choose an MP4 no larger than 10 MiB.")
                }
                bytes.append(chunk)
            }
            guard !bytes.isEmpty else { throw CocoaError(.fileReadCorruptFile) }
            return PickedStoryMP4(bytes: bytes)
        }
    }
}

private struct StoryStickerPlacement:Equatable,Sendable{var x:Double=1,y:Double=1,size:Double=0.09}
private enum StoryPhotoSticker:String,CaseIterable,Sendable{case none,star,heart,moon}
private enum StoryPhotoFilter:String,CaseIterable,Sendable {
    case original,warm,cool,mono
    nonisolated static func render(_ data:Data,_ filter:StoryPhotoFilter,_ sticker:StoryPhotoSticker,_ placement:StoryStickerPlacement)throws->Data{
        if filter == .original && sticker == .none{return data}
        guard let image=CIImage(data:data),image.extent.width>0,image.extent.height>0,
              image.extent.width<=1280,image.extent.height<=1280 else{throw CocoaError(.fileReadCorruptFile)}
        let matrix=CIFilter.colorMatrix()
        matrix.inputImage=image
        switch filter{
        case .warm:
            matrix.rVector=CIVector(x:1.06,y:0,z:0,w:0)
            matrix.gVector=CIVector(x:0,y:1.01,z:0,w:0)
            matrix.bVector=CIVector(x:0,y:0,z:0.91,w:0)
            matrix.biasVector=CIVector(x:5.0/255,y:1.0/255,z:0,w:0)
        case .cool:
            matrix.rVector=CIVector(x:0.92,y:0,z:0,w:0)
            matrix.gVector=CIVector(x:0,y:1.01,z:0,w:0)
            matrix.bVector=CIVector(x:0,y:0,z:1.08,w:0)
            matrix.biasVector=CIVector(x:0,y:1.0/255,z:5.0/255,w:0)
        case .mono:
            let gray=CIVector(x:0.213,y:0.715,z:0.072,w:0)
            matrix.rVector=gray;matrix.gVector=gray;matrix.bVector=gray
        case .original:break
        }
        guard let output=matrix.outputImage,let colorSpace=CGColorSpace(name:CGColorSpace.sRGB) else{throw CocoaError(.fileWriteUnknown)}
        let context=CIContext(options:[.workingColorSpace:colorSpace,.outputColorSpace:colorSpace])
        if sticker == .none{return try context.jpegRepresentation(of:output,colorSpace:colorSpace,options:[CIImageRepresentationOption(rawValue:kCGImageDestinationLossyCompressionQuality as String):0.82])}
        guard let cg=context.createCGImage(output,from:output.extent),let bitmap=CGContext(data:nil,width:cg.width,height:cg.height,bitsPerComponent:8,bytesPerRow:0,space:colorSpace,bitmapInfo:CGImageAlphaInfo.noneSkipLast.rawValue) else{throw CocoaError(.fileWriteUnknown)}
        let w=CGFloat(cg.width),h=CGFloat(cg.height),r=min(w,h)*CGFloat(min(0.18,max(0.04,placement.size)))
        let margin=r*1.35
        bitmap.draw(cg,in:CGRect(x:0,y:0,width:w,height:h))
        bitmap.translateBy(x:margin+(w-2*margin)*CGFloat(min(1,max(0,placement.x))),y:h-margin-(h-2*margin)*CGFloat(min(1,max(0,placement.y))));bitmap.scaleBy(x:r,y:-r)
        bitmap.setFillColor(red:0.09,green:0.15,blue:0.22,alpha:0.87)
        bitmap.fillEllipse(in:CGRect(x:-1,y:-1,width:2,height:2))
        let shape=CGMutablePath()
        switch sticker{
        case .star:
            bitmap.setFillColor(red:1,green:0.83,blue:0.49,alpha:1)
            for i in 0..<10{let a=2*Double.pi*Double(i)/10-Double.pi/2;let rr=i%2==0 ? 0.73:0.32;let p=CGPoint(x:cos(a)*rr,y:sin(a)*rr);if i==0{shape.move(to:p)}else{shape.addLine(to:p)}}
        case .heart:
            bitmap.setFillColor(red:0.94,green:0.63,blue:0.68,alpha:1)
            shape.move(to:CGPoint(x:0,y:0.65));shape.addCurve(to:CGPoint(x:-0.34,y:-0.58),control1:CGPoint(x:-0.9,y:-0.05),control2:CGPoint(x:-0.87,y:-0.75));shape.addCurve(to:CGPoint(x:0,y:-0.28),control1:CGPoint(x:-0.18,y:-0.56),control2:CGPoint(x:-0.08,y:-0.4));shape.addCurve(to:CGPoint(x:0.34,y:-0.58),control1:CGPoint(x:0.08,y:-0.4),control2:CGPoint(x:0.18,y:-0.56));shape.addCurve(to:CGPoint(x:0,y:0.65),control1:CGPoint(x:0.87,y:-0.75),control2:CGPoint(x:0.9,y:-0.05))
        case .moon:
            bitmap.setFillColor(red:0.94,green:0.91,blue:0.80,alpha:1)
            shape.move(to:CGPoint(x:0.25,y:-0.74));shape.addCurve(to:CGPoint(x:-0.12,y:0.72),control1:CGPoint(x:-0.77,y:-0.83),control2:CGPoint(x:-0.95,y:0.48));shape.addCurve(to:CGPoint(x:0.7,y:0.26),control1:CGPoint(x:0.28,y:0.83),control2:CGPoint(x:0.59,y:0.57));shape.addCurve(to:CGPoint(x:0.25,y:-0.74),control1:CGPoint(x:-0.04,y:0.53),control2:CGPoint(x:-0.4,y:-0.24))
        case .none:break
        }
        shape.closeSubpath();bitmap.addPath(shape);bitmap.fillPath()
        guard let finished=bitmap.makeImage() else{throw CocoaError(.fileWriteUnknown)}
        return try context.jpegRepresentation(of:CIImage(cgImage:finished),colorSpace:colorSpace,options:[CIImageRepresentationOption(rawValue:kCGImageDestinationLossyCompressionQuality as String):0.82])
    }
}
