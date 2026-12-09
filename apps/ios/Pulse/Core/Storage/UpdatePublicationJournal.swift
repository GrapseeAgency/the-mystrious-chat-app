import Foundation
import CryptoKit

/// This is not a send queue. It never stores a caption, attachment, audience, token or URL.
actor UpdatePublicationJournal {
    static let shared=UpdatePublicationJournal()
    private func location(owner:String,gateway:URL)throws->(URL,URL){
        guard !owner.isEmpty else{throw CocoaError(.coderInvalidValue)}
        let root=try FileManager.default.url(for:.applicationSupportDirectory,in:.userDomainMask,appropriateFor:nil,create:true)
        let dir=root.appendingPathComponent("updates-publication-v1",isDirectory:true)
        let scope=String(owner.utf8.count)+":"+owner+gateway.absoluteString
        let digest=SHA256.hash(data:Data(scope.utf8)).map{String(format:"%02x",$0)}.joined()
        return (dir,dir.appendingPathComponent(digest+".id"))
    }
    func pending(owner:String,gateway:URL)throws->String?{
        let (_,file)=try location(owner:owner,gateway:gateway)
        let handle:FileHandle
        do{handle=try FileHandle(forReadingFrom:file)}
        catch let e as CocoaError where e.code == .fileReadNoSuchFile || e.code == .fileNoSuchFile{return nil}
        defer{try? handle.close()}
        guard let bytes=try handle.read(upToCount:37),bytes.count==36,let key=String(data:bytes,encoding:.utf8),UUID(uuidString:key) != nil else{throw CocoaError(.coderReadCorrupt)}
        return key
    }
    func reserve(owner:String,gateway:URL,key:String)throws{
        guard key.utf8.count==36,UUID(uuidString:key) != nil else{throw CocoaError(.coderInvalidValue)}
        let prior=try pending(owner:owner,gateway:gateway)
        if prior==key{return}
        guard prior==nil else{throw CocoaError(.fileWriteFileExists)}
        var (dir,file)=try location(owner:owner,gateway:gateway)
        try FileManager.default.createDirectory(at:dir,withIntermediateDirectories:true,attributes:[.posixPermissions:0o700])
        var values=URLResourceValues();values.isExcludedFromBackup=true;try dir.setResourceValues(values)
        try Data(key.utf8).write(to:file,options:[.atomic,.completeFileProtection])
        let handle=try FileHandle(forWritingTo:file);defer{try? handle.close()};try handle.synchronize()
        guard try pending(owner:owner,gateway:gateway)==key else{throw CocoaError(.fileWriteUnknown)}
    }
    func clear(owner:String,gateway:URL,key:String)throws{
        guard let prior=try pending(owner:owner,gateway:gateway) else{return}
        guard prior==key else{throw CocoaError(.fileWriteUnknown)}
        let (_,file)=try location(owner:owner,gateway:gateway);try FileManager.default.removeItem(at:file)
    }
}
