import SwiftUI

struct StoryCaptionReadingTarget: Equatable, Hashable {
    let story: String, author: String, account: UUID, video: Bool, asset: String, expires: String
}

struct StoryCaptionBadge: View {
    let caption: String
    let onRead: () -> Void

    var body: some View {
        Button(action: onRead) {
            HStack(spacing: 12) {
                Text(verbatim: caption).font(.body).lineLimit(3).multilineTextAlignment(.leading)
                    .foregroundStyle(.white).frame(maxWidth: .infinity, alignment: .leading)
                Text("Read").font(.subheadline.weight(.semibold))
                    .foregroundStyle(Color(red: 1, green: 241.0/255, blue: 207.0/255))
            }
            .padding(.horizontal, 14).padding(.vertical, 6).frame(minHeight: 44)
            .background(Color(red: 16.0/255, green: 23.0/255, blue: 34.0/255).opacity(0.92),
                        in: RoundedRectangle(cornerRadius: 14))
            .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
        .accessibilityLabel("Read full caption")
        .accessibilityHint("Pauses this story and opens its caption.")
    }
}

struct StoryFullCaption: View {
    let caption: String
    let onClose: () -> Void
    @AccessibilityFocusState private var headingFocused: Bool

    var body: some View {
        VStack(alignment: .leading, spacing: 0) {
            HStack {
                Spacer(minLength: 0)
                Button(action: onClose) {
                    Text("Close caption").font(.body.weight(.semibold)).frame(minHeight: 44)
                        .foregroundStyle(Color(red: 1, green: 241.0/255, blue: 207.0/255))
                }.buttonStyle(.plain)
            }
            ScrollView {
                VStack(alignment: .leading, spacing: 14) {
                    Text("Story caption").font(.title2.weight(.semibold)).accessibilityAddTraits(.isHeader)
                        .accessibilityFocused($headingFocused)
                    Text(verbatim: caption).font(.body).lineLimit(nil).fixedSize(horizontal: false, vertical: true)
                        .frame(maxWidth: .infinity, alignment: .leading)
                }.padding(.vertical, 12)
            }
        }
        .foregroundStyle(.white)
        .padding(.horizontal, 20)
        .frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .topLeading)
        .background { Color(red: 16.0/255, green: 23.0/255, blue: 34.0/255).ignoresSafeArea() }
        .accessibilityAction(.escape, onClose)
        .onAppear { headingFocused = true }
    }
}
