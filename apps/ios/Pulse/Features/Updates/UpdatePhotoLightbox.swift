import SwiftUI
import ImageIO
import UIKit

/// A new signed read for the selected photo, not the feed's retained bitmap.
/// Discard displayed bytes when covered/inactive, the account changes, or the
/// 60-second review window expires. Never persist photo bytes or share a URL.
struct UpdatePhotoLightbox:View {
    @ObservedObject var session:PulseSession
    let photos:[UpdateAttachment],initial:String
    @Environment(\.dismiss) private var dismiss
    @Environment(\.scenePhase) private var scene
    @State private var selected:String?
    @State private var image:UIImage?
    @State private var imageKey:String?
    @State private var notice:String?
    @State private var revision=0
    private var index:Int {photos.firstIndex(where:{$0.id==(selected ?? initial)}) ?? 0}
    private var asset:UpdateAttachment? {photos.indices.contains(index) ? photos[index] : nil}
    private var key:String {session.sessionGeneration.uuidString+":"+(asset?.id ?? "")+":"+String(revision)+(scene == .active ? ":active":":idle")}
    var body:some View {
        NavigationStack {
            if let media=asset {
                VStack(spacing:8) {
                    Spacer(minLength:0)
                    if scene == .active,session.isForeground,imageKey==key,let image {
                        Image(uiImage:image).resizable().scaledToFit().accessibilityLabel(media.description.isEmpty ? "Photo" : media.description)
                    } else if let notice {
                        Text(notice).multilineTextAlignment(.center)
                        Button("Check photo again"){revision+=1}.frame(minHeight:44)
                    } else if scene == .active {ProgressView("Opening photo…")}
                    Spacer(minLength:0)
                    if imageKey==key,image != nil,!media.description.isEmpty {ScrollView{Text(media.description).font(.subheadline).frame(maxWidth:.infinity,alignment:.leading)}.frame(maxHeight:84).padding(.horizontal).accessibilityHidden(true)}
                    if photos.count>1 {HStack {
                        Button("Previous"){if index>0{selected=photos[index-1].id}}.disabled(index==0)
                        Spacer();Text(String(index+1)+" of "+String(photos.count)).monospacedDigit();Spacer()
                        Button("Next"){if index+1<photos.count{selected=photos[index+1].id}}.disabled(index+1>=photos.count)
                    }.frame(minHeight:44).padding(.horizontal)}
                }.frame(maxWidth:.infinity,maxHeight:.infinity).padding(.bottom,8)
                .navigationTitle("Photo").navigationBarTitleDisplayMode(.inline)
                .toolbar{ToolbarItem(placement:.cancellationAction){Button("Close"){dismiss()}}}
            } else {Text("This photo is no longer available.").toolbar{Button("Close"){dismiss()}}}
        }.privacySensitive().opacity(scene == .active && session.isForeground ? 1:0)
        .task(id:key){
            let expected=key,api=session.api,epoch=session.sessionGeneration
            image=nil;imageKey=nil;notice=nil
            guard scene == .active,let asset,["image/jpeg","image/png"].contains(asset.mime),session.ownsForegroundSignIn(api,epoch:epoch) else{return}
            do {
                let data=try await api.updatePicture(asset)
                let decoded=await Task.detached(priority:.utility){()->CGImage? in
                    guard let source=CGImageSourceCreateWithData(data as CFData,nil) else{return nil}
                    return CGImageSourceCreateThumbnailAtIndex(source,0,[kCGImageSourceCreateThumbnailFromImageAlways:true,
                        kCGImageSourceCreateThumbnailWithTransform:true,kCGImageSourceThumbnailMaxPixelSize:2000] as CFDictionary)
                }.value
                guard !Task.isCancelled,key==expected,session.ownsForegroundSignIn(api,epoch:epoch) else{return}
                guard let decoded else {notice="This photo could not be opened.";return}
                image=UIImage(cgImage:decoded);imageKey=expected
                try await Task.sleep(nanoseconds:60_000_000_000)
                guard !Task.isCancelled,key==expected else{return};image=nil;imageKey=nil;notice="Photo preview expired."
            } catch {
                guard !Task.isCancelled,key==expected,session.ownsForegroundSignIn(api,epoch:epoch) else{return}
                image=nil;imageKey=nil;notice="This photo is unavailable."
            }
        }.onDisappear{image=nil;imageKey=nil}
    }
}
