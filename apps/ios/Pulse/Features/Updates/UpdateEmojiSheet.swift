import SwiftUI

/// System Unicode artwork always works, including source builds that do not
/// bundle the optional chat emoji sprite pack; never retain a selection history.
struct UpdateEmojiSheet: View {
    let pick:(String)->Void
    @Environment(\.dismiss) private var dismiss
    @State private var query=""
    private struct Option:Identifiable {let glyph,name:String;var id:String{name}}
    private static let options:[Option]=[
        Option(glyph:"😀",name:"Grinning face"),
        Option(glyph:"😄",name:"Smiling face"),
        Option(glyph:"😂",name:"Tears of joy"),
        Option(glyph:"🥹",name:"Holding back tears"),
        Option(glyph:"😊",name:"Blushing smile"),
        Option(glyph:"😍",name:"Heart eyes"),
        Option(glyph:"🥰",name:"Face with hearts"),
        Option(glyph:"😎",name:"Sunglasses"),
        Option(glyph:"🤔",name:"Thinking"),
        Option(glyph:"🫠",name:"Melting face"),
        Option(glyph:"🥳",name:"Party face"),
        Option(glyph:"😮",name:"Surprised"),
        Option(glyph:"❤️",name:"Red heart"),
        Option(glyph:"💙",name:"Blue heart"),
        Option(glyph:"💛",name:"Yellow heart"),
        Option(glyph:"🧡",name:"Orange heart"),
        Option(glyph:"🤍",name:"White heart"),
        Option(glyph:"💔",name:"Broken heart"),
        Option(glyph:"👍",name:"Thumbs up"),
        Option(glyph:"👏",name:"Clapping hands"),
        Option(glyph:"🙌",name:"Raised hands"),
        Option(glyph:"🙏",name:"Folded hands"),
        Option(glyph:"🤝",name:"Handshake"),
        Option(glyph:"👋",name:"Wave"),
        Option(glyph:"✨",name:"Sparkles"),
        Option(glyph:"🔥",name:"Fire"),
        Option(glyph:"🎉",name:"Celebration"),
        Option(glyph:"⭐",name:"Star"),
        Option(glyph:"🌻",name:"Sunflower"),
        Option(glyph:"🌙",name:"Moon"),
        Option(glyph:"☕",name:"Coffee"),
        Option(glyph:"💡",name:"Idea"),
        Option(glyph:"🎵",name:"Music"),
        Option(glyph:"📷",name:"Camera"),
        Option(glyph:"🌈",name:"Rainbow"),
        Option(glyph:"🌊",name:"Wave of water")
    ]
    private var found:[Option]{
        let q=query.trimmingCharacters(in:.whitespacesAndNewlines)
        return q.isEmpty ? Self.options : Self.options.filter{$0.name.localizedCaseInsensitiveContains(q) || $0.glyph.contains(q)}
    }
    var body:some View {
        NavigationStack {
            VStack(alignment:.leading,spacing:10){
                TextField("Search emoji",text:$query).textInputAutocapitalization(.never).autocorrectionDisabled().textFieldStyle(.roundedBorder)
                if found.isEmpty {Text("No matching emoji.").foregroundStyle(.secondary)}
                ScrollView {
                    LazyVGrid(columns:[GridItem(.adaptive(minimum:48),spacing:4)],spacing:4) {
                        ForEach(found){option in
                            Button{pick(option.glyph);dismiss()} label:{
                                Text(verbatim:option.glyph).font(.title).frame(maxWidth:.infinity,minHeight:48).contentShape(Rectangle())
                            }.buttonStyle(.plain).accessibilityLabel(option.name)
                        }
                    }
                }
            }.padding(.horizontal,16).padding(.top,8).navigationTitle("Emoji").navigationBarTitleDisplayMode(.inline)
            .toolbar{ToolbarItem(placement:.cancellationAction){Button("Close"){dismiss()}}}
        }.presentationDetents([.medium,.large])
    }
}
