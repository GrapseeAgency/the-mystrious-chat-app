import AVFoundation
import Foundation
import UniformTypeIdentifiers

enum AnuxeveAudioAttachment {
    static let fileTypes:[UTType] = [.mp3,.mpeg4Audio,.wav]
    private static let maxBytes=3_375_000
    struct Result: Sendable {let dataURL:String;let size:Int;let durationMS:Double}

    static func prepare(_ url:URL) async throws -> Result {
        let scoped=url.startAccessingSecurityScopedResource()
        defer {if scoped{url.stopAccessingSecurityScopedResource()}}
        let source=try FileHandle(forReadingFrom:url)
        defer {try? source.close()}
        var bytes=Data()
        while let chunk=try source.read(upToCount:min(32768,maxBytes-bytes.count+1)),!chunk.isEmpty {
            try Task.checkCancellation()
            guard bytes.count+chunk.count<=maxBytes else{throw CocoaError(.fileReadTooLarge)}
            bytes.append(chunk)
        }
        guard let (mime,ext)=format(bytes) else{throw CocoaError(.fileReadCorruptFile)}
        // Metadata and outgoing bytes refer to one immutable, private copy.
        let files=FileManager.default
        let staging=files.temporaryDirectory.appendingPathComponent("picked-audio",isDirectory:true)
        try files.createDirectory(at:staging,withIntermediateDirectories:true)
        let cutoff=Date().addingTimeInterval(-3600)
        if let items=try? files.contentsOfDirectory(at:staging,includingPropertiesForKeys:[.contentModificationDateKey]){
            for item in items where item.lastPathComponent.hasPrefix("picked-audio-"){
                if let info=try? item.resourceValues(forKeys:[.contentModificationDateKey]),
                   let changed=info.contentModificationDate,changed<cutoff{try? files.removeItem(at:item)}
            }
        }
        let temp=staging.appendingPathComponent("picked-audio-"+UUID().uuidString).appendingPathExtension(ext)
        defer{try? FileManager.default.removeItem(at:temp)}
        try bytes.write(to:temp,options:[.atomic,.completeFileProtection])
        try Task.checkCancellation()
        let asset=AVURLAsset(url:temp)
        let sounds=try await asset.loadTracks(withMediaType:.audio)
        let images=try await asset.loadTracks(withMediaType:.video)
        let duration=CMTimeGetSeconds(try await asset.load(.duration))*1000
        guard !sounds.isEmpty,images.isEmpty,duration.isFinite,(1...600_000).contains(duration) else{
            throw CocoaError(.fileReadCorruptFile)
        }
        try Task.checkCancellation()
        return Result(dataURL:"data:\(mime);base64,"+bytes.base64EncodedString(),size:bytes.count,durationMS:duration)
    }

    private static func format(_ bytes:Data)->(String,String)? {
        guard bytes.count>=12 else{return nil}
        let first=Array(bytes.prefix(12))
        func ascii(_ low:Int,_ high:Int)->String?{String(bytes:first[low..<high],encoding:.ascii)}
        let head=first[1]
        let mpeg=first[0]==255 && (head&224)==224 && (head&24) != 8 && (head&6) != 0 && ![0,240].contains(first[2]&240)
        if ascii(0,4)=="RIFF" && ascii(8,12)=="WAVE"{return("audio/wav","wav")}
        if ascii(4,8)=="ftyp"{return("audio/mp4","m4a")}
        if ascii(0,3)=="ID3" || mpeg{return("audio/mpeg","mp3")}
        return nil
    }
}
